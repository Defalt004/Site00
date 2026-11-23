"""Utilidades dos testes de navegador (scripts simples, sem pytest).
Rodar cada teste: python -P tests-browser/test_X.py"""
import os
import sys

BASE = os.environ.get("CLINICA_TEST_URL", "http://127.0.0.1:4190").rstrip("/") + "/"
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
# WebGL por software: o primeiro quadro (compilação do shader) pode travar a página por dezenas de segundos.
# Passe LONGO como `timeout=` só nas esperas de páginas com WebGL; o resto usa o padrão do Playwright (30 s).
LONGO = 90000
_falhas = []


def page_at(browser, width, query="", **context_options):
    """Abre a página em `width` px. Retorna (context, page, errors); errors junta os pageerror."""
    mobile = width < 700
    opcoes = {"viewport": {"width": width, "height": 800 if mobile else 900}}
    if mobile:
        opcoes.update(has_touch=True, is_mobile=True)
    opcoes.update(context_options)
    context = browser.new_context(**opcoes)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE + query, wait_until="load")
    return context, page, errors


def check(nome, ok, detalhe=""):
    print(("PASS " if ok else "FAIL ") + nome + (f" {detalhe}" if detalhe and not ok else ""))
    if not ok:
        _falhas.append(nome)


def finish():
    sys.exit(1 if _falhas else 0)
