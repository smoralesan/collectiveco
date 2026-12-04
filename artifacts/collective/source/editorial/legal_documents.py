"""Legal pages for the website's confirmed operator and current data flows."""
from pathlib import Path
import json,html
from project_visibility import is_visible
BASE=Path(__file__).resolve().parent
E=lambda x:html.escape(str(x),quote=True)
def legal_documents():
    profile=json.loads((BASE/'legal-profile.json').read_text())
    model=json.loads((BASE/'legal-content.json').read_text())
    if not is_visible('proyectos/bosque'):
        for _,_,paragraphs in model['terms']:
            for i,text in enumerate(paragraphs):
                paragraphs[i]=text.replace('Bosque se presenta como proyecto en preventas en Tenjo. ', '')
    identity='<dl class="legal-identity">'+''.join('<div><dt>'+E(label)+'</dt><dd>'+E(value)+'</dd></div>' for label,value in [('Razón social',profile['company']),('NIT',profile['nit']),('Domicilio',profile['domicile']),('Dirección',profile['address']),('Atención',profile['attention']),('Teléfono',profile['phone'] or 'Sin línea telefónica de atención')])+'<div><dt>Correo legal y protección de datos</dt><dd><a href="mailto:'+E(profile['email'])+'">'+E(profile['email'])+'</a></dd></div></dl>'
    references='<ul>'+''.join('<li><a href="'+E(source['url'])+'" rel="noopener noreferrer">'+E(source['name'])+'</a></li>' for source in model['sources'])+'</ul>'
    for key,slug,title,intro in [('terms','terminos-y-condiciones','Términos y condiciones','Reglas de uso, información inmobiliaria, atribuciones y derechos de quienes consultan el sitio.'),('privacy','politica-de-privacidad','Política de privacidad y tratamiento de datos personales','Información sobre el funcionamiento actual del sitio, sus operaciones con datos y los derechos de los titulares.')]:
        sections=[{'id':sid,'title':heading,'body':(''+identity if i==0 else '')+''.join('<p>'+E(p)+'</p>' for p in paragraphs)} for i,(sid,heading,paragraphs) in enumerate(model[key])]
        sections.append({'id':'referencias','title':'Referencias normativas','body':references})
        yield {'route':'legal/'+slug,'title':title,'intro':intro,'sections':sections,'group':'Información legal','image':None,'project':None,'related':['legal/politica-de-privacidad' if key=='terms' else 'legal/terminos-y-condiciones'],'legal':True}
