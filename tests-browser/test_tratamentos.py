"""Tratamentos: ícones, cartão de vidro, níveis. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_tratamentos.py"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, LONGO, check, finish, page_at
from test_nav import assentou

ICONE = "#tratamentos [data-glass-icon]"
RAIZ = Path(__file__).resolve().parent.parent


def ler_tratamentos():
    """Lê nome e resumo de src/content.js (fonte única do conteúdo)."""
    fonte = (RAIZ / "src" / "content.js").read_text(encoding="utf-8")
    bloco = fonte[fonte.index("export const tratamentos"): fonte.index("export const equipe")]
    return re.findall(r"nome: '([^']+)', resumo: '([^']+)'", bloco)


TRATAMENTOS = ler_tratamentos()


def aguarda_icones(page, timeout=None):
    n = len(TRATAMENTOS)
    page.wait_for_function("(n) => document.querySelectorAll('#tratamentos [data-glass-icon]').length === n", arg=n, timeout=timeout)


def test_icones_e_nomes(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    aguarda_icones(page)
    check("lê 8 tratamentos do conteúdo", len(TRATAMENTOS) == 8, str(len(TRATAMENTOS)))
    nomes = page.eval_on_selector_all(ICONE, "els => els.map(e => e.getAttribute('aria-label'))")
    check("um ícone por tratamento, com o nome acessível", nomes == [n for n, _ in TRATAMENTOS], str(nomes))
    check("cada ícone tem um SVG", page.locator(ICONE + " svg").count() == len(TRATAMENTOS))
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_cartao(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        aguarda_icones(page)
        nome, resumo = TRATAMENTOS[3]
        gatilho = page.locator(ICONE).nth(3)
        gatilho.scroll_into_view_if_needed()
        check(f"{largura}px: cartão começa fechado", page.locator("#tratamentos [role=dialog]").count() == 0)
        gatilho.click()
        cartao = page.locator("#tratamentos [role=dialog]")
        cartao.wait_for(state="visible")
        check(f"{largura}px: cartão mostra o resumo", resumo in cartao.inner_text())
        check(f"{largura}px: cartão mostra o nome", nome in cartao.inner_text())
        agendar = cartao.get_by_role("link", name="Agendar este tratamento")
        href = agendar.get_attribute("href") or ""
        texto = parse_qs(urlparse(href).query).get("text", [""])[0]
        check(f"{largura}px: 'Agendar este tratamento' leva ao WhatsApp com o nome", urlparse(href).netloc == "wa.me" and nome in unquote(texto), href)
        # o foco entra no cartão
        page.wait_for_function("() => document.querySelector('#tratamentos [role=dialog]').contains(document.activeElement)")
        page.keyboard.press("Escape")
        page.wait_for_function("() => document.querySelectorAll('#tratamentos [role=dialog]').length === 0")
        foco_ok = page.evaluate("(i) => document.activeElement === document.querySelectorAll('#tratamentos [data-glass-icon]')[i]", 3)
        check(f"{largura}px: Esc fecha e devolve o foco ao ícone", foco_ok)
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_teclado(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    aguarda_icones(page)
    nome, resumo = TRATAMENTOS[0]
    page.locator(ICONE).nth(0).focus()
    page.keyboard.press("Enter")
    cartao = page.locator("#tratamentos [role=dialog]")
    cartao.wait_for(state="visible")
    check("Enter no ícone abre o cartão", resumo in cartao.inner_text())
    # troca de tratamento sem fechar: clicar em outro ícone atualiza o cartão
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [role=dialog]').length === 0")
    page.locator(ICONE).nth(5).click()
    cartao.wait_for(state="visible")
    check("outro ícone mostra o outro resumo", TRATAMENTOS[5][1] in cartao.inner_text())
    context.close()


def test_leve_sem_canvas(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        aguarda_icones(page)
        page.locator("#tratamentos").scroll_into_view_if_needed()
        check(f"{largura}px leve: nenhum canvas na seção", page.locator("#tratamentos canvas").count() == 0)
        larguras = page.eval_on_selector_all(ICONE, "els => els.map(e => e.getBoundingClientRect().width)")
        check(f"{largura}px leve: ícones visíveis (largura > 0)", all(w > 0 for w in larguras) and len(larguras) == len(TRATAMENTOS), str(larguras))
        check(f"{largura}px leve: sem rolagem horizontal", page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
        context.close()


def test_ancora(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve#tratamentos")
        aguarda_icones(page)
        topo = assentou(page, "#tratamentos h2")
        check(f"{largura}px: h2 de Tratamentos entre 0 e 140 px do topo (={topo:.0f})", 0 <= topo <= 140)
        context.close()


def test_completo_carrega_e_descarrega(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
    page.evaluate("() => document.documentElement.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_function("() => window.scrollY > 0 && window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2", timeout=LONGO)
    check("longe da seção (no fim da página): sem canvas", page.locator("#tratamentos canvas").count() == 0)
    page.evaluate("() => document.getElementById('tratamentos').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 1", timeout=LONGO)
    check("perto da seção: GlassIcons monta o canvas", True)
    aguarda_icones(page, timeout=LONGO)
    page.evaluate("() => document.documentElement.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 0", timeout=LONGO)
    check("longe de novo: canvas desmontado", True)
    larguras = page.eval_on_selector_all(ICONE, "els => els.map(e => e.getBoundingClientRect().width)")
    check("longe: os ícones (CSS) continuam no lugar", all(w > 0 for w in larguras) and len(larguras) == len(TRATAMENTOS))
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_cartao_aberto_desmonta_gl(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
    page.evaluate("() => document.getElementById('tratamentos').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 1", timeout=LONGO)
    page.locator(ICONE).nth(2).click(timeout=LONGO)
    page.locator("#tratamentos [role=dialog]").wait_for(state="visible", timeout=LONGO)
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 0", timeout=LONGO)
    check("cartão aberto: o canvas do GlassIcons é desmontado", True)
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 1", timeout=LONGO)
    check("cartão fechado: o canvas volta", True)
    check("sem pageerror", not errors, str(errors))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_icones_e_nomes(browser)
        test_cartao(browser)
        test_teclado(browser)
        test_leve_sem_canvas(browser)
        test_ancora(browser)
        test_completo_carrega_e_descarrega(browser)
        test_cartao_aberto_desmonta_gl(browser)
        browser.close()
    finish()
