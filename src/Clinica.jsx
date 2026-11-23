import Fundo from './components/Fundo';
import Header from './components/Header';
import Footer from './components/Footer';
import WhatsFloat from './components/WhatsFloat';
import Hero from './sections/Hero';
import Tratamentos from './sections/Tratamentos';
import Clareamento from './sections/Clareamento';
import Equipe from './sections/Equipe';
import AClinica from './sections/Clinica';
import Duvidas from './sections/Duvidas';
import Contato from './sections/Contato';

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
        <AClinica />
        <Duvidas />
        <Contato />
      </main>
      <Footer />
      <WhatsFloat />
    </>
  );
}
