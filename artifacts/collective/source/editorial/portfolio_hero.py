"""The portfolio hero uses existing, original project images and attributions."""
from html import escape
from project_metadata import project_info
from project_visibility import is_visible

SLIDES = [
    ('maua', 'Imagen de portafolio · MAUA · Equanime¹ · 2019'),
    ('pinares', 'Imagen conceptual · Pinares · Pereira'),
    ('bosque', 'Imagen conceptual · Bosque · Tenjo'),
    ('tuliv-quinta-paredes', 'Fachada · Tuliv Quinta Paredes · Bogotá'),
    ('tuliv-castellana', 'Render de portafolio · Tuliv Castellana'),
    ('magnolio', 'Render de portafolio · Magnolio'),
]


def render_portfolio_hero(image_url, link):
    images, dots = [], []
    slides = [(slug,credit) for slug,credit in SLIDES if is_visible('proyectos/'+slug)]
    for index, (slug, credit) in enumerate(slides):
        project = project_info('proyectos/' + slug)
        name = escape(project['name'], quote=True)
        meta = escape(project['city'] + ' · ' + project['project_type'], quote=True)
        url = escape(image_url(project['image']), quote=True)
        destination = escape(link(project['route']), quote=True)
        source = f'src="{url}" fetchpriority="high"' if index == 0 else f'data-src="{url}" fetchpriority="low"'
        images.append(
            f'<div class="portfolio-slide{" is-active" if index == 0 else ""}" data-portfolio-slide '
            f'data-project-name="{name}" data-project-meta="{meta}" data-project-url="{destination}" '
            f'data-credit="{escape(credit, quote=True)}" role="group" aria-roledescription="diapositiva" '
            f'aria-label="{index + 1} de {len(slides)}: {name}" aria-hidden="{"false" if index == 0 else "true"}">'
            f'<img {source} alt="{escape(credit, quote=True)}" decoding="async"></div>')
        dots.append(f'<button type="button" data-portfolio-dot="{index}" aria-label="Mostrar {name}" '
                    f'aria-pressed="{"true" if index == 0 else "false"}"><span></span></button>')
    first = project_info('proyectos/' + slides[0][0])
    controls = (
        '<div class="portfolio-controls" hidden>'
        '<div class="portfolio-buttons" role="group" aria-label="Controles de la presentación">'
        '<button type="button" data-portfolio-prev aria-label="Imagen anterior">←</button>'
        f'<span class="portfolio-count" data-portfolio-count>01 / {len(slides):02d}</span>'
        '<button type="button" data-portfolio-next aria-label="Imagen siguiente">→</button>'
        '<div class="portfolio-dots" role="group" aria-label="Elegir proyecto">' + ''.join(dots) + '</div>'
        '<button type="button" data-portfolio-play aria-label="Pausar presentación" aria-pressed="false">'
        '<svg class="portfolio-pause-icon" width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M7 4v12M13 4v12"/></svg>'
        '<svg class="portfolio-play-icon" width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="m6 3 11 7-11 7Z"/></svg></button></div>'
        f'<a class="portfolio-project" data-portfolio-project href="{escape(link(first["route"]), quote=True)}">'
        f'<span><strong data-portfolio-name>{escape(first["name"])}</strong>'
        f'<span data-portfolio-meta>{escape(first["city"] + " · " + first["project_type"])}</span></span>'
        '<span class="portfolio-visit">Ver proyecto ↗</span></a></div>'
        '<p class="portfolio-status" role="status" aria-live="polite" data-portfolio-status></p>')
    return '<div class="portfolio-slides" role="group" aria-roledescription="carrusel" aria-label="Imágenes del portafolio">' + ''.join(images) + '</div>', controls
