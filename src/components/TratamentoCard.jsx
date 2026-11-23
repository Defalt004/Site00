import { useEffect, useRef } from 'react';
import { contactHref } from '../lib/whatsapp';
import Botao from './Botao';
import { Icone } from './icones';

const FOCAVEIS = 'a[href], button:not([disabled])';

// Cartão de vidro do tratamento. Abre por clique ou Enter no ícone, fecha com Esc, no botão
// Fechar ou fora do cartão. O foco entra no cartão e volta ao ícone quem controla é `aoFechar`.
export default function TratamentoCard({ item, aoFechar }) {
  const ref = useRef(null);

  useEffect(() => {
    ref.current?.querySelector('a[href]')?.focus();
    const tecla = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        aoFechar();
        return;
      }
      if (e.key !== 'Tab' || !ref.current) return;
      // mantém o Tab dentro do cartão
      const itens = [...ref.current.querySelectorAll(FOCAVEIS)];
      const primeiro = itens[0];
      const ultimo = itens[itens.length - 1];
      if (e.shiftKey && document.activeElement === primeiro) {
        e.preventDefault();
        ultimo.focus();
      } else if (!e.shiftKey && document.activeElement === ultimo) {
        e.preventDefault();
        primeiro.focus();
      }
    };
    document.addEventListener('keydown', tecla);
    return () => document.removeEventListener('keydown', tecla);
  }, [aoFechar]);

  return (
    <div className="trat-cena" onClick={aoFechar} data-lenis-prevent="">
      <div
        ref={ref}
        className="trat-cartao vidro"
        role="dialog"
        aria-modal="true"
        aria-labelledby="trat-cartao-nome"
        onClick={(e) => e.stopPropagation()}
      >
        <span className="trat-cartao-selo" style={{ '--cor': item.cor }} aria-hidden="true">
          <Icone nome={item.icone} />
        </span>
        <h3 id="trat-cartao-nome" className="trat-cartao-nome">
          {item.nome}
        </h3>
        <p className="trat-cartao-resumo">{item.resumo}</p>
        <div className="trat-cartao-acoes">
          <Botao variante="cheio" href={contactHref('tratamento', item.nome)} data-contact="tratamento">
            Agendar este tratamento
          </Botao>
          <Botao variante="vidro" onClick={aoFechar}>
            Fechar
          </Botao>
        </div>
      </div>
    </div>
  );
}
