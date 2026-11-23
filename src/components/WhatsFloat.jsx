import { useEffect, useState } from 'react';
import { contactHref } from '../lib/whatsapp';

// Botão de vidro no celular: aparece depois do hero e some quando o contato está na tela.
export default function WhatsFloat() {
  const [visivel, setVisivel] = useState(false);
  useEffect(() => {
    const hero = document.querySelector('.hero');
    const contato = document.getElementById('contato');
    if (!hero || !contato || !('IntersectionObserver' in window)) return undefined;
    const na = { hero: true, contato: false };
    // a margem negativa faz uma fresta de poucos pixels (borda, arredondamento) não contar como "na tela"
    const io = new IntersectionObserver(
      (entradas) => {
        entradas.forEach((e) => {
          na[e.target === hero ? 'hero' : 'contato'] = e.isIntersecting;
        });
        setVisivel(!na.hero && !na.contato);
      },
      { rootMargin: '-8px 0px -8px 0px' },
    );
    io.observe(hero);
    io.observe(contato);
    return () => io.disconnect();
  }, []);
  return (
    <a
      className="whats-flutuante vidro"
      href={contactHref('flutuante')}
      target="_blank"
      rel="noopener noreferrer"
      aria-label="Falar com a clínica no WhatsApp"
      data-visivel={visivel ? 'true' : 'false'}
    >
      <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
        <path
          fill="currentColor"
          d="M12 2.5a9.4 9.4 0 0 0-8.1 14.1L2.5 21.5l5-1.3A9.4 9.4 0 1 0 12 2.5zm0 17.100c-1.500 0-2.900-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A7.800 7.800 0 1 1 12 19.600zm4.300-5.800c-.2-.1-1.400-.7-1.600-.8-.2-.1-.4-.1-.5.1-.2.200-.6.800-.8 1-.1.200-.3.200-.5.100-.2-.1-1-.4-1.900-1.200-.7-.6-1.200-1.400-1.300-1.600-.1-.2 0-.4.100-.5l.4-.4.2-.4c.1-.1 0-.3 0-.4l-.7-1.700c-.2-.4-.4-.4-.5-.4h-.4c-.2 0-.4.100-.6.300-.2.200-.8.800-.8 1.900s.8 2.200.9 2.300c.1.200 1.600 2.500 3.900 3.500 1.400.6 1.900.6 2.600.5.400-.1 1.400-.6 1.600-1.100.2-.5.200-1 .1-1.100-.1-.1-.2-.2-.5-.3z"
        />
      </svg>
    </a>
  );
}
