import { useEffect, useRef } from 'react';
import { contactHref } from '../lib/whatsapp';
import Botao from './Botao';
import { Icone } from './icones';
import { lockScroll } from '../lib/motion';

const FOCAVEIS = 'a[href], button:not([disabled])';

// Põe `inert` em tudo que não é o cartão (os irmãos de cada ancestral, até o body). Devolve a limpeza.
function isolar(cena) {
  const marcados = [];
  for (let no = cena; no && no !== document.body; no = no.parentElement) {
    for (const irmao of no.parentElement.children) {
      if (irmao === no || irmao.hasAttribute('inert')) continue;
      irmao.setAttribute('inert', '');
      marcados.push(irmao);
    }
  }
  return () => marcados.forEach((n) => n.removeAttribute('inert'));
}

// Cartão de vidro do tratamento. Abre por clique ou Enter no ícone, fecha com Esc, no botão
// Fechar ou fora do cartão. O foco entra no cartão e volta ao ícone quem controla é `aoFechar`.
export default function TratamentoCard({ item, aoFechar }) {
  const ref = useRef(null);
  const cenaRef = useRef(null);

  // Enquanto aberto: o resto da página fica inerte e a rolagem de trás travada. Restaura ao fechar e ao desmontar.
  useEffect(() => {
    const solta = cenaRef.current ? isolar(cenaRef.current) : () => {};
    const destrava = lockScroll();
    return () => {
      solta();
      destrava();
    };
  }, []);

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
      if (!ref.current.contains(document.activeElement)) {
        // foco no body ou fora do cartão: volta para dentro
        e.preventDefault();
        (e.shiftKey ? ultimo : primeiro).focus();
      } else if (e.shiftKey && document.activeElement === primeiro) {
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
    <div ref={cenaRef} className="trat-cena" onClick={aoFechar} data-lenis-prevent="">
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
