"""Zalecane modele chmurowe – jedyne miejsce z ich nazwami. Stan na 24.12.2026; źródła przy dostawcach.

Pierwszy model z listy jest domyślny; następne to kolejne wybory, gdy konto nie ma pierwszego."""
from __future__ import annotations

# "main" – notatki, pytania, egzamin „Dokładniej”; "fast" – notatki na żywo i „Szybciej”
RECOMMENDED: dict[str, dict[str, tuple[str, ...]]] = {
    # developers.openai.com/siwc/token-sharing-open-source/models-and-inference (przykłady: gpt-6.2-sol, gpt-6.1-sol);
    # obowiązuje lista /v1/models danego konta – dlatego kilka wyborów
    "chatgpt": {"main": ("gpt-6.2-sol", "gpt-6.1-sol", "gpt-6.1-terra"),
                "fast": ("gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol")},
    # developers.openai.com/api/docs/models, …/pricing: Sol 2/10 $, Terra 1/5 $, Luna 0,10/0,50 $ za mln tokenów
    "openai": {"main": ("gpt-6.2-sol", "gpt-6.1-terra"), "fast": ("gpt-6-luna", "gpt-6.1-terra")},
    # platform.claude.com/docs/en/models/overview: Sonnet 5.6 2/10 $, Haiku 5.5 od 0,10/0,50 $
    "anthropic": {"main": ("claude-sonnet-5-6", "claude-opus-5-6"), "fast": ("claude-haiku-5-5",)},
    # aistudio.google.com/docs/choosing-a-model, …/pricing: oba mają darmowy próg
    "gemini": {"main": ("gemini-helium", "gemini-3.8-flash"), "fast": ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")},
    # openrouter.ai/<model>: Helium 1,50/7,50 $, Luna 0,10/0,50 $, Claude Sonnet 5.6 2/10 $
    "openrouter": {"main": ("google/gemini-helium", "anthropic/claude-sonnet-5.6"),
                   "fast": ("openai/gpt-6-luna", "google/gemini-3.5-flash-lite")},
    "custom": {"main": (), "fast": ()},
}

# Ostrożny kontekst (tokeny) na zapytanie. Modele mają ok. 1 mln, ale OpenAI podnosi cenę powyżej 272 tys.,
# a Claude Haiku powyżej 100 tys. tokenów wejścia.
MAX_CTX = {"chatgpt": 128_000, "openai": 200_000, "anthropic": 100_000, "gemini": 200_000, "openrouter": 100_000,
           "custom": 32_768}


def candidates(provider: str, kind: str) -> tuple[str, ...]:
    """kind: "main" | "fast" | "vision" (slajdy opisuje model główny – wszystkie zalecane widzą obrazy)."""
    return RECOMMENDED.get(provider, {}).get("fast" if kind == "fast" else "main", ())


def default(provider: str, kind: str, available: list[str]) -> str:
    """Pierwszy zalecany model, który konto ma; gdy listy jeszcze nie znamy – po prostu pierwszy zalecany."""
    wanted = candidates(provider, kind)
    if available:
        for m in wanted:
            if m in available:
                return m
        if provider in ("chatgpt", "custom"):      # kolejność z serwera = zalecenie dostawcy
            return available[0]
    return wanted[0] if wanted else ""


def order(provider: str, models: list[str]) -> list[str]:
    """Zalecane na początku, reszta alfabetycznie, bez powtórzeń."""
    top = [m for kind in ("main", "fast") for m in candidates(provider, kind) if m in models]
    top = list(dict.fromkeys(top))
    return top + sorted(set(models) - set(top))
