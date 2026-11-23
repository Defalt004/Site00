import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import dynamic from 'next/dynamic';
import { tratamentos } from '../content';
import { useTier } from '../lib/useTier';
import TratamentoCard from '../components/TratamentoCard';
import { Icone } from '../components/icones';

// Medidas dos ícones: iguais no WebGL (GlassIcons) e no CSS, para a troca não mexer na página.
const MEDIDAS = {
  largo: { size: 96, gap: 56, columns: 4 },
  estreito: { size: 88, gap: 44, columns: 2 },
};
const TILT = 16;
const TINTA = '#0f2b2a';

// Cor do ícone: da cor do tratamento, um pouco mais clara, até ela.
const gradiente = (cor) => `linear-gradient(135deg, color-mix(in srgb, ${cor} 62%, #ffffff), ${cor})`;

const Ctx = createContext(null);

// Versão CSS dos ícones (nível leve, estático, sem WebGL2, perda de contexto, ou longe da tela, e
// enquanto o chunk do WebGL carrega). Usa as mesmas classes do GlassIcons: placa inclinada, vidro, ícone e legenda.
function IconesCss({ itens, medidas }) {
  const { size, gap, columns } = medidas;
  const radius = Math.round(size * 0.3);
  return (
    <div
      className="glass-icons glass-icons--labels-always glass-icons--css"
      style={{
        '--glass-icons-size': `${size}px`,
        '--glass-icons-radius': `${radius}px`,
        '--glass-icons-gap': `${gap}px`,
        '--glass-icons-row-gap': `${gap + 26}px`,
        '--glass-icons-columns': columns,
        '--glass-icons-tint': 'color-mix(in srgb, #ffffff 24%, transparent)',
        '--glass-icons-ink': TINTA,
        '--glass-icons-glyph-shadow': 'rgba(255, 255, 255, 0.5)',
        '--glass-icons-tilt': `${TILT}deg`,
        '--glass-icons-label': TINTA,
        '--glass-icons-drop': 'rgba(24, 24, 27, 0.28)',
      }}
    >
      {itens.map((item) => (
        <button
          key={item.id}
          type="button"
          className={`glass-icon ${item.className}`}
          data-glass-icon=""
          aria-label={item.label}
          onClick={item.onClick}
        >
          <span className="glass-icon-plate glass-icon-plate--tilt" style={{ backgroundColor: item.base, backgroundImage: item.color }} />
          <span className="glass-icon-glass">
            <span className="glass-icon-brilho" />
          </span>
          <span className="glass-icon-face">
            <span className="glass-icon-glyph" aria-hidden="true">
              {item.icon}
            </span>
          </span>
          <span className="glass-icon-label">{item.label}</span>
        </button>
      ))}
    </div>
  );
}

function Carregando() {
  const props = useContext(Ctx);
  return props ? <IconesCss {...props} /> : null;
}

// Só baixa o GlassIcons (e o WebGL) quando a seção chega perto da tela.
const GlassIcons = dynamic(() => import('../components/reactbits/GlassIcons'), {
  ssr: false,
  loading: () => <Carregando />,
});

export default function Tratamentos() {
  const tier = useTier();
  const secao = useRef(null);
  const [perto, setPerto] = useState(false);
  const [perdeu, setPerdeu] = useState(false);
  const [estreito, setEstreito] = useState(false);
  const [aberto, setAberto] = useState(null);
  const voltarPara = useRef(null);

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

  // Perda de contexto WebGL: o evento não borbulha, então escuta na captura. Cai para o CSS e fica nele.
  useEffect(() => {
    const el = secao.current;
    if (!el) return undefined;
    const aoPerder = () => setPerdeu(true);
    el.addEventListener('webglcontextlost', aoPerder, true);
    return () => el.removeEventListener('webglcontextlost', aoPerder, true);
  }, []);

  useEffect(() => {
    const mq = window.matchMedia('(max-width: 699px)');
    const atualiza = () => setEstreito(mq.matches);
    atualiza();
    mq.addEventListener('change', atualiza);
    return () => mq.removeEventListener('change', atualiza);
  }, []);

  const abrir = useCallback((id) => {
    voltarPara.current = id;
    setAberto(id);
  }, []);
  const fechar = useCallback(() => setAberto(null), []);

  // Ao fechar, o foco volta ao ícone que abriu o cartão.
  useEffect(() => {
    if (aberto !== null || !voltarPara.current) return;
    secao.current?.querySelector(`.ico-${voltarPara.current}`)?.focus();
    voltarPara.current = null;
  }, [aberto]);

  const medidas = estreito ? MEDIDAS.estreito : MEDIDAS.largo;
  const itens = tratamentos.map((t) => ({
    id: t.id,
    label: t.nome,
    icon: <Icone nome={t.icone} />,
    color: gradiente(t.cor),
    base: t.cor, // cor sólida de reserva (Safari anterior ao 16.2 não entende color-mix)
    className: `ico-${t.id}`,
    onClick: () => abrir(t.id),
  }));
  // Com o cartão aberto o WebGL é desmontado (o cartão fica sobre a grade e o canvas não precisa continuar rodando).
  const comWebgl = tier === 'completo' && perto && !perdeu && aberto === null;
  const item = tratamentos.find((t) => t.id === aberto);

  return (
    <section id="tratamentos" ref={secao} data-fundo="menta" className="secao tratamentos">
      <h2>Tratamentos</h2>
      <p className="trat-intro">Toque em um tratamento para ver como funciona e agendar uma avaliação.</p>
      <div className="trat-grade">
        {comWebgl ? (
          <Ctx.Provider value={{ itens, medidas }}>
            <GlassIcons
              items={itens}
              size={medidas.size}
              gap={medidas.gap}
              columns={medidas.columns}
              plate="tilt"
              tilt={TILT}
              hover="press"
              labels="always"
              theme="light"
              iconColor={TINTA}
              tint="#ffffff"
              tintOpacity={0.24}
            />
          </Ctx.Provider>
        ) : (
          <IconesCss itens={itens} medidas={medidas} />
        )}
      </div>
      {item && <TratamentoCard item={item} aoFechar={fechar} />}
    </section>
  );
}
