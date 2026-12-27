import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
import { isInside } from './project.mjs';

const TYPES = {
  html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', mjs: 'text/javascript; charset=utf-8',
  css: 'text/css; charset=utf-8', json: 'application/json', wasm: 'application/wasm', svg: 'image/svg+xml',
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', avif: 'image/avif', ktx2: 'image/ktx2',
  mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', mp4: 'video/mp4', webm: 'video/webm',
  glb: 'model/gltf-binary', gltf: 'model/gltf+json', woff2: 'font/woff2', ttf: 'font/ttf',
  glsl: 'text/plain; charset=utf-8', wgsl: 'text/plain; charset=utf-8',
};

// The page may load only files of its own server. This also covers workers, WebSocket and WebTransport.
const POLICY = "default-src 'self' data: blob: 'unsafe-inline' 'unsafe-eval'; connect-src 'self' data: blob:";

class Refused extends Error {
  constructor(status) {
    super(http.STATUS_CODES[status]);
    this.status = status;
  }
}

function decodePath(url) {
  try {
    return decodeURIComponent(url.split(/[?#]/)[0]);
  } catch {
    throw new Refused(400);
  }
}

/** Maps a URL to a real file. Hidden files, folder listings and links that leave the project give 404. */
async function locate(root, url) {
  const pathname = decodePath(url);
  if (pathname.includes('\0') || pathname.split(/[\\/]/).some((part) => part.startsWith('.'))) throw new Refused(404);
  const wanted = path.join(root, pathname, pathname.endsWith('/') ? 'index.html' : '');
  const file = await fs.realpath(wanted).catch(() => null);
  if (!file || !isInside(file, root)) throw new Refused(404);
  return file;
}

async function answer(root, port, request, response) {
  // A foreign Host header means another site points its own name at this port (DNS rebinding).
  if (![`127.0.0.1:${port}`, `localhost:${port}`].includes(request.headers.host)) throw new Refused(403);
  if (request.method !== 'GET' && request.method !== 'HEAD') throw new Refused(405);
  if (request.url === '/favicon.ico') return response.writeHead(204).end();
  const file = await locate(root, request.url);
  const body = await fs.readFile(file).catch(() => { throw new Refused(404); });
  response.writeHead(200, {
    'Content-Type': TYPES[path.extname(file).slice(1).toLowerCase()] ?? 'application/octet-stream',
    'Content-Security-Policy': POLICY,
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
  return response.end(request.method === 'HEAD' ? undefined : body);
}

/** Serves the project on 127.0.0.1 without a cache, so the browser never shows an old version of a file. */
export async function startServer(root, port = 0) {
  const server = http.createServer((request, response) => {
    answer(root, server.address().port, request, response).catch((error) => {
      response.writeHead(error.status ?? 500).end(error.status ? error.message : 'server error');
    });
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, '127.0.0.1', resolve);
  });
  return {
    origin: `http://127.0.0.1:${server.address().port}`,
    close: () => { server.closeAllConnections(); server.close(); },
  };
}
