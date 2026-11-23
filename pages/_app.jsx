import 'lenis/dist/lenis.css';
import '../src/styles/tokens.css';
import '../src/styles/base.css';
import '../src/components/reactbits/GlassSurface.css';
import '../src/components/reactbits/GlassIcons.css';
import '../src/components/reactbits/ReflectiveCard.css';
import '../src/styles/glass.css';
import '../src/styles/hero.css';
import '../src/styles/tratamentos.css';
import '../src/styles/clareamento.css';
import '../src/styles/equipe.css';
import '../src/styles/secoes.css';
import { useEffect } from 'react';
import { startLenis } from '../src/lib/motion';
import { useTier } from '../src/lib/useTier';

export default function App({ Component, pageProps }) {
  const tier = useTier();
  // Lenis só no nível completo; o estático usa a rolagem nativa
  useEffect(() => startLenis(tier), [tier]);
  return <Component {...pageProps} />;
}
