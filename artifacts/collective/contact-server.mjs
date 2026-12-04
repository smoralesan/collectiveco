import { createHash, randomUUID } from 'node:crypto';
import { isHiddenProjectName } from './project-visibility.mjs';

const EMAIL = /^[^\s<>@\r\n]+@[^\s<>@\r\n]+\.[^\s<>@\r\n]+$/;
const RECIPIENT = 'juan.rojas@collectivedevelopers.co';
const LIMIT = 20 * 1024;
const WINDOW = 15 * 60 * 1000;

export function contactConfig(env = process.env) {
  const token = env.MAPBOX_PUBLIC_TOKEN || '';
  return {
    mapboxToken: token.startsWith('pk.') ? token : null,
    deliveryAvailable: Boolean(env.RESEND_API_KEY && EMAIL.test(env.CONTACT_FROM_EMAIL || '')),
  };
}

export function validateContact(input) {
  const fields = {};
  if (!input || typeof input !== 'object' || Array.isArray(input)) {
    return { fields: { form: 'Revisa los datos del formulario.' } };
  }
  const data = {};
  const text = (key, min, max, label) => {
    const value = typeof input[key] === 'string' ? input[key].trim() : '';
    if (value.length < min || value.length > max || value.includes('\0')) {
      fields[key] = `Revisa ${label}.`;
    }
    data[key] = value;
  };
  if (!['contact', 'land'].includes(input.kind)) fields.kind = 'Selecciona un tipo de consulta válido.';
  data.kind = input.kind;
  text('name', 2, 120, 'tu nombre');
  text('email', 5, 254, 'tu correo');
  if (!EMAIL.test(data.email)) fields.email = 'Ingresa un correo válido.';
  text('phone', 0, 40, 'tu teléfono');
  text('city', 2, 100, 'tu ciudad');
  text('interest', 0, 120, 'el motivo');
  text('project', 0, 150, 'el proyecto');
  if (isHiddenProjectName(data.project)) fields.project = 'Selecciona un proyecto disponible.';
  text('message', 10, 5000, 'tu mensaje (entre 10 y 5.000 caracteres)');
  if (input.consent !== true) fields.consent = 'Debes autorizar el tratamiento de datos para enviar.';
  if (input.website) fields.website = 'No fue posible validar la solicitud.';
  if (input.kind === 'land') {
    text('landLocation', 3, 300, 'la ubicación del lote');
    text('landRelationship', 2, 100, 'tu relación con el lote');
    text('landExpectation', 0, 1000, 'tu expectativa');
    const area = typeof input.landArea === 'string' ? input.landArea.trim() : input.landArea;
    data.landArea = typeof area === 'number' || typeof area === 'string' ? Number(area) : NaN;
    if (!Number.isFinite(data.landArea) || data.landArea <= 0 || data.landArea > 1e9) {
      fields.landArea = 'Ingresa un área válida en m², mayor que cero.';
    }
  }
  return { data, fields };
}

export function emailPayload(data, env = process.env) {
  const labels = {
    name: 'Nombre', email: 'Correo', phone: 'Teléfono', city: 'Ciudad',
    interest: 'Motivo', project: 'Proyecto', landLocation: 'Ubicación del lote',
    landArea: 'Área del lote (m²)', landRelationship: 'Relación con el lote',
    landExpectation: 'Expectativa', message: 'Mensaje',
  };
  return {
    from: env.CONTACT_FROM_EMAIL,
    to: [RECIPIENT],
    reply_to: data.email,
    subject: data.kind === 'land' ? 'COLLECTIVE · Tengo un lote y quiero desarrollar' : 'COLLECTIVE · Nueva consulta desde Hablemos',
    text: Object.entries(labels).filter(([key]) => data[key] !== undefined && data[key] !== '')
      .map(([key, label]) => `${label}:\n${data[key]}`).join('\n\n') +
      '\n\nAutorizó el tratamiento de datos según la política de privacidad del sitio.',
  };
}

function json(res, status, body, head = false) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
  res.end(head ? undefined : JSON.stringify(body));
}

async function readBody(req) {
  if (Number(req.headers['content-length']) > LIMIT) throw Object.assign(new Error(), { status: 413 });
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > LIMIT) throw Object.assign(new Error(), { status: 413 });
    chunks.push(chunk);
  }
  try { return JSON.parse(Buffer.concat(chunks).toString('utf8')); }
  catch { throw Object.assign(new Error(), { status: 400 }); }
}

function sameOrigin(req) {
  if (req.headers['sec-fetch-site'] === 'cross-site') return false;
  const origin = req.headers.origin;
  if (!origin) return true; // Non-browser clients still need JSON and pass validation/rate limits.
  try {
    const host = new URL(origin).host;
    return [req.headers.host, req.headers['x-forwarded-host']?.split(',')[0].trim()].includes(host);
  } catch { return false; }
}

export function createContactHandler({ env = process.env, fetchImpl = fetch, now = Date.now } = {}) {
  const attempts = new Map();
  const submissions = new Map();
  function rateLimited(req) {
    const time = now();
    // Retain only anonymous hashes and counters, never the submitted personal data.
    for (const [key, value] of attempts) if (value.until <= time) attempts.delete(key);
    const ip = req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || 'unknown';
    const key = createHash('sha256').update(ip).digest('hex');
    const value = attempts.get(key) || { count: 0, until: time + WINDOW };
    value.count++;
    attempts.set(key, value);
    return value.count > 5 || attempts.size > 10000;
  }
  return async function handleContact(req, res, path) {
    if (!['/contacto/config', '/contacto/enviar'].includes(path)) return false;
    if (path === '/contacto/config') {
      if (['GET', 'HEAD'].includes(req.method)) json(res, 200, contactConfig(env), req.method === 'HEAD');
      else { res.setHeader('Allow', 'GET, HEAD'); json(res, 405, { ok: false, message: 'Método no permitido.' }); }
      return true;
    }
    if (req.method !== 'POST') {
      res.setHeader('Allow', 'POST');
      json(res, 405, { ok: false, message: 'Método no permitido.' }); return true;
    }
    if (!sameOrigin(req)) {
      json(res, 403, { ok: false, message: 'Envía tu consulta desde el formulario del sitio.' }); return true;
    }
    if (!(req.headers['content-type'] || '').toLowerCase().startsWith('application/json')) {
      json(res, 415, { ok: false, message: 'Formato de solicitud no permitido.' }); return true;
    }
    if (rateLimited(req)) {
      res.setHeader('Retry-After', '900');
      json(res, 429, { ok: false, message: 'Has realizado varios intentos. Intenta de nuevo en 15 minutos.' }); return true;
    }
    let input;
    try { input = await readBody(req); }
    catch (error) {
      json(res, error.status || 400, { ok: false, message: error.status === 413 ? 'El mensaje es demasiado extenso.' : 'No pudimos leer la solicitud.' });
      return true;
    }
    const { data, fields } = validateContact(input);
    if (Object.keys(fields).length) {
      json(res, 400, { ok: false, message: 'Revisa los campos indicados.', fields }); return true;
    }
    if (!contactConfig(env).deliveryAvailable) {
      json(res, 503, { ok: false, message: 'El envío del formulario aún no está habilitado. Tu consulta no se ha enviado. Puedes escribirnos directamente por correo; conservamos los datos en esta página mientras esté abierta.' });
      return true;
    }
    // A browser retry reuses this UUID; no duplicate notifications within the provider's retry window.
    const rawKey = req.headers['idempotency-key'];
    if (rawKey && !/^[a-zA-Z0-9-]{16,80}$/.test(rawKey)) {
      json(res, 400, { ok: false, message: 'Identificador de solicitud inválido.' }); return true;
    }
    const key = rawKey || randomUUID();
    for (const [id, value] of submissions) if (value.until < now()) submissions.delete(id);
    const digest = createHash('sha256').update(JSON.stringify(data)).digest('hex');
    const previous = submissions.get(key);
    if (previous && previous.digest !== digest) {
      json(res, 409, { ok: false, message: 'Los datos cambiaron. Envía nuevamente la consulta.' }); return true;
    }
    if (!previous && submissions.size >= 10000) {
      json(res, 503, { ok: false, message: 'El servicio está ocupado. Intenta más tarde.' }); return true;
    }
    submissions.set(key, { digest, until: now() + 24 * 60 * 60 * 1000 });
    try {
      const response = await fetchImpl('https://api.resend.com/emails', {
        method: 'POST',
        headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json', 'Idempotency-Key': key },
        body: JSON.stringify(emailPayload(data, env)), signal: AbortSignal.timeout(15000),
      });
      const result = await response.json();
      if (!response.ok || typeof result.id !== 'string' || !result.id) throw new Error('Provider rejected request');
      json(res, 200, { ok: true, message: 'Tu solicitud se envió al equipo de COLLECTIVE. Gracias por escribirnos.' });
    } catch {
      // Never log messages, addresses, credentials or upstream error payloads.
      json(res, 502, { ok: false, message: 'No pudimos confirmar el envío. Tus datos siguen en el formulario. Intenta nuevamente o escríbenos por correo.' });
    }
    return true;
  };
}
