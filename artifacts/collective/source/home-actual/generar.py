#!/usr/bin/env python3
"""Rebuild the latest home and its standalone sandboxed export."""
import base64
import html
import json
from pathlib import Path
import re
import subprocess
import sys


def main():
    base = Path(__file__).resolve().parent
    delivery = base.parents[1] / 'dist'
    assets = base / 'recursos'
    components = base / 'components'
    if not components.exists():
        components = base.parent / 'components'
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(components))
    from collective_header import compile_home
    from collective_footer import compile_footer
    from search_metadata import metadata_head, HOME_TITLE, HOME_DESCRIPTION
    from project_routes import project_links
    from image_assets import home_image_url
    from mobile_availability import add_mobile_notice
    fragment = project_links(compile_footer(compile_home((base / 'plantilla.html').read_text(encoding='utf-8'))))
    pinares = json.loads((base.parent / 'editorial/pinares.json').read_text(encoding='utf-8'))
    fragment = fragment.replace('__PINARES_AREAS__', html.escape(pinares['hero_areas']))
    for token, name in [
        ('__HERO_IMAGE__', 'maua'),
        ('__SAVVY_IMAGE__', 'savvy'),
        ('__BOSQUE_IMAGE__', 'bosque-home'),
        ('__PATIO_IMAGE__', 'patio'),
        ('__ACENTO_MENU_IMAGE__', 'acento-menu'),
    ]:
        fragment = fragment.replace(token, home_image_url(name + '.jpg'))
    for token, filename in [
        ('__ALLY_PLANB_LOGO__', 'aliado-planb-logo.webp'),
        ('__ALLY_MGROUP_LOGO__', 'aliado-mgroup-logo.png'),
        ('__ALLY_AHEAD_LOGO__', 'aliado-ahead-logo.svg'),
        ('__ALLY_AHEAD_LIGHT_LOGO__', 'aliado-ahead-logo-blanco.svg'),
    ]:
        fragment = fragment.replace(token, home_image_url(filename))
    fragment = fragment.replace('__BRAND_LOGO__', 'data:image/svg+xml;base64,' + base64.b64encode((assets / 'logo-collective.svg').read_bytes()).decode())
    fragment = fragment.replace('__PROJECT_FONT__', 'data:font/woff2;base64,' + base64.b64encode((assets / 'snaga-regular.woff2').read_bytes()).decode())
    fragment = fragment.replace('font-size:10px', 'font-size:11px').replace('font-size:9px', 'font-size:11px')
    if re.search(r'__[A-Z_]+__', fragment):
        raise ValueError('Quedan recursos sin resolver en la plantilla.')
    inner = (base / 'documento-interno.html').read_text(encoding='utf-8')
    inner = inner.replace('img-src blob:', 'img-src {COLLECTIVE_ASSET_ORIGIN} blob:')
    outer = (base / 'envoltura.html').read_text(encoding='utf-8')
    outer = project_links(outer)
    # The favicon is a served brand asset, not an embedded data URL.
    outer = outer.replace('img-src blob:', "img-src 'self' blob:")
    outer = outer.replace('__SEO_HEAD__', metadata_head(
        '', HOME_TITLE, HOME_DESCRIPTION, include_document_metadata=True))
    outer = add_mobile_notice(outer, 'assets/')
    if inner.count('__FRAGMENTO__') != 1 or outer.count('__DOCUMENTO_INTERNO__') != 1:
        raise ValueError('Las envolturas de exportación no son válidas.')
    document = outer.replace('__DOCUMENTO_INTERNO__', html.escape(inner.replace('__FRAGMENTO__', fragment), quote=True))
    target = delivery
    target.mkdir(exist_ok=True)
    (target / 'index.html').write_text(document, encoding='utf-8')
    editorial = base / 'editorial'
    if not editorial.exists():
        editorial = base.parent / 'editorial'
    subprocess.run([sys.executable, str(editorial / 'build-pages.py'), str(target)], check=True)
    print(f'Home actualizado: {target / "index.html"}')


if __name__ == '__main__':
    main()
