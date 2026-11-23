import test from 'node:test';
import assert from 'node:assert/strict';
import { whatsappUrl, contactHref, PLACEMENTS } from '../src/lib/whatsapp.js';

test('whatsappUrl limpa o número e codifica o texto', () => {
  assert.equal(whatsappUrl('+55 (31) 99332-6939', 'Olá! Tudo bem?'),
    'https://wa.me/5531993326939?text=' + encodeURIComponent('Olá! Tudo bem?'));
});

test('contactHref de clareamento usa o número e a mensagem combinados', () => {
  const href = contactHref('clareamento');
  assert.ok(href.startsWith('https://wa.me/5531993326939?text='));
  assert.equal(decodeURIComponent(href.split('?text=')[1]),
    'Olá! Vi a simulação de clareamento no site e quero agendar uma avaliação.');
});

test('contactHref de tratamento inclui o nome do tratamento', () => {
  const texto = decodeURIComponent(contactHref('tratamento', 'Implante').split('?text=')[1]);
  assert.match(texto, /Implante/);
});

test('contactHref de tratamento sem extra ainda gera mensagem válida', () => {
  const texto = decodeURIComponent(contactHref('tratamento').split('?text=')[1]);
  assert.ok(texto.length > 10);
  assert.ok(!/undefined/.test(texto));
});

test('extra é ignorado fora de tratamento', () => {
  assert.equal(contactHref('topo', 'Implante'), contactHref('topo'));
});

test('todos os placements geram link; desconhecido lança erro', () => {
  assert.deepEqual(PLACEMENTS, ['cabecalho', 'topo', 'tratamento', 'clareamento', 'contato', 'flutuante']);
  for (const p of PLACEMENTS) assert.ok(contactHref(p).startsWith('https://wa.me/5531993326939?text='), p);
  assert.throws(() => contactHref('xyz'), /xyz/);
});
