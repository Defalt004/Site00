import { useId } from 'react';
import { DEFAULT_ANTES, SHADES, shadeSteps, tintFor } from '../lib/shades';

const FOTO = '/fotos/sorriso';
const SRCSET = [640, 1280, 1920].map((w) => `${FOTO}-${w}.webp ${w}w`).join(', ');
const SIZES = '(max-width: 699px) 100vw, 640px';

// Tom aplicado só nos dentes: multiplica pela cor do tom (amarela) e clareia com branco conforme o nível.
function estiloTom(id) {
  const { cor, opacidade } = tintFor(id);
  const nivel = SHADES.find((s) => s.id === id).nivel;
  return { '--tom-cor': cor, '--tom-op': Number((opacidade * 0.8).toFixed(3)), '--tom-luz': Number((0.04 + nivel * 0.34).toFixed(3)) };
}

function Camada({ tipo, tom, alt }) {
  return (
    <div className={`comp-camada comp-camada--${tipo}`} style={estiloTom(tom)} aria-hidden={alt ? undefined : 'true'}>
      <img src={`${FOTO}.webp`} srcSet={SRCSET} sizes={SIZES} width="2400" height="1600" alt={alt || ''} draggable="false" />
      <span className="comp-tom" />
      <span className="comp-luz" />
    </div>
  );
}

// Foto única em duas camadas: "antes" recortado até o divisor, "depois" por baixo.
// O divisor é um input[type=range] transparente sobre a foto; a alça visível acompanha o valor.
export default function ComparadorSorriso({ valor, onValor, depois, brilhoRef }) {
  const id = useId();
  return (
    <div className="comp" style={{ '--pos': `${valor}%` }}>
      <div className="comp-quadro">
        <Camada tipo="depois" tom={depois} alt="Close de um sorriso, com os dentes da frente à mostra" />
        <Camada tipo="antes" tom={DEFAULT_ANTES} />
        <div ref={brilhoRef} className="comp-brilho brilho" aria-hidden="true" />
        <span className="comp-etiqueta comp-etiqueta--antes" aria-hidden="true">Antes</span>
        <span className="comp-etiqueta comp-etiqueta--depois" aria-hidden="true">
          Depois · {depois}
        </span>
        <div className="comp-linha" aria-hidden="true">
          <span className="comp-alca vidro">
            <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 6l-6 6 6 6M15 6l6 6-6 6" />
            </svg>
          </span>
        </div>
        <input
          id={id}
          className="comp-range"
          type="range"
          min="0"
          max="100"
          step="1"
          value={valor}
          onChange={(e) => onValor(Number(e.target.value))}
          aria-valuetext={`${valor}% da foto mostra o antes`}
        />
      </div>
      <label className="comp-rotulo" htmlFor={id}>
        Arraste o divisor, ou use as setas, para comparar o antes e o depois
      </label>
    </div>
  );
}

export { shadeSteps };
