import html
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


class OriginsTests(unittest.TestCase):
    def test_three_origins_keep_their_names_and_collective_remains_the_present(self):
        model = json.loads((ROOT / 'source/components/footer.json').read_text())
        self.assertEqual([p['name'] for p in model['eras'][:3]], ['Equanime', 'Movec', 'Mutum'])
        self.assertTrue(all(p['moment'] == 'EXPERIENCIA PROFESIONAL' for p in model['eras'][:3]))
        self.assertEqual(model['eras'][3]['moment'], 'PROYECTOS COLLECTIVE')
        for page in DIST.rglob('index.html'):
            document = html.unescape(page.read_text())
            if 'data-component="SiteFooter"' not in document:
                continue
            with self.subTest(page=page):
                self.assertIn('Trayectoria y créditos<sup>*</sup>', document)
                self.assertIn('Trayectoria y créditos: Equanime, Movec, Mutum y Collective', document)
                self.assertIn('<strong>Nota general:</strong> Los proyectos asociados a Equanime, MUTUM S.A.S. y MOVEC S.A.S.', document)
                self.assertNotRegex(document, r'(?i)\beras?\s+(?:Equanime|Mutum|Movec)\b')
                for number in [1, 2, 3, 4]:
                    self.assertIn(f'id="{"cf-era-" if page.parent == DIST else "era-"}{number}"', document)

    def test_project_facts_and_home_slides_use_origin_without_changing_credits(self):
        for slug, origin in [('maua-bogota-vivienda', 'Equanime'),
                             ('tuliv-quinta-paredes-bogota-vivienda-turistica', 'Mutum')]:
            document = (DIST / 'proyectos' / slug / 'index.html').read_text()
            self.assertIn(f'<dt>Origen</dt><dd>{origin}', document)
            self.assertNotIn('<dt>Era</dt>', document)
            self.assertIn(f'tiene su origen en {origin}', document)
        home = html.unescape((DIST / 'index.html').read_text())
        self.assertIn('Conoce nuestros orígenes', home)
        self.assertIn('ORIGEN EQUANIME', home)
        magnolio = (DIST / 'proyectos/magnolio-bogota-residencial/index.html').read_text()
        self.assertIn('TRAYECTORIA PROFESIONAL · MOVEC S.A.S.', magnolio)
        self.assertIn('Bogotá | Residencial | Entregado en 2023', magnolio)
        self.assertIn('Visión estratégica, del lote a la entrega', magnolio)
        self.assertIn('Magnolio es un proyecto residencial desarrollado por MOVEC S.A.S. en Bogotá.', magnolio)
        self.assertIn('Créditos del proyecto', magnolio)
        self.assertIn('<dt>Desarrollo</dt><dd>MOVEC S.A.S.</dd>', magnolio)
        self.assertIn('<dt>Dirección estratégica del proyecto</dt><dd>Juan Felipe Rojas</dd>', magnolio)
        self.assertIn('no atribuye a Collective Developers el desarrollo o la ejecución del proyecto.', magnolio)
        legal = (DIST / 'legal/terminos-y-condiciones/index.html').read_text()
        self.assertIn('Orígenes y atribuciones', legal)

    def test_nuestros_proyectos_menu_shows_each_projects_stage(self):
        home = html.unescape((DIST / 'index.html').read_text())
        menu = re.search(r'<div class="collective-project-menu"[^>]*>.*?</div>\s*</div>\s*</div>\s*</header>', home, re.S)
        self.assertIsNotNone(menu)
        markup = menu.group(0)
        for project_name, stage in [
            ('Pinares', 'Collective<sup>4</sup>'),
            ('Maua', 'Equanime<sup>1</sup>'),
            ('SAVVY', 'Equanime<sup>1</sup>'),
            ('Acento', 'Equanime<sup>1</sup>'),
            ('Tuliv el Polo', 'Movec<sup>2</sup>'),
            ('Magnolio', 'Movec<sup>2</sup>'),
            ('Tuliv Quinta Paredes', 'Mutum<sup>3</sup>'),
            ('Tuliv Histórico', 'Mutum<sup>3</sup>'),
            ('Tuliv Castellana', 'Mutum<sup>3</sup>'),
        ]:
            card = re.search(rf'aria-label="Ver proyecto {re.escape(project_name)}"[^>]*>.*?</a>', markup, re.S)
            self.assertIsNotNone(card, project_name)
            self.assertIn(f'<span class="collective-project-stage">{stage}</span>', card.group(0))


if __name__ == '__main__':
    unittest.main()
