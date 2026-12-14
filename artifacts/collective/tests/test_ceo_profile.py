"""Verify the CEO profile on /experiencia/ without leaking private CV details."""
from pathlib import Path
import unittest

DIST = Path(__file__).resolve().parents[1] / 'dist'


class CeoProfileTests(unittest.TestCase):
    def test_experiencia_displays_the_ceo_profile_and_scoped_styles(self):
        page = (DIST / 'experiencia/index.html').read_text()
        self.assertIn('id="perfil-ceo"', page)
        self.assertIn('data-ceo-profile', page)
        self.assertIn('Juan Felipe Rojas Granada', page)
        for company in [
            'MUTUM S.A.S.', 'MOVEC S.A.S.', 'Equánime S.A.S.',
            'Siena Construcciones S.A.', 'Baker Hughes International',
            'Halliburton Energy Services', 'Schlumberger Oilfield Services',
        ]:
            self.assertIn(company, page)
        self.assertIn('Universidad de los Andes', page)
        self.assertIn('Proyecto de grado laureado', page)
        self.assertIn('ceo-profile.css?v=', page)
        # Never publish private personal phone, street address or confidential annex notes.
        for private in ['310 689 6455', 'Calle 79B', 'ACORE', 'confidencial']:
            self.assertNotIn(private, page)
        for file in DIST.rglob('index.html'):
            if file != DIST / 'experiencia/index.html':
                self.assertNotIn('ceo-profile.css?v=', file.read_text())


if __name__ == '__main__':
    unittest.main()
