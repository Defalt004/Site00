"""Antes e depois do clareamento. Requer `npm run fresh`. Rodar: python -P tests-browser/test_clareamento.py"""
import os
import re
import sys
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, check, finish, page_at
from test_nav import assentou

RANGE = "#clareamento input[type=range]"
ESCALA = "#clareamento [aria-pressed]"
TOM_DEPOIS = "#clareamento .comp-camada--depois .comp-tom"
MENSAGEM = "Olá! Vi a simulação de clareamento no site e quero agendar uma avaliação."
AVISO = "Simulação ilustrativa. O resultado depende da avaliação clínica."
NUMERO = re.search(r"WHATSAPP_NUMBER = '(\d+)'", open(os.path.join(os.path.dirname(__file__), "..", "src", "config", "site.js"), encoding="utf-8").read()).group(1)


def abre(browser, largura, query):
    context, page, errors = page_at(browser, largura, query)
    page.wait_for_function("() => document.querySelectorAll('#clareamento input[type=range]').length === 1")
    page.locator("#clareamento .comp-quadro").scroll_into_view_if_needed()
    return context, page, errors


def valor(page):
    return int(page.locator(RANGE).input_value())


def cor_depois(page):
    return page.evaluate("(s) => getComputedStyle(document.querySelector(s)).backgroundColor", TOM_DEPOIS)


def clica_tom(page, tom):
    page.locator(f"{ESCALA}[data-tom='{tom}']").click()
    page.wait_for_function("(t) => document.querySelector(`#clareamento [data-tom='${t}']`).getAttribute('aria-pressed') === 'true'", arg=tom)


def test_divisor_e_teclado(browser):
    for tier in ("leve", "estatico"):
        context, page, errors = abre(browser, 1440, f"?tier={tier}")
        r = page.locator(RANGE)
        attrs = r.evaluate("e => ({min: e.min, max: e.max, id: e.id})")
        check(f"{tier}: divisor min=0 max=100", attrs["min"] == "0" and attrs["max"] == "100", str(attrs))
        check(f"{tier}: divisor começa em 50", valor(page) == 50)
        rotulo = page.locator(f"label[for='{attrs['id']}']")
        check(f"{tier}: divisor tem rótulo visível", rotulo.count() == 1 and rotulo.is_visible() and len(rotulo.inner_text().strip()) > 5)
        r.focus()
        page.keyboard.press("ArrowRight")
        check(f"{tier}: seta direita sobe o valor", valor(page) > 50, str(valor(page)))
        page.keyboard.press("Home")
        check(f"{tier}: Home vai a 0", valor(page) == 0)
        page.keyboard.press("End")
        check(f"{tier}: End vai a 100", valor(page) == 100)
        # o valor do divisor recorta de verdade a camada do "antes"
        page.keyboard.press("Home")
        recorte = page.evaluate("() => getComputedStyle(document.querySelector('#clareamento .comp-camada--antes')).clipPath")
        check(f"{tier}: divisor em 0 recorta o 'antes' inteiro", "100%" in recorte, recorte)
        check(f"{tier}: sem pageerror", not errors, str(errors))
        context.close()


def test_toque_390(browser):
    context, page, errors = abre(browser, 390, "?tier=leve")
    check("área do divisor com touch-action: pan-y", page.evaluate("() => getComputedStyle(document.querySelector('#clareamento .comp-quadro')).touchAction") == "pan-y")
    caixa = page.locator("#clareamento .comp-quadro").bounding_box()
    y = caixa["y"] + caixa["height"] / 2
    x0, x1 = caixa["x"] + caixa["width"] * 0.5, caixa["x"] + caixa["width"] * 0.85
    antes_x = page.evaluate("() => window.scrollX")
    cdp = context.new_cdp_session(page)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y}]})
    for i in range(1, 9):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / 8, "y": y}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    page.wait_for_function("() => Number(document.querySelector('#clareamento input[type=range]').value) !== 50")
    check("arrastar com o dedo muda o valor para a direita", valor(page) > 60, str(valor(page)))
    check("arrastar não altera window.scrollX", page.evaluate("() => window.scrollX") == antes_x == 0)
    check("sem rolagem horizontal", page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
    aviso = page.locator("#clareamento").get_by_text(AVISO, exact=True)
    aviso.scroll_into_view_if_needed()
    check("390px: aviso de simulação visível", aviso.count() == 1 and aviso.is_visible())
    check("sem pageerror", not errors, str(errors))
    context.close()


def arrasta_toque(context, page, x0, x1, y):
    cdp = context.new_cdp_session(page)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y}]})
    for i in range(1, 9):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / 8, "y": y}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def test_toque_alca_e_fora(browser):
    # Início do arraste na alça e a 20 px do centro dela (o polegar do input tem 44 px).
    for nome, deslocamento in (("na alça", 0), ("a 20 px da alça", 20), ("a 20 px da alça, à esquerda", -20)):
        context, page, errors = abre(browser, 390, "?tier=leve")
        alca = page.locator("#clareamento .comp-alca").bounding_box()
        centro = alca["x"] + alca["width"] / 2
        y = alca["y"] + alca["height"] / 2
        quadro = page.locator("#clareamento .comp-quadro").bounding_box()
        fim = quadro["x"] + quadro["width"] * 0.85
        arrasta_toque(context, page, centro + deslocamento, fim, y)
        page.wait_for_function("() => Number(document.querySelector('#clareamento input[type=range]').value) !== 50")
        check(f"toque {nome}: arrastar para a direita muda o valor ({valor(page)})", valor(page) > 60)
        check(f"toque {nome}: window.scrollX continua 0", page.evaluate("() => window.scrollX") == 0)
        css = open(os.path.join(os.path.dirname(__file__), "..", "src", "styles", "clareamento.css"), encoding="utf-8").read()
        larguras = re.findall(r"comp-range::-(?:webkit-slider|moz-range)-thumb \{[^}]*?width: (\d+)px", css)
        check(f"polegar do input com 44 px (webkit e moz) {larguras}", larguras == ["44", "44"])
        check(f"toque {nome}: sem pageerror", not errors, str(errors))
        context.close()


def test_escala_e_tom(browser):
    for tier in ("leve", "estatico"):
        context, page, errors = abre(browser, 1440, f"?tier={tier}")
        check(f"{tier}: escala tem 8 botões com aria-pressed", page.locator(ESCALA).count() == 8)
        check(f"{tier}: um só tom marcado", page.locator(ESCALA + "[aria-pressed=true]").count() == 1)
        clica_tom(page, "A3")
        a3 = cor_depois(page)
        clica_tom(page, "B1")
        b1 = cor_depois(page)
        check(f"{tier}: B1 muda a cor do tom do 'depois' em relação a A3 ({a3} -> {b1})", a3 != b1)
        check(f"{tier}: só B1 fica marcado", page.locator(ESCALA + "[aria-pressed=true]").count() == 1)
        if tier != "estatico":
            page.wait_for_function("() => document.querySelector('#clareamento .comp-brilho').classList.contains('brilho-ativo')")
            check(f"{tier}: trocar de tom dispara o brilho sobre o 'depois'", True)
        check(f"{tier}: sem pageerror", not errors, str(errors))
        context.close()


def test_cta_e_aviso(browser):
    for tier in ("leve", "estatico"):
        context, page, errors = abre(browser, 1440, f"?tier={tier}")
        link = page.locator("#clareamento").get_by_role("link", name="Quero esse resultado")
        href = link.get_attribute("href") or ""
        url = urlparse(href)
        texto = unquote(parse_qs(url.query).get("text", [""])[0])
        check(f"{tier}: CTA vai ao WhatsApp da clínica com a mensagem de 'clareamento'", url.netloc == "wa.me" and url.path == f"/{NUMERO}" and texto == MENSAGEM, href)
        aviso = page.locator("#clareamento").get_by_text(AVISO, exact=True)
        check(f"{tier}: aviso de simulação visível", aviso.count() == 1 and aviso.is_visible())
        context.close()


def test_foto_e_mascara(browser):
    context, page, errors = abre(browser, 1440, "?tier=leve")
    tamanhos = page.evaluate(
        """async () => {
          const medir = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok([i.naturalWidth, i.naturalHeight]); i.onerror = () => no(src); i.src = src; });
          const foto = document.querySelector('#clareamento .comp-camada--depois img');
          const m = getComputedStyle(document.querySelector('#clareamento .comp-tom')).maskImage || getComputedStyle(document.querySelector('#clareamento .comp-tom')).webkitMaskImage;
          const url = m.match(/url\\("?([^")]+)"?\\)/)[1];
          return [await medir(foto.getAttribute('src')), await medir(url), foto.getAttribute('srcset')];
        }"""
    )
    check("máscara tem o mesmo tamanho da foto principal (2400x1600)", tamanhos[1] == [2400, 1600] and tamanhos[0] == tamanhos[1], str(tamanhos[:2]))
    check("foto tem srcset com 640/1280/1920", all(f"{n}w" in tamanhos[2] for n in (640, 1280, 1920)), tamanhos[2])
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_ancora(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve#clareamento")
        page.wait_for_function("() => document.querySelectorAll('#clareamento input[type=range]').length === 1")
        topo = assentou(page, "#clareamento h2")
        check(f"{largura}px: h2 de Clareamento entre 0 e 140 px do topo (={topo:.0f})", 0 <= topo <= 140)
        context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_divisor_e_teclado(browser)
        test_toque_390(browser)
        test_toque_alca_e_fora(browser)
        test_escala_e_tom(browser)
        test_cta_e_aviso(browser)
        test_foto_e_mascara(browser)
        test_ancora(browser)
        browser.close()
    finish()
