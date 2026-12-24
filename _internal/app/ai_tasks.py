"""Wspólne narzędzia zadań AI (notatki, egzamin, testy): limity zależne od silnika, praca równoległa, zliczanie
zużycia i wznawianie po przerwie. Silniki lokalne (is_local) pracują jak dotąd – po jednym zapytaniu, małe partie."""
from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

from .ai.base import Cancelled, LLMError
from .i18n import tr

log = logging.getLogger(__name__)

BIG_CTX = 32768              # tyle kontekstu wykorzystujemy w chmurze na zwykłe zapytanie (jak registry.CLOUD_CTX)
SUMMARY_CTX = 120_000        # …a tyle na podsumowanie całego wykładu (bez skracania notatek po drodze)
OFFLINE_RETRY_S = 5.0        # przerwane połączenie: jedna ponowna próba po tylu sekundach
WAITING = "czeka na AI"      # i18n: nie – LectureMeta.status: transkrypcja jest, notatki czekają na AI w chmurze
# tylko te przeszkody mijają albo da się je usunąć bez zmiany wykładu – przy nich wykład „czeka na AI”
WAIT_CODES = ("offline", "auth", "funds", "plan_limit", "plan_off", "rate", "server", "consent")
# błędy dotyczące tylko jednego zapytania – reszta zadania ma sens. Wszystkie inne (sieć, konto, limit) zatrzymują pracę.
ONE_REQUEST = ("refusal", "context", "images", "other")


# ------------------------------------------------------------------------------------------------ silnik i błędy
def is_cloud(llm) -> bool:
    return not getattr(llm, "is_local", True)


def workers(llm) -> int:
    """Ile zapytań naraz. Silniki lokalne zawsze jedno."""
    return max(1, int(getattr(llm, "parallel", 1) or 1)) if is_cloud(llm) else 1


def context(llm, model: str, num_ctx: int, want: int = BIG_CTX) -> int:
    """Kontekst do planowania zapytań: lokalnie num_ctx bez zmian, w chmurze do `want`, o ile model tyle ma."""
    if not is_cloud(llm):
        return num_ctx
    try:
        return max(num_ctx, min(want, int(llm.max_ctx(model))))
    except (AttributeError, TypeError, ValueError):
        return num_ctx


def code_of(e: BaseException) -> str:
    """Rodzaj błędu chmury („offline”, „auth”, „plan_limit”, …); "" = to nie jest błąd chmury."""
    return str(getattr(e, "code", "") or "") if isinstance(e, LLMError) else ""


def stops(e: BaseException) -> bool:
    """Czy po tym błędzie nie ma sensu wysyłać kolejnych zapytań (brak sieci, logowania, środków, limit)."""
    c = code_of(e)
    return bool(c) and c not in ONE_REQUEST


def check_ready(llm, settings) -> None:
    """Rzuca LLMError z powodem, gdy nie ma sensu zaczynać. Chmura: tylko brak zgody albo logowania – stan sieci
    w status() bywa sprzed minuty, a „Spróbuj ponownie” ma zadziałać od razu po powrocie internetu."""
    ok, why = llm.status()
    if ok:
        return
    if not is_cloud(llm):
        raise LLMError(why)
    code = "consent" if not getattr(settings, "cloud_consent", "") else "auth" if llm.credentials_problem() else ""
    if code:
        from .ai.cloud_common import CloudError
        raise CloudError(why, code)


def wait_reason(code: str) -> str:
    """Krótki powód oczekiwania – do etykiety przy wykładzie."""
    return {"offline": tr("brak internetu"), "plan_limit": tr("limit planu"), "rate": tr("limit zapytań"),
            "funds": tr("brak środków"), "auth": tr("brak logowania"), "plan_off": tr("brak dostępu w planie"),
            "consent": tr("brak zgody"), "server": tr("awaria dostawcy")}.get(code) or tr("AI nie odpowiada")


def error_text(e: BaseException) -> str:
    """Treść błędu dla użytkownika – nigdy pusta."""
    return str(e).strip() or tr("Nieznany błąd ({x}). Szczegóły są w logu.", x=type(e).__name__)


def tokens_text(tokens: int) -> str:
    """„Szacowane zużycie AI w chmurze: ok. 40 tys. tokenów.” – przed dużym zadaniem."""
    return tr("Szacowane zużycie AI w chmurze: ok. {n} tys. tokenów.", n=max(1, round(tokens / 1000)))


# ------------------------------------------------------------------------------------------------ praca równoległa
@dataclass
class Result:
    value: Any = None
    error: Optional[BaseException] = None


def run_parallel(items: Iterable, fn: Callable[[Any], Any], n_workers: int, cancel=None,
                 on_done: Optional[Callable[[int, Result], None]] = None,
                 stop: Callable[[BaseException], bool] = stops) -> list[Result]:
    """fn(item) dla każdego elementu, najwyżej n_workers naraz. Wyniki w kolejności items. Błąd jednego elementu nie
    przerywa pozostałych, chyba że stop(błąd) – wtedy trwające się kończą, a nowe już nie ruszają (error=Cancelled).
    on_done(indeks, wynik) – w wątku wołającym, zaraz po każdym elemencie. cancel zgłasza sam wołający (sprawdź
    cancel.is_set() po powrocie), dzięki czemu gotowe wyniki można wcześniej zapisać."""
    items = list(items)
    out = [Result(error=Cancelled()) for _ in items]
    halt = threading.Event()

    def work(x):
        if halt.is_set() or (cancel is not None and cancel.is_set()):
            raise Cancelled()
        try:
            return fn(x)
        except Exception as e:
            if not isinstance(e, Cancelled) and stop(e):
                halt.set()                     # od razu tutaj – zanim wolny wątek weźmie następne zapytanie
            raise
    if not items:
        return out
    with ThreadPoolExecutor(max_workers=min(max(1, n_workers), len(items)), thread_name_prefix="AI") as pool:
        futures = {pool.submit(work, x): i for i, x in enumerate(items)}
        try:
            for f in as_completed(futures):
                i, e = futures[f], f.exception()
                out[i] = Result(error=e) if e is not None else Result(f.result())
                if on_done:
                    on_done(i, out[i])
        finally:
            halt.set()
    return out


def first_stop(results: Iterable[Result]) -> Optional[BaseException]:
    """Błąd, przez który trzeba przerwać całe zadanie (sieć, konto, limit), albo None."""
    return next((r.error for r in results if r.error is not None and stops(r.error)), None)


# ------------------------------------------------------------------------------------------------ nakładki na silnik
class _Wrap:
    """Silnik z dodatkiem w chat(); cała reszta (last_stats, unload, max_ctx…) idzie prosto do silnika."""

    def __init__(self, llm):
        self._llm = llm

    def __getattr__(self, name):
        return getattr(self._llm, name)


class Meter(_Wrap):
    """Zlicza tokeny wszystkich zapytań zadania (także równoległych i przerwanych). W chmurze powtarza też – tylko raz –
    zapytanie zerwane przez chwilowy zanik sieci, żeby nie zatrzymywał długiego zadania."""

    def __init__(self, llm):
        super().__init__(llm)
        self._lock = threading.Lock()
        self._sum: dict[tuple, dict] = {}

    def chat(self, model, messages, **kw):
        try:
            return self._count(model, messages, kw)
        except LLMError as e:
            if code_of(e) != "offline":
                raise
            log.info("Chmura: przerwane połączenie – ponawiam raz za %.0f s", OFFLINE_RETRY_S)
        cancel, end = kw.get("cancel"), time.monotonic() + OFFLINE_RETRY_S
        while time.monotonic() < end:
            if cancel is not None and cancel.is_set():
                raise Cancelled()
            time.sleep(0.05)
        return self._count(model, messages, kw)

    def _count(self, model, messages, kw):
        before = getattr(self._llm, "last_stats", None)
        try:
            return self._llm.chat(model, messages, **kw)
        finally:
            st = getattr(self._llm, "last_stats", None)
            if st and st is not before:            # ten sam obiekt = zapytania nie było (np. odpowiedź z pliku)
                with self._lock:
                    provider = str(st.get("provider") or "")
                    d = self._sum.setdefault((provider, model), {
                        "mode": getattr(self._llm, "kind", ""), "provider": provider, "model": model})
                    _add(d, {**st, "calls": 1})

    def usage(self) -> list[dict]:
        with self._lock:
            return [dict(d) for d in self._sum.values()]


_COUNTS = ("calls", "prompt_eval_count", "eval_count", "cost_usd")


def _add(d: dict, st: dict) -> None:
    for k in _COUNTS:
        if st.get(k):
            d[k] = d.get(k, 0) + st[k]


def merge_usage(old: Optional[list], new: list[dict]) -> list[dict]:
    """Suma zużycia: osobna pozycja na tryb, dostawcę i model (nazwy liczników jak w LLMBackend.last_stats)."""
    out: dict[tuple, dict] = {}
    for x in list(old or []) + list(new):
        key = (x.get("mode", ""), x.get("provider", ""), x.get("model", ""))
        _add(out.setdefault(key, dict(zip(("mode", "provider", "model"), key))), x)
    return list(out.values())


def cloud_note(usage: Optional[list]) -> str:
    """„AI w chmurze: 12 345 tokenów…” – tylko zapytania do chmury; "" gdy ich nie było."""
    items = [x for x in usage or [] if x.get("mode") == "cloud"]
    if not items:
        return ""
    from .ai.cloud import usage_note
    return usage_note(items)


class Resume(_Wrap):
    """Chmura: gotowe odpowiedzi trafiają do pliku, więc ponowienie przerwanego zadania nie płaci za nie drugi raz.
    Plik znika po udanym zakończeniu (done)."""

    def __init__(self, llm, path: Path, fresh: bool = False):
        super().__init__(llm)
        self._path, self._lock = Path(path), threading.Lock()
        self._data: dict[str, str] = {}
        if fresh:
            self.done()
            return
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            self._data = data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            pass

    def chat(self, model, messages, **kw):
        if any(m.get("images") for m in messages):          # opisy slajdów zapisuje slides.json
            return self._llm.chat(model, messages, **kw)
        key = hashlib.sha1(json.dumps([model, messages], ensure_ascii=False).encode("utf-8")).hexdigest()[:20]
        with self._lock:
            hit = self._data.get(key)
        if hit is not None:
            if kw.get("on_token"):
                kw["on_token"](hit)
            return hit
        text = self._llm.chat(model, messages, **kw)
        with self._lock:
            self._data[key] = text
            try:
                tmp = self._path.with_suffix(".tmp")
                tmp.write_text(json.dumps(self._data, ensure_ascii=False), encoding="utf-8")
                tmp.replace(self._path)
            except OSError as e:
                log.warning("Zapis odpowiedzi do wznowienia: %s", e)
        return text

    def done(self) -> None:
        try:
            self._path.unlink(missing_ok=True)
        except OSError:
            pass
