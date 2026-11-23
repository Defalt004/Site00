# Continuidade: Ana & Lucas Odontologia (Site00)

## Estado (23/11/2026)

- Construído e revisado **localmente**, na `main`. **Não publicado e sem remoto** (nem GitHub nem Vercel).
- Tarefas 1 a 10 do plano feitas; revisão independente da branch inteira e notas do vault a cargo do controlador.
- Verificado: `npm test` (35), suíte de navegador completa na 4190 e no Docker (8090). Detalhes no relatório `.superpowers/sdd/2026-11-22-clinica-odontologica/task-10-report.md`.
- Corrigido na Tarefa 10: o halo do mapa pulsava para sempre com `prefers-reduced-motion` (especificidade em `secoes.css`); agora coberto por `tests-browser/test_motion.py`.

## Decisões

- **Nome:** Ana & Lucas Odontologia (clínica de demonstração).
- **Direção A** do spec (conceito "brilho do sorriso") escolhida pelo Nicolas.
- **O plano de assinatura não limita o design:** o que o Nicolas pediu prevalece sobre restrições da Taste Skill (vidro, WebGL e cena em site que não é de tecnologia).
- **Monograma** no lugar de logotipo; **sem câmera** (nada de `getUserMedia`).
- **WhatsApp:** número da Alcavo (`5531993326939`) para a demonstração; trocar em `src/config/site.js` quando houver cliente real.
- **`SITE_URL` provisório** (`https://ana-lucas-odontologia.vercel.app`): confirmar depois do primeiro deploy e recompilar se mudar (og:url, canonical, sitemap, robots).
- Sem `noindex`: o site é demonstração, mas a decisão de indexar ou não é do Nicolas ao publicar.

## O que falta

1. **Teste no iPhone** pelo contêiner (`http://<IP-do-PC>:8090`): rolagem, vidro, divisor do comparador, menu, crachás, console.
2. **Lenis ou rolagem nativa no toque:** decidir pela fluidez vista no iPhone mudando `LENIS_NO_TOQUE` em `src/lib/motion.js` (hoje `true`).
3. **Desempenho com GPU real:** o headless daqui roda WebGL por software; medir fps no iPhone e num PC com GPU (GlassSurface em 390 px, ReflectiveCard).
4. **Publicar** (repositório privado no GitHub, projeto na Vercel, conferir cabeçalhos, metadados e prévia do WhatsApp no endereço público) **só quando o Nicolas pedir**. Antes, rodar o Docker de novo.
5. **Site05:** acrescentar a demo no Profissional (`demos` e `exemplos: ['confete', '<id>']`), gerar a captura com `scripts/capture-demos.py`, validar no Docker e publicar com autorização.

## Flakes conhecidos

- `test_nav.py`, espera do `.menu-toggle`: `TimeoutError` intermitente de 30 s com WebGL por software. Rodar o arquivo sozinho de novo costuma passar.
- `test_nav.py`, "painel abre acima da pílula" (728 contra 724): já foi tratado no polimento; se voltar, é arredondamento de layout.

## Minors adiados (do ledger `.superpowers/sdd/.../progress.md`)

- Tarefa 4: `scroll-margin-top: 0` sem efeito prático; regras `.cracha` duplicadas em `hero.css`.
- Tarefa 9: `og:url`/`canonical` testados só com `startsWith` (usar igualdade com `SITE_URL + '/'`); testes que dependem de `dist/` passam em silêncio sem build prévio; fontes imutáveis com nome estável (cache longo sem hash no nome).
- Tarefas 5 a 8: os minors foram tratados no lote de polimento (commits `5094538` e `d10e215`). Restam apenas os de baixo valor listados no ledger (`test_nav` sem `getAnimations() === 0`).

## Referências

`CLAUDE.md` (regras e comandos), `README.md`, spec e plano em `docs/superpowers/`, créditos das fotos em `public/fotos/CREDITOS.md`.
