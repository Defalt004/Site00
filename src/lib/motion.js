/*
 * Rolagem da página (adaptado do Site05/Site04). Só o Lenis, sem GSAP.
 * Para mover a página por código use sempre `scrollTo`/`scrollToImmediate`: o Lenis guarda a
 * posição própria e reaplicaria a antiga por cima de um window.scrollTo solto.
 */
import Lenis from 'lenis';

// INTERRUPTOR ÚNICO do toque. true: o Lenis também roda em aparelhos de toque (syncTouch).
// false: no toque a página usa rolagem nativa. A Tarefa 10 mede no iPhone e decide.
export const LENIS_NO_TOQUE = true;

export const reduceMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

let activeLenis = null;

export const isTouch = () => typeof window !== 'undefined' && window.matchMedia('(pointer: coarse)').matches;

// Move a rolagem na hora (âncora, tecla End, recarregar).
export function scrollToImmediate(y) {
  if (activeLenis) {
    activeLenis.resize();
    activeLenis.scrollTo(y, { immediate: true, force: true });
  } else window.scrollTo(0, y);
}

// Rola até um elemento (ou posição). Suave, exceto com movimento reduzido ou nível estático.
export function scrollTo(alvo, { offset = 0 } = {}) {
  const imediato = reduceMotion() || document.documentElement.dataset.tier === 'estatico';
  if (activeLenis) {
    activeLenis.scrollTo(alvo, { offset, immediate: imediato, force: true });
    return;
  }
  const y =
    typeof alvo === 'number' ? alvo : window.scrollY + alvo.getBoundingClientRect().top + offset;
  window.scrollTo({ top: y, behavior: imediato ? 'auto' : 'smooth' });
}

// Liga o Lenis só no nível completo (e no toque, se LENIS_NO_TOQUE). Retorna a limpeza.
export function startLenis(tier) {
  if (tier !== 'completo' || reduceMotion()) return () => {};
  const toque = isTouch();
  if (toque && !LENIS_NO_TOQUE) return () => {};
  const lenis = new Lenis({ lerp: 0.1, smoothWheel: true, syncTouch: toque });
  activeLenis = lenis;
  let frame = 0;
  const tick = (time) => {
    lenis.raf(time);
    frame = requestAnimationFrame(tick);
  };
  frame = requestAnimationFrame(tick);
  return () => {
    cancelAnimationFrame(frame);
    if (activeLenis === lenis) activeLenis = null;
    lenis.destroy();
  };
}
