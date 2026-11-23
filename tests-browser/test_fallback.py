"""Queda do WebGL: os ícones continuam visíveis. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_fallback.py
A Tarefa 7 reaproveita `perde_webgl`."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, LONGO, check, finish, page_at

ICONE = "#tratamentos [data-glass-icon]"


def perde_webgl(page):
    """Chama WEBGL_lose_context em todos os canvas da página. Retorna quantos contextos foram perdidos."""
    return page.evaluate(
        """() => {
          let n = 0;
          document.querySelectorAll('canvas').forEach((c) => {
            const gl = c.getContext('webgl2') || c.getContext('webgl');
            const ext = gl && gl.getExtension('WEBGL_lose_context');
            if (ext) { ext.loseContext(); n += 1; }
          });
          return n;
        }"""
    )


def larguras(page):
    return page.eval_on_selector_all(ICONE, "els => els.map(e => e.getBoundingClientRect().width)")


def test_perda_de_contexto(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo")
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
        page.evaluate("() => document.getElementById('tratamentos').scrollIntoView()")
        page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 1", timeout=LONGO)
        perdidos = perde_webgl(page)
        check(f"{largura}px: havia um contexto WebGL para perder", perdidos >= 1, str(perdidos))
        page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 0", timeout=LONGO)
        check(f"{largura}px: depois da perda a seção cai para o CSS (sem canvas)", True)
        w = larguras(page)
        check(f"{largura}px: ícones continuam visíveis (8, largura > 0)", len(w) == 8 and all(x > 0 for x in w), str(w))
        # ainda abre o cartão
        page.locator(ICONE).first.click(timeout=LONGO)
        page.locator("#tratamentos [role=dialog]").wait_for(state="visible", timeout=LONGO)
        check(f"{largura}px: cartão ainda abre depois da perda", True)
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_sem_webgl2(browser):
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    context.add_init_script(
        """const g = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (t, ...r) { return t === 'webgl2' || t === 'webgl' ? null : g.call(this, t, ...r); };"""
    )
    page = context.new_page()
    erros = []
    page.on("pageerror", lambda e: erros.append(str(e)))
    from helpers import BASE
    page.goto(BASE, wait_until="load")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'leve'")
    page.evaluate("() => document.getElementById('tratamentos').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [data-glass-icon]').length === 8")
    check("sem WebGL2: nível leve", page.evaluate("() => document.documentElement.dataset.tier") == "leve")
    check("sem WebGL2: nenhum canvas na seção", page.locator("#tratamentos canvas").count() == 0)
    w = larguras(page)
    check("sem WebGL2: ícones visíveis", len(w) == 8 and all(x > 0 for x in w), str(w))
    check("sem WebGL2: sem pageerror", not erros, str(erros))
    context.close()


def test_equipe_perda_de_contexto(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo")
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
        page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
        page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 2", timeout=LONGO)
        perdidos = perde_webgl(page)
        check(f"{largura}px: equipe tinha contextos WebGL para perder", perdidos >= 2, str(perdidos))
        page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 0", timeout=LONGO)
        page.wait_for_function("() => document.querySelectorAll('#equipe [data-cracha].eq-css').length === 2", timeout=LONGO)
        check(f"{largura}px: depois da perda a equipe cai para o crachá CSS", True)
        nomes = page.eval_on_selector_all("#equipe [data-cracha] h3", "els => els.map(e => e.getBoundingClientRect().width > 0 && e.innerText)")
        check(f"{largura}px: crachás continuam com o nome visível", len(nomes) == 2 and all(nomes), str(nomes))
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_equipe_sem_webgl2(browser):
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    context.add_init_script(
        """const g = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (t, ...r) { return t === 'webgl2' || t === 'webgl' ? null : g.call(this, t, ...r); };"""
    )
    page = context.new_page()
    erros = []
    page.on("pageerror", lambda e: erros.append(str(e)))
    from helpers import BASE
    page.goto(BASE, wait_until="load")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'leve'")
    page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#equipe [data-cracha].eq-css').length === 2")
    check("sem WebGL2: equipe sem canvas", page.locator("#equipe canvas").count() == 0)
    check("sem WebGL2: nomes visíveis", page.locator("#equipe [data-cracha] h3").first.is_visible())
    check("sem WebGL2: sem pageerror", not erros, str(erros))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_perda_de_contexto(browser)
        test_sem_webgl2(browser)
        test_equipe_perda_de_contexto(browser)
        test_equipe_sem_webgl2(browser)
        browser.close()
    finish()
