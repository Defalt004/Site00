import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { buildRobots, buildSitemap } from '../scripts/gen-seo.mjs';
import { SITE_URL } from '../src/config/site.js';

const lerPublic = (nome) => readFileSync(new URL('../public/' + nome, import.meta.url), 'utf8');

test('robots.txt é igual à saída do gerador e aponta o sitemap', () => {
  const raw = lerPublic('robots.txt');
  assert.equal(raw, buildRobots(SITE_URL));
  assert.ok(raw.includes(`Sitemap: ${SITE_URL}/sitemap.xml`));
  assert.ok(raw.includes('Allow: /'));
  assert.ok(!/Disallow:\s*\//.test(raw));
});

test('sitemap.xml é igual à saída do gerador e tem a página inicial', () => {
  const raw = lerPublic('sitemap.xml');
  assert.equal(raw, buildSitemap(SITE_URL));
  assert.ok(raw.includes(`<loc>${SITE_URL}/</loc>`));
});

test('favicon.svg existe e usa as cores da marca', () => {
  const svg = lerPublic('favicon.svg').toLowerCase();
  assert.ok(svg.startsWith('<svg') && svg.includes('#18a99a') && svg.includes('#f6fbfa'));
});

// Lê o cabeçalho JPEG (marcador SOF) sem dependências.
function tamanhoJpeg(buf) {
  assert.equal(buf[0], 0xff);
  assert.equal(buf[1], 0xd8);
  let i = 2;
  while (i < buf.length) {
    assert.equal(buf[i], 0xff, 'marcador JPEG esperado');
    const marcador = buf[i + 1];
    const len = buf.readUInt16BE(i + 2);
    if (marcador >= 0xc0 && marcador <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marcador)) {
      return { height: buf.readUInt16BE(i + 5), width: buf.readUInt16BE(i + 7) };
    }
    i += 2 + len;
  }
  throw new Error('SOF não encontrado');
}

test('share.jpg tem 1200x630 e menos de 250 KB', () => {
  const buf = readFileSync(new URL('../public/share.jpg', import.meta.url));
  assert.deepEqual(tamanhoJpeg(buf), { width: 1200, height: 630 });
  assert.ok(buf.length < 250 * 1024, `tamanho ${buf.length}`);
});

const distIndex = new URL('../dist/index.html', import.meta.url);
const distSkip = existsSync(distIndex) ? false : 'dist/ ausente: rode npm run fresh para checar o HTML gerado';

function meta(html, attr, nome) {
  const m = html.match(new RegExp(`<meta[^>]*${attr}="${nome}"[^>]*>`));
  assert.ok(m, `meta ${nome} ausente`);
  return m[0].match(/content="([^"]*)"/)[1].replace(/&amp;/g, '&');
}

test('dist/index.html tem og, canonical absolutos e sem noindex', { skip: distSkip }, () => {
  const html = readFileSync(distIndex, 'utf8');
  assert.ok(meta(html, 'property', 'og:url').startsWith(SITE_URL));
  assert.equal(meta(html, 'property', 'og:title'), 'Ana & Lucas Odontologia');
  const imagem = meta(html, 'property', 'og:image');
  assert.ok(imagem.startsWith(SITE_URL));
  assert.ok(imagem.endsWith('/share.jpg'));
  assert.equal(meta(html, 'property', 'og:image:width'), '1200');
  assert.equal(meta(html, 'property', 'og:image:height'), '630');
  assert.equal(meta(html, 'property', 'og:type'), 'website');
  assert.equal(meta(html, 'property', 'og:locale'), 'pt_BR');
  assert.equal(meta(html, 'name', 'twitter:card'), 'summary_large_image');
  assert.ok(meta(html, 'name', 'twitter:image').startsWith(SITE_URL));
  assert.equal(meta(html, 'name', 'theme-color'), '#F6FBFA');
  const canonical = html.match(/<link[^>]*rel="canonical"[^>]*>/);
  assert.ok(canonical, 'canonical ausente');
  assert.ok(canonical[0].match(/href="([^"]*)"/)[1].startsWith(SITE_URL));
  assert.ok(!/noindex/i.test(html));
  assert.match(html, /<html lang="pt-BR"/);
  assert.match(html, /<title[^>]*>Ana &amp; Lucas Odontologia[^<]*<\/title>/);
  assert.ok(html.includes('rel="icon"') && html.includes('/favicon.svg'));
});

test('description tem no máximo 155 caracteres e é igual à do og', { skip: distSkip }, () => {
  const html = readFileSync(distIndex, 'utf8');
  const d = meta(html, 'name', 'description');
  assert.ok(d.length > 50 && d.length <= 155, `tamanho ${d.length}`);
  assert.equal(d, meta(html, 'property', 'og:description'));
});

test('dist/404.html mantém noindex', { skip: distSkip }, () => {
  const html = readFileSync(new URL('../dist/404.html', import.meta.url), 'utf8');
  assert.match(html, /<meta name="robots" content="noindex"/);
});
