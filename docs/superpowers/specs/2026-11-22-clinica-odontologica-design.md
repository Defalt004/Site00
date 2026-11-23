# Site00: clínica odontológica fictícia (design)

Data: 22/11/2026 · Pasta: `D:\Claude Projetos\ProjetoSite\Site00\` · Estado: **aguardando aprovação do Nicolas**

## 1. Intenção e porquê

O Nicolas monta sites fictícios de portfólio para vender sites a negócios locais pela landing da Alcavo (Site05, `alcav.vercel.app`). Este é o site de uma **clínica de dentistas fictícia**. Ele começou pensado para o plano Essencial, mas o Nicolas o colocou no **Profissional** (R$ 2.990), ao lado do Confete, porque o visual pedido passa da "animação leve" que o Essencial promete.

Pedido do Nicolas, nas palavras dele:
- "chamativo, mas com cores claras como branco"
- "bastante botões animados com efeitos"
- "uma rolagem suave e gostosa de ver descendo o scroll (celular também)"
- estilo **liquid glass da Apple**, com três componentes do React Bits: **Reflective Card**, **Glass Surface** e **Glass Icons**
- "backgrounds também de acordo com o site"
- mesmo sendo exemplo de plano, "não deve ser tosco nem feio"
- "não quero que se prenda no design só por conta do plano que ele vai se encaixar"

**O plano não limita o design.** O site entra como exemplo do Profissional no Site05, mas nenhum recurso fica de fora só por causa do plano. O que decide é o que deixa o site mais bonito e combina com o negócio.

Padrão mínimo de qualidade: o Site04 (LUSTRO). Todo site parte de um conceito de animação ligado ao negócio (regra do `CLAUDE.md` da raiz).

## 2. Objetivos, não objetivos e antiobjetivos

**Objetivos**
- Uma página única bonita, clara e com cara de clínica real, que um dono de clínica olhe e queira igual.
- Ter uma **interação própria do negócio**: o antes e depois do clareamento.
- Rolagem suave e fluida em desktop e no iPhone, com microinterações em botões, ícones e cartões.
- Ser publicado na Vercel e entrar no Site05 como exemplo do Profissional.

**Não objetivos**
- Agenda real, login, back-end, formulário que guarda dados ou qualquer dado de paciente.
- Editor de fotos e skill do img.ly, descartados pelo Nicolas.

**Antiobjetivos** (falha mesmo funcionando)
- Parecer template genérico de clínica (azul hospitalar, ilustração de dente sorridente, banco de imagem óbvio).
- Vidro que deixa o texto ilegível ou contraste abaixo de AA.
- Rolagem que trava ou engasga no celular.
- Pedir câmera ao visitante.
- Passar por clínica real: nome, CRO, endereço ou telefone que existam de verdade.

## 3. Restrições

- **Stack:** Next.js 16 com Pages Router, JavaScript, `output: 'export'` e `distDir: 'dist'`, Node 22. É a mesma base do Site04 e do Site05; copiar deles `next.config.mjs`, `scripts/serve.mjs` e o padrão de `vercel.json` (CSP e cabeçalhos).
- **Componentes do React Bits** (licença MIT + Commons Clause): uso em site de cliente permitido, revenda dos componentes não. Copiar as variantes JS + CSS para `src/components/reactbits/`, guardar a licença e citar a origem no `README.md`.
- **Fotos:** reais, de banco gratuito com licença comercial (Unsplash ou Pexels), com o mesmo tratamento de cor (frio, claro, leve tom menta). Créditos em `public/fotos/CREDITOS.md`. Formato WebP com `srcset`. Nada de imagem gerada por IA.
- **Contatos fictícios:** e-mail em `.example`, endereço sem número, CRO fictício e marcado como demonstração.
- **WhatsApp:** todos os botões vão para o número da Alcavo (`5531993326939`), como o Confete já faz (`site03-confete/src/Confete.jsx`). Assim a demo funciona de verdade e quem clicar fala com a Alcavo. As mensagens prontas seguem o texto de um paciente real, igual ao Confete. Montagem num único módulo (`src/lib/whatsapp.js`), coberto por teste. _(Decisão do agente, seguindo o padrão existente.)_
- **Movimento:** três níveis (completo, leve e estático), `?tier=completo|leve|estatico` para testes e `prefers-reduced-motion` respeitado.
- **Testes:** Playwright em Python isolado (`python -I`; usar `-P` se o Playwright estiver no site do usuário, como no Site04), em 390 px com toque e em 1440 px. A **validação final é no Docker Desktop**, servindo o `dist/` de produção, antes de qualquer push.
- **Publicação:** repositório Git próprio em `Site00/`, GitHub privado e Vercel. Só publicar com pedido explícito do Nicolas.
- **Compartilhamento:** `og:title`, `og:description`, `og:url`, `og:image` com URL absoluta (1200×630), `robots.txt` e `sitemap.xml`.

## 4. Abordagens consideradas

| | Abordagem | Troca | Decisão |
|---|---|---|---|
| 1 | **Next.js com exportação estática + React Bits** | Usa os componentes como foram feitos e reaproveita kit, segurança e Docker do Site04 e do Site05. Mais peso que HTML puro, compensado com carregamento sob demanda. | **Escolhida pelo Nicolas** |
| 2 | HTML, CSS e JS puros, como a Véspera | Mais leve, mas exige refazer à mão os três componentes pedidos. | Descartada |
| 3 | React com Vite, sem Next | Leve, mas foge da base do portfólio sem ganho real. | Descartada |

## 5. Direção visual (decidida pelo Nicolas: "A · Menta e gelo")

Mockup aprovado: `.superpowers/brainstorm/1601-1795400858/content/direcao-visual.html` (opção A).

- **Paleta:** fundo `#F6FBFA`; menta `#A8EFE2`; azul-gelo `#CFE9FF`; menta forte `#18A99A` (destaques e ícones); tinta `#0F2B2A` (texto e botão principal). Cores de apoio dos ícones: azul `#3B8DF0`, âmbar `#F4A640`, lilás `#7D68F0`.
- **Tipografia:** Fraunces (títulos, peso 500–600) + Manrope (texto e interface), auto-hospedadas.
- **Vidro:** superfícies translúcidas claras com borda iluminada e sombra suave (Glass Surface). No Chrome a refração por filtro SVG fica ligada; no Safari e no Firefox o próprio componente cai para desfoque, e isso é aceito.
- **Fundo:** manchas de cor menta, gelo e branco, desfocadas e com deriva lenta. O fundo muda de tom suavemente de uma seção para outra, conforme a rolagem. Pode vir de um fundo do React Bits adaptado ou de CSS próprio; o construtor decide pelo desempenho no celular.

## 6. Conceito de animação: "o brilho do sorriso"

O vidro faz o papel do **esmalte limpo**. Um reflexo de luz passa pelas superfícies de vidro, como um dente sendo polido:
- **Na entrada (momento marcante do hero):** o título aparece, e um reflexo largo atravessa o menu, os botões e o crachá, de uma vez, como um "plim" de dente limpo.
- **Na rolagem:** cada bloco de vidro recebe o reflexo ao entrar na tela (um por vez, não todos juntos).
- **Botões:** brilho que passa no hover e no toque, leve elevação e compressão ao clicar.
- **Na interação de clareamento:** o reflexo acompanha o tom que fica mais claro.

Rolagem suave com **Lenis** (como no Site04). Para mover a página por código, usar sempre o Lenis (`scrollToImmediate`), nunca `window.scrollTo` solto. No celular, avaliar o Lenis contra a rolagem nativa: o Site05 precisou de rolagem nativa no toque para ficar fluido no iPhone. Decide quem medir melhor no iPhone do Nicolas pela prévia no Docker.

## 7. Estrutura da página

Nome: **Ana & Lucas Odontologia** (escolha do Nicolas). Clínica de dois dentistas fictícios, a Dra. Ana e o Dr. Lucas; sobrenomes inventados pelo construtor.

1. **Menu de vidro fixo:** marca, links âncora (Tratamentos, Clareamento, Equipe, Clínica, Dúvidas, Contato) e botão "Agendar". No celular, vira uma pílula com menu de vidro que abre de baixo para cima.
2. **Hero:** título em Fraunces ("Um sorriso tratado com calma e precisão.", provisório), subtítulo, botão principal (WhatsApp) e secundário (rola até Tratamentos), fundo menta em movimento e o primeiro crachá refletivo ao lado (embaixo no celular).
3. **Tratamentos (Glass Icons):** 6 a 8 ícones de vidro (limpeza, clareamento, aparelho, alinhadores, implante, canal, odontopediatria, urgência). Ao tocar, abre um cartão de vidro com explicação curta e "Agendar este tratamento".
4. **Clareamento: antes e depois (interação do Profissional).** Detalhes na seção 8.
5. **Equipe (Reflective Card):** os crachás da **Dra. Ana** e do **Dr. Lucas**, com nome, especialidade, CRO fictício, "desde 20xx" e status "Atendendo hoje". No lugar do rosto, um **monograma em vidro com as iniciais**, para não mostrar pessoas reais como dentistas com nome e CRO inventados _(decisão do agente; o Nicolas pode trocar)_. Inclinam com o mouse; no celular, uma leve inclinação conforme a rolagem. **Câmera sempre desligada**; o reflexo usa um vídeo curto em loop de luz suave, feito por nós.
6. **A clínica:** galeria de 4 a 6 fotos reais (recepção, consultório, equipamento, detalhe) com o mesmo tratamento de cor e uma faixa de vidro com diferenciais (esterilização, horário estendido, convênios).
7. **Dúvidas:** acordeão de vidro (convênios, primeira consulta, urgência, formas de pagamento, crianças).
8. **Contato:** horários, endereço fictício sem número, mapa ilustrado (não um Google Maps real) e botão de WhatsApp grande.
9. **Rodapé:** marca, aviso "Site de demonstração criado pela Alcavo" com link para o Site05, e créditos das fotos.

Botão flutuante de WhatsApp em vidro no celular, escondido quando o contato está na tela.

## 8. Interação: antes e depois do clareamento

- Uma foto real de sorriso em close, de banco gratuito.
- **Divisor arrastável** (mouse, toque e teclado, com setas): à esquerda o "antes", à direita o "depois".
- **Escala de cor** dos dentes abaixo (do tom mais amarelado ao mais claro, 6 a 8 tons). Escolher um tom muda o "depois" na hora. O reflexo do "brilho do sorriso" passa ao trocar de tom.
- Como fazer o "antes": uma única foto e uma **máscara dos dentes** (PNG ou SVG feita uma vez à mão). O tom é aplicado só na área dos dentes, por CSS (`mix-blend-mode`) ou canvas. O construtor escolhe a técnica que fique natural no Safari.
- No fim: botão **"Quero esse resultado"**, que abre o WhatsApp com a mensagem pronta: "Olá! Vi a simulação de clareamento no site e quero agendar uma avaliação."
- Aviso pequeno: "Simulação ilustrativa. O resultado depende da avaliação clínica." Clínicas reais têm regras do CFO para antes e depois. Num cliente real, a foto precisa de autorização do paciente.
- Acessível: o divisor é um `input type="range"` com rótulo; a escala de cor são botões com nome do tom.

## 9. Níveis de movimento

| Nível | Quando | O que tem |
|---|---|---|
| Completo | Desktop e celulares bons, sem pedido de movimento reduzido | Tudo: refração WebGL e SVG, fundo em deriva, reflexos, Lenis |
| Leve | Celular fraco, pouca memória ou sem WebGL2 | Vidro só com `backdrop-filter`, ícones e crachás na versão CSS, fundo parado em gradiente, reflexos só em CSS |
| Estático | `prefers-reduced-motion: reduce` ou `?tier=estatico` | Sem deriva, sem reflexo automático e sem inclinação. Rolagem nativa. A interação de clareamento continua funcionando |

Os componentes WebGL (Glass Icons e Reflective Card) carregam só quando a seção se aproxima da tela, e são desligados fora dela. Perda de contexto WebGL cai para a versão CSS sem quebrar a página.

## 10. Verificação

- **Kit desde o primeiro dia:** servidor local que reinicia sozinho, `shot.py` de capturas por seção em 1440 e 390 px, testes de navegador por área, `?tier=`.
- **Esperar condições, nunca tempo fixo**: esta máquina roda WebGL por software no modo headless. Na CSP, usar `wait_for_function` só com função, nunca com texto.
- **Testes de lógica** (`node --test`): escala de cor, montagem da mensagem do WhatsApp, escolha de nível.
- **Navegador:** sem erros de console; todos os botões e âncoras; divisor com toque e teclado; menu do celular; acordeão; contraste do texto sobre vidro; nenhuma rolagem horizontal; reduced motion.
- **Docker Desktop (obrigatório antes de publicar):** `Dockerfile` servindo o `dist/` de produção. Abrir a URL do contêiner em desktop e no celular (o iPhone do Nicolas pela rede local, como no Site05), rodar a suíte contra ela e registrar o que passou.
- **Revisão independente** antes de mostrar o resultado e depois dos tratadores de evento (resize, toque, foco, teclado, perda de WebGL).

## 11. Integração com o Site05 (etapa separada, depois do site no ar)

No repositório do Site05: incluir a demo como **item novo** em `demos` (`src/content.js`) e em `exemplos` do Profissional (`['confete', '<id>']`). A vaga `site01` do Essencial continua reservada para a reforma do site01, como está nas pendências do Site05, e gerar a captura em `public/demos/` com `scripts/capture-demos.py`. Só depois de o Site00 ter URL pública verificada, e com publicação autorizada pelo Nicolas.

## 12. O que ainda está em aberto

Decisões do Nicolas, tomadas depois da revisão:
- Nome: Ana & Lucas Odontologia.
- O plano não limita o design.

Decisões do agente que o Nicolas pode trocar:
- WhatsApp com o número da Alcavo, como no Confete (seção 3).
- Monograma no lugar do rosto nos crachás (seção 7).
- Demo nova no Profissional, com a vaga do site01 mantida (seção 11).

Decisões que ficam com o construtor:
- Técnica exata da máscara e do tom no clareamento (seção 8).
- Fundo do React Bits adaptado ou fundo próprio em CSS (seção 5).
- Lenis ou rolagem nativa no toque, medido no iPhone (seção 6).
- Textos finais, nomes dos dentistas fictícios e escolha das fotos, dentro da direção acima.
