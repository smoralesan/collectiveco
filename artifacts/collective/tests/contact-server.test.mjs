import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { contactConfig, validateContact, emailPayload, createContactHandler } from '../contact-server.mjs';

const submission = {
  kind: 'contact', name: 'Visitante de prueba', email: 'visitante@example.org',
  phone: '', city: 'Bogotá', project: 'Pinares', interest: '', message: 'Me gustaría conocer el proyecto.',
  consent: true, website: '',
};
const enabled = { RESEND_API_KEY: 'test-only-not-a-real-key', CONTACT_FROM_EMAIL: 'website@example.org' };

async function withServer(options, run) {
  const handle = createContactHandler(options);
  const server = createServer(async (req, res) => {
    if (!await handle(req, res, new URL(req.url, 'http://test.invalid').pathname)) {
      res.writeHead(404); res.end();
    }
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  try { await run(`http://127.0.0.1:${server.address().port}`); }
  finally { await new Promise(r => server.close(r)); }
}
const post = (base, data = submission, headers = {}) => fetch(base + '/contacto/enviar', {
  method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(data),
});

test('public configuration exposes only a public map token and a delivery flag', () => {
  assert.deepEqual(contactConfig({ MAPBOX_PUBLIC_TOKEN: 'pk.public-test', ...enabled }),
    { mapboxToken: 'pk.public-test', deliveryAvailable: true });
  assert.deepEqual(contactConfig({ MAPBOX_PUBLIC_TOKEN: 'sk.not-public', RESEND_API_KEY: 'test' }),
    { mapboxToken: null, deliveryAvailable: false });
});

test('a stale form cannot request a temporarily hidden project', () => {
  assert.ok(validateContact({ ...submission, project: '  bOsQuE  ' }).fields.project);
  assert.equal(validateContact(submission).fields.project, undefined);
});
test('contact and land validation requires consent, valid email, message and positive numeric area', () => {
  assert.deepEqual(validateContact(submission).fields, {});
  for (const bad of [null, [], '', { ...submission, consent: 'true' }, { ...submission, email: 'x\r\nBcc:attacker@example.org' },
    { ...submission, message: '' }, { ...submission, kind: 'other' }, { ...submission, website: 'spam' }]) {
    assert.ok(Object.keys(validateContact(bad).fields).length);
  }
  const land = { ...submission, kind: 'land', landLocation: 'Bogotá, zona norte', landArea: '700.5', landRelationship: 'Propietario' };
  assert.deepEqual(validateContact(land).fields, {});
  assert.equal(validateContact(land).data.landArea, 700.5);
  for (const area of ['', 0, -1, Infinity, {}, 'abc']) {
    assert.ok(validateContact({ ...land, landArea: area }).fields.landArea);
  }
  assert.ok(validateContact({ ...land, landLocation: '' }).fields.landLocation);
});
test('delivery recipient is server-owned, reply-to belongs to the visitor and land details are included', () => {
  const data = validateContact({ ...submission, kind: 'land', landLocation: 'Zona de prueba',
    landArea: 800, landRelationship: 'Propietario', landExpectation: 'Desarrollo conjunto', to: 'other@example.org' }).data;
  const mail = emailPayload(data, enabled);
  assert.deepEqual(mail.to, ['juan.rojas@collectivedevelopers.co']);
  assert.equal(mail.reply_to, submission.email);
  assert.match(mail.text, /Área del lote \(m²\):\n800/);
  assert.match(mail.text, /Desarrollo conjunto/);
  assert.match(mail.text, /Autorizó el tratamiento/);
});
test('missing email connection returns 503, never fake success', async () => {
  await withServer({ env: {} }, async base => {
    const response = await post(base);
    assert.equal(response.status, 503);
    const result = await response.json();
    assert.equal(result.ok, false);
    assert.match(result.message, /no se ha enviado/);
  });
});
test('delivery succeeds only with a provider message identifier and uses idempotency', async () => {
  let captured;
  await withServer({ env: enabled, fetchImpl: async (url, options) => {
    captured = { url, options }; return { ok: true, json: async () => ({ id: 'test-message-id' }) };
  } }, async base => {
    const response = await post(base, submission, { 'Idempotency-Key': '12345678-1234-1234-1234-123456789012' });
    assert.equal(response.status, 200);
    assert.equal((await response.json()).ok, true);
    assert.equal(captured.url, 'https://api.resend.com/emails');
    assert.equal(JSON.parse(captured.options.body).reply_to, submission.email);
    assert.equal(captured.options.headers['Idempotency-Key'], '12345678-1234-1234-1234-123456789012');
    const changed = await post(base, { ...submission, message: 'Un mensaje diferente de prueba.' },
      { 'Idempotency-Key': '12345678-1234-1234-1234-123456789012' });
    assert.equal(changed.status, 409);
  });
});
test('provider rejection or missing acknowledgement returns an explicit error', async () => {
  for (const mock of [
    async () => ({ ok: false, json: async () => ({ message: 'test upstream error' }) }),
    async () => ({ ok: true, json: async () => ({}) }),
    async () => { throw new Error('test timeout'); },
  ]) {
    await withServer({ env: enabled, fetchImpl: mock }, async base => {
      const response = await post(base);
      assert.equal(response.status, 502);
      assert.equal((await response.json()).ok, false);
    });
  }
});
test('cross-site requests, invalid inputs and oversized bodies are rejected before sending', async () => {
  let calls = 0;
  await withServer({ env: enabled, fetchImpl: async () => { calls++; throw new Error('Must not send'); } }, async base => {
    assert.equal((await post(base, submission, { Origin: 'https://external.example' })).status, 403);
    assert.equal((await post(base, { ...submission, consent: false })).status, 400);
    assert.equal((await post(base, { ...submission, message: 'x'.repeat(25000) })).status, 413);
    assert.equal((await fetch(base + '/contacto/enviar', { method: 'POST', body: 'not JSON' })).status, 415);
    assert.equal((await fetch(base + '/contacto/enviar')).status, 405);
    assert.equal((await fetch(base + '/contacto/config', { method: 'POST' })).status, 405);
    assert.equal(calls, 0);
  });
});
test('abuse protection limits repeated attempts', async () => {
  await withServer({ env: {} }, async base => {
    for (let n = 0; n < 5; n++) assert.equal((await post(base)).status, 503);
    assert.equal((await post(base)).status, 429);
  });
});
