# Strona SlideScribe – źródła

Tu są źródła strony. Wynik trafia do `../docs/` – stamtąd publikuje go GitHub Pages.
Ten folder leży poza `_internal`, więc **nie trafia do paczek .zip i .dmg** ani do użytkowników przez aktualizator.

```
site/
  build_site.py       buduje docs/ (HTML, CSS, JS, obrazy, og, sitemap, robots, manifest, 404)
  check_site.py       sprawdza zbudowane docs/ (HTML, linki, SEO, JSON-LD, wagi, kontrast)
  prepare_assets.py   jednorazowo: kadruje zrzuty aplikacji i przygotowuje czcionki
  src/                teksty (texts_pl.py, texts_en.py), szablony, style, skrypty, obrazy, czcionki
```

`docs/PORADNIK.md` edytujesz ręcznie – `poradnik.html` powstaje z niego przy budowaniu.
Polityka prywatności: `src/prywatnosc.body.html`.

## Budowanie

Potrzebny jest Python 3 i Pillow (`pip install pillow`).

```
cd site
python3 build_site.py                 # całość, GitHub Pages
python3 build_site.py --bez-obrazow   # szybko: same teksty i style (obrazy w docs/img zostają)
python3 check_site.py                 # ma wypisać „BŁĘDY: 0”
```

Po zmianie treści ustaw w `build_site.py` datę `UPDATED` (trafia do sitemap i danych strukturalnych).
Strona główna ma limit 60 kB HTML – `check_site.py` tego pilnuje.

## Własna domena (np. slidescribe.wystrychowski.pl)

1. **DNS** u dostawcy domeny `wystrychowski.pl`: rekord **CNAME** o nazwie `slidescribe` wskazujący na
   `wikingowiec.github.io` (bez nazwy repozytorium). Zmiana DNS może się rozchodzić do 24 godzin.
2. **Zbuduj stronę z nowym adresem** i sprawdź ją z tym samym adresem:
   ```
   python3 build_site.py --base https://slidescribe.wystrychowski.pl/
   python3 check_site.py --base https://slidescribe.wystrychowski.pl/
   ```
   Skrypt wpisuje nowy adres do canonical, hreflang, Open Graph, JSON-LD, sitemap i robots oraz tworzy plik
   `docs/CNAME`. Zatwierdź `docs/` i wypchnij.
3. **GitHub → Settings → Pages → Custom domain**: wpisz `slidescribe.wystrychowski.pl` i zapisz. Gdy GitHub wystawi
   certyfikat (opcja bywa niedostępna do 24 godzin), zaznacz **Enforce HTTPS**.
4. Zalecane przez GitHuba: zweryfikuj domenę na koncie (Settings konta → Pages → Add a domain), żeby nikt inny nie
   mógł jej podpiąć do swojego repozytorium.

Powrót na adres GitHub Pages: `python3 build_site.py` (bez `--base`) – skrypt usuwa `docs/CNAME`; usuń też domenę
w Settings → Pages.

### Co ze starym adresem

Po podpięciu domeny GitHub Pages odpowiada pod starym adresem
`https://wikingowiec.github.io/Notatki-z-wykladow/…` przekierowaniem 301 na nową domenę, z zachowaniem ścieżki.
Dzięki temu adres polityki prywatności wpisany w aplikacji i w Microsoft Store
(`…/Notatki-z-wykladow/prywatnosc.html`) powinien dalej działać.

Uczciwie: **to zachowanie obserwowane w praktyce, ale nieopisane w dokumentacji GitHub Pages** (sprawdzone
24.12.2026 – strony „About custom domains” i „Managing a custom domain” opisują tylko przekierowania między domeną
główną a `www`). GitHub niczego tu nie gwarantuje, więc zaraz po przełączeniu sprawdź:

```
curl -sI https://wikingowiec.github.io/Notatki-z-wykladow/prywatnosc.html | grep -i -E "^HTTP|^location"
```

Oczekiwany wynik: `301` i `location: https://slidescribe.wystrychowski.pl/prywatnosc.html`. Przekierowanie działa
tylko tak długo, jak domena jest podpięta; docelowo warto wpisać nowy adres polityki w Partner Center i w aplikacji.
W Google Search Console dodaj nową domenę jako osobną usługę i prześlij w niej mapę strony.

## Główny przycisk: Microsoft Store albo .zip

W `build_site.py` jest przełącznik:

```python
STORE_PRIMARY = True   # True: główny przycisk na Windowsie = Microsoft Store; False: plik .zip z GitHuba
```

Ustaw `False`, gdy w Sklepie nie ma jeszcze aktualnej wersji, i zbuduj stronę ponownie. Zmienia się główny przycisk
(w hero i w sekcji „Pobierz i zainstaluj”), kolejność instrukcji instalacji i `installUrl` w danych strukturalnych;
Sklep zostaje jako link drugorzędny.

## Dane strukturalne – czego się spodziewać

- `SoftwareApplication`: Google pokazuje wynik rozszerzony tylko wtedy, gdy są oceny (`aggregateRating` albo
  `review`). Strona ich nie ma i nie będzie zmyślać, więc **wyniku rozszerzonego dla aplikacji nie będzie**; znaczniki
  pomagają jedynie zrozumieć, czym jest strona.
- `FAQPage`: od maja 2026 Google nie pokazuje wyników rozszerzonych FAQ. Znaczniki zostają (nie szkodzą, czytają je
  inne narzędzia), ale nie dają żadnego efektu w wynikach Google.

## Zrzuty aplikacji

`src/img/` zawiera gotowe kadry. Nowe zrzuty: `python3 prepare_assets.py zrzuty KATALOG` (opis w nagłówku pliku),
potem zwykłe budowanie.
