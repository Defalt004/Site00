import { useRef, useState } from 'react';
import { duvidas } from '../content';
import { useBrilho } from '../lib/useBrilho';

// Acordeão de vidro: uma pergunta aberta por vez. Botões nativos (Enter e Espaço abrem).
export default function Duvidas() {
  const [aberta, setAberta] = useState(null);
  const lista = useRef(null);
  useBrilho(lista);
  return (
    <section id="duvidas" data-fundo="menta" className="secao duvidas">
      <h2>Dúvidas frequentes</h2>
      <p className="du-intro">O que mais perguntam antes da primeira consulta. Se faltar algo, chame no WhatsApp.</p>
      <div ref={lista} className="du-lista vidro brilho">
        {duvidas.map((d, i) => {
          const aberto = aberta === i;
          return (
            <div key={d.pergunta} className="du-item" data-aberto={aberto ? 'true' : 'false'}>
              <h3 className="du-titulo">
                <button
                  type="button"
                  className="du-botao"
                  id={`du-b${i}`}
                  aria-expanded={aberto}
                  aria-controls={`du-p${i}`}
                  onClick={() => setAberta(aberto ? null : i)}
                >
                  <span>{d.pergunta}</span>
                  <span className="du-sinal" aria-hidden="true" />
                </button>
              </h3>
              <div className="du-painel" id={`du-p${i}`} role={aberto ? 'region' : undefined} aria-labelledby={`du-b${i}`}>
                <div className="du-miolo">
                  <p>{d.resposta}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
