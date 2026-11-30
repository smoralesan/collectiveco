const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const home = fs.readFileSync(path.join(root, 'dist/index.html'), 'utf8');
const source = home.match(/<script id="collective-page-navigation">([\s\S]*?)<\/script>/)[1];

function fixture() {
  const listeners = {}, assigned = [];
  const frame = {
    contentWindow: { postMessage() {} }, addEventListener() {},
    dataset: {}, style: {}, getBoundingClientRect: () => ({ height: 6000 }),
  };
  const window = {
    addEventListener(name, fn) { (listeners[name] ||= []).push(fn); },
    innerHeight: 900, scrollTo() {},
  };
  vm.runInNewContext(source, {
    window, document: { getElementById: () => frame, documentElement: { style: {} } },
    location: { href: 'https://example.org/', hash: '', assign: url => assigned.push(String(url)) },
    navigator: { userActivation: { isActive: true } }, history: { pushState() {} },
    matchMedia: () => ({ matches: false }), requestAnimationFrame: fn => fn(), URL,
  });
  return {
    assigned,
    navigate(route, trusted = true) {
      listeners.message.forEach(fn => fn({
        source: trusted ? frame.contentWindow : {},
        data: { type: 'collective:navigate-page', route },
      }));
    },
  };
}

test('the home navigation bridge accepts Hablemos and Tengo un lote, including form anchors', () => {
  const f = fixture();
  for (const route of ['hablemos/index.html', 'hablemos/index.html#formulario', 'tengo-un-lote/index.html', 'tengo-un-lote/index.html#formulario']) {
    f.navigate(route);
    assert.equal(f.assigned.at(-1), 'https://example.org/' + route);
  }
  assert.equal(f.assigned.length, 4);
});
test('every non-home primary navigation and footer link is accepted by the bridge', () => {
  const nav = JSON.parse(fs.readFileSync(path.join(root, 'source/components/navigation.json'), 'utf8'));
  const footer = JSON.parse(fs.readFileSync(path.join(root, 'source/components/footer.json'), 'utf8'));
  const routes = new Set(nav.items.map(item => item.route).filter(Boolean));
  footer.columns.flatMap(column => column.links).forEach(([route]) => {
    if (route && !route.startsWith('proyectos/')) routes.add(route);
  });
  for (const route of routes) {
    const f = fixture();
    f.navigate(route + '/index.html');
    assert.equal(f.assigned.length, 1, 'Blocked navigation link: ' + route);
  }
});
test('untrusted frames, external URLs and malformed anchors remain blocked', () => {
  const f = fixture();
  f.navigate('hablemos/index.html', false);
  for (const route of ['https://untrusted.example/hablemos/', '//untrusted.example/', '../hablemos/index.html',
    'hablemos/index.html#formulario#other', 'hablemos/index.html#<script>', null, 42]) f.navigate(route);
  assert.equal(f.assigned.length, 0);
});
