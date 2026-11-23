// Nível de movimento. Toque sozinho não rebaixa: só falta de WebGL2 ou pouca memória.
// A escolha entre Lenis e rolagem nativa no toque é medida depois, não aqui.
export function pickTier(env) {
  if (env?.reduceMotion) return 'estatico';
  if (env?.webgl2 === false || env?.lowMemory) return 'leve';
  return 'completo';
}
