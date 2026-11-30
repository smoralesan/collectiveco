import hashlib
from pathlib import Path
import unittest

DIST = Path(__file__).resolve().parents[1] / 'dist'


class RelatedSectionTests(unittest.TestCase):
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
        self.assertGreaterEqual(matched, 24)


if __name__ == '__main__':
    unittest.main()
