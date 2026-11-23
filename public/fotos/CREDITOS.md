# Créditos das fotos

## sorriso.webp (comparador de clareamento)

- Autor: Ozkan Guner (@dentistozkanguner), dentista na Turquia
- Fonte: https://unsplash.com/photos/X7smMpe1CDE (publicada em 14/09/2022)
- Licença: Unsplash License (uso gratuito, inclusive comercial, sem exigir atribuição; creditamos por cortesia)
- Tratamento: recorte 3:2, leve deslocamento frio com toque de menta e clareamento da luz por gama (0,82), que é uma edição visível (`scripts/foto-sorriso.py`). A máscara dos dentes (`sorriso-mascara.png`) é gerada pelo mesmo script.
- Como reproduzir: baixe a foto da fonte acima com 2400 px de largura e rode `python -P scripts/foto-sorriso.py <original>`.
- Observação: demonstração. Num cliente real, a foto de antes e depois precisa de autorização do paciente e seguir as regras do CFO.

## Galeria "A clínica" (clinica-*.webp)

Fotos reais de banco gratuito, sem rostos, tratadas com o mesmo tom frio e toque de menta por `scripts/tratar-fotos.py` (recorte 3:2, níveis automáticos, equilíbrio de cor parcial, gama clara; WebP em 640, 1280 e 1920 px). Nenhuma imagem gerada por IA. A clínica do site é fictícia: as fotos são ilustrativas e não mostram a clínica real de ninguém.

| Arquivo | Autor | Fonte | Licença | Tamanho baixado |
|---|---|---|---|---|
| clinica-recepcao | Cristian Rojas | https://www.pexels.com/photo/waiting-room-in-a-hospital-8459996/ | Pexels License | 2400x1600 |
| clinica-consultorio | Tima Miroshnichenko | https://www.pexels.com/photo/a-clinic-with-dental-equipment-5355920/ | Pexels License | 2400x1600 |
| clinica-sala-azul | Ozkan Guner (@dentistozkanguner) | https://unsplash.com/photos/a-dentist-chair-in-a-room-with-a-painting-on-the-wall-aFqSRokmw2E (arquivo images.unsplash.com/photo-1643660526741-094639fbe53a) | Unsplash License | 2400x1600 |
| clinica-equipamento | Pavel Danilyuk | https://www.pexels.com/photo/screen-and-dental-instruments-in-doctors-office-6809639/ | Pexels License | 2400x1602 |
| clinica-instrumentos | Pavel Danilyuk | https://www.pexels.com/photo/equipment-at-a-dentists-office-6812463/ | Pexels License | 2400x1602 |
| clinica-cadeira | Pavel Danilyuk | https://www.pexels.com/photo/photo-of-a-dental-chair-6812479/ | Pexels License | 2400x1602 |

Licenças: Pexels License e Unsplash License permitem uso gratuito, inclusive comercial, sem exigir atribuição; creditamos por cortesia. Os originais ficam fora do git (a pasta `.superpowers/` é ignorada). As dimensões acima são as da versão baixada (largura 2400 px), não as do arquivo máximo do autor.

Como reproduzir: baixe cada original em `https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&cs=tinysrgb&w=2400` (ids 8459996, 5355920, 6809639, 6812463, 6812479) e `https://images.unsplash.com/photo-1643660526741-094639fbe53a?w=2400&q=85`, salve como `rx8459996.jpg`, `px5355920.jpg`, `px6809639.jpg`, `px6812463.jpg`, `px6812479.jpg` e `un1.jpg` numa pasta e rode `python -P scripts/tratar-fotos.py <pasta>`. (O site da Unsplash tem verificação anti-robô nas páginas; o arquivo da CDN `images.unsplash.com` baixa direto.)
