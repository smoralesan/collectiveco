const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../source/editorial/contact-atlas.js'), 'utf8');
const html = fs.readFileSync(path.join(__dirname, '../dist/hablemos/index.html'), 'utf8');
const atlas = JSON.parse(html.match(/data-contact-atlas>(.*?)<\/script>/s)[1]);
const plain = value => JSON.parse(JSON.stringify(value));
const settle = () => new Promise(setImmediate);

function element(dataset = {}) {
  const classes = new Set();
  return {
    dataset, textContent: '', hidden: false, children: [], attributes: {}, events: {}, style: {},
    classList: {
      add: name => classes.add(name), remove: name => classes.delete(name), contains: name => classes.has(name),
      toggle(name, yes) { if (yes) classes.add(name); else classes.delete(name); },
    },
    setAttribute(name, value) { this.attributes[name] = value; },
    addEventListener(name, callback) { this.events[name] = callback; },
    append(...children) { this.children.push(...children); },
    appendChild(child) { this.children.push(child); },
    querySelector() { return this.paragraph ||= element(); },
    click() { this.events.click?.(); },
  };
}
function fixture({ token = 'pk.test-token', pendingPinares = false } = {}) {
  const data = plain(atlas);
  if (pendingPinares) data.projects.find(p => p.id === 'pinares').coords = null;
  const filters = ['all', ...data.cities.map(c => c.id)].map(cityFilter => element({ cityFilter }));
  const groups = data.cities.map(c => element({ cityGroup: c.id }));
  const rows = data.projects.map(p => element({ atlasProject: p.id }));
  const buttons = data.projects.filter(p => p.coords).map(p => element({ projectFocus: p.id }));
  const container = element(), state = element(), note = element();
  const root = {
    querySelector(s) { return ({
      '[data-contact-map]': container, '[data-contact-atlas]': { textContent: JSON.stringify(data) },
      '[data-map-state]': state, '[data-map-selection-note]': note,
    })[s]; },
    querySelectorAll(s) { return ({
      '[data-city-filter]': filters, '[data-city-group]': groups,
      '[data-atlas-project]': rows, '[data-project-focus]': buttons,
    })[s] || []; },
  };
  const maps = [], popups = [];
  class Map {
    constructor(options) { this.options = options; this.events = {}; this.layers = []; maps.push(this); }
    addControl() {}
    addSource(id, options) {
      this.source = { ...options, setData(data) { this.data = data; },
        getClusterExpansionZoom(id, cb) { cb(null, 14); } };
    }
    addLayer(options) { this.layers.push(options); }
    getSource() { return this.source; }
    fitBounds(bounds, options) { this.bounds = bounds.points; this.boundsOptions = options; }
    flyTo(options) { this.flight = options; }
    easeTo(options) { this.expansion = options; }
    getCanvas() { return container; }
    on(event, layer, callback) { this.events[event + (callback ? ':' + layer : '')] = callback || layer; }
    emit(event, value) { this.events[event]?.(value); }
  }
  class Popup {
    constructor() { popups.push(this); }
    setLngLat(coords) { this.coords = coords; return this; }
    setDOMContent(content) { this.content = content; return this; }
    addTo() { return this; }
    remove() { this.removed = true; }
  }
  class LngLatBounds { constructor() { this.points = []; } extend(coords) { this.points.push(coords); return this; } }
  const window = { matchMedia: () => ({ matches: true }), mapboxgl: { Map, Popup, LngLatBounds,
    supported: () => true, NavigationControl: class {} } };
  vm.runInNewContext(source, { window, document: { createElement: () => element() }, console });
  window.CollectiveAtlas.mount(root, Promise.resolve({ mapboxToken: token }));
  return { maps, popups, filters, groups, rows, buttons, state, note, data,
    async load() { await settle(); maps[0].emit('load'); return maps[0]; },
    filter: id => filters.find(f => f.dataset.cityFilter === id).click(),
    focus: id => buttons.find(b => b.dataset.projectFocus === id).click() };
}

test('all nine published building pins are rendered without the hidden project', async () => {
  const f = fixture(), map = await f.load();
  assert.equal(map.source.data.features.length, 9);
  assert.equal(map.source.cluster, true);
  assert.equal(f.state.hidden, true);
  assert.equal(map.layers.length, 4);
  assert.equal(map.source.data.features.some(x => x.properties.id === 'bosque'), false);
  const pinares = map.source.data.features.find(x => x.properties.id === 'pinares');
  assert.deepEqual(plain(pinares.geometry.coordinates), [-75.68953518072179, 4.80206930903466]);
  assert.equal(map.bounds.length, 9);
  assert.match(f.note.textContent, /9 ubicaciones/);
});
test('city filters selected before initialization survive loading and Ver todos restores every pin', async () => {
  const f = fixture();
  f.filter('pereira');
  const map = await f.load();
  assert.equal(map.source.data.features.length, 1);
  assert.equal(map.source.data.features[0].properties.id, 'pinares');
  assert.deepEqual(plain(map.flight.center), [-75.68953518072179, 4.80206930903466]);
  assert.equal(f.groups.find(g => g.dataset.cityGroup === 'bogota').classList.contains('is-dimmed'), true);
  f.filter('all');
  assert.equal(map.source.data.features.length, 9);
  assert.equal(f.filters[0].attributes['aria-pressed'], 'true');
});
test('a project selected while loading opens its exact location and the correct safe links', async () => {
  const f = fixture();
  f.focus('pinares');
  const map = await f.load(), popup = f.popups.at(-1);
  assert.deepEqual(plain(map.flight.center), [-75.68953518072179, 4.80206930903466]);
  assert.equal(map.flight.zoom, 16);
  assert.equal(map.flight.duration, 0);
  assert.match(popup.content.children[1].textContent, /Vivienda Turística/);
  assert.match(popup.content.children[2].textContent, /Pinares, Pereira/);
  assert.match(popup.content.children[3].textContent, /confirmada/);
  const links = popup.content.children[4].children;
  assert.equal(links.length, 2);
  assert.match(links[0].href, /pinares-pereira-vivienda-turistica/);
  assert.equal(links[1].rel, 'noopener noreferrer');
  assert.match(links[1].href, /^https:\/\/www.google.com\/maps\//);
  assert.equal(f.rows.find(r => r.dataset.atlasProject === 'pinares').classList.contains('is-active'), true);
});
test('individual marker clicks select the building and clusters expand to their own bounds', async () => {
  const f = fixture(), map = await f.load();
  map.emit('click:project-points', { features: [{ properties: { id: 'magnolio' } }] });
  assert.deepEqual(plain(f.popups.at(-1).coords), [-74.0457883, 4.680802]);
  assert.match(f.popups.at(-1).content.children[2].textContent, /97 #11A-52/);
  assert.equal(map.source.data.features.length, 8);
  map.emit('click:project-clusters', { features: [{ properties: { cluster_id: 1 }, geometry: { coordinates: [-74.05, 4.68] } }] });
  assert.equal(map.expansion.zoom, 14);
  assert.deepEqual(plain(map.expansion.center), [-74.05, 4.68]);
  f.filter('all');
  assert.equal(f.popups.at(-1).removed, true);
});
test('unconfirmed future locations never receive a fabricated city-centre marker', async () => {
  const f = fixture({ pendingPinares: true }), map = await f.load();
  assert.equal(map.source.data.features.length, 8);
  f.filter('pereira');
  assert.equal(map.source.data.features.length, 0);
  assert.match(f.note.textContent, /Pendiente de confirmación: Pinares/);
});
test('an unavailable token or map load error explains the problem without removing addresses', async () => {
  const f = fixture({ token: null }); await settle();
  assert.equal(f.maps.length, 0);
  assert.match(f.state.querySelector('p').textContent, /direcciones y enlaces de Google Maps siguen disponibles/);
  assert.equal(f.rows.length, 9);
  const g = fixture(); await settle();
  g.maps[0].emit('error');
  assert.equal(g.state.classList.contains('is-error'), true);
  assert.match(g.state.querySelector('p').textContent, /No pudimos cargar/);
});
