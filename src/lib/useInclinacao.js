import { useEffect } from 'react';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

// Inclinação do crachá (aplicada em `ref`, via transform inline).
// - mouse (comMouse = true): segue o cursor; ao sair, volta ao plano. Também move o brilho (--gx, --gy).
// - toque: uma inclinação leve que acompanha a posição do crachá na janela durante a rolagem.
// - nível estático: não faz nada.
export function useInclinacao(ref, tier, comMouse) {
  useEffect(() => {
    const el = ref.current;
    if (!el || tier === 'estatico') return undefined;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined;

    if (window.matchMedia('(pointer: coarse)').matches) {
      let raf = 0;
      const aplica = () => {
        raf = 0;
        const r = el.getBoundingClientRect();
        const vh = window.innerHeight || 1;
        // -1 (crachá no topo da janela) a 1 (embaixo)
        const t = clamp((r.top + r.height / 2 - vh / 2) / (vh / 2), -1, 1);
        el.style.transform = `perspective(900px) rotateX(${(-t * 7).toFixed(2)}deg) rotateY(${(t * 5).toFixed(2)}deg)`;
        el.style.setProperty('--gx', `${(50 + t * 30).toFixed(1)}%`);
        el.style.setProperty('--gy', `${(40 - t * 20).toFixed(1)}%`);
      };
      const agenda = () => {
        if (!raf) raf = requestAnimationFrame(aplica);
      };
      aplica();
      window.addEventListener('scroll', agenda, { passive: true });
      window.addEventListener('resize', agenda);
      return () => {
        window.removeEventListener('scroll', agenda);
        window.removeEventListener('resize', agenda);
        cancelAnimationFrame(raf);
        el.style.transform = '';
      };
    }

    if (!comMouse) return undefined;
    const move = (e) => {
      const r = el.getBoundingClientRect();
      const x = clamp((e.clientX - r.left) / r.width, 0, 1);
      const y = clamp((e.clientY - r.top) / r.height, 0, 1);
      el.style.transform = `perspective(900px) rotateX(${((0.5 - y) * 14).toFixed(2)}deg) rotateY(${((x - 0.5) * 16).toFixed(2)}deg)`;
      el.style.setProperty('--gx', `${(x * 100).toFixed(1)}%`);
      el.style.setProperty('--gy', `${(y * 100).toFixed(1)}%`);
    };
    const sai = () => {
      el.style.transform = '';
    };
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerleave', sai);
    return () => {
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerleave', sai);
      el.style.transform = '';
    };
  }, [ref, tier, comMouse]);
}
