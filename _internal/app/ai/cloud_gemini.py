"""Google Gemini (generateContent, klucz z AI Studio – jest darmowy próg).

Google poleca nowym projektom Interactions API, ale generateContent jest „w pełni wspierane”
(ai.google.dev/gemini-api/docs/migrate-to-interactions), nie zapisuje rozmów po stronie serwera i przyjmuje wszystko
w jednym zapytaniu. Myślenie: aistudio.google.com/docs/thinking?generate-content=true."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from . import catalog_cloud
from .cloud_common import (EFFORT, Ask, CloudBackend, HttpError, Out, classify, error_fields, get_json, http_error,
                           usage)
from .cloud_openai import bearer

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
_NOT_CHAT = re.compile(r"tts|image|live|embedding|robotics|banana|omni|transcribe|decision|computer|audio|translate|"
                       r"-\d{3}$")
_REFUSED = {"SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII", "LANGUAGE", "IMAGE_SAFETY"}


class GeminiBackend(CloudBackend):
    provider = "gemini"
    label = "Gemini"
    key_url = "https://aistudio.google.com/apikey"
    billing_url = "https://aistudio.google.com/usage"
    JSON_PARAM = "responseMimeType"
    # temperature celowo pomijamy: nowe modele ją ignorują
    OPTIONAL = {"thinkingConfig": r"thinking", "responseMimeType": r"mime.?type|json mode"}

    def _url(self, model: str) -> str:
        return f"{API_BASE}/models/{quote(model.removeprefix('models/'), safe='')}:streamGenerateContent?alt=sse"

    def _headers(self) -> dict:
        # klucz w nagłówku, nie w adresie – adresy trafiają do logów serwerów pośredniczących
        return {"x-goog-api-key": bearer(self)["Authorization"].removeprefix("Bearer ")}

    def _body(self, ask: Ask) -> dict:
        turns = []
        for role, text, images in ask.turns:
            parts: list[dict] = [{"inlineData": {"mimeType": "image/jpeg", "data": b}} for b in images]
            turns.append({"role": "model" if role == "assistant" else "user", "parts": parts + [{"text": text}]})
        cfg: dict[str, Any] = {}
        if limit := self.out_limit(ask):
            cfg["maxOutputTokens"] = limit
        if ask.json_mode and "responseMimeType" not in ask.dropped:
            cfg["responseMimeType"] = "application/json"
        # Flash-Lite domyślnie prawie nie „myśli” – poziom "low" tylko by go spowolnił
        if "thinkingConfig" not in ask.dropped and "flash-lite" not in ask.model:
            cfg["thinkingConfig"] = {"thinkingLevel": EFFORT}
        body: dict[str, Any] = {"contents": turns, "generationConfig": cfg}
        if ask.system:
            body["systemInstruction"] = {"parts": [{"text": ask.system}]}
        return body

    def _parse(self, d: dict) -> Out:
        if d.get("error"):
            code = error_fields(d).get("code")
            return Out(error=http_error(int(code) if str(code).isdigit() else 500, d))
        if (d.get("promptFeedback") or {}).get("blockReason"):
            return Out(error=HttpError(200, "refusal", kind="refusal"))
        u = d.get("usageMetadata") or {}
        got = usage(u.get("promptTokenCount"), (u.get("candidatesTokenCount") or 0) + (u.get("thoughtsTokenCount") or 0)) \
            if u else None
        c = (d.get("candidates") or [{}])[0] or {}
        text = "".join(p.get("text") or "" for p in (c.get("content") or {}).get("parts") or [] if not p.get("thought"))
        why = c.get("finishReason") or ""
        done = "" if not why else "length" if why == "MAX_TOKENS" else "refusal" if why in _REFUSED else "stop"
        return Out(text, done, got)

    def _last_event(self, d: dict) -> bool:
        return "usageMetadata" in d

    def _classify(self, e: HttpError) -> str:
        if re.search(r"api key not valid|api_key_invalid|api key expired|api key not found", e.message, re.I):
            return "auth"                    # Gemini zgłasza zły klucz jako 400
        if re.search(r"location is not supported", e.message, re.I):
            return "region"
        return classify(e)

    def _fetch_models(self, timeout: Any) -> list[str]:
        d = get_json(API_BASE + "/models?pageSize=1000", self._headers(), timeout)
        ids = [str(m.get("name") or "").removeprefix("models/") for m in d.get("models", [])
               if "generateContent" in (m.get("supportedGenerationMethods") or [])]
        return catalog_cloud.order(self.provider, [m for m in ids if m.startswith("gemini-") and not _NOT_CHAT.search(m)])
