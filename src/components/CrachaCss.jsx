// Crachá da equipe sem WebGL: placa metálica em CSS, com o mesmo conteúdo do ReflectiveCard.
// Entra nos níveis leve e estático, sem WebGL2, após perda de contexto e enquanto o WebGL carrega.

// Conteúdo comum às duas versões (o ReflectiveCard recebe isto como children).
export function CrachaConteudo({ pessoa }) {
  return (
    <div className="eq-conteudo">
      <div className="eq-topo">
        <span className="eq-marca">Ana &amp; Lucas · Equipe</span>
        <span className="eq-status">
          <span className="eq-ponto" aria-hidden="true" />
          {pessoa.status}
        </span>
      </div>
      <div className="eq-monograma" data-monograma="" aria-hidden="true">
        {pessoa.iniciais}
      </div>
      <h3 className="eq-nome">{pessoa.nome}</h3>
      <p className="eq-cargo">{pessoa.especialidade}</p>
      <dl className="eq-id">
        <div>
          <dt>Registro</dt>
          <dd>{pessoa.cro}</dd>
        </div>
        <div>
          <dt>Tempo de casa</dt>
          <dd>{pessoa.desde}</dd>
        </div>
      </dl>
    </div>
  );
}

export default function CrachaCss({ pessoa }) {
  return (
    <div className="eq-placa">
      <div className="eq-metal" aria-hidden="true" />
      <div className="eq-glare" aria-hidden="true" />
      <CrachaConteudo pessoa={pessoa} />
      <span className="eq-borda" aria-hidden="true" />
    </div>
  );
}
