"""Vidro: contraste do menu e comportamento por nível. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_glass.py"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from playwright.sync_api import sync_playwright
from helpers import ARGS, LONGO, check, finish, page_at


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


# Textos sobre vidro: (rótulo, seletor do elemento que contém o texto)
SUPERFICIES = [
    ("Clareamento: título do painel", ".clar-titulo"),
    ("Clareamento: resumo", ".clar-resumo"),
    ("Clareamento: aviso", ".clar-aviso"),
    ("Clareamento: nome do tom", ".clar-nome"),
    ("Dúvidas: pergunta fechada", ".du-botao > span:first-child"),
    ("Diferenciais: item", ".cl-dif-lista li"),
    ("Diferenciais: destaque", ".cl-dif-lista strong"),
    ("Contato: título do cartão", ".co-cartao h3"),
    ("Contato: horário", ".contato-horarios li"),
    ("Contato: endereço", ".co-endereco"),
    ("Contato: e-mail", ".co-email"),
]

TEXTO_E_OPACIDADE = """(s) => {
  const el = document.querySelector(s);
  let op = 1;
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) op *= parseFloat(getComputedStyle(n).opacity);
  return [getComputedStyle(el).color, op];
}"""


def parse_cor(texto):
    nums = [float(x) for x in texto[texto.index("(") + 1 : texto.index(")")].replace("/", ",").replace(" ", ",").split(",") if x]
    return nums[:3], (nums[3] if len(nums) > 3 else 1.0)


def contraste_do_elemento(page, seletor):
    """Pior caso (percentil 5 mais escuro) do fundo atrás do elemento contra a cor efetiva do texto."""
    # no centro da tela, longe do menu fixo (no celular ele fica embaixo e cobriria o texto)
    page.locator(seletor).first.evaluate("e => e.scrollIntoView({ block: 'center' })")
    # espera a opacidade (entrada por rolagem) assentar: igual em dois quadros seguidos e maior que 0
    page.evaluate("() => { window.__op = null; }")
    page.wait_for_function(
        """(s) => { const el = document.querySelector(s); let op = 1;
          for (let n = el; n && n.nodeType === 1; n = n.parentElement) op *= parseFloat(getComputedStyle(n).opacity);
          const ok = op > 0 && window.__op === op; window.__op = op; return ok; }""", arg=seletor)
    cor_txt, opac = page.evaluate(TEXTO_E_OPACIDADE, seletor)
    rgb, alfa = parse_cor(cor_txt)
    tag = page.add_style_tag(content="* , *::before, *::after { color: transparent !important; text-shadow: none !important; }")
    png = page.locator(seletor).first.screenshot()
    tag.evaluate("e => e.remove()")
    img = Image.open(io.BytesIO(png)).convert("RGB")
    pixels = sorted(img.getdata(), key=luminancia)
    fundo = pixels[len(pixels) // 20]
    a = alfa * opac
    efetivo = [a * rgb[i] + (1 - a) * fundo[i] for i in range(3)]
    return contraste(efetivo, fundo)


def mede_superficies(browser, largura, query, rotulo, **opcoes):
    context, page, errors = page_at(browser, largura, query, **opcoes)
    tier = query.split("tier=")[1].split("&")[0]
    page.wait_for_function("(t) => document.documentElement.dataset.tier === t", arg=tier, timeout=LONGO)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    for nome, seletor in SUPERFICIES:
        c = contraste_do_elemento(page, seletor)
        check(f"{rotulo}: {nome} >= 4,5 (={c:.2f})", c >= 4.5)
    # lista do menu: no celular só aparece com o menu aberto
    if largura < 860:
        page.locator(".menu-toggle").click()
        page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true'")
        page.wait_for_function("() => getComputedStyle(document.querySelector('.menu-links')).visibility === 'visible' && getComputedStyle(document.querySelector('.menu-links')).opacity === '1'")
    n = page.locator(".menu-links a").count()
    piores = min(contraste_do_elemento(page, f".menu-links li:nth-child({i + 1}) a") for i in range(n))
    check(f"{rotulo}: links do menu{' aberto' if largura < 860 else ''} >= 4,5 (pior={piores:.2f})", piores >= 4.5)
    check(f"{rotulo}: sem pageerror", not errors, str(errors))
    context.close()


def test_contraste_superficies(browser):
    for largura in (390, 1440):
        mede_superficies(browser, largura, "?tier=leve", f"leve {largura}px")


IOS_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"


def test_contraste_ios(browser):
    # Chromium com a identidade do Safari do iPhone: o GlassSurface cai no fallback (sem filtro SVG).
    mede_superficies(browser, 390, "?tier=completo", "completo com UA de iOS 390px", user_agent=IOS_UA)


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
        test_contraste_superficies(browser)
        test_contraste_ios(browser)
        test_niveis(browser)
        test_botao(browser)
        browser.close()
    finish()
