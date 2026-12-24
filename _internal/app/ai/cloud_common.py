"""Wspólna część dostawców AI w chmurze: wysyłanie zapytań, strumień, ponawianie, błędy po ludzku, prywatność.

PRYWATNOŚĆ: treść użytkownika wychodzi z komputera tylko przez CloudBackend.chat → _exchange. Wysyłane jest wyłącznie
to, co zbuduje _body() dostawcy: tekst z messages, obrazy z messages (gdy settings.cloud_send_images) i parametry
modelu. Bez zgody (settings.cloud_consent) chat() niczego nie wyśle. Do logu trafiają tylko: dostawca, model, kody
błędów, liczby tokenów i czasy."""
from __future__ import annotations

import json
import logging
import queue
import random
import re
import socket
import threading
import time
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Iterator, Optional

import requests

from ..i18n import is_en, num, tr
from . import catalog_cloud, secrets
from .base import Cancelled, JsonEnd, LLMBackend, LLMError, strip_think

log = logging.getLogger(__name__)

# Jedna stała nazwa i strona aplikacji dla dostawców (rejestracja ChatGPT, OpenRouter) – ta sama w wersji z GitHuba i ze
# Sklepu, tylko ASCII (idzie w nagłówkach). Nazwa w oknie aplikacji to osobna sprawa: system.APP_DISPLAY_NAME.
APP_TITLE = "SlideScribe"
APP_URL = "https://slidescribe.wystrychowski.pl"
ATTEMPTS = 4                  # razem z pierwszą próbą
MAX_WAIT = 60.0               # dłuższego Retry-After nie czekamy – mówimy użytkownikowi
BACKOFF = (1.0, 3.0, 8.0)     # odczekanie, gdy serwer nie podał Retry-After
CONNECT_TIMEOUT, READ_TIMEOUT = 10, 300      # READ: przerwa między porcjami danych (modele „myślą” w ciszy)
CHECK_EVERY = 60.0            # jak często status() pyta sieć
CHECK_WAIT = 2.0
MODELS_TTL = 600.0
# jak długo (s) pamiętamy nieudane zapytanie dla banera (problem()); reszta kodów to sprawa jednego zapytania, nie konta
PROBLEM_TTL = {"plan_limit": 900.0, "funds": 900.0, "rate": 120.0, "server": 120.0, "auth": 3600.0, "plan_off": 3600.0,
               "region": 3600.0, "offline": 90.0}
THINK_ROOM = 4096             # zapas na niewidoczne „myślenie” – dostawcy liczą je do limitu odpowiedzi
JSON_TAIL = 1.0               # tyle s po zamknięciu JSON czekamy na dane o zużyciu tokenów
EFFORT = "low"                # głębokość „myślenia” modeli: szybciej i taniej, zadania są proste


# ------------------------------------------------------------------------------------------------ błędy
class CloudError(LLMError):
    """Błąd chmury. code – rodzaj (dla interfejsu): auth, funds, plan_limit, plan_off, rate, server, context, model,
    refusal, images, region, consent, other. url – strona, na której da się to naprawić ("" = brak)."""

    def __init__(self, text: str, code: str = "other", url: str = ""):
        super().__init__(text)
        self.code, self.url = code, url


class LLMOffline(LLMError):
    """Brak internetu albo zerwane połączenie – zadanie można zrobić później."""
    code, url = "offline", ""


class HttpError(Exception):
    """Odpowiedź z błędem, przed przetłumaczeniem dla użytkownika. Nie wychodzi poza ten pakiet."""

    def __init__(self, status: int, code: str = "", message: str = "", param: str = "",
                 retry_after: Optional[float] = None, kind: str = ""):
        super().__init__(f"HTTP {status} {code}")          # bez message – może cytować wysłany tekst
        self.status, self.code, self.message, self.param = status, code, message, param
        self.retry_after, self.kind = retry_after, kind


_SECRET_RE = re.compile(r"(?:sk-|sk_|rt_|AIza|AQ\.|eyJ)[\w.\-*]{6,}|(?i:bearer)\s+\S+")


def mask(text: str) -> str:
    """Usuwa klucze i tokeny z tekstu z serwera, zanim zobaczy go użytkownik."""
    for value in secrets.known_values():
        text = text.replace(value, "•••")
    return _SECRET_RE.sub("•••", text)


def offline() -> LLMOffline:
    return LLMOffline(tr("Brak połączenia z internetem. Sprawdź sieć i spróbuj ponownie."))


def interrupted() -> LLMOffline:
    return LLMOffline(tr("Połączenie z AI w chmurze zostało przerwane. Spróbuj ponownie."))


def _tls_error() -> CloudError:
    return CloudError(tr("Nie udało się bezpiecznie połączyć z dostawcą AI. Sprawdź datę w komputerze, program "
                         "antywirusowy i sieć."), "other")


def retry_after(value: Optional[str]) -> Optional[float]:
    """Nagłówek Retry-After: sekundy albo data."""
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        return max(0.0, parsedate_to_datetime(value).timestamp() - time.time())
    except (TypeError, ValueError):
        return None


def error_fields(body: Any) -> dict:
    """Obiekt błędu z odpowiedzi JSON (różne kształty: {"error": {…}}, [{"error": …}], {"detail": …})."""
    if isinstance(body, list):
        body = body[0] if body else {}
    for _ in range(4):
        if not isinstance(body, dict):
            break
        inner = next((body[k] for k in ("error", "detail") if isinstance(body.get(k), dict)), None)
        if inner is None:
            break
        body = inner
    if not isinstance(body, dict):
        return {"message": str(body or "")}
    if isinstance(body.get("error"), str):                       # OAuth: {"error": "invalid_grant", …}
        return {**body, "code": body["error"], "message": body.get("error_description") or ""}
    if isinstance(body.get("detail"), str):
        return {**body, "message": body["detail"]}
    return body


def http_error(status: int, body: Any, headers=None) -> HttpError:
    f = error_fields(body)
    code = str(f.get("code") or f.get("type") or f.get("status") or "")
    wait, kind, details = retry_after((headers or {}).get("retry-after")), "", f.get("details")
    if isinstance(details, dict):                      # Anthropic
        code = str(details.get("error_code") or code)
    for x in details if isinstance(details, list) else ():       # Google: RetryInfo i QuotaFailure
        if not isinstance(x, dict):
            continue
        if wait is None and re.fullmatch(r"[\d.]+s", str(x.get("retryDelay", ""))):
            wait = float(x["retryDelay"][:-1])
        if status == 429 and "PerDay" in json.dumps(x.get("violations") or ""):
            kind = "funds"                             # dzienny limit – ponawianie nic nie da
        if x.get("reason") == "API_KEY_INVALID":
            kind = "auth"
    return HttpError(status, code, str(f.get("message") or ""), str(f.get("param") or ""), wait, kind)


# i18n: nie
_CONTEXT_RE = re.compile(r"context.{0,3}(length|window)|maximum context|prompt is too long|input token count|"
                         r"too many (input )?tokens|exceeds? the (maximum|model).{0,40}token", re.I)
_FUNDS_CODES = {"insufficient_quota", "credit_balance_exhausted", "organization_spend_limit_exceeded",
                "project_spend_limit_exceeded", "api_key_spend_limit_exceeded", "organization_usage_limit_exceeded",
                "enforced_spend_limit_reached", "billing_error", "payment_required"}


def classify(e: HttpError) -> str:
    """Rodzaj błędu wspólny dla dostawców (wyjątki – w _classify dostawcy)."""
    if e.kind:
        return e.kind
    s, code, msg = e.status, e.code.lower(), e.message
    if code in ("context_length_exceeded", "request_too_large") or s == 413 or (s == 400 and _CONTEXT_RE.search(msg)):
        return "context"
    if code in _FUNDS_CODES or s == 402 or re.search(r"credit balance is too low|insufficient (credits|quota)", msg, re.I):
        return "funds"
    if s == 401 or code in ("invalid_api_key", "authentication_error"):
        return "auth"
    if code == "model_not_found" or s == 404:
        return "model"
    if s == 429:
        return "rate"
    if s >= 500 or s in (408, 409):
        return "server"
    if re.search(r"content_?(policy|filter)|safety|moderation|refusal", code):
        return "refusal"
    if s == 403:
        return "region" if re.search(r"country|region|territory|location", msg + code, re.I) else "auth"
    if s in (400, 415, 422) and re.search(r"image|vision|multimodal", msg + e.param, re.I):
        return "images"
    return "other"


# ------------------------------------------------------------------------------------------------ HTTP
class _PlainAuth(requests.auth.AuthBase):
    """Bez tego requests mogłoby podmienić nagłówek Authorization danymi z pliku .netrc użytkownika."""

    def __call__(self, r):
        return r


def request(method: str, url: str, *, headers=None, json_body=None, form=None, stream=False,
            timeout: Any = (CONNECT_TIMEOUT, 30)) -> requests.Response:
    """Jedyne miejsce, przez które pakiet chmury łączy się z siecią. Rzuca LLMOffline / CloudError (TLS).
    Przekierowania wyłączone – treść ani klucz nie mogą trafić pod inny adres."""
    err: LLMError
    try:
        return requests.request(method, url, headers=headers, json=json_body, data=form, stream=stream,
                                timeout=timeout, allow_redirects=False, auth=_PlainAuth())
    except requests.exceptions.SSLError:
        err = _tls_error()
    except requests.exceptions.ReadTimeout:
        err = interrupted()
    except (requests.exceptions.InvalidURL, requests.exceptions.MissingSchema, requests.exceptions.InvalidSchema):
        err = CloudError(tr("Adres serwera AI jest nieprawidłowy. Popraw go w Ustawieniach."), "other")
    except (requests.RequestException, OSError):
        err = offline()
    except ValueError:            # np. znak spoza ASCII w kluczu – wyjątek cytowałby klucz
        err = CloudError(tr("Klucz API albo adres zawiera niedozwolone znaki. Wklej go jeszcze raz."), "auth")
    raise err                     # poza except: oryginał (może zawierać adres i nagłówki) nie zostaje w łańcuchu


def get_json(url: str, headers=None, timeout: Any = (5, 15)) -> Any:
    r = request("GET", url, headers=headers, timeout=timeout)
    return read_json(r)


def read_json(r: requests.Response) -> Any:
    """Treść JSON; HttpError dla odpowiedzi z błędem."""
    try:
        body = r.json()
    except (ValueError, requests.RequestException):
        body = None
    if r.status_code != 200:
        raise http_error(r.status_code, body, r.headers)
    if body is None:
        raise HttpError(502, "bad_json")
    return body


def _abort(r: requests.Response) -> None:
    """Zerwij połączenie także wtedy, gdy inny wątek właśnie na nim czeka (samo close() by go nie obudziło)."""
    try:
        sock = getattr(getattr(r.raw, "_connection", None), "sock", None)
        if sock is None:
            sock = getattr(getattr(getattr(r.raw, "_fp", None), "fp", None), "raw", None)
            sock = getattr(sock, "_sock", None)
        if sock is not None:
            sock.shutdown(socket.SHUT_RDWR)
    except (OSError, ValueError):
        pass


def sse(r: requests.Response) -> Iterator[dict]:
    """Zdarzenia SSE jako obiekty JSON („[DONE]” kończy)."""
    data: list[str] = []
    # bez kodowania „chunked” None czekałoby na koniec całej odpowiedzi (proste serwery pod własnym adresem)
    for raw in r.iter_lines(chunk_size=None if getattr(r.raw, "chunked", False) else 1):
        line = raw.decode("utf-8", "replace")
        if line.startswith("data:"):
            data.append(line[5:].removeprefix(" "))
        elif not line and data:
            text, data = "\n".join(data), []
            if text.strip() == "[DONE]":
                return
            d = json.loads(text)
            if isinstance(d, dict):
                yield d
    if data and "".join(data).strip() not in ("", "[DONE]"):       # ostatnie zdarzenie bez pustej linii
        d = json.loads("\n".join(data))
        if isinstance(d, dict):
            yield d


class _Reader(threading.Thread):
    """Czyta odpowiedź w tle, żeby anulowanie działało natychmiast – także gdy serwer milczy."""

    def __init__(self, open_stream: Callable[[], requests.Response]):
        super().__init__(daemon=True, name="chmura-strumien")
        self.open_stream, self.q = open_stream, queue.Queue()
        self.stop, self.resp = threading.Event(), None

    def run(self) -> None:
        try:
            r = self.resp = self.open_stream()
            with r:
                if self.stop.is_set():
                    return
                if r.status_code != 200:
                    read_json(r)                                  # rzuca HttpError
                if "json" in r.headers.get("content-type", ""):    # błąd albo odpowiedź bez strumienia
                    body = r.json()
                    if isinstance(body, (dict, list)):
                        self.q.put(("event", body if isinstance(body, dict) else {"error": error_fields(body)}))
                else:
                    for d in sse(r):
                        if self.stop.is_set():
                            return
                        self.q.put(("event", d))
            self.q.put(("end", None))
        except (HttpError, LLMError) as e:
            self.q.put(("error", e))
        except (requests.RequestException, OSError, ValueError, AttributeError):   # zerwane połączenie
            self.q.put(("error", interrupted()))
        except Exception as e:  # noqa: BLE001 – bez tego chat() czekałby w nieskończoność
            log.error("Chmura: błąd odczytu odpowiedzi (%s)", type(e).__name__)
            self.q.put(("error", interrupted()))

    def close(self) -> None:
        self.stop.set()
        if self.resp is not None:
            _abort(self.resp)


# ------------------------------------------------------------------------------------------------ JSON
JSON_HINT = "Respond with a single valid JSON object only – no Markdown fences, no comments, no other text."  # i18n: nie


def first_json(text: str) -> str:
    """Pierwszy obiekt JSON z odpowiedzi (bez ``` i dopisków). Gdy nie ma całego obiektu – tekst bez zmian."""
    try:
        json.loads(text)
        return text
    except ValueError:
        pass
    dec, i = json.JSONDecoder(), text.find("{")
    while i >= 0:
        try:
            _obj, end = dec.raw_decode(text, i)
            return text[i:end]
        except ValueError:
            pass
        # obiekt z drobnym błędem składni (np. LaTeX „\\alpha”) naprawia już kod zadania – oddaj go w całości
        scan = JsonEnd()
        for j in range(i, len(text)):
            if scan.feed(text[j]):
                return text[i:j + 1]
        break
    return text


class _JsonStop:
    """JsonEnd, które zaczyna od pierwszego nawiasu (model bez trybu JSON może dopisać wstęp)."""

    def __init__(self):
        self.end = JsonEnd()

    def feed(self, text: str) -> bool:
        if not self.end.started:
            m = re.search(r"[{\[]", text)
            if not m:
                return False
            text = text[m.start():]
        return self.end.feed(text)


# ------------------------------------------------------------------------------------------------ zapytanie
class Ask:
    """Jedno zapytanie w postaci niezależnej od dostawcy."""

    def __init__(self, model: str, messages: list[dict], temperature: float, json_mode: bool, max_out: Optional[int],
                 images: bool):
        self.model, self.temperature, self.json_mode, self.max_out = model, temperature, json_mode, max_out
        self.system = "\n\n".join(str(m.get("content") or "") for m in messages if m.get("role") == "system")
        self.turns = [(("assistant" if m.get("role") == "assistant" else "user"), str(m.get("content") or ""),
                       list(m.get("images") or []) if images else [])
                      for m in messages if m.get("role") != "system"]
        self.dropped: set[str] = set()          # parametry, których model nie przyjmuje
        self.sent: set[str] = set()             # nazwy pól w ostatnio wysłanym zapytaniu

    def for_json(self, native: bool) -> None:
        """Instrukcja JSON w treści. OpenAI wymaga słowa „JSON” w wiadomości także w trybie natywnym."""
        said = any("json" in t.lower() for role, t, _i in self.turns if role == "user")
        if self.turns and not (native and said):
            role, text, images = self.turns[-1]
            if JSON_HINT not in text:
                self.turns[-1] = (role, f"{text}\n\n{JSON_HINT}", images)


class Out:
    """Co przyszło w jednym zdarzeniu strumienia."""
    __slots__ = ("text", "done", "usage", "error")

    def __init__(self, text: str = "", done: str = "", usage: Optional[dict] = None, error: Optional[HttpError] = None):
        self.text, self.done, self.usage, self.error = text, done, usage, error


class CloudBackend(LLMBackend):
    kind = "cloud"
    is_local = False
    supports_images = True
    supports_json = True
    parallel = 4

    provider = ""
    # parametry opcjonalne: nazwa → po czym poznać w błędzie, że to o nie chodzi. Odrzucony parametr pomijamy
    # i zapamiętujemy dla modelu, zamiast pokazywać użytkownikowi błąd techniczny.
    OPTIONAL: dict[str, str] = {}
    JSON_PARAM = ""               # który z nich włącza natywny JSON
    needs_done = True             # strumień bez znacznika końca = przerwane połączenie
    billing_url = ""
    key_url = ""

    def __init__(self, settings):
        self.settings = settings
        self._drops: dict[str, set[str]] = {}
        self._models: list[str] = []
        self._models_at = 0.0
        self._check_lock = threading.Lock()
        self._checked: Optional[tuple[bool, str]] = None
        self._checked_at = 0.0
        self._checking: Optional[threading.Event] = None
        self._problem: Optional[tuple[LLMError, float]] = None

    # -- do napisania u dostawcy
    def _body(self, ask: Ask) -> dict:
        raise NotImplementedError

    def _url(self, model: str) -> str:
        raise NotImplementedError

    def _headers(self) -> dict:
        """Nagłówki z kluczem. Rzuca CloudError, gdy nie ma klucza / logowania."""
        raise NotImplementedError

    def _parse(self, d: dict) -> Out:
        raise NotImplementedError

    def _fetch_models(self, timeout: Any) -> list[str]:
        raise NotImplementedError

    def _classify(self, e: HttpError) -> str:
        return classify(e)

    def _renew(self) -> bool:
        """Po błędzie 401: odnów poświadczenia. True = spróbuj jeszcze raz."""
        return False

    def credentials_problem(self) -> str:
        """"" gdy klucz albo logowanie jest; inaczej zdanie dla użytkownika. Bez sieci."""
        return "" if self.key() else tr("Brak klucza API {name}. Dodaj go w Ustawieniach.", name=self.label)

    def key(self) -> str:
        try:
            return secrets.get_secret(self.provider) or ""
        except LLMError:
            return ""

    # -- modele
    def max_ctx(self, model: str) -> int:
        return catalog_cloud.MAX_CTX.get(self.provider, 32_768)

    def default_model(self, kind: str, settings) -> str:
        return catalog_cloud.default(self.provider, kind, self._models)

    def list_models(self) -> list[str]:
        if self._models and time.monotonic() - self._models_at < MODELS_TTL:
            return list(self._models)
        if self.credentials_problem():
            return []
        try:
            self._load_models((5, 15))
        except (HttpError, LLMError) as e:
            log.info("Chmura %s: brak listy modeli (%s)", self.provider, e if isinstance(e, HttpError) else type(e).__name__)
        return list(self._models)

    def _load_models(self, timeout: Any) -> None:
        models = self._fetch_models(timeout)
        self._models, self._models_at = models, time.monotonic()

    def has_model(self, model: str) -> bool:
        """Gdy listy nie da się pobrać, zakładamy, że model jest – inaczej brak sieci wyglądałby jak zły model."""
        models = self.list_models()
        return bool(model) and (not models or model in models)

    # -- stan
    def status(self) -> tuple[bool, str]:
        if not getattr(self.settings, "cloud_consent", ""):
            return False, tr("Najpierw zaakceptuj wysyłanie danych do chmury w Ustawieniach.")
        problem = self.credentials_problem()
        if problem:
            return False, problem
        with self._check_lock:
            if self._checked is None or time.monotonic() - self._checked_at > CHECK_EVERY:
                if self._checking is None:
                    self._checking = threading.Event()
                    threading.Thread(target=self._check, args=(self._checking,), daemon=True, name="chmura-stan").start()
            pending, last = self._checking, self._checked
        if last is None and pending is not None:
            pending.wait(CHECK_WAIT)
            last = self._checked
        return last or (True, "")               # wolna sieć: nie blokuj – ewentualny błąd pokaże samo zapytanie

    def problem(self) -> Optional[LLMError]:
        """Ostatni błąd konta albo sieci (CloudError.code/.url, LLMOffline) – dla banera i sprawdzenia przed
        nagrywaniem. None = nic nie wiadomo o kłopotach. Bez sieci."""
        p = self._problem
        if p is None or time.monotonic() - p[1] > PROBLEM_TTL.get(getattr(p[0], "code", ""), 0):
            return None
        return p[0]

    def _note(self, e: Optional[LLMError]) -> None:
        """Zapamiętaj błąd dla problem(); None = działa."""
        if e is None:
            self._problem = None
        elif getattr(e, "code", "") in PROBLEM_TTL:
            self._problem = (e.with_traceback(None), time.monotonic())

    def _check(self, done: threading.Event) -> None:
        result = (True, "")
        try:
            self._load_models((CHECK_WAIT, 10))
            # lista modeli działa także po wyczerpaniu limitu – o nim zapomina dopiero udane zapytanie albo czas
            if getattr(self.problem(), "code", "") not in ("plan_limit", "funds", "rate"):
                self._note(None)
        except LLMError as e:
            self._note(e)
            result = (False, str(e))
        except HttpError as e:
            if self._classify(e) in ("auth", "funds", "plan_off"):
                err = self._user_error(e, "")
                self._note(err)
                result = (False, str(err))
        except Exception as e:  # noqa: BLE001 – status() nie rzuca wyjątków
            log.warning("Chmura %s: sprawdzenie nieudane (%s)", self.provider, type(e).__name__)
        with self._check_lock:
            self._checked, self._checked_at, self._checking = result, time.monotonic(), None
        done.set()

    # -- zapytanie
    def chat(self, model: str, messages: list[dict], *, num_ctx: int = 16384, temperature: float = 0.3,
             json_mode: bool = False, on_token: Optional[Callable[[str], None]] = None, cancel=None,
             keep_alive: str = "10m", num_predict: Optional[int] = None, stop_json: bool = False) -> str:
        if not getattr(self.settings, "cloud_consent", ""):
            raise CloudError(tr("Najpierw zaakceptuj wysyłanie danych do chmury w Ustawieniach."), "consent")
        return self._chat(model, messages, temperature, json_mode, on_token, cancel, num_predict, stop_json)

    def _chat(self, model, messages, temperature=0.3, json_mode=False, on_token=None, cancel=None, num_predict=None,
              stop_json=False) -> str:
        if not model:
            raise CloudError(tr("Wybierz model AI w Ustawieniach."), "model")
        ask = Ask(model, messages, temperature, json_mode, int(num_predict) if num_predict else None,
                  self.supports_images and bool(getattr(self.settings, "cloud_send_images", True)))
        self.last_stats = st = {"chars": sum(len(t) for _r, t, _i in ask.turns) + len(ask.system), "model": model,
                                "provider": self.provider}
        t0, tries, renewed = time.monotonic(), 0, False
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    raise Cancelled()
                ask.dropped = set(self._drops.get(model, ()))
                if json_mode:
                    ask.for_json(native=bool(self.JSON_PARAM) and self.JSON_PARAM not in ask.dropped)
                out: list[str] = []
                try:
                    self._exchange(ask, out, st, t0, _JsonStop() if stop_json else None, on_token, cancel)
                    self._note(None)
                    with self._check_lock:             # udane zapytanie = działa; status() nie musi pytać sieci
                        self._checked, self._checked_at = (True, ""), time.monotonic()
                    text = strip_think("".join(out))
                    if not text and st.get("done_reason") == "length":
                        raise CloudError(tr("Model zużył cały limit odpowiedzi na „myślenie”. Spróbuj ponownie albo wybierz "
                                            "inny model."))
                    return first_json(text) if json_mode else text
                except HttpError as e:
                    kind = self._classify(e)
                    log.info("Chmura %s, model %s: błąd %s (%s)", self.provider, model, e, kind)
                    if out:                            # część odpowiedzi już pokazana – ponowienie by ją zdublowało
                        failure = interrupted() if kind == "server" else self._user_error(e, model)
                    elif kind in ("rate", "server"):
                        tries += 1
                        wait = e.retry_after if e.retry_after is not None else \
                            BACKOFF[min(tries, len(BACKOFF)) - 1] * random.uniform(0.8, 1.2)
                        if tries < ATTEMPTS and wait <= MAX_WAIT:
                            self._sleep(wait, cancel)
                            continue
                        failure = self._user_error(e, model)
                    elif kind == "auth" and e.status == 401 and not renewed and self._renew():
                        renewed = True
                        continue
                    elif kind in ("other", "images") and self._drop(e, model, ask):
                        continue
                    else:
                        failure = self._user_error(e, model)
                raise failure                          # poza except: surowa odpowiedź serwera nie zostaje w łańcuchu
        except LLMError as e:
            self._note(e)
            raise
        finally:
            st["total_s"] = time.monotonic() - t0
            log.info("Chmura %s, model %s: wejście %s tok., wyjście %s tok., %.1f s, %s", self.provider, model,
                     st.get("prompt_eval_count", "?"), st.get("eval_count", "?"), st["total_s"],
                     "przerwane po JSON" if st.get("stopped_json") else st.get("done_reason", "?"))

    def _drop(self, e: HttpError, model: str, ask: Ask) -> bool:
        """Serwer odrzucił parametr opcjonalny → pomijaj go dla tego modelu i spróbuj ponownie."""
        about = f"{e.param} {e.message}"
        for name, pattern in self.OPTIONAL.items():
            if name in ask.sent and re.search(pattern, about, re.I):
                self._drops.setdefault(model, set()).add(name)
                log.info("Chmura %s: model %s nie przyjmuje „%s” – pomijam", self.provider, model, name)
                return True
        return False

    @staticmethod
    def _sleep(seconds: float, cancel) -> None:
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            if cancel is not None and cancel.is_set():
                raise Cancelled()
            time.sleep(min(0.1, left))

    def _exchange(self, ask: Ask, out: list[str], st: dict, t0: float, scan: Optional[_JsonStop], on_token, cancel) -> None:
        """Jedno wysłanie zapytania i odbiór strumienia. JEDYNE miejsce, w którym treść użytkownika wychodzi z komputera."""
        url, headers, body = self._url(ask.model), self._headers(), self._body(ask)
        ask.sent = set(body) | set(body.get("generationConfig") or ())
        headers = {**headers, "Accept": "text/event-stream", "Accept-Encoding": "identity"}
        reader = _Reader(lambda: request("POST", url, headers=headers, json_body=body, stream=True,
                                         timeout=(CONNECT_TIMEOUT, READ_TIMEOUT)))
        for k in ("first_s", "chunks", "done_reason", "stopped_json", "prompt_eval_count", "eval_count"):
            st.pop(k, None)
        done, json_end, size = "", 0.0, 0
        # bez limitu po stronie serwera (plan ChatGPT) pilnujemy długości sami – ok. 6 znaków na token to górna granica
        cut = ask.max_out * 6 if ask.max_out and self._no_server_limit(ask) else 0
        reader.start()
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    raise Cancelled()
                if json_end and time.monotonic() > json_end:
                    break
                try:
                    what, d = reader.q.get(timeout=0.1)
                except queue.Empty:
                    continue
                if what == "error":
                    if json_end:                       # odpowiedź jest już cała
                        break
                    raise d
                if what == "end":
                    break
                ev = self._parse(d)
                if ev.usage:
                    st.update({k: v for k, v in ev.usage.items() if v is not None})
                if ev.error:
                    if json_end:
                        break
                    raise ev.error
                if ev.text and not json_end:
                    st.setdefault("first_s", time.monotonic() - t0)
                    st["chunks"] = st.get("chunks", 0) + 1
                    out.append(ev.text)
                    size += len(ev.text)
                    if on_token:
                        on_token(ev.text)
                    if scan is not None and scan.feed(ev.text):
                        st["stopped_json"] = True
                        json_end = time.monotonic() + JSON_TAIL
                    elif cut and size > cut:
                        done = "length"
                        break
                if ev.done:
                    done = ev.done
                    if self._last_event(d):
                        break
        finally:
            reader.close()
        if not done and not json_end and self.needs_done:
            raise interrupted()
        st["done_reason"] = done or "stop"
        if done == "refusal" and not json_end:
            raise HttpError(200, "refusal", kind="refusal")

    def _no_server_limit(self, ask: Ask) -> bool:
        return False

    def _last_event(self, d: dict) -> bool:
        """Czy po zdarzeniu z powodem zakończenia nic już nie przyjdzie (zużycie tokenów bywa osobno)."""
        return False

    @staticmethod
    def out_limit(ask: Ask) -> Optional[int]:
        """Limit tokenów dla serwera: num_predict dotyczy widocznego tekstu, a dostawcy wliczają też „myślenie”."""
        return ask.max_out + THINK_ROOM if ask.max_out else None

    # -- komunikaty
    def _user_error(self, e: HttpError, model: str) -> CloudError:
        kind, name = self._classify(e), self.label
        if kind == "auth":
            return CloudError(tr("{name} nie przyjmuje klucza API – jest błędny albo został wycofany. Wklej nowy klucz "
                                 "w Ustawieniach.", name=name), kind, self.key_url)
        if kind == "funds":
            return CloudError(tr("Na koncie {name} skończyły się środki albo limit wydatków. Doładuj konto lub zmień limit "
                                 "i spróbuj ponownie.", name=name), kind, self.billing_url)
        if kind == "rate":
            return CloudError(tr("{name} chwilowo nie przyjmuje więcej zapytań (limit). Odczekaj kilka minut i spróbuj "
                                 "ponownie.", name=name), kind, self.billing_url)
        if kind == "server":
            return CloudError(tr("{name} jest teraz przeciążone albo ma awarię. Spróbuj ponownie za kilka minut.",
                                 name=name), kind)
        if kind == "context":
            return CloudError(tr("Tekst jest za długi dla tego modelu. Wybierz inny model albo podziel materiał."), kind)
        if kind == "model":
            return CloudError(tr("Model {model} nie jest dostępny na tym koncie {name}. Wybierz inny w Ustawieniach.",
                                 model=model or "?", name=name), kind)
        if kind == "refusal":
            return CloudError(tr("Model odmówił odpowiedzi – zadziałał filtr treści dostawcy. Spróbuj z innym fragmentem "
                                 "albo innym modelem."), kind)
        if kind == "images":
            return CloudError(tr("Ten model nie przyjmuje obrazów. Wybierz inny model albo wyłącz wysyłanie slajdów."), kind)
        if kind == "region":
            return CloudError(tr("{name} nie działa w tym kraju albo regionie.", name=name), kind)
        detail = mask(re.sub(r"\s+", " ", e.message)).strip()[:200]
        return CloudError(tr("{name} zwróciło błąd {code}: {detail}", name=name, code=e.status,
                             detail=detail or e.code or tr("bez opisu")), "other")


def usage(inp: Any, out: Any, **extra: Any) -> dict:
    """Zużycie tokenów pod nazwami, których używa reszta aplikacji (jak w Ollamie)."""
    return {"prompt_eval_count": inp, "eval_count": out, **extra}


def money(x: float) -> str:
    return f"${num(x, 2)}" if is_en() else f"{num(x, 2)} $"
