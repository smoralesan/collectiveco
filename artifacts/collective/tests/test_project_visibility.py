"""Hidden projects leave no public references, while original content is retained."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.path.insert(0, str(ROOT / 'source/components'))
sys.path.insert(0, str(ROOT / 'source/editorial'))
from project_visibility import is_visible, visible_projects, home_order
from collective_header import compile_home
from bosque_content import render_bosque_gallery
from image_assets import PROJECT_IMAGES, cloud_image_url, home_image_url
from project_metadata import project_info


class ProjectVisibilityTests(unittest.TestCase):
    def test_no_public_document_or_discovery_file_mentions_the_hidden_project(self):
        pages = [DIST / 'index.html', *[DIST / entry['ruta'] for entry in json.loads((DIST / 'paginas.json').read_text())]]
        for file in [*pages, *[DIST / name for name in ['sitemap.xml','llms.txt','paginas.json','redirects.json']]]:
            with self.subTest(file=file):
                self.assertNotRegex(file.read_text(), re.compile(r'\bbosque\b', re.I))
        self.assertEqual(len(visible_projects()), 9)
        self.assertFalse(is_visible('proyectos/bosque'))
        self.assertEqual(home_order(), ['pinares','tuliv-historico','maua','savvy'])

    def test_catalog_gallery_coordinates_and_original_assets_remain_available_for_restoration(self):
        project = project_info('proyectos/bosque')
        self.assertEqual(project['project_type'], 'Wellness Club')
        self.assertEqual(project['area_label'], 'Desde 23 m²')
        self.assertIn('$315.000.000', project['price_label'])
        self.assertIn('pago de contado', project['price_label'])
        gallery = render_bosque_gallery(cloud_image_url)
        self.assertEqual(gallery.count('<figure'), 5)
        for key in ['bosque-piscina','bosque-bar','bosque-exterior','bosque-loft','bosque-habitacion']:
            self.assertIn(key, PROJECT_IMAGES)
            self.assertIn(cloud_image_url(key), gallery)
        locations = json.loads((ROOT / 'source/editorial/project-locations.json').read_text())['projects']
        self.assertEqual(locations['proyectos/bosque']['latitude'], 4.830907945037046)
        self.assertEqual(locations['proyectos/bosque']['longitude'], -74.14815758049878)

    def test_the_publication_switch_can_restore_the_original_home_without_recreating_content(self):
        source = (ROOT / 'source/home-actual/plantilla.html').read_text()
        hidden = compile_home(source)
        with patch('project_visibility.HIDDEN_PROJECTS', frozenset()):
            restored = compile_home(source)
        self.assertNotIn('Conocer Bosque', hidden)
        self.assertEqual(len(re.findall(r'data-project-image="\d+"', hidden)), 4)
        self.assertIn('Conocer Bosque', restored)
        self.assertIn('data-icon="spa"', restored)
        self.assertIn('Wellness Club', restored)
        self.assertEqual(len(re.findall(r'data-project-image="\d+"', restored)), 5)
        self.assertIn('Dos proyectos.', restored)

    def test_home_controls_and_thumbnails_use_contiguous_published_indices(self):
        page = (DIST / 'index.html').read_text()
        inner = page
        routes = json.loads(re.search(r'const projectRoutes=([^;]+);', inner)[1])
        slides = json.loads(re.search(r'const slides=([^;]+);', inner)[1])
        for attribute in ['data-project-image','data-select-project']:
            self.assertEqual(re.findall(attribute+r'="(\d+)"', inner), ['0','1','2','3'])
        self.assertTrue(all(int(index) < len(routes) for index in re.findall(r'data-project-thumb="(\d+)"', inner)))
        self.assertEqual(len(routes), len(slides))
        self.assertEqual([s['name'] for s in slides], ['Pinares','Tuliv Histórico','Maua','SAVVY'])
        self.assertEqual(routes[1], 'tuliv-historico')
        self.assertEqual(slides[1]['status'], 'EN CONSTRUCCIÓN · ORIGEN MUTUM')
        self.assertEqual(slides[1]['note'], 2)
        self.assertEqual(slides[1]['origin'], 'Mutum')
        image = re.search(r'<img[^>]*data-project-image="1"[^>]*>', inner)[0]
        self.assertIn(home_image_url('tuliv-historico.jpg').replace('{COLLECTIVE_ASSET_BASE}../', './').replace('{COLLECTIVE_ASSET_BASE}', './assets/'), image)
        self.assertIn('01 / 04', inner)
        self.assertIn('selected=(index+slides.length)%slides.length', inner)
        self.assertIn('selected<slides.length-1', inner)
        self.assertNotIn('selected<3', inner)
        self.assertEqual(inner.count('class="cf-new-project"'), 1)
        # Execute the actual generated selection function, including wraparound.
        script = r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(0,'utf8');
const data=name=>JSON.parse(html.match(new RegExp('const '+name+'=([^;]+);'))[1]);
const node=()=>({dataset:{},attrs:{},classList:{toggle(name,on){this[name]=on;}},
 setAttribute(name,value){this.attrs[name]=value;},replaceChildren(...items){this.children=items;},append(...items){(this.children||=[]).push(...items);}});
const total=data('slides').length;
const elements={},images=Array.from({length:total},node),markers=Array.from({length:total},(_,i)=>Object.assign(node(),{dataset:{selectProject:String(i)}}));
const root={dataset:{},querySelector:s=>elements[s]||=(node()),querySelectorAll:s=>s==='[data-project-image]'?images:markers};
const context={root,document:{createTextNode:text=>text,createElement:node},scheduleSlide(){},stopMotion(){},save(){},animateProject(){},performance:{now:()=>0}};
for(const key of ['slides','projectRoutes','projectUrls','projectMetadata','projectAreas'])context[key]=data(key);
const source=html.match(/^function select\(index,persist=true\).*$/m)[0];
vm.createContext(context);vm.runInContext('let selected=0,lastChange=0;'+source,context);
for(const index of [0,1,2,3,4,-1,8]){
 vm.runInContext('select('+index+',false)',context);
 const expected=(index+total)%total;
 assert.equal(root.dataset.projectName,context.slides[expected].name);
 assert.equal(elements['#cf-project-open'].attrs.href,context.projectUrls[context.projectRoutes[expected]]);
 assert.equal(elements['#cf-featured-meta'].textContent,context.projectMetadata[context.projectRoutes[expected]]);
 assert.equal(images.filter(image=>image.classList['cf-slide-active']).length,1);
 assert.equal(images[expected].classList['cf-slide-active'],true);
 assert.equal(elements['#cf-slide-count'].textContent,String(expected+1).padStart(2,'0')+' / '+String(total).padStart(2,'0'));
 if(expected===1){
  assert.equal(elements['#cf-featured-status'].children[0],'EN CONSTRUCCIÓN · ORIGEN MUTUM');
  assert.equal(elements['#cf-featured-status'].children[1].attrs['aria-label'],'Nota legal 2: Origen Mutum');
  assert.match(elements['#cf-project-open'].attrs.href,/tuliv-historico-bogota-vivienda-turistica/);
 }
}
"""
        subprocess.run(['node', '-e', script], input=inner, cwd=ROOT,
                       check=True, capture_output=True, text=True)


if __name__ == '__main__':
    unittest.main()
