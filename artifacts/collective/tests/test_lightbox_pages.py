from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


class LightboxPagesTests(unittest.TestCase):
    def test_gallery_pages_load_local_versioned_lightbox_assets(self):
        for route in ['proyectos/bosque-tenjo-wellness-club', 'proyectos/pinares-pereira-vivienda-turistica', 'filosofia']:
            with self.subTest(route=route):
                page = (DIST / route / 'index.html').read_text()
                self.assertIn('<figure', page)
                self.assertIn('image-lightbox.css?v=', page)
                self.assertIn('image-lightbox.js?v=', page)
                self.assertIn("script-src 'self'", page)
        for name in ['image-lightbox.css', 'image-lightbox.js']:
            self.assertEqual((DIST / 'assets' / name).read_bytes(), (ROOT / 'source/editorial' / name).read_bytes())

    def test_navigation_and_non_gallery_pages_do_not_load_the_lightbox(self):
        for route in ['hablemos', 'tengo-un-lote', 'proyectos']:
            page = (DIST / route / 'index.html').read_text()
            self.assertNotIn('image-lightbox.js', page)
            self.assertNotIn('image-lightbox.css', page)
        page = (DIST / 'proyectos/bosque-tenjo-wellness-club/index.html').read_text()
        self.assertEqual(page.count('<figure'), 5)
        self.assertNotIn('mobile-availability.js', page)


if __name__ == '__main__':
    unittest.main()
