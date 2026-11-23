"""Equipe: crachás (Reflective Card em WebGL ou versão CSS). Requer `npm run fresh`.
Rodar: python -P tests-browser/test_equipe.py"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, BASE, LONGO, check, finish, page_at
from test_nav import assentou

RAIZ = Path(__file__).resolve().parent.parent
CRACHA = "#equipe [data-cracha]"


def ler_equipe():
    """Lê o conteúdo de src/content.js (fonte única): id, nome, iniciais, especialidade, cro, desde, status."""
    fonte = (RAIZ / "src" / "content.js").read_text(encoding="utf-8")
    bloco = fonte[fonte.index("export const equipe"):]
    bloco = bloco[: bloco.index("];")]
    campos = ("id", "nome", "iniciais", "especialidade", "cro", "desde", "status")
    itens = []
    for obj in re.findall(r"\{(.*?)\}", bloco, re.S):
        itens.append({c: re.search(rf"{c}: '([^']+)'", obj).group(1) for c in campos})
    return itens


EQUIPE = ler_equipe()
TRANSFORM = "(sel) => getComputedStyle(document.querySelector(sel)).transform"


def aguarda_crachas(page, timeout=None):
    page.wait_for_function("() => document.querySelectorAll('#equipe [data-cracha]').length === 2", timeout=timeout)


def test_conteudo(browser):
    check("lê 2 pessoas do conteúdo", len(EQUIPE) == 2 and [p["id"] for p in EQUIPE] == ["ana", "lucas"], str(EQUIPE))
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        aguarda_crachas(page)
        for pessoa in EQUIPE:
            cracha = page.locator(f'{CRACHA}[data-cracha="{pessoa["id"]}"]')
            texto = cracha.inner_text()
            for campo in ("nome", "especialidade", "cro", "desde", "status"):
                check(f"{largura}px {pessoa['id']}: mostra {campo}", pessoa[campo] in texto, texto)
            mono = cracha.locator("[data-monograma]")
            check(f"{largura}px {pessoa['id']}: monograma = iniciais '{pessoa['iniciais']}'", mono.inner_text().strip() == pessoa["iniciais"], mono.inner_text())
            check(f"{largura}px {pessoa['id']}: nome é um título (h3)", cracha.locator("h3").inner_text().strip() == pessoa["nome"])
        check(f"{largura}px: nenhum <img> na equipe (sem rosto)", page.locator("#equipe img").count() == 0)
        check(f"{largura}px: sem rolagem horizontal", page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_leve_sem_canvas(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        aguarda_crachas(page)
        page.locator("#equipe").scroll_into_view_if_needed()
        check(f"{largura}px leve: crachá CSS presente", page.locator(f"{CRACHA}.eq-css").count() == 2)
        check(f"{largura}px leve: nenhum canvas na equipe", page.locator("#equipe canvas").count() == 0)
        check(f"{largura}px leve: nenhum <video> na equipe", page.locator("#equipe video").count() == 0)
        check(f"{largura}px leve: nomes visíveis", page.get_by_role("heading", name=EQUIPE[0]["nome"]).is_visible())
        context.close()


def test_sem_getusermedia(browser):
    espiao = """
      window.__gum = 0;
      const md = navigator.mediaDevices;
      if (md) {
        const orig = md.getUserMedia ? md.getUserMedia.bind(md) : null;
        md.getUserMedia = function (...a) { window.__gum += 1; return orig ? orig(...a) : Promise.reject(new Error('sem câmera')); };
      }
      const nav = navigator;
      for (const k of ['getUserMedia', 'webkitGetUserMedia', 'mozGetUserMedia']) {
        if (typeof nav[k] === 'function') { const o = nav[k].bind(nav); nav[k] = function (...a) { window.__gum += 1; return o(...a); }; }
      }
    """
    for query in ("?tier=completo", "?tier=leve"):
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        context.add_init_script(espiao)
        page = context.new_page()
        erros = []
        page.on("pageerror", lambda e: erros.append(str(e)))
        page.goto(BASE + query, wait_until="load")
        check(f"{query}: o espião está instalado", page.evaluate("() => navigator.mediaDevices.getUserMedia.toString().includes('__gum')"))
        page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
        if "completo" in query:
            page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 2", timeout=LONGO)
            check(f"{query}: o crachá WebGL montou", True)
        else:
            aguarda_crachas(page)
        check(f"{query}: getUserMedia nunca chamado", page.evaluate("() => window.__gum") == 0)
        check(f"{query}: sem pageerror", not erros, str(erros))
        context.close()


def test_resize(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
    page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 2", timeout=LONGO)

    medida = """() => [...document.querySelectorAll('#equipe [data-cracha]')].map((c) => {
        const body = c.querySelector('.reflective-card__body');
        const cv = c.querySelector('canvas');
        return { cartao: body.offsetWidth, canvas: cv.width, alvo: body.offsetWidth * window.devicePixelRatio };
    })"""
    acompanha = "() => [...document.querySelectorAll('#equipe [data-cracha]')].every((c) => { const b = c.querySelector('.reflective-card__body'); const cv = c.querySelector('canvas'); return !!cv && Math.abs(cv.width - b.offsetWidth * window.devicePixelRatio) <= 2; })"
    page.wait_for_function(acompanha, timeout=LONGO)
    largos = page.evaluate(medida)
    check("1440: canvas.width acompanha a largura do cartão × dpr", all(abs(m["canvas"] - m["alvo"]) <= 2 for m in largos), str(largos))

    page.set_viewport_size({"width": 390, "height": 800})
    page.wait_for_function(acompanha, timeout=LONGO)
    estreitos = page.evaluate(medida)
    check("390: canvas.width acompanha a largura do cartão × dpr", all(abs(m["canvas"] - m["alvo"]) <= 2 for m in estreitos), str(estreitos))
    check("390: o cartão cabe na janela", all(m["cartao"] <= 390 for m in estreitos), str(estreitos))
    check("390: o canvas encolheu junto", estreitos[0]["canvas"] < largos[0]["canvas"], str(estreitos))

    page.set_viewport_size({"width": 1440, "height": 900})
    page.wait_for_function(acompanha, timeout=LONGO)
    de_volta = page.evaluate(medida)
    check("1440 de novo: canvas.width acompanha a largura do cartão × dpr", all(abs(m["canvas"] - m["alvo"]) <= 2 for m in de_volta), str(de_volta))
    check("sem pageerror", not errors, str(errors))
    context.close()

    # telas de alta densidade: o canvas usa min(devicePixelRatio, 2). Com 3x o limite é o que decide (3x → 2x).
    for dsf in (2, 3):
        context, page, errors = page_at(browser, 1440, "?tier=completo", device_scale_factor=dsf)
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
        page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
        page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 2", timeout=LONGO)
        page.wait_for_function(
            "() => [...document.querySelectorAll('#equipe [data-cracha]')].every((c) => { const b = c.querySelector('.reflective-card__body'); const cv = c.querySelector('canvas'); return !!cv && Math.abs(cv.width - Math.round(b.offsetWidth * Math.min(window.devicePixelRatio, 2))) <= 2; })",
            timeout=LONGO,
        )
        alta = page.evaluate(
            """() => [...document.querySelectorAll('#equipe [data-cracha]')].map((c) => {
                const body = c.querySelector('.reflective-card__body');
                const cv = c.querySelector('canvas');
                return { cartao: body.offsetWidth, canvas: cv ? cv.width : 0, dpr: window.devicePixelRatio, alvo: Math.round(body.offsetWidth * 2) };
            })"""
        )
        check(f"1440 @{dsf}x: devicePixelRatio = {dsf}", all(m["dpr"] == dsf for m in alta), str(alta))
        check(f"1440 @{dsf}x: canvas.width = largura do cartão × 2 (limite do dpr)", all(abs(m["canvas"] - m["alvo"]) <= 2 for m in alta), str(alta))
        check(f"sem pageerror ({dsf}x)", not errors, str(errors))
        context.close()


def test_ancora(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve#equipe")
        aguarda_crachas(page)
        topo = assentou(page, "#equipe h2")
        check(f"{largura}px: h2 de Equipe entre 0 e 140 px do topo (={topo:.0f})", 0 <= topo <= 140)
        context.close()


def espera_quadros(page, n=3):
    page.evaluate(
        "(n) => new Promise((ok) => { let i = 0; const f = () => (++i >= n ? ok(true) : requestAnimationFrame(f)); requestAnimationFrame(f); })",
        n,
    )


def test_inclinacao_mouse(browser):
    sel = "#equipe [data-cracha='ana'] .eq-inclina"
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    aguarda_crachas(page)
    page.locator(sel).scroll_into_view_if_needed()
    check("leve: parado, sem inclinação", page.evaluate(TRANSFORM, sel) == "none")
    caixa = page.locator(sel).bounding_box()
    page.mouse.move(caixa["x"] + caixa["width"] * 0.85, caixa["y"] + caixa["height"] * 0.2)
    page.wait_for_function("(sel) => getComputedStyle(document.querySelector(sel)).transform !== 'none'", arg=sel)
    check("leve: o mouse inclina o crachá", True)
    page.mouse.move(5, 5)
    page.wait_for_function("(sel) => getComputedStyle(document.querySelector(sel)).transform === 'none'", arg=sel)
    check("leve: sai o mouse, volta ao plano", True)
    context.close()

    context, page, errors = page_at(browser, 1440, "?tier=estatico")
    aguarda_crachas(page)
    page.locator(sel).scroll_into_view_if_needed()
    caixa = page.locator(sel).bounding_box()
    page.mouse.move(caixa["x"] + caixa["width"] * 0.85, caixa["y"] + caixa["height"] * 0.2)
    espera_quadros(page, 6)
    check("estático: o mouse não move o crachá", page.evaluate(TRANSFORM, sel) == "none")
    check("estático: crachá CSS, sem canvas", page.locator("#equipe canvas").count() == 0)
    context.close()


def test_inclinacao_toque_com_rolagem(browser):
    sel = "#equipe [data-cracha='ana'] .eq-inclina"
    context, page, errors = page_at(browser, 390, "?tier=leve")
    aguarda_crachas(page)
    page.evaluate("() => { const r = document.querySelector('#equipe [data-cracha=ana]').getBoundingClientRect(); window.scrollBy(0, r.top - window.innerHeight * 0.75); }")
    page.wait_for_function("(sel) => getComputedStyle(document.querySelector(sel)).transform !== 'none'", arg=sel)
    a = page.evaluate(TRANSFORM, sel)
    page.evaluate("() => { const r = document.querySelector('#equipe [data-cracha=ana]').getBoundingClientRect(); window.scrollBy(0, r.top + r.height / 2 - window.innerHeight * 0.25); }")
    page.wait_for_function("([sel, antes]) => getComputedStyle(document.querySelector(sel)).transform !== antes", arg=[sel, a])
    b = page.evaluate(TRANSFORM, sel)
    check("toque: a inclinação acompanha a rolagem", a != b and a != "none", f"{a} -> {b}")
    check("toque: sem pageerror", not errors, str(errors))
    context.close()

    context, page, errors = page_at(browser, 390, "?tier=estatico")
    aguarda_crachas(page)
    page.evaluate("() => { const r = document.querySelector('#equipe [data-cracha=ana]').getBoundingClientRect(); window.scrollBy(0, r.top - window.innerHeight * 0.75); }")
    espera_quadros(page, 6)
    check("toque estático: rolagem não inclina", page.evaluate(TRANSFORM, sel) == "none")
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_conteudo(browser)
        test_leve_sem_canvas(browser)
        test_ancora(browser)
        test_inclinacao_mouse(browser)
        test_inclinacao_toque_com_rolagem(browser)
        test_sem_getusermedia(browser)
        test_resize(browser)
        browser.close()
    finish()
