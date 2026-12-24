"""Wybór silnika i modelu: tryb AI z ustawień + rola zadania → backend, model, kontekst.

Role: "notes" (notatki, fiszki), "live" (notatki na żywo), "vision" (opisy slajdów), "exam" (egzamin – „Dokładniej”),
"exam_fast" (egzamin i testy – „Szybciej”), "qa" (pytania do notatek), "solver" (rozwiązywanie testów).

Moduł lekki przy imporcie – silniki (i requests) ładują się dopiero, gdy są potrzebne."""
from __future__ import annotations

import logging
import threading
from dataclasses import dataclass

from .. import system
from ..i18n import tr
from .base import LLMBackend, LLMError

log = logging.getLogger(__name__)

MODES = ("builtin", "cloud", "ollama")
ROLES = ("notes", "live", "vision", "exam", "exam_fast", "qa", "solver")
VISION_CTX = 8192            # opis jednego slajdu (jak w vision.py)
CLOUD_CTX = 32768            # chmura: tyle kontekstu wykorzystujemy (o ile model tyle ma) – więcej = tylko drożej

# rola → pole ustawień z nazwą modelu. Puste pole = zalecany model silnika (LLMBackend.default_model).
_KIND = {"notes": "main", "exam": "main", "qa": "main", "solver": "main",
         "live": "fast", "exam_fast": "fast", "vision": "vision"}
_FIELDS = {"ollama": {"main": "ollama_model", "fast": "live_model", "vision": "vision_model"},
           "builtin": {"main": "builtin_model", "fast": "builtin_model_fast", "vision": "builtin_vision_model"},
           # w chmurze slajdy opisuje model główny (wszystkie widzą obrazy)
           "cloud": {"main": "cloud_model", "fast": "cloud_model_fast", "vision": "cloud_model"}}
_PROVIDERS = {"chatgpt": "ChatGPT", "openrouter": "OpenRouter", "openai": "OpenAI", "anthropic": "Claude",
              "gemini": "Gemini"}


@dataclass(frozen=True)
class LLMChoice:
    backend: LLMBackend
    model: str               # "" tylko dla "vision" = nie opisuj slajdów, albo gdy silnik nie ma modelu domyślnego
    num_ctx: int             # kontekst dla tej roli – trzymaj ten sam w całym zadaniu (zmiana przeładowuje model)
    label: str               # do pokazania, np. „Ollama · bielik-11b-v3.0-instruct”


# Logowanie kontem ChatGPT także w paczce z Microsoft Store – decyzja autora z 24.12.2026: aplikacja jest i pozostanie
# darmowa i open source, tak samo w Sklepie jak na GitHubie. Warunki OpenAI nie mówią nic o sklepach, więc przełącznik
# zostaje: gdyby OpenAI odpowiedziało odmownie, wystarczy tu False (to jedyne miejsce).
CHATGPT_IN_STORE = True


def chatgpt_login_allowed() -> bool:
    """Czy w tej wersji aplikacji można używać dostawcy „chatgpt” (z GitHuba – zawsze, ze Sklepu – CHATGPT_IN_STORE)."""
    return CHATGPT_IN_STORE or not system.IS_STORE


def default_provider() -> str:
    return "chatgpt" if chatgpt_login_allowed() else "openrouter"


_cache: dict[tuple, LLMBackend] = {}
_lock = threading.Lock()
_logged: set[str] = set()       # brak silnika logujemy raz (baner pyta często)


def ai_mode(settings) -> str:
    """Tryb AI z ustawień; brak pola albo nieznana wartość = "ollama" (jak przed 2.4)."""
    m = getattr(settings, "ai_mode", "ollama")
    return m if m in MODES else "ollama"


def _provider(settings) -> str:
    return getattr(settings, "cloud_provider", "") or default_provider()


def _cache_key(settings) -> tuple:
    mode = ai_mode(settings)
    if mode == "ollama":
        return mode, settings.ollama_url.rstrip("/"), ""
    if mode == "cloud":
        return mode, getattr(settings, "cloud_base_url", "") or "", _provider(settings)
    return mode, "", ""


def backend_for(settings) -> LLMBackend:
    """Silnik dla trybu z ustawień (jeden obiekt na tryb, adres i dostawcę). Bez sieci. LLMError, gdy go nie ma."""
    key = _cache_key(settings)
    with _lock:
        b = _cache.get(key)
        if b is None:
            b = _cache[key] = _make(settings, key[0])
        return b


def ollama_backend(url: str) -> LLMBackend:
    """Ollama pod podanym adresem, niezależnie od trybu (np. adres wpisany w Ustawieniach, jeszcze niezapisany)."""
    from .ollama import OllamaBackend
    return OllamaBackend(url)


def _make(settings, mode: str) -> LLMBackend:
    if mode == "ollama":
        return ollama_backend(settings.ollama_url)
    try:
        if mode == "builtin":
            from .builtin import BuiltinBackend  # type: ignore[import-not-found]
            return BuiltinBackend(settings)
        from .cloud import make_cloud_backend  # type: ignore[import-not-found]
        return make_cloud_backend(settings)
    except ImportError as e:
        if mode not in _logged:
            _logged.add(mode)
            log.warning("AI (%s) niedostępne: %s", mode, e)
        raise LLMError(tr("AI na tym komputerze nie jest jeszcze dostępne w tej wersji.") if mode == "builtin" else
                       tr("AI w chmurze nie jest jeszcze dostępne w tej wersji.")) from e


def reset_cache() -> None:
    """Po zmianie trybu, dostawcy, konta albo klucza – następne zapytanie utworzy silnik od nowa."""
    with _lock:
        _cache.clear()
        _logged.clear()


def _model(settings, mode: str, kind: str, b: LLMBackend) -> str:
    name = str(getattr(settings, _FIELDS[mode][kind], "") or "").strip()
    if mode == "ollama":                 # pola Ollamy mają własne wartości domyślne w Settings
        return name or (settings.ollama_model if kind == "fast" else name)
    if kind == "vision" and (not b.supports_images or
                             (mode == "cloud" and not getattr(settings, "cloud_send_images", True))):
        return ""
    if name:
        return name
    # puste pole: zalecany model silnika, a gdy nie ma osobnego szybkiego – główny
    return b.default_model(kind, settings) or (_model(settings, mode, "main", b) if kind == "fast" else "")


def _num_ctx(settings, mode: str, role: str, model: str, b: LLMBackend) -> int:
    from ..exam import EXAM_CTX
    if role in ("exam", "exam_fast", "solver"):
        want = EXAM_CTX
    elif role == "vision":
        want = VISION_CTX
    elif mode == "cloud":
        want = CLOUD_CTX
    elif role == "live":
        want = int(getattr(settings, "live_ctx", 8192))
    else:
        want = int(settings.ollama_ctx)
    return want if mode == "ollama" or not model else min(want, b.max_ctx(model))


def get_llm(settings, role: str) -> LLMChoice:
    """Silnik, model i kontekst dla roli. LLMError, gdy silnika nie ma. Nie sprawdza, czy silnik działa (status()).

    Bez sieci – poza "exam_fast", które sprawdza has_model (gdy lżejszego modelu nie pobrano, bierze główny),
    więc tę rolę wołaj tylko w wątku."""
    if role not in ROLES:
        raise ValueError(role)
    mode, b = ai_mode(settings), backend_for(settings)
    model = _model(settings, mode, _KIND[role], b)
    if role == "exam_fast" and b.is_local:
        main = _model(settings, mode, "main", b)
        if model != main and not b.has_model(model):
            log.info("Egzamin: brak modelu %s – używam %s", model, main)
            model = main
    short = model.split("/")[-1].split(":")[0]
    return LLMChoice(b, model, _num_ctx(settings, mode, role, model, b), f"{b.label} · {short}" if short else b.label)


def role_models(settings, roles) -> list[tuple[str, str]]:
    """[(model, rola)] bez powtórzeń modeli i bez wyjątków – dla banera i sprawdzenia przed nagrywaniem (bez sieci).
    Gdy silnika nie ma: [("", rola), …] – AI jest potrzebne, ale nie wiadomo, jaki model."""
    out: list[tuple[str, str]] = []
    for role in roles:
        try:
            m = get_llm(settings, role).model
        except LLMError:
            out.append(("", role))
            continue
        if m and all(m != x for x, _r in out):
            out.append((m, role))
    return out


def provider_title(provider: str) -> str:
    """Krótka nazwa dostawcy: „ChatGPT”, „OpenRouter”, „własny adres”…"""
    return _PROVIDERS.get(provider) or tr("własny adres")


def provider_name(settings) -> str:
    """Nazwa dostawcy z ustawień do pokazania."""
    return provider_title(_provider(settings))


def ai_label(settings) -> str:
    """Krótki opis trybu dla interfejsu."""
    mode = ai_mode(settings)
    if mode == "builtin":
        return tr("AI: na tym komputerze")
    if mode == "cloud":
        return tr("AI: chmura ({name})", name=provider_name(settings))
    return tr("AI: Ollama")
