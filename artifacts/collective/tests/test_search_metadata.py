"""Regression checks for the generated static site and its HTTP server."""
import http.client
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest
from urllib.parse import urlsplit, urljoin
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'source/components'))
sys.path.insert(0, str(ROOT / 'source/editorial'))
from search_metadata import ORIGIN, canonical_url, HOME_DESCRIPTION
from pinares_content import MODEL as PINARES
from project_routes import public_route, project_routes, legacy_project_routes, slugify
from project_visibility import is_visible, visible_projects, home_order
from image_assets import PROJECT_IMAGES, cloud_image_url


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.title = ''
        self.schema = []
        self.anchors = []
        self.images = []
        self.embedded = None
        self.crumbs = []
        self.in_title = self.in_schema = self.in_breadcrumbs = False
        self.script_text = ''
        self.svg_depth = 0
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'svg':
            self.svg_depth += 1
        if tag == 'img':
            self.images.append(attrs)
        if tag == 'a' and attrs.get('href'):
            self.anchors.append(attrs['href'])
        if tag == 'iframe' and attrs.get('data-srcdoc'):
            self.embedded = attrs['data-srcdoc']
        if tag == 'meta':
            self.meta[attrs.get('name', attrs.get('property', attrs.get('http-equiv')))] = attrs.get('content')
        if tag == 'link':
            self.links.setdefault(attrs.get('rel'), []).append(attrs.get('href'))
        if tag == 'title' and not self.svg_depth:
            self.in_title = True
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_schema = True
            self.script_text = ''
        if tag == 'nav' and attrs.get('class') == 'breadcrumbs':
            self.in_breadcrumbs = True

    def handle_endtag(self, tag):
        if tag == 'svg':
            self.svg_depth -= 1
        if tag == 'title':
            self.in_title = False
        if tag == 'script' and self.in_schema:
            self.schema.append(json.loads(self.script_text))
            self.in_schema = False
        if tag == 'nav':
            self.in_breadcrumbs = False

    def handle_data(self, text):
        if self.in_title:
            self.title += text
        if self.in_schema:
            self.script_text += text
        if self.in_breadcrumbs and text.strip() and text.strip() != '/':
            self.crumbs.append(text.strip())


class SearchMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.routes = [''] + [
            entry['ruta'].removesuffix('/index.html').rstrip('/')
            for entry in json.loads((DIST / 'paginas.json').read_text())
        ]
        cls.docs = {
            route: Document((DIST / route / 'index.html').read_text())
            for route in cls.routes
        }

    def test_method_motion_is_scoped_and_retains_readable_sections(self):
        import re
        page = (DIST / 'metodo/index.html').read_text()
        self.assertIn('metodo.css?v=', page)
        self.assertIn('metodo.js?v=', page)
        self.assertIn("script-src 'self';", page)
        self.assertNotIn('unsafe-inline', page)
        self.assertEqual(page.count('class="metodo-step" aria-hidden="true"'), 7)
        for key in ['descubrir', 'reunir', 'habitar', 'fundamentos', 'cuidar', 'evaluar', 'controles']:
            self.assertIn('id="' + key + '" class="metodo-section', page)
            self.assertIn('href="#' + key + '"', page)
        self.assertIn('Su promedio es orientativo y no aprueba una inversión.', page)
        self.assertNotIn('style="', page)
        for script in re.findall(r'<script([^>]*)>', page):
            self.assertTrue('src=' in script or 'application/ld+json' in script)
        for route in self.routes:
            if route != 'metodo':
                other = (DIST / route / 'index.html').read_text()
                self.assertNotIn('metodo.css?v=', other)
                self.assertNotIn('metodo.js?v=', other)

    def test_equanime_projects_are_vivienda_without_tourist_classification(self):
        from project_metadata import project_info
        redirects = json.loads((DIST / 'redirects.json').read_text())
        for slug in ['maua', 'savvy', 'acento']:
            with self.subTest(project=slug):
                route = 'proyectos/' + slug
                public = public_route(route)
                self.assertEqual(project_info(route)['project_type'], 'Vivienda')
                self.assertEqual(public, route + '-bogota-vivienda')
                doc = self.docs[public]
                self.assertNotIn('turística', doc.meta['description'].lower())
                self.assertIn('Vivienda', doc.meta['description'])
                self.assertIn('Bogotá | Vivienda', (DIST / public / 'index.html').read_text())
                self.assertIn('"' + slug + '": "Bogotá | Vivienda"', self.docs[''].embedded)
                old = '/' + route + '-bogota-vivienda-turistica'
                for suffix in ['', '/', '/index.html']:
                    self.assertEqual(redirects[old + suffix], '/' + public + '/')

    def test_philosophy_import_keeps_its_chapters_and_shared_site_components(self):
        from philosophy import SECTIONS
        page = (DIST / 'filosofia/index.html').read_text()
        self.assertIn('<body class="phi-page">', page)
        self.assertIn('data-philosophy', page)
        self.assertEqual(page.count('data-phi-chapter'), 5)
        self.assertEqual(page.count('<details class="phi-depth">'), 5)
        for section in SECTIONS:
            self.assertIn('id="' + section['id'] + '"', page)
            self.assertIn(section['body'], page)
        for name in ['gsap.min.js', 'ScrollTrigger.min.js', 'philosophy.js', 'philosophy.css']:
            self.assertIn('philosophy/' + name + '?v=', page)
            self.assertTrue((DIST / 'assets/philosophy' / name).is_file())
        self.assertIn('data-component="SiteFooter"', page)
        self.assertNotIn('mobile-availability.js', page)
        self.assertIn("script-src 'self'", page)
        self.assertNotIn('unsafe-inline', page)
        self.assertIn('/maua-bogota-vivienda/', page)
        self.assertIn('/savvy-bogota-vivienda/', page)
        self.assertIn('/acento-bogota-vivienda/', page)
        self.assertIn('Interpretación sonora', (DIST / 'assets/philosophy/philosophy.js').read_text())
        for route in self.routes:
            if route != 'filosofia':
                self.assertNotIn('philosophy/philosophy.js', (DIST / route / 'index.html').read_text())

    def test_metadata_for_every_indexable_page(self):
        titles, descriptions = [], []
        for route, doc in self.docs.items():
            with self.subTest(route=route):
                self.assertTrue(doc.title)
                self.assertTrue(doc.meta['description'])
                titles.append(doc.title)
                descriptions.append(doc.meta['description'])
                self.assertEqual(doc.links['canonical'], [canonical_url(route)])
                self.assertEqual(doc.links['icon'], ['/favicon.svg'])
                self.assertEqual(doc.meta['og:title'], doc.title)
                self.assertEqual(doc.meta['og:description'], doc.meta['description'])
                self.assertEqual(doc.meta['og:url'], canonical_url(route))
                self.assertEqual(doc.meta['og:type'], 'website')
                self.assertEqual(doc.meta['og:site_name'], 'COLLECTIVE Developers')
                self.assertEqual(doc.meta['twitter:card'], 'summary_large_image')
                for field in ['title', 'description', 'image']:
                    self.assertEqual(doc.meta['twitter:' + field], doc.meta['og:' + field])
                image = urlsplit(doc.meta['og:image'])
                self.assertEqual(image.scheme + '://' + image.netloc, ORIGIN)
                image_file = DIST / image.path.lstrip('/')
                if image.path.startswith('/media/'):
                    registered = next(item for item in PROJECT_IMAGES.values() if image.path == '/media/' + item['name'] + '.' + item.get('extension', 'png'))
                    self.assertEqual(image.query, 'v=' + registered['version'][:12])
                else:
                    self.assertTrue(image_file.is_file())
                    self.assertTrue(image_file.read_bytes().startswith(b'\xff\xd8'))
                self.assertIn("img-src 'self'", doc.meta['Content-Security-Policy'])
        self.assertEqual(len(titles), len(set(titles)))
        self.assertEqual(len(descriptions), len(set(descriptions)))
        self.assertNotIn('Home actual', self.docs[''].title)
        self.assertEqual(self.docs[''].meta['description'], HOME_DESCRIPTION)

    def test_breadcrumbs_match_visible_trails(self):
        for route, doc in self.docs.items():
            if not route:
                continue
            with self.subTest(route=route):
                self.assertEqual(len(doc.schema), 1)
                schema = doc.schema[0]
                self.assertEqual(schema['@context'], 'https://schema.org')
                self.assertEqual(schema['@type'], 'BreadcrumbList')
                entries = schema['itemListElement']
                self.assertEqual([entry['name'] for entry in entries], doc.crumbs)
                self.assertEqual([entry['position'] for entry in entries], list(range(1, len(entries) + 1)))
                expected = ['', 'experiencia', route] if route.startswith('experiencia/') else ['', route]
                self.assertEqual([entry['item'] for entry in entries], [canonical_url(r) for r in expected])
                self.assertTrue(all(entry['@type'] == 'ListItem' for entry in entries))

    def test_project_summaries_use_confirmed_facts(self):
        catalog = visible_projects()
        for project in catalog:
            route = project['route']
            description = self.docs[public_route(route)].meta['description']
            with self.subTest(route=route):
                if route == 'proyectos/pinares':
                    self.assertEqual(description, PINARES['description'])
                    continue
                for key in ['name', 'city', 'project_type']:
                    self.assertIn(project[key], description)
                self.assertNotEqual(description, 'PREVENTAS')
                if route == 'proyectos/bosque':
                    self.assertIn('En preventas', description)
                if route in ['proyectos/maua', 'proyectos/acento']:
                    self.assertIn('Entregado en 2019', description)
                if route == 'proyectos/savvy':
                    self.assertIn('Entregado en 2017', description)

    def test_slug_format_and_internal_project_links(self):
        catalog = json.loads((ROOT / 'source/components/navigation.json').read_text())['projects']
        for project in catalog:
            expected = 'proyectos/' + '-'.join(
                slugify(project[key]) for key in ['name', 'city', 'project_type'])
            self.assertEqual(public_route(project['route']), expected)
        documents = dict(self.docs)
        documents[''] = Document(self.docs[''].embedded)
        destinations = {'/' + route + '/' for route in project_routes().values()}
        old_paths = {'/' + route for route in project_routes()}
        for route, doc in documents.items():
            base = ORIGIN + '/' + (route + '/' if route else '')
            for anchor in doc.anchors:
                link = urlsplit(urljoin(base, anchor))
                if link.netloc != urlsplit(ORIGIN).netloc:
                    continue
                self.assertNotIn(link.path.removesuffix('/index.html').rstrip('/'), old_paths)
                if link.path.startswith('/proyectos/') and link.path not in ['/proyectos/', '/proyectos/index.html']:
                    self.assertIn(link.path, destinations)
                target = DIST / link.path.lstrip('/')
                if link.path.endswith('/'):
                    target /= 'index.html'
                self.assertTrue(target.is_file(), (route, anchor))

    def test_home_bridge_and_carousel_use_new_routes(self):
        document = (DIST / 'index.html').read_text()
        embedded = self.docs[''].embedded
        self.assertIsNotNone(embedded)
        import re
        urls = json.loads(re.search(r'const projectUrls=(\{[^;]+\});', embedded)[1])
        allowed = re.search(r'const allowed=new Set\(\[([^]]+)\]\)', document)[1]
        for old, new in project_routes().items():
            if not is_visible(old):
                self.assertNotIn(old.split('/')[-1], urls)
                self.assertNotIn("'" + new + "/'", allowed)
                continue
            self.assertEqual(urls[old.split('/')[-1]], new + '/')
            self.assertIn("'" + new + "/'", allowed)
            self.assertNotIn(old + '/index.html', document)
        self.assertIn('const route=projectUrls[projectRoutes[selected]]', embedded)
        self.assertIn('navigateSite(projectUrls[projectRoutes[selected]])', embedded)

    def test_home_project_images_are_separate_files(self):
        import hashlib
        import re
        home = (DIST / 'index.html').read_text()
        embedded = self.docs[''].embedded
        doc = Document(embedded)
        heroes = [image for image in doc.images if 'data-project-image' in image]
        self.assertEqual(len(heroes), len(home_order()))
        self.assertNotIn('data:image/jpeg;base64,', embedded)
        self.assertIn('img-src {COLLECTIVE_ASSET_ORIGIN}', doc.meta['Content-Security-Policy'])
        self.assertIn('.replaceAll("{COLLECTIVE_ASSET_BASE}", new URL("./assets/", location.href).href)', home)
        self.assertIn('.replaceAll("{COLLECTIVE_ASSET_ORIGIN}", location.origin)', home)
        self.assertIn('sandbox="allow-scripts"', home)
        self.assertNotIn('allow-same-origin', home)
        files = re.findall(r'\{COLLECTIVE_ASSET_BASE\}([a-z0-9-]+\.jpg)\?v=([a-f0-9]+)', embedded)
        self.assertTrue(files)
        for name, version in files:
            image = (DIST / 'assets' / name).read_bytes()
            self.assertEqual(version, hashlib.sha256(image).hexdigest()[:12])
        for name in ['maua.jpg', 'savvy.jpg', 'acento.jpg', 'acento-menu.jpg']:
            self.assertEqual(
                (DIST / 'assets' / name).read_bytes(),
                (ROOT / 'source/home-actual/recursos' / name).read_bytes(),
            )

    def test_home_starts_with_pinares_and_rotates_every_ten_seconds(self):
        import re
        embedded = self.docs[''].embedded
        heroes = [image for image in Document(embedded).images if 'data-project-image' in image]
        self.assertIn('patio.jpg?', heroes[0]['src'])
        self.assertIn('cf-slide-active', heroes[0]['class'])
        self.assertEqual(json.loads(re.search(r'const projectRoutes=([^;]+);', embedded)[1]),home_order())
        self.assertIn('function select(index,persist=true){scheduleSlide();', embedded)
        scheduler = re.search(r'function scheduleSlide\(\)\{.*?^\}', embedded, re.M | re.S)[0]
        script = """
const assert=require('node:assert/strict');
const slideDuration=10000;
let slideTimer=null,callback,selected=0,cancelled=0,scheduled=0;
const document={hidden:false},menu={hidden:true},root={querySelector:()=>null};
function clearTimeout(){cancelled++;}
function setTimeout(fn,delay){assert.equal(delay,10000);callback=fn;return ++scheduled;}
function select(index){selected=(index+4)%4;scheduleSlide();}
""" + scheduler + """
scheduleSlide();
for(const expected of [1,2,3,0]){callback();assert.equal(selected,expected);}
select(2);
assert.equal(selected,2);callback();assert.equal(selected,3);
document.hidden=true;callback();assert.equal(selected,3);
document.hidden=false;menu.hidden=false;callback();assert.equal(selected,3);
menu.hidden=true;callback();assert.equal(selected,0);
assert.equal(cancelled,scheduled);
"""
        subprocess.run(['node', '-e', script], check=True, capture_output=True, text=True)

    def test_pinares_supplementary_images(self):
        images = json.loads((ROOT / 'source/editorial/pinares-images.json').read_text())
        doc = self.docs[public_route('proyectos/pinares')]
        supplementary = [image for image in doc.images if '/media/pinares-' in image.get('src', '')]
        self.assertEqual(len(supplementary), 3)
        self.assertIn('patio.jpg?', doc.images[0]['src'])
        for image in images.values():
            match = next(item for item in supplementary if image['name'] + '.png?' in item['src'])
            self.assertIn('?v=' + image['version'][:12], match['src'])
            self.assertEqual(match['width'], str(image['width']))
            self.assertEqual(match['height'], str(image['height']))
            self.assertEqual(match['alt'], image['alt'])
            self.assertEqual(match['loading'], 'lazy')
            self.assertEqual(match['decoding'], 'async')

    def test_pinares_has_all_six_confirmed_amenities(self):
        import re
        expected = ['Coworking', 'Spa', 'Hi-Fi Room', 'Sauna', 'Turco', 'Skybar con jacuzzis panorámicos']
        doc = (DIST / public_route('proyectos/pinares') / 'index.html').read_text()
        amenities = re.search(r'<section class="pinares-section pinares-amenities".*?</section>', doc, re.S)[0]
        self.assertEqual(re.findall(r'<h3>(.*?)</h3>', amenities), expected)
        self.assertEqual(amenities.count('<svg '), 6)
        self.assertEqual([item['name'] for item in PINARES['amenities']['items']], expected)

    def test_pinares_home_card_includes_the_confirmed_area_range(self):
        import re
        embedded = self.docs[''].embedded
        card = re.search(r'<button[^>]+aria-label="Conocer Pinares,[^"]*"[^>]*>(.*?)</button>', embedded, re.S)[1]
        self.assertIn('<p class="cf-project-area">' + PINARES['hero_areas'] + '</p>', card)
        self.assertIn('Lofts desde 23 m² hasta 120 m²', card)
        self.assertIn('data-project-price="pinares">Desde $322.000.000', card)
        self.assertNotIn('__PINARES_AREAS__', embedded)
        icons = re.search(r'<p class="cf-project-meta cf-project-meta-icons">(.*?)</p>', card, re.S)[1]
        self.assertEqual(icons.count('<svg '), 2)
        self.assertEqual(icons.count('aria-hidden="true"'), 2)
        self.assertIn('</svg>Pereira</span>', icons)
        self.assertIn('</svg>Vivienda Turística</span>', icons)
        self.assertNotIn('__PROJECT_CITY_PINARES__', embedded)
        self.assertNotIn('__PROJECT_TYPE_PINARES__', embedded)

    @unittest.skipUnless(is_visible('proyectos/bosque'), 'Bosque temporalmente oculto; originales cubiertos por pruebas de visibilidad.')
    def test_bosque_area_price_and_cash_payment_condition(self):
        import re
        card = re.search(r'<button[^>]+aria-label="Conocer Bosque,[^"]*"[^>]*>(.*?)</button>', self.docs[''].embedded, re.S)[1]
        icons = re.search(r'<p class="cf-project-meta cf-project-meta-icons">(.*?)</p>', card, re.S)[1]
        self.assertEqual(icons.count('<svg '), 2)
        self.assertEqual(icons.count('aria-hidden="true"'), 2)
        self.assertIn('</svg>Tenjo</span>', icons)
        self.assertIn('</svg>Wellness Club</span>', icons)
        self.assertIn('data-icon="spa"', icons)
        self.assertNotIn('__PROJECT_CITY_BOSQUE__', card)
        self.assertNotIn('__PROJECT_TYPE_BOSQUE__', card)
        price = 'Precios desde $315.000.000 para pago de contado'
        area = 'Desde 23 m²'
        route = public_route('proyectos/bosque')
        document = (DIST / route / 'index.html').read_text()
        self.assertIn('<p class="project-starting-area">' + area + '</p>', document)
        self.assertIn('<p class="project-starting-price">' + price + '</p>', document)
        self.assertIn('<dt>Área</dt><dd>' + area + '</dd>', document)
        self.assertIn('<dt>Precio</dt><dd>' + price + '</dd>', document)
        embedded = self.docs[''].embedded
        self.assertIn('data-project-price="bosque">' + price, embedded)
        prices = json.loads(re.search(r'const projectPrices=(\{[^;]+\});', embedded)[1])
        areas = json.loads(re.search(r'const projectAreas=(\{[^;]+\});', embedded)[1])
        self.assertEqual(prices['bosque'], price)
        self.assertEqual(areas['bosque'], area)
        self.assertEqual(prices['pinares'], 'Desde $322.000.000')
        self.assertIn("name:'Bosque',status:'PREVENTAS',price:projectPrices.bosque", embedded)
        self.assertIn("area.textContent=projectAreas[projectRoutes[selected]]||'';area.hidden=!area.textContent", embedded)

    @unittest.skipUnless(is_visible('proyectos/bosque'), 'Bosque temporalmente oculto; enlaces cubiertos por pruebas de visibilidad.')
    def test_bosque_is_wellness_club_with_a_permanent_redirect(self):
        old = '/proyectos/bosque-tenjo-club-residencial/'
        new = '/proyectos/bosque-tenjo-wellness-club/'
        self.assertEqual(public_route('proyectos/bosque'), new.strip('/'))
        doc = self.docs[new.strip('/')]
        self.assertIn('Wellness Club', doc.meta['description'])
        document = (DIST / new.strip('/') / 'index.html').read_text()
        self.assertIn('Tenjo | Wellness Club', document)
        self.assertNotIn('Club residencial', document)
        self.assertIn('Tenjo | Wellness Club', self.docs[''].embedded)
        self.assertNotIn('Club residencial', self.docs[''].embedded)
        redirects = json.loads((DIST / 'redirects.json').read_text())
        for suffix in ['', '/', '/index.html']:
            self.assertEqual(redirects[old.rstrip('/') + suffix], new)
        self.assertIn(new, (DIST / 'sitemap.xml').read_text())
        self.assertNotIn(old, (DIST / 'sitemap.xml').read_text())

    @unittest.skipUnless(is_visible('proyectos/bosque'), 'Bosque temporalmente oculto; originales cubiertos por pruebas de visibilidad.')
    def test_bosque_has_all_five_original_gallery_images(self):
        keys = ['bosque-piscina', 'bosque-bar', 'bosque-exterior', 'bosque-loft', 'bosque-habitacion']
        route = public_route('proyectos/bosque')
        doc = self.docs[route]
        gallery = [image for image in doc.images if '/media/bosque-' in image.get('src', '')]
        self.assertEqual(len(gallery), 5)
        self.assertIn('bosque.jpg?', doc.images[0]['src'])
        for key, rendered in zip(keys, gallery):
            image = PROJECT_IMAGES[key]
            self.assertEqual(rendered['src'], '../../' + cloud_image_url(key))
            self.assertEqual(rendered['alt'], image['alt'])
            self.assertEqual(rendered['width'], str(image['width']))
            self.assertEqual(rendered['height'], str(image['height']))
            self.assertEqual(rendered['loading'], 'lazy')
            self.assertEqual(rendered['decoding'], 'async')
        page = (DIST / route / 'index.html').read_text()
        self.assertIn('href="#espacios"', page)
        self.assertIn('Imágenes conceptuales de los espacios de Bosque Wellness Club.', page)
        self.assertIn('bosque.css?v=', page)
        self.assertNotIn('__BOSQUE_GALLERY__', page)

    def test_quinta_paredes_uses_original_sunset_jpeg(self):
        route = public_route('proyectos/tuliv-quinta-paredes')
        doc = self.docs[route]
        image_path = cloud_image_url('tuliv-quinta-paredes')
        self.assertTrue(image_path.startswith('media/tuliv-quinta-paredes.jpg?v='))
        image = PROJECT_IMAGES['tuliv-quinta-paredes']
        self.assertEqual((image['width'], image['height']), (5504, 3072))
        self.assertIn('al atardecer', image['alt'])
        self.assertEqual(doc.images[0]['src'], '../../' + image_path)
        self.assertEqual(doc.images[0]['alt'], 'Fachada · Tuliv Quinta Paredes · Bogotá')
        self.assertEqual(doc.meta['og:image'], ORIGIN + '/' + image_path)
        self.assertIn('{COLLECTIVE_ASSET_BASE}../' + image_path, self.docs[''].embedded)
        self.assertTrue(any(image['src'] == '../../' + image_path for image in doc.images[1:]))
        listing = (DIST / 'proyectos/index.html').read_text()
        self.assertIn('../' + image_path, listing)

    def test_every_page_is_available_without_the_temporary_mobile_block(self):
        for route in self.routes:
            document = (DIST / route / 'index.html').read_text()
            with self.subTest(route=route):
                self.assertNotIn('data-mobile-restricted', document)
                self.assertNotIn('id="collective-mobile-notice"', document)
                self.assertNotIn('mobile-availability.css', document)
                self.assertNotIn('mobile-availability.js', document)
                self.assertNotIn('la maqueta solo puede ser visualizada en computador', document)
        for name in ['mobile-availability.css', 'mobile-availability.js']:
            self.assertFalse((DIST / 'assets' / name).exists())

    def test_magnolio_is_residential(self):
        route = public_route('proyectos/magnolio')
        self.assertEqual(route, 'proyectos/magnolio-bogota-residencial')
        doc = self.docs[route]
        self.assertIn('Residencial', doc.meta['description'])
        self.assertNotIn('Turística', doc.meta['description'])
        page = (DIST / route / 'index.html').read_text()
        self.assertIn('Bogotá | Residencial', page)
        old_route = 'proyectos/magnolio-bogota-vivienda-turistica'
        self.assertNotIn(old_route, (DIST / 'sitemap.xml').read_text())
        self.assertEqual(legacy_project_routes()[old_route], route)
        self.assertNotIn('Bogotá | Vivienda Turística', page.split('<nav class="breadcrumbs"')[0].split('<div class="hero-copy">')[-1])

    def test_discovery_files(self):
        namespace = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        sitemap = ET.parse(DIST / 'sitemap.xml')
        locations = [element.text for element in sitemap.findall('s:url/s:loc', namespace)]
        self.assertEqual(set(locations), {canonical_url(route) for route in self.routes})
        self.assertEqual(len(locations), len(self.routes))
        robots = (DIST / 'robots.txt').read_text()
        self.assertIn('User-agent: *\nAllow: /', robots)
        self.assertIn('Sitemap: ' + ORIGIN + '/sitemap.xml', robots)
        llms = (DIST / 'llms.txt').read_text()
        for url in locations:
            self.assertIn('](' + url + ')', llms)
        self.assertNotIn('proyectos/patio/', llms)
        self.assertEqual((DIST / 'favicon.svg').read_bytes(), (ROOT / 'public/favicon.svg').read_bytes())
        ET.parse(DIST / 'favicon.svg')
        legacy = Document((DIST / 'proyectos/patio/index.html').read_text())
        self.assertEqual(legacy.links['canonical'], [canonical_url('proyectos/pinares')])


class StaticServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            cls.port = sock.getsockname()[1]
        cls.process = subprocess.Popen(
            ['node', 'server.mjs'], cwd=ROOT,
            env={**os.environ, 'PORT': str(cls.port)},
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        cls.addClassCleanup(cls.stop_server)
        for _ in range(100):
            try:
                with socket.create_connection(('127.0.0.1', cls.port), timeout=.1):
                    return
            except OSError:
                if cls.process.poll() is not None:
                    raise RuntimeError(cls.process.stderr.read().decode())
                time.sleep(.05)
        raise RuntimeError('Static server did not start')

    @classmethod
    def stop_server(cls):
        cls.process.terminate()
        cls.process.communicate(timeout=5)

    def request(self, path, method='GET'):
        connection = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_every_page_and_index_redirect(self):
        routes = [''] + [entry['ruta'].removesuffix('/index.html').rstrip('/') for entry in
                         json.loads((DIST / 'paginas.json').read_text())]
        for route in routes:
            path = '/' + (route + '/' if route else '')
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 200)
                for method in ['GET', 'HEAD']:
                    status, headers, body = self.request(path + 'index.html?source=test', method)
                    self.assertEqual(status, 308)
                    self.assertEqual(headers['Location'], path + '?source=test')
                    self.assertFalse(body)
                if route:
                    self.assertEqual(self.request(path.rstrip('/'))[0], 308)
        self.assertEqual(self.request('/nonexistent/index.html')[0], 404)

    def test_served_discovery_and_social_assets(self):
        for path, content_type in [
            ('/sitemap.xml', 'application/xml'), ('/robots.txt', 'text/plain'),
            ('/llms.txt', 'text/plain'), ('/favicon.svg', 'image/svg+xml'),
            ('/assets/maua.jpg', 'image/jpeg'),
        ]:
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertTrue(headers['Content-Type'].startswith(content_type))
                self.assertTrue(body)

    def test_project_legacy_urls_redirect_directly_and_preserve_query(self):
        aliases = legacy_project_routes()
        for old, new in aliases.items():
            if new == public_route('proyectos/bosque'):
                continue
            for suffix in ['', '/', '/index.html']:
                for method in ['GET', 'HEAD']:
                    with self.subTest(old=old, suffix=suffix, method=method):
                        status, headers, body = self.request('/' + old + suffix + '?utm_source=old', method)
                        self.assertEqual(status, 301)
                        self.assertEqual(headers['Location'], '/' + new + '/?utm_source=old')
                        self.assertFalse(body)
            self.assertEqual(self.request('/' + new + '/')[0], 200)

    def test_hidden_project_and_its_aliases_redirect_temporarily_without_serving_content(self):
        for route in ['bosque', 'bosque-tenjo-wellness-club', 'bosque-tenjo-club-residencial']:
            for suffix in ['', '/', '/index.html']:
                for method in ['GET', 'HEAD']:
                    with self.subTest(route=route, suffix=suffix, method=method):
                        status, headers, body = self.request('/proyectos/' + route + suffix + '?from=old', method)
                        self.assertEqual(status, 302)
                        self.assertEqual(headers['Location'], '/proyectos/')
                        self.assertEqual(headers['Cache-Control'], 'no-store')
                        self.assertEqual(headers['X-Robots-Tag'], 'noindex')
                        self.assertFalse(body)
        for image in ['/assets/bosque.jpg', '/media/bosque.jpg', '/media/bosque-home.jpg', '/media/bosque-piscina.jpg']:
            self.assertEqual(self.request(image)[0], 404)


if __name__ == '__main__':
    unittest.main(verbosity=2)
