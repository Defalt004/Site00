<div align="center">

# Ana & Lucas Odontologia

**Site de uma clínica odontológica em que um reflexo de "dente limpo" percorre a página, com vidro em movimento e um comparador de antes e depois do clareamento.**

[![Ver o site](https://img.shields.io/badge/ver_o_site-dentista--pied.vercel.app-2BB3A3?style=for-the-badge)](https://dentista-pied.vercel.app)

![Next.js](https://img.shields.io/badge/Next.js_16-000?logo=nextdotjs&logoColor=fff)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Lenis](https://img.shields.io/badge/Lenis-smooth_scroll-111)
![React Bits](https://img.shields.io/badge/React_Bits-componentes-5227FF)
![Docker](https://img.shields.io/badge/Docker-nginx-2496ED?logo=docker&logoColor=fff)
![Testes](https://img.shields.io/badge/testes-Node_+_Playwright-2EAD33?logo=playwright&logoColor=fff)

<img src="public/share.jpg" alt="Capa do site Ana & Lucas Odontologia em tons de menta" width="820">

</div>

## O que é

Site de demonstração de uma clínica odontológica, feito como peça de portfólio da Alcavo (sites para negócios locais). A clínica e os profissionais são fictícios.

**Conceito de animação: "o brilho do sorriso".** Na entrada, o título aparece e um reflexo largo atravessa o menu, os botões e o crachá de uma vez, como o brilho de um dente limpo. O fundo menta se move devagar sob painéis de vidro.

## Seções e funcionalidades

- **Topo** com o reflexo de entrada e o primeiro crachá refletivo, que inclina acompanhando o cursor.
- **Tratamentos** em cartões que abrem com os detalhes de cada um.
- **Clareamento:** comparador de antes e depois com divisor que se arrasta com mouse, toque ou teclado.
- **Equipe**, **a clínica** e **dúvidas frequentes**.
- **Contato** com mapa ilustrado e agendamento pelo WhatsApp, com mensagem pronta.
- **Três níveis de movimento** (completo, leve e estático), escolhidos pelo aparelho e por `prefers-reduced-motion`. Para forçar: `?tier=completo`, `?tier=leve` ou `?tier=estatico`.

## Como rodar

Requer Node 22.

```bash
npm ci
npm run fresh      # compila e serve em http://127.0.0.1:4190 (Windows/PowerShell)
```

Sem PowerShell: `npm run build` e depois `npm start` (usa `CLINICA_HOST` e `CLINICA_PORT`). O resultado fica em `dist/`.

### Com Docker

```bash
docker build -t ana-lucas .
docker run --rm -d -p 8090:8080 --name ana-lucas ana-lucas
```

Abra `http://127.0.0.1:8090`. A imagem compila o site e o serve com nginx (`docker/nginx.conf`), com os mesmos cabeçalhos de segurança do `vercel.json`.

## Como abrir no Windows

Dê dois cliques em `Abrir Ana e Lucas.cmd`. O arquivo faz tudo sozinho:

1. confere se o Node.js 22 está instalado;
2. instala as dependências (`npm ci`) se a pasta `node_modules` não existir;
3. compila o site (`npm run build`) se a pasta `dist/` não existir;
4. sobe o servidor (`npm start`) e abre o navegador em `http://127.0.0.1:4190`.

Se a prévia já estiver rodando, ele só abre o navegador. Para recompilar depois de mudar o código, apague a pasta `dist/` ou rode `npm run build`. Se algo falhar, a janela mostra a mensagem em português e espera uma tecla antes de fechar.

## Como encerrar

Feche a janela do prompt que o `Abrir Ana e Lucas.cmd` abriu, ou clique nela e pressione `Ctrl+C`. O servidor para e a porta 4190 fica livre. Fechar só a aba do navegador não encerra o servidor.

## CI

O workflow `.github/workflows/ci.yml` roda no GitHub Actions a cada push na `main` e em todo pull request: `npm ci`, `npm run build` e `npm test`, com Node 22 e cache do npm. O build vem antes dos testes porque parte deles confere os arquivos gerados pelo prebuild e o `dist/`. As ações estão fixadas por SHA de commit, o workflow só tem permissão de leitura (`contents: read`) e não usa segredos nem faz deploy. Os testes de navegador (Playwright) não rodam no CI; rode-os localmente.

## Testes

```bash
npm test                                  # lógica pura (node:test)
python -P tests-browser/run_all.py        # navegador (Playwright para Python, servidor na 4190)
```

Os testes de navegador cobrem 1440 px, 390 px com toque e movimento reduzido. Para rodar contra o contêiner: `CLINICA_TEST_URL=http://127.0.0.1:8090`.

## Estrutura

```
src/sections/    seções da página (Hero, Tratamentos, Clareamento, Equipe, Clinica, Duvidas, Contato)
src/components/  comparador, crachá, mapa ilustrado, fundo e os componentes do React Bits (reactbits/)
src/lib/         nível de movimento, brilho, inclinação, CSP e links do WhatsApp
src/config/      dados da clínica (nome, WhatsApp, endereço)
src/styles/      tokens e estilos por seção
docker/          configuração do nginx
docs/            documento de design e plano de implementação
```

## Créditos

- **React Bits** (David Haz): GlassSurface, GlassIcons e ReflectiveCard em `src/components/reactbits/`, sob licença MIT + Commons Clause. Texto em `LICENSES/react-bits-LICENSE.md`.
- **Fotografias:** origem, autor e licença de cada uma em `public/fotos/CREDITOS.md`.
- Fontes Fraunces e Manrope, SIL Open Font License.

## Licença

O código está sob a [licença MIT](LICENSE). Componentes do React Bits, fotos e fontes mantêm as licenças próprias indicadas acima.
