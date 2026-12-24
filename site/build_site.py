#!/usr/bin/env python3
"""Buduje stronę SlideScribe: src/ (szablony, teksty, obrazy, czcionki) -> docs/ (GitHub Pages).

    python3 build_site.py                                              # GitHub Pages (domyślnie)
    python3 build_site.py --base https://slidescribe.wystrychowski.pl/ # własna domena (dodaje docs/CNAME)
    python3 build_site.py --bez-obrazow                                # same teksty i style (szybko)

Wymaga tylko biblioteki standardowej i Pillow. Ten sam wsad daje bajt w bajt ten sam wynik.
Nie rusza: docs/PORADNIK.md, docs/logo.png, docs/screenshots/, docs/.nojekyll.
"""
import argparse, hashlib, html, json, math, re, shutil, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

# ============================================================ ustawienia
BASE = "https://wikingowiec.github.io/Notatki-z-wykladow/"   # JEDYNE miejsce z adresem strony (albo --base)
STORE_PRIMARY = True      # True: główny przycisk na Windowsie = Microsoft Store; False: plik .zip z GitHuba
UPDATED = "2026-12-24"    # data ostatniej zmiany treści (sitemap, dane strukturalne)
REPO = "wikingowiec/Notatki-z-wykladow"
STORE = "https://apps.microsoft.com/detail/9MWK9Z8V2V7W"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                            # katalog główny repozytorium
SRC, DOCS, APP = HERE / "src", ROOT / "docs", ROOT / "_internal" / "app"
GH = f"https://github.com/{REPO}"
PERSON = "https://www.wystrychowski.pl/#wiktor"
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True
from texts_pl import T as PL                                  # noqa: E402
from texts_en import T as EN                                  # noqa: E402

# motyw „Zeszyt” z _internal/app/ui/tokens.py
LIGHT = dict(bg="#F4F1EA", side="#EBE6DB", surface="#FFFDF8", surface2="#F5F1E8", line="#E1DACB", line2="#CFC6B3", ink="#1E2320",
             ink2="#4F5650", ink3="#5F645E", accent="#2F6B55", accentHover="#255A47", accentPressed="#1F4C3C", accentInk="#FFFFFF",
             accentSoft="#DCE8E0", accentText="#24563F", mark="#F6E1A0", markLine="#D9B44A", wazBg="#F7E7DD", wazBar="#B4553A",
             wazText="#93432C", shadow="0 1px 2px rgba(40,35,20,.06),0 18px 40px -12px rgba(40,35,20,.18)", blend="multiply")
DARK = dict(bg="#141816", side="#0F1211", surface="#1B201E", surface2="#222826", line="#2D3431", line2="#3D4641", ink="#E7EBE7",
            ink2="#B0B8B2", ink3="#959E98", accent="#6DBE9A", accentHover="#86CDAD", accentPressed="#5AA886", accentInk="#0D1A14",
            accentSoft="#203A2F", accentText="#8DD2B2", mark="#5A4913", markLine="#8C7425", wazBg="#33231C", wazBar="#E08B6E",
            wazText="#EDAA92", shadow="0 1px 4px rgba(0,0,0,.35)", blend="normal")

# szerokości 1x (px CSS); wersja 2x jest dwa razy większa, ale nigdy ponad źródło
WIDTHS = dict(notatka=1100, nagrywanie=1200, ramki=600, sciaga=720, fiszki=720, egzamin=600, test=600, zapytaj=720, ai=720)
NARROW = 400


# ============================================================ drobiazgi
def fill(s, **kw):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(kw[m.group(1)]), s)


def nb(s, lang):
    """Twarde spacje w tekście (poza znacznikami): jednoliterowe słowa, jednostki, półpauzy, nazwy z numerem."""
    def one(t):
        if lang == "pl":
            for _ in range(2):
                t = re.sub(r"(?<![\w-])([aiouwzAIOUWZ]) (?=\S)", "\\1\u00a0", t)
            t = re.sub(r"\b(ok|np)\. ", "\\1.\u00a0", t)
        t = t.replace("Qwen3-VL", "Qwen3\u2011VL").replace("GPL-3.0", "GPL\u20113.0")
        t = re.sub(r" –", "\u00a0–", t)
        t = re.sub(r"(\d) (GB|MB|px|s|dni|dniach)\b", "\\1\u00a0\\2", t)
        return re.sub(r"\b(Windows|macOS|Microsoft|Pobierz na) (?=\d|Store|Maca|Windows)", "\\1\u00a0", t)
    return "".join(p if p.startswith("<") else one(p) for p in re.split(r"(<[^>]+>)", s))


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\u00a0", " ")


def esc(s):
    return html.escape(s, quote=True)


def minify_css(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"\s+", " ", s)
    return re.sub(r" ?([{};,>]) ?", r"\1", s).replace(";}", "}").strip()


def minify_js(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return "\n".join(x.strip() for x in s.splitlines() if x.strip()) + "\n"


def write(rel, data):
    p = DOCS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


# ============================================================ obrazy
def img_name(lang, name, size, theme, x, ext="webp"):
    return f"img/{lang}/{name}{'-telefon' if size == 'narrow' else ''}{'-ciemny' if theme == 'dark' else ''}{'@2x' if x == 2 else ''}.{ext}"


def size_of(lang, name, size):
    """(szerokość 1x, wysokość 1x) po przeskalowaniu."""
    from PIL import Image
    with Image.open(SRC / "img" / f"{lang}-{name}-{size}-light.webp") as im:
        w = NARROW if size == "narrow" else WIDTHS[name]
        return w, round(im.height * w / im.width)


def _make(job):
    from PIL import Image
    lang, name, size, theme = job
    im = Image.open(SRC / "img" / f"{lang}-{name}-{size}-{theme}.webp").convert("RGB")
    w, h = size_of(lang, name, size)
    for x in (1, 2):
        ww = min(w * x, im.width)
        hh = round(im.height * ww / im.width) if x == 2 else h
        o = im.resize((ww, hh), Image.LANCZOS)
        o.save(DOCS / img_name(lang, name, size, theme, x), quality=84 if x == 1 else 76, method=6)
        if x == 1 and size == "wide" and theme == "light":
            o.save(DOCS / img_name(lang, name, size, theme, 1, "jpg"), quality=84, subsampling=0, optimize=True, progressive=True)


def images():
    shutil.rmtree(DOCS / "img", ignore_errors=True)
    for lang in ("pl", "en"):
        (DOCS / "img" / lang).mkdir(parents=True)
    jobs = [(lang, n, s, t) for lang in ("pl", "en") for n in WIDTHS for s in ("wide", "narrow") for t in ("light", "dark")]
    with ProcessPoolExecutor() as ex:
        list(ex.map(_make, jobs))


def icons():
    from PIL import Image
    logo = Image.open(SRC / "logo.png").convert("RGBA")

    def png(name, n, bg=None, pad=0):
        im = logo.resize((n - 2 * pad, n - 2 * pad), Image.LANCZOS)
        if bg:
            c = Image.new("RGBA", (n, n), bg)
            c.alpha_composite(im, (pad, pad))
            im = c.convert("RGB")
        im.save(DOCS / name, optimize=True)
    png("logo-64.png", 64)
    png("icon-192.png", 192)
    png("icon-512.png", 512)
    png("apple-touch-icon.png", 180, "#F4F1EA", 14)
    logo.resize((48, 48), Image.LANCZOS).save(DOCS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])


def og(t, base):
    """Grafika 1200×630 do udostępnień: hasło, zakreślacz, fala dźwięku przechodząca w notatkę."""
    from PIL import Image, ImageDraw, ImageFont
    S, L = 2, LIGHT
    ttf = APP / "ui" / "fonts"
    font = lambda f, px: ImageFont.truetype(str(ttf / f"{f}.ttf"), px * S)
    im = Image.new("RGB", (1200 * S, 630 * S), L["bg"])
    d = ImageDraw.Draw(im)
    # okno z notatką, ucięte prawą i dolną krawędzią
    note = Image.open(SRC / "img" / f"{t['lang']}-notatka-wide-light.webp").convert("RGB")
    nx, ny, nw = 690 * S, 92 * S, 900 * S
    note = note.resize((nw, round(note.height * nw / note.width)), Image.LANCZOS)
    yhl = ny + round(note.height * .709)
    d.rounded_rectangle((nx - 9 * S, ny - 9 * S, nx + nw, ny + note.height + 9 * S), 18 * S, L["side"], L["line2"], S)
    m = Image.new("L", note.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, nw + 40, note.height), 10 * S, 255)
    im.paste(note, (nx, ny), m)
    d.rectangle((nx, yhl - 7 * S, nx + round(nw * .179), yhl + 7 * S), L["mark"])
    # fala
    for i, h in enumerate(bars(98)):
        x = nx - 14 * S - i * 7 * S
        if x < 0:
            break
        c = L["markLine"] if i < 16 else L["ink3"]
        d.rounded_rectangle((x - 1.5 * S, yhl - h * S, x + 1.5 * S, yhl + h * S), 1.5 * S, c)
    # tekst
    logo = Image.open(SRC / "logo.png").convert("RGBA").resize((56 * S, 56 * S), Image.LANCZOS)
    im.paste(logo, (60 * S, 56 * S), logo)
    d.text((130 * S, 84 * S), "SlideScribe", L["ink"], font("Fraunces-SemiBold", 32), anchor="lm")
    f = font("Fraunces-SemiBold", 62)
    y = 208
    lines = [(t["og_l1"], "")] + [((t["og_l2"] + " ") if i == 0 and t["og_l2"] else "", w) for i, w in enumerate(t["og_mark"])]
    for pre, hl in lines:
        x0 = 60 * S + d.textlength(pre, f)
        if hl:
            d.rectangle((x0 - 3 * S, (y - 2) * S, x0 + d.textlength(hl, f) + 3 * S, (y + 22) * S), L["mark"])
        d.text((60 * S, y * S), pre + hl, L["ink"], f, anchor="lm")
        y += 72
    d.text((60 * S, 430 * S), t["og_kicker"], L["accentText"], font("Inter-SemiBold", 25), anchor="lm")
    d.text((60 * S, 584 * S), t["og_foot"], L["ink2"], font("Inter-Regular", 23), anchor="lm")
    im = im.resize((1200, 630), Image.LANCZOS)
    (DOCS / "og").mkdir(exist_ok=True)
    im.save(DOCS / "og" / f"slidescribe-{t['lang']}.png", optimize=True)


# ============================================================ klocki HTML
def bars(n):
    """Połowy wysokości słupków fali (px), od okna w lewo: przy oknie równa kreska jak zakreślacz, dalej mowa."""
    out = []
    for i in range(n):
        speech = 4 + 20 * abs(math.sin(i * .37) * math.cos(i * .113 + .6)) * (.55 + .45 * (((i * 7919) % 13) / 12))
        k = min(1, max(0, (i - 5) / 22))
        out.append(round(6 * (1 - k) + speech * k, 1))
    return out


def wave():
    p = "".join(f"M{1395 - i * 7} {28 - round(h)}v{2 * round(h)}" for i, h in enumerate(bars(199)))
    return ('<svg class="wave" viewBox="0 0 1400 56" preserveAspectRatio="xMaxYMid slice" aria-hidden="true"><defs><linearGradient id="w" gradientUnits="userSpaceOnUse" '
            'x1="1100" x2="1340" y1="0" y2="0"><stop offset="0" style="stop-color:var(--ink3)"/><stop offset="1" style="stop-color:var(--markLine)"/></linearGradient></defs>'
            f'<path stroke="url(#w)" d="{p}"/></svg>')


def picture(t, root, name, alt, lazy=True, tail=""):
    lang = t["lang"]
    nw, nh = size_of(lang, name, "narrow")
    w, h = size_of(lang, name, "wide")
    u = lambda size, theme, x, ext="webp": root + img_name(lang, name, size, theme, x, ext)
    src = lambda size, theme, media, ww, hh: (f'<source{" data-dark" if theme == "dark" else ""}{f" media={chr(34)}{media}{chr(34)}" if media else ""} type="image/webp" '
                                              f'srcset="{u(size, theme, 1)}, {u(size, theme, 2)} 2x"' + (f' width="{ww}" height="{hh}">' if size == "narrow" else ">"))
    phone, dark = "(max-width: 699px)", "(prefers-color-scheme: dark)"
    return (f'<a class="win" href="{u("wide", "light", 2)}" title="{esc(t["zoom"])}"><picture>'
            + src("narrow", "dark", f"{phone} and {dark}", nw, nh) + src("narrow", "light", phone, nw, nh)
            + src("wide", "dark", dark, w, h) + src("wide", "light", "", w, h)
            + f'<img src="{u("wide", "light", 1, "jpg")}" alt="{esc(alt)}" width="{w}" height="{h}"' + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"')
            + f'></picture>{tail}</a>')


def figure(t, root, name, alt, cap):
    return f'<figure>{picture(t, root, name, alt)}<figcaption>{cap}</figcaption></figure>'


ARROW = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3v9m-4-3.6 4 4 4-4M4 16.5h12"/></svg>'   # kreska: .btn svg w critical.css


def download(t):
    """(główny przycisk z opisem, linie drugorzędne) – w hero dzieli je fala dźwięku."""
    latest = f"{GH}/releases/latest"
    zipa = f'<a href="{latest}" data-zip>{t["zip_link"]}</a><span data-zipinfo></span>'
    store = f'<a href="{STORE}">{t["store_link"]}</a>'
    if STORE_PRIMARY:
        win = f'<a class="btn" href="{STORE}">{ARROW}{t["store_btn"]}</a><p>{t["store_meta"]}</p>', t["store_alt"].format(zip=zipa)
    else:
        win = f'<a class="btn" href="{latest}" data-zip>{ARROW}{t["zip_btn"]}</a><p data-zipmeta aria-live="polite">{t["zip_meta"]}</p>', t["zip_alt"].format(store=store)
    mac = f'<a class="btn" href="{latest}" data-dmg>{ARROW}<span data-dmgtext>{t["mac_btn"]}</span></a><p data-dmgmeta aria-live="polite">{t["mac_meta"]}</p>', t["mac_alt"]
    phone = (f'<button class="btn" type="button" data-share>{t["phone_btn"]}</button><p data-sharemeta aria-live="polite">{t["phone_meta"]}</p>',
             f'{t["phone_links"]} <span class="nw">{store},</span> <span class="nw"><a href="{latest}" data-zip>.zip</a>,</span> <a href="{latest}" data-dmg>.dmg</a>')
    v = [("win", win), ("mac", mac), ("phone", phone)]
    main = '<div class="dl" data-dl>' + "".join(f'<div data-for="{k}">{a}</div>' for k, (a, _) in v) + "</div>"
    more = ('<div class="dl m">' + "".join(f'<p data-for="{k}">{b}</p>' for k, (_, b) in v) + f'<p class="linux">{t["linux"]}</p>'
            f'<p class="others">{t["others"]} <a class="o-mac" href="{latest}" data-set="mac">Mac</a><a class="o-win" href="{latest}" data-set="win">Windows</a>'
            f'<a href="{GH}/releases">{t["all_versions"]}</a></p><noscript><p>{t["noscript"].format(releases=GH + "/releases")}</p></noscript></div>')
    return main, more


def table(cls, caption, head, rows):
    r = lambda role: f' role="{role}"'
    h = "".join(f'<th scope="col"{r("columnheader")}>{x}</th>' for x in head)
    b = "".join(f'<tr{r("row")}><th scope="row"{r("rowheader")}>{row[0]}</th>'
                + "".join(f'<td{r("cell")} data-label="{esc(plain(head[i + 1]))}">{c}</td>' for i, c in enumerate(row[1:])) + "</tr>" for row in rows)
    return (f'<table class="tb {cls}"{r("table")}><caption>{caption}</caption><thead{r("rowgroup")}><tr{r("row")}>{h}</tr></thead><tbody{r("rowgroup")}>{b}</tbody></table>')


def home_main(t, root):
    ico = {0: '<path d="M2.5 3.5h15v10h-15zM7 17h6M10 13.5V17"/>', 1: '<path d="M6 15.5a3.7 3.7 0 0 1-.4-7.4 4.7 4.7 0 0 1 9-.4 3.9 3.9 0 0 1-.6 7.8z"/>'}
    svg = lambda i: f'<svg width="22" height="22" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true">{ico[i]}</svg>'
    feats = []
    layout = ["full", "txt tall", "txt flip", "txt", "full", "txt flip"]
    for f, cls in zip(t["features"], layout):
        shots = "".join(figure(t, root, *s) for s in f["shots"])
        if len(f["shots"]) > 1:
            shots = f'<div class="pair">{shots}</div>'
        words = f'<h3>{f["h"]}</h3>' + "".join(f"<p>{p}</p>" for p in f["p"]) + '<ul class="rule">' + "".join(f"<li>{x}</li>" for x in f["li"]) + "</ul>"
        feats.append(f'<article class="f {cls}" id="{f["id"]}"><div class="words">{words}</div>{shots}</article>')
    order = ["store", "zip", "mac"] if STORE_PRIMARY else ["zip", "store", "mac"]
    inst = []
    for k in order:
        h, steps, warn = t["inst"][k]
        w = f'<div class="waz"><span class="t">{t["important"]}</span>{warn}</div>' if warn else ""
        inst.append(f'<div><h3>{h}</h3><ol>{"".join(f"<li><span>{s}</span></li>" for s in steps)}</ol>{w}</div>')
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    cta = lambda c: f'<div class="cta"><p><b>{c[0]}</b> {c[1]}</p><a class="btn" href="#pobierz">{ARROW}{t["cta_btn"]}</a></div>'
    links = lambda s: s.replace("{root}", root)
    return fill((SRC / "templates" / "home.html").read_text("utf-8"),
        **{k: t[k] for k in ("kicker", "h1", "lead", "lead2", "said_who", "said", "facts_label", "how_h", "how_note", "feat_h", "feat_lead", "more_h", "ai_h", "ai_lead",
                             "ai_lead2", "priv_h", "priv_link", "req_h", "req_lead", "req_none", "inst_h", "inst_lead", "inst_small", "faq_h", "prof_note")},
        faq_more=links(t["faq_more"]).replace("{repo}", GH), cta=cta(t["cta"]), cta_end=cta(t["cta_end"]),
        dl=download(t)[0], dl2=download(t)[1], wave=wave(), hero=picture(t, root, "notatka", t["hero_alt"], lazy=False, tail='<span class="tail"></span>'),
        css=f'<link rel="stylesheet" href="{root}assets/site.css?v={CSSV}">',
        facts=li(t["facts"]), how="".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["how"]), features="\n".join(feats), more=links(li(t["more"])),
        ai_shot=figure(t, root, "ai", t["ai_alt"], t["ai_cap"]),
        cmp=table("cmp", t["cmp_caption"], [f'<span class="vh">{t["cmp_corner"]}</span>'] + [svg(i) + x for i, x in enumerate(t["cmp_head"])], t["cmp"]),
        ai_small="".join(f'<p class="small">{links(x)}</p>' for x in t["ai_small"]),
        privhref=root + "prywatnosc.html" + ("#en" if t["lang"] == "en" else ""), priv="".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["priv"]),
        req="".join(f'<div><h3>{a}</h3><ul class="rule">{li(b)}</ul></div>' for a, b in t["req"]), prof=table("prof", t["prof_caption"], t["prof_head"], [(*r[:3], r[3].replace(" / ", " /<br>")) for r in t["prof"]]),
        inst="".join(inst), faq="".join(f'<details{" open" if i < 2 else ""}><summary><h3>{q}</h3></summary><p>{a}</p></details>' for i, (q, a) in enumerate(t["faq"])))


# ============================================================ dane strukturalne i <head>
def person():
    return {"@type": "Person", "@id": PERSON, "name": "Wiktor Wystrychowski", "url": "https://www.wystrychowski.pl/",
            "sameAs": ["https://github.com/wikingowiec", "https://www.linkedin.com/in/wystrychowski/"]}


def website():
    return {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "SlideScribe", "alternateName": ["Wykłady", "SlideScribe – notatki z wykładów"],
            "inLanguage": ["pl", "en"], "publisher": {"@id": PERSON}}


def ld_home(t, url):
    # Uwaga: bez ocen (aggregateRating/review) Google nie pokaże wyniku rozszerzonego dla aplikacji, a wyników FAQ nie
    # pokazuje od maja 2026. Znaczniki opisują stronę maszynom – ocen nie dopisujemy, bo ich nie ma.
    lang, app = t["lang"], BASE + "#app"
    return [person(), website(),
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": t["title"], "description": t["description"], "inLanguage": lang,
         "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": app}, "dateModified": UPDATED},
        {"@type": "SoftwareApplication", "@id": app, "name": "SlideScribe", "alternateName": "Wykłady", "description": t["ld_app_desc"], "url": url,
         "applicationCategory": "EducationalApplication", "operatingSystem": t["ld_os"], "inLanguage": ["pl", "en"], "isAccessibleForFree": True,
         "license": f"{GH}/blob/main/LICENSE", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "PLN", "availability": "https://schema.org/InStock"},
         "installUrl": STORE if STORE_PRIMARY else f"{GH}/releases/latest", "downloadUrl": f"{GH}/releases/latest",
         "softwareHelp": {"@type": "CreativeWork", "url": BASE + "poradnik.html"}, "storageRequirements": t["ld_storage"], "featureList": t["ld_features"],
         "screenshot": [BASE + img_name(lang, n, "wide", "light", 1, "jpg") for n in ("notatka", "nagrywanie", "fiszki")],
         "image": f"{BASE}og/slidescribe-{lang}.png", "author": {"@id": PERSON}, "publisher": {"@id": PERSON}, "sameAs": [GH, STORE]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang,
         "mainEntity": [{"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in t["faq"]]}]


def ld_sub(title, desc, url, crumb, lang):
    return [person(), website(),
            {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": lang,
             "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#app"}, "dateModified": UPDATED},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "SlideScribe", "item": BASE},
                                                            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}]


def meta_tags(t, title, desc, url, alternates, og_title=None, og_desc=None):
    og_title, og_desc, image = og_title or title, og_desc or desc, f"{BASE}og/slidescribe-{t['lang']}.png"
    m = [f'<meta name="description" content="{esc(desc)}">', f'<link rel="canonical" href="{url}">']
    m += [f'<link rel="alternate" hreflang="{a}" href="{u}">' for a, u in alternates]
    pr = [("og:type", "website"), ("og:site_name", "SlideScribe"), ("og:locale", t["locale"]), ("og:locale:alternate", t["locale_alt"]), ("og:url", url), ("og:title", og_title),
          ("og:description", og_desc), ("og:image", image), ("og:image:width", "1200"), ("og:image:height", "630"), ("og:image:alt", t["og_alt"])]
    m += [f'<meta property="{k}" content="{esc(v)}">' for k, v in pr]
    m += [f'<meta name="{k}" content="{esc(v)}">' for k, v in (("twitter:card", "summary_large_image"), ("twitter:title", og_title), ("twitter:description", og_desc), ("twitter:image", image))]
    return "\n".join(m)


ALT = lambda: [("pl", BASE), ("en", BASE + "en/"), ("x-default", BASE + "en/")]


def page(t, title, meta, main, root, ld=None, home=None, is_home=False, cfg=False):
    """root – przedrostek do katalogu głównego strony ("", "../" albo ścieżka bezwzględna na 404)."""
    lang = t["lang"]
    home = home if home is not None else ("./" if is_home else root + ("en/" if lang == "en" else "") or "./")
    at = "" if is_home else home                              # kotwice sekcji na stronie głównej
    other = root + (("en/" if lang == "pl" else "") or ("./" if not root else ""))
    tokens = lambda d: "".join(f"--{k}:{v};" for k, v in d.items())
    critical = (SRC / "critical.css").read_text("utf-8").replace("{{light}}", tokens(LIGHT)).replace("{{dark}}", tokens(DARK)).replace("{{root}}", root)
    link = lambda s: s.replace("{repo}", GH).replace("{root}", root).replace("{home}", at)
    foot = "".join(f'<div><h2>{h}</h2>' + (f"<p>{p}</p>" if p else "") + "<ul>" + "".join(f'<li><a href="{link(u)}">{x}</a></li>' for u, x in ls) + "</ul></div>" for h, p, ls in t["foot"])
    ldjson = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, separators=(",", ":"))}</script>' if ld else ""
    data = {"repo": REPO, "t": {k: v for k, v in t["js"].items()}}
    out = fill((SRC / "templates" / "base.html").read_text("utf-8"), lang=lang, title=esc(title), meta=meta, root=root, home=home,
        headjs=(SRC / "head.js").read_text("utf-8").strip().replace("\n", ""), critical=minify_css(critical),
        csshead="" if is_home else f'<link rel="stylesheet" href="{root}assets/site.css?v={CSSV}">\n', ld=ldjson, skip=t["skip"],
        suggest=f'<p class="suggest" lang="{t["other_code"]}"><a href="{other}" hreflang="{t["other_code"]}">{t["suggest"]}</a></p>' if is_home else "",
        nav_label=t["nav_label"], nav="".join(f'<a href="{at}#{i}">{x}</a>' for i, x in t["nav"]),
        langlink=f'<a class="lang" href="{other}" lang="{t["other_code"]}" hreflang="{t["other_code"]}"><span class="l">{t["other_lang"]}</span><span class="s">{t["other_short"]}</span></a>',
        to_dark=t["to_dark"], to_light=t["to_light"], gethref=f"{at}#pobierz", download=t["download"], main=main, foot=foot, foot_small=t["foot_small"], jsv=JSV,
        cfg=f'<script type="application/json" id="cfg">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>\n' if cfg else "")
    head, body = out.split("<body>", 1)
    keep = re.split(r"(<script.*?</script>)", body, flags=re.S)
    return head + "<body>" + "".join(x if x.startswith("<script") else nb(x, lang) for x in keep)


# ============================================================ poradnik: mały konwerter Markdown -> HTML
def slug(s):
    s = re.sub(r"[`*]", "", s).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", s))


def inline(s):
    codes = []
    s = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{guide_link(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*\s][^*]*)\*", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{html.escape(codes[int(m.group(1))], quote=False)}</code>", s)


def guide_link(u):
    return "./#pobierz" if re.match(r"https://(wikingowiec\.github\.io/Notatki-z-wykladow|slidescribe\.wystrychowski\.pl)/?$", u) else html.escape(u)


def markdown(lines):
    """Nagłówki, akapity, listy zagnieżdżone, tabele, linie – tyle, ile używa PORADNIK.md."""
    out, i = [], 0
    item = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")
    while i < len(lines):
        s = lines[i]
        if not s.strip():
            i += 1
        elif m := re.match(r"^(#+) (.+)$", s):
            n = len(m.group(1))
            out.append(f'<h{n} id="{slug(m.group(2))}">{inline(m.group(2))}</h{n}>' if n > 1 else f"<h1>{inline(m.group(2))}</h1>")
            i += 1
        elif re.match(r"^---+$", s):
            out.append("<hr>")
            i += 1
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([inline(c.strip()) for c in re.split(r"(?<!\\)\|", lines[i].strip().strip("|"))])
                i += 1
            head, body = rows[0], rows[2:]
            r = lambda x: f' role="{x}"'
            out.append(f'<table class="tb"{r("table")}><thead{r("rowgroup")}><tr{r("row")}>' + "".join(f'<th scope="col"{r("columnheader")}>{c}</th>' for c in head) + f'</tr></thead><tbody{r("rowgroup")}>'
                       + "".join(f'<tr{r("row")}>' + "".join(f'<td{r("cell")} data-label="{esc(plain(head[k]))}">{c}</td>' for k, c in enumerate(row)) + "</tr>" for row in body) + "</tbody></table>")
        elif m := item.match(s):
            indent, tag, items = len(m.group(1)), "ol" if m.group(2)[0].isdigit() else "ul", []
            while i < len(lines):
                m = item.match(lines[i])
                if m and len(m.group(1)) == indent and (m.group(2)[0].isdigit()) == (tag == "ol"):
                    items.append([m.group(3)])
                    pad = len(lines[i]) - len(m.group(3))
                elif lines[i].strip() and len(lines[i]) - len(lines[i].lstrip()) > indent:
                    items[-1].append(lines[i][min(pad, len(lines[i]) - len(lines[i].lstrip())):])
                elif not lines[i].strip() and i + 1 < len(lines) and (lines[i + 1].startswith(" " * (indent + 1)) and lines[i + 1].strip()):
                    items[-1].append("")
                else:
                    break
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(it[0])}{markdown(it[1:])}</li>" for it in items) + f"</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#+ |---+$|\|)", lines[i]) and not item.match(lines[i]):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def crumbs(home, name):
    return f'<nav aria-label="Okruszki"><ol class="crumbs"><li><a href="{home}">SlideScribe</a></li><li aria-current="page">{name}</li></ol></nav>'


# ============================================================ całość
def build(no_images=False):
    global CSSV, JSV
    t0 = {"pl": PL, "en": EN}
    if not no_images:
        images()
    for d in ("assets", "fonts", "og", "en"):
        shutil.rmtree(DOCS / d, ignore_errors=True)
    icons()
    for f in sorted((SRC / "fonts").iterdir()):
        write(f"fonts/{f.name}", f.read_bytes())
    css, js = minify_css((SRC / "site.css").read_text("utf-8")), minify_js((SRC / "site.js").read_text("utf-8"))
    CSSV, JSV = (hashlib.sha256(x.encode()).hexdigest()[:8] for x in (css, js))
    write("assets/site.css", css)
    write("assets/site.js", js)

    for lang, t in t0.items():
        og(t, BASE)
        root, url = ("../", BASE + "en/") if lang == "en" else ("", BASE)
        write(("en/" if lang == "en" else "") + "index.html",
              page(t, t["title"], meta_tags(t, t["title"], t["description"], url, ALT(), t["og_title"], t["og_description"]), home_main(t, root), root, ld_home(t, url), is_home=True, cfg=True))

    # polityka prywatności: treść z src/prywatnosc.body.html bez zmian, adres bez zmian
    title, name = "SlideScribe – polityka prywatności / Privacy policy", "Polityka prywatności"
    desc = "Polityka prywatności SlideScribe: nagranie dźwięku nigdy nie opuszcza komputera, a AI w chmurze działa tylko po Twojej zgodzie. Privacy policy in English below."
    url = BASE + "prywatnosc.html"
    body = f'<div class="wrap doc">{crumbs("./", name)}<div class="prose">{(SRC / "prywatnosc.body.html").read_text("utf-8")}</div></div>'
    write("prywatnosc.html", page(PL, title, meta_tags(PL, title, desc, url, []), body, "", ld_sub(title, desc, url, name, ["pl", "en"])))

    # poradnik z docs/PORADNIK.md
    title, name = "Poradnik SlideScribe – nagrywanie, notatki, fiszki", "Poradnik"
    desc = "Jak nagrać wykład z Teams albo mikrofonu, dodać nagranie z telefonu, robić notatki, fiszki i egzamin próbny w SlideScribe. Krok po kroku."
    url = BASE + "poradnik.html"
    md = markdown((DOCS / "PORADNIK.md").read_text("utf-8").splitlines()).replace("<h1>Poradnik</h1>", "")
    toc = "".join(f'<a href="#{i}">{x}</a>' for i, x in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', md))
    body = (f'<div class="wrap doc">{crumbs("./", name)}<h1>Poradnik SlideScribe</h1><div class="withtoc"><details class="toc" open><summary>Spis treści</summary><nav aria-label="Spis treści">{toc}</nav></details><script>if(innerWidth<960)document.querySelector(".toc").open=false</script>'
            f'<div class="prose"><p class="lead">W wersji z GitHuba aplikacja nazywa się „Wykłady” – to ten sam program.</p>{md}</div></div></div>')
    write("poradnik.html", page(PL, title, meta_tags(PL, title, desc, url, [("pl", url)]), body, "", ld_sub(title, desc, url, name, "pl")))

    # 404: GitHub Pages podaje ją pod dowolnym adresem, więc ścieżki liczone od korzenia domeny
    path = urlparse(BASE).path
    body = (f'<div class="wrap nf"><h1>Nie ma takiej strony</h1><p class="sub">Być może adres się zmienił. Wróć na stronę główną SlideScribe.</p><a class="btn" href="{path}">Strona główna</a>'
            f'<div lang="en"><p class="sub">This page doesn’t exist. The address may have changed. <a href="{path}en/">Head back to the SlideScribe home page</a>.</p></div></div>')
    write("404.html", page(PL, "Nie ma takiej strony – SlideScribe", '<meta name="robots" content="noindex">', body, path, home=path))

    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{u}"/>' for a, u in ALT())
    urls = [(BASE, alt), (BASE + "en/", alt), (BASE + "poradnik.html", ""), (BASE + "prywatnosc.html", "")]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(f"<url><loc>{u}</loc><lastmod>{UPDATED}</lastmod>{a}</url>\n" for u, a in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    write("manifest.webmanifest", json.dumps({"name": "SlideScribe", "short_name": "SlideScribe", "description": PL["description"], "lang": "pl", "start_url": "./", "display": "browser",
          "background_color": "#F4F1EA", "theme_color": "#F4F1EA", "icons": [{"src": f"icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]}, ensure_ascii=False, indent=1) + "\n")
    write(".nojekyll", b"")
    host = urlparse(BASE).hostname
    (DOCS / "CNAME").unlink(missing_ok=True)
    if not host.endswith(".github.io"):
        write("CNAME", host + "\n")

    if '[pokaż w notatce]' in (APP / "cheatsheet.py").read_text("utf-8"):
        print("UWAGA: angielska Ściąga w aplikacji ma jeszcze polskie etykiety (app/cheatsheet.py), a zrzut na /en/ pokazuje angielskie. Popraw aplikację przed publikacją.")
    print(f"docs/ zbudowane dla {BASE} (główny przycisk na Windowsie: {'Microsoft Store' if STORE_PRIMARY else '.zip z GitHuba'})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default=BASE, help="adres strony, z ukośnikiem na końcu")
    ap.add_argument("--bez-obrazow", action="store_true", help="nie przeliczaj zrzutów w docs/img")
    a = ap.parse_args()
    if not re.fullmatch(r"https://[^/\s]+/(?:[^\s?#]+/)?", a.base):
        sys.exit("--base musi zaczynać się od https:// i kończyć ukośnikiem")
    BASE = a.base
    build(a.bez_obrazow)
