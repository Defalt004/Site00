"""Gera public/fotos/sorriso*.webp e sorriso-mascara.png a partir da foto original.
Uso: python -P scripts/foto-sorriso.py <original.jpg> [pasta_overlay]
Como reproduzir: baixe a foto de https://unsplash.com/photos/X7smMpe1CDE com 2400 px de largura
(a página tem verificação anti-robô; baixe pelo botão ou pela CDN images.unsplash.com com ?w=2400) e rode o comando acima.
A máscara = polígono feito à mão em volta dos dentes (coordenadas da foto original, escala 1200 px de
largura) cruzado com um limiar de cor (dentes: pouco vermelhos; gengiva e lábio: vermelhos) e suavizado.
Original (Unsplash, Ozkan Guner) fica fora do git."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "public" / "fotos"
CORTE = (0, 80, 2400, 1680)  # recorte 3:2 na foto de 2400x1744 (esquerda, topo, direita, base)
POLIGONO = [  # escala de 1200 px de largura (metade da original)
    (210, 362), (250, 342), (330, 350), (380, 352), (450, 350), (560, 342), (620, 346), (740, 340),
    (820, 340), (900, 342), (960, 350), (1000, 372), (1006, 420), (972, 456), (935, 482), (932, 502),
    (880, 522), (800, 542), (700, 548), (600, 548), (500, 542), (420, 527), (350, 507), (300, 477),
    (250, 452), (215, 422),
]
LIMITE_VERMELHO = 38    # r - g acima disso = gengiva/lábio
LIMITE_LUZ = 95         # luminância mínima (esconde o fundo escuro da boca)


def tom(img):
    """Leve deslocamento frio e um toque de menta, sem perder o aspecto de foto."""
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    a[..., 0] *= 0.975
    a[..., 1] *= 1.005
    a[..., 2] *= 1.03
    a += np.array([-1.0, 3.0, 2.0])
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # a foto original é escura: levanta os meios-tons (gama) para combinar com o site claro
    b = (np.asarray(out, dtype=np.float32) / 255.0) ** 0.82
    return Image.fromarray(np.clip(b * 255, 0, 255).astype(np.uint8))


def mascara(img):
    w, h = img.size
    esc = 2.0
    poly = Image.new("L", (w, h), 0)
    pts = [(x * esc - CORTE[0], y * esc - CORTE[1]) for x, y in POLIGONO]
    ImageDraw.Draw(poly).polygon(pts, fill=255)
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    cor = ((a[..., 0] - a[..., 1]) < LIMITE_VERMELHO) & (lum > LIMITE_LUZ)
    m = Image.fromarray((cor * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MedianFilter(9))
    m = m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))   # abre: tira ruído
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # fecha: tapa furos de brilho
    m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(poly)))
    # tira manchas pequenas (restos de gengiva): abre forte e reconstrói só o que sobrou, com a borda original
    grande = m.filter(ImageFilter.MinFilter(21)).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MaxFilter(13))
    m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(grande)))
    return m.filter(ImageFilter.GaussianBlur(2.2))


def main():
    orig = Image.open(sys.argv[1]).convert("RGB").crop(CORTE)
    graded = tom(orig)
    SAIDA.mkdir(parents=True, exist_ok=True)
    graded.save(SAIDA / "sorriso.webp", quality=82, method=6)
    for largura in (640, 1280, 1920):
        h = round(graded.height * largura / graded.width)
        graded.resize((largura, h), Image.LANCZOS).save(SAIDA / f"sorriso-{largura}.webp", quality=80, method=6)
    m = mascara(orig)
    rgba = Image.new("RGBA", orig.size, (255, 255, 255, 0))
    rgba.putalpha(m)
    rgba.save(SAIDA / "sorriso-mascara.png", optimize=True)
    if len(sys.argv) > 2:
        pasta = Path(sys.argv[2])
        base = graded.convert("RGBA")
        verde = Image.new("RGBA", orig.size, (0, 255, 80, 255))
        verde.putalpha(m.point(lambda v: int(v * 0.6)))
        over = Image.alpha_composite(base, verde).convert("RGB")
        over.resize((1200, 800)).save(pasta / "overlay.png")
        over.crop((350, 600, 2100, 1250)).save(pasta / "overlay-zoom.png")
    print("ok", orig.size)


if __name__ == "__main__":
    main()
