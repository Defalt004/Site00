import { useEffect, useState } from 'react';
import { clinica, equipe } from '../content';
import { contactHref } from '../lib/whatsapp';
import { scrollTo } from '../lib/motion';
import { useTier } from '../lib/useTier';
import Botao from '../components/Botao';

const ana = equipe.find((p) => p.id === 'ana');

// O slogan sobe em cascata, uma linha por trecho (quebra na vírgula).
const LINHAS = clinica.slogan.split(', ').map((t, i, a) => (i < a.length - 1 ? `${t},` : t));

// Hero: título, subtítulo, dois botões e a prévia do crachá da Dra. Ana (CSS puro; o crachá
// refletivo de verdade é da seção Equipe). data-estado: 'entrada' enquanto a animação roda,
// 'feito' depois. Um único reflexo largo (.hero-reflexo) atravessa menu, botões e crachá.
export default function Hero() {
  const tier = useTier();
  const [estado, setEstado] = useState('entrada');

  useEffect(() => {
    if (tier === 'estatico') {
      setEstado('feito');
      return undefined;
    }
    // reserva: se o fim da animação não chegar (aba em segundo plano), encerra mesmo assim
    const t = setTimeout(() => setEstado('feito'), 4000);
    return () => clearTimeout(t);
  }, [tier]);

  const verTratamentos = () => {
    const alvo = document.getElementById('tratamentos');
    if (alvo) scrollTo(alvo);
  };

  return (
    <section className="hero" data-fundo="menta" data-brilho-hero="" data-estado={estado}>
      <div className="hero-texto">
        <h1 className="hero-titulo">
          {LINHAS.map((linha, i) => (
            <span key={linha} className="hero-linha" style={{ '--i': i }}>
              {linha}
            </span>
          ))}
        </h1>
        <p className="hero-sub">
          Clínica odontológica para a família inteira, com avaliação sem pressa e plano claro desde a primeira consulta.
        </p>
        <div className="hero-acoes">
          <Botao variante="cheio" href={contactHref('topo')} data-contact="topo">
            Agendar avaliação
          </Botao>
          <Botao variante="vidro" onClick={verTratamentos}>
            Ver tratamentos
          </Botao>
        </div>
      </div>

      <div className="hero-cracha">
        <div className="cracha" role="img" aria-label={`Prévia do crachá de ${ana.nome}, ${ana.especialidade}`}>
          <div className="cracha-reflexo" aria-hidden="true" />
          <div className="cracha-topo" aria-hidden="true">
            <span>Ana &amp; Lucas · Equipe</span>
            <span>CRO-MG</span>
          </div>
          <div className="cracha-monograma vidro" aria-hidden="true">
            {ana.iniciais}
          </div>
          <div className="cracha-nome" aria-hidden="true">{ana.nome}</div>
          <div className="cracha-cargo" aria-hidden="true">{ana.especialidade}</div>
          <div className="cracha-status" aria-hidden="true">{ana.status}</div>
          <div className="cracha-id" aria-hidden="true">
            <span>{ana.desde}</span>
          </div>
        </div>
      </div>

      <div
        className="hero-reflexo"
        aria-hidden="true"
        onAnimationEnd={() => setEstado('feito')}
      />
    </section>
  );
}
