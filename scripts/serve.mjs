import { execFile } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { readFile, readdir, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../dist/', import.meta.url));
const types = {
  '.css': 'text/css; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.html': 'text/html; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.mp4': 'video/mp4',
  '.png': 'image/png',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.ttf': 'font/ttf',
  '.txt': 'text/plain; charset=utf-8',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
};

const catalog = new Map();

async function loadDirectory(folder = '', prefix = '/') {
  for (const entry of await readdir(join(root, folder), { withFileTypes: true })) {
    if (entry.name.startsWith('.')) continue;
    const relative = join(folder, entry.name);
    const url = prefix + encodeURIComponent(entry.name);
    if (entry.isDirectory()) {
      await loadDirectory(relative, url + '/');
    } else if (entry.isFile()) {
      const path = join(root, relative);
      const kind = extname(entry.name);
      if (!(kind in types)) continue;
      const { size } = await stat(path);
      const record = { path, size, kind };
      if (kind === '.html') {
        const html = await readFile(path, 'utf8');
        const scriptHashes = Array.from(html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi))
          .filter(match => !/\bsrc\s*=/i.test(match[1]) && match[2])
          .map(match => "'sha256-" + createHash('sha256').update(match[2]).digest('base64') + "'");
        record.csp = [
          "default-src 'self'",
          ["script-src 'self' 'wasm-unsafe-eval'", ...new Set(scriptHashes)].join(' '),
          "script-src-attr 'none'",
          "style-src 'self' 'unsafe-inline'",
          "img-src 'self' data: blob:",
          "worker-src 'self' blob:",
          "connect-src 'self' blob: data:",
          "base-uri 'none'",
          "object-src 'none'",
          "frame-ancestors 'none'",
          "form-action 'none'",
        ].join('; ');
      }
      catalog.set(url, record);
      if (entry.name === 'index.html') catalog.set(prefix, record);
    }
  }
}

try {
  await loadDirectory();
  if (!catalog.has('/')) throw new Error('Página inicial ausente.');
} catch (error) {
  console.error('Execute npm run build antes de iniciar o site da clínica.', error.message);
  process.exit(1);
}

const server = createServer((request, response) => {
  response.setHeader('X-Content-Type-Options', 'nosniff');
  response.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  response.setHeader('X-Frame-Options', 'DENY');
  response.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=()');

  if (!['GET', 'HEAD'].includes(request.method)) {
    response.writeHead(405, { Allow: 'GET, HEAD' }).end();
    return;
  }

  const url = request.url.split('?')[0];
  const file = catalog.get(url);
  const record = file ?? catalog.get('/404.html');
  if (!record) {
    response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('Página não encontrada');
    return;
  }

  response.setHeader('Content-Type', types[record.kind]);
  // Vídeo precisa de Range (o navegador reposiciona o laço do reflexo)
  let faixa = null;
  if (file && record.kind === '.mp4') {
    response.setHeader('Accept-Ranges', 'bytes');
    const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.range ?? '');
    if (m && (m[1] || m[2])) {
      const inicio = m[1] ? Number(m[1]) : Math.max(0, record.size - Number(m[2]));
      const fim = m[1] && m[2] ? Math.min(Number(m[2]), record.size - 1) : record.size - 1;
      if (inicio > fim || inicio >= record.size) {
        response.writeHead(416, { 'Content-Range': `bytes */${record.size}` }).end();
        return;
      }
      faixa = { start: inicio, end: fim };
    }
  }
  response.setHeader('Content-Length', faixa ? faixa.end - faixa.start + 1 : record.size);
  if (faixa) response.setHeader('Content-Range', `bytes ${faixa.start}-${faixa.end}/${record.size}`);
  response.setHeader('Cache-Control', file && url.startsWith('/_next/static/') ? 'public, max-age=31536000, immutable' : 'no-cache');
  if (record.csp) response.setHeader('Content-Security-Policy', record.csp);
  response.writeHead(faixa ? 206 : file ? 200 : 404);
  if (request.method === 'HEAD') {
    response.end();
    return;
  }
  const stream = createReadStream(record.path, faixa ?? undefined);
  stream.on('error', () => response.destroy());
  response.on('close', () => stream.destroy());
  stream.pipe(response);
});

const port = Number(process.env.CLINICA_PORT ?? process.env.PORT ?? 4190);
const host = process.env.CLINICA_HOST ?? '127.0.0.1';
server.listen(port, host, () => {
  const url = `http://${host}:${server.address().port}`;
  console.log(`Site da clínica disponível em ${url}`);
  if (process.platform === 'win32' && process.argv.includes('--open')) {
    execFile('rundll32.exe', ['url.dll,FileProtocolHandler', url], { windowsHide: true }, (error) => {
      if (error) console.error(`Não foi possível abrir o navegador. Abra ${url} manualmente.`);
    });
  }
});
