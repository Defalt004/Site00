# Ana & Lucas Odontologia: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objetivo:** construir em `Site00/` o site de página única da clínica fictícia Ana & Lucas Odontologia, claro e em liquid glass, com rolagem suave, botões animados, o antes e depois do clareamento e os crachás refletivos da equipe, validado no Docker Desktop.

**Arquitetura:** Next.js com exportação estática (`dist/`), copiando do Site05 a organização (`src/config`, `src/lib`, `src/sections`, `src/components`, `src/styles`), o servidor local, o gerador de `vercel.json` e os testes. Lógica pura em `src/lib` com `node --test`; cada seção em um arquivo; componentes do React Bits copiados em `src/components/reactbits/` e carregados sob demanda. Um nível de movimento (`completo | leve | estatico`) decide o que liga.

**Stack:** Node 22, Next 16.4.6 (Pages Router, JS), React 19.3.0, Lenis 1.3.27, React Bits (GlassSurface, GlassIcons, ReflectiveCard, variantes JS + CSS), Playwright em Python, Docker Desktop (nginx).

**Spec:** `docs/superpowers/specs/2026-11-22-clinica-odontologica-design.md` (ler junto com este plano).

## Restrições globais

- Textos em português do Brasil com acentuação correta. Nome: **Ana & Lucas Odontologia**; dentistas **Dra. Ana** e **Dr. Lucas** com sobrenomes e CRO fictícios.
- O plano comercial não limita o design (spec, seção 1).
- Paleta: `#F6FBFA` fundo, `#A8EFE2` menta, `#CFE9FF` gelo, `#18A99A` menta forte, `#0F2B2A` tinta; apoio `#3B8DF0`, `#F4A640`, `#7D68F0`. Fontes Fraunces (títulos 500–600) e Manrope, auto-hospedadas em `public/fonts/`.
- WhatsApp: `WHATSAPP_NUMBER = '5531993326939'` (número da Alcavo), montado só por `src/lib/whatsapp.js`.
- Contatos fictícios: e-mail em `.example`, endereço sem número, sem Google Maps real.
- Fotos reais de Unsplash ou Pexels, sem rostos identificáveis, WebP com `srcset`, créditos em `public/fotos/CREDITOS.md`. Nenhuma imagem gerada por IA.
- Câmera nunca: `ReflectiveCard` sempre com `webcam={false}`; `Permissions-Policy: camera=()`.
- Rolar por código só pelo Lenis (`scrollToImmediate`/`scrollTo` de `src/lib/motion.js`), nunca `window.scrollTo` solto.
- Testes de navegador: Python isolado (`python -I`; `python -P` se o Playwright estiver no site do usuário), 390 px com toque e 1440 px, `wait_for_function` só com função (a CSP bloqueia a forma em texto), esperar condições e nunca tempos fixos.
- Após cada build, reiniciar o servidor local (`npm run fresh`).
- Commits com caminhos explícitos no `git add`. Nada de push sem pedido do Nicolas.
- Escrever arquivos com a ferramenta de escrita, não com heredoc do Git Bash.

## Foco da revisão

1. **Safari do iPhone:** o vidro cai para desfoque, e o texto sobre ele precisa continuar legível (AA). A rolagem no toque não pode engasgar. Teste: contraste medido em 390 px no nível `leve` (Tarefa 3) e medição do Lenis contra a rolagem nativa na prévia do Docker (Tarefa 10).
2. **Sem WebGL2 ou contexto WebGL perdido:** ícones e crachás caem para a versão CSS, sem buraco em branco. Teste: `test_fallback.py` força `WEBGL_lose_context` e `?tier=leve` (Tarefa 5 e Tarefa 7).
3. **Arrastar o divisor no celular:** a página não pode rolar na horizontal nem pular. O teclado (setas, Home, End) também precisa funcionar. Teste: `test_clareamento.py` com toque e teclado (Tarefa 6).
4. **Girar ou redimensionar a tela:** os canvas WebGL acompanham o novo tamanho. Esse defeito foi crítico no Site04. Teste: `set_viewport_size` de 1440 para 390 e de volta, conferindo o tamanho do canvas (Tarefa 7).
5. **Âncoras e recarregar no meio da página:** o menu leva à seção certa, com o cabeçalho sem cobrir o título. Recarregar no meio não deixa reflexos ou entradas presos em estado inicial. Teste: `test_nav.py` (Tarefa 3).

---

### Tarefa 1: Base do projeto e kit de verificação

**Arquivos:**
- Criar: `package.json`, `next.config.mjs`, `jsconfig.json`, `.gitignore` (`node_modules/`, `dist/`, `.next/`, `.superpowers/`, `__pycache__/`), `pages/_app.jsx`, `pages/_document.jsx`, `pages/index.jsx`, `pages/404.jsx`, `src/Clinica.jsx`, `src/config/site.js`
- Copiar e adaptar do Site05: `scripts/serve.mjs` (porta **4190**), `scripts/fresh.ps1`, `tests-browser/helpers.py` (variável `CLINICA_TEST_URL`, padrão `http://127.0.0.1:4190`), `tests-browser/run_all.py`, `tests-browser/shot.py`
- Criar: `Dockerfile`, `docker/nginx.conf`, `tests/smoke.test.mjs`, `tests-browser/test_smoke.py`

**Interfaces:**
- Produz: `SITE_URL` (`'https://ana-lucas-odontologia.vercel.app'`, provisório até a Vercel confirmar) e `WHATSAPP_NUMBER` em `src/config/site.js`. `npm run build` gera `dist/`; `npm start` serve em 4190; `npm test` roda `node --test "tests/*.test.mjs"`.

- [ ] **Passo 1:** `git init` em `Site00/`, branch `main`. Criar os arquivos acima com `package.json` igual ao do Site05 (nome `ana-lucas-odontologia`, `"type": "module"`, dependências `next@16.4.6`, `react@19.3.0`, `react-dom@19.3.0`, `lenis@1.3.27`) e `next.config.mjs` igual ao do Site04 (`output: 'export'`, `distDir: 'dist'`).
- [ ] **Passo 2:** teste `tests/smoke.test.mjs`: depois do build, `dist/index.html` existe e contém `Ana & Lucas Odontologia` (escapado como `&amp;`). Rodar `npm test` e ver falhar.
- [ ] **Passo 3:** `src/Clinica.jsx` renderiza `<main>` com um `<h1>` provisório; `npm install`, `npm run build`, ver o teste passar.
- [ ] **Passo 4:** `Dockerfile` em dois estágios: `node:22-alpine` roda `npm ci && npm run build`; `nginx:alpine` serve `dist/` com `docker/nginx.conf` (porta 8080, `try_files $uri $uri.html $uri/ =404`, os mesmos cabeçalhos de segurança do `vercel.json`). Verificar: `docker build -t ana-lucas . && docker run --rm -d -p 8090:8080 --name ana-lucas ana-lucas` e `curl -sI http://127.0.0.1:8090/` responde `200`. Se o Docker Desktop estiver desligado, avisar o Nicolas e seguir com o servidor local.
- [ ] **Passo 5:** `test_smoke.py` abre 1440 e 390 px sem erros de página; `python -I tests-browser/run_all.py` passa contra `npm run fresh`.
- [ ] **Passo 6:** commit `chore: base do site da clínica e kit de verificação`.

### Tarefa 2: Lógica pura (WhatsApp, níveis, escala de cor, conteúdo)

**Arquivos:**
- Criar: `src/lib/whatsapp.js`, `src/lib/tier.js`, `src/lib/shades.js`, `src/content.js`
- Testes: `tests/whatsapp.test.mjs`, `tests/tier.test.mjs`, `tests/shades.test.mjs`, `tests/content.test.mjs`

**Interfaces:**
- Produz:
  - `whatsappUrl(number: string, text: string) -> string` e `contactHref(placement: string, extra?: string) -> string`. Placements: `'cabecalho' | 'topo' | 'tratamento' | 'clareamento' | 'contato' | 'flutuante'`. `extra` só vale para `'tratamento'` (nome do tratamento). Placement desconhecido lança `Error`.
  - `pickTier({ reduceMotion, touch, webgl2, lowMemory }) -> 'completo' | 'leve' | 'estatico'`; `detectEnv()`; `forcedTier()` (lê `?tier=`); `TIERS`.
  - `SHADES: Array<{ id: string, nome: string, cor: string, nivel: number }>` (8 tons, do mais escuro ao mais claro, `nivel` de 0 a 1); `DEFAULT_ANTES = 'A3'`, `DEFAULT_DEPOIS = 'B1'`; `tintFor(id: string) -> { cor: string, opacidade: number }`; `shadeSteps(antes, depois) -> number` (quantos tons clareou).
  - `content.js`: `clinica` (nome, slogan, endereço sem número, horários, e-mail `contato@analucas.example`), `tratamentos[]` (`{ id, nome, resumo, icone, cor }`, de 6 a 8), `equipe[]` (`{ id, nome, iniciais, especialidade, cro, desde, status }`, 2 itens: Ana e Lucas), `diferenciais[]`, `duvidas[]` (`{ pergunta, resposta }`, 5 itens).

- [ ] **Passo 1:** testes que falham:
  - `contactHref('clareamento')` começa com `https://wa.me/5531993326939?text=` e decodifica para `Olá! Vi a simulação de clareamento no site e quero agendar uma avaliação.`
  - `contactHref('tratamento', 'Implante')` contém `Implante`; `contactHref('xyz')` lança erro.
  - `pickTier({reduceMotion:true})` é `'estatico'`; `pickTier({touch:true, webgl2:true})` é `'completo'`; `pickTier({webgl2:false})` e `pickTier({lowMemory:true})` são `'leve'`.
  - `SHADES.length === 8`, `nivel` estritamente crescente, ids únicos, `tintFor('A3')` tem opacidade maior que `tintFor('B1')`, `shadeSteps('A3','B1') > 0`.
  - `content`: `equipe` tem exatamente os ids `ana` e `lucas`; nenhum e-mail fora de `.example`; nenhum endereço com número (`/\d+/` só em horários e CRO).
- [ ] **Passo 2:** `npm test` e ver falhar.
- [ ] **Passo 3:** implementar. As mensagens prontas falam como paciente. O nível passa a ser `leve` no toque só se faltar WebGL2 ou houver pouca memória (`navigator.deviceMemory <= 2`); a escolha entre Lenis e rolagem nativa no toque é medida na Tarefa 10, não aqui.
- [ ] **Passo 4:** `npm test` passa.
- [ ] **Passo 5:** commit `feat: lógica de WhatsApp, níveis, escala de cor e conteúdo`.

### Tarefa 3: Sistema visual, vidro, fundo, rolagem e menu

**Arquivos:**
- Criar: `src/styles/tokens.css`, `src/styles/base.css`, `src/styles/glass.css` (classe `.vidro` e o reflexo `.brilho`), `src/components/reactbits/GlassSurface.jsx` e `.css` (cópia JS + CSS do React Bits com cabeçalho de origem e licença), `LICENSES/react-bits.md`, `src/components/Fundo.jsx`, `src/components/Header.jsx`, `src/components/Botao.jsx`, `src/lib/motion.js`, `src/lib/useTier.js`, `src/lib/useBrilho.js`
- Copiar do Site05 e adaptar: `src/lib/motion.js` (Lenis, `scrollTo`, `scrollToImmediate`), `src/lib/useTier.js`
- Baixar: Fraunces e Manrope em `public/fonts/` (woff2)
- Testes: `tests-browser/test_nav.py`, `tests-browser/test_glass.py`

**Interfaces:**
- Consome: `pickTier`, `detectEnv`, `forcedTier` (Tarefa 2).
- Produz:
  - `useTier() -> 'completo' | 'leve' | 'estatico'`, também em `document.documentElement.dataset.tier`.
  - `<Botao variante="cheio" | "vidro" href onClick>`: brilho que passa no hover e no toque, elevação de 2 px e escala 0,97 ao pressionar.
  - `useBrilho(ref)`: adiciona a classe `brilho-ativo` uma vez quando o elemento entra na tela (IntersectionObserver), o que faz o reflexo atravessar o vidro. Não faz nada no nível `estatico`.
  - `<Fundo />`: manchas de cor desfocadas e com deriva, e o tom muda por seção. Lê o atributo `data-fundo` da seção visível.
  - `<Header />`: menu de vidro fixo com âncoras (`#tratamentos`, `#clareamento`, `#equipe`, `#clinica`, `#duvidas`, `#contato`) e o botão Agendar (`contactHref('cabecalho')`). No celular vira pílula, e o menu abre de baixo para cima.
- [ ] **Passo 1:** `test_nav.py` (falha): clicar em cada âncora deixa o topo do `<h2>` da seção entre 0 e 140 px do topo da janela, em 1440 e 390 px. Recarregar com `#equipe` não deixa elementos com `opacity < 1` nessa seção depois da entrada. O menu do celular abre, prende o foco, fecha no Esc e devolve o foco.
- [ ] **Passo 2:** `test_glass.py` (falha): em `?tier=leve`, 390 px, o contraste entre o texto do menu e a cor efetiva do vidro é ≥ 4,5. Calcular com a cor de fundo computada e uma amostra de pixel da captura.
- [ ] **Passo 3:** implementar. O `GlassSurface` fica com `renderer="auto"`. O reflexo `.brilho` segue o mockup aprovado (gradiente inclinado de 100°, de transparente para `rgba(255,255,255,.85)`). O Lenis entra só no nível `completo`. No toque, o Lenis vem ligado de início, e a Tarefa 10 mede se fica ou não. A página usa rolagem nativa no nível `estatico`.
- [ ] **Passo 4:** `npm run build`, `npm run fresh`, rodar os dois testes até passarem. Capturar com `shot.py` o menu e o fundo em 1440 e 390 px e **olhar as imagens**.
- [ ] **Passo 5:** commit `feat: sistema visual em vidro, fundo, rolagem e menu`.

### Tarefa 4: Hero com o momento "brilho do sorriso"

**Arquivos:**
- Criar: `src/sections/Hero.jsx`, `src/styles/hero.css`
- Teste: `tests-browser/test_hero.py`

**Interfaces:**
- Consome: `Botao`, `GlassSurface`, `useTier`, `contactHref('topo')`, `scrollTo` (Tarefa 3).

- [ ] **Passo 1:** `test_hero.py` (falha): `<h1>` com o slogan de `content.clinica`; o botão principal tem `href` do `contactHref('topo')`; o secundário rola até `#tratamentos` (topo do `h2` entre 0 e 140 px). No nível `completo`, o elemento `[data-brilho-hero]` recebe `data-estado="feito"` depois da entrada; no `estatico`, ele já começa assim. Nenhum texto sai da tela em 390 px.
- [ ] **Passo 2:** implementar a entrada: o título sobe em cascata por linha e, em seguida, **um único reflexo largo** atravessa o menu, os botões e o crachá de destaque, em cerca de 900 ms. Usar `transitions-dev` para durações e curvas. Do lado direito (embaixo no celular) fica uma prévia do crachá da Dra. Ana, que no nível `leve` é só CSS. O crachá refletivo de verdade fica na Tarefa 7.
- [ ] **Passo 3:** build, fresh, teste passa. Capturas da entrada em 1440 e 390 px, olhando as imagens.
- [ ] **Passo 4:** commit `feat: hero com a entrada do brilho do sorriso`.

### Tarefa 5: Tratamentos com Glass Icons

**Arquivos:**
- Criar: `src/components/reactbits/GlassIcons.jsx` e `.css` (cópia JS + CSS), `src/sections/Tratamentos.jsx`, `src/components/TratamentoCard.jsx`, `src/styles/tratamentos.css`
- Teste: `tests-browser/test_tratamentos.py`, `tests-browser/test_fallback.py` (criar aqui; a Tarefa 7 acrescenta casos)

**Interfaces:**
- Consome: `tratamentos[]`, `contactHref('tratamento', nome)`, `useTier`.
- Produz: `test_fallback.py` com a função `perde_webgl(page)`, que chama `WEBGL_lose_context` em todos os canvas.

- [ ] **Passo 1:** testes (falham): um ícone por item de `tratamentos`, com nome acessível. Clique ou Enter abre o cartão de vidro com o resumo e o botão "Agendar este tratamento", cujo `href` contém o nome. O Esc fecha e devolve o foco. Com `?tier=leve` não existe `<canvas>` na seção e os ícones aparecem (largura > 0). Depois de `perde_webgl(page)`, os ícones continuam visíveis.
- [ ] **Passo 2:** implementar. Os ícones usam a cor de `tratamentos[].cor` (paleta das restrições), `plate="tilt"` e o hover `press`. O `GlassIcons` é carregado com `next/dynamic` (sem SSR) quando a seção chega a 1 tela de distância, e o canvas é desmontado longe dela. Os ícones são SVG desenhados à mão em `src/components/icones.jsx`, em traço único.
- [ ] **Passo 3:** build, fresh, testes passam, capturas conferidas.
- [ ] **Passo 4:** commit `feat: tratamentos com ícones de vidro`.

### Tarefa 6: Antes e depois do clareamento

**Arquivos:**
- Criar: `src/sections/Clareamento.jsx`, `src/components/ComparadorSorriso.jsx`, `src/styles/clareamento.css`, `public/fotos/sorriso.webp` (+ tamanhos do `srcset`), `public/fotos/sorriso-mascara.png` (máscara dos dentes em alfa, do mesmo tamanho)
- Teste: `tests-browser/test_clareamento.py`

**Interfaces:**
- Consome: `SHADES`, `tintFor`, `DEFAULT_ANTES`, `DEFAULT_DEPOIS`, `contactHref('clareamento')`, `useBrilho`.

- [ ] **Passo 1:** escolher a foto de sorriso em close, sem o rosto inteiro (Unsplash ou Pexels), e registrar autor, link e licença em `CREDITOS.md`. Fazer a máscara dos dentes à mão (script Pillow em `scripts/` ou editor) e conferir sobrepondo as duas.
- [ ] **Passo 2:** `test_clareamento.py` (falha):
  - O divisor é `input[type=range]` com rótulo, `min=0`, `max=100` e começa em 50.
  - **Teclado:** seta direita sobe o valor; Home vai a 0; End vai a 100.
  - **Toque (390 px):** arrastar o divisor muda o valor e não altera `window.scrollX`.
  - A escala tem 8 botões com `aria-pressed`. Escolher `B1` muda a cor do tom do "depois" (estilo computado diferente de `A3`).
  - "Quero esse resultado" tem o `href` do `contactHref('clareamento')`.
  - O aviso "Simulação ilustrativa. O resultado depende da avaliação clínica." está visível.
  - Com `?tier=estatico`, tudo isso continua funcionando.
- [ ] **Passo 3:** implementar. Uma única foto entra em duas camadas recortadas por `clip-path` no valor do divisor. O tom vai só na área da máscara (`mask-image` com a cor do `tintFor` e `mix-blend-mode: multiply` para o "antes", ou `screen`/`soft-light` para clarear o "depois"). O construtor ajusta a técnica até ficar natural no Safari. A área do divisor recebe `touch-action: pan-y`. Trocar de tom dispara o `.brilho` sobre o "depois".
- [ ] **Passo 4:** build, fresh, teste passa. Capturas do comparador em 3 posições e com 2 tons, olhando se o tom parece natural.
- [ ] **Passo 5:** commit `feat: antes e depois do clareamento com escala de cor`.

### Tarefa 7: Equipe com Reflective Card

**Arquivos:**
- Criar: `src/components/reactbits/ReflectiveCard.jsx` e `.css` (cópia JS + CSS; **remover o import do Hugeicons** e usar SVG próprio, para não adicionar dependência), `src/sections/Equipe.jsx`, `src/components/CrachaCss.jsx` (versão sem WebGL), `src/styles/equipe.css`, `public/video/reflexo.mp4` (loop de luz suave, ≤ 600 KB, ≤ 6 s, sem áudio, gerado por nós com ffmpeg ou canvas), `scripts/gen-reflexo.mjs` ou `.py`
- Teste: `tests-browser/test_equipe.py`; acrescentar casos em `test_fallback.py`

**Interfaces:**
- Consome: `equipe[]`, `useTier`, `perde_webgl(page)`.

- [ ] **Passo 1:** gerar `reflexo.mp4` pelo script e conferir duração, tamanho e ausência de áudio (`ffprobe`).
- [ ] **Passo 2:** `test_equipe.py` (falha):
  - Dois crachás, Ana e Lucas, com nome, especialidade, CRO e monograma com o valor de `iniciais` (`'A'` e `'L'`). Nenhum `<img>` de rosto.
  - Nenhuma chamada a `getUserMedia`: injetar um espião em `navigator.mediaDevices.getUserMedia` antes da carga e conferir zero chamadas.
  - Com `?tier=leve` aparece o `CrachaCss`, sem `<canvas>`.
  - **Redimensionar:** em 1440 px, mudar a janela para 390 e depois de volta para 1440. O `canvas.width` do crachá acompanha a largura do cartão multiplicada pelo `devicePixelRatio`, com tolerância de 2 px.
  - **Perda de WebGL:** depois de `perde_webgl(page)`, o crachá continua com nome visível.
- [ ] **Passo 3:** implementar. `webcam={false}`, `videoSrc="/video/reflexo.mp4"`, `tint` menta e `theme="light"`. O monograma é de vidro sobre o cartão. No mouse, o crachá inclina com o cursor; no toque, uma leve inclinação acompanha a rolagem; nada se mexe no nível `estatico`. Ouvir `webglcontextlost` e trocar para o `CrachaCss`. Carregar sob demanda como na Tarefa 5.
- [ ] **Passo 4:** build, fresh, testes passam, capturas conferidas.
- [ ] **Passo 5:** commit `feat: equipe com crachás refletivos`.

### Tarefa 8: Clínica, Dúvidas, Contato, rodapé e WhatsApp flutuante

**Arquivos:**
- Criar: `src/sections/Clinica.jsx`, `src/sections/Duvidas.jsx`, `src/sections/Contato.jsx`, `src/components/Footer.jsx`, `src/components/WhatsFloat.jsx`, `src/components/MapaIlustrado.jsx` (SVG), `src/styles/secoes.css`, `public/fotos/*.webp` (4 a 6 fotos), `scripts/tratar-fotos.py` (corte, tom frio e menta igual para todas, WebP em 640/1280/1920)
- Teste: `tests-browser/test_secoes.py`

**Interfaces:**
- Consome: `diferenciais[]`, `duvidas[]`, `clinica`, `contactHref('contato' | 'flutuante')`, `useBrilho`.

- [ ] **Passo 1:** escolher as fotos (recepção, consultório, equipamento e detalhe, sem rostos identificáveis), tratar com o script e registrar os créditos.
- [ ] **Passo 2:** `test_secoes.py` (falha):
  - A galeria tem imagens com `alt` descritivo, `srcset` e nenhuma rolagem horizontal da página em 390 px.
  - O acordeão tem 5 perguntas; Enter abre, `aria-expanded` muda e só uma fica aberta por vez.
  - O contato mostra os horários e o endereço sem número.
  - O botão flutuante aparece em 390 px depois do hero e some quando `#contato` está visível.
  - O rodapé tem o aviso "Site de demonstração criado pela Alcavo" com link para `https://alcav.vercel.app/` e o link para os créditos.
- [ ] **Passo 3:** implementar com o mesmo vidro e o mesmo reflexo das seções anteriores. Cada seção define o seu `data-fundo`.
- [ ] **Passo 4:** build, fresh, teste passa, folha de contato da página inteira em 1440 e 390 px conferida.
- [ ] **Passo 5:** commit `feat: clínica, dúvidas, contato e rodapé`.

> As Tarefas 5, 7 e 8 não dependem umas das outras e podem ir para agentes em paralelo, com os arquivos de cada uma definidos acima, **sem build e sem commit** (o `dist/` é compartilhado). O agente principal integra, compila, testa e commita. A Tarefa 6 fica com o agente principal, porque depende de olhar a imagem.

### Tarefa 9: SEO, compartilhamento e segurança

**Arquivos:**
- Criar: `src/lib/csp.js`, `scripts/gen-vercel.mjs`, `scripts/gen-seo.mjs` (gera `public/robots.txt` e `public/sitemap.xml` a partir de `SITE_URL`), `scripts/gen-share.py` (captura o hero em 1200×630 para `public/share.jpg`), `public/favicon.svg`
- Modificar: `package.json` (`"prebuild": "node scripts/gen-vercel.mjs && node scripts/gen-seo.mjs"`), `pages/_document.jsx` (`og:*`, `twitter:card`, canonical, `lang="pt-BR"`), `docker/nginx.conf` (mesma CSP)
- Testes: `tests/seo.test.mjs`, `tests/vercel.test.mjs`, `tests-browser/test_csp.py`

**Interfaces:**
- Produz: `buildCsp() -> string` com `default-src 'self'`, `script-src 'self'`, `style-src 'self' 'unsafe-inline'`, `img-src 'self' data: blob:`, `media-src 'self'`, `font-src 'self'`, `connect-src 'self'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'none'`, `frame-ancestors 'none'`. Também `buildVercelConfig()`, com os cabeçalhos do Site05 e `Permissions-Policy: camera=(), microphone=(), geolocation=()`.

- [ ] **Passo 1:** testes (falham): `og:url` e `og:image` absolutos começando com `SITE_URL`; `share.jpg` com 1200×630; o sitemap contém `SITE_URL/`; o `robots.txt` aponta o sitemap e não tem `Disallow: /`; não existe `noindex`. O `vercel.json` gerado tem a CSP de `buildCsp()` e `camera=()`. O `test_csp.py` não registra violação de CSP na página inteira nos três níveis.
- [ ] **Passo 2:** implementar e gerar o `share.jpg` a partir da página compilada.
- [ ] **Passo 3:** `npm test` e `test_csp.py` passam.
- [ ] **Passo 4:** commit `feat: SEO, compartilhamento e cabeçalhos de segurança`.

### Tarefa 10: Movimento por nível, prévia no Docker e revisão final

**Arquivos:**
- Criar: `tests-browser/test_motion.py`, `CLAUDE.md`, `CONTINUIDADE.md`, `README.md` (origem e licença do React Bits, como rodar, testar e subir o Docker)
- Modificar: o que a medição e a revisão apontarem

- [ ] **Passo 1:** `test_motion.py`: com `prefers-reduced-motion: reduce` emulado, nenhuma animação CSS infinita está rodando (`document.getAnimations()` sem `iterations: Infinity`), o Lenis não é criado e a rolagem é nativa. Nos três `?tier=`, sem erros de página e sem rolagem horizontal em 390 e 1440 px.
- [ ] **Passo 2:** suíte completa: `npm test` e `python -I tests-browser/run_all.py`.
- [ ] **Passo 3:** prévia no **Docker Desktop**: `docker build -t ana-lucas . && docker run --rm -d -p 8090:8080 --name ana-lucas ana-lucas`. Rodar a suíte com `CLINICA_TEST_URL=http://127.0.0.1:8090`. Abrir a URL do contêiner no desktop e pedir ao Nicolas que abra `http://<IP-do-PC>:8090` no iPhone pela rede local. Conferir rolagem, vidro, divisor, menu, crachás e console. **Decidir Lenis ou rolagem nativa no toque** pela fluidez que o Nicolas vir no iPhone.
- [ ] **Passo 4:** revisão independente (`superpowers:requesting-code-review`) de toda a branch, com atenção ao Foco da revisão e aos tratadores de evento (resize, toque, foco, teclado e perda de WebGL). Corrigir o que for confirmado e repetir os Passos 2 e 3.
- [ ] **Passo 5:** escrever `CLAUDE.md` (regras do site e comandos), `CONTINUIDADE.md` (estado, decisões e o que ficou aberto) e `README.md`. Commit `docs: continuidade e verificação final`.
- [ ] **Passo 6:** registrar no vault (`ler-cerebro`): hub `Projetos/Site00/`, Decisões, Pendências, conversa do dia, `Mapa.md` e grupo de cor em `.obsidian/graph.json`.

## Depois deste plano (fora dele, só com pedido do Nicolas)

1. Criar o repositório privado no GitHub e o projeto na Vercel. Confirmar o `SITE_URL` e recompilar se ele mudar. Publicar e conferir o endereço público (cabeçalhos, metadados e prévia do WhatsApp).
2. No Site05, acrescentar a demo no Profissional (`demos` e `exemplos: ['confete', '<id>']`), gerar a captura com `scripts/capture-demos.py`, validar no Docker e publicar com autorização.
