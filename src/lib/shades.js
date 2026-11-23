// Escala de cor dos dentes, do tom mais escuro ao mais claro. `nivel` vai de 0 a 1.
export const SHADES = [
  { id: 'C4', nome: 'C4', cor: '#B89A5E', nivel: 0 },
  { id: 'A4', nome: 'A4', cor: '#C2A468', nivel: 1 / 7 },
  { id: 'B3', nome: 'B3', cor: '#CDB176', nivel: 2 / 7 },
  { id: 'A3', nome: 'A3', cor: '#D6BC84', nivel: 3 / 7 },
  { id: 'A2', nome: 'A2', cor: '#E0CB98', nivel: 4 / 7 },
  { id: 'B2', nome: 'B2', cor: '#E8D7AB', nivel: 5 / 7 },
  { id: 'A1', nome: 'A1', cor: '#F0E3C0', nivel: 6 / 7 },
  { id: 'B1', nome: 'B1', cor: '#F7EFD6', nivel: 1 },
];

export const DEFAULT_ANTES = 'A3';
export const DEFAULT_DEPOIS = 'B1';

const OPACIDADE_MAX = 0.6;
const OPACIDADE_MIN = 0.08;

function indexOfShade(id) {
  const i = SHADES.findIndex(s => s.id === id);
  if (i < 0) throw new Error(`Tom desconhecido: ${id}`);
  return i;
}

// Tinta aplicada sobre os dentes: quanto mais escuro o tom, mais forte.
export function tintFor(id) {
  const shade = SHADES[indexOfShade(id)];
  const opacidade = OPACIDADE_MIN + (1 - shade.nivel) * (OPACIDADE_MAX - OPACIDADE_MIN);
  return { cor: shade.cor, opacidade: Number(opacidade.toFixed(3)) };
}

// Quantos tons clareou (nunca negativo).
export function shadeSteps(antes, depois) {
  return Math.max(0, indexOfShade(depois) - indexOfShade(antes));
}
