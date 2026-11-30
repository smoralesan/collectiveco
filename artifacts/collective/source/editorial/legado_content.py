"""Decorative, inline icons for Legado; original text and anchors stay intact."""

ICONS = {
    'edificio-vivo': '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1Z"/><path d="M9 21v-8h6v8"/>',
    'entregar': '<circle cx="8" cy="8" r="5"/><path d="m11.5 11.5 9 9M16 16l3-3M19 19l3-3"/>',
    'libro-de-vida': '<path d="M12 7v14m0-14C9 4 5 4 2 5v15c4-1 7-1 10 1 3-2 6-2 10-1V5c-3-1-7-1-10 2Z"/>',
    'cuidado': '<path d="M2 17h3l4 4h8l5-6a2 2 0 0 0-3-2l-3 3h-4M5 17v-4h6a2 2 0 0 1 0 4H9"/><path d="M12 4c-2-3-6-1-5 2 1 2 5 4 5 4s4-2 5-4c1-3-3-5-5-2Z"/>',
    'aprendizaje': '<path d="M20 7a8 8 0 0 0-13-3L3 8m0-5v5h5M4 17a8 8 0 0 0 13 3l4-4m0 5v-5h-5"/>',
}


def icon(key):
    return (f'<svg class="legado-icon" data-legado-icon="{key}" viewBox="0 0 24 24" '
            f'width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            f'{ICONS[key]}</svg>')


def render_legado_article(markup):
    markup = markup.replace('class="article-wrap"', 'class="article-wrap legado-wrap"', 1)
    for key in ICONS:
        markup = markup.replace(f'<section id="{key}"><h2>', f'<section id="{key}" class="legado-section"><h2>{icon(key)}', 1)
        markup = markup.replace(f'<a href="#{key}">', f'<a href="#{key}">{icon(key)}', 1)
    return markup
