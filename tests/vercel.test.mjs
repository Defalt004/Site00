import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildVercelConfig } from '../scripts/gen-vercel.mjs';
import { buildCsp } from '../src/lib/csp.js';

const raw = readFileSync(new URL('../vercel.json', import.meta.url), 'utf8');
const cfg = JSON.parse(raw);

test('buildCsp tem as diretivas esperadas e nada de terceiros', () => {
  const csp = buildCsp();
  for (const d of [
    "default-src 'self'", "script-src 'self'", "style-src 'self' 'unsafe-inline'", "img-src 'self' data: blob:",
    "media-src 'self'", "font-src 'self'", "connect-src 'self'", "object-src 'none'", "base-uri 'none'",
    "form-action 'none'", "frame-ancestors 'none'",
  ]) assert.ok(csp.split('; ').includes(d), `falta ${d}`);
  assert.ok(!/https?:/.test(csp), 'sem domínios externos');
});

test('vercel.json é igual à saída do gerador', () => {
  assert.equal(raw, JSON.stringify(buildVercelConfig(), null, 2) + '\n');
});

test('vercel.json não tem noindex nem redirects', () => {
  assert.ok(!/noindex/i.test(raw));
  assert.equal(cfg.redirects, undefined);
});

test('vercel.json tem os cabeçalhos de segurança e a CSP gerada', () => {
  const geral = cfg.headers.find((h) => h.source === '/(.*)').headers;
  const mapa = Object.fromEntries(geral.map((h) => [h.key, h.value]));
  assert.equal(mapa['X-Content-Type-Options'], 'nosniff');
  assert.equal(mapa['Referrer-Policy'], 'strict-origin-when-cross-origin');
  assert.equal(mapa['X-Frame-Options'], 'DENY');
  assert.equal(mapa['Permissions-Policy'], 'camera=(), microphone=(), geolocation=()');
  assert.ok(mapa['Permissions-Policy'].includes('camera=()'));
  assert.equal(mapa['Content-Security-Policy'], buildCsp());
});

test('cache imutável em /_next/static e /fonts; fotos e vídeo com cache de um dia', () => {
  const cache = (src) => cfg.headers.find((h) => h.source === src).headers[0].value;
  assert.equal(cache('/_next/static/(.*)'), 'public, max-age=31536000, immutable');
  assert.equal(cache('/fonts/(.*)'), 'public, max-age=31536000, immutable');
  assert.equal(cache('/fotos/(.*)'), 'public, max-age=86400');
  assert.equal(cache('/video/(.*)'), 'public, max-age=86400');
  assert.equal(cfg.framework, null);
  assert.equal(cfg.outputDirectory, 'dist');
});

test('docker/nginx.conf carrega a mesma CSP e os mesmos cabeçalhos', () => {
  const conf = readFileSync(new URL('../docker/nginx.conf', import.meta.url), 'utf8');
  const csp = conf.match(/add_header Content-Security-Policy "([^"]*)" always;/);
  assert.ok(csp, 'CSP ausente no nginx.conf');
  assert.equal(csp[1], buildCsp());
  assert.ok(conf.includes('camera=(), microphone=(), geolocation=()'));
});

test('scripts/serve.mjs usa buildCsp() (mesma política da produção)', () => {
  const fonte = readFileSync(new URL('../scripts/serve.mjs', import.meta.url), 'utf8');
  assert.ok(fonte.includes("import { buildCsp } from '../src/lib/csp.js'"));
  assert.ok(fonte.includes('buildCsp()'));
  assert.ok(!fonte.includes('wasm-unsafe-eval'));
});
