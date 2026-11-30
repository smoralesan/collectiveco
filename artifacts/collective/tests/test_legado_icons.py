from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

DIST = Path(__file__).resolve().parents[1] / 'dist'
SECTIONS = {
    'edificio-vivo': 'Dar lugar a la apropiación.',
    'entregar': 'Entregar con intención.',
    'libro-de-vida': 'El Libro de Vida.',
    'cuidado': 'Cuidar la experiencia cotidiana.',
    'aprendizaje': 'Cada proyecto enseña al siguiente.',
}


class IconParser(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.icons = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'svg' and 'data-legado-icon' in attrs:
            self.icons.append(attrs)


class LegadoIconsTests(unittest.TestCase):
    def test_each_section_and_its_navigation_entry_have_a_decorative_icon(self):
        page = (DIST / 'legado/index.html').read_text()
        icons = IconParser(page).icons
        self.assertEqual(len(icons), 10)
        for key, title in SECTIONS.items():
            self.assertEqual(sum(i['data-legado-icon'] == key for i in icons), 2)
            heading = re.search(rf'<section id="{key}"[^>]*><h2>(.*?)</h2>', page).group(1)
            self.assertIn(f'data-legado-icon="{key}"', heading)
            self.assertIn(title, heading)
            self.assertIn(f'<a href="#{key}"><svg', page)
        self.assertTrue(all(i['aria-hidden'] == 'true' and i['focusable'] == 'false' for i in icons))

    def test_icon_styles_are_only_loaded_on_legado_and_mobile_notice_remains(self):
        page = (DIST / 'legado/index.html').read_text()
        self.assertIn('legado.css?v=', page)
        self.assertIn('mobile-availability.js?v=', page)
        for file in DIST.rglob('index.html'):
            if file.parent != DIST / 'legado':
                self.assertNotIn('legado.css?v=', file.read_text())


if __name__ == '__main__':
    unittest.main()
