"""AI wbudowane w aplikację (nowe w 2.4): modele GGUF w llama-server, bez Ollamy i bez osobnej instalacji.

Dla instalatora, Ustawień i odinstalowania: install_plan(), install(), remove_model(), remove_all(), disk_usage(),
shutdown(). Silnik i procesy – engine.py, dane modeli – catalog.py."""
from __future__ import annotations

import http.client
import json
import logging
import shutil
import socket
import threading
import time
from pathlib import Path
from typing import Callable, NamedTuple, Optional

from .. import perf
from ..i18n import tr
from . import catalog, engine
from .base import Cancelled, JsonEnd, LLMBackend, LLMError, Progress, strip_think

log = logging.getLogger(__name__)
READ_TIMEOUT = 1800         # czytanie długiego promptu na samym procesorze może trwać kilkanaście minut
UNLOAD_WAIT = 3.0

# json_mode: własna gramatyka zamiast response_format. llama-server dokleja tam do gramatyki początek odpowiedzi
# z szablonu i przy słowniku takim jak w Bieliku (spacja po <|im_start|>) kończy się to błędem 400.
# Odstępy ograniczone, bo modele potrafią sypać pustymi znakami bez końca.
JSON_GRAMMAR = r'''root ::= " "? object
value ::= object | array | string | number | "true" | "false" | "null"
object ::= "{" ws ( string ":" ws value ws ("," ws string ":" ws value ws)* )? "}"
array ::= "[" ws ( value ws ("," ws value ws)* )? "]"
string ::= "\"" ( [^"\\\x7F\x00-\x1F] | "\\" (["\\/bfnrt] | "u" [0-9a-fA-F]{4}) )* "\""
number ::= "-"? ("0" | [1-9] [0-9]{0,15}) ("." [0-9]{1,16})? ([eE] [-+]? [0-9]{1,3})?
ws ::= " "? | "\n" [ \t]{0,20}
'''


class _Dropped(Exception):
    """Serwer zerwał połączenie w trakcie odpowiedzi."""


class _TooLong(Exception):
    def __init__(self, tokens: int):
        super().__init__(tokens)
        self.tokens = tokens


# --------------------------------------------------------------------------------------- co pobrać (instalator, Ustawienia)
class PlanItem(NamedTuple):
    key: str                 # "engine" albo nazwa modelu z katalogu
    label: str               # dla użytkownika
    size: int                # bajty pobierania
    present: bool            # już jest na dysku


def _profile(settings) -> str:
    """Profil sprzętu; „własny” albo nieustalony → zalecany dla wykrytego sprzętu (bez uruchamiania wykrywania)."""
    p = getattr(settings, "hw_profile", "") or ""
    if p in perf.ORDER:
        return p
    hw = getattr(settings, "hw_info", None) or {}
    return perf.recommend(hw)[0] if hw.get("t") else "zrownowazony"


def _model_for(kind: str, settings) -> str:
    field = {"main": "builtin_model", "fast": "builtin_model_fast", "vision": "builtin_vision_model"}[kind]
    name = str(getattr(settings, field, "") or "").strip()
    return name or perf.builtin_models(_profile(settings))[kind]


def needed_models(settings) -> list[str]:
    """Modele potrzebne przy obecnych ustawieniach (bez powtórzeń): główny, na żywo, do slajdów."""
    out = [_model_for("main", settings)]
    if getattr(settings, "live_notes", False):
        out.append(_model_for("fast", settings))
    if getattr(settings, "describe_slides", False):
        out.append(_model_for("vision", settings))
    return [m for m in dict.fromkeys(out) if m in catalog.MODELS]


def install_plan(settings) -> list[PlanItem]:
    """Co składa się na AI wbudowane i ile trzeba pobrać. Bez sieci (pierwszy raz może wykrywać sprzęt – ok. 1–8 s,
    więc wołaj w wątku). LLMError, gdy ten komputer nie jest obsługiwany."""
    variant = engine.variant_for(settings)
    if not variant:
        raise LLMError(engine.unsupported())
    out = [PlanItem("engine", tr("Silnik AI"), catalog.ENGINES[variant].size, bool(engine.installed()))]
    for key in needed_models(settings):
        m = catalog.MODELS[key]
        out.append(PlanItem(key, tr("Model {name}", name=m.title), m.size, engine.has_model(key)))
    return out


def install(settings, progress: Optional[Progress] = None, cancel=None) -> None:
    """Pobiera wszystko, czego brakuje z install_plan(). progress(opis, 0..1 całości). Można przerwać i wznowić.
    Rzuca Cancelled albo LLMError."""
    with engine.install_guard(cancel):
        todo = [i for i in install_plan(settings) if not i.present]
        _install(settings, todo, progress, cancel)


def _install(settings, todo: list[PlanItem], progress: Optional[Progress], cancel) -> None:
    """Wewnątrz install_guard()."""
    total, done = sum(i.size for i in todo) or 1, 0
    engine.check_space(engine.ai_dir(), sum(i.size for i in todo) - _partial_bytes())
    for i in todo:
        def report(a: int, b: int, i=i, base=done) -> None:
            if progress:
                text = tr("{what}: {done} z {total}", what=i.label, done=_fmt(a), total=_fmt(b))
                progress(text, min(1.0, (base + min(a, i.size)) / total))
        report(0, i.size)
        if i.key == "engine":
            engine.install_for(settings, report, cancel)
        else:
            engine.download_model(i.key, report, cancel)
        done += i.size
    engine.server.last_error = ("", 0.0)
    if progress and todo:
        progress(tr("Gotowe"), 1.0)


def _fmt(n: int) -> str:
    return perf.fmt_gb(n / 1e9) if n >= 1e9 else f"{n / 1e6:.0f} MB"


def _partial_bytes() -> int:
    return sum(_size(p) for d in (engine.models_dir(), engine.engine_root() / "download") if d.is_dir()
               for p in d.glob("*.part"))


def _size(p: Path) -> int:
    try:
        return p.stat().st_size
    except OSError:
        return 0


def disk_usage() -> int:
    """Ile bajtów na dysku zajmuje AI wbudowane (silnik, modele, niedokończone pobierania)."""
    root = engine.ai_dir()
    return sum(_size(p) for p in root.rglob("*") if p.is_file() and not p.is_symlink()) if root.is_dir() else 0


def remove_model(key: str) -> None:
    """Usuwa jeden pobrany model (także niedokończony). LLMError, gdy plik jest zajęty."""
    if engine.server.model == key:
        engine.server.stop()
    with engine.install_guard():
        for f in catalog.MODELS[key].files:
            for p in engine.models_dir().glob(f.name + "*"):
                try:
                    p.unlink()
                except OSError as e:
                    raise LLMError(tr("Nie udało się usunąć pliku {name}.", name=p.name)) from e


def remove_all() -> bool:
    """Zatrzymuje silnik i usuwa cały folder AI wbudowanego. False = coś zostało (zajęty plik)."""
    engine.server.stop()
    engine.kill_orphan()
    root = engine.ai_dir()
    for _ in range(5):                       # Windows zwalnia pliki chwilę po zakończeniu procesu
        shutil.rmtree(root, ignore_errors=True)
        if not root.exists():
            break
        time.sleep(0.5)
    try:
        engine.log_file().unlink(missing_ok=True)
    except OSError:
        pass
    return not root.exists()


def shutdown() -> None:
    """Koniec pracy aplikacji (dzieje się też samo, przez atexit)."""
    engine.server.close()


# ------------------------------------------------------------------------------------------------------------ backend
class BuiltinBackend(LLMBackend):
    kind = "builtin"
    is_local = True
    supports_images = True          # modele do slajdów; dla konkretnego modelu – sees_images()
    supports_json = True
    parallel = 1

    def __init__(self, settings):
        self.settings = settings
        self.label = tr("Wbudowane AI")

    # -- możliwości
    def max_ctx(self, model: str) -> int:
        m = catalog.MODELS.get(model)
        return m.max_ctx if m else 8192

    def default_model(self, kind: str, settings) -> str:
        return perf.builtin_models(_profile(settings)).get(kind, "")

    @staticmethod
    def sees_images(model: str) -> bool:
        m = catalog.MODELS.get(model)
        return m is not None and m.mmproj is not None

    # -- stan
    def status(self) -> tuple[bool, str]:
        have = self.list_models()
        if not engine.installed():
            return False, (tr("Silnik AI nie jest pobrany. Pobierz go w Ustawieniach → Notatki AI.") if have else
                           tr("AI na tym komputerze nie jest jeszcze pobrane. Pobierz je w Ustawieniach → Notatki AI."))
        if not have:
            return False, tr("Brakuje modelu AI. Pobierz go w Ustawieniach → Notatki AI.")
        err = "" if engine.server.alive else engine.server.recent_error()
        return not err, err

    # -- modele
    def list_models(self) -> list[str]:
        return [k for k in catalog.MODELS if engine.has_model(k)]

    def has_model(self, model: str) -> bool:
        return engine.has_model(model)

    def ensure_model(self, model: str, progress: Optional[Progress] = None, cancel=None) -> None:
        if engine.has_model(model) and engine.installed():
            return
        m = catalog.MODELS.get(model)
        if m is None:
            raise LLMError(tr("Nieznany model AI: {name}. Wybierz inny w Ustawieniach.", name=model))
        with engine.install_guard(cancel):
            todo = []
            if not engine.installed():
                variant = engine.variant_for(self.settings)
                if not variant:
                    raise LLMError(engine.unsupported())
                todo.append(PlanItem("engine", tr("Silnik AI"), catalog.ENGINES[variant].size, False))
            if not engine.has_model(model):
                todo.append(PlanItem(model, tr("Model {name}", name=m.title), m.size, False))
            _install(self.settings, todo, progress, cancel)

    # -- zapytanie
    def _ensure(self, model: str, num_ctx: int, cancel) -> str:
        """Działający serwer z modelem (wewnątrz sesji). Zwraca wariant silnika."""
        if model not in catalog.MODELS:
            raise LLMError(tr("Nieznany model AI: {name}. Wybierz inny w Ustawieniach.", name=model))
        variant = engine.installed()
        if not variant:
            raise LLMError(self.status()[1])
        if not engine.has_model(model):
            raise LLMError(tr("Model {name} nie jest pobrany. Pobierz go w Ustawieniach → Notatki AI.",
                              name=catalog.MODELS[model].title))
        hw = getattr(self.settings, "hw_info", None) or {}
        engine.server.ensure(variant, model, min(num_ctx, self.max_ctx(model)), perf.cpu_threads(hw), cancel)
        return variant

    def chat(self, model: str, messages: list[dict], *, num_ctx: int = 16384, temperature: float = 0.3,
             json_mode: bool = False, on_token: Optional[Callable[[str], None]] = None, cancel=None,
             keep_alive: str = "10m", num_predict: Optional[int] = None, stop_json: bool = False) -> str:
        """Kontekst serwera jest stały: większy num_ctx uruchamia go od nowa, mniejszy – nie."""
        t0 = time.monotonic()
        self.last_stats = st = {"chars": sum(len(str(m.get("content", ""))) for m in messages), "num_ctx": num_ctx}
        body: dict = {"model": model, "messages": self._messages(model, messages), "stream": True,
                      "stream_options": {"include_usage": True}, "temperature": temperature, "repeat_penalty": 1.1,
                      "cache_prompt": True}
        if num_predict:
            body["max_tokens"] = int(num_predict)
        if json_mode:
            body["grammar"] = JSON_GRAMMAR
        srv = engine.server
        out: list[str] = []
        with srv.session(cancel):
            srv.keep = engine.keep_seconds(keep_alive)
            ctx = num_ctx
            try:
                while True:
                    was = srv.alive and srv.model == model and srv.ctx >= min(ctx, self.max_ctx(model))
                    variant = self._ensure(model, ctx, cancel)
                    proc = srv._proc
                    st.update({k: v for k, v in srv.info.items() if k != "load_s"}, num_ctx=srv.ctx)
                    if not was:
                        st["load_s"] = st.get("load_s", 0.0) + srv.info.get("load_s", 0.0)
                    try:
                        self._request(body, out, st, t0, JsonEnd() if stop_json else None, on_token, cancel)
                        break
                    except _TooLong as e:
                        # Ollama po cichu ucinała za długi tekst; tu powiększamy kontekst, jeśli model na to pozwala
                        need = e.tokens + int(num_predict or 1024)
                        if need > self.max_ctx(model) or need <= srv.ctx:
                            raise LLMError(tr("Tekst jest za długi dla tego modelu AI.")) from e
                        ctx = min(self.max_ctx(model), (need + 2047) // 2048 * 2048)
                        log.info("Silnik AI: prompt ma %d tokenów – kontekst %d", e.tokens, ctx)
                    except _Dropped as e:
                        if srv._proc is not proc or srv._closed:           # stop() / remove_all() / zamykanie
                            raise LLMError(tr("AI zostało zatrzymane.")) from e
                        for _ in range(20):                                # zerwane połączenie = proces właśnie pada
                            if not srv.alive:
                                break
                            time.sleep(0.1)
                        crashed = not srv.alive
                        log.warning("Silnik AI: przerwana odpowiedź (%s), proces %s\n%s", e,
                                    "padł" if crashed else "działa", engine._tail(engine.log_file(), 2000))
                        if out or not crashed or not srv.degrade(variant):
                            raise LLMError(tr("Silnik AI przerwał pracę. Spróbuj ponownie.")) from e
            finally:
                st["total_s"] = time.monotonic() - t0
        return strip_think("".join(out))

    def _messages(self, model: str, messages: list[dict]) -> list[dict]:
        out = []
        for m in messages:
            text, images = str(m.get("content", "")), m.get("images") or []
            if images and not self.sees_images(model):
                log.warning("Model %s nie widzi obrazów – pomijam %d", model, len(images))
                images = []
            content = [{"type": "text", "text": text}] if images else text
            if images:
                content = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b}}
                           for b in images] + content
            out.append({"role": m.get("role", "user"), "content": content})
        return out

    @staticmethod
    def _request(body: dict, out: list[str], st: dict, t0: float, scan: Optional[JsonEnd], on_token, cancel) -> None:
        """Jedno zapytanie. http.client zamiast requests: gniazdo można zamknąć z innego wątku, więc „Anuluj” działa
        od razu, także gdy serwer dopiero czyta prompt; nie używa też ustawień proxy."""
        srv = engine.server
        conn = http.client.HTTPConnection("127.0.0.1", srv.port, timeout=READ_TIMEOUT)
        done = threading.Event()

        def watch() -> None:
            while not done.wait(0.1):
                if cancel.is_set():
                    try:
                        if conn.sock is not None:
                            conn.sock.shutdown(socket.SHUT_RDWR)
                            return
                    except OSError:
                        return
        try:
            conn.connect()
            if cancel is not None:
                threading.Thread(target=watch, name="AICancel", daemon=True).start()
            conn.request("POST", "/v1/chat/completions", json.dumps(body).encode("utf-8"),
                         {"Content-Type": "application/json", "Authorization": "Bearer " + srv.key})
            sock_resp = conn.getresponse()
            if sock_resp.status != 200:
                _raise_error(sock_resp.read())
            finished = False
            while True:
                line = sock_resp.readline()
                if cancel is not None and cancel.is_set():
                    raise Cancelled()
                if not line:
                    break
                if not line.startswith(b"data:"):              # puste linie i „:” (podtrzymanie połączenia)
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    finished = True
                    break
                d = json.loads(data)
                if "error" in d:
                    _raise_error(data)
                _stats(d, st)
                for ch in d.get("choices") or []:
                    if ch.get("finish_reason"):
                        st["done_reason"], finished = ch["finish_reason"], True
                    tok = (ch.get("delta") or {}).get("content") or ""
                    if not tok:
                        continue
                    if "first_s" not in st:
                        st["first_s"] = time.monotonic() - t0      # ładowanie + czytanie promptu
                    st["chunks"] = st.get("chunks", 0) + 1
                    out.append(tok)
                    if on_token:
                        on_token(tok)
                    if scan is not None and scan.feed(tok):
                        st["stopped_json"] = True
                        return
            if not finished:
                raise _Dropped("koniec danych")
        except (OSError, http.client.HTTPException, AttributeError) as e:
            # AttributeError: http.client, gdy gniazdo zamknie się w trakcie czytania nagłówków
            if cancel is not None and cancel.is_set():
                raise Cancelled() from e
            raise _Dropped(type(e).__name__) from e
        finally:
            done.set()
            conn.close()

    # -- pamięć
    def unload(self, model: Optional[str] = None) -> None:
        srv = engine.server
        if not srv.alive or (model is not None and srv.model != model):
            return
        try:
            with srv.session(wait=UNLOAD_WAIT):
                if model is None or srv.model == model:
                    srv.stop()
        except TimeoutError:         # ktoś inny właśnie używa modelu – zwolni go bezczynność
            log.info("Silnik AI: %s zajęty – nie zwalniam", srv.model)

    def unload_others(self, keep: str) -> list[str]:
        cur = engine.server.model
        if not cur or cur == keep:
            return []
        self.unload(cur)
        return [cur] if engine.server.model != cur else []

    def warm_up(self, model: str, num_ctx: int) -> None:
        try:
            with engine.server.session():
                engine.server.keep = engine.keep_seconds("30m")
                self._ensure(model, num_ctx, None)
        except Exception as e:  # noqa: BLE001
            log.info("Wstępne ładowanie %s: %s", model, e)


def _stats(d: dict, st: dict) -> None:
    t = d.get("timings") or {}
    if t:
        st["prompt_eval_count"] = int(t.get("prompt_n") or 0) + int(t.get("cache_n") or 0)
        st["eval_count"] = int(t.get("predicted_n") or 0)
        st["prompt_eval_s"] = float(t.get("prompt_ms") or 0) / 1000
        st["eval_s"] = float(t.get("predicted_ms") or 0) / 1000
    u = d.get("usage") or {}
    if u:
        st["prompt_eval_count"] = u.get("prompt_tokens", st.get("prompt_eval_count", 0))
        st["eval_count"] = u.get("completion_tokens", st.get("eval_count", 0))


def _raise_error(raw: bytes) -> None:
    try:
        err = json.loads(raw)["error"]
        msg, typ, tokens = str(err.get("message", "")), err.get("type"), int(err.get("n_prompt_tokens") or 0)
    except (ValueError, KeyError, TypeError, AttributeError):
        msg, typ, tokens = "", "", 0
    if typ == "exceed_context_size_error":
        raise _TooLong(tokens)
    log.warning("Silnik AI: błąd %s: %s", typ, msg[:300])
    raise LLMError(tr("Silnik AI zgłosił błąd: {x}", x=msg[:200] or tr("nieznany")))
