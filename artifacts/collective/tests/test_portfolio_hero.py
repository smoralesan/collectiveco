from pathlib import Path
import re
import unittest

DIST = Path(__file__).resolve().parents[1] / 'dist'


class PortfolioHeroTests(unittest.TestCase):
    def test_portfolio_cards_have_overlays_without_changing_their_links_or_images(self):
        page = (DIST / 'proyectos/index.html').read_text()
        cards = re.findall(r'<a href="([^"]+)"><span class="portfolio-card-image">(<img[^>]*>)<span class="portfolio-card-overlay" aria-hidden="true">', page)
        self.assertEqual(len(cards), 9)
        self.assertEqual(len({link for link, _ in cards}), 9)
        self.assertTrue(all('loading="lazy"' in image and '?v=' in image for _, image in cards))
        self.assertIn('portfolio-cards.css?v=', page)
        for file in DIST.rglob('index.html'):
            if file != DIST / 'proyectos/index.html':
                self.assertNotIn('portfolio-cards.css?v=', file.read_text())
        css = (DIST / 'assets/portfolio-cards.css').read_text()
        self.assertIn(':focus-visible', css)
        self.assertIn('prefers-reduced-motion:reduce', css)

    def test_portfolio_has_five_published_original_images_and_keeps_its_title(self):
        page = (DIST / 'proyectos/index.html').read_text()
        self.assertIn('class="hero portfolio-hero"', page)
        self.assertIn('<h1>Distintas formas<br>de <em>habitar.</em></h1>', page)
        images = re.findall(r'<div class="portfolio-slide[^"]*"[^>]*>(<img[^>]*>)</div>', page)
        self.assertEqual(len(images), 5)
        self.assertIn('fetchpriority="high"', images[0])
        self.assertIn('src="', images[0])
        self.assertTrue(all('data-src="' in image for image in images[1:]))
        self.assertTrue(all('?v=' in image and 'data:image' not in image for image in images))
        self.assertEqual(len(re.findall('data-portfolio-dot="', page)), 5)
        self.assertNotIn('Bosque', page)
        self.assertIn('data-portfolio-count>01 / 05', page)
        self.assertIn('data-portfolio-project href="maua-bogota-vivienda/"', page)

    def test_slideshow_assets_only_load_on_the_portfolio(self):
        for file in DIST.rglob('index.html'):
            page = file.read_text()
            with self.subTest(page=file):
                if file == DIST / 'proyectos/index.html':
                    self.assertIn('portfolio-hero.js?v=', page)
                    self.assertIn('portfolio-hero.css?v=', page)
                else:
                    self.assertNotIn('portfolio-hero.js?v=', page)
                    self.assertNotIn('portfolio-hero.css?v=', page)


if __name__ == '__main__':
    unittest.main()
