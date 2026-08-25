import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer, request as proxyRequest } from 'node:http';
import { extname, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(fileURLToPath(new URL('./dist/', import.meta.url)));
const port = Number(process.env.PORT || 5175);
const apiHost = process.env.TUNIBAC_API_HOST || '127.0.0.1';
const apiPort = Number(process.env.TUNIBAC_API_PORT || 8000);
const mimeTypes = {
  '.css': 'text/css; charset=utf-8', '.html': 'text/html; charset=utf-8', '.ico': 'image/x-icon',
  '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff': 'font/woff', '.woff2': 'font/woff2',
};

function securityHeaders(response) {
  response.setHeader('X-Content-Type-Options', 'nosniff');
  response.setHeader('X-Frame-Options', 'DENY');
  response.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  response.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=()');
  response.setHeader('Content-Security-Policy', "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'; img-src 'self' data: https:; connect-src 'self' http://127.0.0.1:8000 http://localhost:8000; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self' data:");
}

function sendText(response, status, message) {
  securityHeaders(response);
  response.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(message);
}

function safeFile(pathname) {
  const requested = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
  const target = resolve(root, requested);
  const pathFromRoot = relative(root, target);
  if (pathFromRoot.startsWith('..') || pathFromRoot.includes(':') || pathFromRoot === '') return null;
  return target;
}

function isDocumentRoute(pathname) {
  return pathname === '/' || !extname(pathname);
}

function proxyApi(request, response) {
  const upstream = proxyRequest({
    hostname: apiHost,
    port: apiPort,
    path: request.url,
    method: request.method,
    headers: { ...request.headers, host: `${apiHost}:${apiPort}` },
    timeout: 12_000,
  }, (upstreamResponse) => {
    response.writeHead(upstreamResponse.statusCode ?? 502, upstreamResponse.headers);
    upstreamResponse.pipe(response);
  });
  upstream.on('timeout', () => upstream.destroy(new Error('upstream timeout')));
  upstream.on('error', () => sendText(response, 502, 'API unavailable'));
  request.pipe(upstream);
}

const server = createServer((request, response) => {
  if (!request.url || !request.method) return sendText(response, 400, 'Malformed request');

  let pathname;
  try {
    pathname = decodeURIComponent(new URL(request.url, `http://${request.headers.host || 'localhost'}`).pathname);
  } catch {
    return sendText(response, 400, 'Malformed URL');
  }

  if (pathname === '/api' || pathname.startsWith('/api/')) return proxyApi(request, response);
  if (!['GET', 'HEAD'].includes(request.method)) return sendText(response, 405, 'Method not allowed');

  const candidate = safeFile(pathname);
  const file = candidate && existsSync(candidate) && statSync(candidate).isFile()
    ? candidate
    : isDocumentRoute(pathname) ? resolve(root, 'index.html') : null;
  if (!file) return sendText(response, 404, 'Not found');

  securityHeaders(response);
  const isIndex = file === resolve(root, 'index.html');
  response.writeHead(200, {
    'Content-Type': mimeTypes[extname(file)] || 'application/octet-stream',
    'Cache-Control': isIndex ? 'no-cache' : 'public, max-age=31536000, immutable',
  });
  if (request.method === 'HEAD') return response.end();
  createReadStream(file).on('error', () => sendText(response, 500, 'Unable to read asset')).pipe(response);
});

server.listen(port, '127.0.0.1', () => console.log(`TuniBAC local server: http://127.0.0.1:${port}/`));
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => server.close(() => process.exit(0)));
}
