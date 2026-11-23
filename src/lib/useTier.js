import { useEffect, useState } from 'react';
import { pickTier } from './tier.js';

export const TIERS = ['completo', 'leve', 'estatico'];

function matchesMedia(query) {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return false;
  return window.matchMedia(query).matches;
}

function hasWebgl2() {
  if (typeof document === 'undefined') return false;
  try {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2');
    gl?.getExtension('WEBGL_lose_context')?.loseContext();
    return Boolean(gl);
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

// ---- Hook ----
let cached = null;

export function resolveTier() {
  if (!cached) cached = forcedTier() ?? pickTier(detectEnv());
  return cached;
}

// Nível de movimento: 'completo' | 'leve' | 'estatico'. No servidor e na primeira pintura devolve
// 'leve' (vidro em CSS, sem movimento), para o HTML estático bater com a hidratação; o nível real
// entra logo depois e também vai para document.documentElement.dataset.tier.
export function useTier() {
  const [tier, setTier] = useState('leve');
  useEffect(() => {
    const real = resolveTier();
    document.documentElement.dataset.tier = real;
    setTier(real);
  }, []);
  return tier;
}
