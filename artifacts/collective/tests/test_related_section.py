import hashlib
from pathlib import Path
import unittest

DIST = Path(__file__).resolve().parents[1] / 'dist'


class RelatedSectionTests(unittest.TestCase):
    def test_removed_editorial_note_leaves_no_empty_paragraph(self):
        for file in DIST.rglob('index.html'):
            with self.subTest(page=file):
                page = file.read_text()
                self.assertNotIn('Los conceptos se presentan como criterios del Método Collective.', page)
                self.assertNotIn('La identidad olfativa continúa como exploración y la matriz v0.1 es orientativa.', page)
                self.assertNotIn('La información del portafolio conserva sus créditos de origen.', page)
                self.assertNotIn('Los datos aún no confirmados se incorporarán a cada ficha sin anticipar características, disponibilidad o condiciones comerciales.', page)
                self.assertNotIn('<p class="scope"></p>', page)
        self.assertIn('No se realizan reservas ni se adquieren compromisos comerciales',
                      (DIST / 'hablemos/index.html').read_text())
        self.assertIn('Documento inicial preparado para el funcionamiento descrito.',
                      (DIST / 'legal/terminos-y-condiciones/index.html').read_text())

    def test_every_explore_section_uses_the_shared_lighter_background(self):
        stylesheet = (DIST / 'assets/internal.css').read_bytes()
        css = stylesheet.decode()
        self.assertIn('.related{background:#fffdf8;padding-top:60px}', css)
        self.assertIn('@media(max-width:650px){.related{padding-top:40px}}', css)
        version = hashlib.sha256(stylesheet).hexdigest()[:12]
        matched = 0
        for file in DIST.rglob('index.html'):
            page = file.read_text()
            if '<section class="related">' not in page:
                continue
            with self.subTest(page=file):
                self.assertIn('<h2>Sigue explorando.</h2>', page)
                self.assertIn('internal.css?v=' + version, page)
                self.assertIn('class="related-grid"', page)
            matched += 1
        self.assertGreaterEqual(matched, 23)


if __name__ == '__main__':
    unittest.main()
