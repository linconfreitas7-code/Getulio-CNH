"""Cria as páginas de serviço (abas) a partir da página inicial publicada.

Uso: python3 tools/service_pages.py   (rodar na raiz do site)

Usa o index.html publicado como base, para que o conteúdo das páginas novas
seja o mesmo do site. Em cada página muda só o topo (título, texto e botões do
serviço), a opção já marcada no cadastro e os dados de SEO. Também coloca as
três abas no menu do index.html e do memes.html e atualiza o sitemap.
Pode rodar de novo sem duplicar nada.
"""
import html
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

SITE = "https://getuliocnh.com.br"
WA = "https://wa.me/5531998410524"

SERVICES = [
    {
        "file": "primeira-habilitacao.html",
        "tab": "1ª habilitação",
        "slug": "primeira-habilitacao",
        "h1": 'Primeira <span class="mark">habilitação</span>',
        "card": "Primeira habilitação",
        "option": "Tirar a primeira habilitação",
        "title": "Primeira habilitação (CNH A ou B) | Getúlio Vargas CNH",
        "description": "Vai tirar a primeira carteira ou já tentou e não passou? Orientação legal do início ao fim, com provas oficiais no Detran. Atendimento em todo o Brasil pelo WhatsApp.",
        "wa_text": "Olá, Getúlio! Vim pelo site e quero ajuda com a primeira habilitação.",
        "wa_label": "Quero minha 1ª CNH",
    },
    {
        "file": "adicao-de-categoria.html",
        "tab": "Adição de categoria",
        "slug": "adicao-de-categoria",
        "h1": 'Adição de <span class="mark">categoria</span>',
        "card": "Nova categoria",
        "option": "Incluir nova categoria",
        "title": "Adição de categoria na CNH (A, B, C, D, E) | Getúlio Vargas CNH",
        "description": "Já dirige e precisa de outra categoria pra trabalhar com entrega, frete ou transporte? Veja o que muda e o que o Detran exige. Atendimento em todo o Brasil.",
        "wa_text": "Olá, Getúlio! Vim pelo site e quero ajuda com a adição de categoria.",
        "wa_label": "Quero adicionar categoria",
    },
    {
        "file": "renovacao.html",
        "tab": "Renovação",
        "slug": "renovacao",
        "h1": 'Renovação da <span class="mark">CNH</span>',
        "card": "Renovação e regularização",
        "option": "Renovar ou regularizar a CNH",
        "title": "Renovação e regularização da CNH | Getúlio Vargas CNH",
        "description": "Carteira vencida, processo atrasado ou pendência travando tudo? Saiba o que falta e o melhor caminho no Detran do seu estado. Atendimento em todo o Brasil.",
        "wa_text": "Olá, Getúlio! Vim pelo site e quero ajuda com a renovação da CNH.",
        "wa_label": "Quero renovar minha CNH",
    },
]

TABS_START = "<!-- abas-servicos -->"
TABS_END = "<!-- /abas-servicos -->"


def one(pattern, text, what):
    m = list(re.finditer(pattern, text, flags=re.S))
    if len(m) != 1:
        raise SystemExit(f"Esperava 1 ocorrência de {what}, achei {len(m)}")
    return m[0]


def sub1(pattern, repl, text, what):
    one(pattern, text, what)
    return re.sub(pattern, lambda _m: repl, text, count=1, flags=re.S)


TABS_CSS = (
    "<style>.svc-tabs{background:var(--surface);border-bottom:1px solid var(--line)}"
    ".svc-tabs .wrap{display:flex;gap:8px;overflow-x:auto;padding-top:10px;padding-bottom:10px;scrollbar-width:none}"
    ".svc-tabs .wrap::-webkit-scrollbar{display:none}"
    ".svc-tabs a{flex:0 0 auto;text-decoration:none;color:inherit;font-weight:700;font-size:.95rem;line-height:1;"
    "padding:10px 16px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}"
    ".svc-tabs a:hover{background:var(--surface-2)}"
    ".svc-tabs a[aria-current=page]{background:var(--green);border-color:var(--green);color:#fff}</style>"
)


def tabs_html(current=None):
    items = [("index.html", "/", "Início")] + [(s["file"], "/" + s["file"], s["tab"]) for s in SERVICES]
    links = []
    for f, href, label in items:
        cur = ' aria-current="page"' if f == current else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return (TABS_START + TABS_CSS + '<nav class="svc-tabs" aria-label="Serviços"><div class="wrap">'
            + "".join(links) + "</div></nav>" + TABS_END)


def put_tabs(page, current=None):
    page = re.sub(re.escape(TABS_START) + r".*?" + re.escape(TABS_END) + r"\s*", "", page, flags=re.S)
    end = one(r'<header class="header" id="topo">.*?</header>', page, "cabeçalho").end()
    return page[:end] + "\n" + tabs_html(current) + page[end:]


def card_of(page, title):
    m = one(r'<article class="service[^"]*">(?:(?!</article>).)*?<h3>' + re.escape(title) + r"</h3>(.*?)</article>", page, "card " + title)
    body = m.group(1)
    p = one(r"<p>(.*?)</p>", body, "texto do card").group(1)
    ticks = re.findall(r"<li>(.*?)</li>", body, flags=re.S)
    return p, ticks


def make(base, s):
    page = base
    url = f"{SITE}/{s['file']}"
    t, d = html.escape(s["title"]), html.escape(s["description"])
    page = sub1(r"<title>.*?</title>", f"<title>{t}</title>", page, "title")
    page = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">', page, "description")
    page = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', page, "canonical")
    page = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">', page, "og:title")
    page = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">', page, "og:description")
    page = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', page, "og:url")
    # As perguntas frequentes ficam marcadas (schema) só na página inicial.
    page = sub1(r'<script type="application/ld\+json">\{[^<]*?"@type": "FAQPage".*?</script>\s*', "", page, "FAQPage")

    text, ticks = card_of(page, s["card"])
    page = sub1(r'<h1 id="titulo">.*?</h1>', f'<h1 id="titulo">{s["h1"]}</h1>', page, "h1")
    page = sub1(r'<p class="lead">.*?</p>', f'<p class="lead">{text}</p>', page, "lead")
    wa_href = WA + "?text=" + quote(s["wa_text"])
    ctas = (
        '<div class="ctas">\n'
        f'          <a class="btn btn-wa" data-src="lp-{s["slug"]}" href="{html.escape(wa_href)}" target="_blank" rel="noopener"><svg class="ico"><use href="#i-wa"/></svg>{s["wa_label"]}</a>\n'
        f'          <a class="btn btn-primary service-link" data-service="{s["option"]}" href="#contato">Fazer meu cadastro</a>\n'
        "        </div>"
    )
    page = sub1(r'<div class="ctas">.*?</div>', ctas, page, "botões do topo")
    checks = '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in ticks) + "</ul>"
    page = sub1(r'<ul class="checks">.*?</ul>', checks, page, "lista do topo")
    page = sub1(r"<option>" + re.escape(s["option"]) + "</option>", f"<option selected>{s['option']}</option>", page, "opção do cadastro")
    # O texto que alterna no topo é da página inicial; nas páginas de serviço fica escondido.
    page = sub1(r'<div class="rotator"', '<div class="rotator" hidden', page, "texto alternado")
    page = put_tabs(page, s["file"])
    return page


# Clique no WhatsApp também vira "Iniciar finalização da compra" (InitiateCheckout),
# o evento que a campanha de Vendas usa para otimizar: o cliente fecha a compra no WhatsApp.
PIXEL_OLD = 'fbq("track","Lead",{content_name:t}))'
PIXEL_MID = 'fbq("track","Lead",{content_name:t}),fbq("track","InitiateCheckout",{content_name:t,content_category:"cnh"}))'
# Evento próprio "ContatoWhatsApp": vira a conversão personalizada que a campanha
# de Vendas otimiza e que aparece como "contato" nos resultados do Gerenciador.
PIXEL_NEW = 'fbq("track","Lead",{content_name:t}),fbq("track","InitiateCheckout",{content_name:t,content_category:"cnh"}),fbq("trackCustom","ContatoWhatsApp",{content_name:t}))'


def add_checkout_event(page):
    if PIXEL_NEW in page:
        return page
    if page.count(PIXEL_MID) == 1:
        return page.replace(PIXEL_MID, PIXEL_NEW)
    if page.count(PIXEL_OLD) != 1:
        raise SystemExit("Não achei o código do pixel no clique do WhatsApp")
    return page.replace(PIXEL_OLD, PIXEL_NEW)


def main():
    root = Path(".")
    base = (root / "index.html").read_text(encoding="utf-8")
    base = re.sub(re.escape(TABS_START) + r".*?" + re.escape(TABS_END) + r"\s*", "", base, flags=re.S)
    for s in SERVICES:
        (root / s["file"]).write_text(add_checkout_event(make(base, s)), encoding="utf-8")
    for f in ("index.html", "memes.html"):
        p = root / f
        p.write_text(add_checkout_event(put_tabs(p.read_text(encoding="utf-8"), f)), encoding="utf-8")

    sm = (root / "sitemap.xml").read_text(encoding="utf-8")
    today = date.today().isoformat()
    for s in SERVICES:
        loc = f"{SITE}/{s['file']}"
        if loc not in sm:
            sm = sm.replace("</urlset>", f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod></url>\n</urlset>")
    (root / "sitemap.xml").write_text(sm, encoding="utf-8")


if __name__ == "__main__":
    main()
