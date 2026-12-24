"""OpenRouter: logowanie kontem (OAuth PKCE, bez rejestracji aplikacji) i API zgodne z OpenAI.

Dokumentacja: openrouter.ai/docs/guides/overview/auth/oauth, /docs/api_reference/overview, /docs/api-reference/errors."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlencode

from ..i18n import tr
from . import catalog_cloud, oauth, secrets
from .base import Cancelled
from .cloud_common import APP_TITLE, APP_URL, EFFORT, Ask, CloudError, HttpError, classify, get_json, read_json, request
from .cloud_openai import ChatCompletionsBackend, bearer

AUTH_URL = "https://openrouter.ai/auth"
API_BASE = "https://openrouter.ai/api/v1"
DEFAULT_OUT = 16_384          # bez limitu OpenRouter rezerwuje środki na największą możliwą odpowiedź modelu (błąd 402)


class OpenRouterBackend(ChatCompletionsBackend):
    provider = "openrouter"
    needs_done = True
    key_url = "https://openrouter.ai/settings/keys"
    billing_url = "https://openrouter.ai/settings/credits"
    OPTIONAL = {**ChatCompletionsBackend.OPTIONAL, "reasoning": r"reasoning|effort"}

    def __init__(self, settings):
        super().__init__(settings)
        self.label = "OpenRouter"

    def _base(self) -> str:
        return API_BASE

    def credentials_problem(self) -> str:
        return "" if self.key() else tr("Zaloguj się na konto OpenRouter w Ustawieniach.")

    def _headers(self) -> dict:
        # nazwa i strona aplikacji (nie użytkownika) – tak prosi OpenRouter; nagłówki tylko w ASCII
        return {**bearer(self), "HTTP-Referer": APP_URL, "X-Title": APP_TITLE}

    def _body(self, ask: Ask) -> dict:
        body = super()._body(ask)
        body.pop("stream_options", None)        # zużycie przychodzi zawsze w ostatnim zdarzeniu
        if "max_tokens" not in ask.dropped:
            body["max_tokens"] = self.out_limit(ask) or DEFAULT_OUT
        if "reasoning" not in ask.dropped:
            body["reasoning"] = {"effort": EFFORT, "exclude": True}
        return body

    def _classify(self, e: HttpError) -> str:
        if e.status == 402 and e.retry_after is not None:        # chwilowa blokada środków przez równoległe zapytania
            return "rate"
        if e.status == 403:
            if re.search(r"budget|limit|spend", e.message, re.I):
                return "funds"
            if re.search(r"moderation|flagged|policy|refus|guardrail", e.message + e.code, re.I):
                return "refusal"
        return classify(e)

    def _fetch_models(self, timeout: Any) -> list[str]:
        # /models odpowiada też bez klucza, więc osobno sprawdzamy, czy klucz działa
        _remember(get_json(API_BASE + "/key", self._headers(), timeout))
        d = get_json(API_BASE + "/models", self._headers(), timeout)
        out = []
        for m in d.get("data", []):
            arch = m.get("architecture") or {}
            mid = str(m.get("id") or "")
            if mid and "text" in (arch.get("output_modalities") or ["text"]) and not mid.endswith(":batch"):
                out.append(mid)
        return catalog_cloud.order(self.provider, out)


def login(cancel=None, on_url=None, spend_limit: float = 0) -> dict:
    """Pełne logowanie; klucz trafia do magazynu haseł. Zwraca stan klucza (jak key_info). spend_limit – proponowany
    limit wydatków klucza w dolarach (użytkownik może go zmienić na stronie)."""
    verifier, challenge = oauth.pkce_pair()
    state = oauth.random_token()

    def url(redirect: str) -> str:
        q = {"callback_url": redirect, "code_challenge": challenge, "code_challenge_method": "S256", "state": state,
             "key_label": APP_TITLE}
        if spend_limit > 0:
            q["limit"] = f"{spend_limit:.2f}"
        return AUTH_URL + "?" + urlencode(q)

    params, _redirect = oauth.run_loopback_flow(url, "/callback", cancel=cancel, state=state, on_url=on_url,
                                                host="localhost", bare_code=True, stateless_denial=True)
    if params.get("error") or not params.get("code"):
        raise CloudError(tr("Logowanie przerwane – konto nie zostało połączone."), "auth")
    failure = None
    try:
        d = read_json(request("POST", API_BASE + "/auth/keys", json_body={
            "code": params["code"], "code_verifier": verifier, "code_challenge_method": "S256"}))
        key = d.get("key") if isinstance(d, dict) else None
    except HttpError as e:
        key, failure = None, e.status
    if not key:
        raise CloudError(tr("OpenRouter nie dokończył logowania (kod {code}). Spróbuj ponownie.", code=failure or "?"), "auth")
    if cancel is not None and cancel.is_set():
        raise Cancelled()
    secrets.set_secret("openrouter", str(key))
    try:
        return key_info()
    except (HttpError, CloudError):
        return {}


_last_info: dict = {}


def _remember(d: Any) -> dict:
    data = d.get("data") if isinstance(d, dict) else None
    data = data if isinstance(data, dict) else {}
    info = {k: data.get(k) for k in ("limit", "limit_remaining", "usage", "is_free_tier")}
    _last_info.clear()
    _last_info.update(info)
    return info


def key_info() -> dict:
    """{limit, limit_remaining, usage, is_free_tier} klucza (dolary; None = brak limitu). Sieć."""
    key = secrets.get_secret("openrouter") or ""
    return _remember(get_json(API_BASE + "/key", {"Authorization": "Bearer " + key}))


def last_info() -> dict:
    """Ostatnio pobrany stan klucza (bez sieci); {} gdy jeszcze nieznany."""
    return dict(_last_info)


def forget_info() -> None:
    _last_info.clear()
