"""Pinares landing content, using only the project's confirmed attributes."""
from pathlib import Path
import html,json
from project_metadata import project_info
MODEL=json.loads((Path(__file__).parent/'pinares.json').read_text())
IMAGES=json.loads((Path(__file__).parent/'pinares-images.json').read_text())
E=lambda value:html.escape(str(value),quote=True)

def icon(name):
    paths={
      'water':'<path d="M5 4c4 4-4 4 0 8m7-8c4 4-4 4 0 8m7-8c4 4-4 4 0 8M2 16c3-3 5 3 8 0s5 3 8 0 4 0 4 0M2 21c3-3 5 3 8 0s5 3 8 0 4 0 4 0"/>',
      'skybar':'<path d="M4 3h16l-8 9-8-9Zm8 9v8m-5 1h10M18 5l3-4"/>',
      'coworking':'<rect x="4" y="3" width="16" height="13" rx="1"/><path d="M4 16 1 21h22l-3-5M9 19h6"/>',
      'spa':'<path d="M12 21C4 20 2 14 3 8c5 0 8 3 9 7 1-4 4-7 9-7 1 6-1 12-9 13Zm0-6c-4-4-4-8 0-13 4 5 4 9 0 13Z"/>',
      'music':'<rect x="5" y="2" width="14" height="20" rx="1"/><circle cx="12" cy="15" r="4"/><circle cx="12" cy="6" r="1"/>',
      'heat':'<path d="M6 16c-4-4 4-6 0-11m6 11c-4-4 4-6 0-11m6 11c-4-4 4-6 0-11M3 21h18"/>',
      'purified':'<path d="M12 2S4 10 4 15a8 8 0 0 0 16 0c0-5-8-13-8-13Z"/><path d="m8 15 3 3 5-6"/>',
      'view':'<path d="M2 18 8 10l5 6 4-5 5 7M2 22h20"/><circle cx="16" cy="5" r="3"/>'
    }
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+paths[name]+'</svg>'

def heading(data):
    return '<div class="pinares-section-heading"><span class="pinares-kicker">'+E(data['kicker'])+'</span><h2>'+E(data['title'])+'</h2></div>'

def project_image(key,css_class='pinares-editorial-image'):
    image=IMAGES[key]
    return '<figure class="'+css_class+'"><img src="__PINARES_'+key.upper()+'_IMAGE__" alt="'+E(image['alt'])+'" loading="lazy" decoding="async" width="'+str(image['width'])+'" height="'+str(image['height'])+'"></figure>'

def pinares_hero():
    price=project_info('proyectos/pinares').get('price_label','')
    return '<div class="pinares-hero-story"><p class="pinares-hero-areas">'+E(MODEL['hero_areas'])+'</p><p class="pinares-hero-price">'+E(price)+'</p><p class="pinares-hero-line">'+E(MODEL['hero_line'])+'</p><p class="pinares-hero-description">'+E(MODEL['hero_copy'])+'</p></div>'

def pinares_sections():
    p=MODEL['project'];v=MODEL['view'];o=MODEL['operation'];a=MODEL['amenities'];w=MODEL['water'];i=MODEL['information']
    location=MODEL['location']
    coordinates=E(str(location['latitude'])+', '+str(location['longitude']))
    return [
      {'id':'proyecto','title':'El proyecto','body':'<div class="pinares-intro-grid">'+heading(p)+'<div class="pinares-intro-copy"><p class="pinares-lead">'+E(p['copy'])+'</p><p>'+E(p['closing'])+'</p></div></div>'+project_image('facade')},
      {'id':'vista','title':'La vista','body':'<div class="pinares-view-grid">'+project_image('terrace','pinares-project-image')+'<div class="pinares-view-copy">'+icon('view')+heading(v)+'<p>'+E(v['copy'])+'</p><p class="pinares-editorial-line">'+E(v['closing'])+'</p></div></div>'},
      {'id':'operacion-hotelera','title':'Operación hotelera','body':'<div class="pinares-operation-grid">'+heading(o)+'<div><p class="pinares-lead">'+E(o['copy'])+'</p><p>'+E(o['detail'])+'</p><a class="pinares-text-link" href="#project-lead-title">'+E(o['cta'])+'</a></div></div>'+project_image('interior')},
      {'id':'amenities','title':'Amenities','body':heading(a)+'<div class="pinares-amenities">'+''.join('<div class="pinares-amenity">'+icon(item['icon'])+'<span class="pinares-kicker">'+E(item['tag'])+'</span><h3>'+E(item['name'])+'</h3><p>'+E(item['copy'])+'</p></div>' for item in a['items'])+'</div>'},
      {'id':'agua-purificada','title':'Agua purificada','body':'<div class="pinares-water-grid"><div class="pinares-water-symbol">'+icon('purified')+'</div><div>'+heading(w)+'<p class="pinares-lead">'+E(w['copy'])+'</p><p class="pinares-editorial-line">'+E(w['closing'])+'</p></div></div>'},
      {'id':'ubicacion','title':'Ubicación','body':'<div class="pinares-location-heading">'+heading({'kicker':'UBICACIÓN','title':'Pinares, Pereira.'})+'<div><p class="pinares-lead">Encuentra el proyecto y explora su entorno.</p><p class="pinares-coordinates">Coordenadas: '+coordinates+'</p></div></div><div class="pinares-map-frame" data-project-map data-project-name="Pinares" data-project-description="Pereira · Vivienda Turística" data-latitude="'+E(location['latitude'])+'" data-longitude="'+E(location['longitude'])+'" data-map-config="__PROJECT_MAP_CONFIG__"><div class="pinares-map" data-map-canvas role="region" aria-label="Ubicación de Pinares en Pereira" aria-describedby="pinares-map-caption"></div><p class="pinares-map-status" data-map-status role="status">Cargando ubicación…</p><button class="pinares-map-reset" type="button" data-map-reset disabled>Volver a Pinares</button></div><p id="pinares-map-caption" class="pinares-map-caption">Ubicación de Pinares · Pereira, Colombia.</p><noscript><p>Activa JavaScript para explorar el mapa. Las coordenadas del proyecto aparecen arriba.</p></noscript>'},
      {'id':'informacion','title':'Conocer más','body':'<div class="pinares-contact-grid"><div>'+heading(i)+'<p>'+E(i['copy'])+'</p><a class="pinares-button" href="#project-lead-title">'+E(i['cta'])+'</a></div><div class="pinares-faq" aria-label="Preguntas sobre Pinares">'+''.join('<details><summary>'+E(q['question'])+'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M5 12h14m-7-7v14"/></svg></summary><p>'+E(q['answer'])+'</p></details>' for q in i['questions'])+'</div></div>'}
    ]

def render_pinares_story(sections,image_urls,map_config_url='../../contacto/config'):
    highlights='<ul class="pinares-highlights" aria-label="Atributos de Pinares">'+''.join('<li>'+E(value)+'</li>' for value in MODEL['highlights'])+'</ul>'
    nav='<nav class="pinares-subnav" aria-label="Explorar Pinares">'+''.join('<a href="#'+s['id']+'">'+E(s['title'])+'</a>' for s in sections)+'</nav>'
    body=''.join('<section class="pinares-section pinares-'+s['id']+'" id="'+s['id']+'">'+s['body']+'</section>' for s in sections)
    for key,url in image_urls.items():
        body=body.replace('__PINARES_'+key.upper()+'_IMAGE__',E(url))
    body=body.replace('__PROJECT_MAP_CONFIG__',E(map_config_url))
    return '<div class="pinares-landing">'+highlights+nav+body+'</div>'
