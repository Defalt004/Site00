import { useRef } from 'react';
import { diferenciais } from '../content';
import { galeria, srcSet } from '../galeria';
import { useBrilho } from '../lib/useBrilho';

// A clínica: galeria de fotos reais (mesmo tom de cor) e, sobre ela, uma faixa de vidro com os diferenciais.
export default function Clinica() {
  const faixa = useRef(null);
  useBrilho(faixa);
  return (
    <section id="clinica" data-fundo="neutro" className="secao clinica">
      <h2>A clínica</h2>
      <p className="cl-intro">Um espaço claro e organizado, pensado para você chegar tranquilo e sair com tudo explicado.</p>
      <div className="cl-palco">
        <ul className="cl-galeria">
          {galeria.map((f) => (
            <li key={f.id} className="cl-foto">
              <figure>
                <img
                  src={`/fotos/${f.id}-1280.webp`}
                  srcSet={srcSet(f.id)}
                  sizes="(min-width: 1160px) 360px, (min-width: 900px) 32vw, 100vw"
                  width="1280"
                  height="853"
                  alt={f.alt}
                  loading="lazy"
                  decoding="async"
                />
                <figcaption className="cl-legenda">{f.rotulo}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
        <div ref={faixa} className="cl-diferenciais vidro brilho">
          <h3 className="so-leitor">Nossos diferenciais</h3>
          <ul className="cl-dif-lista">
            {diferenciais.map((d) => (
              <li key={d.titulo}>
                <strong>{d.titulo}</strong>
                <span>{d.texto}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
