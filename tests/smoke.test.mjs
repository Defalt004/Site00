import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';

const index = new URL('../dist/index.html', import.meta.url);

test('o build gera dist/index.html com o nome da clínica', () => {
  assert.ok(existsSync(index), 'dist/index.html ausente: rode npm run build');
  const html = readFileSync(index, 'utf8');
  assert.ok(html.includes('Ana &amp; Lucas Odontologia'));
});
