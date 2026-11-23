import { useRef } from 'react';
import { useBrilho } from '../lib/useBrilho';

// variante "cheio" (tinta) ou "vidro". Com href vira link; sem href, botão.
export default function Botao({ variante = 'cheio', href, onClick, children, className = '', ...resto }) {
  const ref = useRef(null);
  const vidro = variante === 'vidro';
  useBrilho(ref);
  const classes = `botao botao-${variante}${vidro ? ' vidro brilho' : ''} ${className}`.trim();
  if (href) {
    const externo = /^https?:/.test(href);
    return (
      <a
        ref={ref}
        className={classes}
        href={href}
        onClick={onClick}
        {...(externo ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
        {...resto}
      >
        <span>{children}</span>
      </a>
    );
  }
  return (
    <button ref={ref} type="button" className={classes} onClick={onClick} {...resto}>
      <span>{children}</span>
    </button>
  );
}
