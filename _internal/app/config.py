"""Ustawienia aplikacji (settings.json w %APPDATA%/WykladyAI, na Macu w ~/Library/Application Support/WykladyAI)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict, field
from pathlib import Path

from .system import APP_DISPLAY_NAME

APP_NAME = APP_DISPLAY_NAME          # „Wykłady”, w wersji z Microsoft Store „SlideScribe”
APP_ID = "WykladyAI"


def _appdata_dir() -> Path:
    from .system import data_dir
    return data_dir()


def _default_provider() -> str:
    from .ai.registry import default_provider          # wersja ze Store nie ma logowania kontem ChatGPT
    return default_provider()


def _default_library() -> str:
    docs = Path.home() / "Documents"
    if not docs.exists():
        docs = Path.home()
    old = docs / "Wykłady AI"          # biblioteka z poprzedniej wersji – nie gubimy nagrań  # i18n: nie
    new = docs / "Wykłady"            # i18n: nie – folder z wykładami ten sam w każdym języku
    return str(old if old.exists() and not new.exists() else new)


@dataclass
class Settings:
    # Biblioteka
    library_dir: str = field(default_factory=_default_library)

    # Transkrypcja (faster-whisper)
    whisper_model: str = "large-v3"          # large-v3 / large-v3-turbo / medium / small
    whisper_device: str = "auto"             # auto / cuda / cpu
    language: str = "auto"                   # "auto" (wykryj), "pl", "en", … – język, w którym mówi prowadzący
    live_chunk_seconds: float = 20.0         # co ile sekund transkrybować na żywo
    whisper_beam: int = 5                    # 1 = najszybciej, 5 = najdokładniej
    whisper_batch: int = 8                   # ile fragmentów naraz przy transkrypcji pliku
    whisper_backend: str = "faster-whisper"  # silnik mowy; na Macu w przyszłości "mlx" (mlx-whisper na GPU Apple)

    # Wydajność: profil sprzętu (lekki / zrownowazony / pelna, "" = własne) i wynik wykrywania sprzętu
    hw_profile: str = ""
    hw_info: dict = field(default_factory=dict)

    # Slajdy
    slide_interval: float = 1.0              # co ile sekund sprawdzać ekran
    slide_sensitivity: float = 0.05          # ułamek zmienionych pikseli uznawany za nowy slajd
    slide_stable_seconds: float = 1.5        # ile sekund obraz musi stać, żeby zapisać slajd
    ocr_enabled: bool = True                 # OCR slajdów (Windows OCR / Apple Vision, jeśli dostępny)

    # Audio
    audio_backend: str = "auto"              # auto / proctap / native

    # AI: gdzie działa ("builtin" = na tym komputerze, wbudowane; "cloud" = w chmurze; "ollama" = program Ollama).
    # Istniejący settings.json bez tego pola → "ollama" (patrz load) – obecnym użytkownikom nic się nie zmienia.
    ai_mode: str = "builtin"
    # AI w chmurze (klucze i tokeny NIGDY tutaj – są w magazynie haseł systemu)
    cloud_provider: str = field(default_factory=_default_provider)   # chatgpt / openrouter / openai / anthropic / gemini / custom
    cloud_model: str = ""                    # model dokładny ("" = zalecany dla dostawcy)
    cloud_model_fast: str = ""               # model szybki: na żywo, „Szybciej” ("" = zalecany)
    cloud_base_url: str = ""                 # adres API zgodnego z OpenAI (tylko "custom")
    cloud_http_ok: str = ""                  # adres http://… spoza sieci lokalnej, na który użytkownik się zgodził
    cloud_send_images: bool = True           # wysyłaj obrazy slajdów do opisania
    cloud_consent: str = ""                  # data zgody na wysyłanie tekstu do chmury ("" = brak zgody)
    # AI wbudowane ("" = domyślne z katalogu modeli)
    builtin_model: str = ""                  # notatki, pytania, egzaminy
    builtin_model_fast: str = ""             # lżejszy: notatki na żywo, „Szybciej”
    builtin_vision_model: str = ""           # opisy slajdów

    # AI (Ollama)
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "SpeakLeash/bielik-11b-v3.0-instruct:Q4_K_M"
    ollama_ctx: int = 16384
    auto_generate_notes: bool = True
    live_notes: bool = True                  # notatki tworzone w trakcie nagrywania
    live_model: str = "SpeakLeash/bielik-4.5b-v3.0-instruct:Q8_0"   # lżejszy model do notatek na żywo
    auto_stop_minutes: int = 10              # zapytaj o zakończenie po tylu minutach ciszy (0 = wyłączone)
    live_ctx: int = 8192                     # kontekst modelu w trakcie nagrywania (mniej pamięci GPU)
    reuse_live_notes: bool = False           # po wykładzie zostaw fragmenty napisane na żywo (szybciej)
    flashcards_per_section: int = 4
    auto_flashcards: bool = False            # domyślny stan „Zrób fiszki z tego wykładu” (fiszki tylko na życzenie)
    notes_language: str = ""                 # domyślny język notatek: "" = jak wykład, "pl", "en", …
    describe_slides: bool = True             # opisuj obrazy/schematy/wykresy na slajdach (model widzący obrazy)
    vision_model: str = "qwen3-vl:8b-instruct"

    # Wygląd: system / light / dark
    theme: str = "system"                   # tryb: system / light / dark
    theme_name: str = "zeszyt"               # motyw: zeszyt / atrament / akademia
    window_geometry: str = ""                # położenie i rozmiar okna (zapamiętane przy zamknięciu)
    window_maximized: bool = False
    # Notatki na telefon: PDF do folderu synchronizowanego z chmurą (Dysk Google / iCloud / OneDrive)
    phone_sync: bool = False
    phone_dir: str = ""
    # Aktualizacje z GitHuba (np. "uzytkownik/wyklady")
    update_repo: str = ""
    ui_scale: float = 1.0                    # rozmiar interfejsu (0.9 – 1.5), po ponownym uruchomieniu
    ui_language: str = ""                    # język interfejsu: "" = jak system, "pl", "en" (po ponownym uruchomieniu)

    # Ostatnio użyte
    last_subject: str = ""
    last_rec: dict = field(default_factory=dict)  # „nagraj jak ostatnio”: rodzaj, dźwięk, ekran, obszar slajdu
    daily_goal: int = 20                     # cel dzienny fiszek
    seen_ai_news: bool = False               # karta „Nowość: AI wbudowane albo w chmurze” (po aktualizacji z 2.3)
    seen_chatgpt_notice: bool = False        # okienko „You're using your ChatGPT plan” po pierwszym logowaniu

    @classmethod
    def path(cls) -> Path:
        return _appdata_dir() / "settings.json"

    @classmethod
    def load(cls) -> "Settings":
        s = cls()
        if not cls.path().exists():
            # świeża instalacja – wartości domyślne; ale gdy aplikacja była już zainstalowana (zginął sam plik
            # ustawień), zostaje dotychczasowe AI, a nie niepobrane „wbudowane”
            s.ai_mode = _known_ai_mode("", s.ai_mode)
            return s
        s.ai_mode = "ollama"                 # plik sprzed 2.4 (bez „ai_mode”) – zostaje Ollama
        raw = ""
        try:
            raw = cls.path().read_text(encoding="utf-8")
            data = json.loads(raw)
            for k, v in data.items():
                if hasattr(s, k):
                    setattr(s, k, v)
        except Exception:
            # uszkodzony plik (np. zapis przerwany wyłączeniem komputera): nie przełączaj po cichu na Ollamę kogoś,
            # kto wybrał inne AI
            s.ai_mode = _known_ai_mode(raw, "ollama")
        if s.cloud_provider == "chatgpt" and _default_provider() != "chatgpt":
            # dostawca niedostępny w tej wersji: zgoda i modele dotyczyły innej firmy, więc nie przechodzą na następną
            s.cloud_provider, s.cloud_model, s.cloud_model_fast, s.cloud_consent = _default_provider(), "", "", ""
        return s

    def save(self) -> None:
        try:                                 # przez plik tymczasowy – przerwany zapis nie zostawia połowy pliku
            path = self.path()
            tmp = path.with_name(path.name + ".tmp")
            tmp.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, path)
        except Exception:
            pass

    def library_path(self) -> Path:
        p = Path(self.library_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p


def _known_ai_mode(raw: str, default: str) -> str:
    """Tryb AI, gdy settings.json nie da się odczytać: z resztek pliku, a potem ze znacznika instalacji (setup.json:
    „ai_choice” zapisuje wybór od 2.4; ukończona instalacja bez niego pochodzi sprzed 2.4, czyli z Ollamą)."""
    import re
    m = re.search(r'"ai_mode"\s*:\s*"(builtin|cloud|ollama)"', raw or "")
    if m:
        return m.group(1)
    try:
        from .setup.state import load_marker
        marker = load_marker()
    except Exception:  # noqa: BLE001
        return default
    if marker.get("ai_choice") in ("builtin", "cloud", "ollama"):
        return marker["ai_choice"]
    return "ollama" if marker.get("complete") else default


def log_path() -> Path:
    return _appdata_dir() / "app.log"
