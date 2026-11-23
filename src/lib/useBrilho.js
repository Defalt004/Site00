import { useEffect } from 'react';
import { useTier } from './useTier';

// Adiciona `brilho-ativo` uma vez, quando o elemento entra na tela: o reflexo atravessa o vidro.
// No nível estático não faz nada (o CSS também esconde o reflexo).
export function useBrilho(ref) {
  const tier = useTier();
  useEffect(() => {
    const el = ref.current;
    if (!el || tier === 'estatico') return undefined;
    if (!('IntersectionObserver' in window)) return undefined;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          el.classList.add('brilho-ativo');
          io.disconnect();
        }
      },
      { threshold: 0.4 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [ref, tier]);
}
