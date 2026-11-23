"""Movimento por nível: movimento reduzido e os três `?tier=`. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_motion.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, LONGO, check, finish, page_at

INFINITAS = """() => document.getAnimations().filter(a => {
    const t = a.effect && a.effect.getComputedTiming();
    return t && t.iterations === Infinity && a.playState === 'running';
  }).map(a => (a.animationName || a.transitionProperty || a.id || 'anon'))"""


def test_movimento_reduzido(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo", reduced_motion="reduce")
        page.wait_for_function("() => !!document.documentElement.dataset.tier", timeout=LONGO)
        # dá um quadro para qualquer animação começar antes de medir
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        rodando = page.evaluate(INFINITAS)
        check(f"reduzido {largura}px: nenhuma animação infinita rodando", not rodando, str(rodando))
        lenis = page.evaluate("() => document.documentElement.classList.contains('lenis')")
        check(f"reduzido {largura}px: Lenis não foi criado", not lenis)
        page.evaluate("() => window.scrollTo(0, 600)")
        page.wait_for_function("() => Math.round(window.scrollY) === 600")
        check(f"reduzido {largura}px: rolagem nativa (vai direto a 600)", True)
        check(f"reduzido {largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_niveis(browser):
    for tier in ("completo", "leve", "estatico"):
        for largura in (1440, 390):
            context, page, errors = page_at(browser, largura, f"?tier={tier}")
            page.wait_for_function(
                "(t) => document.documentElement.dataset.tier === t", arg=tier, timeout=LONGO
            )
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            dims = page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
            check(f"{tier} {largura}px: sem rolagem horizontal {dims}", dims[0] <= dims[1])
            if tier == "completo" and largura == 1440:
                lenis = page.evaluate("() => document.documentElement.classList.contains('lenis')")
                check("completo 1440px: Lenis ativo (sem movimento reduzido)", lenis)
            if tier == "completo" and largura == 390:
                toque = page.evaluate("() => matchMedia('(pointer: coarse)').matches")
                lenis = page.evaluate("() => document.documentElement.classList.contains('lenis')")
                check(f"completo 390px: toque ({toque}) usa rolagem nativa, Lenis não criado (LENIS_NO_TOQUE=false)", toque and not lenis)
            if tier != "completo":
                lenis = page.evaluate("() => document.documentElement.classList.contains('lenis')")
                check(f"{tier} {largura}px: sem Lenis", not lenis)
            check(f"{tier} {largura}px: sem pageerror", not errors, str(errors))
            context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_movimento_reduzido(browser)
        test_niveis(browser)
        browser.close()
    finish()
