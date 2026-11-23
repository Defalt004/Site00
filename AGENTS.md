# Site00: Ana & Lucas Odontologia

Responda em português do Brasil. Site de uma clínica odontológica (demonstração da Alcavo). Antes de mexer, leia [CONTINUIDADE.md](CONTINUIDADE.md). Spec e plano em `docs/superpowers/`.

## Stack

- Next.js 16 (Pages Router, JavaScript, exportação estática em `dist/`), React 19, Lenis 1.3.27. Sem GSAP.
- Node 22 (campo `engines`). Com outra versão o build ou o `npm run fresh` podem falhar; confira com `node -v`.
- Componentes do React Bits (GlassSurface, GlassIcons, ReflectiveCard) em `src/components/reactbits/`, licença em `LICENSES/`.
- Telefone do WhatsApp só em `src/config/site.js` (`WHATSAPP_NUMBER`, número da Alcavo para a demonstração). Links sempre por `src/lib/whatsapp.js`.

## Comandos

- `npm run fresh`: recompila e reinicia o servidor em `http://127.0.0.1:4190`. Rode depois de **cada** build; um servidor antigo serve arquivos antigos e o erro parece do código.
- `npm test`: testes de lógica (`tests/`, Node test runner).
- `python -P tests-browser/run_all.py`: suíte de navegador (Playwright). Use `-P`, não `-I` (o Playwright está no site do usuário). Um arquivo: `python -P tests-browser/test_X.py`.
- `CLINICA_TEST_URL=http://127.0.0.1:8090 python -P tests-browser/run_all.py`: a mesma suíte contra o contêiner Docker.
- Docker (porta 8090): `docker build -t ana-lucas .` e `docker run --rm -d -p 8090:8080 --name ana-lucas ana-lucas`. Mexa só no contêiner `ana-lucas`.

## Regras

- **Não há câmera.** Nada de `getUserMedia`; o crachá é CSS/vídeo pré-gerado. A CSP e o `Permissions-Policy` bloqueiam câmera.
- **Níveis de movimento** (`src/lib/tier.js`, `useTier.js`): `completo`, `leve`, `estatico`, detectados por aparelho e forçáveis com `?tier=completo|leve|estatico` (use nos testes). Sempre há versão estática e `prefers-reduced-motion`.
- **Rolagem:** nunca `window.scrollTo` solto; use `scrollTo` de `src/lib/motion.js`, porque o Lenis guarda a posição própria. O Lenis só roda no nível completo e sem movimento reduzido. **No toque a rolagem é nativa** (`LENIS_NO_TOQUE = false`, decisão: a rolagem nativa do iOS já é fluida; o teste do Nicolas no iPhone pode reverter). Diálogos que travam a página usam `lockScroll()` do mesmo arquivo.
- **Plano de assinatura não limita o design** (decisão do Nicolas). Fotos têm créditos em `public/fotos/CREDITOS.md`; atualize ao trocar foto.
- `SITE_URL` em `src/config/site.js` é provisório; o `prebuild` gera `vercel.json`, `robots.txt`, `sitemap.xml` a partir dele. Os cabeçalhos (CSP em `src/lib/csp.js`) devem ser idênticos no `vercel.json`, em `docker/nginx.conf` e em `scripts/serve.mjs`.
- Publicar (GitHub e Vercel) só quando o Nicolas pedir. Não há remoto. Antes de publicar, rodar o Docker (regra global).

## Convenções de teste

- Playwright em Python, scripts simples com `check()` de `helpers.py`; `page_at(browser, largura, "?tier=...")`.
- Esperar **condições** (`wait_for_function(() => ...)`, com função, nunca string por causa da CSP), nunca tempos fixos.
- Esta máquina não tem GPU no headless: o WebGL roda por software e é lento. Use `timeout=LONGO` só nas esperas com WebGL e mantenha poucas rodadas de GL.
- Testar em 390 px com toque e 1440 px. Fechar contextos e navegador.
- Escrever arquivos com a ferramenta de escrita quando houver aspas e crases; avisos de LF/CRLF são normais.
- Parar de perseguir bug raro depois de duas ou três tentativas: registrar no CONTINUIDADE.md.
