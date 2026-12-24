"""Claude (Anthropic Messages API, klucz użytkownika). Logowanie kontem Claude w cudzych aplikacjach jest zabronione.

Dokumentacja: platform.claude.com/docs/en/models/sonnet-5-6/migration-guide (parametry), /docs/en/api/errors."""
from __future__ import annotations

from typing import Any

from . import catalog_cloud
from .cloud_common import EFFORT, Ask, CloudBackend, HttpError, Out, get_json, http_error, usage
from .cloud_openai import bearer

API_BASE = "https://api.anthropic.com/v1"
VERSION = "2023-06-01"
DEFAULT_OUT = 32_000                  # max_tokens jest w tym API obowiązkowe
_STATUS = {"overloaded_error": 529, "api_error": 500, "timeout_error": 504, "rate_limit_error": 429,
           "authentication_error": 401, "billing_error": 402, "permission_error": 403, "not_found_error": 404,
           "request_too_large": 413}


class AnthropicBackend(CloudBackend):
    provider = "anthropic"
    label = "Claude"
    key_url = "https://platform.claude.com/settings/keys"
    billing_url = "https://platform.claude.com/settings/billing"
    # Tryb JSON wymaga tu schematu, a prompty aplikacji go nie mają – JSON wymusza instrukcja w treści.
    supports_json = False
    # temperature celowo pomijamy: nowe modele Claude odrzucają ją błędem 400
    OPTIONAL = {"output_config": r"output_config|effort"}

    def _url(self, model: str) -> str:
        return API_BASE + "/messages"

    def _headers(self) -> dict:
        key = bearer(self)["Authorization"].removeprefix("Bearer ")
        return {"x-api-key": key, "anthropic-version": VERSION}

    def _body(self, ask: Ask) -> dict:
        turns = []
        for role, text, images in ask.turns:
            content: list[dict] = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b}}
                                   for b in images]
            turns.append({"role": role, "content": content + [{"type": "text", "text": text}]})
        body: dict[str, Any] = {"model": ask.model, "messages": turns, "stream": True,
                                "max_tokens": self.out_limit(ask) or DEFAULT_OUT}
        if ask.system:
            body["system"] = ask.system
        if "output_config" not in ask.dropped:
            body["output_config"] = {"effort": EFFORT}
        return body

    def _parse(self, d: dict) -> Out:
        t = d.get("type")
        if t == "content_block_delta":
            delta = d.get("delta") or {}
            return Out(delta.get("text") or "") if delta.get("type") == "text_delta" else Out()
        if t == "message_start":
            u = (d.get("message") or {}).get("usage") or {}
            return Out(usage=usage(u.get("input_tokens"), None))
        if t == "message_delta":
            why = (d.get("delta") or {}).get("stop_reason") or ""
            done = {"": "", "refusal": "refusal", "max_tokens": "length",
                    "model_context_window_exceeded": "length"}.get(why, "stop")
            return Out(done=done, usage=usage(None, (d.get("usage") or {}).get("output_tokens")))
        if t == "error":
            code = str((d.get("error") or {}).get("type") or "")
            return Out(error=http_error(_STATUS.get(code, 400), d))
        return Out()

    def _last_event(self, d: dict) -> bool:
        return True

    def _classify(self, e: HttpError) -> str:
        # limit wydatków ustawiony przez użytkownika przychodzi jako zwykłe 400 / 429
        if e.status in (400, 429) and any(w in e.message.lower() for w in ("spend limit", "usage limit", "spend cap")):
            return "funds"
        return super()._classify(e)

    def _fetch_models(self, timeout: Any) -> list[str]:
        d = get_json(API_BASE + "/models?limit=1000", self._headers(), timeout)
        return catalog_cloud.order(self.provider, [str(m["id"]) for m in d.get("data", []) if m.get("id")])
