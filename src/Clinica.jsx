import Fundo from './components/Fundo';
import Header from './components/Header';
import Hero from './sections/Hero';
import Tratamentos from './sections/Tratamentos';
import Clareamento from './sections/Clareamento';
import Equipe from './sections/Equipe';

// Seções provisórias: as reais entram nas Tarefas 4 a 9 e substituem cada uma destas.
const SECOES = [
  ['clinica', 'neutro', 'A clínica'],
  ['duvidas', 'menta', 'Dúvidas'],
  ['contato', 'gelo', 'Contato'],
];

export default function Clinica() {
  return (
    <>
      <Fundo />
      <Header />
      <main id="topo">
        <Hero />
        <Tratamentos />
        <Clareamento />
        <Equipe />
        {SECOES.map(([id, fundo, titulo]) => (
          <section key={id} id={id} data-fundo={fundo} className="secao">
            <h2>{titulo}</h2>
          </section>
        ))}
      </main>
    </>
  );
}
