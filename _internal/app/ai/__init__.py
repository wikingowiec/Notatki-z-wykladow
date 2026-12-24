"""Wspólna warstwa AI (nowe w 2.4): jeden interfejs (LLMBackend) dla AI wbudowanego, chmury i Ollamy.

Reszta aplikacji używa tylko get_llm(settings, rola) i backend_for(settings) – nikt poza tym pakietem nie tworzy
klienta konkretnego silnika."""
from .base import Cancelled, JsonEnd, LLMBackend, LLMError
from .registry import LLMChoice, ai_label, ai_mode, backend_for, get_llm, reset_cache, role_models

__all__ = ["Cancelled", "JsonEnd", "LLMBackend", "LLMChoice", "LLMError", "ai_label", "ai_mode", "backend_for",
           "get_llm", "reset_cache", "role_models"]
