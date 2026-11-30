import json
import html
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


class ContactPagesTests(unittest.TestCase):
    def test_home_conversation_links_open_the_matching_forms_instead_of_demo_dialogs(self):
        outer = (DIST / 'index.html').read_text()
        inner = html.unescape(re.search(r'data-srcdoc="([^"]+)"', outer).group(1))
        section = re.search(r'<section class="cf-conversation[^"]*"[^>]*>(.*?)</section>', inner).group(1)
        expected = {
            'Tengo un terreno o activo': 'tengo-un-lote/index.html#formulario',
            'Quiero explorar una inversión': 'hablemos/index.html#formulario',
        }
        links = re.findall(r'<a href="([^"]+)" data-site-route="([^"]+)">([^<]+)', section)
        self.assertEqual(len(links), 2)
        for href, route, label in links:
            self.assertEqual(href, expected[label])
            self.assertEqual(route, href)
            self.assertIn('id="formulario"', (DIST / href.split('#')[0]).read_text())
        self.assertNotIn('<button', section)
        self.assertNotIn('data-inquiry', inner)

    def test_new_pages_share_the_site_components_and_safe_form_contract(self):
        for route, kind in [('hablemos', 'contact'), ('tengo-un-lote', 'land')]:
            page = (DIST / route / 'index.html').read_text()
            self.assertEqual(page.count('<h1>'), 1)  # The separate temporary mobile notice has its own labelled heading.
            self.assertIn('data-component="SiteHeader"', page)
            self.assertIn('data-component="SiteFooter"', page)
            self.assertIn('mobile-availability.js', page)
            self.assertIn(f'data-contact-page="{kind}"', page)
            self.assertIn('method="post" action="../contacto/enviar"', page)
            self.assertIn('contact.js?v=', page)
            self.assertIn('contact.css?v=', page)
            self.assertIn("connect-src 'self'", page)
            self.assertIn('role="status" aria-live="polite"', page)
            for field in ['name', 'email', 'phone', 'city', 'message', 'consent', 'website']:
                self.assertIn(f'name="{field}"', page)
            self.assertIn('legal/politica-de-privacidad/', page)
            self.assertNotIn('pk.', page)

    def test_map_lists_all_confirmed_building_locations_with_sources(self):
        page = (DIST / 'hablemos/index.html').read_text()
        self.assertEqual(page.count('data-project-link'), 10)
        self.assertNotIn('Referencias de ciudad, no direcciones exactas.', page)
        self.assertIn('10 ubicaciones confirmadas', page)
        self.assertIn('contact-atlas.js?v=', page)
        self.assertEqual(page.count('data-project-focus='),10)
        atlas=json.loads(re.search(r'data-contact-atlas>(.*?)</script>',page).group(1))
        self.assertEqual(len(atlas['projects']),10)
        by_id={p['id']:p for p in atlas['projects']}
        self.assertEqual(by_id['pinares']['coords'],[-75.68953518072179,4.80206930903466])
        self.assertEqual(by_id['bosque']['coords'],[-74.14815758049878,4.830907945037046])
        self.assertEqual(by_id['tuliv-quinta-paredes']['coords'],[-74.0976602,4.6358308])
        self.assertEqual(by_id['savvy']['coords'],[-74.0456054,4.7018381])
        self.assertEqual(by_id['magnolio']['address'],'Calle 97 #11A-52, Bogotá')
        self.assertEqual(sum(p['sourceType']=='google_maps' for p in atlas['projects']),8)
        for project in atlas['projects']:
            self.assertEqual(len(project['coords']),2)
            self.assertTrue(project['mapsUrl'].startswith('https://www.google.com/maps/'))
            self.assertTrue(project['href'].endswith('/'))
        self.assertTrue(all('coords' not in city for city in atlas['cities']))
        self.assertIn('https://api.mapbox.com/mapbox-gl-js/v3.36.0/mapbox-gl.js', page)
        self.assertIn("worker-src 'self' blob:", page)
        self.assertIn('Wellness Club', page)
        self.assertIn('land-page', (DIST / 'tengo-un-lote/index.html').read_text())
        for field in ['landLocation', 'landArea', 'landRelationship', 'landExpectation']:
            self.assertIn(f'name="{field}"', (DIST / 'tengo-un-lote/index.html').read_text())
        routes = json.loads((DIST / 'paginas.json').read_text())
        self.assertIn('hablemos/index.html', [r['ruta'] for r in routes])
        self.assertIn('tengo-un-lote/index.html', [r['ruta'] for r in routes])

    def test_navigation_points_to_new_pages_and_map_permissions_stay_scoped(self):
        nav = json.loads((ROOT / 'source/components/navigation.json').read_text())
        self.assertEqual(next(i for i in nav['items'] if i['label'] == 'Hablemos')['route'], 'hablemos')
        for page in DIST.rglob('index.html'):
            html = page.read_text()
            if 'data-component="SiteFooter"' not in html:
                continue  # Old redirect documents have no footer.
            self.assertIn('Tengo un lote y quiero desarrollar', html)
            if page.parent not in [DIST / 'hablemos', DIST / 'proyectos/pinares-pereira-vivienda-turistica']:
                self.assertNotIn('mapbox-gl-js', html)

    def test_confirmed_delivery_years_match_map_menu_and_project_pages(self):
        page=(DIST/'hablemos/index.html').read_text()
        atlas=json.loads(re.search(r'data-contact-atlas>(.*?)</script>',page).group(1))
        by_id={p['id']:p for p in atlas['projects']}
        nav=json.loads((ROOT/'source/components/navigation.json').read_text())
        catalog={p['route']:p for p in nav['projects']}
        for slug,year in [('tuliv-el-polo','2024'),('magnolio','2023'),('tuliv-quinta-paredes','2025')]:
            self.assertEqual(by_id[slug]['status'],f'Entregado · {year}')
            self.assertEqual(catalog['proyectos/'+slug]['menu_status'],f'Entregado · {year}')
            path=(DIST/'hablemos'/by_id[slug]['href']/'index.html').resolve()
            html=path.read_text()
            self.assertIn(f'<dt>Entrega</dt><dd>{year}</dd>',html)
            self.assertIn(f'fue entregado en {year}',html)
            self.assertIn(f'Entregado en {year}',html)

    def test_tuliv_historico_and_castellana_are_in_construction(self):
        page=(DIST/'hablemos/index.html').read_text()
        atlas=json.loads(re.search(r'data-contact-atlas>(.*?)</script>',page).group(1))
        by_id={p['id']:p for p in atlas['projects']}
        nav=json.loads((ROOT/'source/components/navigation.json').read_text())
        catalog={p['route']:p for p in nav['projects']}
        for slug in ['tuliv-historico','tuliv-castellana']:
            self.assertEqual(by_id[slug]['status'],'En construcción')
            self.assertEqual(catalog['proyectos/'+slug]['menu_status'],'En construcción')
            html=(DIST/'hablemos'/by_id[slug]['href']/'index.html').resolve().read_text()
            self.assertIn('<dt>Estado</dt><dd>En construcción</dd>',html)
            self.assertIn('se encuentra en construcción',html)
            self.assertIn('En construcción.',html)
            self.assertNotIn(f'{by_id[slug]["name"]} fue entregado en',html)
        self.assertIn('seis entregados, dos en construcción y dos en preventas',(DIST/'proyectos/index.html').read_text())

    def test_pinares_has_its_confirmed_project_location(self):
        page = (DIST / 'proyectos/pinares-pereira-vivienda-turistica/index.html').read_text()
        self.assertIn('href="#ubicacion"', page)
        self.assertIn('id="ubicacion"', page)
        self.assertIn('data-latitude="4.80206930903466"', page)
        self.assertIn('data-longitude="-75.68953518072179"', page)
        self.assertIn('data-map-config="../../contacto/config"', page)
        self.assertIn('project-map.js?v=', page)
        self.assertIn('worker-src', page)
        self.assertIn("form-action 'none'", page)  # Original project demo form behavior is unchanged.
        for path in DIST.rglob('index.html'):
            if path.parent != DIST / 'proyectos/pinares-pereira-vivienda-turistica':
                self.assertNotIn('project-map.js?v=', path.read_text())


if __name__ == '__main__':
    unittest.main()
