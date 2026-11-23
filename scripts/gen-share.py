"""Gera public/share.jpg (1200x630) a partir do hero da página compilada.
Requer o site no ar em http://127.0.0.1:4190 (npm run fresh). Captura a 2x e reduz com Lanczos, para ficar nítido.
Rodar: python -P scripts/gen-share.py"""
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

raiz = Path(__file__).resolve().parent.parent
saida = raiz / "public" / "share.jpg"
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]

with sync_playwright() as p:
    browser = p.chromium.launch(args=ARGS)
    context = browser.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=2, reduced_motion="no-preference")
    page = context.new_page()
    page.goto("http://127.0.0.1:4190/?tier=leve", wait_until="load")
    page.evaluate("() => document.fonts.ready.then(() => true)")
    # espera a entrada do hero terminar (data-estado vira 'feito') e esconde só o botão flutuante
    page.wait_for_function("() => document.querySelector('.hero')?.dataset.estado === 'feito'", timeout=30000)
    page.add_style_tag(content=".whats-flutuante { display: none !important; }")
    png = page.screenshot(type="png")
    browser.close()

imagem = Image.open(io.BytesIO(png)).convert("RGB").resize((1200, 630), Image.LANCZOS)
assert imagem.size == (1200, 630), imagem.size
imagem.save(saida, "JPEG", quality=90, optimize=True, subsampling=0)
print(f"{saida} {saida.stat().st_size} bytes")
