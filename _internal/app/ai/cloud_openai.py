"""OpenAI (Responses API, klucz użytkownika) oraz dowolny serwer zgodny z OpenAI (chat/completions).

Dokumentacja: developers.openai.com/api/docs/guides/{structured-outputs,reasoning,error-codes}."""
from __future__ import annotations

import re
from typing import Any

from ..i18n import tr
from . import catalog_cloud
from .cloud_common import (EFFORT, Ask, CloudBackend, CloudError, HttpError, Out, error_fields, get_json,
                           usage)

OPENAI_BASE = "https://api.openai.com/v1"

# modele czatu z /v1/models: bez dźwięku, obrazów, wersji specjalnych i kopii z datą w nazwie
_CHAT = re.compile(r"^(gpt-[4-9]|gpt-\d\d|o\d)")
_NOT_CHAT = re.compile(r"audio|realtime|image|tts|transcribe|search|codex|instruct|cyber|rosalind|embedding|live|"
                       r"-\d{4}-\d{2}-\d{2}$|-\d{4}$")


class ResponsesBackend(CloudBackend):
    """Wspólne dla klucza OpenAI i planu ChatGPT: POST /v1/responses ze strumieniem zdarzeń."""

    JSON_PARAM = "text"
    OPTIONAL = {"text": r"\btext\b|json_object|response.?format", "reasoning": r"reasoning|effort"}

    def _base(self) -> str:
        return OPENAI_BASE

    def _url(self, model: str) -> str:
        return self._base() + "/responses"

    def _body(self, ask: Ask) -> dict:
        items = []
        for role, text, images in ask.turns:
            kind = "output_text" if role == "assistant" else "input_text"
            parts: list[dict] = [{"type": kind, "text": text}]
            parts += [{"type": "input_image", "image_url": "data:image/jpeg;base64," + b, "detail": "auto"} for b in images]
            items.append({"role": role, "content": parts})
        body: dict[str, Any] = {"model": ask.model, "input": items, "store": False, "stream": True}
        if ask.system:
            body["instructions"] = ask.system
        if "reasoning" not in ask.dropped:
            body["reasoning"] = {"effort": EFFORT}
        if ask.json_mode and "text" not in ask.dropped:
            body["text"] = {"format": {"type": "json_object"}}
        return body

    def _parse(self, d: dict) -> Out:
        t = d.get("type", "")
        if t == "response.output_text.delta":
            return Out(str(d.get("delta") or ""))
        if t in ("response.completed", "response.incomplete"):
            r = d.get("response") or {}
            u = r.get("usage") or {}
            done = "stop"
            if t == "response.incomplete":
                why = (r.get("incomplete_details") or {}).get("reason", "")
                done = "refusal" if why == "content_filter" else "length"
            return Out(done=done, usage=usage(u.get("input_tokens"), u.get("output_tokens")))
        if t == "response.refusal.done":
            return Out(error=HttpError(200, "refusal", kind="refusal"))
        if t in ("response.failed", "error") or (not t and d.get("error")):
            return Out(error=stream_error(d.get("response") or d))
        return Out()

    def _last_event(self, d: dict) -> bool:
        return True


def stream_error(d: dict) -> HttpError:
    """Błąd w trakcie strumienia: status HTTP był 200, więc rodzaj ustalamy po kodzie."""
    f = error_fields(d)
    code, msg = str(f.get("code") or f.get("type") or ""), str(f.get("message") or "")
    status = int(code) if code.isdigit() else 0
    if not status:
        status = 429 if re.search(r"rate_limit|slow_down|too_many", code) else \
            400 if re.search(r"invalid|context|unsupported", code) else 500
    return HttpError(status, code, msg, str(f.get("param") or ""))


class OpenAIBackend(ResponsesBackend):
    provider = "openai"
    label = "OpenAI"
    key_url = "https://platform.openai.com/api-keys"
    billing_url = "https://platform.openai.com/settings/organization/billing/overview"

    def _headers(self) -> dict:
        return bearer(self)

    def _body(self, ask: Ask) -> dict:
        body = super()._body(ask)
        if limit := self.out_limit(ask):
            body["max_output_tokens"] = limit
        return body

    def _fetch_models(self, timeout: Any) -> list[str]:
        d = get_json(self._base() + "/models", self._headers(), timeout)
        ids = [str(m.get("id")) for m in d.get("data", []) if isinstance(m, dict)]
        return catalog_cloud.order(self.provider, [m for m in ids if _CHAT.match(m) and not _NOT_CHAT.search(m)])


def bearer(b: CloudBackend, required: bool = True) -> dict:
    key = b.key()
    if not key and required:
        raise CloudError(b.credentials_problem() or tr("Brak klucza API {name}. Dodaj go w Ustawieniach.", name=b.label),
                         "auth", b.key_url)
    return {"Authorization": "Bearer " + key} if key else {}


class ChatCompletionsBackend(CloudBackend):
    """POST {adres}/chat/completions – własny adres zgodny z OpenAI; bazuje na nim też OpenRouter."""

    provider = "custom"
    label = "AI"
    needs_done = False                   # proste serwery kończą strumień bez finish_reason
    JSON_PARAM = "response_format"
    OPTIONAL = {"response_format": r"response.?format|json_object|json mode", "temperature": r"temperature",
                "stream_options": r"stream.?options|include_usage", "max_tokens": r"max.?(completion.?)?tokens"}

    def __init__(self, settings):
        super().__init__(settings)
        self.label = tr("własny serwer AI")

    def _base(self) -> str:
        return str(getattr(self.settings, "cloud_base_url", "") or "").strip().rstrip("/")

    def credentials_problem(self) -> str:
        if not self._base():
            return tr("Wpisz adres serwera AI w Ustawieniach.")
        if not re.match(r"https?://[^/\s]+", self._base()):
            return tr("Adres serwera AI musi zaczynać się od https:// albo http://.")
        return ""

    def _url(self, model: str) -> str:
        return self._base() + "/chat/completions"

    def _headers(self) -> dict:
        problem = self.credentials_problem()
        if problem:
            raise CloudError(problem, "auth")
        return bearer(self, required=False)

    def _messages(self, ask: Ask) -> list[dict]:
        out: list[dict] = [{"role": "system", "content": ask.system}] if ask.system else []
        for role, text, images in ask.turns:
            content: Any = text
            if images:
                content = [{"type": "text", "text": text}] + [
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b}} for b in images]
            out.append({"role": role, "content": content})
        return out

    def _body(self, ask: Ask) -> dict:
        body: dict[str, Any] = {"model": ask.model, "messages": self._messages(ask), "stream": True}
        optional = {"temperature": ask.temperature, "stream_options": {"include_usage": True},
                    "max_tokens": self.out_limit(ask),
                    "response_format": {"type": "json_object"} if ask.json_mode else None}
        body.update({k: v for k, v in optional.items() if v is not None and k not in ask.dropped})
        return body

    def _parse(self, d: dict) -> Out:
        if d.get("error"):
            return Out(error=stream_error(d))
        u = d.get("usage") or {}
        got = usage(u.get("prompt_tokens"), u.get("completion_tokens"), cost_usd=u.get("cost")) if u else None
        choice = (d.get("choices") or [{}])[0] or {}
        msg = choice.get("delta") or choice.get("message") or {}
        why = choice.get("finish_reason") or ""
        done = {"": "", "length": "length", "content_filter": "refusal"}.get(why, "stop")
        return Out(msg.get("content") or "", done, got)

    def _fetch_models(self, timeout: Any) -> list[str]:
        d = get_json(self._base() + "/models", self._headers(), timeout)
        items = d.get("data", []) if isinstance(d, dict) else d
        return [str(m["id"]) for m in items if isinstance(m, dict) and m.get("id")]
