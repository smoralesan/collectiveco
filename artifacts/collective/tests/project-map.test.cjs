const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../source/editorial/project-map.js'), 'utf8');

function fixture({ token = 'pk.fake-public-token', supported = true, reduced = false } = {}) {
  const result = { markers: [], requests: [] };
  const status = { hidden: false, textContent: '' };
  const reset = { disabled: true, addEventListener: (_, fn) => { result.reset = fn; } };
  const root = {
    dataset: { longitude: '-75.68953518072179', latitude: '4.80206930903466',
      mapConfig: '../../contacto/config', projectName: 'Pinares', projectDescription: 'Pereira · Vivienda Turística' },
    querySelector: selector => selector === '[data-map-status]' ? status : selector === '[data-map-reset]' ? reset : {},
  };
  class Map {
    constructor(options) { result.options = options; result.map = this; this.events = {}; }
    addControl() {}
    on(event, fn) { this.events[event] = fn; }
    resize() { result.resized = true; }
    flyTo(options) { result.flyTo = options; }
  }
  class Marker {
    setLngLat(center) { result.markers.push(center); return this; }
    setPopup() { return this; }
    addTo() { return this; }
    togglePopup() { result.popupVisible = true; return this; }
  }
  class Popup { setDOMContent() { return this; } }
  vm.runInNewContext(source, {
    document: { querySelectorAll: () => [root], createElement: () => ({ append() {} }) },
    window: { matchMedia: () => ({ matches: reduced }), mapboxgl: { Map, Marker, Popup, NavigationControl: class {}, supported: () => supported } },
    fetch: async url => { result.requests.push(url); return { ok: true, json: async () => ({ mapboxToken: token }) }; },
    AbortSignal,
  });
  return { result, status, reset };
}
const settle = () => new Promise(setImmediate);

test('Pinares uses the exact coordinates in longitude-latitude order and can recenter', async () => {
  const f = fixture(); await settle();
  assert.deepEqual(Array.from(f.result.options.center), [-75.68953518072179, 4.80206930903466]);
  assert.equal(f.result.requests[0], '../../contacto/config');
  assert.equal(f.reset.disabled, true);
  f.result.map.events.load();
  assert.deepEqual(Array.from(f.result.markers[0]), [-75.68953518072179, 4.80206930903466]);
  assert.equal(f.result.popupVisible, true);
  assert.equal(f.status.hidden, true);
  assert.equal(f.reset.disabled, false);
  f.result.reset();
  assert.equal(f.result.flyTo.zoom, 15.5);
  assert.deepEqual(Array.from(f.result.flyTo.center), [-75.68953518072179, 4.80206930903466]);
});
test('missing configuration and unsupported browsers show a visible explanation', async () => {
  for (const options of [{ token: null }, { supported: false }]) {
    const f = fixture(options); await settle();
    assert.equal(f.result.map, undefined);
    assert.equal(f.status.hidden, false);
    assert.match(f.status.textContent, /coordenadas/);
    assert.equal(f.reset.disabled, true);
  }
});
test('map errors remain explicit and reduced-motion disables animated recentering', async () => {
  const f = fixture({ reduced: true }); await settle();
  f.result.map.events.error();
  assert.match(f.status.textContent, /No pudimos cargar/);
  f.result.map.events.load();
  assert.equal(f.status.hidden, true);
  f.result.reset();
  assert.equal(f.result.flyTo.duration, 0);
});
