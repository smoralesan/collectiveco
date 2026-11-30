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
        self.assertEqual([p['name'] for p in model['eras'][:3]], ['Equanime', 'Mutum', 'Movec'])
        self.assertTrue(all(p['moment'] == 'ORÍGENES' for p in model['eras'][:3]))
        self.assertEqual(model['eras'][3]['moment'], 'EL PRESENTE')
        for page in DIST.rglob('index.html'):
            document = html.unescape(page.read_text())
            if 'data-component="SiteFooter"' not in document:
                continue
            with self.subTest(page=page):
                self.assertIn('Orígenes<sup>*</sup>', document)
                self.assertIn('Orígenes: Equanime, Mutum y Movec. Presente: Collective', document)
                self.assertNotRegex(document, r'(?i)\beras?\s+(?:Equanime|Mutum|Movec)\b')
                for number in [1, 2, 3, 4]:
                    self.assertIn(f'id="{"cf-era-" if page.parent == DIST else "era-"}{number}"', document)

    def test_project_facts_and_home_slides_use_origin_without_changing_credits(self):
        for slug, origin in [('maua-bogota-vivienda', 'Equanime'),
                             ('tuliv-quinta-paredes-bogota-vivienda-turistica', 'Mutum'),
                             ('magnolio-bogota-residencial', 'Movec')]:
            document = (DIST / 'proyectos' / slug / 'index.html').read_text()
            self.assertIn(f'<dt>Origen</dt><dd>{origin}', document)
            self.assertNotIn('<dt>Era</dt>', document)
            self.assertIn(f'tiene su origen en {origin}', document)
        home = html.unescape((DIST / 'index.html').read_text())
        self.assertIn('Conoce nuestros orígenes', home)
        self.assertIn('ORIGEN EQUANIME', home)
        magnolio = (DIST / 'proyectos/magnolio-bogota-residencial/index.html').read_text()
        self.assertIn('fue desarrollado por la compañía Movec SAS', magnolio)
        self.assertIn('socio activo', magnolio)
        legal = (DIST / 'legal/terminos-y-condiciones/index.html').read_text()
        self.assertIn('Orígenes y atribuciones', legal)


if __name__ == '__main__':
    unittest.main()
