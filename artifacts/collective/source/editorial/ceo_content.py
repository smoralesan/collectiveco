"""Executive CEO profile for the /experiencia/ page, sourced from the CV."""
from html import escape

REAL_ESTATE = [
    (
        '2020 – presente',
        'MUTUM S.A.S.',
        'Director Estratégico · Socio',
        'Estructuración de oportunidades de negocio, adquisición de lotes, análisis de escenarios financieros y dirección estratégica de proyectos residenciales y de vivienda turística con énfasis en sostenibilidad.',
        'Tuliv Quinta Paredes · Tuliv Histórico · Tuliv Castellana',
    ),
    (
        '2017 – presente',
        'MOVEC S.A.S.',
        'Director Estratégico · Socio',
        'Identificación y negociación de tierra, conceptualización de producto inmobiliario, decisiones financieras y acompañamiento estratégico hasta la construcción y entrega de proyectos residenciales, comerciales y gastronómicos.',
        'Magnolio · Tuliv el Polo · Restaurante Yardins · Restaurante Y',
    ),
    (
        '2014 – 2019',
        'Equánime S.A.S.',
        'Codirector · Socio',
        'Dirección de equipos multidisciplinarios, gestión de alianzas estratégicas, negociación con proveedores y desarrollo de proyectos residenciales diferenciadores en Bogotá.',
        'SAVVY · Acento · MAUA · Meraqui 106',
    ),
    (
        '2007 – presente',
        'Siena Construcciones S.A.',
        'Gerente y propietario',
        'Desarrollo de proyectos comerciales y vivienda de lujo en Pereira, definición de estándares de calidad, alianzas estratégicas y generación de más de 70 empleos directos.',
        'Centro Comercial IO · Casa Campestre Malabar',
    ),
]

ENGINEERING = [
    (
        '2011 – 2012',
        'Baker Hughes International',
        'Field Specialist IV · Perú y Ecuador',
        'Operaciones de evaluación de yacimientos para los principales operadores petroleros de la región, logística, gestión con clientes y formación de jóvenes ingenieros.',
    ),
    (
        '2006 – 2007',
        'Halliburton Energy Services',
        'Senior Field Professional · Angola',
        'Operaciones costa afuera de evaluación de yacimientos bajo altos estándares de seguridad industrial, calidad de servicio y coordinación de equipo local.',
    ),
    (
        '2000 – 2005',
        'Schlumberger Oilfield Services',
        'General Field Engineer · EE. UU., Escocia y Colombia',
        'Evaluación de yacimientos en pozos exploratorios, control de calidad, logística, entrenamiento de ingenieros y coordinación de equipos técnicos y especialistas.',
    ),
]


def render_ceo_profile():
    E = lambda value: escape(str(value), quote=True)
    real_estate_items = ''.join(
        f'<article class="ceo-role">'
        f'<div class="ceo-role-meta"><span class="ceo-period">{E(period)}</span>'
        f'<span class="ceo-position">{E(role)}</span></div>'
        f'<h4>{E(company)}</h4>'
        f'<p>{E(summary)}</p>'
        f'<p class="ceo-projects"><strong>Proyectos:</strong> {E(projects)}</p>'
        f'</article>'
        for period, company, role, summary, projects in REAL_ESTATE
    )
    engineering_items = ''.join(
        f'<article class="ceo-prior-item">'
        f'<span class="ceo-period">{E(period)}</span>'
        f'<h4>{E(company)}</h4>'
        f'<p class="ceo-position">{E(role)}</p>'
        f'<p>{E(summary)}</p>'
        f'</article>'
        for period, company, role, summary in ENGINEERING
    )
    return f'''<div class="ceo-profile" data-ceo-profile>
<div class="ceo-header">
  <span class="ceo-kicker">CEO · COLLECTIVE DEVELOPERS</span>
  <h3 class="ceo-name">Juan Felipe Rojas Granada</h3>
  <p class="ceo-subtitle">Ingeniero Mecánico · Especialista en Negociación · Dirección estratégica inmobiliaria</p>
  <p class="lead">Ingeniero mecánico y especialista en negociación de la Universidad de los Andes, con experiencia internacional en operaciones de evaluación de yacimientos junto a las tres mayores compañías de servicios petroleros del mundo en Estados Unidos, Colombia, Escocia, Angola, Perú y Ecuador.</p>
  <p>Emprendedor en el sector de la construcción desde 2007, enfocado en identificar oportunidades de negocio, conformar equipos multidisciplinarios, negociar tierra y gestionar alianzas estratégicas para crear proyectos sostenibles, de calidad y diferenciadores.</p>
</div>
<dl class="ceo-facts">
  <div><dt>Formación</dt><dd>Universidad de los Andes · Ingeniería Mecánica y Especialización en Negociación</dd></div>
  <div><dt>Experiencia internacional</dt><dd>EE. UU., Colombia, Escocia, Angola, Perú y Ecuador</dd></div>
  <div><dt>Idiomas</dt><dd>Español (nativo) · Inglés (fluido)</dd></div>
</dl>
<div class="ceo-block">
  <span class="ceo-block-label">TRAYECTORIA INMOBILIARIA Y CONSTRUCCIÓN</span>
  <div class="ceo-timeline">{real_estate_items}</div>
</div>
<div class="ceo-block">
  <span class="ceo-block-label">EXPERIENCIA INTERNACIONAL EN INGENIERÍA</span>
  <div class="ceo-prior-grid">{engineering_items}</div>
</div>
<div class="ceo-credentials">
  <div>
    <span class="ceo-block-label">EDUCACIÓN</span>
    <ul>
      <li><strong>2013 – 2014</strong> · Especialista en Negociación, Universidad de los Andes.</li>
      <li><strong>1995 – 1999</strong> · Ingeniero Mecánico, Universidad de los Andes (Bogotá).</li>
      <li><strong>1983 – 1994</strong> · Bachillerato, Colegio Calasanz (Pereira).</li>
    </ul>
  </div>
  <div>
    <span class="ceo-block-label">RECONOCIMIENTOS Y LOGROS</span>
    <ul>
      <li>Proyecto de grado laureado (1999): «Diseño de un Sistema de Bombeo para un Acueducto Rural».</li>
      <li>Representante al Consejo de Estudiantes por Ingeniería Mecánica, elegido por votación (1999).</li>
      <li>Miembro del capítulo de egresados de Ingeniería Mecánica de la Universidad de los Andes (2000).</li>
    </ul>
  </div>
</div>
<p class="ceo-note">La trayectoria profesional se atribuye a cada sociedad ejecutora y al rol desempeñado en cada etapa, conservando sus respectivos créditos empresariales y profesionales.</p>
</div>'''
