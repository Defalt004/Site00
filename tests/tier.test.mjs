import test from 'node:test';
import assert from 'node:assert/strict';
import { pickTier } from '../src/lib/tier.js';
import { TIERS, detectEnv, forcedTier } from '../src/lib/useTier.js';

test('movimento reduzido vence tudo e dá estático', () => {
  assert.equal(pickTier({ reduceMotion: true }), 'estatico');
  assert.equal(pickTier({ reduceMotion: true, touch: true, webgl2: true }), 'estatico');
});

test('toque com WebGL2 e memória normal continua completo', () => {
  assert.equal(pickTier({ touch: true, webgl2: true }), 'completo');
  assert.equal(pickTier({ webgl2: true }), 'completo');
});

test('sem WebGL2 ou com pouca memória o nível é leve', () => {
  assert.equal(pickTier({ webgl2: false }), 'leve');
  assert.equal(pickTier({ lowMemory: true }), 'leve');
  assert.equal(pickTier({ touch: true, webgl2: true, lowMemory: true }), 'leve');
});

test('detectEnv e forcedTier são seguros sem window', () => {
  assert.deepEqual(TIERS, ['completo', 'leve', 'estatico']);
  const env = detectEnv();
  assert.equal(env.reduceMotion, false);
  assert.equal(forcedTier(), null);
});
