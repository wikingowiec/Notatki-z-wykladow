"""Silnik AI wbudowanego: llama-server (llama.cpp) – foldery, wybór wariantu, instalacja i uruchamianie w tle.

Jeden proces = jeden model; zmiana modelu to ponowne uruchomienie. (llama-server ma też „tryb routera” z wieloma
modelami, ale uruchamia wtedy własne procesy potomne, których nie objęlibyśmy zmianą liczby warstw po błędzie karty.)
Serwer słucha tylko na 127.0.0.1, na losowym porcie i z losowym kluczem na każde uruchomienie."""
from __future__ import annotations

import atexit
import http.client
import json
import logging
import os
import re
import secrets as _random
import shutil
import socket
import subprocess
import tarfile
import threading
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Optional

from .. import perf
from ..i18n import tr
from ..system import APP_ID, IS_MAC, IS_STORE, IS_WIN, data_dir, runtime_dir
from . import catalog
from .base import Cancelled, LLMError
from .download import check_space, download, part_path

log = logging.getLogger(__name__)
NO_WINDOW = 0x08000000 if IS_WIN else 0        # CREATE_NO_WINDOW
START_TIMEOUT = 420.0       # wczytanie 7 GB z wolnego dysku trwa kilka minut
IDLE_CHECK = 5.0
FAIL_MEMORY = 300.0         # tyle sekund pamiętamy nieudany start (status) i to, że karta nie dała rady
PORT_TRIES = 4              # ile portów próbujemy, gdy wybrany zajmie w międzyczasie inny program
ORPHAN_SLEEP = 3600         # serwer, który przeżył awarię aplikacji (Mac), sam zwalnia model po godzinie bezczynności


# ------------------------------------------------------------------------------------------------------------ foldery
def ai_dir() -> Path:
    """Folder silnika i modeli, bez uprawnień administratora. Wersja ze Store: obok runtime, czyli w PRAWDZIWYM
    folderze danych paczki – llama-server nie ma tożsamości paczki i przekierowanego %LOCALAPPDATA% by nie zobaczył.
    Zwykły Windows: %LOCALAPPDATA% (nie Roaming – modele mają kilkanaście GB)."""
    if os.environ.get("WYKLADY_AI_DIR"):          # testy
        return Path(os.environ["WYKLADY_AI_DIR"])
    if IS_WIN and IS_STORE:
        return runtime_dir().parent / "ai"
    if IS_WIN:
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / APP_ID / "ai"
    return data_dir() / "ai"


def models_dir() -> Path:
    return ai_dir() / "models"


def engine_root() -> Path:
    return ai_dir() / "engine"


def log_file() -> Path:
    return data_dir() / "ai-silnik.log"  # i18n: nie


def _pid_file() -> Path:
    return ai_dir() / "server.json"


# ------------------------------------------------------------------------------------------------------------ wariant
_nv_cache: Optional[tuple[int, float]] = None


def _nvidia_driver() -> tuple[int, float]:
    """(główny numer sterownika, generacja układu CUDA); (0, 0.0) = nie wiadomo."""
    global _nv_cache
    if _nv_cache is None:
        exe = shutil.which("nvidia-smi") or os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32",
                                                         "nvidia-smi.exe")
        drv, cap = 0, 0.0
        for field in ("driver_version", "compute_cap"):    # osobno: stary sterownik nie zna compute_cap
            try:
                out = subprocess.run([exe, f"--query-gpu={field}", "--format=csv,noheader"], capture_output=True,
                                     text=True, timeout=8, creationflags=NO_WINDOW).stdout or ""
            except (OSError, subprocess.SubprocessError):
                continue
            nums = [float(x) for x in re.findall(r"^\s*(\d+(?:\.\d+)?)", out, re.M)]
            if nums and field == "driver_version":
                drv = int(min(nums))
            elif nums:
                cap = min(nums)              # kilka kart: wariant musi działać na najstarszej
        _nv_cache = drv, cap
    return _nv_cache


def pick_variant(hw: dict) -> str:
    """Wariant silnika dla sprzętu („” = ten komputer nie jest obsługiwany)."""
    if IS_MAC:
        return "metal" if hw.get("arm64", True) else ""
    if not IS_WIN:
        return "linux"
    gpus = hw.get("gpus") or []
    if perf.has_nvidia(hw):
        drv, cap = _nvidia_driver()
        if drv >= 580 and cap >= 7.5:       # CUDA 13: sterownik 580+, układy od Turinga
            return "cuda13"
        if drv == 0 or drv >= 525:          # CUDA 12: sterownik 525+; nie wiadomo → ta obsługuje więcej kart
            return "cuda12"
        return "vulkan"
    # stare zintegrowane grafiki Intela (UHD / HD Graphics) są wolniejsze od procesora i bywają niestabilne
    if any(not re.search(r"\bU?HD\b", g.get("name", "")) for g in gpus):
        return "vulkan"
    return "cpu"


def _choice() -> str:
    try:
        d = json.loads((engine_root() / "choice.json").read_text(encoding="utf-8"))
        return d["variant"] if d.get("tag") == catalog.TAG and d.get("variant") in catalog.ENGINES else ""
    except (OSError, ValueError, KeyError, AttributeError):
        return ""


def _save_choice(variant: str) -> None:
    engine_root().mkdir(parents=True, exist_ok=True)
    (engine_root() / "choice.json").write_text(json.dumps({"tag": catalog.TAG, "variant": variant}), encoding="utf-8")


def variant_for(settings) -> str:
    """Zainstalowany wariant, a gdy silnika nie ma – ten, który trzeba pobrać."""
    c = _choice()
    return c if c and engine_exe(c).is_file() else pick_variant(perf.hardware(settings))


def engine_exe(variant: str) -> Path:
    return engine_root() / catalog.ENGINES[variant].folder / ("llama-server.exe" if IS_WIN else "llama-server")


def installed() -> str:
    """Zainstalowany wariant silnika w przypiętej wersji („” = brak). Szybkie."""
    c = _choice()
    return c if c and engine_exe(c).is_file() else ""


# --------------------------------------------------------------------------------------------------------- instalacja
_install_lock = threading.Lock()


@contextmanager
def install_guard(cancel=None):
    """Jedno pobieranie naraz (drugie czeka i zwykle zastaje już gotowe pliki)."""
    while not _install_lock.acquire(timeout=0.2):
        if cancel is not None and cancel.is_set():
            raise Cancelled()
    try:
        yield
    finally:
        _install_lock.release()


def _wanted(name: str) -> bool:
    """Z paczki bierzemy biblioteki, licencje i sam llama-server (reszta to narzędzia wiersza poleceń)."""
    low = name.lower()
    return (low in ("llama-server", "llama-server.exe") or low.startswith("license") or low.endswith((".dll", ".dylib"))
            or ".so" in low)


def unpack(archive: Path, dest: Path, wanted: Callable[[str], bool] = _wanted) -> None:
    """Rozpakowuje zip / tar.gz płasko do dest. Wpis wychodzący poza dest = błąd."""
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()

    def target(name: str) -> Path:
        p = (root / name).resolve()
        if name.startswith(("/", "\\")) or ":" in name or not p.is_relative_to(root):
            raise LLMError(tr("Pobrana paczka silnika AI jest nieprawidłowa."))
        return p

    if archive.name.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            for i in z.infolist():
                p = target(i.filename)
                if i.is_dir() or not wanted(p.name):
                    continue
                with z.open(i) as src, open(root / p.name, "wb") as out:
                    shutil.copyfileobj(src, out, 1 << 20)
        return
    with tarfile.open(archive, "r:gz") as t:
        for m in t.getmembers():
            p = target(m.name)
            if m.isdir() or not wanted(p.name):
                continue
            m.name = p.name                    # bez folderu llama-<tag>/
            t.extract(m, root, filter="data")  # „data”: tylko zwykłe pliki i dowiązania wewnątrz folderu


def _copy_msvc(folder: Path) -> None:
    """Windows: llama-server potrzebuje bibliotek Visual C++, których na świeżym systemie może nie być (albo są za
    stare). Bierzemy je z PySide6 – jest w każdej instalacji aplikacji. Obok programu mają pierwszeństwo."""
    import importlib.util
    try:
        spec = importlib.util.find_spec("PySide6")
        src = Path(spec.origin).parent if spec and spec.origin else None
    except (ImportError, ValueError):
        src = None
    for name in ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"):
        if src is not None and (src / name).is_file():
            shutil.copy2(src / name, folder / name)
        else:
            log.warning("Silnik AI: brak %s w PySide6 – liczę na bibliotekę systemową", name)


def install_engine(variant: str, progress: Optional[Callable[[int, int], None]] = None, cancel=None) -> None:
    """Pobiera i rozpakowuje silnik (gdy go nie ma). Wywołuj w install_guard()."""
    if engine_exe(variant).is_file():
        _save_choice(variant)
        return
    e = catalog.ENGINES[variant]
    root = engine_root()
    tmp, dl = root / f"tmp-{variant}", root / "download"
    shutil.rmtree(tmp, ignore_errors=True)
    check_space(root, e.unpacked + sum(f.size for f in e.files if not (dl / f.name).exists()))
    done = 0
    for f in e.files:
        if not (dl / f.name).exists():
            download(f.url, dl / f.name, f.size, f.sha256,
                     (lambda a, _b, base=done: progress(base + a, e.size)) if progress else None, cancel)
        done += f.size
        if cancel is not None and cancel.is_set():
            raise Cancelled()
    try:
        for f in e.files:
            unpack(dl / f.name, tmp)
        exe = tmp / engine_exe(variant).name
        if not exe.is_file():
            raise LLMError(tr("Pobrana paczka silnika AI jest nieprawidłowa."))
        lic = Path(__file__).with_name("llama.cpp-LICENSE.txt")
        if lic.is_file():
            shutil.copy2(lic, tmp / lic.name)
        if IS_WIN:
            _copy_msvc(tmp)
        else:
            exe.chmod(exe.stat().st_mode | 0o755)
        if IS_MAC:
            subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", str(tmp)], capture_output=True, timeout=30)
        final = engine_exe(variant).parent
        shutil.rmtree(final, ignore_errors=True)
        os.replace(tmp, final)
    except (OSError, zipfile.BadZipFile, tarfile.TarError, EOFError) as x:
        log.warning("Rozpakowanie silnika AI: %s", x)
        raise LLMError(tr("Nie udało się rozpakować silnika AI.")) from x
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    _save_choice(variant)
    shutil.rmtree(dl, ignore_errors=True)
    for old in root.iterdir():                 # poprzednie wydania silnika
        if old.is_dir() and not old.name.startswith(catalog.TAG + "-"):
            shutil.rmtree(old, ignore_errors=True)
    log.info("Zainstalowano silnik AI %s (%s)", catalog.TAG, variant)


def gpu_devices(variant: str) -> Optional[list[str]]:
    """Karty, które widzi silnik (llama-server --list-devices); None = nie udało się sprawdzić."""
    exe = engine_exe(variant)
    try:
        r = subprocess.run([str(exe), "--list-devices"], capture_output=True, timeout=60, cwd=str(exe.parent),
                           env=_env(), stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError) as e:
        log.warning("Silnik AI (%s) – lista urządzeń: %s", variant, e)
        return None
    if r.returncode != 0:
        log.warning("Silnik AI (%s) – lista urządzeń: kod %s", variant, r.returncode)
        return None
    return re.findall(r"^\s+((?:CUDA|Vulkan|MTL|Metal)\w*:.*)$", r.stdout.decode("utf-8", "replace"), re.M)


def install_for(settings, progress: Optional[Callable[[int, int], None]] = None, cancel=None) -> str:
    """Instaluje silnik właściwy dla sprzętu; gdy wariant CUDA nie widzi karty – zamiast niego Vulkan."""
    have = installed()
    if have:
        return have
    variant = pick_variant(perf.hardware(settings))
    if not variant:
        raise LLMError(unsupported())
    install_engine(variant, progress, cancel)
    if variant.startswith("cuda") and not gpu_devices(variant):
        log.warning("Silnik AI: wariant %s nie widzi karty NVIDIA – pobieram Vulkan", variant)
        install_engine("vulkan", None, cancel)
        shutil.rmtree(engine_exe(variant).parent, ignore_errors=True)
        return "vulkan"
    return variant


def unsupported() -> str:
    return tr("AI na tym komputerze działa tylko na Macach z układem Apple (M1 lub nowszy). Wybierz AI w chmurze.")


# -------------------------------------------------------------------------------------------- modele na dysku
def model_path(key: str) -> Path:
    return models_dir() / catalog.MODELS[key].file.name


def has_model(key: str) -> bool:
    m = catalog.MODELS.get(key)
    return m is not None and all((models_dir() / f.name).is_file() for f in m.files)


def download_model(key: str, progress: Optional[Callable[[int, int], None]] = None, cancel=None) -> None:
    """Pobiera brakujące pliki modelu. Wywołuj w install_guard()."""
    m = catalog.MODELS[key]
    todo = [f for f in m.files if not (models_dir() / f.name).is_file()]

    def left(f: catalog.File) -> int:
        try:
            return max(0, f.size - part_path(models_dir() / f.name, f.url).stat().st_size)
        except OSError:
            return f.size
    check_space(models_dir(), sum(left(f) for f in todo))
    done, whole = 0, sum(f.size for f in todo)
    for f in todo:
        download(f.url, models_dir() / f.name, f.size if f.exact else 0, f.sha256,
                 (lambda a, _b, base=done: progress(base + a, max(whole, base + a))) if progress else None, cancel)
        done += f.size


# ------------------------------------------------------------------------------------------------------------ procesy
def _env() -> dict:
    """Środowisko serwera bez cudzych ustawień llama.cpp (LLAMA_ARG_… zmieniałyby nasze parametry)."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith(("LLAMA_", "GGML_"))}


def _ident(pid: int) -> str:
    """Program i czas startu procesu (numery pid są używane ponownie); „” = nie ma takiego procesu."""
    if pid <= 0:
        return ""
    if not IS_WIN:
        try:
            out = subprocess.run(["ps", "-ww", "-o", "lstart=,args=", "-p", str(pid)], capture_output=True, text=True,
                                 timeout=5, env={**os.environ, "LC_ALL": "C"}).stdout.strip()
            return "" if out.endswith("<defunct>") else out        # zakończony, czeka na odebranie przez rodzica
        except (OSError, subprocess.SubprocessError):
            return ""
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = w.HANDLE
    k.OpenProcess.argtypes = (w.DWORD, w.BOOL, w.DWORD)
    k.QueryFullProcessImageNameW.argtypes = (w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD))
    k.GetProcessTimes.argtypes = (w.HANDLE,) + (ctypes.POINTER(w.FILETIME),) * 4
    k.GetExitCodeProcess.argtypes = (w.HANDLE, ctypes.POINTER(w.DWORD))
    k.CloseHandle.argtypes = (w.HANDLE,)
    h = k.OpenProcess(0x1000, False, pid)              # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        code, n, buf = w.DWORD(), w.DWORD(1024), ctypes.create_unicode_buffer(1024)
        t = [w.FILETIME() for _ in range(4)]
        if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259:        # STILL_ACTIVE
            return ""
        if not (k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) and
                k.GetProcessTimes(h, *(ctypes.byref(x) for x in t))):
            return ""
        return f"{buf.value}|{(t[0].dwHighDateTime << 32) | t[0].dwLowDateTime}"
    finally:
        k.CloseHandle(h)


def kill_orphan() -> bool:
    """Zabija llama-server, który został po awarii aplikacji. True = był i został zabity."""
    try:
        d = json.loads(_pid_file().read_text(encoding="utf-8"))
        pid, ident, owner = int(d["pid"]), str(d["ident"]), int(d["owner"])
        owner_ident = str(d["owner_ident"])
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if not ident or _ident(pid) != ident:              # już go nie ma albo to inny program
        _pid_file().unlink(missing_ok=True)
        return False
    if owner != os.getpid() and owner_ident and _ident(owner) == owner_ident:
        return False                                   # druga działająca kopia aplikacji – to jej serwer
    log.warning("Silnik AI: zamykam proces %d pozostały po poprzednim uruchomieniu", pid)
    try:
        os.kill(pid, 9)                                # na Windows: TerminateProcess
    except OSError as e:
        log.warning("Silnik AI: nie udało się zamknąć procesu %d: %s", pid, e)
        return False
    _pid_file().unlink(missing_ok=True)
    return True


_job = None


def _tie_to_app(proc: subprocess.Popen) -> None:
    """Windows: Job Object z KILL_ON_JOB_CLOSE – serwer ginie razem z aplikacją, także po jej awarii."""
    global _job
    if not IS_WIN:
        return
    try:
        import ctypes
        from ctypes import wintypes as w

        class BASIC(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", w.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", w.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", w.DWORD), ("SchedulingClass", w.DWORD)]

        class EXTENDED(ctypes.Structure):
            _fields_ = [("Basic", BASIC), ("IoInfo", ctypes.c_uint64 * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateJobObjectW.restype = w.HANDLE
        k.CreateJobObjectW.argtypes = (ctypes.c_void_p, w.LPCWSTR)
        k.SetInformationJobObject.argtypes = (w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD)
        k.AssignProcessToJobObject.argtypes = (w.HANDLE, w.HANDLE)
        if _job is None:
            job = k.CreateJobObjectW(None, None)
            info = EXTENDED()
            info.Basic.LimitFlags = 0x2000             # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not job or not k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
                raise ctypes.WinError(ctypes.get_last_error())
            _job = job                                 # uchwyt otwarty do końca życia aplikacji
        if not k.AssignProcessToJobObject(_job, int(proc._handle)):       # type: ignore[attr-defined]
            raise ctypes.WinError(ctypes.get_last_error())
    except Exception as e:  # noqa: BLE001 – bez tego też działa (zostaje plik server.json i kill_orphan)
        log.warning("Silnik AI: Job Object niedostępny: %s", e)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def keep_seconds(keep_alive) -> float:
    """„10m”, „1h”, „30s”, liczba sekund; ujemne = bez końca (jak w Ollamie)."""
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*([smh]?)\s*", str(keep_alive))
    if not m:
        return 600.0
    v = float(m.group(1)) * {"": 1, "s": 1, "m": 60, "h": 3600}[m.group(2)]
    return float("inf") if v < 0 else v


class _StartFailed(Exception):
    def __init__(self, reason: str, tail: str):
        super().__init__(reason)
        self.reason, self.tail = reason, tail


class Server:
    """Proces llama-server. Jedno zapytanie naraz: ensure() i zapytanie wykonuj wewnątrz `with session(cancel)`."""

    def __init__(self):
        self._busy = threading.Lock()          # trwa zapytanie albo start
        self._lock = threading.RLock()         # pola poniżej
        self._proc: Optional[subprocess.Popen] = None
        self._closed = False
        self._watch: Optional[threading.Thread] = None
        self._orphan_checked = False
        self._weak: dict[str, tuple[int, float]] = {}      # model → (od którego poziomu zaczynać, do kiedy)
        self._expires = 0.0
        self.keep = 600.0
        self.port, self.key, self.model, self.ctx = 0, "", "", 0
        self.info: dict = {}                   # jak działa: device, gpu_layers, load_s, fallback
        self.last_error: tuple[str, float] = ("", 0.0)

    # -- stan
    @property
    def alive(self) -> bool:
        p = self._proc
        return p is not None and p.poll() is None

    def recent_error(self) -> str:
        msg, t = self.last_error
        return msg if msg and time.monotonic() - t < FAIL_MEMORY else ""

    @contextmanager
    def session(self, cancel=None, wait: Optional[float] = None):
        """Wyłączność na serwer. wait = najdłuższe czekanie (s) → TimeoutError."""
        end = None if wait is None else time.monotonic() + wait
        while not self._busy.acquire(timeout=0.1):
            if cancel is not None and cancel.is_set():
                raise Cancelled()
            if end is not None and time.monotonic() > end:
                raise TimeoutError
        try:
            yield self
        finally:
            self._expires = time.monotonic() + self.keep
            self._busy.release()

    # -- uruchamianie
    @staticmethod
    def levels(variant: str) -> list[str]:
        return ["cpu"] if variant in ("cpu", "linux") else ["gpu", "gpu_part", "cpu"]

    def ensure(self, variant: str, key: str, ctx: int, threads: int, cancel=None) -> None:
        """Serwer z tym modelem i kontekstem co najmniej ctx. Gdy start na karcie się nie uda – mniej warstw na
        karcie, a na końcu sam procesor. LLMError, gdy nic nie działa."""
        if self.alive and self.model == key and self.ctx >= ctx:
            return
        self.stop()
        if not self._orphan_checked:
            kill_orphan()
            self._orphan_checked = True
        levels = self.levels(variant)
        first, until = self._weak.get(key, (0, 0.0))
        if time.monotonic() > until:
            first = 0
        first = min(first, len(levels) - 1)
        err: Optional[_StartFailed] = None
        n, ports = first, 1
        while n < len(levels):
            try:
                self._start(variant, levels[n], key, ctx, threads, cancel)
            except _StartFailed as e:
                err = e
                log.warning("Silnik AI: start „%s” nieudany (%s, %s)\n%s", levels[n], key, e.reason, e.tail)
                if e.reason == "port":          # to nie wina karty – ten sam poziom na innym porcie
                    ports += 1
                    if ports <= PORT_TRIES:
                        continue
                    break
                if e.reason in ("file", "program"):
                    break
                # karta się zawiesiła (timeout) → od razu procesor, bez kolejnego długiego czekania
                n = max(n + 1, len(levels) - 1) if e.reason == "timeout" else n + 1
                continue
            if n:
                self.info["fallback"] = levels[0] + "→" + levels[n]
                if n > first:
                    self._weak[key] = (n, time.monotonic() + FAIL_MEMORY)
            self.last_error = ("", 0.0)
            return
        reason = err.reason if err else ""
        msg = {"memory": tr("Za mało pamięci, żeby uruchomić ten model AI. Zamknij inne programy albo wybierz "
                            "mniejszy model w Ustawieniach."),
               "file": tr("Plik modelu AI jest uszkodzony. Usuń go w Ustawieniach i pobierz ponownie."),
               "program": tr("Silnik AI nie uruchamia się na tym komputerze. Pobierz go ponownie w Ustawieniach "
                             "albo wybierz AI w chmurze."),
               "timeout": tr("Model AI nie wczytał się na czas. Spróbuj ponownie albo wybierz mniejszy model.")
               }.get(reason, tr("Silnik AI nie uruchomił się. Spróbuj ponownie albo wybierz mniejszy model "
                                "w Ustawieniach."))
        self.last_error = (msg, time.monotonic())
        raise LLMError(msg)

    def degrade(self, variant: str) -> bool:
        """Serwer padł w trakcie zapytania – następny start o poziom niżej. False = niżej się nie da."""
        levels = self.levels(variant)
        cur = levels.index(self.info["device"]) if self.info.get("device") in levels else 0
        if cur + 1 >= len(levels):
            return False
        self._weak[self.model] = (cur + 1, time.monotonic() + FAIL_MEMORY)
        return True

    def _args(self, variant: str, level: str, key: str, ctx: int, threads: int) -> list[str]:
        m = catalog.MODELS[key]
        # ścieżki względne (serwer startuje w folderze modeli) – bez polskich znaków z nazwy konta Windows
        a = ["-m", m.file.name, "-c", str(ctx), "-np", "1", "-t", str(threads), "--host", "127.0.0.1",
             "--port", str(self.port), "-a", key, "--offline", "--no-ui", "--no-slots", "--reasoning", "off",
             "--cache-ram", "0",               # domyślnie do 8 GB pamięci RAM na dawne prompty
             "--sleep-idle-seconds", str(ORPHAN_SLEEP), "-lv", "4", "--log-colors", "off"]
        if m.mmproj:
            a += ["--mmproj", m.mmproj.name]
        if variant.startswith("cuda") or variant == "metal":
            a += ["-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0"]     # jak w perf.OLLAMA_ENV: mniej pamięci karty
        if level == "gpu":                     # serwer sam dobiera liczbę warstw do wolnej pamięci karty
            a += ["-ngl", "auto", "-fit", "on"]
        elif level == "gpu_part":
            last = int(self.info.get("gpu_layers") or 0)
            a += ["-ngl", str(last // 2 if last > 1 else 12), "-fit", "off", "--no-mmproj-offload"]
        else:                                  # niższy priorytet: nagrywanie wykładu jest ważniejsze
            a += ["-dev", "none", "-ngl", "0", "-fit", "off", "--no-mmproj-offload", "--prio", "-1"]
        return a

    def _start(self, variant: str, level: str, key: str, ctx: int, threads: int, cancel) -> None:
        if cancel is not None and cancel.is_set():
            raise Cancelled()
        exe, t0 = engine_exe(variant), time.monotonic()
        env = _env()
        env["LLAMA_API_KEY"] = _random.token_hex(24)       # przez środowisko – nie widać go na liście procesów
        if level == "cpu":
            env["CUDA_VISIBLE_DEVICES"] = "-1"
        logf = log_file()
        with self._lock:
            if self._closed:
                raise LLMError(tr("AI zostało zatrzymane."))
            self.port, self.key = _free_port(), env["LLAMA_API_KEY"]
            args = self._args(variant, level, key, ctx, threads)
            try:
                with open(logf, "wb") as out:
                    p = subprocess.Popen([str(exe), *args], stdout=out, stderr=subprocess.STDOUT,
                                         stdin=subprocess.DEVNULL, env=env, cwd=str(models_dir()), close_fds=True,
                                         creationflags=NO_WINDOW)
            except OSError as e:
                raise _StartFailed("program", str(e)) from e
            _tie_to_app(p)
            self._proc, self.model, self.ctx = p, key, ctx
            old_layers = self.info.get("gpu_layers", 0)
            self.info = {"device": level, "gpu_layers": old_layers}
            try:
                _pid_file().write_text(json.dumps({"pid": p.pid, "ident": _ident(p.pid), "owner": os.getpid(),
                                                   "owner_ident": _ident(os.getpid())}), encoding="utf-8")
            except OSError as e:
                log.warning("Silnik AI: %s", e)
            if self._watch is None:
                self._watch = threading.Thread(target=self._idle_loop, name="AIIdle", daemon=True)
                self._watch.start()
        try:
            while True:
                if self._proc is not p:                    # stop() z innego wątku
                    raise LLMError(tr("AI zostało zatrzymane."))
                if p.poll() is not None:
                    raise self._failure(p.returncode, logf)
                if self._healthy():
                    # port był wolny chwilę przed startem, ale mógł go zająć ktoś inny: zanim wyślemy treść zapytania,
                    # sprawdź, że odpowiada nasz proces
                    if not self._ours():
                        raise _StartFailed("port", f"port {self.port}: odpowiada inny program")  # i18n: nie
                    if p.poll() is not None:
                        raise self._failure(p.returncode, logf)
                    break
                if cancel is not None and cancel.is_set():
                    raise Cancelled()
                if time.monotonic() - t0 > START_TIMEOUT:
                    raise _StartFailed("timeout", _tail(logf))
                time.sleep(0.1)
        except BaseException:
            layers = _layers(logf)
            self.stop()
            self.info["gpu_layers"] = layers
            raise
        self.info["gpu_layers"] = 0 if level == "cpu" else _layers(logf)
        self.info["load_s"] = time.monotonic() - t0
        log.info("Silnik AI: %s, kontekst %d, %s, warstwy na karcie: %s, start %.1f s", key, ctx, level,
                 self.info["gpu_layers"], self.info["load_s"])
        if level != "cpu" and not self.info["gpu_layers"]:
            log.warning("Silnik AI (%s): karta graficzna nie jest używana", variant)
            self.info["fallback"] = "no_gpu"

    def _get(self, path: str, key: str = "") -> int:
        """Kod odpowiedzi HTTP; 0 = brak odpowiedzi."""
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=2)
        try:
            c.request("GET", path, headers={"Authorization": "Bearer " + key} if key else {})
            return c.getresponse().status
        except (OSError, http.client.HTTPException):
            return 0
        finally:
            c.close()

    def _healthy(self) -> bool:
        return self._get("/health") == 200

    def _ours(self) -> bool:
        """Na porcie jest serwer uruchomiony przez nas: /props (llama-server wymaga tam klucza) odmawia bez klucza
        i z cudzym kluczem, a przyjmuje losowy klucz tego uruchomienia."""
        return (self._get("/props") == 401 and self._get("/props", _random.token_hex(24)) == 401
                and self._get("/props", self.key) == 200)

    @staticmethod
    def _failure(code: int, logf: Path) -> _StartFailed:
        tail = _tail(logf, 30000)
        low = tail.lower()
        if code & 0xFFFFFFFF in (0xC0000135, 0xC0000139, 0xC000007B, 0xC000001D) or code in (126, 127):
            reason = "program"                 # brak biblioteki DLL / nieobsługiwany procesor
        # i18n: nie – fragmenty logu serwera
        elif re.search(r"couldn't bind|failed to bind|address already in use", low):
            reason = "port"
        # i18n: nie – fragmenty logu serwera
        elif re.search(r"out of (device )?memory|outof\w*memory|failed to allocate|unable to allocate|bad_alloc|"
                       r"cannot allocate|failed to fit", low):
            reason = "memory"
        elif re.search(r"invalid magic|not within the file bounds|failed to open gguf|corrupted|failed to read", low):
            reason = "file"
        else:
            reason = "exit"
        return _StartFailed(reason, f"kod {code}\n{tail[-3000:]}")

    # -- zatrzymywanie
    def stop(self) -> None:
        """Zamyka serwer od razu (także w trakcie zapytania). Nie rzuca wyjątków."""
        with self._lock:
            p, self._proc = self._proc, None
            self.model, self.ctx = "", 0
        if p is None:
            return
        try:
            p.terminate()
            try:
                p.wait(3)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(5)
        except (OSError, subprocess.SubprocessError) as e:
            log.warning("Silnik AI: zatrzymywanie: %s", e)
        try:
            _pid_file().unlink(missing_ok=True)
        except OSError:
            pass

    def close(self) -> None:
        """Koniec pracy aplikacji: zatrzymaj i nie uruchamiaj już ponownie."""
        self._closed = True
        self.stop()

    def _idle_loop(self) -> None:
        while not self._closed:
            time.sleep(IDLE_CHECK)
            if self._proc is None or not self._busy.acquire(blocking=False):
                continue
            try:
                if self._proc is not None and time.monotonic() > self._expires:
                    log.info("Silnik AI: bezczynny – zwalniam model %s", self.model)
                    self.stop()
            finally:
                self._busy.release()


def _tail(path: Path, n: int = 4000) -> str:
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - n))
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def _layers(path: Path) -> int:
    """Ile warstw trafiło na kartę (z logu serwera); 0, gdy serwer nie używa żadnej karty."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0
    m = re.findall(r"offloaded (\d+)/\d+ layers to GPU", text)
    return int(m[-1]) if m and re.search(r"using device (?!CPU)", text) else 0


server = Server()
atexit.register(server.close)
