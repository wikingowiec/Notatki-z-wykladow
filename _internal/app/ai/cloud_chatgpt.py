"""ChatGPT: logowanie kontem („Sign in with ChatGPT”) i zapytania na koszt planu użytkownika.

Oficjalny przepływ OpenAI dla aplikacji open source – napisany według dokumentacji, bez kodu DevKitu (jego licencja
pozwala tylko na użytek niekomercyjny):
  developers.openai.com/siwc/token-sharing-open-source            host id, przebieg
  …/sign-in                parametry authorize i token, dynamiczna rejestracja, sprawdzanie ID tokenu
  …/profiles-and-sessions  odświeżanie, wylogowanie
  …/models-and-inference   /v1/models i /v1/responses (store=false, stream=true)
  …/preview-limitations    pola, których nie wolno wysyłać (temperature, max_output_tokens, …)
  …/errors-and-recovery    kody subscription_sharing_*
Nie wolno używać prywatnego backend-api ChatGPT.

Magazyn haseł: "chatgpt_host" – identyfikator tej instalacji (stały), "chatgpt_client" – wydany client_id
z identyfikatorem konta („sub”), którego dotyczy, a dopóki trwa logowanie – także nazwa i e-mail do pokazania, "chatgpt" –
tokeny. Po wylogowaniu zostają tylko identyfikatory (…/profiles-and-sessions: „account/client mapping and this host's ID
for a later sign-in”), żeby następne logowanie nie rejestrowało aplikacji od nowa."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import re
import threading
import time
import uuid
from typing import Any, Optional
from urllib.parse import urlencode, urlsplit

from ..i18n import tr
from . import oauth, secrets
from .base import Cancelled, LLMError
from .cloud_common import APP_TITLE, Ask, CloudError, HttpError, LLMOffline, classify, get_json, read_json, request
from .cloud_openai import ResponsesBackend

log = logging.getLogger(__name__)

ISSUER = "https://auth.openai.com"
API_BASE = "https://api.openai.com/v1"
RESOURCE = "https://api.openai.com/v1"
CALLBACK_PATH = "/auth/callback"
FIRST_CLIENT = "dynamic_agent_client"
PLAN_SCOPE = "chatgpt.tokens.use.direct"
SCOPES = f"openid profile email offline_access resource.invoke {PLAN_SCOPE}"
USAGE_URL = "https://chatgpt.com/settings/usage"       # „Manage usage” z wytycznych interfejsu
REFRESH_EARLY = 90            # s przed końcem ważności
CLOCK_SKEW = 60               # zegary komputerów domowych bywają niedokładne
# kody, po których refresh token jest do wyrzucenia (errors-and-recovery, „Refresh errors”)
_DEAD = {"invalid_grant", "invalid_refresh_token", "token_expired", "refresh_token_expired", "refresh_token_invalidated",
         "refresh_token_reused"}

_token_lock = threading.Lock()          # refresh tokeny rotują: odświeża tylko jeden wątek naraz
_discovery: dict = {}


# ------------------------------------------------------------------------------------------------ zapis
def _load(name: str, fresh: bool = False) -> dict:
    try:
        d = json.loads(secrets.get_secret(name, fresh) or "{}")
    except ValueError:
        d = {}
    return d if isinstance(d, dict) else {}


def _save(name: str, d: dict) -> None:
    secrets.set_secret(name, json.dumps(d))


def host_id() -> str:
    """Stały, losowy identyfikator tej instalacji; zapisany przed pierwszym logowaniem."""
    h = secrets.get_secret("chatgpt_host")
    if not h:
        h = f"urn:uuid:{uuid.uuid4()}"
        secrets.set_secret("chatgpt_host", h)
    return h


# ------------------------------------------------------------------------------------------------ OIDC
def discovery() -> dict:
    """Adresy z /.well-known/openid-configuration; wszystkie muszą być na tym samym serwerze co wystawca."""
    if _discovery.get("issuer") != ISSUER:
        d = _auth_call(lambda: get_json(ISSUER + "/.well-known/openid-configuration"))
        keys = ("authorization_endpoint", "token_endpoint", "jwks_uri", "revocation_endpoint")
        origin = urlsplit(ISSUER)[:2]
        ok = isinstance(d, dict) and d.get("issuer") == ISSUER and all(
            isinstance(d.get(k), str) and urlsplit(d[k])[:2] == origin for k in keys if k in d or k != keys[-1])
        if not ok:
            raise CloudError(tr("Nie udało się sprawdzić strony logowania ChatGPT. Spróbuj ponownie później."), "auth")
        _discovery.clear()
        _discovery.update(d)
    return _discovery


def _auth_call(fn):
    """Zapytanie do serwera logowania; błędy HTTP → zdanie dla użytkownika (bez treści odpowiedzi)."""
    try:
        return fn()
    except HttpError as e:
        code, status = e.code, e.status
    log.warning("ChatGPT, logowanie: błąd %s %s", status, re.sub(r"[^\w.-]", "", code)[:60])
    if status >= 500 or status == 429:
        raise CloudError(tr("Serwer logowania ChatGPT jest teraz niedostępny. Spróbuj ponownie za kilka minut."), "server")
    raise CloudError(tr("ChatGPT nie dokończył logowania ({code}). Spróbuj ponownie.",
                        code=re.sub(r"[^\w.-]", "", code)[:60] or status), "auth")


def _b64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def rs256_ok(signed: bytes, signature: bytes, n: int, e: int) -> bool:
    """Sprawdzenie podpisu RSASSA-PKCS1-v1_5 z SHA-256 (RFC 8017, 8.2.2) samą biblioteką standardową.
    Budujemy cały oczekiwany blok i porównujemy – bez rozbierania dopełnienia, na czym wpadały błędne implementacje.
    Używany jest tylko klucz publiczny, więc czas działania niczego nie zdradza."""
    k = (n.bit_length() + 7) // 8
    if len(signature) != k or n.bit_length() < 2048 or e < 3 or e % 2 == 0:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        return False
    info = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(signed).digest()
    expected = b"\x00\x01" + b"\xff" * (k - len(info) - 3) + b"\x00" + info
    return hmac.compare_digest(pow(s, e, n).to_bytes(k, "big"), expected)


def _claims(token: str) -> dict:
    d = json.loads(_b64(token.split(".")[1]))
    if not isinstance(d, dict):
        raise ValueError
    return d


def _check_claims(c: dict, client_id: str) -> bool:
    aud = c.get("aud")
    auds = aud if isinstance(aud, list) else [aud]
    return (c.get("iss") == ISSUER and client_id in auds and (len(auds) == 1 or c.get("azp") == client_id)
            and c.get("azp") in (None, client_id) and isinstance(c.get("sub"), str) and bool(c["sub"]))


def verify_id_token(token: str, client_id: str, nonce: str) -> dict:
    """Podpis (JWKS), wystawca, odbiorca, ważność i nonce. Zwraca dane konta. CloudError, gdy coś się nie zgadza."""
    keys = _auth_call(lambda: get_json(discovery()["jwks_uri"]))
    try:
        h, p, sig = token.split(".")
        head, c, now = json.loads(_b64(h)), _claims(token), time.time()
        jwk = next(k for k in keys["keys"] if k.get("kid") == head.get("kid") and k.get("kty") == "RSA"
                   and k.get("use", "sig") == "sig" and k.get("alg", "RS256") == "RS256")
        n, e = (int.from_bytes(_b64(jwk[x]), "big") for x in ("n", "e"))
        ok = (head.get("alg") == "RS256" and rs256_ok(f"{h}.{p}".encode("ascii"), _b64(sig), n, e)
              and _check_claims(c, client_id) and float(c["exp"]) > now - CLOCK_SKEW
              and float(c["iat"]) < now + CLOCK_SKEW and hmac.compare_digest(str(c.get("nonce", "")), nonce))
        if ok:
            return c
    except (ValueError, KeyError, TypeError, AttributeError, StopIteration):
        pass
    raise CloudError(tr("Nie udało się potwierdzić konta ChatGPT. Sprawdź, czy data i godzina w komputerze są poprawne, "
                        "i zaloguj się ponownie."), "auth")


# ------------------------------------------------------------------------------------------------ logowanie
def login(cancel=None, on_url=None, new_account: bool = False, reconsent: bool = False) -> None:
    """Pełne logowanie w przeglądarce (blokuje). Pierwszy raz: dynamiczna rejestracja aplikacji; potem ten sam
    client_id. new_account – zaloguj inne konto (nowa rejestracja). reconsent – pokaż jeszcze raz pytanie o zgodę
    (gdy użytkownik wcześniej odmówił użycia planu)."""
    client = {} if new_account else _load("chatgpt_client", fresh=True)
    client_id = str(client.get("client_id") or "")
    state, nonce = oauth.random_token(), oauth.random_token()
    verifier, challenge = oauth.pkce_pair()
    host, ep = host_id(), discovery()

    def url(redirect: str) -> str:
        q = {"client_id": client_id or FIRST_CLIENT, "response_type": "code", "redirect_uri": redirect, "scope": SCOPES,
             "resource": RESOURCE, "state": state, "nonce": nonce, "code_challenge": challenge,
             "code_challenge_method": "S256", "ext_agent_host_id": host}
        if not client_id:
            q["agent_name_hint"] = APP_TITLE           # tylko przy rejestracji
        elif client.get("email"):
            q["login_hint"] = client["email"]
        if reconsent:
            q["prompt"] = "consent"
        return ep["authorization_endpoint"] + "?" + urlencode(q)

    params, redirect = oauth.run_loopback_flow(url, CALLBACK_PATH, cancel=cancel, state=state, on_url=on_url)
    if params.get("error") or not params.get("code"):
        if params.get("error") == "access_denied":
            raise CloudError(tr("Logowanie przerwane – konto nie zostało połączone."), "auth")
        raise CloudError(tr("ChatGPT nie dokończył logowania ({code}). Spróbuj ponownie.",
                            code=re.sub(r"[^\w.-]", "", params.get("error", ""))[:60] or "?"), "auth")
    issued = params.get("client_id") or client_id
    if not re.fullmatch(r"[\w-]{1,200}", issued) or issued == FIRST_CLIENT or (client_id and issued != client_id):
        raise CloudError(tr("ChatGPT nie dokończył rejestracji aplikacji. Spróbuj zalogować się ponownie."), "auth")
    if not client_id:
        # przed wymianą kodu: gdy się nie uda, następne logowanie nie zarejestruje aplikacji drugi raz
        client = {"client_id": issued}
        if not new_account or not _load("chatgpt_client"):
            _save("chatgpt_client", client)

    data = _auth_call(lambda: read_json(request("POST", ep["token_endpoint"], form={
        "grant_type": "authorization_code", "client_id": issued, "code": params["code"], "code_verifier": verifier,
        "redirect_uri": redirect, "resource": RESOURCE})))
    tokens = _tokens(data, issued)
    c = verify_id_token(str(data.get("id_token") or ""), issued, nonce)
    if client.get("sub") and client["sub"] != c["sub"]:
        raise CloudError(tr("To inne konto ChatGPT niż poprzednio. Zaloguj się na poprzednie albo wybierz „Użyj innego "
                            "konta”."), "auth")
    if cancel is not None and cancel.is_set():
        raise Cancelled()
    with _token_lock:
        _save("chatgpt_client", {"client_id": issued, "sub": c["sub"], "email": str(c.get("email") or ""),
                                 "name": str(c.get("name") or "")})
        _save("chatgpt", tokens)


def _tokens(data: Any, client_id: str, old: Optional[dict] = None) -> dict:
    """Odpowiedź serwera tokenów → zapis. Przy odświeżaniu brak scope = bez zmian."""
    old = old or {}
    ok = isinstance(data, dict)
    scope = data.get("scope") if ok else None
    access = data.get("access_token") if ok else None
    if not ok or (scope is None and not old) or (access and str(data.get("token_type", "")).lower() != "bearer"):
        raise CloudError(tr("ChatGPT nie dokończył logowania ({code}). Spróbuj ponownie.", code="token"), "auth")
    scopes = str(scope).split() if scope is not None else old.get("scopes", [])
    try:
        life = float(data.get("expires_in") or 0)
    except (TypeError, ValueError):
        life = 0.0
    return {"client_id": client_id, "access": str(access or ""), "scopes": scopes, "expires_at": time.time() + life,
            "refresh": str(data.get("refresh_token") or old.get("refresh") or ""),
            "earliest": _epoch(data.get("earliest_refresh_at"))}


def _epoch(v: Any) -> float:
    if isinstance(v, (int, float)):
        return float(v)
    try:
        from datetime import datetime
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def _again() -> CloudError:
    return CloudError(tr("Sesja ChatGPT wygasła. Zaloguj się ponownie w Ustawieniach."), "auth")


def plan_off() -> CloudError:
    return CloudError(tr("Zalogowano w ChatGPT, ale bez zgody na użycie planu. Zaloguj się jeszcze raz i zaznacz "
                         "zgodę albo wybierz innego dostawcę AI."), "plan_off")


def access_token(rejected: str = "") -> str:
    """Ważny access token; w razie potrzeby odświeżony. rejected – token, którego serwer właśnie nie przyjął (odśwież
    mimo że jeszcze nie wygasł, chyba że inny wątek już to zrobił)."""
    t = _load("chatgpt")
    if not rejected and _fresh(t):
        return _usable(t)
    with _token_lock:
        t = _load("chatgpt", fresh=True)            # inny wątek mógł właśnie odświeżyć
        if _fresh(t) and t.get("access") != rejected:
            return _usable(t)
        if not t.get("access") and not t.get("refresh"):
            raise CloudError(tr("Zaloguj się na konto ChatGPT w Ustawieniach."), "auth")
        if PLAN_SCOPE not in t.get("scopes", []):
            raise plan_off()
        if not t.get("refresh"):
            raise _again()
        if t.get("earliest", 0) > time.time() and t.get("expires_at", 0) > time.time() and not rejected:
            return t["access"]
        return _usable(_refresh(t))


def _fresh(t: dict) -> bool:
    return bool(t.get("access")) and t.get("expires_at", 0) > time.time() + REFRESH_EARLY


def _usable(t: dict) -> str:
    if PLAN_SCOPE not in t.get("scopes", []):
        raise plan_off()
    return t["access"]


def _refresh(t: dict) -> dict:
    """Wołać tylko pod _token_lock."""
    client_id, dead = t["client_id"], False
    ep = discovery()
    try:
        data = read_json(request("POST", ep["token_endpoint"], form={
            "grant_type": "refresh_token", "client_id": client_id, "refresh_token": t["refresh"], "resource": RESOURCE}))
    except HttpError as e:
        dead = e.code in _DEAD
        log.warning("ChatGPT: odświeżenie sesji nieudane (%s %s)", e.status, re.sub(r"[^\w.-]", "", e.code)[:60])
        data = None
    if data is None:
        if dead:
            secrets.delete_secret("chatgpt")
            raise _again()
        raise CloudError(tr("Serwer logowania ChatGPT jest teraz niedostępny. Spróbuj ponownie za kilka minut."), "server")
    new = _tokens(data, client_id, t)
    _save("chatgpt", new)                # od razu: poprzedni refresh token już nie działa
    if data.get("id_token"):
        # Token przyszedł prosto z serwera logowania po TLS, więc wystarczy sprawdzić dane (OIDC Core 3.1.3.7 p. 6);
        # pobieranie kluczy podpisu mogłoby zawieść już po zużyciu refresh tokenu.
        sub = _load("chatgpt_client").get("sub")
        try:
            c = _claims(str(data["id_token"]))
            same = _check_claims(c, client_id) and c["sub"] == sub
        except (ValueError, IndexError, KeyError):
            same = False
        if not same:
            secrets.delete_secret("chatgpt")
            raise _again()
    log.info("ChatGPT: sesja odświeżona")
    return new


def logout() -> bool:
    """Odwołaj sesję w OpenAI, usuń tokeny oraz nazwę i e-mail konta. client_id (z „sub” konta) i identyfikator
    instalacji zostają do następnego logowania. False = tokeny usunięte
    z komputera, ale OpenAI nie potwierdziło odwołania (użytkownik może odłączyć aplikację w ustawieniach ChatGPT)."""
    with _token_lock:
        t = _load("chatgpt", fresh=True)
        ok = not t.get("refresh")
        for _ in range(0 if ok else 2):
            try:
                url = discovery().get("revocation_endpoint")
                if not url:
                    break
                r = request("POST", url, form={"token": t["refresh"], "token_type_hint": "refresh_token",
                                               "client_id": t["client_id"]}, timeout=(5, 10))
                ok = r.status_code == 200
                if ok or r.status_code < 500:
                    break
            except LLMError:
                pass
            time.sleep(0.3)
        secrets.delete_secret("chatgpt")
        client = _load("chatgpt_client", fresh=True)
        if client.keys() - {"client_id", "sub"}:
            _save("chatgpt_client", {k: client[k] for k in ("client_id", "sub") if client.get(k)})
    return ok


def account() -> Optional[dict]:
    """{email, name, plan_ok} zalogowanego konta; None = wylogowany. Bez sieci."""
    t = _load("chatgpt")
    if not t.get("refresh") and not (t.get("access") and t.get("expires_at", 0) > time.time()) \
            and not (t and PLAN_SCOPE not in t.get("scopes", [])):
        return None
    c = _load("chatgpt_client")
    return {"email": c.get("email", ""), "name": c.get("name", ""), "plan_ok": PLAN_SCOPE in t.get("scopes", [])}


# ------------------------------------------------------------------------------------------------ zapytania
class ChatGPTBackend(ResponsesBackend):
    provider = "chatgpt"
    label = "ChatGPT"
    parallel = 2                          # limit planu jest wspólny z Codeksem i innymi aplikacjami użytkownika
    billing_url = USAGE_URL

    def _base(self) -> str:
        return API_BASE

    def credentials_problem(self) -> str:
        try:
            a = account()
        except LLMError as e:
            return str(e)
        if a is None:
            return tr("Zaloguj się na konto ChatGPT w Ustawieniach.")
        return "" if a["plan_ok"] else str(plan_off())

    def _headers(self) -> dict:
        token = access_token()
        self._local().token = token
        return {"Authorization": "Bearer " + token}

    def _renew(self) -> bool:
        access_token(rejected=getattr(self._local(), "token", ""))
        return True

    def _no_server_limit(self, ask: Ask) -> bool:
        return True                       # max_output_tokens jest w tym przepływie niedozwolone

    def _classify(self, e: HttpError) -> str:
        code = e.code.replace("subscription_sharing_v2_", "subscription_sharing_")
        known = {"subscription_sharing_usage_limit_exceeded": "plan_limit",
                 "subscription_sharing_user_not_eligible": "plan_off",
                 "subscription_sharing_usage_unavailable": "server",
                 "subscription_sharing_user_unavailable": "server",
                 "subscription_sharing_unsupported_capability": "other",
                 "subscription_sharing_route_not_supported": "other",
                 "subscription_sharing_invalid_user": "auth"}
        if code in known:
            return known[code]
        if code.startswith("chatpass_v2_"):
            return "auth"
        return classify(e)

    def _user_error(self, e: HttpError, model: str) -> CloudError:
        kind = self._classify(e)
        if kind == "plan_limit":
            return CloudError(tr("Limit planu ChatGPT dla tej aplikacji został wykorzystany. Sprawdź go w ustawieniach "
                                 "ChatGPT (Usage), odczekaj albo wybierz innego dostawcę AI."), kind, USAGE_URL)
        if kind == "plan_off":
            return CloudError(tr("To konto ChatGPT nie może używać planu w innych aplikacjach (potrzebny jest plan Plus albo "
                                 "Pro). Wybierz innego dostawcę AI."), kind, USAGE_URL)
        if kind == "auth":
            return CloudError(tr("ChatGPT nie przyjął logowania. Wyloguj się w Ustawieniach i zaloguj ponownie."), kind)
        return super()._user_error(e, model)

    def _fetch_models(self, timeout: Any) -> list[str]:
        d = get_json(API_BASE + "/models", self._headers(), timeout)
        items = d.get("models", []) if isinstance(d, dict) else []
        # kolejność z serwera zostaje – tak każe dokumentacja
        return [str(m["slug"]) for m in items if isinstance(m, dict) and m.get("slug") and m.get("visibility") == "list"]


__all__ = ["ChatGPTBackend", "LLMOffline", "account", "login", "logout"]
