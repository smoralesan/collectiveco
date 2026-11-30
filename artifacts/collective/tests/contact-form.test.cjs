const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../source/editorial/contact.js'), 'utf8');

function element(value = '', type = 'text') {
  const classes = new Set();
  return {
    value, type, tagName: 'INPUT', checked: false, textContent: '', hidden: true,
    attributes: {}, listeners: {}, children: [],
    classList: { add: (...a) => a.forEach(x => classes.add(x)), remove: (...a) => a.forEach(x => classes.delete(x)),
      contains: x => classes.has(x), toggle: (x, yes) => { if (yes) classes.add(x); else classes.delete(x); } },
    setAttribute(k, v) { this.attributes[k] = v; },
    addEventListener(k, fn) {
      const previous = this.listeners[k];
      this.listeners[k] = previous ? (...args) => { previous(...args); fn(...args); } : fn;
    },
    appendChild(el) { this.children.push(el); },
    focus() { this.focused = true; },
  };
}
function fixture({ land = false, reply = async () => ({ ok: false, status: 503, json: async () => ({ ok: false, message: 'No se ha enviado.' }) }) } = {}) {
  const values = {
    kind: land ? 'land' : 'contact', name: 'Visitante de prueba', email: 'visitor@example.org',
    city: 'Bogotá', phone: '', project: 'Bosque', interest: '', message: 'Quiero recibir información.',
    consent: '', website: '',
    ...(land ? { landLocation: 'Zona norte', landArea: '500.5', landRelationship: 'propietario', landExpectation: '' } : {}),
  };
  const elements = Object.fromEntries(Object.entries(values).map(([k, v]) => [k, element(v)]));
  elements.consent.type = 'checkbox'; elements.consent.checked = true;
  const wrappers = Object.fromEntries(Object.keys(values).map(k => {
    const wrap = element(); wrap.error = element(); wrap.querySelector = () => wrap.error; return [k, wrap];
  }));
  const form = element(), status = element(), submit = element(), label = element();
  const projectSummary = element(), messageHint = element();
  if (!land) {
    elements.project.tagName = 'SELECT';
    Object.defineProperty(elements.project, 'selectedOptions', { get: () => [{
      getAttribute: () => ({ Bosque: 'Tenjo | Wellness Club · Preventas', Pinares: 'Pereira | Vivienda Turística · Preventas' })[elements.project.value] || '',
    }] });
  }
  label.textContent = 'Enviar mensaje';
  submit.querySelector = () => label;
  form.elements = elements;
  form.querySelector = selector => selector === '[data-form-status]' ? status : selector === '.cx-submit' ? submit :
    selector === '[data-project-summary]' ? (land ? null : projectSummary) : selector === '#cx-message-hint' ? messageHint : wrappers[selector.match(/data-field="([^"]+)"/)?.[1]];
  form.querySelectorAll = () => Object.values(wrappers).filter(w => w.classList.contains('is-valid'));
  form.reset = () => { form.didReset = true; Object.values(elements).forEach(el => { el.value = ''; el.checked = false; }); form.listeners.reset?.(); };
  const notice = element();
  const root = {
    getAttribute: () => '../',
    querySelector: s => s === '[data-contact-form]' ? form : s === '[data-delivery-notice]' ? notice : null,
    querySelectorAll: () => [],
  };
  const posts = [];
  const crypto = { randomUUID: () => '12345678-1234-1234-1234-123456789012' };
  const fetch = async (url, options) => {
    if (url.endsWith('/config')) return { ok: true, json: async () => ({ deliveryAvailable: false }) };
    posts.push({ url, options, payload: JSON.parse(options.body) });
    return reply(posts.length);
  };
  vm.runInNewContext(source, {
    document: { querySelector: () => root, createElement: () => element(), createTextNode: text => ({ textContent: text }) },
    window: { matchMedia: () => ({ matches: true }), crypto }, crypto, fetch,
    AbortController, setTimeout, clearTimeout, console,
  });
  return { form, status, submit, label, elements, wrappers, posts, notice, projectSummary, messageHint,
    submitForm: () => form.listeners.submit({ preventDefault() {} }) };
}
const settle = () => new Promise(setImmediate);

test('unconfigured delivery is visible and a failed send retains the typed information', async () => {
  const f = fixture(); await settle();
  assert.equal(f.notice.hidden, false);
  f.submitForm(); await settle();
  assert.equal(f.posts.length, 1);
  assert.equal(f.form.didReset, undefined);
  assert.equal(f.elements.email.value, 'visitor@example.org');
  assert.match(f.status.textContent, /No se ha enviado/);
  assert.equal(f.form.attributes['aria-busy'], 'false');
  assert.equal(f.posts[0].payload.consent, true);
  assert.equal(f.posts[0].options.headers['Idempotency-Key'], '12345678-1234-1234-1234-123456789012');
  f.submitForm(); await settle();
  assert.equal(f.posts[1].options.headers['Idempotency-Key'], f.posts[0].options.headers['Idempotency-Key']);
});
test('both HTTP success and an explicit acknowledgement are required before clearing fields', async () => {
  for (const response of [
    { ok: true, status: 200, json: async () => ({ ok: false }) },
    { ok: false, status: 502, json: async () => ({ ok: true }) },
  ]) {
    const f = fixture({ reply: async () => response });
    f.submitForm(); await settle();
    assert.equal(f.form.didReset, undefined);
    assert.equal(f.elements.name.value, 'Visitante de prueba');
  }
  const f = fixture({ reply: async () => ({ ok: true, status: 200, json: async () => ({ ok: true, message: 'Mensaje enviado.' }) }) });
  f.submitForm(); await settle();
  assert.equal(f.form.didReset, true);
  assert.equal(f.status.textContent, 'Mensaje enviado.');
});
test('invalid consent blocks a request, and server field errors are visible with focus', async () => {
  const f = fixture({ reply: async () => ({ ok: false, status: 400, json: async () => ({ ok: false, fields: { city: 'Revisa tu ciudad.' } }) }) });
  f.elements.consent.checked = false; f.submitForm(); await settle();
  assert.equal(f.posts.length, 0);
  assert.equal(f.elements.consent.focused, true);
  f.elements.consent.checked = true; f.submitForm(); await settle();
  assert.equal(f.wrappers.city.error.textContent, 'Revisa tu ciudad.');
  assert.equal(f.elements.city.focused, true);
});
test('land submissions use the same endpoint and send a numeric area', async () => {
  const f = fixture({ land: true }); f.submitForm(); await settle();
  assert.equal(f.posts[0].url, '../contacto/enviar');
  assert.equal(f.posts[0].payload.kind, 'land');
  assert.equal(f.posts[0].payload.landArea, 500.5);
  assert.equal(f.posts[0].payload.landRelationship, 'propietario');
});
test('pending requests cannot be submitted twice', async () => {
  let resolve;
  const f = fixture({ reply: () => new Promise(r => { resolve = r; }) });
  f.submitForm(); f.submitForm(); await settle();
  assert.equal(f.posts.length, 1);
  assert.equal(f.form.attributes['aria-busy'], 'true');
  assert.equal(f.submit.disabled, true);
  resolve({ ok: false, status: 503, json: async () => ({ ok: false }) }); await settle();
  assert.equal(f.form.attributes['aria-busy'], 'false');
  assert.equal(f.submit.disabled, false);
});

test('project selection shows its context, updates and can be cleared without changing the payload', async () => {
  const f = fixture();
  assert.equal(f.projectSummary.hidden, false);
  assert.match(f.projectSummary.textContent, /Wellness Club/);
  f.elements.project.value = 'Pinares'; f.elements.project.listeners.change();
  assert.match(f.projectSummary.textContent, /Pereira/);
  f.submitForm(); await settle();
  assert.equal(f.posts[0].payload.project, 'Pinares');
  f.elements.project.value = ''; f.elements.project.listeners.change();
  assert.equal(f.projectSummary.hidden, true);
  f.submitForm(); await settle();
  assert.equal(f.posts[1].payload.project, '');
});
test('message counter updates and validation matches the city and message limits', async () => {
  const f = fixture();
  f.elements.message.value = 'Mensaje de prueba'; f.elements.message.listeners.input();
  assert.match(f.messageHint.textContent, /^17 \/ 4000/);
  f.elements.city.value = 'A'; f.submitForm(); await settle();
  assert.equal(f.posts.length, 0);
  assert.equal(f.elements.city.focused, true);
  f.elements.city.value = 'Bogotá'; f.elements.message.value = 'a'.repeat(4001);
  f.submitForm(); await settle();
  assert.equal(f.posts.length, 0);
  assert.match(f.wrappers.message.error.textContent, /máximo 4000/);
});
