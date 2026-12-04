"""Regression checks for crawler-visible HTML; no browser or JavaScript required."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import unittest
from urllib.parse import unquote, urlsplit
from urllib.request import urlopen
import os
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'source/components'))
from project_routes import public_route
from project_visibility import is_visible


class HomepageParser(HTMLParser):
    def __init__(self, document):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.content = []
        self.scripts = []
        self.current_script = None
        self.in_style = False
        self.feed(document)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag == 'script':
            executable = attrs.get('type', '') in ['', 'text/javascript', 'application/javascript', 'module']
            self.current_script = [] if 'src' not in attrs and executable else None
        if tag == 'style':
            self.in_style = True

    def handle_endtag(self, tag):
        if tag == 'script' and self.current_script is not None:
            self.scripts.append(''.join(self.current_script))
            self.current_script = None
        if tag == 'style':
            self.in_style = False

    def handle_data(self, data):
        if self.current_script is not None:
            self.current_script.append(data)
        elif not self.in_style:
            self.content.append(data)


class HomepageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = (ROOT / 'dist/index.html').read_text(encoding='utf-8')
        cls.page = HomepageParser(cls.document)

    def test_content_is_in_initial_document(self):
        tags = [tag for tag, _ in self.page.elements]
        for tag in ['html', 'head', 'body', 'main', 'h1', 'header', 'footer', 'nav']:
            self.assertIn(tag, tags)
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        self.assertNotIn('iframe', tags)
        text = ' '.join(self.page.content)
        for content in ['Transformar potencial.', 'Nuestra filosofía',
                        'Pinares', 'Pereira', 'Política de privacidad']:
            self.assertIn(content, text)
        for bootstrap in ['data-srcdoc', '__FRAGMENTO__', '__DOCUMENTO_INTERNO__',
                          'codex-visualization', 'window.parent', 'postMessage']:
            self.assertNotIn(bootstrap, self.document)

    def test_navigation_works_without_javascript(self):
        hrefs = [attrs['href'] for tag, attrs in self.page.elements
                 if tag == 'a' and 'href' in attrs]
        for destination in ['filosofia/index.html', 'metodo/index.html',
                            'experiencia/index.html', 'legado/index.html',
                            public_route('proyectos/pinares') + '/',
                            'legal/politica-de-privacidad/index.html']:
            self.assertIn(destination, hrefs)
        ids = {attrs['id'] for _, attrs in self.page.elements if 'id' in attrs}
        for href in hrefs:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            if url.path:
                path = ROOT / 'dist' / unquote(url.path).lstrip('/')
                if url.path.endswith('/'):
                    path /= 'index.html'
                self.assertTrue(path.is_file(), href)
            elif url.fragment:
                self.assertIn(unquote(url.fragment), ids, href)
        cards = [attrs for tag, attrs in self.page.elements
                 if 'cf-new-project' in attrs.get('class', '').split()]
        self.assertEqual(len(cards), sum(is_visible('proyectos/' + slug) for slug in ['bosque', 'pinares']))
        self.assertTrue(all(card.get('href') for card in cards))

    def test_images_do_not_depend_on_javascript(self):
        for tag, attrs in self.page.elements:
            if tag == 'img' and attrs.get('id') != 'cf-dialog-project-image':
                self.assertTrue(attrs.get('src'), attrs.get('alt', ''))

    def test_inline_enhancements_are_valid_javascript(self):
        self.assertGreater(len(self.page.scripts), 0)
        for script in self.page.scripts:
            result = subprocess.run(['node', '--check', '--input-type=commonjs'],
                                    input=script, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(os.environ.get('HOMEPAGE_TEST_URL'), 'Set HOMEPAGE_TEST_URL to check HTTP')
    def test_served_html_matches_generated_document(self):
        with urlopen(os.environ['HOMEPAGE_TEST_URL'], timeout=15) as response:
            self.assertEqual(response.status, 200)
            self.assertIn('text/html', response.headers['Content-Type'])
            self.assertEqual(response.read().decode('utf-8'), self.document)


if __name__ == '__main__':
    unittest.main()
