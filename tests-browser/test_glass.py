"""Vidro: contraste do menu e comportamento por nível. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_glass.py"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from playwright.sync_api import sync_playwright
from helpers import ARGS, check, finish, page_at


def luminancia(rgb):
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(a, b):
    la, lb = luminancia(a), luminancia(b)
    claro, escuro = max(la, lb), min(la, lb)
    return (claro + 0.05) / (escuro + 0.05)


def cor_computada(page, seletor):
    texto = page.evaluate("(s) => getComputedStyle(document.querySelector(s)).color", seletor)
    return [float(x) for x in texto[texto.index("(") + 1 : texto.index(")")].replace("/", ",").split(",")[:3]]


def test_contraste_leve(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'leve'")
    page.evaluate("() => document.fonts.ready.then(() => true)")
    texto = cor_computada(page, ".menu-marca")
    # texto e botões escondidos: a captura mostra só a cor efetiva do vidro (fundo computado + manchas de trás)
    page.add_style_tag(content=".menu-barra, .menu-barra * { color: transparent !important; text-shadow: none !important; }"
                       " .menu-acoes { visibility: hidden !important; }")
    bg_computado = page.evaluate("() => getComputedStyle(document.querySelector('.menu-barra .vidro')).backgroundColor")
    check("vidro tem fundo translúcido computado", "rgba" in bg_computado or "color(" in bg_computado, bg_computado)
    caixa = page.locator(".menu-barra").bounding_box()
    png = page.screenshot(clip={"x": caixa["x"] + 8, "y": caixa["y"] + 6, "width": caixa["width"] - 16, "height": caixa["height"] - 12})
    img = Image.open(io.BytesIO(png)).convert("RGB")
    pixels = sorted(img.getdata(), key=luminancia)
    # pior caso: a parte mais escura do vidro por trás do texto (percentil 5)
    vidro = pixels[len(pixels) // 20]
    c = contraste(texto, vidro)
    check(f"contraste marca x vidro >= 4,5 (={c:.2f})", c >= 4.5)
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_niveis(browser):
    context, page, errors = page_at(browser, 1440, "?tier=estatico")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'estatico'")
    check("estático: sem reflexo ativo no menu", page.locator("header.brilho-ativo, header .brilho-ativo").count() == 0)
    check("estático: sem canvas WebGL", page.locator("canvas").count() == 0)
    context.close()
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'")
    page.wait_for_function("() => document.querySelector('.menu .brilho-ativo, .menu.brilho-ativo') !== null")
    check("completo: reflexo ativo no menu ao entrar", True)
    check("completo: GlassSurface no menu", page.locator(".menu .glass-surface").count() >= 1)
    context.close()


def test_botao(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    botao = page.locator("header a.botao").first
    botao.hover()
    page.wait_for_function(
        "() => getComputedStyle(document.querySelector('header a.botao')).transform !== 'none'"
    )
    check("botão eleva no hover", True)
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_contraste_leve(browser)
        test_niveis(browser)
        test_botao(browser)
        browser.close()
    finish()
