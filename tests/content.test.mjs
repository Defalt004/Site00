import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { clinica, tratamentos, equipe, diferenciais, duvidas } from '../src/content.js';

const PALETA = ['#3B8DF0', '#F4A640', '#7D68F0', '#18A99A', '#A8EFE2', '#CFE9FF'];

test('equipe tem exatamente Ana e Lucas', () => {
  assert.deepEqual(equipe.map(e => e.id), ['ana', 'lucas']);
  for (const e of equipe) {
    for (const k of ['nome', 'iniciais', 'especialidade', 'cro', 'desde', 'status']) assert.ok(e[k], `${e.id}.${k}`);
  }
  assert.match(equipe[0].nome, /^Dra\. Ana /);
  assert.match(equipe[1].nome, /^Dr\. Lucas /);
});

test('tratamentos: de 6 a 8, com campos e cor da paleta', () => {
  assert.ok(tratamentos.length >= 6 && tratamentos.length <= 8);
  assert.equal(new Set(tratamentos.map(t => t.id)).size, tratamentos.length);
  for (const t of tratamentos) {
    for (const k of ['id', 'nome', 'resumo', 'icone', 'cor']) assert.ok(t[k], `${t.id}.${k}`);
    assert.ok(PALETA.includes(t.cor), t.cor);
  }
  assert.ok(tratamentos.some(t => t.id === 'clareamento'));
});

test('dúvidas: 5 itens com pergunta e resposta', () => {
  assert.equal(duvidas.length, 5);
  for (const d of duvidas) { assert.ok(d.pergunta.endsWith('?')); assert.ok(d.resposta.length > 20); }
  assert.ok(diferenciais.length >= 3);
});

test('e-mail só em .example', () => {
  const all = JSON.stringify({ clinica, tratamentos, equipe, diferenciais, duvidas });
  const emails = all.match(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g) ?? [];
  assert.ok(emails.length > 0);
  for (const e of emails) assert.match(e, /\.example$/, e);
  assert.equal(clinica.email, 'contato@analucas.example');
});

test('endereço sem número; dígitos só em horários e CRO', () => {
  assert.ok(clinica.endereco && !/\d/.test(clinica.endereco), clinica.endereco);
  const semHorarioNemCro = JSON.stringify({
    nome: clinica.nome, slogan: clinica.slogan, endereco: clinica.endereco, email: clinica.email,
    tratamentos: tratamentos.map(({ cor, ...r }) => r), diferenciais, duvidas,
    equipe: equipe.map(({ cro, desde, ...r }) => r),
  }).replace(/contato@analucas\.example/g, '');
  assert.ok(!/\d/.test(semHorarioNemCro), 'dígito fora de horários/CRO');
  assert.ok(Array.isArray(clinica.horarios) && clinica.horarios.every(h => typeof h === 'string'));
  for (const e of equipe) assert.match(e.cro, /^CRO-MG 0+/);
});

test('tratamentos: todo icone existe em NOMES_ICONES (src/components/icones.jsx)', () => {
  // o arquivo é JSX (o Node não importa); as chaves de TRACOS são os nomes dos ícones
  const fonte = readFileSync(new URL('../src/components/icones.jsx', import.meta.url), 'utf8');
  const bloco = fonte.slice(fonte.indexOf('const TRACOS = {'), fonte.indexOf('export function Icone'));
  const nomes = [...bloco.matchAll(/^\s{2}([a-z]+): '/gm)].map(m => m[1]);
  assert.ok(nomes.length >= 8, `achou ${nomes.length} ícones`);
  for (const t of tratamentos) assert.ok(nomes.includes(t.icone), `${t.id}: ícone "${t.icone}" não existe`);
});
