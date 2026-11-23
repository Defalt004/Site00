import { useRef } from 'react';
import { clinica } from '../content';
import { contactHref } from '../lib/whatsapp';
import { useBrilho } from '../lib/useBrilho';
import Botao from '../components/Botao';
import MapaIlustrado from '../components/MapaIlustrado';

export default function Contato() {
  const cartao = useRef(null);
  const mapa = useRef(null);
  useBrilho(cartao);
  useBrilho(mapa);
  return (
    <section id="contato" data-fundo="gelo" className="secao contato">
      <h2>Contato</h2>
      <p className="co-intro">Chame no WhatsApp para agendar ou tirar dúvidas. A resposta vem com os horários livres.</p>
      <div className="co-grade">
        <div ref={cartao} className="co-cartao vidro brilho">
          <h3>Horários</h3>
          <ul className="contato-horarios">
            {clinica.horarios.map((h) => (
              <li key={h}>{h}</li>
            ))}
          </ul>
          <h3>Endereço</h3>
          <p className="co-endereco">{clinica.endereco}</p>
          <h3>E-mail</h3>
          <p className="co-email">{clinica.email}</p>
          <Botao href={contactHref('contato')} className="contato-whats">
            Chamar no WhatsApp
          </Botao>
        </div>
        <div ref={mapa} className="co-mapa vidro brilho">
          <MapaIlustrado />
        </div>
      </div>
    </section>
  );
}
