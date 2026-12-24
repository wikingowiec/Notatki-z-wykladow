"""Wersja aplikacji i skąd brać aktualizacje.

Przy wydawaniu nowej wersji: podbij VERSION, wyślij zmiany na GitHuba i wypchnij tag v<VERSION> z opisem zmian –
GitHub Actions (.github/workflows/release.yml) sprawdzi, że tag = VERSION, zbuduje paczkę Windows (.zip), utworzy
„Release” z opisem z tagu i dołączy paczkę na Maca (.dmg). Wersję do Microsoft Store (MSIX, „SlideScribe”) wysyła się
osobno przez Partner Center – z tym samym numerem.
REPO to „użytkownik/repozytorium” (można też wpisać w Ustawieniach)."""
VERSION = "2.4.0"
REPO = "wikingowiec/Notatki-z-wykladow"
BRANCH = "main"

AUTHOR = "Wiktor Wystrychowski"
LINKS = {
    "GitHub": "https://github.com/wikingowiec",
    "LinkedIn": "https://www.linkedin.com/in/wystrychowski/",
    "Portfolio": "https://www.wystrychowski.pl/",
}
