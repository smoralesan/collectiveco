"""Original, unmodified images supplied for the Bosque project page."""
from html import escape
from image_assets import PROJECT_IMAGES

GALLERY = [
    ('bosque-piscina', 'Piscina y jacuzzis'),
    ('bosque-bar', 'Zona social y bar'),
    ('bosque-exterior', 'Arquitectura y entorno'),
    ('bosque-loft', 'Loft de doble altura'),
    ('bosque-habitacion', 'Habitación con balcón'),
]


def render_bosque_gallery(image_url):
    figures = []
    for index, (key, caption) in enumerate(GALLERY):
        image = PROJECT_IMAGES[key]
        css = 'bosque-gallery-featured' if index == 0 else ''
        figures.append(
            f'<figure class="{css}"><img src="{escape(image_url(key), quote=True)}" '
            f'alt="{escape(image["alt"], quote=True)}" width="{image["width"]}" '
            f'height="{image["height"]}" loading="lazy" decoding="async">'
            f'<figcaption>{escape(caption)}</figcaption></figure>'
        )
    return (
        '<p class="bosque-gallery-intro">Imágenes conceptuales de los espacios '
        'de Bosque Wellness Club.</p><div class="bosque-gallery">'
        + ''.join(figures) + '</div>'
    )
