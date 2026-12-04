"""Shared project city and type, sourced once from the navigation catalog."""
from pathlib import Path
from functools import lru_cache
import json,html
from project_routes import project_routes
from project_visibility import is_visible, filter_home, home_order
BASE=Path(__file__).resolve().parent
@lru_cache(maxsize=1)
def catalog():return {p['route']:p for p in json.loads((BASE/'navigation.json').read_text())['projects']}
def project_info(route):return catalog()[route]
def metadata_text(route):
    p=project_info(route)
    return (p.get('city') or 'Ciudad por confirmar')+' | '+(p.get('project_type') or 'Tipo por confirmar')
def metadata_html(route,cls='project-location-type',tag='p'):
    E=lambda x:html.escape(x,quote=True)
    return '<'+tag+' class="'+E(cls)+'" data-project-metadata="'+E(route)+'">'+E(metadata_text(route))+'</'+tag+'>'
def compile_home_metadata(fragment):
    fragment=filter_home(fragment)
    active={route:project for route,project in catalog().items() if is_visible(route)}
    order=home_order()
    slides=[]
    for slug in order:
        p=active['proyectos/'+slug]
        slide={'name':'Maua' if slug=='maua' else p['name'],'status':p.get('menu_status',p['status']).upper(),'price':p.get('price_label','')}
        if p.get('era_number',4)<4:
            slide['note']=p['era_number']
            year=next((part.strip() for part in p['status'].split('·') if part.strip().isdigit()),'')
            slide['origin']=p['status'].split('·')[-1].strip().rstrip('¹²³⁴')
            lifecycle=f'ENTREGADO EN {year}' if year else slide['status']
            slide['status']=lifecycle+' · ORIGEN '+slide['origin'].upper()
        slides.append(slide)
    fragment=fragment.replace('__HOME_PROJECT_ROUTES_JSON__',json.dumps(order,ensure_ascii=False))
    fragment=fragment.replace('__HOME_SLIDES_JSON__',json.dumps(slides,ensure_ascii=False))
    urls={route.split('/')[-1]:public+'/' for route,public in project_routes().items() if is_visible(route)}
    fragment=fragment.replace('__PROJECT_URLS_JSON__',json.dumps(urls,ensure_ascii=False))
    for route,project in catalog().items():
        key=route.split('/')[-1].upper().replace('-','_')
        fragment=fragment.replace('__PROJECT_META_'+key+'__',html.escape(metadata_text(route))).replace('__PROJECT_PRICE_'+key+'__',html.escape(project.get('price_label',''))).replace('__PROJECT_AREA_'+key+'__',html.escape(project.get('area_label','')))
        fragment=fragment.replace('__PROJECT_CITY_'+key+'__',html.escape(project.get('city') or 'Ciudad por confirmar')).replace('__PROJECT_TYPE_'+key+'__',html.escape(project.get('project_type') or 'Tipo por confirmar'))
    data={route.split('/')[-1]:metadata_text(route) for route in active}
    prices={route.split('/')[-1]:project.get('price_label','') for route,project in active.items()}
    fragment=fragment.replace('__PROJECT_PRICES_JSON__',json.dumps(prices,ensure_ascii=False).replace('<','\\u003c'))
    areas={route.split('/')[-1]:project.get('area_label','') for route,project in active.items()}
    fragment=fragment.replace('__PROJECT_AREAS_JSON__',json.dumps(areas,ensure_ascii=False).replace('<','\\u003c'))
    return fragment.replace('__PROJECT_METADATA_JSON__',json.dumps(data,ensure_ascii=False).replace('<','\\u003c'))
