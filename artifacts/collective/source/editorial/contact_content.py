"""Hablemos (/hablemos/) and Tengo un lote (/tengo-un-lote/) main content.

render_contact_article(kind, projects, link) returns the article markup only;
header, hero (with the single H1) and footer belong to the generator.
"""
import html
import json
from pathlib import Path

PROJECT_LOCATIONS = json.loads((Path(__file__).parent / 'project-locations.json').read_text())['projects']

E = lambda value: html.escape(str(value if value is not None else ''), quote=True)

CITIES = [
    {'id': 'bogota', 'name': 'Bogotá'},
    {'id': 'pereira', 'name': 'Pereira'},
    {'id': 'tenjo', 'name': 'Tenjo'},
]
EMAIL = 'juan.rojas@collectivedevelopers.co'


def _field(name, label, *, kind='text', required=True, hint='', attrs='', autocomplete=''):
    req = ' required aria-required="true"' if required else ''
    tag = '<span class="cx-required" aria-hidden="true">*</span>' if required else '<span class="cx-optional">Opcional</span>'
    hint_id = f'cx-{name}-hint'
    described = f'{hint_id} cx-{name}-error' if hint else f'cx-{name}-error'
    hint_html = f'<span class="cx-hint" id="{hint_id}">{hint}</span>' if hint else ''
    auto = f' autocomplete="{autocomplete}"' if autocomplete else ''
    placeholders={'name':'Tu nombre y apellidos','email':'Ej.: nombre@correo.com','phone':'Incluye el indicativo','city':'Ciudad o municipio','message':'Cuéntanos qué necesitas o qué te gustaría conocer.','landLocation':'Municipio, vereda o barrio'}
    placeholder=f' placeholder="{E(placeholders[name])}"' if name in placeholders else ''
    if kind == 'textarea':
        control = f'<textarea id="cx-{name}" name="{name}" rows="5"{req}{auto}{placeholder} aria-describedby="{described}"{attrs}></textarea>'
    else:
        control = f'<input id="cx-{name}" name="{name}" type="{kind}"{req}{auto}{placeholder} aria-describedby="{described}"{attrs}>'
    return (f'<div class="cx-field" data-field="{name}"><label for="cx-{name}">{label}{tag}</label>'
            f'{control}{hint_html}<span class="cx-error" id="cx-{name}-error" aria-live="polite"></span></div>')


def _select(name, label, options, *, required=False, hint='', descriptions=None):
    req = ' required aria-required="true"' if required else ''
    tag = '<span class="cx-required" aria-hidden="true">*</span>' if required else '<span class="cx-optional">Opcional</span>'
    opts = ''.join(f'<option value="{E(v)}" data-description="{E((descriptions or {}).get(v,""))}">{E(t)}</option>' for v, t in options)
    hint_html = f'<span class="cx-hint" id="cx-{name}-hint">{hint}</span>' if hint else ''
    described = (f'cx-{name}-hint ' if hint else '') + f'cx-{name}-error'
    return (f'<div class="cx-field" data-field="{name}"><label for="cx-{name}">{label}{tag}</label>'
            f'<div class="cx-select"><select id="cx-{name}" name="{name}"{req} aria-describedby="{described}">{opts}</select></div>'
            f'{hint_html}<span class="cx-error" id="cx-{name}-error" aria-live="polite"></span></div>')


def _project_meta(p):
    return f'{p.get("city") or "Ciudad por confirmar"} | {p.get("project_type") or "Tipo por confirmar"}'


def _atlas(projects, link):
    groups = []
    data = []
    cities = [city for city in CITIES if any(p.get('city')==city['name'] for p in projects)]
    for city in cities:
        members = [p for p in projects if p.get('city') == city['name']]
        if not members:
            continue
        items = []
        for p in members:
            status = p.get('menu_status', p.get('status', ''))
            location=PROJECT_LOCATIONS.get(p['route'],{})
            located='latitude' in location and 'longitude' in location
            key=p['route'].split('/')[-1]
            address=location.get('address','Ubicación pendiente de confirmación')
            actions=(f'<button type="button" data-project-focus="{E(key)}">Ver en el mapa</button>'
                     f'<a href="{E(location["maps_url"])}" target="_blank" rel="noopener noreferrer">Google Maps <span aria-hidden="true">↗</span><span class="cx-sr-only"> (nueva pestaña)</span></a>') if located else '<span class="cx-location-pending">Aún sin marcador confirmado</span>'
            items.append(
                f'<li data-atlas-project="{E(key)}"><a href="{E(link(p["route"]))}" data-project-link>'
                f'<span class="cx-atlas-name project-name">{E(p["name"])}</span>'
                f'<span class="cx-atlas-meta">{E(_project_meta(p))}</span>'
                f'<span class="cx-atlas-status cx-group-{E(p.get("group", "history"))}">{E(status)}</span></a>'
                f'<p class="cx-project-address">{E(address)}</p><div class="cx-project-actions">{actions}</div></li>')
            data.append({'id':key,'name': p['name'], 'city': city['id'], 'meta': _project_meta(p),
                         'status': status, 'href': link(p['route']), 'address':address,
                         'coords':[location['longitude'],location['latitude']] if located else None,
                         'mapsUrl':location.get('maps_url'), 'sourceType':location.get('source_type','pending')})
        count = len(members)
        groups.append(
            f'<section class="cx-atlas-city" data-city-group="{city["id"]}" aria-labelledby="cx-city-{city["id"]}">'
            f'<h3 id="cx-city-{city["id"]}"><span>{E(city["name"])}</span><small>{count:02d} {"proyecto" if count == 1 else "proyectos"}</small></h3>'
            f'<ul>{"".join(items)}</ul></section>')
    filters = ''.join(
        f'<button type="button" class="cx-filter" data-city-filter="{c["id"]}" aria-pressed="false">{E(c["name"])}</button>'
        for c in cities)
    located_count=sum(p['coords'] is not None for p in data)
    location_summary=f'{located_count} ubicaciones confirmadas'
    location_summary+=f' · {len(data)-located_count} por confirmar.' if located_count<len(data) else ' · Cada punto corresponde a un proyecto.'
    payload = json.dumps({'cities': [{'id':c['id'],'name':c['name']} for c in cities], 'projects': data}, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<section class="cx-atlas" id="mapa" aria-labelledby="cx-atlas-title">
<header class="cx-section-head"><span class="cx-kicker">01 · Dónde estamos</span>
<h2 id="cx-atlas-title">Nuestros proyectos, <em>en el mapa</em>.</h2>
<p>Explora las ubicaciones de los edificios. Selecciona una ciudad o un proyecto para acercarte, ver su dirección y abrir su ficha en Google Maps.</p></header>
<div class="cx-atlas-grid">
<div class="cx-map-frame">
<div class="cx-map-toolbar" role="toolbar" aria-label="Filtrar proyectos por ciudad">
<button type="button" class="cx-filter" data-city-filter="all" aria-pressed="true">Ver todos</button>{filters}</div>
<div class="cx-map" data-contact-map role="region" aria-label="Ubicaciones de los proyectos de Collective" aria-describedby="cx-map-note"></div>
<div class="cx-map-state" data-map-state aria-live="polite"><span class="cx-map-pulse" aria-hidden="true"></span><p>Cargando el mapa…</p></div>
<p class="cx-map-note" id="cx-map-note"><span aria-hidden="true" class="cx-dot"></span>{E(location_summary)}</p>
<p class="cx-map-selection-note" data-map-selection-note role="status" aria-live="polite">Los grupos se separan al acercar el mapa. Cada punto corresponde a una ubicación confirmada.</p>
</div>
<div class="cx-atlas-list" data-atlas-list aria-label="Proyectos por ciudad">{"".join(groups)}</div>
</div>
<script type="application/json" data-contact-atlas>{payload}</script>
</section>'''


def _status_block():
    return (f'<div class="cx-delivery" data-delivery-notice hidden><p><strong>El envío automático aún no está habilitado.</strong> '
            f'Por ahora, escríbenos directamente a '
            f'<a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>')


def _form(kind, projects, link):
    privacy = E(link('legal/politica-de-privacidad'))
    land = kind == 'land'
    common_top = (
        _field('name', 'Nombre completo', autocomplete='name', attrs=' minlength="2" maxlength="120"') +
        _field('email', 'Correo electrónico', kind='email', autocomplete='email', attrs=' maxlength="160"') +
        _field('phone', 'Teléfono', kind='tel', required=False, autocomplete='tel', attrs=' maxlength="40"', hint='Con indicativo si estás fuera de Colombia.') +
        _field('city', 'Ciudad donde vives', autocomplete='address-level2', attrs=' maxlength="80"'))
    if land:
        heading = '<span class="cx-kicker">Ofrecer un terreno</span><h2 id="cx-form-title">Cuéntanos del <em>lote</em>.</h2>'
        intro = 'Leemos cada propuesta con calma. Con estos datos podemos hacer una primera lectura del lugar antes de pedirte documentos.'
        body = (
            '<fieldset class="cx-fieldset"><legend><span>01</span>Sobre ti</legend><div class="cx-fields">' + common_top + '</div></fieldset>'
            '<fieldset class="cx-fieldset"><legend><span>02</span>Sobre el terreno</legend><div class="cx-fields">' +
            _field('landLocation', 'Ubicación del lote', hint='Municipio, vereda o barrio. No necesitamos la dirección exacta todavía.', attrs=' maxlength="200"') +
            '<div class="cx-field" data-field="landArea"><label for="cx-landArea">Área aproximada</label><div class="cx-unit">'
            '<input id="cx-landArea" name="landArea" type="number" inputmode="decimal" min="1" step="any" required aria-required="true" aria-describedby="cx-landArea-error"><span aria-hidden="true">m²</span></div>'
            '<span class="cx-error" id="cx-landArea-error" aria-live="polite"></span></div>' +
            _select('landRelationship', 'Tu relación con el lote', [('', 'Selecciona una opción'), ('propietario', 'Soy propietario'), ('copropietario', 'Soy copropietario o heredero'), ('representante', 'Represento al propietario'), ('intermediario', 'Soy intermediario o asesor'), ('otro', 'Otra relación')], required=True) +
            _select('landExpectation', 'Qué esperas del acuerdo', [('', 'Aún no lo sé'), ('venta', 'Venta del lote'), ('aporte', 'Aporte a cambio de participación'), ('asociacion', 'Asociación para desarrollar'), ('conversar', 'Prefiero conversarlo')]) +
            '</div></fieldset>'
            '<fieldset class="cx-fieldset"><legend><span>03</span>Lo que sabemos del lugar</legend><div class="cx-fields cx-fields-wide">' +
            _field('message', 'Describe el terreno', kind='textarea', hint='Uso actual, accesos, topografía, servicios, estado legal. Mínimo 10 caracteres.', attrs=' minlength="10" maxlength="4000"') +
            '</div></fieldset>')
    else:
        options = [('', 'Sin proyecto específico')] + [(p['name'], f'{p["name"]} · {p["city"]}') for p in projects]
        descriptions={p['name']:f'{_project_meta(p)} · {p.get("menu_status",p.get("status",""))}' for p in projects}
        heading = '<span class="cx-kicker">02 · Escríbenos</span><h2 id="cx-form-title">Cuéntanos qué tienes <em>en mente</em>.</h2>'
        intro = 'Déjanos tus datos y cuéntanos cómo podemos ayudarte. No necesitas elegir un proyecto para escribirnos.'
        body = (
            '<fieldset class="cx-fieldset"><legend><span>01</span>Quién escribe</legend><div class="cx-fields">' + common_top + '</div></fieldset>'
            '<fieldset class="cx-fieldset"><legend><span>02</span>De qué hablamos</legend><div class="cx-fields">' +
            _select('interest', '¿Sobre qué quieres hablar?', [('', 'Selecciona un motivo'), ('vivir', 'Vivir en un proyecto'), ('invertir', 'Invertir'), ('visita', 'Agendar una visita'), ('aliados', 'Alianzas y proveedores'), ('prensa', 'Prensa'), ('otro', 'Otro tema')]) +
            _select('project', '¿Tienes un proyecto en mente?', options,descriptions=descriptions) +
            '</div><p class="cx-selection-note" data-project-summary hidden></p><div class="cx-fields cx-fields-wide">' +
            _field('message', 'Tu mensaje', kind='textarea', hint='Mínimo 10 caracteres.', attrs=' minlength="10" maxlength="4000"') +
            '</div></fieldset>')
    return f'''<section class="cx-form-section" id="formulario" aria-labelledby="cx-form-title">
<header class="cx-section-head">{heading}<p>{intro}</p><p class="cx-required-note"><span aria-hidden="true">*</span> Campos obligatorios. El teléfono y las preferencias son opcionales.</p></header>
{_status_block()}
<noscript><p>Activa JavaScript para utilizar el formulario. También puedes escribirnos directamente a <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></noscript>
<form class="cx-form" data-contact-form novalidate method="post" action="../contacto/enviar">
<input type="hidden" name="kind" value="{"land" if land else "contact"}">
<div class="cx-honeypot" aria-hidden="true"><label for="cx-website">Sitio web</label><input id="cx-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
{body}
<div class="cx-consent" data-field="consent"><input id="cx-consent" name="consent" type="checkbox" required aria-required="true" aria-describedby="cx-consent-error">
<label for="cx-consent">Autorizo a Collective Developers a tratar mis datos para responder esta {"propuesta" if land else "consulta"}, según la <a href="{privacy}">política de privacidad</a>.</label>
<span class="cx-error" id="cx-consent-error" aria-live="polite"></span></div>
<div class="cx-submit-row"><button type="submit" class="cx-submit"><span class="cx-submit-label">{"Enviar propuesta" if land else "Enviar mensaje"}</span><span class="cx-submit-line" aria-hidden="true"></span></button>
<p class="cx-status" role="status" aria-live="polite" data-form-status></p></div>
</form></section>'''


def _aside(kind, link):
    if kind == 'land':
        return f'''<aside class="cx-aside" aria-label="Cómo leemos un terreno">
<span class="cx-kicker">Antes de escribir</span>
<ol class="cx-steps"><li><strong>Lectura del lugar.</strong><span>Revisamos ubicación, área y contexto para saber si el lote conversa con lo que hacemos.</span></li>
<li><strong>Primera conversación.</strong><span>Si vemos potencial, te contactamos para entender expectativas y tiempos.</span></li>
<li><strong>Documentos y visita.</strong><span>Solo entonces pedimos certificados y caminamos el terreno contigo.</span></li></ol>
<p class="cx-aside-note">No pedimos archivos en este paso. Prefiero escribir directo: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<a class="cx-cross" href="{E(link('hablemos'))}"><span class="cx-kicker">Otra conversación</span><strong>¿Buscas un lugar para vivir o invertir?</strong><span class="cx-cross-go">Ir a Hablemos</span></a>
</aside>'''
    return f'''<aside class="cx-aside" aria-label="Otras formas de contacto">
<span class="cx-kicker">Directo</span>
<p class="cx-aside-lead">Si prefieres el correo, escribe a <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p class="cx-aside-note">Visitamos los proyectos con cita previa. Cuéntanos cuál te interesa y coordinamos.</p>
<a class="cx-cross" href="{E(link('tengo-un-lote'))}"><span class="cx-kicker">¿Tienes un terreno?</span><strong>Lo leemos con el mismo cuidado con el que diseñamos.</strong><span class="cx-cross-go">Ofrecer un lote</span></a>
</aside>'''


def render_contact_article(kind, projects, link):
    kind = 'land' if kind == 'land' else 'contact'
    form_block = f'<div class="cx-form-grid">{_form(kind, projects, link)}{_aside(kind, link)}</div>'
    inner = (_atlas(projects, link) + form_block) if kind == 'contact' else form_block
    return f'<div class="cx-wrap cx-{kind}" data-contact-page="{kind}" data-service-root="../">{inner}</div>'
