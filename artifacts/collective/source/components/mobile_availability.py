"""Temporary, shared mobile notice for every public page."""
from pathlib import Path
import hashlib
import html

BASE = Path(__file__).resolve().parent
NOTICE = '''<main id="collective-mobile-notice" aria-labelledby="collective-mobile-notice-title">
<div class="collective-mobile-notice-content">
<p class="collective-mobile-notice-brand">COLLECTIVE<span>Developers</span></p>
<p class="collective-mobile-notice-label">EXPERIENCIA MÓVIL</p>
<h1 id="collective-mobile-notice-title">Estamos preparando la experiencia móvil.</h1>
<p>Disponible a partir del <time datetime="2026-12-05T00:00:00-05:00">5 de diciembre de 2026</time>.</p>
<p class="collective-mobile-notice-help">Mientras tanto, puedes visitar el sitio desde un computador.</p>
</div>
</main>'''


def add_mobile_notice(document, asset_prefix):
    tags = []
    for name in ['mobile-availability.css', 'mobile-availability.js']:
        version = hashlib.sha256((BASE / name).read_bytes()).hexdigest()[:12]
        url = html.escape(asset_prefix + name + '?v=' + version, quote=True)
        tags.append(f'<link rel="stylesheet" href="{url}">' if name.endswith('.css')
                    else f'<script src="{url}"></script>')
    # The script runs in the head to release the notice before the first paint
    # after the deadline. The initial attribute prevents a mobile content flash.
    document = document.replace('<html ', '<html data-mobile-restricted ', 1)
    document = document.replace('</head>', ''.join(tags) + '</head>', 1)
    document = document.replace('<body>', '<body>' + NOTICE, 1)
    document = document.replace("script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline'")
    return document.replace("style-src 'unsafe-inline'", "style-src 'self' 'unsafe-inline'")
