import { createServer } from 'node:http';
import { createReadStream, readFileSync } from 'node:fs';
import { stat, realpath } from 'node:fs/promises';
import { dirname, extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serveProjectImage } from './public-images.mjs';
import { createContactHandler } from './contact-server.mjs';
import { isHiddenProjectPath, isHiddenProjectMedia } from './project-visibility.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), 'dist');
const redirects = JSON.parse(readFileSync(resolve(root, 'redirects.json'), 'utf8'));
const port = Number(process.env.PORT || 5000);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT inválido');
const types = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.png': 'image/png', '.webp': 'image/webp', '.avif': 'image/avif',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ico': 'image/x-icon',
  '.pdf': 'application/pdf', '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8'
};
const inside = path => path === root || path.startsWith(root + sep);
const handleContact = createContactHandler();

const server = createServer(async (req, res) => {
  const reply = (status, message) => {
    res.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(req.method === 'HEAD' ? undefined : message);
  };
  try {
    const url = new URL(req.url, 'http://localhost');
    const path = decodeURIComponent(url.pathname);
    if (await handleContact(req, res, path)) return;
    if (!['GET', 'HEAD'].includes(req.method)) {
      res.setHeader('Allow', 'GET, HEAD');
      reply(405, 'Método no permitido'); return;
    }
    if (path.includes('\0') || path.includes('\\') || path.split('/').some(part => part.startsWith('.'))) {
      reply(404, 'Página no encontrada'); return;
    }
    if (isHiddenProjectPath(path)) {
      res.writeHead(302, { Location: '/proyectos/', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' });
      res.end(); return;
    }
    if (isHiddenProjectMedia(path)) { reply(404, 'Página no encontrada'); return; }
    if (await serveProjectImage(req, res, path)) return;
    if (Object.hasOwn(redirects, path)) {
      res.writeHead(301, { Location: redirects[path] + url.search });
      res.end(); return;
    }
    let file = resolve(root, '.' + path);
    if (!inside(file)) { reply(404, 'Página no encontrada'); return; }
    let info = await stat(file);
    if (info.isDirectory()) {
      if (!url.pathname.endsWith('/')) {
        res.writeHead(308, { Location: url.pathname + '/' + url.search }); res.end(); return;
      }
      file = resolve(file, 'index.html'); info = await stat(file);
    }
    if (!info.isFile() || !inside(await realpath(file))) { reply(404, 'Página no encontrada'); return; }
    if (path.endsWith('/index.html')) {
      res.writeHead(308, { Location: url.pathname.slice(0, url.pathname.lastIndexOf('/') + 1) + url.search });
      res.end(); return;
    }
    res.writeHead(200, {
      'Content-Type': types[extname(file).toLowerCase()] || 'application/octet-stream',
      'Content-Length': info.size,
      'Cache-Control': 'no-cache',
      'X-Content-Type-Options': 'nosniff'
    });
    if (req.method === 'HEAD') { res.end(); return; }
    const stream = createReadStream(file);
    stream.on('error', () => res.destroy());
    res.on('close', () => stream.destroy());
    stream.pipe(res);
  } catch (error) {
    const missing = ['ENOENT', 'ENOTDIR', 'EACCES'].includes(error.code);
    reply(missing ? 404 : error instanceof URIError ? 400 : 500, missing ? 'Página no encontrada' : 'No se pudo procesar la solicitud');
  }
});
server.listen(port, '0.0.0.0', () => console.log(`COLLECTIVE Developers: http://0.0.0.0:${port}`));
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => server.close(() => process.exit(0)));
