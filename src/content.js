// Conteúdo de demonstração (clínica fictícia). Nomes, CROs e e-mail são inventados.
export const clinica = {
  nome: 'Ana & Lucas Odontologia',
  slogan: 'Cuidado de verdade para o seu sorriso, sem pressa e sem susto.',
  endereco: 'Rua das Acácias, bairro Savassi, Belo Horizonte, MG',
  horarios: [
    'Segunda a sexta, das 8h às 19h',
    'Sábado, das 8h às 12h',
  ],
  email: 'contato@analucas.example',
};

export const tratamentos = [
  { id: 'clareamento', nome: 'Clareamento', resumo: 'Sorriso mais claro, com acompanhamento e sem sensibilidade exagerada.', icone: 'brilho', cor: '#F4A640' },
  { id: 'limpeza', nome: 'Limpeza e prevenção', resumo: 'Limpeza profissional e orientação para manter tudo em dia.', icone: 'gota', cor: '#18A99A' },
  { id: 'ortodontia', nome: 'Ortodontia', resumo: 'Aparelho fixo ou alinhador transparente, conforme o seu caso.', icone: 'alinhador', cor: '#3B8DF0' },
  { id: 'implante', nome: 'Implante', resumo: 'Reposição de dente com planejamento digital e recuperação tranquila.', icone: 'implante', cor: '#7D68F0' },
  { id: 'lentes', nome: 'Lentes de contato dental', resumo: 'Lâminas finas que ajustam forma e cor dos dentes da frente.', icone: 'lente', cor: '#CFE9FF' },
  { id: 'canal', nome: 'Tratamento de canal', resumo: 'Alívio da dor com anestesia cuidadosa e atendimento sem correria.', icone: 'raiz', cor: '#3B8DF0' },
  { id: 'infantil', nome: 'Odontopediatria', resumo: 'Consultas leves para a criança perder o medo do dentista.', icone: 'estrela', cor: '#F4A640' },
  { id: 'restauracao', nome: 'Restauração estética', resumo: 'Resina na cor do seu dente, para tratar cárie e disfarçar lascas.', icone: 'dente', cor: '#A8EFE2' },
];

export const equipe = [
  {
    id: 'ana',
    nome: 'Dra. Ana Beltrão',
    iniciais: 'AB',
    especialidade: 'Ortodontia e estética do sorriso',
    cro: 'CRO-MG 00000 (fictício)',
    desde: 'Na clínica desde 2014',
    status: 'Atende com hora marcada',
  },
  {
    id: 'lucas',
    nome: 'Dr. Lucas Menezes',
    iniciais: 'LM',
    especialidade: 'Implantes e cirurgia oral',
    cro: 'CRO-MG 00001 (fictício)',
    desde: 'Na clínica desde 2016',
    status: 'Atende com hora marcada',
  },
];

export const diferenciais = [
  { titulo: 'Avaliação sem pressa', texto: 'A primeira consulta serve para ouvir você e explicar cada opção com clareza.' },
  { titulo: 'Plano claro antes de começar', texto: 'Você sabe o que será feito, em quanto tempo e quanto custa antes de iniciar.' },
  { titulo: 'Atendimento acolhedor', texto: 'Ambiente calmo, conversa simples e cuidado com quem tem medo de dentista.' },
  { titulo: 'Tecnologia a favor do conforto', texto: 'Exames e planejamento digitais para um tratamento mais preciso e menos invasivo.' },
];

export const duvidas = [
  { pergunta: 'Como agendo uma avaliação?', resposta: 'É só chamar a gente no WhatsApp. Respondemos com os horários livres e você escolhe o melhor para a sua rotina.' },
  { pergunta: 'O clareamento deixa os dentes sensíveis?', resposta: 'Pode haver uma sensibilidade leve e passageira. Na avaliação definimos o método e o produto mais confortáveis para o seu caso.' },
  { pergunta: 'Vocês atendem crianças?', resposta: 'Sim. A odontopediatria é feita com calma, brincadeira e explicações simples para a criança se sentir segura.' },
  { pergunta: 'Quais formas de pagamento vocês aceitam?', resposta: 'Aceitamos cartão, Pix e parcelamento. Os detalhes são combinados no plano de tratamento, antes de começar.' },
  { pergunta: 'A simulação do site mostra o resultado real?', resposta: 'Ela é uma ilustração para dar uma ideia. O resultado de verdade depende dos seus dentes e é definido na avaliação.' },
];
