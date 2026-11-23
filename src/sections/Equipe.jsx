import { createContext, useContext, useEffect, useRef, useState } from 'react';
import dynamic from 'next/dynamic';
import { equipe } from '../content';
import { useTier } from '../lib/useTier';
import { useInclinacao } from '../lib/useInclinacao';
import CrachaCss, { CrachaConteudo } from '../components/CrachaCss';

const Ctx = createContext(null);

function Carregando() {
  const pessoa = useContext(Ctx);
  return pessoa ? <CrachaCss pessoa={pessoa} /> : null;
}

// Só baixa o ReflectiveCard (e o WebGL) quando a seção chega perto da tela.
const ReflectiveCard = dynamic(() => import('../components/reactbits/ReflectiveCard'), {
  ssr: false,
  loading: () => <Carregando />,
});

function Cracha({ pessoa, tier, comWebgl }) {
  const ref = useRef(null);
  // No WebGL o mouse é do próprio ReflectiveCard; a versão CSS inclina por aqui. O toque (rolagem) vale para as duas.
  useInclinacao(ref, tier, !comWebgl);
  return (
    <li className={`eq-cracha ${comWebgl ? 'eq-gl' : 'eq-css'}`} data-cracha={pessoa.id}>
      <div ref={ref} className="eq-inclina">
        {comWebgl ? (
          <Ctx.Provider value={pessoa}>
            <ReflectiveCard
              theme="light"
              tint="#d4f7f0"
              videoSrc="/video/reflexo.mp4"
              webcam={false}
              width="100%"
              height="100%"
              radius={24}
              metalness={0.9}
              roughness={0.35}
              blurStrength={10}
              glare={0.6}
              tiltStrength={10}
              intro={false}
            >
              <CrachaConteudo pessoa={pessoa} />
            </ReflectiveCard>
          </Ctx.Provider>
        ) : (
          <CrachaCss pessoa={pessoa} />
        )}
      </div>
    </li>
  );
}

export default function Equipe() {
  const tier = useTier();
  const secao = useRef(null);
  const [perto, setPerto] = useState(false);
  const [perdeu, setPerdeu] = useState(false);

  // "Perto" = a seção está a até 1 tela de distância. Fora disso, o canvas é desmontado.
  useEffect(() => {
    const el = secao.current;
    if (!el || !('IntersectionObserver' in window)) {
      setPerto(true);
      return undefined;
    }
    const io = new IntersectionObserver(([e]) => setPerto(e.isIntersecting), { rootMargin: '100% 0px 100% 0px' });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  // Perda de contexto WebGL (o evento não borbulha: escuta na captura). Cai para o crachá CSS e fica nele.
  useEffect(() => {
    const el = secao.current;
    if (!el) return undefined;
    const aoPerder = () => setPerdeu(true);
    el.addEventListener('webglcontextlost', aoPerder, true);
    return () => el.removeEventListener('webglcontextlost', aoPerder, true);
  }, []);

  const comWebgl = tier === 'completo' && perto && !perdeu;

  return (
    <section id="equipe" ref={secao} data-fundo="menta-forte" className="secao equipe">
      <h2>Equipe</h2>
      <p className="eq-intro">Quem cuida do seu sorriso, do primeiro retorno à manutenção. Conheça a Dra. Ana e o Dr. Lucas.</p>
      <ul className="eq-grade">
        {equipe.map((p) => (
          <Cracha key={p.id} pessoa={p} tier={tier} comWebgl={comWebgl} />
        ))}
      </ul>
    </section>
  );
}
