/*
 * Rolagem da página (adaptado do Site05/Site04). Só o Lenis, sem GSAP.
 * Para mover a página por código use sempre `scrollTo`: o Lenis guarda a
 * posição própria e reaplicaria a antiga por cima de um window.scrollTo solto.
 */
import Lenis from 'lenis';

// INTERRUPTOR ÚNICO do toque. true: o Lenis também roda em aparelhos de toque (syncTouch).
// false: no toque a página usa rolagem nativa (decisão atual: a rolagem nativa do iOS já é fluida;
// o teste do Nicolas no iPhone pode reverter).
export const LENIS_NO_TOQUE = false;

export const reduceMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

let activeLenis = null;

export const isTouch = () => typeof window !== 'undefined' && window.matchMedia('(pointer: coarse)').matches;

// Trava a rolagem da página (diálogo aberto): overflow hidden no html e pausa do Lenis, se houver.
// Devolve a função que destrava.
export function lockScroll() {
  const html = document.documentElement;
  const anterior = html.style.overflow;
  html.style.overflow = 'hidden';
  if (activeLenis) activeLenis.stop();
  return () => {
    html.style.overflow = anterior;
    if (activeLenis) activeLenis.start();
  };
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
