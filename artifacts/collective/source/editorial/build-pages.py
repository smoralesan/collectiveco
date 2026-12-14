#!/usr/bin/env python3
"""Build real, independently addressable pages from the public editorial model."""
from pathlib import Path
import html,json,re,shutil,sys,posixpath,hashlib

base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base.parent/'components'))
from collective_header import render_header
from collective_footer import render_footer
from lead_form import render_lead_form
from pinares_content import MODEL as PINARES, IMAGES as PINARES_IMAGES, pinares_sections, pinares_hero, render_pinares_story
from project_metadata import metadata_html,project_info
from search_metadata import metadata_head,breadcrumb_head,canonical_url,write_discovery
from project_routes import public_route,write_redirects,legacy_project_routes
from image_assets import cloud_image_url
from bosque_content import render_bosque_gallery
from metodo_content import render_metodo_article
from legado_content import render_legado_article
from ceo_content import render_ceo_profile
from portfolio_hero import render_portfolio_hero
from project_visibility import is_visible, visible_projects, HIDDEN_PROJECTS
from philosophy import SECTIONS as PHILOSOPHY_SECTIONS, philosophy_hero, render_philosophy
from contact_content import render_contact_article
target=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base.parents[1]/'dist'
home=base.parent/'home-actual'
if not home.exists():home=base.parent
model=json.loads((base/'content.json').read_text())
assets=target/'assets';assets.mkdir(parents=True,exist_ok=True)
def copy_asset(source,destination):
    if destination.exists():
        a,b=source.stat(),destination.stat()
        if a.st_size==b.st_size and a.st_mtime_ns==b.st_mtime_ns:return
    shutil.copy2(source,destination)
for p in (home/'recursos').iterdir():
    if p.is_file():copy_asset(p,assets/p.name)
for name in ['internal.css','internal.js','pinares.css','bosque.css','metodo.css','metodo.js','contact.css','contact.js','contact-atlas.js','project-map.js','image-lightbox.css','image-lightbox.js','legado.css','ceo-profile.css']:copy_asset(base/name,assets/name)
for name in ['portfolio-hero.css','portfolio-hero.js','portfolio-cards.css']:copy_asset(base/name,assets/name)
(assets/'philosophy').mkdir(exist_ok=True)
philosophy_assets=['philosophy.css','philosophy.js','gsap.min.js','ScrollTrigger.min.js','tuliv-quinta-paredes.jpg']
for name in philosophy_assets:copy_asset(base/'philosophy'/name,assets/'philosophy'/name)
for name in ['header.css','header.js','footer.css','footer.js','lead-form.css','logo-mmscapital-footer.svg']:copy_asset(base.parent/'components'/name,assets/name)
asset_versions={name:hashlib.sha256((assets/name).read_bytes()).hexdigest()[:12] for name in ['internal.css','internal.js','header.css','header.js','footer.css','footer.js','lead-form.css','pinares.css','bosque.css','metodo.css','metodo.js']}
asset_versions.update({'philosophy/'+name:hashlib.sha256((assets/'philosophy'/name).read_bytes()).hexdigest()[:12] for name in philosophy_assets})
asset_versions.update({name:hashlib.sha256((assets/name).read_bytes()).hexdigest()[:12] for name in ['contact.css','contact.js']})
asset_versions['project-map.js']=hashlib.sha256((assets/'project-map.js').read_bytes()).hexdigest()[:12]
asset_versions['contact-atlas.js']=hashlib.sha256((assets/'contact-atlas.js').read_bytes()).hexdigest()[:12]
asset_versions.update({name:hashlib.sha256((assets/name).read_bytes()).hexdigest()[:12] for name in ['image-lightbox.css','image-lightbox.js']})
asset_versions['legado.css']=hashlib.sha256((assets/'legado.css').read_bytes()).hexdigest()[:12]
asset_versions['ceo-profile.css']=hashlib.sha256((assets/'ceo-profile.css').read_bytes()).hexdigest()[:12]
asset_versions.update({name:hashlib.sha256((assets/name).read_bytes()).hexdigest()[:12] for name in ['portfolio-hero.css','portfolio-hero.js','portfolio-cards.css']})
image_versions={p.stem:hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in assets.glob('*.jpg')}
E=lambda value:html.escape(str(value),quote=True)
def plain(value):return re.sub('<[^>]*>',' ',value).replace('  ',' ').strip()
def para(text,cls=''):return f'<p class="{cls}">{E(text)}</p>'
def parts(items):return ''.join('<h3>'+E(title)+'</h3>'+para(text) for title,text in items)
def section(key,title,body):return {'id':key,'title':title,'body':body}
def href(route):return public_route(route)+'/' if public_route(route)!=route else route.rstrip('/')+'/index.html' if route else 'index.html'
sense_routes={'light':'luz-y-materia','sound':'sonido-y-silencio','water':'agua-y-clima','nature':'paisaje-y-ecologia','art':'arte-y-orientacion'}
sense_titles={'light':'Luz y materia','sound':'Sonido y silencio','water':'Agua y clima','nature':'Paisaje y ecología','art':'Arte y orientación'}
pages=[]
def add(route,title,intro,sections,*,group='Filosofía',image='maua',related=(),project=None):
    pages.append(dict(route=route,title=title,intro=intro,sections=sections,group=group,image=image,related=list(related),project=project))
def ditems(key):return parts(model['depth'][key]['items'])
def q(key):return para(model['depth'][key]['question'],'question')

add('filosofia','Filosofía para<br>construir <em>vida.</em>',
    'Desarrollar es descubrir un lugar, reunir voluntades y construir el soporte para vidas que todavía no conocemos.',
    PHILOSOPHY_SECTIONS,related=['metodo','experiencia','legado'])

criteria=[('Relación con el barrio','¿El proyecto se integra y aporta al barrio?'),('Regreso y refugio','¿La llegada y el interior invitan a volver y sentirse a gusto?'),('Distribución y vida cotidiana','¿Los espacios permiten vivir cómodamente, sin desperdiciar área?'),('Luz','¿La iluminación acompaña bien las actividades y el descanso?'),('Silencio y privacidad acústica','¿El espacio protege del ruido no deseado?'),('Naturaleza','¿Existe una relación cotidiana y útil con la naturaleza?'),('Encuentro y elección','¿Se puede compartir con otros sin sacrificar privacidad?'),('Producto y demanda','¿La propuesta responde a un usuario y una necesidad identificados?'),('Solidez económica','¿La factibilidad ofrece un resultado atractivo con supuestos prudentes?'),('Operación y mantenimiento','¿Será razonable operar y mantener lo que estamos proponiendo?'),('Gestión del riesgo','¿Los riesgos relevantes están identificados y bien tratados?'),('Aprendizaje aplicado','¿Estamos utilizando lo aprendido y registrando lo que cambia?')]
fundamentals=[('Luz natural','Acompañar los ritmos del día y las actividades.'),('Vista significativa','Una relación con cielo, patio, vegetación o paisaje.'),('Escala humana y proporción','Dimensiones relacionadas con el cuerpo y el uso.'),('Funcionalidad cotidiana','Distribuciones, mobiliario y recorridos que funcionan.'),('Relación con la ciudad','Aportar también a quien nunca entrará al edificio.')]
add('metodo','Una visión.<br>Muchas decisiones<br>de <em>cuidado.</em>',
    'Un método para relacionar lugar, personas, mercado, diseño y operación, y conservar la intención durante el desarrollo.',[
 section('descubrir','Antes de diseñar, descubrir.',para(model['chapters']['discover']['description'],'lead')+ditems('discover')+q('discover')),
 section('reunir','Construir una voluntad colectiva.',para(model['chapters']['align']['description'],'lead')+ditems('align')+q('align')),
 section('habitar','De la función al ritual.',parts(model['depth']['inhabit']['items'][:2])+para('El programa se contrasta con escenas de uso y con una operación posible. Contemplar, conversar, cocinar, jugar y trabajar con concentración requieren condiciones distintas y libertad de elección.')),
 section('fundamentos','Cinco fundamentos espaciales.',parts(fundamentals)+para('Esta brújula espacial orienta decisiones de calidad en distintos presupuestos. Sus cinco fundamentos son distintos de los doce criterios de evaluación del método.')),
 section('cuidar','La calidad también está en lo invisible.',para(model['chapters']['care']['description'],'lead')+ditems('care')+q('care')),
 section('evaluar','Doce preguntas para revisar la propuesta.','<div class="criteria">'+''.join('<div><h3>'+E(a)+'</h3>'+para(b)+'</div>' for a,b in criteria)+'</div>'+para('La matriz v0.1 propone estas preguntas con igual peso y criterios aún no validados empíricamente. La lectura considera la etapa, el alcance, las preguntas pendientes y las exclusiones justificadas. Su promedio es orientativo y no aprueba una inversión.')),
 section('controles','Tres condiciones independientes.',parts([model['depth']['align']['items'][2]])+para('Un estado verificado requiere soporte y responsable. La revisión técnica y normativa, las condiciones jurídicas y contractuales y la factibilidad con recursos se examinan para el alcance de la siguiente etapa.')),
 ],group='Método',image='savvy',related=['filosofia','experiencia','legado'])

add('experiencia','Hacer perceptible<br><em>el mundo.</em>',
    'Luz, lluvia, viento, sonido y materia ocurren en el tiempo. La arquitectura puede recibirlos, revelarlos, filtrarlos y convertirlos en posibilidades de habitar.',[
 section('perfil-ceo','Perfil del CEO',render_ceo_profile()),
 section('presencia','Estar presentes.',parts(model['depth']['perceive']['items'][:1])+para('El diseño puede reducir interferencias y permitir que una persona note lo que sucede a su alrededor. La experiencia pertenece a cada habitante; el método propone condiciones espaciales y no resultados emocionales o terapéuticos.')),
 section('fenomenos','Relaciones que se sienten juntas.',parts(model['depth']['perceive']['items'][1:2])+para('Estas relaciones se coordinan con confort, seguridad y operación. Las posibilidades se seleccionan según el lugar y el programa; el método no prescribe una misma amenidad para todos los proyectos.')),
 section('hallazgo','El hallazgo habitable.',parts(model['depth']['perceive']['items'][2:])+q('perceive')),
 section('profundidad','Una experiencia que se descubre con el tiempo.',parts(model['depth']['inhabit']['items'][2:])+para('El cambio de hora, distancia, estación y uso puede revelar nuevas cualidades. La atención encuentra profundidad en una sombra, una proporción amable o un material que envejece con dignidad.')),
 section('dimensiones','Cinco dimensiones de la experiencia.',''.join('<h3>'+E(sense_titles[k])+'</h3>'+para(model['senses'][k]['description'])+f'<a class="read-link" href="__LINK:experiencia/{sense_routes[k]}__">Explorar {E(sense_titles[k].lower())}</a>' for k in sense_routes)),
 ],group='Experiencia',image='maua',related=['experiencia/sonido-y-silencio','experiencia/agua-y-clima','legado'])

add('legado','El edificio no se termina.<br><em>Empieza.</em>',
    'La arquitectura construye las condiciones iniciales. Quienes habitan el lugar y el paso del tiempo continúan la obra.',[
 section('edificio-vivo','Dar lugar a la apropiación.',para(model['chapters']['evolve']['description'],'lead')+para('Objetos, afectos, rutinas, vegetación y cambios de uso construyen significado. La propuesta considera materiales que acepten la pátina, espacios que puedan adaptarse y naturaleza que crezca. La identidad se conserva mientras responde al cambio.')),
 section('entregar','Entregar con intención.',para('Las pruebas, la puesta en funcionamiento y los manuales buscan transferir un lugar técnicamente resuelto y fiel a su intención. La coordinación incluye el acceso para mantener, reparar y reemplazar sistemas a lo largo del tiempo.')),
 section('libro-de-vida','El Libro de Vida.',parts(model['depth']['evolve']['items'][:1])+para('El método propone reunir origen, principios, decisiones, momentos habitables y criterios de cuidado. La existencia y el alcance de un Libro de Vida deben acreditarse en cada proyecto.')),
 section('cuidado','Cuidar la experiencia cotidiana.',para('Operación, mantenimiento y hospitalidad sostienen el uso del lugar. Los responsables, costos, reglas y recorridos de servicio se consideran desde el diseño para acompañar la vida íntima y compartida.')),
 section('aprendizaje','Cada proyecto enseña al siguiente.',parts(model['depth']['evolve']['items'][1:])+para('Aprender localmente y evolucionar de forma colectiva exige conservar el origen de cada idea y revisar cuándo puede aplicarse en otro contexto. Las nuevas versiones del método deben mostrar qué cambió y por qué.')+q('evolve')),
 ],group='Legado',image='savvy',related=['filosofia','metodo','experiencia'])

extensions={
 'light':[('Luz para cada momento','La luz natural, las tareas, la orientación, la contemplación y la noche plantean necesidades distintas. La iluminación se coordina con la arquitectura para revelar la materia y acompañar las actividades y el descanso.'),('Fachada e interiores','La fachada filtra sol, lluvia, vistas, ruido y aire. El interior relaciona proporción, tacto, temperatura, mobiliario y rutinas. Cada decisión se contrasta con clima, uso y mantenimiento.')],
 'sound':[('Transiciones que protegen','Los cambios entre calle, acceso, espacios compartidos e intimidad permiten graduar la experiencia acústica. El mapa de fuentes sonoras orienta dónde aislar, dónde conversar y dónde permitir una escucha elegida.'),('Comprobar la experiencia','La propuesta acústica requiere medición, simulación, prototipos y comprobación en obra. La coordinación con estructura e instalaciones atiende vibraciones y ruido de equipos; la operación cuida las condiciones durante el uso.')],
 'water':[('Agua, clima y refugio','Lluvia, vapor, duchas, espejos de agua o jardines húmedos son posibilidades que se estudian con arquitectura, paisaje y acústica. Cada una necesita una razón de uso y una respuesta técnica y operativa propia.'),('Probar antes de entregar','El desempeño hidráulico se contrasta con su operación: captación, almacenamiento, limpieza, seguridad y consumo. El edificio puede recibir cambios del clima conservando su condición de refugio.')],
 'nature':[('Conservar lo valioso','Antes de intervenir se estudian vegetación existente, forma del suelo, agua, clima y memoria humana. Reconocer esas relaciones ayuda a decidir dónde construir, dónde conservar y qué condiciones pueden regenerarse.'),('Naturaleza y mantenimiento','El paisaje cambia con estaciones, crecimiento y uso. Sombra, viento, biodiversidad y aromas naturales requieren decisiones de especies, acceso, agua y cuidado compatibles con la operación.')],
 'art':[('Descubrimiento e identidad','El arte puede participar de la identidad de un lugar y de cómo se descubre. La expresión particular de cada autor convive con una intención compartida y con recorridos claros.'),('Orientarse con autonomía','La señalización se coordina con iluminación, accesibilidad y seguridad. Los recorridos legibles buscan que las personas comprendan cómo llegar, compartir y retirarse con dignidad.')]
}
for key,slug in sense_routes.items():
    data=model['senses'][key]
    add('experiencia/'+slug,data['title'],data['description'],[
      section('intencion',sense_titles[key],para(data['description'],'lead')+parts(model['senseDepth'][key])),
      section('relaciones','Del fenómeno a la experiencia.',parts(extensions[key])),
      section('criterios','Criterios que trabajan juntos.','<ul>'+''.join('<li>'+E(t)+'</li>' for t in data['notes'])+'</ul>'+para(data['note'])),
      section('hallazgo','Una posibilidad abierta.',parts(model['depth']['perceive']['items'][2:])+para('La pertinencia de estas ideas se estudia para cada proyecto. Su presencia y desempeño requieren información específica y comprobación.')),
      ],group='Experiencia',image='maua' if key in ['light','water','nature'] else 'savvy',related=['experiencia',*['experiencia/'+s for s in sense_routes.values() if s!=slug][:2]])

projects=[
    ('maua','Maua','Entregado en 2019 · Origen Equanime','2019','Equanime',1,'maua'),
    ('savvy','SAVVY','Entregado en 2017 · Origen Equanime','2017','Equanime',1,'savvy'),
    ('acento','Acento','Entregado en 2019 · Origen Equanime','2019','Equanime',1,'acento'),
    ('tuliv-el-polo','Tuliv el Polo','Entregado en 2024 · Origen Movec','2024','Movec',2,None),
    ('magnolio','Magnolio','TRAYECTORIA PROFESIONAL · MOVEC S.A.S.','2023','Movec',2,None),
    ('tuliv-quinta-paredes','Tuliv Quinta Paredes','Entregado en 2025 · Origen Mutum','2025','Mutum',3,None),
    ('tuliv-historico','Tuliv Histórico','En construcción · Origen Mutum',None,'Mutum',3,None),
    ('tuliv-castellana','Tuliv Castellana','En construcción · Origen Mutum',None,'Mutum',3,None),
    ('bosque','Bosque','PREVENTAS',None,None,None,'bosque'),
    ('pinares','Pinares','PREVENTAS',None,None,None,'patio'),
]
projects=[project for project in projects if is_visible('proyectos/'+project[0])]
projects.sort(key=lambda project:project[2]!='PREVENTAS')
for slug,name,status,year,era,note,image in projects:
    image=project_info('proyectos/'+slug).get('image')
    construction=status.startswith('En construcción')
    if slug=='magnolio':
        sections=[
            section('proyecto','Visión estratégica, del lote a la entrega',
                para('Magnolio es un proyecto residencial desarrollado por MOVEC S.A.S. en Bogotá.','lead')
                +f'<dl class="project-meta"><div><dt>Proyecto</dt><dd>Magnolio</dd></div><div><dt>Entrega</dt><dd>2023</dd></div><div><dt>Trayectoria</dt><dd>MOVEC S.A.S.<sup>{note}</sup></dd></div></dl>'
                +para('Juan Felipe Rojas estuvo a cargo de la dirección estratégica del proyecto. Su intervención comprendió la identificación y gestión del lote, la conceptualización del producto inmobiliario y el acompañamiento estratégico a lo largo de su desarrollo, construcción y entrega.')
                +para('Esta experiencia integra la visión inicial del proyecto con el seguimiento de su materialización, reconociendo el trabajo de los equipos y profesionales que participaron en cada etapa.')),
            section('credito','Créditos del proyecto',
                '<dl class="project-meta"><div><dt>Desarrollo</dt><dd>MOVEC S.A.S.</dd></div><div><dt>Dirección estratégica del proyecto</dt><dd>Juan Felipe Rojas</dd></div></dl>'
                +para('Magnolio se presenta como referencia de la trayectoria profesional de Juan Felipe Rojas. Su inclusión en este sitio no atribuye a Collective Developers el desarrollo o la ejecución del proyecto.')
                +f'<a class="read-link" href="#era-{note}">Leer crédito {era}<sup>{note}</sup></a>')
        ]
    elif note:
        origin=f'{name} fue entregado en {year} y tiene su origen en {era}.' if year else f'{name} tiene su origen en {era}.'
        if construction:
            origin=f'{name} se encuentra en construcción y tiene su origen en {era}.'
        project_fact='<div><dt>Estado</dt><dd>En construcción</dd></div>' if construction else f'<div><dt>Entrega</dt><dd>{year or "Por confirmar"}</dd></div>'
        credit=f'El proyecto {name} fue desarrollado por la compañía Movec SAS, de la cual Juan Felipe Rojas fue socio activo. El crédito aquí descrito se sitúa dentro de su experiencia certificable.' if era=='Movec' else f'Este proyecto tiene su origen en {era}. Cada proyecto conserva la atribución y el alcance de participación descritos en su crédito de trayectoria.'
        sections=[section('proyecto','Un proyecto en construcción.' if construction else 'Un proyecto de nuestra trayectoria.',para(origin+' La atribución se conserva en su crédito de trayectoria.','lead')+f'<dl class="project-meta"><div><dt>Proyecto</dt><dd>{E(name)}</dd></div>{project_fact}<div><dt>Origen</dt><dd>{era}<sup>{note}</sup></dd></div></dl>'+para('El equipo de arquitectura, las áreas y los demás datos se incorporarán con la ficha confirmada del proyecto.')),
                  section('credito','La experiencia conserva su origen.',para(credit)+f'<a class="read-link" href="#era-{note}">Leer crédito {era}<sup>{note}</sup></a>')]
    elif slug=='pinares':
        sections=pinares_sections()
    elif status=='PREVENTAS':
        city=project_info('proyectos/'+slug)['city']
        commercial=project_info('proyectos/'+slug)
        commercial_details=''.join(f'<div><dt>{label}</dt><dd>{E(commercial[key])}</dd></div>' for key,label in [('area_label','Área'),('price_label','Precio')] if commercial.get(key))
        sections=[section('propuesta','Una nueva forma de habitar.',para(f'{name} es un proyecto en preventas en {city}.','lead')+f'<dl class="project-meta"><div><dt>Ciudad</dt><dd>{E(city)}</dd></div><div><dt>Estado</dt><dd>PREVENTAS</dd></div>{commercial_details}</dl>'+para('El arquitecto, las características, las tipologías, las fechas y los demás detalles comerciales se incorporarán con la información confirmada del proyecto.')),
                  section('informacion','Información antes de decidir.',para('La ficha comercial deberá reunir la descripción confirmada, la ubicación, el equipo, los planos, las tipologías, las condiciones y los documentos aplicables. La disponibilidad y las condiciones de adquisición se publicarán cuando estén confirmadas. Esta versión del sitio no recibe reservas.'))]
    else:
        sections=[section('propuesta','Un proyecto en construcción.',para('Pinares es un proyecto en construcción en Pereira.','lead')+para('Pinares se presenta en Pereira como Vivienda Turística. El arquitecto, las áreas, los precios, el avance y la fecha de entrega se incorporarán con información confirmada.')),
                  section('unidades-disponibles','Unidades disponibles.','<div class="availability">'+para('El inventario real del proyecto aún no se ha incorporado.','lead')+para('Aquí se consultarán tipologías, áreas, estado de cada unidad, planos y condiciones comerciales cuando se disponga de información confirmada. La disponibilidad y los precios se publicarán cuando estén confirmados.')+'</div>')]
    if slug=='bosque':
        sections.insert(1,section('espacios','Espacios de Bosque Wellness Club.','__BOSQUE_GALLERY__'))
    add('proyectos/'+slug,name,status,sections,group='Proyectos',image=image,project={'slug':slug,'name':name,'status':status,'note':note,'era':era},related=['proyectos',*['proyectos/'+p[0] for p in projects if p[0]!=slug][:2]])
    info=project_info('proyectos/'+slug)
    facts=[name]
    if info.get('project_type'):facts.append(info['project_type'])
    if info.get('city'):facts.append('en '+info['city'])
    summary=' · '.join(facts)+'. '
    summary+=f'Entregado en {year}. ' if year else 'En construcción. ' if construction else 'En preventas. ' if status=='PREVENTAS' else ''
    summary+=f'Conoce este proyecto con origen en {era} y sus créditos de trayectoria.' if era else 'Consulta la propuesta y la información confirmada del proyecto.'
    pages[-1]['search_description']=PINARES['description'] if slug=='pinares' else summary
add('proyectos','Distintas formas<br>de <em>habitar.</em>',
    'Diez proyectos: seis entregados, dos en construcción y dos en preventas. Una trayectoria de lugares, ciudades y autores que construyen experiencia colectiva.',[
 section('seleccion','Una selección del portafolio.',para('Encuentra tu próxima forma de habitar. Descubre Bosque, un Wellness Club en Tenjo, y Pinares, vivienda turística en Pereira, ambos en preventas. Conoce también los proyectos que dan origen a nuestra experiencia: MAUA, SAVVY, Acento, Tuliv el Polo, Magnolio, Tuliv Quinta Paredes, Tuliv Histórico y Tuliv Castellana.','lead')+para('Las imágenes, fechas y datos técnicos pendientes se incorporarán a cada ficha cuando estén confirmados.')),
 section('trayectoria','Cada proyecto conserva su crédito.',para('Equanime¹, Movec² y Mutum³ forman parte de nuestros orígenes. Collective⁴ representa el presente. La atribución específica y el alcance de participación acompañan a cada proyecto.')+'<a class="read-link" href="#era-1">Conocer nuestros orígenes</a>')
 ],group='Proyectos',image='maua',related=['proyectos/'+p[0] for p in projects])
if not is_visible('proyectos/bosque'):
    pages[-1]['intro']='Nueve proyectos: seis entregados, dos en construcción y uno en preventas. Una trayectoria de lugares, ciudades y autores que construyen experiencia colectiva.'
    pages[-1]['sections'][0]['body']=pages[-1]['sections'][0]['body'].replace('Bosque, un Wellness Club en Tenjo, y Pinares, vivienda turística en Pereira, ambos en preventas.', 'Pinares, vivienda turística en Pereira, en preventas.')

add('hablemos','Hablemos.<br><em>Empecemos por una idea.</em>',
    'Un proyecto, una pregunta o una posibilidad. Queremos conocerte y conversar sobre lo que podemos construir juntos.',
    [],group='Hablemos',image=None,related=['tengo-un-lote','proyectos'])
add('tengo-un-lote','Tengo un lote.<br><em>Quiero desarrollar.</em>',
    'Cada lugar tiene posibilidades propias. Cuéntanos sobre tu terreno para iniciar una conversación con el equipo de COLLECTIVE.',
    [],group='Hablemos',image=None,related=['hablemos','metodo'])

from legal_documents import legal_documents
pages.extend(legal_documents())
by_route={p['route']:p for p in pages}
def build(page):
    legal=page.get('legal',False)
    contact=page['route'] in ['hablemos','tengo-un-lote']
    route=page['route'];out=target/public_route(route)/'index.html';out.parent.mkdir(parents=True,exist_ok=True)
    rel=lambda path:posixpath.relpath(path,route)
    link=lambda dest:rel(href(dest))+('/' if href(dest).endswith('/') else '')
    image_url=lambda key:rel(cloud_image_url(key)) if cloud_image_url(key) else rel('assets/'+key+'.jpg')+'?v='+image_versions[key]
    asset_url=lambda name:rel('assets/'+name)+'?v='+asset_versions[name]
    a=lambda dest,label,cls='':f'<a class="{cls}" href="{E(link(dest))}">{E(label)}</a>'
    site_header=render_header(page=route,link=link,logo=rel('assets/logo-collective.svg'),images={p['image']:image_url(p['image']+'-menu' if p['image']+'-menu' in image_versions else p['image']) for p in json.loads((base.parent/'components/navigation.json').read_text())['projects'] if p['image']})
    image_credits={'maua':'MAUA · Equanime¹ · 2019','savvy':'SAVVY · Equanime¹ · 2017','acento':'Acento · Equanime¹ · 2019'}
    credits='Imagen de portafolio · '+image_credits[page['image']] if page['image'] in image_credits else 'Imagen del proyecto por incorporar' if page['image'] is None else 'Imagen conceptual · Bosque · Tenjo' if page['image']=='bosque' else 'Imagen conceptual · Pinares · Pereira'
    if page['image']=='tuliv-el-polo':credits='Fotografía aérea · Tuliv El Polo · Bogotá'
    elif page['image'] in ['tuliv-historico','tuliv-castellana','magnolio']:credits='Render de portafolio · '+plain(page['title'])
    elif page['image']=='tuliv-quinta-paredes':credits='Fachada · Tuliv Quinta Paredes · Bogotá'
    project=page['project'];presale=project and project['status']=='PREVENTAS'
    hero_cls='hero'+(' project-hero' if project else '')+(' presale' if presale else '')+(' project-hero-pending' if page['image'] is None else '')
    if route=='proyectos/pinares':hero_cls+=' pinares-hero'
    if legal:
        hero_cls='hero legal-hero'
        credits='Versión 1.0 · 29 de noviembre de 2026'
    intro=page['intro'];title=page['title'] if not project else E(page['title'])
    note=f'<a href="#era-{project["note"]}" aria-label="Crédito de origen: {project["era"]}"><sup>{project["note"]}</sup></a>' if project and project['note'] else ''
    hero_meta=metadata_html(route) if project else ''
    if route=='proyectos/magnolio':
        hero_meta=hero_meta.replace('</p>',' | Entregado en 2023</p>',1)
    hero_copy=f'<div class="hero-copy"><span class="eyebrow">{E(intro if project else "COLLECTIVE / "+page["group"])}{note}</span><h1'+(' class="project-name'+(' project-name-long' if len(page['title'])>8 else ' project-name-medium' if len(page['title'])>7 else '')+'"' if project else '')+'>'+title+'</h1>'+hero_meta+(para(intro,'hero-intro') if not project else '')+(para(credits,'image-credit') if not credits.startswith('Imagen conceptual') else '')+'</div>'
    if route=='proyectos/pinares':
        hero_copy=hero_copy.removesuffix('</div>')+pinares_hero()+'</div>'
    elif project and project_info(route).get('price_label'):
        commercial=project_info(route)
        details=(para(commercial['area_label'],'project-starting-area') if commercial.get('area_label') else '')+para(commercial['price_label'],'project-starting-price')
        hero_copy=hero_copy.removesuffix('</div>')+'<div class="project-commercial">'+details+'</div></div>'
    if route=='filosofia':hero_copy=philosophy_hero()
    if contact:
        hero_cls='hero contact-hero'
        hero_copy='<div class="hero-copy"><span class="eyebrow">COLLECTIVE / HABLEMOS</span><h1>'+title+'</h1>'+para(intro,'hero-intro')+'</div>'
        if route=='hablemos':
            hero_copy=hero_copy.removesuffix('</div>')+'<nav class="cx-hero-actions" aria-label="Ir al contenido de Hablemos"><a href="#formulario">Escribir un mensaje</a><a href="#mapa">Explorar los proyectos</a></nav></div>'
    if presale:
        form=render_lead_form(project_name=project['name'],link=link)
        hero_copy='<div class="hero-layout">'+hero_copy+form+'</div>'
    toc=''.join(f'<a href="#{s["id"]}">{E(s["title"].rstrip("."))}</a>' for s in page['sections'])
    body=''.join('<section id="'+s['id']+'"><h2>'+E(s['title'])+'</h2>'+s['body']+'</section>' for s in page['sections'])
    if route=='proyectos/bosque':
        body=body.replace('__BOSQUE_GALLERY__',render_bosque_gallery(lambda key:rel(cloud_image_url(key))))
    for other in pages:body=body.replace('__LINK:'+other['route']+'__',link(other['route']))
    def thumbnail(dest):
        other=by_route[dest]
        if not dest.startswith('proyectos/'):return ''
        if other['image'] is None:return '<div class="project-card-pending" aria-label="Imagen del proyecto por incorporar"></div>'
        image=f'<img src="{E(image_url(other["image"]))}" alt="{E(plain(other["title"]))}" loading="lazy">'
        if route=='proyectos':
            return '<span class="portfolio-card-image">'+image+'<span class="portfolio-card-overlay" aria-hidden="true"><span>Ver proyecto</span><span class="portfolio-card-arrow">↗</span></span></span>'
        return image
    related=''.join(f'<a href="{E(link(dest))}">'+thumbnail(dest)+f'<strong'+(' class="project-name"' if dest.startswith('proyectos/') else '')+'>'+E(plain(by_route[dest]['title']))+'</strong>'+(metadata_html(dest,'project-card-metadata') if dest.startswith('proyectos/') else '')+para(by_route[dest]['intro'])+'</a>' for dest in page['related'])
    hero_image=f'<img src="{E(image_url(page["image"]))}" alt="{E(credits)}" fetchpriority="high">' if page['image'] else ''
    if route=='proyectos':
        hero_cls+=' portfolio-hero'
        hero_image,hero_controls=render_portfolio_hero(image_url,link)
        hero_copy+=hero_controls
    footer=render_footer(link=link,logo=rel('assets/logo-collective.svg'))
    scope=''
    if legal:scope='Documento inicial preparado para el funcionamiento descrito. Su aplicación requiere mantener los canales de atención y las prácticas efectivas alineados con este texto.'
    legal_tools='<div class="legal-tools"><span>Información legal · Colombia</span><button type="button" data-print-legal>Imprimir o guardar como PDF</button></div>' if legal else ''
    article_markup='<div class="article-wrap"><nav class="contents" aria-label="En esta página"><span>EN ESTA PÁGINA</span>'+toc+'</nav><article class="article">'+body+'</article></div>'
    if route=='proyectos/pinares':article_markup=render_pinares_story(page['sections'],{key:rel('media/'+image['name']+'.png')+'?v='+image['version'][:12] for key,image in PINARES_IMAGES.items()},rel('contacto/config'))
    if route=='metodo':article_markup=render_metodo_article(article_markup)
    if route=='legado':article_markup=render_legado_article(article_markup)
    if route=='filosofia':
        article_markup=render_philosophy(
            page['sections'],
            lambda key:asset_url('philosophy/tuliv-quinta-paredes.jpg') if key=='tuliv-quinta-paredes' else image_url(key),
            link)
    if contact:
        article_markup=render_contact_article(
            'contact' if route=='hablemos' else 'land',
            visible_projects(),
            link)
        scope='No se realizan reservas ni se adquieren compromisos comerciales mediante estos formularios.'
    description=page.get('search_description',intro)
    project_styles=f'<link rel="stylesheet" href="{E(asset_url("pinares.css"))}">' if route=='proyectos/pinares' else ''
    if route=='proyectos/bosque':project_styles=f'<link rel="stylesheet" href="{E(asset_url("bosque.css"))}">'
    if route=='legado':project_styles=f'<link rel="stylesheet" href="{E(asset_url("legado.css"))}">'
    if route=='experiencia':project_styles=f'<link rel="stylesheet" href="{E(asset_url("ceo-profile.css"))}">'
    page_scripts=''
    if route=='proyectos':
        project_styles=''.join(f'<link rel="stylesheet" href="{E(asset_url(name))}">' for name in ['portfolio-hero.css','portfolio-cards.css'])
        page_scripts=f'<script src="{E(asset_url("portfolio-hero.js"))}" defer></script>'
    if route=='metodo':
        project_styles=f'<link rel="stylesheet" href="{E(asset_url("metodo.css"))}">'
        page_scripts=f'<script src="{E(asset_url("metodo.js"))}" defer></script>'
    if route=='filosofia':
        project_styles=f'<link rel="stylesheet" href="{E(asset_url("philosophy/philosophy.css"))}">'
        page_scripts=''.join(f'<script src="{E(asset_url("philosophy/"+name))}" defer></script>' for name in ['gsap.min.js','ScrollTrigger.min.js','philosophy.js'])
    if contact:
        project_styles=f'<link rel="stylesheet" href="{E(asset_url("contact.css"))}">'
        page_scripts=f'<script src="{E(asset_url("contact.js"))}" defer></script>'
        if route=='hablemos':
            project_styles+='<link rel="stylesheet" href="https://api.mapbox.com/mapbox-gl-js/v3.36.0/mapbox-gl.css">'
            page_scripts='<script src="https://api.mapbox.com/mapbox-gl-js/v3.36.0/mapbox-gl.js" defer></script>'+f'<script src="{E(asset_url("contact-atlas.js"))}" defer></script>'+page_scripts
    if route=='proyectos/pinares':
        project_styles+='<link rel="stylesheet" href="https://api.mapbox.com/mapbox-gl-js/v3.36.0/mapbox-gl.css">'
        page_scripts='<script src="https://api.mapbox.com/mapbox-gl-js/v3.36.0/mapbox-gl.js" defer></script>'+f'<script src="{E(asset_url("project-map.js"))}" defer></script>'
    if '<figure' in article_markup:
        project_styles+=f'<link rel="stylesheet" href="{E(asset_url("image-lightbox.css"))}">'
        page_scripts+=f'<script src="{E(asset_url("image-lightbox.js"))}" defer></script>'
    form_styles=f'<link rel="stylesheet" href="{E(asset_url("lead-form.css"))}">' if presale else ''
    scope_markup=f'<p class="scope">{E(scope)}</p>' if scope else ''
    doc=f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{E(description)}"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'none'; form-action 'none'; object-src 'none'; base-uri 'none'; frame-src 'none'"><title>{E(plain(page['title']))} | COLLECTIVE Developers</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Instrument+Serif:ital@0;1&display=swap"><link rel="stylesheet" href="{E(asset_url('internal.css'))}"><link rel="stylesheet" href="{E(asset_url('header.css'))}"><link rel="stylesheet" href="{E(asset_url('footer.css'))}">{form_styles}{project_styles}<script src="{E(asset_url('footer.js'))}" defer></script><script src="{E(asset_url('header.js'))}" defer></script><script src="{E(asset_url('internal.js'))}" defer></script>{page_scripts}</head><body><section class="{hero_cls}" aria-label="Presentación">{hero_image}{site_header}{hero_copy}</section><nav class="breadcrumbs" aria-label="Ubicación">{a('','Inicio')}<span>/</span>{a('experiencia','Experiencia')+'<span>/</span>' if route.startswith('experiencia/') else ''}<span aria-current="page">{E(plain(page['title']))}</span></nav><main>{legal_tools}{article_markup}<section class="related"><h2>Sigue explorando.</h2><div class="related-grid">{related}</div></section>{scope_markup}</main>{footer}</body></html>'''
    trail=[('', 'Inicio')]
    if route.startswith('experiencia/'):trail.append(('experiencia','Experiencia'))
    trail.append((route,plain(page['title'])))
    search_head=metadata_head(route,plain(page['title'])+' | COLLECTIVE Developers',
                              description,image=page['image'],image_alt=credits if page['image'] else None)
    doc=doc.replace('</head>',search_head+breadcrumb_head(trail)+'</head>',1)
    if route=='filosofia':doc=doc.replace('<body>','<body class="phi-page">',1)
    if contact:
        doc=doc.replace('<body>','<body class="contact-page'+(' land-page' if route=='tengo-un-lote' else '')+'">',1)
        doc=doc.replace("connect-src 'none'; form-action 'none';","connect-src 'self'; form-action 'self';",1)
    if route in ['hablemos','proyectos/pinares']:
        doc=doc.replace("connect-src 'none';","connect-src 'self';",1)
        doc=doc.replace("script-src 'self';","script-src 'self' https://api.mapbox.com;",1)
        doc=doc.replace("style-src 'self' https://fonts.googleapis.com;","style-src 'self' https://fonts.googleapis.com https://api.mapbox.com; style-src-attr 'unsafe-inline';",1)
        doc=doc.replace("img-src 'self' data:;","img-src 'self' data: blob: https://api.mapbox.com https://*.tiles.mapbox.com;",1)
        doc=doc.replace("connect-src 'self';","connect-src 'self' https://api.mapbox.com https://*.tiles.mapbox.com https://events.mapbox.com; worker-src 'self' blob:;",1)
    assert '__LINK:' not in doc
    out.write_text(doc,encoding='utf-8')
for page in pages:build(page)
# Preserve links shared before the project was named Pinares.
legacy=target/'proyectos/patio/index.html'
legacy.parent.mkdir(parents=True,exist_ok=True)
legacy.write_text("<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta http-equiv='Content-Security-Policy' content=\"default-src 'none'; base-uri 'none'; form-action 'none'\"><meta http-equiv='refresh' content='0;url=../"+public_route('proyectos/pinares').split('/')[-1]+"/'><link rel='canonical' href='"+canonical_url('proyectos/pinares')+"'><title>Pinares | COLLECTIVE Developers</title></head><body><a href='../"+public_route('proyectos/pinares').split('/')[-1]+"/'>Ver Pinares en Pereira</a></body></html>",encoding='utf-8')
(target/'paginas.json').write_text(json.dumps([{'ruta':public_route(p['route'])+'/index.html','titulo':plain(p['title']),'secciones':[s['id'] for s in p['sections']]} for p in pages],ensure_ascii=False,indent=2)+'\n')
print(f'{len(pages)} páginas internas reales generadas en {target}')
write_discovery(target,pages,plain)
write_redirects(target)
# Old project pages are never served as duplicate content. Keep small fallback
# documents for portable static exports; the Node server issues HTTP 301 first.
for old,new in legacy_project_routes().items():
    if not is_visible(old) or any(public_route(route)==new for route in HIDDEN_PROJECTS):
        continue
    destination=canonical_url(new)
    alias=target/old/'index.html'
    alias.parent.mkdir(parents=True,exist_ok=True)
    alias.write_text('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><link rel="canonical" href="'+E(destination)+'"><meta http-equiv="refresh" content="0;url=/'+E(new)+'/"><title>Proyecto trasladado | COLLECTIVE Developers</title></head><body><a href="/'+E(new)+'/">Ver proyecto</a></body></html>',encoding='utf-8')
# Remove stale generated pages, not source material, including historical aliases.
hidden_targets={public_route(route) for route in HIDDEN_PROJECTS}
hidden_paths=set(HIDDEN_PROJECTS)|hidden_targets|{old for old,new in legacy_project_routes().items() if new in hidden_targets}
for route in hidden_paths:
    (target/route/'index.html').unlink(missing_ok=True)
