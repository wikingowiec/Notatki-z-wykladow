"""Szybkie sprawdzenie przed nagrywaniem (nowe w 2.3): czy działa transkrypcja, AI, źródło dźwięku i slajdów
oraz czy jest miejsce na dysku. Bez Qt – wynik to lista Problem, interfejs pokazuje ją jako kartę.

Sprawdzenia idą równolegle w wątkach, łącznie najwyżej ok. 3 s (CHECK_TIMEOUT). Sprawdzenie, które nie zdąży,
po prostu się nie liczy – lepiej nic nie pokazać niż straszyć fałszywym alarmem. Każdy błąd samego sprawdzenia
(a nie sprawdzanej rzeczy) trafia tylko do logu.

Zasada: nagranie wykładu jest najważniejsze. Problem z AI (Whisper, notatki) ma area="ai" – „Nagrywaj mimo to”
nagrywa dźwięk i slajdy, a notatki (i transkrypcję, gdy zawiódł Whisper) użytkownik robi później w bibliotece. Nic nie
wznawia się samo, więc teksty nie mogą tego obiecywać. Transkrypcja jest lokalna: brak internetu jej nie zatrzymuje."""
from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from .i18n import tr

log = logging.getLogger(__name__)
IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"
CHECK_TIMEOUT = 3.0          # s – łącznie na wszystkie sprawdzenia
LOW_DISK_GB = 2.0            # ostrzeżenie
CRITICAL_DISK_GB = 0.3       # poniżej tego nagranie może się nie zapisać
OLLAMA_DOWNLOAD_URL = "https://ollama.com/download"


@dataclass
class Problem:
    key: str                          # np. "ollama_down", "model:SpeakLeash/…", "cuda", "audio_gone"
    title: str                        # „Transkrypcja nie działa”
    desc: str                         # krótko, dlaczego i co z tego wynika
    steps: list[str] = field(default_factory=list)      # kroki naprawy po kolei
    action: str = ""                  # akcja naprawy: start_ollama / install_ollama / pull:<model,…> / cpu /
                                      # whisper:<model> / pick_audio / pick_video / builtin_retry / url:<adres> /
                                      # ai_settings[:<tryb>] ("" = brak)
    action_label: str = ""            # napis na przycisku, np. „Uruchom Ollamę”
    critical: bool = False            # True = coś nie zadziała; False = zadziała gorzej (ostrzeżenie)
    area: str = "ai"                  # "ai" / "audio" / "slides" / "disk"
    action2: str = ""                 # druga możliwość, np. „Przełącz na chmurę” (te same akcje co wyżej)
    action2_label: str = ""


# ---------------------------------------------------------------------------------------------- pomocnicze
def _short(model: str) -> str:
    """„SpeakLeash/bielik-11b-v3.0-instruct:Q4_K_M” → „bielik-11b-v3.0-instruct”; model wbudowany → „Bielik 11B v3”."""
    from .ai.catalog import MODELS
    if model in MODELS:
        return MODELS[model].title
    return model.split("/")[-1].split(":")[0] or model


def model_gb(model: str) -> float:
    from .ai.catalog import MODELS
    from .perf import MODEL_GB
    if model in MODELS:
        return MODELS[model].size / 1e9
    low = model.lower()
    return next((v for k, v in MODEL_GB.items() if k in low), 5.0)


def ollama_tags(url: str, timeout: float = 2.0) -> Optional[set[str]]:
    """Pobrane modele Ollamy (nazwy w jednej postaci, uninstall.canon) albo None, gdy serwer nie odpowiada."""
    from .uninstall import canon
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=timeout) as r:
            data = json.loads(r.read())
        return {canon(m.get("name", "")) for m in data.get("models", [])}
    except Exception:  # noqa: BLE001
        return None


def missing_models(have: set[str], models: list[str]) -> list[str]:
    from .uninstall import canon
    return [m for m in dict.fromkeys(models) if m and canon(m) not in have]


def needed_models(settings, live_notes: bool, slides: bool) -> list[tuple[str, str]]:
    """[(model, rola)] – rola: notes / live / vision. Model "" = AI potrzebne, ale silnik jest niedostępny."""
    from .ai import role_models
    roles = []
    if getattr(settings, "auto_generate_notes", True) or live_notes:
        roles.append("notes")
    if live_notes:
        roles.append("live")
    if slides and getattr(settings, "describe_slides", True):
        roles.append("vision")
    return role_models(settings, roles)


def ollama_down_problem(installed: bool, critical: bool = True) -> Problem:
    start_menu = tr("folderu Aplikacje") if IS_MAC else tr("menu Start")
    if not installed:
        return Problem("ollama_missing", tr("Ollama nie jest zainstalowana"),
                       tr("Bez Ollamy nie powstaną notatki ani odpowiedzi na pytania."),
                       [tr("Kliknij „Pobierz Ollamę” – otworzy się strona ollama.com."),
                        tr("Zainstaluj Ollamę i uruchom ją."),
                        tr("Wróć tutaj – brakujące modele pobierzesz jednym kliknięciem.")],
                       "install_ollama", tr("Pobierz Ollamę"), critical, "ai")
    return Problem("ollama_down", tr("Ollama nie jest uruchomiona"),
                   tr("Bez niej nie powstaną notatki ani odpowiedzi na pytania."),
                   [tr("Kliknij „Uruchom Ollamę” – to potrwa kilka sekund."),
                    tr("Albo otwórz Ollamę z {where}.", where=start_menu)],
                   "start_ollama", tr("Uruchom Ollamę"), critical, "ai")


def model_problem(model: str, role: str) -> Problem:
    why = {"notes": tr("Bez niego nie powstaną notatki po wykładzie."),
           "live": tr("Bez niego nie będzie notatek na żywo – notatki powstaną po zakończeniu."),
           "vision": tr("Bez niego slajdy nie dostaną opisów obrazów i wykresów."),
           "qa": tr("Bez niego nie powstaną odpowiedzi na pytania.")}.get(role, "")
    return Problem(f"model:{model}", tr("Brakuje modelu {name}", name=_short(model)), why,
                   [tr("Kliknij „Pobierz model” – to ok. {gb} GB, potrzebny jest internet.", gb=i18n_gb(model_gb(model))),
                    tr("Pobieranie może trwać w tle, także w trakcie nagrywania.")],
                   f"pull:{model}", tr("Pobierz model"), role in ("notes", "qa"), "ai")


# ---------------------------------------------------------------------------------------------- sprawdzenia
def check_whisper(settings) -> list[Problem]:
    try:
        import importlib
        importlib.import_module("ctranslate2")
        importlib.import_module("faster_whisper")
    except Exception as e:  # noqa: BLE001
        log.warning("Whisper: import nie działa: %s", e)
        return [Problem("whisper_import", tr("Transkrypcja nie działa"),
                        tr("Brakuje bibliotek do rozpoznawania mowy ({x}).", x=e.__class__.__name__),
                        [tr("Zamknij aplikację i uruchom ją ponownie."),
                         tr("Jeśli to nie pomoże: Ustawienia → Aktualizacje → „Sprawdź aktualizacje” albo pobierz "
                            "aplikację jeszcze raz ze strony.")],
                        "", "", True, "ai")]
    out: list[Problem] = []
    device = getattr(settings, "whisper_device", "auto") or "auto"
    nvidia = any(g.get("nvidia") for g in (getattr(settings, "hw_info", None) or {}).get("gpus", []) or [])
    cuda_ok = True
    if not IS_MAC and (device == "cuda" or (device == "auto" and nvidia)):
        from .transcriber import cuda_available
        cuda_ok = cuda_available()
        if not cuda_ok:
            out.append(Problem("cuda", tr("Transkrypcja pójdzie na procesorze (wolniej)"),
                               tr("Karta graficzna NVIDIA nie dała się uruchomić do rozpoznawania mowy. "
                                  "Wszystko zadziała, tylko tekst będzie się pojawiał wolniej."),
                               [tr("Kliknij „Przełącz na CPU”, żeby aplikacja nie próbowała już karty graficznej "
                                   "(dobierze lżejszy model)."),
                                tr("Jeśli chcesz używać karty: zaktualizuj sterownik NVIDIA i uruchom komputer "
                                   "ponownie.")],
                               "cpu", tr("Przełącz na CPU"), False, "ai"))
    name = settings.whisper_model
    # na CPU (auto, bez działającej karty) silnik bierze „medium” zamiast „large” – sprawdzamy ten model
    if device == "auto" and not IS_MAC and name.startswith("large") and (not nvidia or not cuda_ok):
        name = "medium"
    if not whisper_present(name):
        from .perf import WHISPER_GB
        gb = WHISPER_GB.get(name, 1.5)
        out.append(Problem(f"whisper_model:{name}", tr("Brakuje modelu rozpoznawania mowy"),
                           tr("Model {name} nie jest jeszcze pobrany. Pobierze się sam przy pierwszej transkrypcji "
                              "(ok. {gb} GB) – bez internetu transkrypcja nie zadziała.", name=name, gb=i18n_gb(gb)),
                           [tr("Kliknij „Pobierz model” – pobieranie idzie w tle, także w trakcie nagrywania."),
                            tr("Potrzebny jest internet.")],
                           f"whisper:{name}", tr("Pobierz model"), False, "ai"))
    return out


def i18n_gb(gb: float) -> str:
    from . import i18n
    try:
        return i18n.num(gb, 1)
    except Exception:  # noqa: BLE001
        return f"{gb:.1f}"


def whisper_present(name: str) -> bool:
    """Pliki modelu na dysku (bez ładowania): własny folder albo pamięć podręczna Hugging Face."""
    if os.path.isabs(name) or os.sep in name:
        return Path(name, "model.bin").exists()
    try:
        from faster_whisper.utils import download_model
        download_model(name, local_files_only=True)
        return True
    except Exception:  # noqa: BLE001
        pass
    from .uninstall import whisper_cached
    return whisper_cached(name)


def ai_up(settings) -> bool:
    """Czy AI odpowiada (szybko – w tle przed nagrywaniem)."""
    from .ai import LLMError, ai_mode, backend_for
    if ai_mode(settings) == "ollama":
        from . import ollama_local
        return ollama_local.quick_is_up(settings.ollama_url, timeout=1.5)
    try:
        return backend_for(settings).is_ready()
    except LLMError:
        return False


RECORD_STEP = tr("Nagrywać możesz i bez AI – notatki zrobisz później w bibliotece.")


def ai_problem(key: str, title: str, desc: str, steps: list[str], action: str = "", label: str = "", action2: str = "",
               label2: str = "", critical: bool = True) -> Problem:
    """Problem z AI – zawsze z przypomnieniem, że nagrywać można mimo to."""
    return Problem(key, title, desc, steps + [RECORD_STEP], action, label, critical, "ai", action2, label2)


def builtin_problem(settings, models: list[tuple[str, str]]) -> Optional[Problem]:
    """AI wbudowane: brak silnika albo modeli (z przyciskiem „Pobierz”), silnik nie startuje. Bez sieci."""
    from .ai import catalog, engine
    from .perf import has_nvidia
    missing = [m for m, _r in models if m and not engine.has_model(m)]
    if missing or not engine.installed():
        size = sum(model_gb(m) for m in missing)
        if not engine.installed():        # wariant silnika zna dopiero pobieranie (nvidia-smi) – tu wystarczy „ok.”
            e = "cuda13" if has_nvidia(getattr(settings, "hw_info", None) or {}) else "metal" if IS_MAC else "vulkan"
            size += catalog.ENGINES[e].size / 1e9
        need = missing or [models[0][0]]
        roles = dict(models)
        if missing and engine.installed() and all(roles[m] in ("live", "vision") for m in missing):
            p = model_problem(missing[0], roles[missing[0]])          # notatki powstaną, tylko uboższe
            p.action = "pull:" + ",".join(missing)
            return p
        return ai_problem("builtin_missing", tr("AI na tym komputerze nie jest jeszcze pobrane"),
                          tr("Bez niego nie powstaną notatki ani odpowiedzi na pytania. Do pobrania ok. {gb} GB.",
                             gb=i18n_gb(size)),
                          [tr("Kliknij „Pobierz” – pobieranie idzie w tle, także w trakcie nagrywania.")],
                          "pull:" + ",".join(need), tr("Pobierz"), "ai_settings:cloud", tr("Przełącz na chmurę"))
    err = "" if engine.server.alive else engine.server.recent_error()
    if err:
        return ai_problem("builtin_error", tr("Silnik AI się nie uruchomił"), err,
                          [tr("Zamknij inne duże programy i kliknij „Spróbuj ponownie”."),
                           tr("Jeśli to nie pomoże, przełącz się na AI w chmurze.")],
                          "builtin_retry", tr("Spróbuj ponownie"), "ai_settings:cloud", tr("Przełącz na chmurę"))
    return None


def cloud_problem(settings, b, err: Optional[Exception] = None, why: str = "") -> Problem:
    """Problem z chmurą po ludzku, z właściwym przyciskiem. err – CloudError / LLMOffline; why – sam opis."""
    if err is None and getattr(settings, "cloud_provider", "") == "chatgpt":
        from .ai import cloud_chatgpt
        acc = cloud_chatgpt.account()
        if acc is not None and not acc["plan_ok"]:
            err = cloud_chatgpt.plan_off()
    code, url = getattr(err, "code", ""), getattr(err, "url", "")
    name, text = b.label, str(err or why)
    fix, fix_label = "ai_settings", tr("Otwórz ustawienia AI")
    if not getattr(settings, "cloud_consent", ""):
        return ai_problem("cloud_consent", tr("AI w chmurze czeka na Twoją zgodę"),
                          tr("Nic nie zostanie wysłane, dopóki nie dokończysz ustawień."),
                          [tr("Otwórz ustawienia AI, zaloguj się i przeczytaj, co jest wysyłane.")], fix, fix_label)
    if code == "offline":
        return Problem("cloud_offline", tr("Brak internetu – nagrywać możesz, notatki zrobisz później"),
                       tr("Nagranie i transkrypcja działają bez internetu. Czekają tylko notatki i inne funkcje AI: gdy "
                          "internet wróci, otwórz wykład w bibliotece i kliknij „Spróbuj ponownie”."), [], "", "",
                       False, "ai")
    if code == "plan_limit":                 # „Manage usage” – napis wymagany przez OpenAI
        return ai_problem("cloud_limit", tr("Limit planu ChatGPT został wykorzystany"),
                          tr("Gdy limit się odnowi albo wybierzesz inne AI, otwórz wykład i kliknij „Spróbuj ponownie”."),
                          [tr("Sprawdź w ustawieniach ChatGPT, kiedy limit się odnowi (Manage usage).")],
                          "url:" + url, "Manage usage", fix, tr("Zmień AI"))
    if code == "funds":
        return ai_problem("cloud_funds", tr("Skończyły się środki na koncie {name}", name=name), text,
                          [tr("Doładuj konto albo zmień limit na stronie dostawcy.")],
                          "url:" + url if url else fix, tr("Otwórz stronę konta") if url else fix_label,
                          fix if url else "", tr("Zmień AI") if url else "")
    if code in ("rate", "server"):
        return ai_problem("cloud_" + code, tr("{name} chwilowo nie odpowiada", name=name), text,
                          [tr("Spróbuj ponownie za kilka minut.")], critical=False)
    if code == "plan_off":
        return ai_problem("cloud_plan", tr("ChatGPT nie pozwala jeszcze użyć Twojego planu"), text,
                          [tr("Otwórz ustawienia AI i kliknij „Pozwól na użycie planu”.")], fix, fix_label)
    missing = b.credentials_problem()
    if code == "auth" or missing:
        return ai_problem("cloud_auth", tr("AI w chmurze nie jest połączone z kontem"), missing or text,
                          [tr("Otwórz ustawienia AI i zaloguj się albo wklej klucz.")], fix, fix_label)
    return ai_problem("cloud_other", tr("AI w chmurze nie działa"), text, [tr("Sprawdź ustawienia AI.")], fix, fix_label)


def ai_state(settings, models: list[tuple[str, str]]) -> Optional[Problem]:
    """Problem z AI wbudowanym albo w chmurze (tryb Ollama: check_ollama) albo None. Najwyżej ok. 2 s."""
    from .ai import LLMError, ai_mode, backend_for, role_models
    if ai_mode(settings) == "builtin":
        return builtin_problem(settings, models)
    try:
        b = backend_for(settings)
    except LLMError as e:
        return ai_problem("ai_down", tr("AI w chmurze nie działa"), str(e), [tr("Sprawdź ustawienia AI.")], "ai_settings",
                          tr("Otwórz ustawienia AI"))
    ok, why = b.status()
    err = b.problem() if hasattr(b, "problem") else None        # także błąd ostatniego zapytania (np. limit planu)
    if not ok or err is not None:
        return cloud_problem(settings, b, err, why)
    # dopiero teraz znamy listę modeli konta – od niej zależy, co oznacza „Zalecany”
    missing = [m for m, _r in role_models(settings, [r for _m, r in models]) if m and not b.has_model(m)]
    if missing:
        return ai_problem("cloud_model", tr("Model {name} nie jest dostępny", name=_short(missing[0])),
                          tr("Dostawca nie udostępnia tego modelu na Twoim koncie."),
                          [tr("Otwórz ustawienia AI i wybierz model „Zalecany” albo inny z listy.")], "ai_settings",
                          tr("Otwórz ustawienia AI"))
    return None


def check_ai(settings, live_notes: bool, slides: bool, warm: bool = True) -> list[Problem]:
    """AI wybrane w ustawieniach: czy działa i czy ma potrzebne modele."""
    from .ai import ai_mode
    if ai_mode(settings) == "ollama":
        return check_ollama(settings, live_notes, slides, warm)
    models = needed_models(settings, live_notes, slides)
    if not models:
        return []
    p = ai_state(settings, models)
    if p is None and warm and live_notes and ai_mode(settings) == "builtin":
        warm_up(settings)
    return [p] if p else []


def check_ollama(settings, live_notes: bool, slides: bool, warm: bool = True) -> list[Problem]:
    """Tylko tryb Ollama: program (zainstalowany / uruchomiony) i pobrane modele. Pyta z pominięciem backendu:
    quick_is_up nie czeka 2 s na odmowę połączenia (Windows), a canon porównuje nazwy bez wielkości liter."""
    from . import ollama_local
    models = needed_models(settings, live_notes, slides)
    if not models:
        return []
    url = settings.ollama_url
    if not ollama_local.quick_is_up(url, timeout=1.5):
        return [ollama_down_problem(ollama_local.find_ollama() is not None)]
    have = ollama_tags(url)
    if have is None:
        return []
    roles = dict(models)
    out = [model_problem(m, roles[m]) for m in missing_models(have, [m for m, _r in models])]
    live = getattr(settings, "live_model", "")
    if warm and live_notes and live and not missing_models(have, [live]):
        warm_up(settings)
    return out


def warm_up(settings) -> None:
    """Załaduj model notatek na żywo do pamięci od razu, żeby pierwsza notatka nie czekała (kontekst ten sam co
    w LiveNotes – inny przeładowałby model). Nie blokuje startu."""
    from .ai import get_llm
    c = get_llm(settings, "live")
    if c.model and c.backend.is_local:
        threading.Thread(target=c.backend.warm_up, args=(c.model, c.num_ctx), name="AIWarmUp", daemon=True).start()


def _process_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if IS_WIN:
        from .audio_capture import process_table
        table = process_table()
        return not table or any(p == pid for p, _pp, _e in table)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except OSError:          # brak uprawnień = proces jest
        return True


def _mic_present(audio) -> Optional[bool]:
    """True/False – mikrofon jest / zniknął; None – nie da się sprawdzić (nie zgłaszamy problemu)."""
    name = audio.label.split(":", 1)[-1].strip().lower()
    if IS_MAC:
        from .mac_audio import input_devices
        devs = input_devices()
        return any(d == audio.device_index for d, *_r in devs) or any(n.lower() == name for _d, n, *_r in devs)
    if IS_WIN:
        try:
            import comtypes
            comtypes.CoInitialize()
        except Exception:  # noqa: BLE001
            return None
        try:
            from pycaw.pycaw import AudioUtilities
            names = [(d.FriendlyName or "").lower() for d in AudioUtilities.GetAllDevices()
                     if getattr(d, "state", None) is None or "active" in str(d.state).lower()]
            if not names:
                return None
            return any(name and (name in n or n in name) for n in names)
        except Exception:  # noqa: BLE001
            log.debug("lista mikrofonów", exc_info=True)
            return None
        finally:
            try:
                comtypes.CoUninitialize()
            except Exception:  # noqa: BLE001
                pass
    return None


def audio_gone_problem(audio, why: str = "") -> Problem:
    if audio is not None and audio.kind == "process":
        title = tr("Aplikacja „{name}” jest zamknięta", name=audio.label)
        desc = why or tr("Nie ma skąd nagrać dźwięku wykładu.")
        steps = [tr("Otwórz „{name}” i włącz wykład.", name=audio.label),
                 tr("Kliknij „Wybierz inne źródło” i wskaż ją na liście (albo inną aplikację lub mikrofon).")]
    else:
        title = tr("Źródło dźwięku nie działa")
        desc = why or tr("Wybrane urządzenie ({name}) jest odłączone albo niedostępne.",
                         name=audio.label if audio is not None else "")
        steps = [tr("Podłącz urządzenie ponownie albo wybierz inne."),
                 tr("Kliknij „Wybierz inne źródło” i wskaż źródło na liście.")]
    return Problem("audio_gone", title, desc, steps, "pick_audio", tr("Wybierz inne źródło"), True, "audio")


def check_audio(audio) -> list[Problem]:
    if audio is None:
        return []
    if audio.kind == "process":
        return [] if _process_alive(audio.pid) else [audio_gone_problem(audio)]
    if audio.kind == "mic":
        return [audio_gone_problem(audio)] if _mic_present(audio) is False else []
    return []                 # dźwięk systemu – zawsze jest jakieś wyjście


def video_problem(video, why: str = "") -> Problem:
    win = video is not None and video.kind == "window"
    return Problem("video_gone", tr("Nie da się złapać slajdów"),
                   why or (tr("Okno „{name}” jest zamknięte albo zminimalizowane.", name=video.label) if win else
                           tr("Nie udało się zrobić zrzutu ekranu.")),
                   [tr("Otwórz okno ze slajdami i nie minimalizuj go (może być zasłonięte).") if win else
                    tr("Sprawdź, czy ekran jest podłączony i włączony."),
                    tr("Kliknij „Wybierz inne źródło”, żeby wskazać inny ekran albo okno."),
                    tr("„Nagrywaj mimo to” nagra sam dźwięk – slajdy możesz dodać później z plików.")],
                   "pick_video", tr("Wybierz inne źródło"), True, "slides")


def check_video(video) -> list[Problem]:
    if video is None or video.kind == "none":
        return []
    from .screen_capture import make_grabber
    g = make_grabber(video)
    if g is None:
        return []
    try:
        if video.kind == "window" and hasattr(g, "exists") and not g.exists():
            return [video_problem(video)]
        if video.kind == "window" and hasattr(g, "is_minimized") and g.is_minimized():
            return [video_problem(video, tr("Okno „{name}” jest zminimalizowane – zminimalizowanego okna nie "
                                            "da się nagrać.", name=video.label))]
        img = g.grab()
        if img is None or getattr(img, "size", 0) == 0:
            return [video_problem(video)]
        return []
    except Exception as e:  # noqa: BLE001
        log.warning("Zrzut ekranu (sprawdzenie): %s", e)
        return [video_problem(video)]
    finally:
        try:
            g.close()
        except Exception:  # noqa: BLE001
            pass


def check_disk(settings) -> list[Problem]:
    try:
        free = shutil.disk_usage(settings.library_path()).free / 1024 ** 3
    except OSError:
        return []
    if free >= LOW_DISK_GB:
        return []
    crit = free < CRITICAL_DISK_GB
    return [Problem("disk", tr("Mało miejsca na dysku"),
                    tr("Zostało tylko {gb} GB w folderze biblioteki. Godzina wykładu to zwykle 50–200 MB, ale "
                       "notatki, slajdy i modele też potrzebują miejsca.", gb=i18n_gb(free)),
                    [tr("Usuń niepotrzebne pliki albo opróżnij Kosz."),
                     tr("Albo przenieś bibliotekę na inny dysk: Ustawienia → Biblioteka.")],
                    "", "", crit, "disk")]


# ---------------------------------------------------------------------------------------------- całość
def run_checks(settings, audio, video, live_notes: bool, timeout: float = CHECK_TIMEOUT,
               warm: bool = True) -> list[Problem]:
    """Wszystkie sprawdzenia naraz, łącznie najwyżej ok. timeout s. Kolejność wyniku: najpierw błędy nagrania,
    potem reszta (krytyczne przed ostrzeżeniami). warm=False – bez wstępnego ładowania modelu notatek na żywo."""
    t0 = time.monotonic()
    has_audio = audio is not None
    has_video = video is not None and getattr(video, "kind", "none") != "none"
    jobs: dict[str, Callable[[], list[Problem]]] = {"disk": lambda: check_disk(settings),
                                                     "llm": lambda: check_ai(settings, live_notes and has_audio,
                                                                             has_video, warm)}
    if has_audio:
        jobs["whisper"] = lambda: check_whisper(settings)
        jobs["audio"] = lambda: check_audio(audio)
    if has_video:
        jobs["video"] = lambda: check_video(video)
    pool = ThreadPoolExecutor(max_workers=len(jobs), thread_name_prefix="Healthcheck")
    futs = {pool.submit(fn): name for name, fn in jobs.items()}
    done, late = wait(futs, timeout=timeout)
    pool.shutdown(wait=False)
    out: list[Problem] = []
    for f in done:
        try:
            out += f.result()
        except Exception:  # noqa: BLE001 – błąd samego sprawdzenia, nie sprawdzanej rzeczy
            log.exception("Sprawdzenie %s", futs[f])
    if late:
        log.info("Sprawdzenia, które nie zdążyły: %s", ", ".join(futs[f] for f in late))
    order = {"audio": 0, "slides": 1, "disk": 2, "ai": 3}
    out.sort(key=lambda p: (order.get(p.area, 9), not p.critical))
    log.info("Sprawdzenie przed nagrywaniem: %.0f ms, problemy: %s", 1000 * (time.monotonic() - t0),
             ", ".join(p.key for p in out) or "brak")
    return out


def ai_only(problems: list[Problem]) -> bool:
    return bool(problems) and all(p.area == "ai" for p in problems)


def speech_down(problems: list[Problem]) -> bool:
    """Czy któryś problem zatrzymuje transkrypcję (Whisper). Karta graficzna ("cuda") tylko ją spowalnia."""
    return any(p.key.startswith("whisper") for p in problems)


# ---------------------------------------------------------------------------------------------- naprawy
def switch_to_cpu(settings) -> None:
    """Whisper tylko na procesorze; „large” na CPU jest za wolny do pracy na żywo – lżejszy model (jak profil Lekki)."""
    settings.whisper_device = "cpu"
    if settings.whisper_model.startswith("large") and not IS_MAC:
        settings.whisper_model = "small"
    settings.save()


def download_whisper(name: str, progress: Optional[Callable[[float], None]] = None,
                     cancel: Optional[threading.Event] = None) -> None:
    """Pobiera model Whispera (jak instalator); progress(0–1) z rozmiaru pobranych plików."""
    from faster_whisper.utils import download_model
    from .perf import WHISPER_GB
    from .uninstall import whisper_cached, whisper_folder
    had = whisper_cached(name)
    total = WHISPER_GB.get(name, 1.5) * 1024 ** 3
    folder = whisper_folder(name)
    err: list = []

    def run():
        try:
            download_model(name)
        except Exception as e:  # noqa: BLE001
            err.append(e)
    th = threading.Thread(target=run, name="WhisperDownload", daemon=True)
    th.start()
    while th.is_alive():
        if cancel is not None and cancel.is_set():
            return
        if progress and folder is not None:
            size = sum(f.stat().st_size for f in (folder / "blobs").glob("*") if f.is_file()) \
                if (folder / "blobs").is_dir() else 0
            progress(min(0.99, size / total))
        th.join(0.5)
    if err:
        raise err[0]
    if not had:
        from .setup.state import remember
        remember("whisper_models", name)
