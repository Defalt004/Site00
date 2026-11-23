# Ana & Lucas Odontologia

Site de uma clínica odontológica (demonstração da Alcavo): Next.js 16 com exportação estática, fundo e vidro com movimento por nível de aparelho, agendamento por WhatsApp.

## Rodar

Requer Node 22.

```
npm ci
npm run fresh      # compila e serve em http://127.0.0.1:4190 (Windows/PowerShell)
```

Sem PowerShell: `npm run build` e depois `npm start` (usa `CLINICA_HOST` e `CLINICA_PORT`). O resultado fica em `dist/`.

Para forçar um nível de movimento, acrescente `?tier=completo`, `?tier=leve` ou `?tier=estatico` à URL.

## Testar

```
npm test                                  # lógica pura (Node test runner)
python -P tests-browser/run_all.py        # navegador (Playwright para Python, servidor na 4190)
```

## Docker

```
docker build -t ana-lucas .
docker run --rm -d -p 8090:8080 --name ana-lucas ana-lucas
```

Abra `http://127.0.0.1:8090` (ou o IP do PC na rede local, no celular). A imagem compila o site e o serve com nginx (`docker/nginx.conf`, mesmos cabeçalhos do `vercel.json`). A suíte de navegador roda contra ele com `CLINICA_TEST_URL=http://127.0.0.1:8090`.

## Créditos e licenças

- **React Bits** (David Haz), https://github.com/DavidHDev/react-bits: GlassSurface, GlassIcons e ReflectiveCard em `src/components/reactbits/`. Licença MIT + Commons Clause: pode ser usado dentro de um site ou produto, inclusive comercial, mas não vendido, sublicenciado nem redistribuído como componente. Texto em `LICENSES/react-bits-LICENSE.md`, notas em `LICENSES/react-bits.md`.
- **Fotografias:** origem, autor e licença de cada uma em `public/fotos/CREDITOS.md`.
- Fontes Fraunces e Manrope em `public/fonts/`.

Mais contexto: `AGENTS.md` (regras) e `CONTINUIDADE.md` (estado e pendências).
