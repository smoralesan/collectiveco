const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../source/editorial/portfolio-hero.js'), 'utf8');

class Node {
  constructor() {
    this.events = {}; this.attrs = {}; this.dataset = {}; this.textContent = '';
    this.classes = new Set();
    this.classList = { toggle: (name, on) => on ? this.classes.add(name) : this.classes.delete(name) };
  }
  addEventListener(name, fn) { (this.events[name] ||= []).push(fn); }
  removeEventListener(name, fn) { this.events[name] = (this.events[name] || []).filter(x => x !== fn); }
  fire(name, event = {}) { return Promise.all((this.events[name] || []).map(fn => fn(event))); }
  setAttribute(name, value) { this.attrs[name] = value; }
}
function fixture(reduced = false) {
  const timers = new Map(); let serial = 0;
  const root = new Node(), controls = new Node(), doc = new Node(), win = new Node(), motion = new Node();
  motion.matches = reduced; doc.hidden = false;
  const names = ['MAUA', 'Pinares', 'Bosque', 'Tuliv Quinta Paredes', 'Tuliv Castellana', 'Magnolio'];
  const slides = names.map((name, i) => {
    const node = new Node(), image = new Node();
    image.complete = true; image.naturalWidth = 1024; image.dataset.src = '/original-' + i + '.jpg';
    node.image = image; node.querySelector = () => image;
    node.dataset = { projectName: name, projectMeta: 'Ciudad · Tipo ' + i, credit: 'Crédito ' + i, projectUrl: '/proyectos/' + i + '/' };
    node.classList.toggle('is-active', i === 0); node.setAttribute('aria-hidden', String(i !== 0));
    return node;
  });
  const dots = names.map((_, i) => { const n = new Node(); n.setAttribute('aria-pressed', String(i === 0)); return n; });
  const nodes = {
    '.portfolio-controls': controls, '[data-portfolio-play]': new Node(), '[data-portfolio-status]': new Node(),
    '[data-portfolio-project]': new Node(), '[data-portfolio-name]': new Node(), '[data-portfolio-meta]': new Node(),
    '[data-portfolio-count]': new Node(), '.image-credit': new Node(),
    '[data-portfolio-prev]': new Node(), '[data-portfolio-next]': new Node(),
  };
  root.querySelector = key => nodes[key];
  root.querySelectorAll = key => key === '[data-portfolio-slide]' ? slides : dots;
  root.contains = node => node === root || Object.values(nodes).includes(node);
  doc.querySelector = () => root;
  vm.runInNewContext(source, {
    document: doc, window: win, matchMedia: () => motion,
    setTimeout: (fn, delay) => { const id = ++serial; timers.set(id, { fn, delay }); return id; },
    clearTimeout: id => timers.delete(id),
  });
  return {
    slides, dots, nodes, root, doc, motion,
    click: key => nodes[key].fire('click'),
    active: () => slides.findIndex(slide => slide.classes.has('is-active')),
    scheduled: () => [...timers.values()].filter(t => t.delay === 10000).length,
    async tick() {
      const entry = [...timers].find(([, task]) => task.delay === 10000);
      assert.ok(entry, 'Autoplay should be scheduled');
      timers.delete(entry[0]); await entry[1].fn();
    },
    pending(i) { slides[i].image.complete = false; slides[i].image.naturalWidth = 0; },
    loaded(i, ok = true) {
      slides[i].image.complete = true; slides[i].image.naturalWidth = ok ? 1024 : 0;
      return slides[i].image.fire(ok ? 'load' : 'error');
    },
  };
}
test('autoplay changes the photo, attribution, counter and project link together', async () => {
  const f = fixture();
  assert.equal(f.nodes['.portfolio-controls'].hidden, false);
  assert.equal(f.scheduled(), 1);
  await f.tick();
  assert.equal(f.active(), 1);
  assert.equal(f.nodes['[data-portfolio-name]'].textContent, 'Pinares');
  assert.equal(f.nodes['.image-credit'].textContent, 'Crédito 1');
  assert.equal(f.nodes['[data-portfolio-project]'].href, '/proyectos/1/');
  assert.equal(f.nodes['[data-portfolio-count]'].textContent, '02 / 06');
  assert.equal(f.slides.filter(s => s.attrs['aria-hidden'] === 'false').length, 1);
  assert.equal(f.dots.filter(s => s.attrs['aria-pressed'] === 'true').length, 1);
});
test('arrows wrap and every indicator selects its original image', async () => {
  const f = fixture();
  await f.click('[data-portfolio-prev]'); assert.equal(f.active(), 5);
  await f.click('[data-portfolio-next]'); assert.equal(f.active(), 0);
  for (let i = 0; i < 6; ++i) {
    await f.dots[i].fire('click'); assert.equal(f.active(), i);
  }
  assert.equal(f.scheduled(), 0, 'Manual navigation stops automatic rotation');
});
test('pause, resume, hover, focus and page visibility suspend rotation', async () => {
  const f = fixture();
  await f.click('[data-portfolio-play]'); assert.equal(f.scheduled(), 0);
  await f.click('[data-portfolio-play]'); assert.equal(f.scheduled(), 1);
  await f.root.fire('mouseenter'); assert.equal(f.scheduled(), 0);
  await f.root.fire('mouseleave'); assert.equal(f.scheduled(), 1);
  await f.root.fire('focusin'); assert.equal(f.scheduled(), 0);
  await f.root.fire('focusout', { relatedTarget: null }); assert.equal(f.scheduled(), 1);
  f.doc.hidden = true; await f.doc.fire('visibilitychange'); assert.equal(f.scheduled(), 0);
  f.doc.hidden = false; await f.doc.fire('visibilitychange'); assert.equal(f.scheduled(), 1);
});
test('reduced motion disables autoplay while keeping manual controls usable', async () => {
  const f = fixture(true);
  assert.equal(f.scheduled(), 0);
  assert.equal(f.nodes['[data-portfolio-play]'].attrs['aria-label'], 'Reproducir presentación');
  await f.click('[data-portfolio-next]'); assert.equal(f.active(), 1);
  assert.equal(f.scheduled(), 0);
});
test('slow or failed images never replace the currently visible photo with a blank', async () => {
  const f = fixture();
  f.pending(1);
  const change = f.click('[data-portfolio-next]');
  assert.equal(f.active(), 0);
  await f.loaded(1, false); await change;
  assert.equal(f.active(), 0);
  assert.match(f.nodes['[data-portfolio-status]'].textContent, /No se pudo cargar/);
  assert.equal(f.scheduled(), 0);
});
test('a late image response cannot override the latest user selection', async () => {
  const f = fixture();
  f.pending(1);
  const slow = f.click('[data-portfolio-next]');
  await f.dots[3].fire('click'); assert.equal(f.active(), 3);
  await f.loaded(1); await slow;
  assert.equal(f.active(), 3);
});
test('keyboard navigation and pausing cancel pending changes correctly', async () => {
  const f = fixture();
  await f.nodes['.portfolio-controls'].fire('keydown', { key: 'End', preventDefault() {} });
  assert.equal(f.active(), 5);
  await f.nodes['.portfolio-controls'].fire('keydown', { key: 'Home', preventDefault() {} });
  assert.equal(f.active(), 0);
  f.pending(1);
  const slow = f.click('[data-portfolio-next]');
  await f.click('[data-portfolio-play]');
  await f.loaded(1); await slow;
  assert.equal(f.active(), 0);
});
