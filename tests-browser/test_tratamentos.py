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


def espera_quadros(page):
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


def abre_cartao(page, indice=3):
    gatilho = page.locator(ICONE).nth(indice)
    gatilho.scroll_into_view_if_needed()
    gatilho.click()
    page.locator("#tratamentos [role=dialog]").wait_for(state="visible")
    page.wait_for_function("() => document.querySelector('#tratamentos [role=dialog]').contains(document.activeElement)")


def test_cartao_modal(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    aguarda_icones(page)
    abre_cartao(page)
    estado = page.evaluate(
        """() => {
          const d = document.querySelector('#tratamentos [role=dialog]');
          return {
            dialogoInerte: !!d.closest('[inert]'),
            header: !!document.querySelector('header.topo').closest('[inert]'),
            grade: !!document.querySelector('#tratamentos .trat-grade').closest('[inert]'),
            titulo: !!document.querySelector('#tratamentos h2').closest('[inert]'),
            outraSecao: !!document.querySelector('#clareamento').closest('[inert]'),
            footer: !!document.querySelector('footer').closest('[inert]'),
            overflow: document.documentElement.style.overflow,
          };
        }"""
    )
    check("cartão aberto: o cartão não é inerte", not estado["dialogoInerte"], str(estado))
    check("cartão aberto: header, título, grade, outra seção e rodapé ficam inertes",
          all(estado[k] for k in ("header", "grade", "titulo", "outraSecao", "footer")), str(estado))
    check("cartão aberto: html com overflow hidden (rolagem travada)", estado["overflow"] == "hidden", estado["overflow"])

    # Tab e Shift+Tab dão a volta dentro do cartão
    foco = "() => document.activeElement.textContent.trim() + '|' + document.activeElement.tagName"
    primeiro = page.evaluate(foco)
    page.keyboard.press("Tab")
    segundo = page.evaluate(foco)
    page.keyboard.press("Tab")
    check(f"Tab do último volta ao primeiro ({primeiro} -> {segundo})", page.evaluate(foco) == primeiro and segundo != primeiro)
    page.keyboard.press("Shift+Tab")
    check("Shift+Tab do primeiro vai ao último", page.evaluate(foco) == segundo)
    # foco perdido (no body): o Tab traz o foco de volta ao cartão
    dentro = "() => document.querySelector('#tratamentos [role=dialog]').contains(document.activeElement)"
    page.evaluate("() => document.activeElement.blur()")
    page.keyboard.press("Tab")
    check("foco no body: Tab volta para dentro do cartão", page.evaluate(dentro))
    page.evaluate("() => document.activeElement.blur()")
    page.keyboard.press("Shift+Tab")
    check("foco no body: Shift+Tab volta para dentro do cartão", page.evaluate(dentro))

    # a roda do mouse sobre o fundo escurecido não rola a página
    y0 = page.evaluate("() => window.scrollY")
    page.mouse.move(40, 450)
    page.mouse.wheel(0, 700)
    espera_quadros(page)
    espera_quadros(page)
    y1 = page.evaluate("() => window.scrollY")
    check(f"roda sobre o fundo não rola a página ({y0} -> {y1})", y1 == y0)

    # clicar no fundo fecha, devolve o foco ao ícone, destrava e remove o inert
    page.mouse.click(40, 450)
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [role=dialog]').length === 0")
    depois = page.evaluate(
        """() => ({
          inertes: document.querySelectorAll('[inert]').length,
          overflow: document.documentElement.style.overflow,
          foco: document.activeElement === document.querySelectorAll('#tratamentos [data-glass-icon]')[3],
        })"""
    )
    check("fundo clicado fecha: foco volta ao ícone", depois["foco"], str(depois))
    check("fundo clicado fecha: nenhum [inert] sobra", depois["inertes"] == 0, str(depois))
    check("fundo clicado fecha: rolagem destravada", depois["overflow"] == "", str(depois))
    page.evaluate("() => window.scrollTo(0, window.scrollY + 300)")
    page.wait_for_function("(y) => window.scrollY > y", arg=y0)
    check("depois de fechar a página rola de novo", True)
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_cartao_modal_celular(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    aguarda_icones(page)
    abre_cartao(page, 5)
    check("390px: header e grade inertes com o cartão aberto", page.evaluate(
        "() => !!document.querySelector('header.topo').closest('[inert]') && !!document.querySelector('#tratamentos .trat-grade').closest('[inert]')"))
    page.locator("#tratamentos [role=dialog]").get_by_role("button", name="Fechar").click()
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [role=dialog]').length === 0")
    check("390px: Fechar remove o inert e destrava", page.evaluate("() => document.querySelectorAll('[inert]').length === 0 && document.documentElement.style.overflow === ''"))
    check("sem pageerror", not errors, str(errors))
    context.close()


JS_MEDIDAS = """() => {
  const g = document.querySelector('#tratamentos .glass-icons');
  const cs = getComputedStyle(g);
  const caixas = [...document.querySelectorAll('#tratamentos [data-glass-icon]')].map(e => e.getBoundingClientRect());
  const c = document.querySelector('#tratamentos canvas');
  const r = c && c.getBoundingClientRect();
  return {
    tamanho: cs.getPropertyValue('--glass-icons-size').trim(),
    colunas: cs.getPropertyValue('--glass-icons-columns').trim(),
    visiveis: caixas.filter(b => b.width > 0 && b.height > 0 && b.right <= innerWidth + 1 && b.left >= -1).length,
    larguras: [...new Set(caixas.map(b => Math.round(b.width)))],
    grade: g.getBoundingClientRect().width,
    canvas: r ? [Math.round(r.width), Math.round(r.height)] : null,
    barra: document.documentElement.scrollWidth - innerWidth,
  };
}"""


def test_redimensiona_leve(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    aguarda_icones(page)
    page.locator("#tratamentos").scroll_into_view_if_needed()
    for largura, tamanho, colunas in ((1440, "96px", "4"), (390, "88px", "2"), (699, "88px", "2"), (700, "96px", "4"), (1440, "96px", "4")):
        page.set_viewport_size({"width": largura, "height": 900})
        page.wait_for_function("(t) => getComputedStyle(document.querySelector('#tratamentos .glass-icons')).getPropertyValue('--glass-icons-size').trim() === t", arg=tamanho)
        m = page.evaluate(JS_MEDIDAS)
        check(f"leve {largura}px: 8 ícones visíveis, tamanho {tamanho}, {colunas} colunas",
              m["visiveis"] == 8 and m["tamanho"] == tamanho and m["colunas"] == colunas and m["larguras"] == [int(tamanho[:-2])], str(m))
        check(f"leve {largura}px: sem rolagem horizontal", m["barra"] <= 0, str(m["barra"]))
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_redimensiona_completo(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
    page.evaluate("() => document.getElementById('tratamentos').scrollIntoView()")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos canvas').length === 1", timeout=LONGO)
    aguarda_icones(page, timeout=LONGO)
    for largura, tamanho in ((1440, 96), (390, 88), (1440, 96)):
        page.set_viewport_size({"width": largura, "height": 900})
        page.wait_for_function(
            """(t) => { const c = document.querySelector('#tratamentos canvas'); const g = document.querySelector('#tratamentos .glass-icons');
              const e = document.querySelector('#tratamentos [data-glass-icon]');
              return c && g && e && Math.round(e.getBoundingClientRect().width) === t && c.getBoundingClientRect().width >= g.getBoundingClientRect().width && c.getBoundingClientRect().width <= g.getBoundingClientRect().width + 200 && c.width === Math.round(c.getBoundingClientRect().width); }""",
            arg=tamanho, timeout=LONGO)
        m = page.evaluate(JS_MEDIDAS)
        check(f"completo {largura}px: 8 ícones visíveis com {tamanho}px e o canvas acompanha a grade ({m['canvas']} x grade {m['grade']:.0f})",
              m["visiveis"] == 8 and m["larguras"] == [tamanho] and m["canvas"] is not None and m["grade"] <= m["canvas"][0] <= m["grade"] + 200 and m["canvas"][0] <= largura, str(m))
        check(f"completo {largura}px: sem rolagem horizontal", m["barra"] <= 0, str(m["barra"]))
    check("sem pageerror", not errors, str(errors))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_icones_e_nomes(browser)
        test_cartao(browser)
        test_teclado(browser)
        test_cartao_modal(browser)
        test_cartao_modal_celular(browser)
        test_redimensiona_leve(browser)
        test_leve_sem_canvas(browser)
        test_ancora(browser)
        test_completo_carrega_e_descarrega(browser)
        test_cartao_aberto_desmonta_gl(browser)
        test_redimensiona_completo(browser)
        browser.close()
    finish()
