import { clinica } from '../content';
import { galeria } from '../galeria';

const LICENCA = { Pexels: 'Pexels License', Unsplash: 'Unsplash License' };

export default function Footer() {
  return (
    <footer className="rodape">
      <div className="rodape-miolo">
        <div className="rodape-topo">
          <p className="rodape-marca">{clinica.nome}</p>
          <a className="rodape-link" href="#creditos">
            Créditos das fotos
          </a>
        </div>
        <section id="creditos" className="rodape-creditos" aria-labelledby="creditos-titulo">
          <h2 id="creditos-titulo">Créditos das fotos</h2>
          <p>Fotos reais de bancos gratuitos, tratadas com o mesmo tom de cor. Os nomes, o endereço e o e-mail da clínica são fictícios.</p>
          <ul>
            {galeria.map((f) => (
              <li key={f.id}>
                {f.rotulo}: foto de {f.autor} na{' '}
                <a href={f.link} target="_blank" rel="noopener noreferrer">
                  {f.fonte}
                </a>{' '}
                ({LICENCA[f.fonte]}).
              </li>
            ))}
            <li>Comparador de clareamento: foto de Ozkan Guner na Unsplash (Unsplash License).</li>
          </ul>
        </section>
        <p className="rodape-aviso">
          <a href="https://alcav.vercel.app/" target="_blank" rel="noopener noreferrer">
            Site de demonstração criado pela Alcavo
          </a>
        </p>
      </div>
    </footer>
  );
}
