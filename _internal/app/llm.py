"""Warstwa zgodności: klient Ollamy i wspólne klasy AI mieszkają od wersji 2.4 w pakiecie app/ai/.
Nowy kod: from .ai import get_llm, LLMError, Cancelled."""
from .ai.base import Cancelled, JsonEnd, LLMError
from .ai.ollama import OllamaBackend as Ollama

__all__ = ["Cancelled", "JsonEnd", "LLMError", "Ollama"]
