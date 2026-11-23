"""Hero e a entrada "brilho do sorriso". Requer `npm run fresh`. Rodar: python -P tests-browser/test_hero.py"""
import os
import re
import sys
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, check, finish, page_at
from test_nav import assentou

SLOGAN = "Cuidado de verdade para o seu sorriso, sem pressa e sem susto."
MSG_TOPO = "Olá! Gostaria de agendar uma consulta. Quais horários vocês têm?"


def estado(page):
    return page.evaluate("() => document.querySelector('[data-brilho-hero]')?.dataset.estado ?? null")


def test_conteudo(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    texto = page.locator("h1").inner_text()
    check("h1 tem o slogan da clínica", re.sub(r"\s+", " ", texto).strip() == SLOGAN, repr(texto))
    check("existe um único h1", page.locator("h1").count() == 1)
    href = page.locator("[data-brilho-hero] a.botao-cheio").get_attribute("href") or ""
    url = urlparse(href)
    texto_wa = parse_qs(url.query).get("text", [""])[0]
    check("botão principal vai ao WhatsApp com a mensagem de 'topo'", url.netloc == "wa.me" and texto_wa == MSG_TOPO, href)
    check("crachá de prévia da Dra. Ana existe", page.locator("[data-brilho-hero] .cracha").count() == 1)
    check("crachá mostra o nome da Dra. Ana", "Dra. Ana" in page.locator(".cracha").inner_text())
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_secundario_rola(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=completo")
        page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'")
        page.wait_for_function("() => document.querySelector('[data-brilho-hero]').dataset.estado === 'feito'", timeout=60000)
        page.locator("[data-brilho-hero] button.botao-vidro").click()
        topo = assentou(page, "#tratamentos h2")
        check(f"{largura}px: botão secundário leva a #tratamentos (topo={topo:.0f})", 0 <= topo <= 140)
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_estado_completo(browser):
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'")
    page.wait_for_function("() => document.querySelector('[data-brilho-hero]').dataset.estado === 'feito'", timeout=60000)
    check("completo: data-estado vira 'feito' depois da entrada", estado(page) == "feito")
    # um único reflexo: o do hero; os reflexos individuais do menu e dos botões do hero ficam escondidos
    n = page.evaluate(
        """() => [...document.querySelectorAll('.topo .brilho, [data-brilho-hero] .brilho')]
            .filter(e => getComputedStyle(e, '::after').display !== 'none').length"""
    )
    check("completo: reflexos individuais do menu/hero desligados (só o reflexo largo)", n == 0, str(n))
    context.close()


def test_estado_estatico(browser):
    context, page, errors = page_at(browser, 1440, "?tier=estatico")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'estatico'")
    check("estatico: já começa 'feito'", estado(page) == "feito", str(estado(page)))
    visivel = page.evaluate("() => { const e = document.querySelector('.hero-reflexo'); return !!e && getComputedStyle(e).display !== 'none'; }")
    check("estatico: reflexo largo escondido", not visivel)
    check("estatico: título visível sem animação", page.evaluate("() => getComputedStyle(document.querySelector('h1 span')).opacity") == "1")
    context.close()


def test_movimento_reduzido(browser):
    context, page, errors = page_at(browser, 1440, "", reduced_motion="reduce")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'estatico'")
    r = page.evaluate(
        """() => ({
            deriva: getComputedStyle(document.querySelector('.fundo-grupo')).animationName,
            reflexo: getComputedStyle(document.querySelector('.hero-reflexo')).display,
            varredura: [...document.querySelectorAll('.brilho')].map(e => getComputedStyle(e, '::after').display + '/' + getComputedStyle(e, '::after').animationName),
            estado: document.querySelector('[data-brilho-hero]').dataset.estado,
        })"""
    )
    check("reduce: fundo sem deriva", r["deriva"] == "none", str(r))
    check("reduce: reflexo largo escondido", r["reflexo"] == "none", str(r))
    check("reduce: varreduras .brilho escondidas", all(v.startswith("none/") for v in r["varredura"]), str(r))
    check("reduce: hero 'feito'", r["estado"] == "feito", str(r))
    context.close()

    # mesmo com ?tier=completo forçado, o CSS de movimento reduzido vence
    context, page, errors = page_at(browser, 1440, "?tier=completo", reduced_motion="reduce")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'")
    deriva = page.evaluate("() => getComputedStyle(document.querySelector('.fundo-grupo')).animationName")
    sweep = page.evaluate("() => getComputedStyle(document.querySelector('.hero-reflexo')).display")
    check("reduce + tier=completo: fundo sem deriva", deriva == "none", deriva)
    check("reduce + tier=completo: reflexo largo escondido", sweep == "none", sweep)
    context.close()


def test_celular_sem_estouro(browser):
    context, page, errors = page_at(browser, 390, "?tier=completo")
    page.wait_for_function("() => document.querySelector('[data-brilho-hero]').dataset.estado === 'feito'", timeout=60000)
    fora = page.evaluate(
        """() => {
            const w = document.documentElement.clientWidth;
            return [...document.querySelectorAll('[data-brilho-hero] *')]
              .filter(e => e.children.length === 0 && e.textContent.trim())
              .map(e => [e, e.getBoundingClientRect()])
              .filter(([e, r]) => r.width > 0 && (r.left < -0.5 || r.right > w + 0.5))
              .map(([e, r]) => e.tagName + ':' + e.textContent.trim().slice(0, 20) + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
        }"""
    )
    check("390px: nenhum texto do hero sai da tela", not fora, str(fora))
    rolagem = page.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    check("390px: sem rolagem horizontal", rolagem)
    check("390px: crachá abaixo do texto", page.evaluate(
        "() => document.querySelector('.cracha').getBoundingClientRect().top >= document.querySelector('.hero-acoes').getBoundingClientRect().bottom - 1"))
    check("390px: sem pageerror", not errors, str(errors))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_conteudo(browser)
        test_secundario_rola(browser)
        test_estado_completo(browser)
        test_estado_estatico(browser)
        test_movimento_reduzido(browser)
        test_celular_sem_estouro(browser)
        browser.close()
    finish()
