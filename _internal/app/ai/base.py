"""Interfejs silnika AI. Ten plik nie importuje niczego spoza biblioteki standardowej (używa go też instalator,
zanim powstaną biblioteki aplikacji)."""
from __future__ import annotations

import re
import threading
import time
from typing import Callable, Optional

Progress = Callable[[str, float], None]       # (opis stanu, 0..1; -1 = postęp nieznany)


class LLMError(RuntimeError):
    """Błąd AI z komunikatem dla użytkownika (po polsku przez tr(), pełne zdanie, bez kluczy i tokenów)."""


class Cancelled(Exception):
    """Użytkownik przerwał (cancel.is_set())."""


_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_think(text: str) -> str:
    """Usuwa „rozmyślania” modelu i białe znaki z brzegów – każdy backend zwraca z chat() tak oczyszczony tekst."""
    return _THINK_RE.sub("", text).strip()


class LLMBackend:
    """Silnik AI. Obiekt jest wspólny dla całej aplikacji (pamięć podręczna w registry) i używany z wielu wątków
    naraz – nie trzymaj w nim stanu pojedynczego zapytania (wyjątek: last_stats, osobne dla każdego wątku).

    Messages: [{"role": "system"|"user"|"assistant", "content": str, "images": [base64 JPEG, …]}] („images”
    opcjonalne, bez przedrostka data:). Backend sam tłumaczy to na format swojego API."""

    kind: str = ""                    # "ollama" | "builtin" | "cloud"
    label: str = ""                   # nazwa dla użytkownika, np. „Ollama”
    is_local: bool = True             # True = nic nie wychodzi z komputera
    supports_images: bool = False     # przyjmuje „images”
    supports_json: bool = True        # json_mode naprawdę wymusza JSON
    parallel: int = 1                 # ile zapytań naraz wolno wysłać (lokalne = 1)

    # -- statystyki ostatniego chat() w bieżącym wątku (czasy w s, tokeny) – tylko do logu. Klucze jak w Ollamie:
    #    chars, num_ctx, first_s, chunks, total_s, prompt_eval_count, eval_count, prompt_eval_s, eval_s, done_reason
    @property
    def last_stats(self) -> dict:
        return getattr(self._local(), "stats", {})

    @last_stats.setter
    def last_stats(self, value: dict) -> None:
        self._local().stats = value

    def _local(self) -> threading.local:
        return self.__dict__.setdefault("_tls", threading.local())

    # -- możliwości
    def max_ctx(self, model: str) -> int:
        """Największy kontekst modelu (tokeny). Bez sieci – bywa wołane z wątku interfejsu."""
        return 8192

    def default_model(self, kind: str, settings) -> str:
        """Zalecany model, gdy pole w ustawieniach jest puste. kind: "main" | "fast" | "vision". Bez sieci.
        "" = brak (dla "vision": slajdy nie dostaną opisów)."""
        return ""

    # -- stan
    def is_ready(self) -> bool:
        """Czy można wysłać zapytanie. Najwyżej ok. 2 s."""
        return self.status()[0]

    def status(self) -> tuple[bool, str]:
        """(działa, powód) – powód to pełne zdanie dla użytkownika z kropką na końcu; "" gdy działa. Najwyżej ok. 2 s,
        nie rzuca wyjątków. Baner pyta o to co ok. 10 s – kosztowne sprawdzenia trzymaj w pamięci podręcznej."""
        raise NotImplementedError

    # -- modele
    def list_models(self) -> list[str]:
        """Modele gotowe do użycia (lokalnie: pobrane). [] przy błędzie."""
        return []

    def has_model(self, model: str) -> bool:
        return model in self.list_models()

    def ensure_model(self, model: str, progress: Optional[Progress] = None,
                     cancel: Optional[threading.Event] = None) -> None:
        """Pobierz model, jeśli go brakuje (blokuje). Chmura: nic. Rzuca Cancelled albo LLMError."""

    # -- zapytanie
    def chat(self, model: str, messages: list[dict], *, num_ctx: int = 16384, temperature: float = 0.3,
             json_mode: bool = False, on_token: Optional[Callable[[str], None]] = None,
             cancel: Optional[threading.Event] = None, keep_alive: str = "10m",
             num_predict: Optional[int] = None, stop_json: bool = False) -> str:
        """Zwraca całą odpowiedź (strip_think). on_token – kolejne kawałki tekstu. cancel – obiekt z is_set()
        (nie zawsze Event!); po ustawieniu rzuć Cancelled. num_predict – limit tokenów odpowiedzi. stop_json –
        zakończ, gdy zamknie się główny obiekt JSON (JsonEnd). Parametry nieobsługiwane przez silnik – zignoruj."""
        raise NotImplementedError

    # -- pamięć (silniki lokalne; w chmurze nic nie robią)
    def unload(self, model: Optional[str] = None) -> None:
        """Zwolnij model z pamięci (None = wszystkie). Nie rzuca wyjątków."""

    def unload_others(self, keep: str) -> list[str]:
        """Zwolnij wszystkie modele oprócz keep; zwraca nazwy zwolnionych."""
        return []

    def warm_up(self, model: str, num_ctx: int) -> None:
        """Załaduj model do pamięci z tym num_ctx. Blokuje – wołaj w wątku. Nie rzuca wyjątków."""

    def preload(self, model: str, num_ctx: int, keep_alive: str = "30m") -> float:
        """Jak warm_up, przed długim zadaniem; zwraca czas ładowania (s)."""
        t0 = time.monotonic()
        self.warm_up(model, num_ctx)
        return time.monotonic() - t0


class JsonEnd:
    """Śledzi strumień tekstu; feed() zwraca True, gdy zamknął się pierwszy obiekt/tablica JSON (napisy pomija)."""

    def __init__(self):
        self.depth = 0
        self.started = False
        self.in_str = False
        self.esc = False

    def feed(self, text: str) -> bool:
        for ch in text:
            if self.in_str:
                if self.esc:
                    self.esc = False
                elif ch == "\\":
                    self.esc = True
                elif ch == '"':
                    self.in_str = False
            elif ch == '"':
                self.in_str = True
            elif ch in "{[":
                self.depth += 1
                self.started = True
            elif ch in "}]":
                self.depth -= 1
                if self.started and self.depth <= 0:
                    return True
        return False
