import { useCallback, useRef, useState } from 'react';
import ComparadorSorriso from '../components/ComparadorSorriso';
import Botao from '../components/Botao';
import { contactHref } from '../lib/whatsapp';
import { DEFAULT_ANTES, DEFAULT_DEPOIS, SHADES, shadeSteps } from '../lib/shades';

export default function Clareamento() {
  const [valor, setValor] = useState(50);
  const [depois, setDepois] = useState(DEFAULT_DEPOIS);
  const brilho = useRef(null);

  // Reinicia a animação do reflexo sobre o "depois" a cada troca de tom (no nível estático o CSS esconde o reflexo).
  const escolher = useCallback((id) => {
    setDepois(id);
    const el = brilho.current;
    if (!el) return;
    el.classList.remove('brilho-ativo');
    void el.offsetWidth;
    el.classList.add('brilho-ativo');
  }, []);

  const passos = shadeSteps(DEFAULT_ANTES, depois);
  return (
    <section id="clareamento" data-fundo="gelo" className="secao clareamento">
      <h2>Clareamento: veja a diferença</h2>
      <p className="clar-intro">
        Arraste o divisor sobre o sorriso e escolha o tom que você imagina. Na avaliação, o dentista mostra o que é possível no seu caso.
      </p>
      <div className="clar-grade">
        <ComparadorSorriso valor={valor} onValor={setValor} depois={depois} brilhoRef={brilho} />
        <div className="clar-painel vidro">
          <h3 className="clar-titulo">Escolha o tom do depois</h3>
          <div className="clar-escala" role="group" aria-label="Escala de cor dos dentes">
            {SHADES.map((s) => (
              <button
                key={s.id}
                type="button"
                className="clar-tom"
                data-tom={s.id}
                aria-pressed={depois === s.id}
                aria-label={`Tom ${s.nome}`}
                onClick={() => escolher(s.id)}
              >
                <span className="clar-amostra" style={{ background: s.cor }} />
                <span className="clar-nome">{s.nome}</span>
              </button>
            ))}
          </div>
          <p className="clar-resumo" aria-live="polite">
            {passos > 0 ? `Do tom ${DEFAULT_ANTES} ao ${depois}: ${passos} ${passos === 1 ? 'tom' : 'tons'} mais claro.` : `Tom ${depois}: sem clareamento em relação ao antes.`}
          </p>
          <Botao href={contactHref('clareamento')} className="clar-cta">
            Quero esse resultado
          </Botao>
          <p className="clar-aviso">Simulação ilustrativa. O resultado depende da avaliação clínica.</p>
        </div>
      </div>
    </section>
  );
}
