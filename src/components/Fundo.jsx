import { useEffect, useRef } from 'react';

// Manchas de cor desfocadas, com deriva (nível completo, via CSS). O tom muda conforme o
// data-fundo da seção que cruza o meio da tela. Valores: menta, gelo, neutro, menta-forte.
export default function Fundo() {
  const ref = useRef(null);

  useEffect(() => {
    const el = ref.current;
    const secoes = [...document.querySelectorAll('[data-fundo]')];
    if (!el || !secoes.length || !('IntersectionObserver' in window)) return undefined;
    // Faixa de 1px no meio da tela: a seção que a cruza dita o tom. Funciona também depois de saltos.
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) el.dataset.tom = e.target.dataset.fundo;
        });
      },
      { rootMargin: '-50% 0px -50% 0px', threshold: 0 },
    );
    secoes.forEach((s) => io.observe(s));
    return () => io.disconnect();
  }, []);

  return (
    <div ref={ref} className="fundo" data-tom="menta" aria-hidden="true">
      <div className="fundo-grupo">
        <i className="mancha mancha-1" />
        <i className="mancha mancha-2" />
        <i className="mancha mancha-3" />
      </div>
    </div>
  );
}
