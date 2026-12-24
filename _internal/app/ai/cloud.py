"""AI w chmurze – punkt wejścia (make_cloud_backend) i proste API dla instalatora i Ustawień (bez Qt).

login() i test_connection() blokują – wołaj je w wątku. Klucze i tokeny są tylko w magazynie haseł (secrets.py)."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable, Optional, Union

from ..i18n import tr
from . import cloud_chatgpt, cloud_openrouter, oauth, registry, secrets
from .registry import chatgpt_login_allowed, default_provider
from .cloud_anthropic import AnthropicBackend
from .cloud_chatgpt import ChatGPTBackend
from .cloud_common import APP_TITLE, APP_URL, CloudBackend, CloudError, HttpError, LLMOffline, money
from .cloud_gemini import GeminiBackend
from .cloud_openai import ChatCompletionsBackend, OpenAIBackend
from .cloud_openrouter import OpenRouterBackend

log = logging.getLogger(__name__)
_BACKENDS: dict[str, type[CloudBackend]] = {
    "chatgpt": ChatGPTBackend, "openrouter": OpenRouterBackend, "openai": OpenAIBackend, "anthropic": AnthropicBackend,
    "gemini": GeminiBackend, "custom": ChatCompletionsBackend}
KEY_PROVIDERS = ("openai", "anthropic", "gemini", "custom")
LOGIN_PROVIDERS = ("chatgpt", "openrouter")


@dataclass(frozen=True)
class AccountInfo:
    provider: str
    name: str = ""
    email: str = ""
    plan_ok: bool = True                     # False: zalogowany, ale zapytań wysyłać nie wolno (ChatGPT bez zgody na plan)
    balance: Optional[float] = None          # USD do wykorzystania (OpenRouter, gdy klucz ma limit)
    note: str = ""                           # jedno zdanie do pokazania pod nazwą konta
    manage_url: str = ""                     # „Zarządzaj użyciem”


@dataclass(frozen=True)
class ProviderInfo:
    id: str
    name: str
    method: str                              # "login" | "key"
    description: str
    price: str                               # krótko: płatne / darmowa wersja
    key_url: str = ""                        # skąd wziąć klucz (tylko "key")
    button: str = ""                         # napis na przycisku logowania (tylko "login"; ChatGPT ma własny, z wytycznych OpenAI)


def make_cloud_backend(settings) -> CloudBackend:
    """Silnik dla settings.cloud_provider. Bez sieci. Obiekt czyta zgodę i adres z settings na bieżąco."""
    p = getattr(settings, "cloud_provider", "") or default_provider()
    if p not in _BACKENDS:
        raise CloudError(tr("Nieznany dostawca AI w ustawieniach. Wybierz go ponownie."))
    if p == "chatgpt" and not chatgpt_login_allowed():
        raise CloudError(_no_chatgpt(), "auth")
    return _BACKENDS[p](settings)


def _no_chatgpt() -> str:
    return tr("Logowanie kontem ChatGPT nie jest dostępne w tej wersji aplikacji. Wybierz innego dostawcę AI "
              "w Ustawieniach.")


def providers() -> list[ProviderInfo]:
    """Opisy dostawców w kolejności do pokazania. Bez „chatgpt”, gdy chatgpt_login_allowed() na to nie pozwala."""
    out = [
        ProviderInfo("chatgpt", "ChatGPT", "login",
                     tr("Logujesz się swoim kontem ChatGPT, a aplikacja korzysta z Twojego planu."),
                     tr("Wymaga planu ChatGPT Plus albo Pro. Bez dodatkowych opłat, w ramach limitów planu.")),
        ProviderInfo("openrouter", "OpenRouter", "login",
                     tr("Jedno konto i wiele modeli: GPT, Claude, Gemini i inne."),
                     tr("Płatne za użycie – doładowujesz konto dowolną kwotą."), button=tr("Zaloguj przez OpenRouter")),
        ProviderInfo("gemini", "Google Gemini", "key", tr("Klucz z Google AI Studio, gotowy w minutę."),
                     tr("Ma darmową wersję. W darmowej wersji Google może używać wysłanych treści do ulepszania usług."),
                     GeminiBackend.key_url),
        ProviderInfo("openai", "OpenAI", "key", tr("Klucz API OpenAI (osobny od planu ChatGPT)."), tr("Płatne za użycie."),
                     OpenAIBackend.key_url),
        ProviderInfo("anthropic", "Claude (Anthropic)", "key", tr("Klucz API Anthropic (osobny od planu Claude)."),
                     tr("Płatne za użycie."), AnthropicBackend.key_url),
        ProviderInfo("custom", tr("Własny adres"), "key",
                     tr("Dowolny serwer zgodny z API OpenAI, na przykład w sieci uczelni. Klucz jest opcjonalny."),
                     tr("Zależy od serwera.")),
    ]
    return [i for i in out if i.id != "chatgpt" or chatgpt_login_allowed()]


# ------------------------------------------------------------------------------------------------ konto
def login(provider: str, settings=None, cancel=None, on_url=None, *, new_account: bool = False,
          reconsent: bool = False) -> AccountInfo:
    """Logowanie w przeglądarce; blokuje do końca (najwyżej 10 min). on_url(adres) – np. do „Skopiuj adres”.
    new_account / reconsent – tylko ChatGPT: inne konto / ponowne pytanie o zgodę na użycie planu.
    Rzuca Cancelled, CloudError, LLMOffline. AccountInfo.plan_ok=False = zalogowany bez zgody na plan."""
    if provider == "chatgpt":
        if not chatgpt_login_allowed():
            raise CloudError(_no_chatgpt(), "auth")
        cloud_chatgpt.login(cancel, on_url, new_account, reconsent)
    elif provider == "openrouter":
        cloud_openrouter.login(cancel, on_url)
    else:
        raise ValueError(provider)
    registry.reset_cache()
    return account(provider) or AccountInfo(provider)


def submit_code(text: str) -> bool:
    """Ręczne dokończenie logowania: adres skopiowany z przeglądarki (OpenRouter: także sam kod).
    False = to nie jest odpowiedź na trwające logowanie."""
    return oauth.submit_manual(text)


def logout(provider: str) -> bool:
    """Usuń logowanie albo klucz z komputera. False = usunięto, ale dostawca nie potwierdził odwołania sesji – pokaż
    wtedy, że aplikację można odłączyć w ustawieniach konta. ChatGPT: sieć, do ok. 30 s – wołaj w wątku."""
    ok = True
    if provider == "chatgpt":
        ok = cloud_chatgpt.logout()
    else:
        secrets.delete_secret(provider)
        if provider == "openrouter":
            cloud_openrouter.forget_info()
            ok = False                        # OpenRouter nie ma odwoływania kluczy z aplikacji – tylko na stronie
    registry.reset_cache()
    return ok


def account(provider: str, refresh: bool = False) -> Optional[AccountInfo]:
    """Połączone konto albo None. Bez sieci; refresh=True pobiera stan środków OpenRoutera (w wątku)."""
    if not has_credentials(provider):
        return None
    if provider == "chatgpt":
        a = cloud_chatgpt.account() or {}
        note = tr("Zapytania na koszt planu ChatGPT") if a.get("plan_ok") else \
            tr("Zalogowano, ale bez zgody na użycie planu ChatGPT")
        return AccountInfo(provider, a.get("name", ""), a.get("email", ""), bool(a.get("plan_ok")), None, note,
                           cloud_chatgpt.USAGE_URL)
    if provider == "openrouter":
        info = cloud_openrouter.last_info()
        if refresh:
            try:
                info = cloud_openrouter.key_info()
            except (HttpError, CloudError, LLMOffline):
                pass
        left, used = info.get("limit_remaining"), info.get("usage")
        note = ""
        if isinstance(left, (int, float)):
            note = tr("Pozostało {x}", x=money(left))
        elif isinstance(used, (int, float)):
            note = tr("Zużyto {x} (klucz bez limitu)", x=money(used))
        return AccountInfo(provider, "OpenRouter", balance=left if isinstance(left, (int, float)) else None, note=note,
                           manage_url=OpenRouterBackend.billing_url)
    return AccountInfo(provider, _BACKENDS[provider].label, note=tr("Klucz API zapisany"),
                       manage_url=_BACKENDS[provider].billing_url)


def has_credentials(provider: str) -> bool:
    """Czy jest logowanie albo klucz. Bez sieci. "custom" może działać bez klucza – wtedy też False."""
    try:
        return cloud_chatgpt.account() is not None if provider == "chatgpt" else bool(secrets.get_secret(provider))
    except secrets.SecretStoreError:
        return False


def set_api_key(provider: str, key: str) -> None:
    """Zapisz klucz API (pusty = usuń). Rzuca CloudError, gdy to na pewno nie jest klucz."""
    if provider not in KEY_PROVIDERS:
        raise ValueError(provider)
    key = key.strip().strip('"').strip()
    if not key:
        secrets.delete_secret(provider)
    elif not key.isascii() or not key.isprintable() or " " in key:
        raise CloudError(tr("To nie wygląda na klucz API. Skopiuj go jeszcze raz ze strony dostawcy."), "auth")
    else:
        secrets.set_secret(provider, key)
    registry.reset_cache()


def forget_all() -> None:
    """Usuń wszystkie klucze, tokeny i identyfikatory (odinstalowanie). Bez sieci."""
    secrets.delete_all()
    cloud_openrouter.forget_info()
    registry.reset_cache()


def test_connection(settings) -> tuple[bool, str]:
    """Jedno krótkie zapytanie „OK” szybkim modelem (bez treści użytkownika, więc także przed zgodą). Nie rzuca wyjątków
    LLMError. Blokuje – wołaj w wątku."""
    try:
        b = make_cloud_backend(settings)
        if problem := b.credentials_problem():
            return False, problem
        b.list_models()
        model = getattr(settings, "cloud_model_fast", "") or getattr(settings, "cloud_model", "") \
            or b.default_model("fast", settings)
        b._chat(model, [{"role": "user", "content": "Reply with exactly: OK"}], num_predict=16)
    except (CloudError, LLMOffline, secrets.SecretStoreError) as e:
        return False, str(e)
    return True, tr("Działa: {name}, model {model}.", name=b.label, model=model)


def usage_note(stats: Union[dict, Iterable[dict]]) -> str:
    """Zużycie do pokazania przy wykładzie. stats – LLMBackend.last_stats albo lista takich słowników (sumowana).
    "" gdy dostawca nie podał liczb."""
    items = [stats] if isinstance(stats, dict) else list(stats)
    inp = sum(int(s.get("prompt_eval_count") or 0) for s in items)
    out = sum(int(s.get("eval_count") or 0) for s in items)
    if not inp + out:
        return ""

    def n(x: int) -> str:
        return f"{x:,}".replace(",", "\u00a0")
    text = tr("AI w chmurze: {total} tokenów (wysłane {inp}, odpowiedzi {out})", total=n(inp + out), inp=n(inp), out=n(out))
    cost = sum(float(s.get("cost_usd") or 0) for s in items)
    if cost:
        text += " · " + (tr("poniżej 0,01 $") if cost < 0.01 else tr("ok. {x}", x=money(cost)))
    elif items and all(s.get("provider") == "chatgpt" for s in items):
        text += " · " + tr("w ramach planu ChatGPT")
    return text


__all__ = ["APP_TITLE", "APP_URL", "AccountInfo", "CloudError", "LLMOffline", "ProviderInfo", "account", "chatgpt_login_allowed",
           "default_provider", "forget_all", "has_credentials", "login", "logout", "make_cloud_backend", "providers", "set_api_key", "submit_code",
           "test_connection", "usage_note"]
