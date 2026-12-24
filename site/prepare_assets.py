#!/usr/bin/env python3
"""Jednorazowe przygotowanie źródeł strony (uruchamiasz TYLKO po zmianie zrzutów albo czcionek).

    python3 prepare_assets.py zrzuty KATALOG   # kadruje zrzuty @2x -> src/img/*.webp (bezstratnie)
    python3 prepare_assets.py czcionki         # TTF aplikacji -> src/fonts/*.woff2 (pip install fonttools brotli)

KATALOG zawiera podkatalogi z plikami {pl,en}/@2x/zNN-nazwa.png:
    shots/               okno 1920×1080, motyw jasny        shots-dark/          to samo, motyw ciemny
    shots-narrow-light/  okno 600 px (na telefony), jasny   shots-narrow-dark/   okno 600 px, ciemny
Zwykłe budowanie strony (build_site.py) tego nie potrzebuje.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"

# nazwa: (plik, kadr szeroki, kadr wąski) – współrzędne w px zrzutu 1x (x0, y0, x1, y1);
# słownik {pl, en}, gdy ekran ma w obu językach inną wysokość
CROPS = {
    "notatka":    ("z01-notatka", (555, 10, 1920, 900), (84, 284, 580, 1034)),
    "nagrywanie": ("z02-nagrywanie", (250, 8, 1910, 1072), (84, 166, 592, 1000)),
    "ramki":      ("z03-kartka", (190, 4, 1010, 896), (84, 284, 580, 928)),
    "sciaga":     ("z04-sciaga", (796, 214, 1656, 944), (84, 324, 580, 922)),
    "fiszki":     ("z05-fiszki", (858, 250, 1680, 732), (84, 330, 592, 784)),
    "egzamin":    ("z06-egzamin", (628, 100, 1532, 752), (78, 92, 594, 754)),
    "test":       ("z07-test", (628, 352, 1532, 1004), {"pl": (84, 478, 580, 1106), "en": (84, 447, 580, 1075)}),
    "zapytaj":    ("z08-zapytaj", (820, 162, 1660, 832), (78, 286, 594, 1086)),
    "ai":         ("z09-ai", (712, 138, 1438, 351), (78, 128, 594, 496)),
}


def shots(root):
    from PIL import Image
    out = SRC / "img"
    out.mkdir(parents=True, exist_ok=True)
    for lang in ("pl", "en"):
        for name, (f, wide, narrow) in CROPS.items():
            for size, box in (("wide", wide), ("narrow", narrow)):
                box = box[lang] if isinstance(box, dict) else box
                for theme in ("light", "dark"):
                    d = {"widelight": "shots", "widedark": "shots-dark"}.get(size + theme, f"shots-narrow-{theme}")
                    im = Image.open(root / d / lang / "@2x" / f"{f}.png").convert("RGB")
                    im.crop([2 * v for v in box]).save(out / f"{lang}-{name}-{size}-{theme}.webp", lossless=True, method=6)
    print("zrzuty:", len(list(out.glob("*.webp"))), "plików")


def fonts():
    from fontTools import subset
    ttf = HERE.parent / "_internal" / "app" / "ui" / "fonts"
    out = SRC / "fonts"
    out.mkdir(parents=True, exist_ok=True)
    chars = ("U+0020-007E,U+00A0-00FF,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,"
             "U+2010-2015,U+2018-201F,U+2022,U+2026,U+2039-203A,U+20AC,U+2190-2193,U+2212,U+207A,U+2080-2089,U+202F")
    for src, dst in (("Fraunces-SemiBold", "fraunces-600"), ("Inter-Regular", "inter-400"), ("Inter-SemiBold", "inter-600")):
        subset.main([str(ttf / f"{src}.ttf"), f"--unicodes={chars}", "--layout-features=kern,liga,mark,mkmk,ccmp,locl,tnum,calt",
                     "--flavor=woff2", "--no-hinting", f"--output-file={out / (dst + '.woff2')}"])
        print(dst, (out / f"{dst}.woff2").stat().st_size)


if __name__ == "__main__":
    if sys.argv[1:2] == ["zrzuty"] and len(sys.argv) == 3:
        shots(Path(sys.argv[2]))
    elif sys.argv[1:] == ["czcionki"]:
        fonts()
    else:
        sys.exit(__doc__)
