#!/usr/bin/env python3
"""Sprawdza zbudowane docs/: HTML, linki i kotwice, SEO, dane strukturalne, mapę, wagi, kontrast. Kod wyjścia 1 = błędy."""
import argparse, gzip, json, re, sys, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

sys.dont_write_bytecode = True
import build_site as B

ap = argparse.ArgumentParser()
ap.add_argument("--base", default=B.BASE)
BASE, DOCS, bad = ap.parse_args().base, B.DOCS, 0
VOID = {"meta", "link", "img", "source", "br", "hr", "input", "path", "circle", "stop"}


def ok(name, cond, info=""):
    global bad
    if not cond:
        bad += 1
        print("BŁĄD ", name, info)


class P(HTMLParser):
    def __init__(self, s):
        super().__init__(convert_charrefs=True)
        self.tags, self.stack, self.err, self.text, self.ld, self.faq = [], [], [], [], [], []
        self.feed(s)
        if self.stack:
            self.err.append(f"niezamknięte: {self.stack}")

    def handle_starttag(self, t, a):
        self.tags.append((t, dict(a)))
        if len(dict(a)) != len(a):
            self.err.append(f"powtórzony atrybut w <{t}>")
        if t not in VOID:
            self.stack.append(t)

    def handle_startendtag(self, t, a):
        self.tags.append((t, dict(a)))

    def handle_endtag(self, t):
        if not self.stack or self.stack[-1] != t:
            self.err.append(f"</{t}> przy {self.stack[-3:]} w. {self.getpos()}")
        else:
            self.stack.pop()

    def handle_data(self, d):
        if self.stack and self.stack[-1] == "script":
            self.ld.append(d)
        elif self.stack and self.stack[-1] != "style":
            self.text.append(d)


pages = {"index.html": "", "en/index.html": "en/", "prywatnosc.html": "prywatnosc.html", "poradnik.html": "poradnik.html", "404.html": None}
parsed = {f: P((DOCS / f).read_text("utf-8")) for f in pages}
ids = {f: [a["id"] for _, a in p.tags if "id" in a] for f, p in parsed.items()}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\u00a0", " ").replace("\u2011", "-")).strip()
bpath = urlparse(BASE).path

for f, path in pages.items():
    p, url = parsed[f], BASE + (path or "")
    get = lambda t, **k: [a for n, a in p.tags if n == t and all(a.get(x) == v for x, v in k.items())]
    ok(f"{f}: poprawne zagnieżdżenie", not p.err, p.err[:3])
    ok(f"{f}: jeden h1", len(get("h1")) == 1)
    ok(f"{f}: unikalne id", len(ids[f]) == len(set(ids[f])), [i for i in ids[f] if ids[f].count(i) > 1][:4])
    levels = [int(n[1]) for n, _ in p.tags if re.fullmatch(r"h[1-6]", n)]
    ok(f"{f}: poziomy nagłówków", all(b - a <= 1 for a, b in zip(levels, levels[1:])), levels)
    for a in get("img"):
        ok(f"{f}: img", all(k in a for k in ("alt", "width", "height", "src")), a)
    for a in get("button"):
        ok(f"{f}: button type", a.get("type") == "button")
    # zasoby: tylko własne i względne
    res = [a.get("src") for n, a in p.tags if n in ("img", "script") and a.get("src")] + [u.split()[0] for a in get("source") for u in a["srcset"].split(", ")]
    res += [a["href"] for a in get("link") if a.get("rel") in ("stylesheet", "icon", "preload", "manifest", "apple-touch-icon")]
    res += re.findall(r"url\(([^)#]+)\)", (DOCS / f).read_text("utf-8"))
    for u in res:
        ok(f"{f}: zasób zewnętrzny", not re.match(r"(https?:)?//", u), u)
        q = unquote(urlparse(u).path)
        t = DOCS / q[len(bpath):] if q.startswith("/") else (DOCS / f).parent / q
        ok(f"{f}: zasób istnieje", t.is_file(), u)
    # linki i kotwice
    for a in get("a"):
        u = a.get("href", "")
        ok(f"{f}: link bez href", u, a)
        if re.match(r"(https?:|mailto:)", u):
            ok(f"{f}: link wewnętrzny bezwzględny", not u.startswith(BASE), u)
            continue
        q, _, h = u.partition("#")
        t = f if not q else urljoin("http://x/" + f, q)[9:] if not q.startswith("/") else q[len(bpath):]
        t = t + "index.html" if t == "" or t.endswith("/") else t
        ok(f"{f}: cel linku", (DOCS / t).is_file(), u)
        ok(f"{f}: kotwica", not h or h in ids.get(t, []), u)
    if path is None:
        ok("404: noindex", get("meta", name="robots", content="noindex"))
        continue
    # SEO
    title = re.search(r"<title>(.*?)</title>", (DOCS / f).read_text("utf-8")).group(1)
    desc = get("meta", name="description")[0]["content"]
    ok(f"{f}: długość title", 30 <= len(title) <= 60, len(title))
    ok(f"{f}: długość description", 110 <= len(desc) <= 165, len(desc))
    ok(f"{f}: canonical", [a["href"] for a in get("link", rel="canonical")] == [url])
    ok(f"{f}: og:url", get("meta", property="og:url")[0]["content"] == url)
    og = get("meta", property="og:image")[0]["content"]
    ok(f"{f}: og:image", og.startswith(BASE) and (DOCS / og[len(BASE):]).is_file(), og)
    # dane strukturalne
    ld = [json.loads(x) for x in p.ld if '"@context"' in x]
    g = {x["@type"]: x for x in ld[0]["@graph"]}
    need = {"index": ("Person", "WebSite", "WebPage", "SoftwareApplication", "FAQPage")}.get(Path(f).stem, ("Person", "WebSite", "WebPage", "BreadcrumbList"))
    ok(f"{f}: typy JSON-LD", set(need) == set(g), list(g))
    ok(f"{f}: bez ocen", not re.search("aggregateRating|reviewRating|\"review\"", json.dumps(ld)))
    if "SoftwareApplication" in g:
        s = g["SoftwareApplication"]
        ok(f"{f}: SoftwareApplication", s["offers"]["price"] == "0" and all(k in s for k in ("name", "operatingSystem", "applicationCategory", "license", "author", "downloadUrl", "image")))
        for u in s["screenshot"]:
            ok(f"{f}: zrzut w JSON-LD", u.startswith(BASE) and (DOCS / u[len(BASE):]).is_file(), u)
        body = norm("".join(p.text))
        qs = g["FAQPage"]["mainEntity"]
        ok(f"{f}: 10 pytań", len(qs) == 10)
        for q in qs:
            ok(f"{f}: FAQ jak na stronie", norm(q["name"]) in body and norm(q["acceptedAnswer"]["text"]) in body, q["name"])

alt = {f: {a["hreflang"]: a["href"] for n, a in parsed[f].tags if n == "link" and "hreflang" in a} for f in ("index.html", "en/index.html")}
ok("hreflang wzajemne", alt["index.html"] == alt["en/index.html"] == {"pl": BASE, "en": BASE + "en/", "x-default": BASE + "en/"}, alt)
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
urls = ET.parse(DOCS / "sitemap.xml").getroot().findall("s:url", ns)
ok("sitemap: adresy", {u.find("s:loc", ns).text for u in urls} == {BASE + p for p in pages.values() if p is not None})
ok("sitemap: lastmod i hreflang", all(re.fullmatch(r"\d{4}-\d\d-\d\d", u.find("s:lastmod", ns).text) for u in urls) and sum(len(u.findall("x:link", ns)) for u in urls) == 6)
ok("robots", f"Sitemap: {BASE}sitemap.xml" in (DOCS / "robots.txt").read_text())
gh = urlparse(BASE).hostname.endswith("github.io")
ok("CNAME", (DOCS / "CNAME").exists() != gh)
for i in json.loads((DOCS / "manifest.webmanifest").read_text("utf-8"))["icons"]:
    ok("manifest: ikona", (DOCS / i["src"]).is_file())

# wagi
kb = lambda f: (DOCS / f).stat().st_size / 1000
gz = lambda f: len(gzip.compress((DOCS / f).read_bytes(), 9)) / 1000
print("\nWaga (kB)            surowo   gzip")
for f in pages:
    ok(f"{f}: < 60 kB", kb(f) < 60, kb(f))
    print(f"  {f:<18}{kb(f):7.1f}{gz(f):7.1f}")
crit = len(re.search(r"<style>(.*?)</style>", (DOCS / "index.html").read_text("utf-8")).group(1)) / 1000
code = kb("assets/site.css") + kb("assets/site.js") + crit
print(f"  CSS+JS {code:18.1f}   (w tym CSS w HTML {crit:.1f})")
ok("CSS+JS < 60 kB", code < 60)
fonts = sum(kb(f"fonts/{x}.woff2") for x in ("fraunces-600", "inter-400", "inter-600"))
for lang, page in (("pl", "index.html"), ("en", "en/index.html")):
    for size in ("wide", "narrow"):
        h = [kb(B.img_name(lang, "notatka", size, "light", x)) for x in (1, 2)]
        ok("hero 1x < 200 kB", h[0] < 200)
        tot = gz(page) + gz("assets/site.css") + gz("assets/site.js") + fonts + kb("logo-64.png")
        print(f"  pierwszy ekran {lang} {'telefon ' if size == 'narrow' else 'komputer'}: hero {h[0]:.0f}/{h[1]:.0f}, razem {tot + h[0]:.0f} (1x) / {tot + h[1]:.0f} (2x)")

# kontrast (WCAG AA 4,5:1)
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


low = 99
for name, t in (("jasny", B.LIGHT), ("ciemny", B.DARK)):
    pairs = [(a, b) for a in ("ink", "ink2", "ink3", "accentText") for b in ("bg", "surface", "side")] + [("ink", "mark"), ("ink", "wazBg"), ("wazText", "wazBg"), ("accentText", "accentSoft"), ("ink2", "surface2")]
    pairs += [("accentInk", x) for x in ("accent", "accentHover", "accentPressed")]
    for a, b in pairs:
        x, y = sorted((lum(t[a]), lum(t[b])), reverse=True)
        r = (x + .05) / (y + .05)
        low = min(low, r)
        ok(f"kontrast {name}: {a} na {b}", r >= 4.5, f"{r:.2f}")
print(f"\nNajniższy kontrast tekstu: {low:.2f}:1")
print("BŁĘDY:", bad)
sys.exit(bool(bad))
