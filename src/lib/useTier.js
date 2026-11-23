export const TIERS = ['completo', 'leve', 'estatico'];

function matchesMedia(query) {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return false;
  return window.matchMedia(query).matches;
}

function hasWebgl2() {
  if (typeof document === 'undefined') return false;
  try {
    const canvas = document.createElement('canvas');
    return Boolean(canvas.getContext('webgl2'));
  } catch {
    return false;
  }
}

function isLowMemory() {
  if (typeof navigator === 'undefined') return false;
  const mem = navigator.deviceMemory;
  return typeof mem === 'number' && mem <= 2;
}

// Sinais do aparelho. No servidor (sem window) devolve valores neutros.
export function detectEnv() {
  return {
    reduceMotion: matchesMedia('(prefers-reduced-motion: reduce)'),
    touch: matchesMedia('(pointer: coarse)'),
    webgl2: typeof window === 'undefined' ? true : hasWebgl2(),
    lowMemory: isLowMemory(),
  };
}

// `?tier=completo|leve|estatico` força o nível (QA e testes).
export function forcedTier() {
  if (typeof window === 'undefined') return null;
  const value = new URLSearchParams(window.location.search).get('tier');
  return TIERS.includes(value) ? value : null;
}
