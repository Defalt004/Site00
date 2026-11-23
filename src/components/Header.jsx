import { useCallback, useEffect, useRef, useState } from 'react';
import { contactHref } from '../lib/whatsapp';
import { scrollTo } from '../lib/motion';
import { useTier } from '../lib/useTier';
import { useBrilho } from '../lib/useBrilho';
import GlassSurface from './reactbits/GlassSurface';
import Botao from './Botao';

export const LINKS = [
  ['tratamentos', 'Tratamentos'],
  ['clareamento', 'Clareamento'],
  ['equipe', 'Equipe'],
  ['clinica', 'A clínica'],
  ['duvidas', 'Dúvidas'],
  ['contato', 'Contato'],
];

const FOCAVEL = 'a[href], button:not([disabled])';

// Menu de vidro fixo. No celular vira pílula embaixo, e a lista abre de baixo para cima.
export default function Header() {
  const tier = useTier();
  const [aberto, setAberto] = useState(false);
  const menuRef = useRef(null);
  const barraRef = useRef(null);
  const toggleRef = useRef(null);
  useBrilho(barraRef);

  const fechar = useCallback((devolverFoco) => {
    setAberto(false);
    if (devolverFoco) toggleRef.current?.focus();
  }, []);

  useEffect(() => {
    if (!aberto) return undefined;
    // foco no primeiro link da lista quando abre
    menuRef.current?.querySelector('.menu-links a')?.focus();
    const onPointer = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) setAberto(false);
    };
    document.addEventListener('pointerdown', onPointer);
    return () => document.removeEventListener('pointerdown', onPointer);
  }, [aberto]);

  const onKeyDown = (e) => {
    if (!aberto) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      fechar(true);
      return;
    }
    if (e.key !== 'Tab') return;
    const itens = [...menuRef.current.querySelectorAll(FOCAVEL)].filter((n) => n.checkVisibility?.({ visibilityProperty: true }) ?? n.offsetParent !== null);
    if (!itens.length) return;
    const primeiro = itens[0];
    const ultimo = itens[itens.length - 1];
    const ativo = document.activeElement;
    if (e.shiftKey && (ativo === primeiro || !menuRef.current.contains(ativo))) {
      e.preventDefault();
      ultimo.focus();
    } else if (!e.shiftKey && (ativo === ultimo || !menuRef.current.contains(ativo))) {
      e.preventDefault();
      primeiro.focus();
    }
  };

  const irPara = (e, id) => {
    const alvo = document.getElementById(id);
    if (!alvo) return;
    e.preventDefault();
    setAberto(false);
    scrollTo(alvo);
    history.replaceState(null, '', `#${id}`);
  };

  const vidroCompleto = tier === 'completo';

  return (
    <header className="topo">
      <nav
        ref={menuRef}
        className={`menu${aberto ? ' menu-aberto' : ''}`}
        aria-label="Principal"
        onKeyDown={onKeyDown}
      >
        <div className="menu-barra">
          <div ref={barraRef} className="menu-fundo brilho" aria-hidden="true">
            {vidroCompleto ? (
              <GlassSurface
                width="100%"
                height="100%"
                borderRadius={40}
                renderer="auto"
                refraction
                blur={11}
                backgroundOpacity={0.6}
                distortionScale={-70}
                saturation={1.4}
              />
            ) : (
              <div className="vidro" />
            )}
          </div>
          <a className="menu-marca" href="#topo" onClick={(e) => { e.preventDefault(); setAberto(false); scrollTo(0); history.replaceState(null, '', location.pathname + location.search); }}>
            <span className="menu-marca-sinal" aria-hidden="true" />
            Ana &amp; Lucas
          </a>
          <ul className="menu-links" id="menu-links">
            {LINKS.map(([id, nome]) => (
              <li key={id}>
                <a href={`#${id}`} onClick={(e) => irPara(e, id)}>
                  {nome}
                </a>
              </li>
            ))}
          </ul>
          <div className="menu-acoes">
            <Botao variante="cheio" href={contactHref('cabecalho')} data-contact="cabecalho">
              Agendar
            </Botao>
            <button
              ref={toggleRef}
              type="button"
              className="menu-toggle"
              aria-expanded={aberto}
              aria-controls="menu-links"
              aria-label={aberto ? 'Fechar menu' : 'Abrir menu'}
              onClick={() => setAberto((v) => !v)}
            >
              <span />
              <span />
              <span />
            </button>
          </div>
        </div>
      </nav>
    </header>
  );
}
