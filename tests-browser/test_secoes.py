"""Clínica, Dúvidas, Contato, rodapé e WhatsApp flutuante. Requer `npm run fresh`.
Rodar: python -P tests-browser/test_secoes.py"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -P não inclui a pasta do script
from playwright.sync_api import sync_playwright
from helpers import ARGS, LONGO, check, finish, page_at
from test_nav import assentou

RAIZ = Path(__file__).resolve().parent.parent
FONTE = (RAIZ / "src" / "content.js").read_text(encoding="utf-8")


def campo_lista(nome):
    bloco = FONTE[FONTE.index(f"export const {nome}"):]
    return bloco[: bloco.index("\n];")]


DUVIDAS = re.findall(r"pergunta: '([^']+)', resposta: '([^']+)'", campo_lista("duvidas"))
DIFERENCIAIS = re.findall(r"titulo: '([^']+)', texto: '([^']+)'", campo_lista("diferenciais"))
ENDERECO = re.search(r"endereco: '([^']+)'", FONTE).group(1)
HORARIOS = re.findall(r"'([^']*\d+h[^']*)'", FONTE[FONTE.index("horarios"):FONTE.index("email:")])
EMAIL = re.search(r"email: '([^']+)'", FONTE).group(1)

VISIVEL = "(sel) => { const e = document.querySelector(sel); if (!e) return false; const s = getComputedStyle(e); return s.visibility === 'visible' && s.display !== 'none' && Number(s.opacity) > 0.99; }"
OCULTO = "(sel) => { const e = document.querySelector(sel); if (!e) return true; const s = getComputedStyle(e); return s.visibility === 'hidden' || s.display === 'none' || Number(s.opacity) < 0.01; }"
FLUTUANTE = ".whats-flutuante"


def ir_para(page, sel):
    page.evaluate("(sel) => document.querySelector(sel).scrollIntoView({ block: 'start' })", sel)


def test_conteudo_lido():
    check("lê 5 dúvidas do conteúdo", len(DUVIDAS) == 5, str(DUVIDAS))
    check("lê 4 diferenciais do conteúdo", len(DIFERENCIAIS) == 4, str(DIFERENCIAIS))
    check("lê 2 horários e o endereço sem número", len(HORARIOS) == 2 and not re.search(r"\d", ENDERECO), f"{HORARIOS} {ENDERECO}")


def test_galeria(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        page.wait_for_function("() => document.querySelectorAll('#clinica img').length >= 4")
        imgs = page.locator("#clinica img")
        n = imgs.count()
        check(f"{largura}px: galeria com 4 a 6 fotos (={n})", 4 <= n <= 6)
        alts, srcsets, tamanhos, lazy = [], [], [], []
        for i in range(n):
            img = imgs.nth(i)
            alts.append(img.get_attribute("alt") or "")
            srcsets.append(img.get_attribute("srcset") or "")
            tamanhos.append((img.get_attribute("width"), img.get_attribute("height"), img.get_attribute("sizes")))
            lazy.append(img.get_attribute("loading"))
        check(f"{largura}px: toda foto tem alt descritivo (>= 25 letras, sem nome de arquivo)", all(len(a) >= 25 and not re.search(r"\.(webp|jpe?g)|IMG_", a) for a in alts), str(alts))
        check(f"{largura}px: alts diferentes entre si", len(set(alts)) == n)
        check(f"{largura}px: srcset com 640w, 1280w e 1920w", all(all(w in s for w in ("640w", "1280w", "1920w")) for s in srcsets), str(srcsets))
        check(f"{largura}px: width, height e sizes em toda foto", all(w and h and s for w, h, s in tamanhos), str(tamanhos))
        check(f"{largura}px: carregamento lazy", all(v == "lazy" for v in lazy), str(lazy))
        ir_para(page, "#clinica")
        page.evaluate("() => window.scrollBy(0, 300)")
        page.wait_for_function("() => [...document.querySelectorAll('#clinica img')].filter((i) => i.getBoundingClientRect().top < innerHeight).every((i) => i.complete && i.naturalWidth > 0)")
        check(f"{largura}px: as fotos da primeira tela carregam", True)
        check(f"{largura}px: sem rolagem horizontal", page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
        # as fotos existem de verdade no servidor
        urls = page.evaluate("() => [...document.querySelectorAll('#clinica img')].flatMap((i) => i.srcset.split(',').map((s) => s.trim().split(' ')[0]))")
        statuses = [page.request.get(u if u.startswith("http") else page.url.split("?")[0].rstrip("/") + u).status for u in urls]
        check(f"{largura}px: todos os arquivos do srcset respondem 200", all(s == 200 for s in statuses), str(statuses))
        # faixa de vidro com os diferenciais
        faixa = page.locator("#clinica .cl-diferenciais")
        texto = faixa.inner_text()
        check(f"{largura}px: faixa de vidro com os 4 diferenciais", all(t in texto and x in texto for t, x in DIFERENCIAIS), texto)
        check(f"{largura}px: a faixa é vidro", faixa.evaluate("(e) => e.classList.contains('vidro')"))
        check(f"{largura}px: sem pageerror", not errors, str(errors))
        context.close()


def test_acordeao(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    page.wait_for_function("() => document.querySelectorAll('#duvidas button[aria-expanded]').length === 5")
    botoes = page.locator("#duvidas button[aria-expanded]")
    check("acordeão com 5 perguntas", botoes.count() == 5)
    check("as perguntas são as do conteúdo", [botoes.nth(i).inner_text().strip() for i in range(5)] == [p for p, _ in DUVIDAS])
    check("todas começam fechadas", all(botoes.nth(i).get_attribute("aria-expanded") == "false" for i in range(5)))
    ids = [botoes.nth(i).get_attribute("aria-controls") for i in range(5)]
    check("cada botão aponta para um painel existente", all(i and page.locator(f"#{i}").count() == 1 for i in ids), str(ids))

    ir_para(page, "#duvidas")
    botoes.nth(0).focus()
    page.keyboard.press("Enter")
    page.wait_for_function("() => document.querySelectorAll('#duvidas button[aria-expanded=true]').length === 1")
    check("Enter abre a primeira (aria-expanded=true)", botoes.nth(0).get_attribute("aria-expanded") == "true")
    painel = page.locator(f"#{ids[0]}")
    page.wait_for_function(VISIVEL, arg=f"#{ids[0]}")
    check("a resposta aparece e é a do conteúdo", DUVIDAS[0][1] in painel.inner_text(), painel.inner_text())

    botoes.nth(2).focus()
    page.keyboard.press("Space")
    page.wait_for_function("() => document.querySelector('#duvidas button[aria-expanded=true]') === document.querySelectorAll('#duvidas button')[2]")
    abertos = [botoes.nth(i).get_attribute("aria-expanded") for i in range(5)]
    check("Espaço abre a terceira e fecha a primeira: só uma aberta", abertos == ["false", "false", "true", "false", "false"], str(abertos))
    page.wait_for_function(OCULTO, arg=f"#{ids[0]}")
    check("a resposta da primeira some", True)

    botoes.nth(2).focus()
    page.keyboard.press("Enter")
    page.wait_for_function("() => document.querySelectorAll('#duvidas button[aria-expanded=true]').length === 0")
    check("Enter na aberta fecha tudo", True)
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_contato(browser):
    for largura in (1440, 390):
        context, page, errors = page_at(browser, largura, "?tier=leve")
        page.wait_for_function("() => !!document.querySelector('#contato .contato-horarios')")
        secao = page.locator("#contato")
        texto = secao.inner_text()
        check(f"{largura}px: horários do conteúdo", all(h in texto for h in HORARIOS), texto)
        check(f"{largura}px: endereço do conteúdo, sem número", ENDERECO in texto and not re.search(r"\d", ENDERECO))
        check(f"{largura}px: e-mail .example", EMAIL in texto and EMAIL.endswith(".example"))
        check(f"{largura}px: mapa ilustrado em SVG, com rótulo", secao.locator("svg[role='img'][aria-label]").count() == 1 and secao.locator("iframe").count() == 0)
        botao = secao.locator("a.contato-whats")
        href = botao.get_attribute("href")
        check(f"{largura}px: botão grande de WhatsApp (wa.me, mensagem de contato)", href.startswith("https://wa.me/") and "Tenho%20uma%20d%C3%BAvida" in href, href)
        caixa = botao.bounding_box()
        check(f"{largura}px: o botão é grande (altura >= 56 px)", caixa["height"] >= 56, str(caixa))
        check(f"{largura}px: sem rolagem horizontal", page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
        context.close()


def test_rodape(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    page.wait_for_function("() => !!document.querySelector('footer.rodape')")
    rodape = page.locator("footer.rodape")
    aviso = rodape.get_by_text("Site de demonstração criado pela Alcavo")
    check("rodapé: aviso 'Site de demonstração criado pela Alcavo'", aviso.count() == 1)
    link = rodape.locator("a[href='https://alcav.vercel.app/']")
    check("rodapé: link para https://alcav.vercel.app/ (nova aba, noopener)", link.count() == 1 and "noopener" in (link.get_attribute("rel") or ""))
    check("rodapé: o aviso está dentro do link", link.inner_text().strip().startswith("Site de demonstração criado pela Alcavo") or "Alcavo" in link.inner_text())
    creditos = rodape.locator("a[href='#creditos']")
    check("rodapé: link para os créditos das fotos", creditos.count() == 1)
    check("rodapé: marca", "Ana & Lucas Odontologia" in rodape.inner_text())
    # No celular o aviso tem de ficar visível, sem a pílula do menu por cima
    page.evaluate("() => document.querySelector('footer.rodape').scrollIntoView({ block: 'end' })")
    page.wait_for_function("() => { const r = document.querySelector('footer.rodape').getBoundingClientRect(); return r.bottom <= innerHeight + 1; }")
    caixa = aviso.bounding_box()
    menu = page.locator(".menu-barra").bounding_box()
    check("390px: o aviso está na tela", 0 <= caixa["y"] and caixa["y"] + caixa["height"] <= 800, str(caixa))
    check("390px: a pílula do menu não cobre o aviso", caixa["y"] + caixa["height"] <= menu["y"], f"{caixa} {menu}")
    # lista de créditos: um item por foto, com autor e licença
    page.locator("a[href='#creditos']").click()
    page.wait_for_function("() => document.querySelector('#creditos') && document.querySelector('#creditos').getBoundingClientRect().top < innerHeight")
    itens = page.locator("#creditos li").count()
    n = page.locator("#clinica img").count()
    texto = page.locator("#creditos").inner_text()
    check(f"créditos: um item por foto da galeria (={itens})", itens >= n and n >= 4)
    check("créditos: citam licença e a fonte", "Unsplash" in texto or "Pexels" in texto, texto)
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_creditos_completo(browser):
    """Com o Lenis ativo (?tier=completo), o link 'créditos' do rodapé leva o título para a tela, abaixo do cabeçalho."""
    context, page, errors = page_at(browser, 1440, "?tier=completo")
    page.wait_for_function("() => document.documentElement.dataset.tier === 'completo'", timeout=LONGO)
    page.wait_for_function("() => !!document.querySelector('footer.rodape a[href=\"#creditos\"]')", timeout=LONGO)
    ir_para(page, "footer.rodape")
    page.locator("footer.rodape a[href='#creditos']").click(timeout=LONGO)
    # condição: o título dos créditos está inteiro na janela e parado por 2 quadros seguidos
    page.wait_for_function(
        """() => {
            const w = window.__credAnt; const t = document.querySelector('#creditos-titulo').getBoundingClientRect().top;
            window.__credAnt = t;
            return w !== undefined && Math.abs(w - t) < 0.5 && t >= 0 && t < innerHeight;
        }""",
        timeout=LONGO,
    )
    r = page.evaluate(
        """() => ({ t: document.querySelector('#creditos-titulo').getBoundingClientRect(),
                   h: document.querySelector('header.topo').getBoundingClientRect().bottom, vh: innerHeight })"""
    )
    check("completo: #creditos aparece na janela ao clicar no link do rodapé", 0 <= r["t"]["top"] and r["t"]["bottom"] <= r["vh"], str(r))
    check("completo: o título dos créditos não fica sob o cabeçalho", r["t"]["top"] >= r["h"] - 1, str(r))
    check("sem pageerror", not errors, str(errors))
    context.close()


def test_flutuante(browser):
    context, page, errors = page_at(browser, 390, "?tier=leve")
    page.wait_for_function("() => !!document.querySelector('.whats-flutuante')")
    page.wait_for_function(OCULTO, arg=FLUTUANTE)
    check("390px: escondido sobre o hero", True)
    ir_para(page, "#tratamentos")
    page.wait_for_function(VISIVEL, arg=FLUTUANTE)
    check("390px: aparece depois do hero", True)
    href = page.locator(FLUTUANTE).get_attribute("href")
    check("390px: usa a mensagem 'flutuante'", href.startswith("https://wa.me/") and "Vim%20pelo%20site" in href, href)
    check("390px: tem nome acessível", bool(page.locator(FLUTUANTE).get_attribute("aria-label")))
    # não cobre o menu (a pílula) nem sai da tela
    f = page.locator(FLUTUANTE).bounding_box()
    m = page.locator(".menu-barra").bounding_box()
    separados = f["y"] + f["height"] <= m["y"] or f["x"] + f["width"] <= m["x"] or f["x"] >= m["x"] + m["width"]
    check("390px: não cobre a pílula do menu", separados, f"{f} {m}")
    check("390px: dentro da tela", f["x"] >= 0 and f["x"] + f["width"] <= 390 and f["y"] >= 0 and f["y"] + f["height"] <= 800, str(f))
    ir_para(page, "#contato")
    page.wait_for_function(OCULTO, arg=FLUTUANTE)
    check("390px: some quando #contato está na tela", True)
    ir_para(page, "#equipe")
    page.wait_for_function(VISIVEL, arg=FLUTUANTE)
    check("390px: volta ao sair do contato", True)
    # window.scrollTo solto de propósito: estes testes rodam em ?tier=leve, sem Lenis (o Lenis só liga no completo)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_function(OCULTO, arg=FLUTUANTE)
    check("390px: some de novo no topo (hero)", True)
    check("sem pageerror", not errors, str(errors))
    context.close()

    # Carregando direto no contato: nunca aparece
    context, page, errors = page_at(browser, 390, "?tier=leve#contato")
    page.wait_for_function("() => !!document.querySelector('.whats-flutuante')")
    assentou(page, "#contato h2")
    page.wait_for_function(OCULTO, arg=FLUTUANTE)
    check("390px: aberto em #contato, o botão fica escondido", True)
    context.close()

    # Desktop: o botão flutuante é do celular
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    page.wait_for_function("() => !!document.querySelector('.whats-flutuante')")
    ir_para(page, "#equipe")
    page.wait_for_function("() => document.querySelector('#equipe h2').getBoundingClientRect().top < 200")
    check("1440px: sem botão flutuante", page.evaluate(OCULTO, FLUTUANTE))
    context.close()


def test_ancoras_e_fundo(browser):
    for largura in (1440, 390):
        for sec, fundo in (("clinica", None), ("duvidas", None), ("contato", None)):
            context, page, errors = page_at(browser, largura, f"?tier=leve#{sec}")
            page.wait_for_function(f"() => !!document.querySelector('#{sec} h2')")
            topo = assentou(page, f"#{sec} h2")
            check(f"{largura}px: h2 de #{sec} entre 0 e 140 px do topo (={topo:.0f})", 0 <= topo <= 140)
            check(f"{largura}px: #{sec} define data-fundo", bool(page.locator(f"#{sec}").get_attribute("data-fundo")))
            context.close()
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    page.wait_for_function("() => !!document.querySelector('#contato')")
    tons = {}
    for sec in ("clinica", "duvidas", "contato"):
        ir_para(page, f"#{sec}")
        page.wait_for_function("(s) => document.querySelector('.fundo').dataset.tom === document.getElementById(s).dataset.fundo", arg=sec)
        tons[sec] = page.locator(".fundo").get_attribute("data-tom")
    check("o tom do fundo acompanha cada seção", len(set(tons.values())) >= 2, str(tons))
    context.close()


def test_brilho_e_estatico(browser):
    context, page, errors = page_at(browser, 1440, "?tier=leve")
    page.wait_for_function("() => !!document.querySelector('#duvidas .brilho')")
    ir_para(page, "#duvidas")
    page.wait_for_function("() => document.querySelector('#duvidas .brilho-ativo') !== null")
    check("leve: o reflexo passa nas seções novas (brilho-ativo)", True)
    context.close()
    context, page, errors = page_at(browser, 1440, "?tier=estatico")
    page.wait_for_function("() => !!document.querySelector('#duvidas .brilho')")
    ir_para(page, "#duvidas")
    page.evaluate("() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok)))")
    check("estático: sem reflexo ativo", page.locator("#duvidas .brilho-ativo, #clinica .brilho-ativo, #contato .brilho-ativo").count() == 0)
    page.locator("#duvidas button[aria-expanded]").first.focus()
    page.keyboard.press("Enter")
    page.wait_for_function("() => document.querySelectorAll('#duvidas button[aria-expanded=true]').length === 1")
    check("estático: o acordeão continua funcionando", True)
    check("estático: sem animação nas fotos", page.evaluate("() => [...document.querySelectorAll('#clinica img')].every((i) => getComputedStyle(i).animationName === 'none')"))
    context.close()


if __name__ == "__main__":
    test_conteudo_lido()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        test_galeria(browser)
        test_acordeao(browser)
        test_contato(browser)
        test_rodape(browser)
        test_flutuante(browser)
        test_creditos_completo(browser)
        test_ancoras_e_fundo(browser)
        test_brilho_e_estatico(browser)
        browser.close()
    finish()
