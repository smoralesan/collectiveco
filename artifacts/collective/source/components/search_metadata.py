"""Shared metadata and discovery output for the static public site."""
import html
import json
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET
from project_routes import public_route
from image_assets import cloud_image_url

# Verified against the deployment configuration, not the private preview host.
ORIGIN = 'https://collective-developers.replit.app'
SITE_NAME = 'COLLECTIVE Developers'
HOME_TITLE = 'COLLECTIVE Developers | Desarrollo inmobiliario en Colombia'
HOME_DESCRIPTION = (
    'Desarrollo inmobiliario en Colombia: conoce los proyectos, la trayectoria y '
    'el Método Collective, que integra lugar, personas, arquitectura y operación.'
)


def canonical_url(route=''):
    route = public_route(route)
    return ORIGIN + '/' + (route.strip('/') + '/' if route.strip('/') else '')


def metadata_head(route, title, description, *, image='maua', image_alt=None,
                  include_document_metadata=False):
    escape = lambda value: html.escape(str(value), quote=True)
    image_url = ORIGIN + '/' + (cloud_image_url(image) or 'assets/' + (image or 'maua') + '.jpg')
    tags = [
        f'<link rel="canonical" href="{escape(canonical_url(route))}">',
        '<link rel="icon" type="image/svg+xml" href="/favicon.svg">',
    ]
    if include_document_metadata:
        tags += [f'<title>{escape(title)}</title>',
                 f'<meta name="description" content="{escape(description)}">']
    for name, value in [
        ('og:title', title), ('og:description', description),
        ('og:url', canonical_url(route)), ('og:type', 'website'),
        ('og:site_name', SITE_NAME), ('og:locale', 'es_CO'),
        ('og:image', image_url),
        ('og:image:alt', image_alt or 'MAUA · Portafolio COLLECTIVE Developers'),
    ]:
        tags.append(f'<meta property="{name}" content="{escape(value)}">')
    for name, value in [
        ('twitter:card', 'summary_large_image'), ('twitter:title', title),
        ('twitter:description', description), ('twitter:image', image_url),
        ('twitter:image:alt', image_alt or 'MAUA · Portafolio COLLECTIVE Developers'),
    ]:
        tags.append(f'<meta name="{name}" content="{escape(value)}">')
    return '\n'.join(tags)


def breadcrumb_head(trail):
    data = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': position, 'name': name,
             'item': canonical_url(route)}
            for position, (route, name) in enumerate(trail, 1)
        ],
    }
    # Escape HTML delimiters without corrupting JSON or accented page names.
    encoded = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return '<script type="application/ld+json">' + encoded + '</script>'


def write_discovery(target, pages, plain):
    public = Path(__file__).resolve().parents[2] / 'public'
    shutil.copy2(public / 'favicon.svg', target / 'favicon.svg')
    namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', namespace)
    root = ET.Element(f'{{{namespace}}}urlset')
    for route in ['', *[page['route'] for page in pages]]:
        entry = ET.SubElement(root, f'{{{namespace}}}url')
        ET.SubElement(entry, f'{{{namespace}}}loc').text = canonical_url(route)
    ET.ElementTree(root).write(target / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    # Preserve the site's allow-all policy; the sitemap uses the same origin.
    (target / 'robots.txt').write_text(
        'User-agent: *\nAllow: /\nSitemap: ' + ORIGIN + '/sitemap.xml\n', encoding='utf-8')
    lines = [
        '# COLLECTIVE Developers', '', '> ' + HOME_DESCRIPTION, '',
        'El portafolio conserva los créditos de cada era. Los datos comerciales '
        'pendientes no deben interpretarse como disponibilidad confirmada.', '',
        '## Páginas públicas', '',
        f'- [Inicio]({canonical_url()}): {HOME_DESCRIPTION}',
    ]
    for page in pages:
        lines.append(f'- [{plain(page["title"])}]({canonical_url(page["route"])}): '
                     + page.get('search_description', page['intro']))
    (target / 'llms.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
