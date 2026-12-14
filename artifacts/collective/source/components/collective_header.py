"""Shared static SiteHeader: one renderer, navigation model, stylesheet and controller."""
from pathlib import Path
import html
import json
from project_metadata import metadata_html,compile_home_metadata
from image_assets import home_image_url
from project_visibility import visible_projects

BASE = Path(__file__).resolve().parent


def render_header(*, page='', link, logo, images, embedded=False):
    """Render the shared component for internal pages and the native homepage.

    link(route) resolves a logical route to the current document's relative URL.
    embedded selects homepage-local section anchors and inline resources.
    """
    model = json.loads((BASE / 'navigation.json').read_text(encoding='utf-8'))
    eras = {era['number']: era['name'] for era in json.loads((BASE / 'footer.json').read_text(encoding='utf-8'))['eras']}
    model['projects'] = visible_projects()
    development = sum(p.get('group') == 'development' for p in model['projects'])
    history = len(model['projects']) - development
    model['project_count'] = f'{history:02d} desarrollados · {development:02d} en desarrollo'
    escape = lambda value: html.escape(str(value), quote=True)

    def anchor(route, label, *, fragment='', classes='', current=False, extra=''):
        destination = ('#' + fragment) if embedded and not route and fragment else link(route) + (('#' + fragment) if fragment else '')
        bridge = f' data-site-route="{escape(destination)}"' if embedded and route else ''
        active = ' aria-current="page"' if current else ''
        return f'<a class="{classes}" href="{escape(destination)}"{bridge}{active}{extra}>{label}</a>'

    chevron = '<svg class="collective-header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    close = '<svg class="collective-header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>'
    hamburger = '<svg class="collective-header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>'
    navigation = []
    for item in model['items']:
        route = item['route']
        selected = page == route or (route and page.startswith(route + '/'))
        if item.get('type') == 'projects':
            active = ' aria-current="page"' if selected else ''
            navigation.append(f'<button class="collective-project-toggle" type="button" id="collective-project-toggle" aria-expanded="false" aria-controls="collective-project-menu"{active}><span>{escape(item["label"])}</span>{chevron}</button>')
        else:
            navigation.append(anchor(route, escape(item['label']), fragment=item.get('anchor', ''), classes='collective-header-contact' if item.get('type') == 'contact' else '', current=selected))

    cards = []
    for index, project in enumerate(model['projects']):
        image = f'src="{escape(images[project["image"]])}"' if project["image"] else ""
        thumbnail = f'<img {image} alt="" width="480" height="270">' if project['image'] else '<span class="collective-project-pending" aria-hidden="true"><svg viewBox="0 0 480 270" fill="none"><path d="M120 270V70h150v200M270 110h90v160M120 130h150M120 190h150M170 70v200M220 70v200" stroke="currentColor" stroke-width="1"/></svg></span>'
        status=project.get('menu_status',project['status'])
        badge_class='collective-project-status'+(' collective-status-'+project['group'] if project.get('group') else '')
        era_number=project.get('era_number')
        stage_name=eras.get(era_number,'')
        stage_badge=f'<span class="collective-project-stage">{escape(stage_name)}<sup>{era_number}</sup></span>' if stage_name else ''
        body = f'{thumbnail}<span class="collective-header-project-name">{escape(project["name"])}</span>{metadata_html(project["route"],"collective-header-project-meta","span")}<span class="collective-project-footer"><small class="{badge_class}">{escape(status)}</small>{stage_badge}</span>'
        cards.append(anchor(project['route'], body, classes='collective-project-card', current=page == project['route'], extra=f' aria-label="Ver proyecto {escape(project["name"])}" data-desktop-order="{index}" data-mobile-order="{project.get("mobile_priority", index + 2)}" data-project-group="{project.get("group", "history")}"'))

    brand = anchor('', f'<img class="collective-header-logo" src="{escape(logo)}" alt="Collective Developer" width="185" height="53">', fragment='cf-home', classes='collective-header-brand')
    portfolio = anchor('proyectos', 'Ver todos los proyectos', classes='collective-header-portfolio')
    return f'''<div class="collective-header-shell" data-collective-header data-component="SiteHeader">
<header class="collective-site-header">{brand}<button type="button" class="collective-mobile-toggle" aria-expanded="false" aria-haspopup="dialog" aria-controls="collective-navigation-panel"><span>Menú</span>{hamburger}</button>
<div class="collective-navigation-panel" id="collective-navigation-panel" tabindex="-1">
<div class="collective-mobile-top">{brand}<button type="button" class="collective-mobile-close" aria-label="Cerrar menú"><span>Cerrar</span>{close}</button></div>
<div class="collective-navigation-body"><button class="collective-mobile-back" type="button"><svg class="collective-header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m14 6-6 6 6 6"/></svg>Menú principal</button>
<nav class="collective-header-nav" aria-label="Navegación principal">{''.join(navigation)}</nav>
<div class="collective-project-menu" id="collective-project-menu" role="region" aria-label="Proyectos" hidden>
<div class="collective-project-menu-heading"><span>NUESTROS PROYECTOS</span><span>{escape(model['project_count'])}</span><button type="button" class="collective-project-close" aria-label="Cerrar proyectos">{close}</button></div>
<div class="collective-project-grid">{''.join(cards)}</div>
<div class="collective-mobile-project-groups"><section aria-labelledby="collective-development-title"><h2 id="collective-development-title">En desarrollo<span>{development:02d} {"proyecto" if development==1 else "proyectos"}</span></h2><div class="collective-mobile-project-grid" data-project-list="development"></div></section>
<details class="collective-project-history"><summary><span>Trayectoria<small>{history:02d} proyectos</small></span>{chevron}</summary><div class="collective-mobile-project-grid" data-project-list="history"></div></details></div>{portfolio}
</div></div></div></header></div>'''


def header_styles():
    return (BASE / 'header.css').read_text(encoding='utf-8')


def header_script():
    return (BASE / 'header.js').read_text(encoding='utf-8')


def compile_home(fragment):
    """Inline the public homepage component; project images load by URL."""
    fragment=compile_home_metadata(fragment)
    images={key:token for key,token in [('maua','__HERO_IMAGE__'),('savvy','__SAVVY_IMAGE__'),('bosque','__BOSQUE_IMAGE__'),('patio','__PATIO_IMAGE__'),('acento','__ACENTO_MENU_IMAGE__')]}
    for project in json.loads((BASE/'navigation.json').read_text())['projects']:
        key=project['image']
        if key and key not in images:images[key]=home_image_url(key+'-menu.jpg')
    markup = render_header(page='', link=lambda route: (route + '/index.html') if route else 'index.html', logo='__BRAND_LOGO__', images=images, embedded=True)
    if fragment.count('__SITE_HEADER__') != 1:
        raise ValueError('El home debe contener una única instancia de SiteHeader.')
    return fragment.replace('__SITE_HEADER__', markup) + '\n<style data-component="SiteHeader">\n' + header_styles() + '\n</style>\n<script data-component="SiteHeader">\n' + header_script() + '\n</script>\n'
