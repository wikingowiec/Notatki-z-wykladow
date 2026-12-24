"""Logowanie w przeglądarce: PKCE i jednorazowy serwer pętli zwrotnej na 127.0.0.1 (bez Qt).

Interfejs może podmienić otwieranie przeglądarki (set_browser_opener, np. QDesktopServices) i – gdy przeglądarka nie wróci
do aplikacji – przekazać wklejony adres przez submit_manual()."""
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import logging
import queue
import secrets as _rnd
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable, Iterable, Optional
from urllib.parse import parse_qs, urlsplit

from ..i18n import lang, tr
from .base import Cancelled, LLMError

log = logging.getLogger(__name__)
_opener: Callable[[str], object] = webbrowser.open
_active: Optional["_Flow"] = None
_active_lock = threading.Lock()


def set_browser_opener(fn: Optional[Callable[[str], object]]) -> None:
    """fn(url) – np. w interfejsie Qt. Uwaga: wołane z wątku logowania. None = webbrowser.open."""
    global _opener
    _opener = fn or webbrowser.open


def random_token() -> str:
    return _rnd.token_urlsafe(32)


def pkce_pair() -> tuple[str, str]:
    """(code_verifier, code_challenge S256)."""
    verifier = _rnd.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return verifier, base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


class _Flow:
    """Jedno logowanie: czeka na pierwszy poprawny powrót (z serwera albo wklejony ręcznie)."""

    def __init__(self, path: str, state: str, bare_code: bool, stateless_denial: bool):
        self.path, self.state, self.bare_code, self.stateless_denial = path, state, bare_code, stateless_denial
        self.result: "queue.Queue[dict]" = queue.Queue(maxsize=1)
        self._taken = False               # pierwszy przyjęty powrót zamyka logowanie – także po odebraniu wyniku
        self._lock = threading.Lock()

    def offer(self, params: dict[str, list[str]]) -> bool:
        """Przyjmij parametry powrotu. False = nie dotyczą tego logowania (czekamy dalej)."""
        if any(len(v) != 1 for v in params.values()):
            return False
        p = {k: v[0] for k, v in params.items()}
        if not (p.get("code") or p.get("error")):
            return False
        given = p.get("state")
        if given is None:
            # OpenRouter nie oddaje state, gdy użytkownik odmówi – taki powrót może najwyżej przerwać logowanie
            if not (self.stateless_denial and p.get("error") and not p.get("code")):
                return False
        elif not hmac.compare_digest(given.encode(), self.state.encode()):
            return False
        return self._put(p)

    def _put(self, p: dict) -> bool:
        with self._lock:
            if self._taken:
                return False
            self._taken = True
        self.result.put_nowait(p)
        return True

    def paste(self, text: str) -> bool:
        text = text.strip()
        if "code=" in text or "error=" in text:
            return self.offer(parse_qs(urlsplit(text).query if "?" in text else text))
        if self.bare_code and text and not any(c.isspace() for c in text) and "://" not in text:
            return self._put({"code": text})
        return False


def _page(title: str, text: str) -> tuple[bytes, str]:
    script = 'history.replaceState(null,"","/");'       # kod logowania znika z paska adresu i historii
    sha = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    body = (f'<!doctype html><html lang="{lang()}"><meta charset="utf-8"><title>{html.escape(title)}</title>'
            '<meta name="viewport" content="width=device-width"><style>:root{color-scheme:light dark}'
            'body{font:18px/1.5 system-ui,sans-serif;max-width:30rem;margin:18vh auto;padding:0 24px}'
            'h1{font-size:26px;line-height:1.25}</style>'
            f'<h1>{html.escape(title)}</h1><p>{html.escape(text)}</p><script>{script}</script></html>')
    return body.encode("utf-8"), sha


class _Handler(BaseHTTPRequestHandler):
    timeout = 10
    server: "_Server"

    def log_message(self, *_a) -> None:        # domyślny log wypisałby adres z kodem logowania
        pass

    def _send(self, status: int, title: str, text: str) -> None:
        body, sha = _page(title, text)
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", f"default-src 'none'; style-src 'unsafe-inline'; "
                                                    f"script-src 'sha256-{sha}'; frame-ancestors 'none'")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        flow, port = self.server.flow, self.server.server_address[1]
        u = urlsplit(self.path)
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}") or u.path != flow.path:
            self.send_error(404)
            return
        params = parse_qs(u.query)
        if not flow.offer(params):
            self._send(400, tr("To nie jest odpowiedź na to logowanie"),
                       tr("Wróć do karty, w której zaczęło się logowanie, albo zacznij od nowa w aplikacji."))
        elif "error" in params:
            self._send(200, tr("Logowanie przerwane"), tr("Możesz wrócić do aplikacji i spróbować ponownie."))
        else:
            self._send(200, tr("Gotowe – możesz wrócić do aplikacji"),
                       tr("Aplikacja kończy logowanie. Tę kartę można zamknąć."))


class _Server(ThreadingHTTPServer):
    # osobne wątki: przeglądarki otwierają zapasowe, puste połączenia, które zatrzymałyby pętlę
    daemon_threads = True
    block_on_close = False
    # Windows: SO_REUSEADDR pozwoliłoby innemu programowi podłączyć się pod ten sam port
    allow_reuse_address = sys.platform != "win32"
    timeout = 0.2

    def __init__(self, port: int, flow: _Flow):
        self.flow = flow
        super().__init__(("127.0.0.1", port), _Handler)

    def server_bind(self) -> None:
        if sys.platform == "win32":
            import socket
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)  # type: ignore[attr-defined]
        super().server_bind()

    def handle_error(self, request, client_address) -> None:
        log.info("Logowanie: przerwane połączenie z przeglądarką")


def submit_manual(text: str) -> bool:
    """Wklejony przez użytkownika adres z przeglądarki (albo sam kod, gdy dostawca na to pozwala).
    False = nic nie czeka na logowanie albo wklejono coś innego."""
    with _active_lock:
        flow = _active
    return flow is not None and flow.paste(text)


def login_active() -> bool:
    with _active_lock:
        return _active is not None


def run_loopback_flow(build_url: Callable[[str], str], path: str = "/callback", port_candidates: Iterable[int] = (0,),
                      timeout: float = 600, cancel=None, open_browser: bool = True, *, state: str,
                      on_url: Optional[Callable[[str], None]] = None, host: str = "127.0.0.1",
                      bare_code: bool = False, stateless_denial: bool = False) -> tuple[dict, str]:
    """Otwórz stronę logowania i poczekaj na powrót do http://<host>:<port><path>. Zwraca (parametry, redirect_uri).

    port 0 = dowolny wolny. on_url(adres) – np. żeby pokazać „Skopiuj adres”. Serwer słucha tylko na 127.0.0.1; powrót
    z innym state jest odrzucany bez przerywania logowania. Rzuca Cancelled albo LLMError. Blokuje – wołaj w wątku."""
    global _active
    flow = _Flow(path, state, bare_code, stateless_denial)
    with _active_lock:
        if _active is not None:
            raise LLMError(tr("Logowanie już trwa – dokończ je w przeglądarce albo anuluj."))
        _active = flow
    server = None
    try:
        for port in port_candidates:
            try:
                server = _Server(port, flow)
                break
            except OSError:
                continue
        if server is None:
            raise LLMError(tr("Nie udało się przygotować logowania – port jest zajęty. Zamknij inne programy i spróbuj "
                              "ponownie."))
        redirect = f"http://{host}:{server.server_address[1]}{path}"
        url = build_url(redirect)
        if on_url:
            on_url(url)
        if open_browser:
            try:
                _opener(url)
            except Exception as e:  # noqa: BLE001 – użytkownik może otworzyć adres sam
                log.warning("Nie udało się otworzyć przeglądarki (%s)", type(e).__name__)
        end = time.monotonic() + timeout
        while flow.result.empty():
            if cancel is not None and cancel.is_set():
                raise Cancelled()
            if time.monotonic() > end:
                raise LLMError(tr("Minął czas na zalogowanie. Spróbuj ponownie."))
            server.handle_request()             # najwyżej 0,2 s
        return flow.result.get_nowait(), redirect
    finally:
        if server is not None:
            server.server_close()
        with _active_lock:
            _active = None
