import { readFileSync } from 'node:fs';
import { Storage } from '@google-cloud/storage';

export const projectImages = [
  ...Object.values(JSON.parse(
    readFileSync(new URL('./source/editorial/pinares-images.json', import.meta.url), 'utf8'),
  )),
  ...Object.values(JSON.parse(
    readFileSync(new URL('./source/components/project-images.json', import.meta.url), 'utf8'),
  )),
];

const REPLIT_SIDECAR_ENDPOINT = 'http://127.0.0.1:1106';
let objectStorageClient;

export function publicImageFile(image) {
  // Use the standard Replit App Storage sidecar credentials. No credentials
  // or signed URLs are written to the page, source files or logs.
  objectStorageClient ??= new Storage({
    credentials: {
      audience: 'replit',
      subject_token_type: 'access_token',
      token_url: `${REPLIT_SIDECAR_ENDPOINT}/token`,
      type: 'external_account',
      credential_source: {
        url: `${REPLIT_SIDECAR_ENDPOINT}/credential`,
        format: {
          type: 'json',
          subject_token_field_name: 'access_token',
        },
      },
      universe_domain: 'googleapis.com',
    },
    projectId: '',
  });
  const publicPath = process.env.PUBLIC_OBJECT_SEARCH_PATHS?.split(',')[0]?.trim();
  if (!publicPath) throw new Error('App Storage no está configurado para las imágenes de los proyectos.');
  const [bucket, ...prefix] = publicPath.replace(/^\/+/, '').split('/');
  return objectStorageClient.bucket(bucket).file(
    [...prefix.filter(Boolean), 'collective', image.collection ?? 'pinares', image.version + '.' + (image.extension ?? 'png')].join('/'),
  );
}

export async function serveProjectImage(req, res, pathname) {
  // Only these explicitly registered website images are public; never expose
  // arbitrary bucket paths or an unauthenticated upload endpoint.
  const image = projectImages.find(item => pathname === '/media/' + item.name + '.' + (item.extension ?? 'png'));
  if (!image) return false;
  const file = publicImageFile(image);
  const [metadata] = await file.getMetadata();
  res.writeHead(200, {
    'Content-Type': ['jpg', 'jpeg'].includes(image.extension) ? 'image/jpeg' : 'image/png',
    'Content-Length': metadata.size,
    'Cache-Control': 'public, max-age=86400',
    'X-Content-Type-Options': 'nosniff',
  });
  if (req.method === 'HEAD') {
    res.end();
    return true;
  }
  const stream = file.createReadStream();
  stream.on('error', () => res.destroy());
  res.on('close', () => stream.destroy());
  stream.pipe(res);
  return true;
}
