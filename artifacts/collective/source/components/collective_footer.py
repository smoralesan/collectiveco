"""SiteFooter: shared markup, content, styles and interactions for every page."""
from pathlib import Path
import html,json,base64
from project_metadata import project_info
from project_visibility import is_visible
BASE=Path(__file__).resolve().parent

def render_footer(*,link,logo,embedded=False):
    model=json.loads((BASE/'footer.json').read_text(encoding='utf-8'))
    for col in model['columns']:
        col['links']=[(route,label) for route,label in col['links'] if is_visible(route)]
    E=lambda v:html.escape(str(v),quote=True)
    def anchor(route,label,project=False):
        url=link(route)
        bridge=f' data-site-route="{E(url)}"' if embedded and route else ''
        cls=' class="collective-footer-project"' if project else ''
        annotation=''
        if project:
            era_number=project_info(route)['era_number']
            if era_number==4:
                annotation='<span class="collective-footer-sales">EN VENTAS</span>'
            else:
                era=next(era['name'] for era in model['eras'] if era['number']==era_number)
                annotation=f'<sup class="collective-footer-project-era" aria-label="Origen {E(era)}, nota {era_number}">{era_number}</sup>'
        return f'<a href="{E(url)}"{bridge}{cls}>{E(label)}{annotation}</a>' 
    columns=''.join('<div><span>'+E(col['label'])+'</span>'+''.join(anchor(route,label,route.startswith('proyectos/')) for route,label in col['links'])+'</div>' for col in model['columns'])
    era_prefix='cf-era-' if embedded else 'era-'
    evolution='cf-evolution' if embedded else 'evolucion'
    items=''.join(f'<li id="{era_prefix}{era["number"]}"'+(' aria-current="step"' if era['number']==4 else '')+f'><span>{E(era["moment"])}</span><h3>{E(era["name"])}<sup>{era["number"]}</sup></h3><p>{E(era["text"])}</p></li>' for era in model['eras'])
    brand='<a class="collective-footer-brand" href="'+E('#cf-home' if embedded else link(''))+'"><img src="'+E(logo)+'" alt="Collective Developer" width="175" height="50"></a>'
    social_icons={
        'linkedin':'<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7.5 10.5V17m4-6.5V17m0-3.6c0-3.8 5-3.8 5 0V17"/><circle cx="7.5" cy="7.5" r=".8" fill="currentColor" stroke="none"/></svg>',
        'instagram':'<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>'
    }
    socials='<nav class="collective-footer-socials" aria-label="Redes sociales de Collective">'+''.join(f'<a href="{E(social["url"])}" target="_blank" rel="noopener noreferrer" aria-label="Collective en {E(social["name"])} (nueva pestaña)" title="{E(social["name"])}">{social_icons[social["icon"]]}</a>' for social in model['social_links'])+'</nav>'
    identity='<div class="collective-footer-identity">'+brand+socials+'</div>'
    partner=model['powered_by']
    partner_logo='data:image/svg+xml;base64,'+base64.b64encode((BASE/'logo-mmscapital-footer.svg').read_bytes()).decode() if embedded else logo.replace('logo-collective.svg','logo-mmscapital-footer.svg')
    bridge=f' data-site-route="{E(partner["url"])}"' if embedded else ''
    powered=f'<a class="collective-footer-powered" href="{E(partner["url"])}"{bridge} aria-label="{E(partner["label"])} {E(partner["name"])}"><span>{E(partner["label"])}</span><img src="{E(partner_logo)}" alt="{E(partner["name"])}" width="100" height="32"></a>'
    disclaimer=f'<span>{E(model["disclaimer"])}</span>' if model['disclaimer'] else ''
    icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
    legal_links=anchor('legal/terminos-y-condiciones','Términos y condiciones')+anchor('legal/politica-de-privacidad','Política de privacidad')
    note_label=f'<strong>{E(model["evolution_note_label"])}:</strong> ' if model.get('evolution_note_label') else ''
    return f'''<footer class="collective-site-footer" data-component="SiteFooter">
<div class="collective-footer-top">{identity}{columns}<div><span>INFORMACIÓN</span>{legal_links}{anchor('hablemos','Contacto')}{anchor('tengo-un-lote','Tengo un lote y quiero desarrollar')}</div></div>
<details class="collective-footer-evolution" id="{evolution}"><summary><span>Trayectoria y créditos<sup>*</sup></span><span class="collective-footer-summary-note">Equanime · Movec · Mutum · Collective</span>{icon}</summary><ol class="collective-footer-eras" aria-label="Trayectoria y créditos: Equanime, Movec, Mutum y Collective">{items}</ol><p class="collective-footer-era-note">{note_label}{E(model['evolution_note'])}</p></details>
<div class="collective-footer-bottom"><span>{E(model['copyright'])}</span>{disclaimer}{powered}</div>
</footer>'''

def footer_styles():return (BASE/'footer.css').read_text(encoding='utf-8')
def footer_script():return (BASE/'footer.js').read_text(encoding='utf-8')
def compile_footer(fragment):
    if fragment.count('__SITE_FOOTER__')!=1:raise ValueError('El home debe contener una única instancia de SiteFooter.')
    return fragment.replace('__SITE_FOOTER__',render_footer(link=lambda route:route+'/index.html' if route else 'index.html',logo='__BRAND_LOGO__',embedded=True))+'\n<style data-component="SiteFooter">\n'+footer_styles()+'\n</style>\n<script data-component="SiteFooter">\n'+footer_script()+'\n</script>\n'
