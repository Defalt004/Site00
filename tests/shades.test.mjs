import test from 'node:test';
import assert from 'node:assert/strict';
import { SHADES, DEFAULT_ANTES, DEFAULT_DEPOIS, tintFor, shadeSteps } from '../src/lib/shades.js';

test('8 tons com ids únicos e nível estritamente crescente de 0 a 1', () => {
  assert.equal(SHADES.length, 8);
  assert.equal(new Set(SHADES.map(s => s.id)).size, 8);
  assert.equal(SHADES[0].nivel, 0);
  assert.equal(SHADES[7].nivel, 1);
  for (let i = 1; i < SHADES.length; i++) assert.ok(SHADES[i].nivel > SHADES[i - 1].nivel);
  for (const s of SHADES) assert.match(s.cor, /^#[0-9A-Fa-f]{6}$/);
});

test('padrões existem na escala', () => {
  const ids = SHADES.map(s => s.id);
  assert.ok(ids.includes(DEFAULT_ANTES));
  assert.ok(ids.includes(DEFAULT_DEPOIS));
  assert.equal(DEFAULT_ANTES, 'A3');
  assert.equal(DEFAULT_DEPOIS, 'B1');
});

test('tom mais escuro tem tinta mais forte', () => {
  assert.ok(tintFor('A3').opacidade > tintFor('B1').opacidade);
  for (const s of SHADES) {
    const t = tintFor(s.id);
    assert.ok(t.opacidade >= 0 && t.opacidade <= 1);
    assert.equal(t.cor, s.cor);
  }
});

test('shadeSteps conta quantos tons clareou', () => {
  assert.ok(shadeSteps('A3', 'B1') > 0);
  assert.equal(shadeSteps('A3', 'A3'), 0);
  assert.equal(shadeSteps('B1', 'A3'), 0);
  assert.equal(shadeSteps(SHADES[0].id, SHADES[7].id), 7);
});

test('id desconhecido lança erro', () => {
  assert.throws(() => tintFor('Z9'), /Z9/);
  assert.throws(() => shadeSteps('Z9', 'B1'), /Z9/);
});
