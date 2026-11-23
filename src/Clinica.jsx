import Fundo from './components/Fundo';
import Header from './components/Header';

// Seções provisórias: as reais entram nas Tarefas 4 a 9 e substituem cada uma destas.
const SECOES = [
  ['tratamentos', 'menta', 'Tratamentos'],
  ['clareamento', 'gelo', 'Clareamento'],
  ['equipe', 'menta-forte', 'Equipe'],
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
        <section className="secao" data-fundo="menta">
          <h1>Ana &amp; Lucas Odontologia</h1>
        </section>
        {SECOES.map(([id, fundo, titulo]) => (
          <section key={id} id={id} data-fundo={fundo} className="secao">
            <h2>{titulo}</h2>
          </section>
        ))}
      </main>
    </>
  );
}
