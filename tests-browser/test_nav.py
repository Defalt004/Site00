"""Menu e âncoras. Requer `npm run fresh`. Rodar: python -P tests-browser/test_nav.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, BASE, LONGO, check, finish, page_at

IDS = ["tratamentos", "clareamento", "equipe", "clinica", "duvidas", "contato"]


def assentou(page, sel, limite_s=60):
    """Consulta o topo do h2 até ele ficar parado por 0,6 s de relógio (a rolagem suave terminou).
    O WebGL/SVG roda por software nesta máquina e pode deixar a rolagem lenta, por isso o limite é folgado."""
    import time

    fim = time.time() + limite_s
    anterior, desde = None, time.time()
    while time.time() < fim:
        # dois quadros de animação antes de medir: se o WebGL travar a página (compilação do shader), a medida espera
        topo = page.evaluate(
            "(sel) => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => ok(document.querySelector(sel).getBoundingClientRect().top))))",
            sel,
        )
        agora = time.time()
        if anterior is None or abs(topo - anterior) >= 0.3:
            anterior, desde = topo, agora
        elif agora - desde >= 0.6:
            return topo
        page.wait_for_timeout(50)  # intervalo da consulta; quem decide é a condição de estabilidade
    raise AssertionError(f"rolagem não assentou para {sel} (topo={topo})")


def abrir_menu_se_celular(page, largura):
    if largura < 700:
        page.locator(".menu-toggle").click()
        page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true'")


def test_ancoras(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo")
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
        for i in IDS:
            abrir_menu_se_celular(page, largura)
            page.locator(f'header a[href="#{i}"]').click(timeout=LONGO)
            topo = assentou(page, f"#{i} h2")
            check(f"{largura}px: #{i} h2 entre 0 e 140 px (topo={topo:.0f})", 0 <= topo <= 140)
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_hash_sem_opacidade(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo#equipe")
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
        page.evaluate("() => document.fonts.ready.then(() => true)")
        page.wait_for_function(
            """() => { const t = document.querySelector('#equipe h2').getBoundingClientRect().top; return t >= 0 && t < 200; }""",
            timeout=LONGO,
        )
        # <video> do ReflectiveCard são auxiliares invisíveis por desenho
        parciais_js = """() => [...document.querySelectorAll('#equipe, #equipe *')]
                .filter(e => e.tagName !== 'VIDEO' && parseFloat(getComputedStyle(e).opacity) < 1).map(e => e.tagName + '.' + e.className)"""
        try:
            page.wait_for_function("() => (" + parciais_js + ")().length === 0", timeout=LONGO)
        except Exception:
            pass  # o check abaixo mostra o que ficou parcial
        parciais = page.evaluate(parciais_js)
        check(f"{largura}px: recarregar em #equipe sem opacity<1", not parciais, str(parciais))
        context.close()


def test_menu_celular(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    toggle = page.locator(".menu-toggle")
    check("celular: toggle visível", toggle.is_visible())
    check("celular: começa fechado", toggle.get_attribute("aria-expanded") == "false")
    check("celular: links ocultos fechado", not page.locator('header a[href="#equipe"]').is_visible())
    toggle.click()
    page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true'")
    page.wait_for_function("() => document.querySelector('header a[href=\"#equipe\"]').checkVisibility({visibilityProperty:true})")
    dentro = lambda: page.evaluate("() => !!document.activeElement && !!document.activeElement.closest('header .menu')")
    check("celular: foco entra no menu aberto", dentro())
    # abre de baixo para cima: o painel fica acima da pílula
    # espera o painel parar (mesma posição em 2 quadros seguidos) antes de medir: antes dava 728 vs 724 em plena transição
    # (wait_for_function repete o predicado a cada quadro; compara com a posição da chamada anterior)
    page.wait_for_function(
        """() => {
            const p = document.querySelector('.menu-links').getBoundingClientRect();
            const atual = p.top + ':' + p.bottom;
            const estavel = window.__menuPos === atual;
            window.__menuPos = atual;
            return estavel && document.querySelector('.menu-links').getAnimations().length === 0;
        }"""
    )
    page.evaluate("() => { delete window.__menuPos; }")
    caixas = page.evaluate(
        """() => ({ painel: document.querySelector('.menu-links').getBoundingClientRect().bottom,
                    pilula: document.querySelector('.menu-barra').getBoundingClientRect().top })"""
    )
    check("celular: painel abre acima da pílula", caixas["painel"] <= caixas["pilula"] + 1, str(caixas))
    ok = True
    for _ in range(14):
        page.keyboard.press("Tab")
        ok = ok and dentro()
    check("celular: Tab prende o foco no menu", ok)
    ok = True
    for _ in range(14):
        page.keyboard.press("Shift+Tab")
        ok = ok and dentro()
    check("celular: Shift+Tab prende o foco no menu", ok)
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'false'")
    check("celular: Esc fecha", True)
    check("celular: foco volta ao botão", page.evaluate("() => document.activeElement === document.querySelector('.menu-toggle')"))
    check("celular: sem pageerror", not errors, str(errors))
    context.close()


def test_foco_apos_link_no_menu(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    page.locator(".menu-toggle").click()
    page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true'")
    page.wait_for_function("() => document.querySelector('header a[href=\"#equipe\"]').checkVisibility({visibilityProperty:true})")
    page.locator('header a[href="#equipe"]').click()
    page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'false'")
    check("celular: link do menu aberto fecha e devolve o foco ao botão",
          page.evaluate("() => document.activeElement === document.querySelector('.menu-toggle')"))
    context.close()


def test_agendar(browser):
    context, page, errors = page_at(browser, 1440)
    href = page.locator("header a.botao").first.get_attribute("href")
    check("Agendar aponta para wa.me com texto", href.startswith("https://wa.me/") and "text=" in href, str(href))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_ancoras(browser)
        test_hash_sem_opacidade(browser)
        test_menu_celular(browser)
        test_foco_apos_link_no_menu(browser)
        test_agendar(browser)
        browser.close()
    finish()
