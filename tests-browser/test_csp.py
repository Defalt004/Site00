"""A página sob a CSP de produção: nenhuma violação (evento securitypolicyviolation) nem erro de CSP no console.
O servidor local (scripts/serve.mjs) usa buildCsp(), a mesma política do vercel.json; o teste confere o cabeçalho
da resposta contra o vercel.json e percorre a página nos três níveis. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_csp.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, BASE, LONGO, check, finish

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INSTALAR = """() => {
  window.__viol = [];
  document.addEventListener('securitypolicyviolation', (e) =>
    window.__viol.push(e.violatedDirective + ' ' + (e.blockedURI || 'inline') + ' ' + (e.sourceFile || '') + ':' + e.lineNumber));
}"""


def csp_de_producao():
    with open(os.path.join(RAIZ, "vercel.json"), encoding="utf-8") as f:
        config = json.load(f)
    for cabecalho in config["headers"][0]["headers"]:
        if cabecalho["key"] == "Content-Security-Policy":
            return cabecalho["value"]
    raise SystemExit("vercel.json sem Content-Security-Policy")


def abrir(browser, largura, query, movimento):
    mobile = largura < 700
    opcoes = {"viewport": {"width": largura, "height": 800 if mobile else 900}, "reduced_motion": movimento}
    if mobile:
        opcoes.update(has_touch=True, is_mobile=True)
    context = browser.new_context(**opcoes)
    context.add_init_script("(" + INSTALAR + ")()")
    page = context.new_page()
    page.set_default_timeout(LONGO)  # WebGL por software trava a página por dezenas de segundos
    erros, console = [], []
    page.on("pageerror", lambda e: erros.append(str(e)))
    page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
    resposta = page.goto(BASE + query, wait_until="load")
    return context, page, erros, console, resposta


def percorrer(page):
    """Desce a página em passos de 700 px até o fim, esperando a posição assentar (rolagem suave)."""
    altura = page.evaluate("() => document.documentElement.scrollHeight")
    y = 0
    while y < altura:
        page.evaluate("(y) => window.scrollTo(0, y)", y)
        page.wait_for_function("(y) => Math.abs(window.scrollY - y) < 2 || window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2", arg=y)
        y += 700


def interagir(page, largura):
    # menu (no celular precisa abrir)
    if largura < 700:
        page.locator(".menu-toggle").click()
        page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true'")
        page.keyboard.press("Escape")
        page.wait_for_function("() => document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'false'")
    # divisor do comparador
    page.locator("#clareamento .comp-quadro").scroll_into_view_if_needed()
    page.locator("#clareamento input[type=range]").focus()
    page.keyboard.press("Home")
    page.keyboard.press("End")
    # cartão de tratamento
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [data-glass-icon]').length === 8")
    page.locator("#tratamentos [data-glass-icon]").first.click()  # o clique rola até o ícone e refaz a busca se ele remontar
    page.locator("#tratamentos [role=dialog]").wait_for(state="visible")
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.querySelectorAll('#tratamentos [role=dialog]').length === 0")
    # dúvidas
    page.locator("#duvidas button[aria-expanded]").nth(1).click()
    page.wait_for_function("() => document.querySelectorAll('#duvidas button[aria-expanded=true]').length === 1")


def passo(nome, texto):
    print(f"... {nome}: {texto}", flush=True)


def rodar(browser, nome, largura, query, movimento, esperar_webgl=False):
    context, page, erros, console, resposta = abrir(browser, largura, query, movimento)
    csp = (resposta.headers.get("content-security-policy") or "") if resposta else ""
    check(f"{nome}: a resposta traz a CSP do vercel.json", csp == csp_de_producao(), csp)
    page.wait_for_function("() => !!document.documentElement.dataset.tier", timeout=LONGO)
    passo(nome, "percorrendo a página")
    percorrer(page)
    if esperar_webgl:
        page.evaluate("() => document.getElementById('equipe').scrollIntoView()")
        page.wait_for_function("() => document.querySelectorAll('#equipe canvas').length === 2", timeout=LONGO)
        check(f"{nome}: o crachá WebGL montou sob a CSP", True)
    passo(nome, "interagindo")
    interagir(page, largura)
    viol = page.evaluate("() => window.__viol")
    check(f"{nome}: zero violações de CSP", not viol, str(viol))
    csp_console = [m for m in console if "Content Security Policy" in m or "Content-Security-Policy" in m]
    check(f"{nome}: zero erros de CSP no console", not csp_console, str(csp_console))
    check(f"{nome}: sem pageerror", not erros, str(erros))
    context.close()


if __name__ == "__main__":
    print("CSP sob teste: " + csp_de_producao())
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        for nome, largura, query, movimento, webgl in (
            ("1440 completo", 1440, "?tier=completo", "no-preference", True),
            ("390 completo", 390, "?tier=completo", "no-preference", True),
            ("1440 leve", 1440, "?tier=leve", "no-preference", False),
            ("1440 estático", 1440, "?tier=estatico", "no-preference", False),
            ("390 movimento reduzido", 390, "", "reduce", False),
        ):
            try:
                rodar(browser, nome, largura, query, movimento, webgl)
            except Exception as erro:  # um nível que estoura conta como falha e não derruba os outros
                check(f"{nome}: terminou sem exceção", False, str(erro).splitlines()[0])
        browser.close()
    finish()
