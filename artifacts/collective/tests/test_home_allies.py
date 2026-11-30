import hashlib
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HomeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inner = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'iframe' and 'data-srcdoc' in attrs:
            self.inner = attrs['data-srcdoc']


class AlliesParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.sections = []
        self.images = []
        self.text = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and attrs.get('id') == 'cf-allies':
            self.sections.append(attrs)
            self.depth = 1
        elif self.depth and tag == 'section':
            self.depth += 1
        if self.depth:
            if tag == 'img':
                self.images.append(attrs)
            if 'id' in attrs:
                self.ids.append(attrs['id'])

    def handle_endtag(self, tag):
        if self.depth and tag == 'section':
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.text.append(data)


class HomeAlliesTests(unittest.TestCase):
    def setUp(self):
        outer = HomeParser()
        outer.feed((ROOT / 'dist/index.html').read_text())
        self.assertIsNotNone(outer.inner)
        self.inner = outer.inner
        self.allies = AlliesParser()
        self.allies.feed(self.inner)

    def test_home_includes_the_two_requested_allies_with_accessible_logos(self):
        self.assertEqual(len(self.allies.sections), 1)
        self.assertIn(self.allies.sections[0]['aria-labelledby'], self.allies.ids)
        self.assertEqual(len(self.allies.images), 2)
        text = ' '.join(self.allies.text).casefold()
        for name in ['plan:b', 'ahead']:
            self.assertIn(name, text)
        self.assertNotIn('m+group', self.inner.casefold())
        self.assertNotIn('aliado-mgroup', self.inner.casefold())
        self.assertIn('operadores', text)
        for image in self.allies.images:
            self.assertTrue(image.get('alt'))
            self.assertFalse(image['src'].startswith(('http', 'data:')))
        self.assertNotIn('__ALLY_', self.inner)

    def test_logos_are_served_as_versioned_files_without_modifying_original_bytes(self):
        expected = {'aliado-planb-logo.svg'}
        actual = set()
        for image in self.allies.images:
            filename = Path(image['src'].split('?')[0].replace('{COLLECTIVE_ASSET_BASE}', '')).name
            actual.add(filename)
            original = (ROOT / 'source/home-actual/recursos' / filename).read_bytes()
            served = (ROOT / 'dist/assets' / filename).read_bytes()
            self.assertEqual(original, served)
            self.assertIn('?v=' + hashlib.sha256(original).hexdigest()[:12], image['src'])
        self.assertTrue(expected <= actual)
        self.assertTrue({'aliado-ahead-logo.svg', 'aliado-ahead-logo-blanco.svg'} & actual)


if __name__ == '__main__':
    unittest.main()
