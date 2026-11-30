const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../source/editorial/image-lightbox.js'), 'utf8');

function fixture({ supported = true, mobile = false, restricted = true, count = 3 } = {}) {
  const created = [], events = {}, classes = new Set();
  function node(tag) {
    const n = { tagName: tag.toUpperCase(), className: '', dataset: {}, children: [], attributes: {},
      listeners: {}, textContent: '', hidden: false, isConnected: true,
      setAttribute(k, v) { this.attributes[k] = v; },
      addEventListener(k, fn) { (this.listeners[k] ||= []).push(fn); },
      emit(k, event = {}) { (this.listeners[k] || []).forEach(fn => fn(event)); },
      append(...children) { children.forEach(child => this.appendChild(child)); },
      appendChild(child) {
        if (child.parentNode) child.parentNode.children.splice(child.parentNode.children.indexOf(child), 1);
        this.children.push(child); child.parentNode = this;
      },
      insertBefore(child, before) { this.children.splice(this.children.indexOf(before), 0, child); child.parentNode = this; },
      replaceChildren(...children) { this.children.forEach(c => { c.parentNode = null; }); this.children = []; this.append(...children); },
      focus(options) { this.focused = options || true; },
      querySelector() { return this.caption || null; },
    };
    if (tag === 'dialog' && supported) {
      n.showModal = () => { n.open = true; n.showCount = (n.showCount || 0) + 1; };
      n.close = () => { n.open = false; n.emit('close'); };
    }
    created.push(n);
    return n;
  }
  const body = node('body');
  const images = Array.from({ length: count }, (_, i) => {
    const figure = node('figure'), image = node('img');
    image.src = 'https://example.org/media/original-' + i + '.png?v=original';
    image.alt = 'Espacio ' + i;
    figure.caption = { textContent: 'Descripción ' + i };
    image.closest = selector => selector === 'figure' ? figure : null;
    figure.appendChild(image); body.appendChild(figure);
    return image;
  });
  // Linked project cards and decorative images must keep their existing behavior.
  const linked = node('img'); linked.alt = 'Ver proyecto'; linked.closest = () => ({});
  const decorative = node('img'); decorative.alt = '';
  const root = { hasAttribute: () => restricted, classList: { add: x => classes.add(x), remove: x => classes.delete(x) } };
  const window = { matchMedia: () => ({ matches: mobile }), addEventListener: (name, fn) => { events[name] = fn; } };
  vm.runInNewContext(source, { document: { body, documentElement: root, querySelectorAll: () => [...images, linked, decorative],
    createElement: node }, window });
  const find = cls => created.find(n => n.className === cls);
  return { created, classes, events, window, images, linked,
    dialog: find('clb-dialog'), stage: find('clb-stage'), counter: find('clb-counter'),
    triggers: created.filter(n => n.className === 'clb-trigger'), find,
    click(n) { n.emit('click', { target: n }); },
    photo() { return find('clb-stage').children.find(n => n.tagName === 'IMG'); },
  };
}

test('only unlinked editorial images open a native modal at their original URL', () => {
  const f = fixture();
  assert.equal(f.triggers.length, 3);
  assert.equal(f.linked.parentNode, undefined);
  assert.equal(f.triggers[0].attributes['aria-haspopup'], 'dialog');
  f.click(f.triggers[1]);
  assert.equal(f.dialog.open, true);
  assert.equal(f.find('clb-close').focused.preventScroll, true);
  assert.equal(f.classes.has('clb-is-open'), true);
  assert.equal(f.photo().src, f.images[1].src);
  assert.equal(f.photo().alt, 'Espacio 1');
  assert.equal(f.counter.textContent, 'Imagen 2 de 3');
  assert.equal(f.find('clb-caption').textContent, 'Descripción 1');
  assert.equal(f.find('clb-original').href, f.images[1].src);
  f.photo().emit('load');
  assert.equal(f.photo().hidden, false);
  assert.equal(f.find('clb-message').hidden, true);
});
test('arrow controls and keyboard navigation cycle through the gallery', () => {
  const f = fixture();
  f.click(f.triggers[0]);
  const arrows = f.created.filter(n => n.className === 'clb-arrow');
  f.click(arrows[0]);
  assert.equal(f.counter.textContent, 'Imagen 3 de 3');
  f.click(arrows[1]);
  assert.equal(f.counter.textContent, 'Imagen 1 de 3');
  let prevented = false;
  f.dialog.emit('keydown', { key: 'ArrowRight', preventDefault() { prevented = true; } });
  assert.equal(prevented, true);
  assert.equal(f.photo().src, f.images[1].src);
});
test('close button, backdrop and native close restore scroll and the original focused trigger', () => {
  const f = fixture();
  f.click(f.triggers[0]);
  f.click(f.find('clb-close'));
  assert.equal(f.dialog.open, false);
  assert.equal(f.classes.has('clb-is-open'), false);
  assert.equal(f.triggers[0].focused.preventScroll, true);
  f.click(f.triggers[1]);
  f.dialog.emit('click', { target: f.stage });
  assert.equal(f.dialog.open, false);
  f.click(f.triggers[2]);
  f.dialog.close(); // Same close event used by the browser's native Escape handling.
  assert.equal(f.triggers[2].focused.preventScroll, true);
  assert.equal(f.stage.children.length, 0);
});
test('image failures are explicit and stale image responses cannot replace the current state', () => {
  const f = fixture();
  f.click(f.triggers[0]);
  const old = f.photo();
  f.dialog.emit('keydown', { key: 'ArrowRight', preventDefault() {} });
  old.emit('load');
  assert.equal(f.photo().hidden, true);
  f.photo().emit('error');
  assert.match(f.find('clb-message').textContent, /No pudimos cargar/);
  assert.equal(f.find('clb-original').href, f.images[1].src);
  f.dialog.emit('keydown', { key: 'ArrowRight', preventDefault() {} });
  f.photo().emit('load');
  assert.equal(f.photo().hidden, false);
  assert.equal(f.find('clb-message').hidden, true);
});
test('the existing mobile restriction remains enforced and a restricted resize closes the modal', () => {
  const f = fixture({ mobile: true });
  f.click(f.triggers[0]);
  assert.notEqual(f.dialog.open, true);
  const g = fixture();
  g.click(g.triggers[0]);
  g.window.matchMedia = () => ({ matches: true });
  g.events.resize();
  assert.equal(g.dialog.open, false);
});
test('unsupported browsers receive original-file links, and single images hide navigation', () => {
  const f = fixture({ supported: false });
  assert.equal(f.triggers[0].tagName, 'A');
  assert.equal(f.triggers[0].href, f.images[0].src);
  assert.equal(f.triggers[0].rel, 'noopener noreferrer');
  const g = fixture({ count: 1 });
  assert.equal(g.created.filter(n => n.className === 'clb-arrow').every(n => n.hidden), true);
  assert.ok(g.find('clb-viewer clb-single'));
});
