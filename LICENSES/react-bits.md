# React Bits

- Origem: https://github.com/DavidHDev/react-bits (autor: David Haz)
- Licença: MIT + Commons Clause (texto completo em `react-bits-LICENSE.md`, copiado do repositório)
- Usado em: `src/components/reactbits/GlassSurface.jsx` e `GlassSurface.css` (variante JS + CSS)
- Usado também em: `src/components/reactbits/GlassIcons.jsx` e `GlassIcons.css` (variante JS + CSS)
- Usado também em: `src/components/reactbits/ReflectiveCard.jsx` e `ReflectiveCard.css` (variante JS + CSS), copiado de
  `src/content/Components/ReflectiveCard` do repositório acima e **modificado** (a cópia deste projeto não é idêntica à original).
  Alterações:
  - ramo de webcam removido (`getUserMedia`, `<video>` da câmera e a prop `onWebcamError`); a prop `webcam` é aceita e ignorada,
    então o componente não acessa a câmera;
  - Hugeicons trocado por SVG inline (nenhuma dependência nova);
  - `import` do CSS movido para `pages/_app.jsx`;
  - o contexto WebGL é liberado (`WEBGL_lose_context`) ao desmontar, só se existir, e o `<video>` auxiliar é liberado
    (`removeAttribute('src')` + `load()`).

A Commons Clause permite usar o componente dentro de um site ou produto, inclusive comercial. Não permite vender,
sublicenciar nem redistribuir os componentes em si, sozinhos, em pacote ou como versão portada.
Este projeto usa o componente como parte do site da clínica, sem redistribuí-lo.
