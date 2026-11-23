"""Trata as fotos da galeria da clínica: recorte 3:2, o MESMO tom frio com toque de menta em todas e WebP em 640/1280/1920.
Uso: python -P scripts/tratar-fotos.py <pasta_dos_originais>
Os originais (Pexels e Unsplash, ver public/fotos/CREDITOS.md) ficam fora do git."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

SAIDA = Path(__file__).resolve().parent.parent / "public" / "fotos"
LARGURAS = (640, 1280, 1920)
# nome de saída: (arquivo original, centro horizontal do recorte 0..1, centro vertical 0..1)
FOTOS = {
    "clinica-recepcao": ("rx8459996.jpg", 0.5, 0.5),
    "clinica-consultorio": ("px5355920.jpg", 0.5, 0.5),
    "clinica-sala-azul": ("un1.jpg", 0.5, 0.5),
    "clinica-equipamento": ("px6809639.jpg", 0.5, 0.5),
    "clinica-instrumentos": ("px6812463.jpg", 0.5, 0.5),
    "clinica-cadeira": ("px6812479.jpg", 0.5, 0.5),
}


def recorte(img, cx, cy, proporcao=3 / 2):
    w, h = img.size
    if w / h > proporcao:
        nw, nh = round(h * proporcao), h
    else:
        nw, nh = w, round(w / proporcao)
    x = min(max(round(cx * w - nw / 2), 0), w - nw)
    y = min(max(round(cy * h - nh / 2), 0), h - nh)
    return img.crop((x, y, x + nw, y + nh))


def tom(img):
    """Mesmo tratamento em todas: níveis automáticos, equilíbrio de cor parcial, deslocamento frio + menta e gama clara."""
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lo, hi = np.percentile(lum, 0.5), np.percentile(lum, 99.5)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)
    medias = a.reshape(-1, 3).mean(0)
    ganho = (medias.mean() / medias) ** 0.5          # puxa 50% da dominante de cor de volta ao neutro
    a = np.clip(a * ganho, 0, 1)
    a = a * np.array([0.975, 1.005, 1.03], dtype=np.float32) + np.array([-0.004, 0.012, 0.008], dtype=np.float32)
    a = np.clip(a, 0, 1) ** 0.9
    cinza = (a @ np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None]
    a = cinza + (a - cinza) * 0.9                    # dessatura um pouco: tudo parece da mesma clínica
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    pasta = Path(sys.argv[1])
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, (arquivo, cx, cy) in FOTOS.items():
        img = tom(recorte(Image.open(pasta / arquivo).convert("RGB"), cx, cy))
        for w in LARGURAS:
            h = round(w * 2 / 3)
            img.resize((w, h), Image.LANCZOS).save(SAIDA / f"{nome}-{w}.webp", "WEBP", quality=80, method=6)
        print(nome, "ok")


if __name__ == "__main__":
    main()
