"""Kroki przygotowania aplikacji (w tle, bez okien konsoli): biblioteki, model mowy, AI (zależnie od trybu), skrót.

AI „na tym komputerze”: silnik i modele do własnego folderu aplikacji (app/ai/builtin.py). „W chmurze”: nic. „Ollama”:
program Ollama i jego modele – jak przed 2.4.

Każdy krok sam sprawdza, czy jest potrzebny – ten sam kod robi pierwszą instalację i doinstalowanie
bibliotek po aktualizacji. Postęp liczony jest z pobieranych bajtów (wagi = przybliżone rozmiary w GB).
Na Macu: biblioteki z requirements-mac.txt, Ollama.app do ~/Applications, bez skrótu na pulpicie."""
from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from PySide6.QtCore import QObject, Signal

from . import state
from .. import ollama_local
from ..perf import MODEL_GB, WHISPER_GB
from ..system import IS_MAC, IS_STORE, mac_ssl_certs
from ..i18n import tr

log = logging.getLogger(__name__)
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0      # CREATE_NO_WINDOW
OLLAMA_SETUP_URL = "https://ollama.com/download/OllamaSetup.exe"
OLLAMA_MAC_URL = "https://ollama.com/download/Ollama-darwin.zip"      # Ollama.app (podpisana przez Ollamę)


class Cancelled(Exception):
    pass


@dataclass
class Step:
    key: str
    title: str
    weight: float                  # przybliżony rozmiar w GB
    run: Callable
    frac: float = 0.0
    state: str = "pending"         # pending / active / done / warn / skipped
    note: str = ""
    extra: dict = field(default_factory=dict)


def _gb(n: float) -> str:
    """6,7 GB / 6.7 GB (według języka interfejsu), poniżej 1 GB w MB."""
    from ..i18n import gb
    return gb(n)


class Installer(QObject):
    step_changed = Signal(int, str)            # indeks kroku, stan
    progress = Signal(float, str)              # całość 0..1, opis
    failed = Signal(str)
    completed = Signal()

    def __init__(self, settings):
        super().__init__()
        self.s = settings
        self.cancel = threading.Event()
        self.skip_ai = threading.Event()          # „Dokończ później” – pomiń resztę pobierania AI wbudowanego
        self._proc: Optional[subprocess.Popen] = None
        if not state.load_marker():       # świeża instalacja – od początku zapisujemy, co pobiera aplikacja
            state.save_marker(tracked=True)
        m = state.load_marker()
        self.marker = m
        from ..ai.registry import ai_mode
        self.mode = ai_mode(self.s)
        ollama = self.mode == "ollama"
        models = self._models() if ollama else []
        self.steps = [
            Step("pip", tr("Biblioteki aplikacji"), 2.6 if m.get("req_hash") != state.req_hash() else 0.02, self._pip),
            Step("whisper", tr("Model rozpoznawania mowy"),
                 0.02 if m.get("whisper") == self.s.whisper_model else WHISPER_GB.get(self.s.whisper_model, 1.5),
                 self._whisper),
        ]
        if ollama:                        # tylko tryb „Ollama” – inne tryby AI nie potrzebują tego programu
            self.steps += [
                Step("ollama", tr("Ollama – lokalne AI"), 0.02 if m.get("ai_done") else (0.2 if IS_MAC else 1.0),
                     self._ollama),
                Step("models", tr("Modele AI do notatek"),
                     0.02 if m.get("ai_done") else sum(self._model_gb(x) for x in models), self._models_step),
            ]
        if self.mode == "builtin":
            self.steps.append(Step("builtin", tr("AI na tym komputerze"), self._builtin_gb(), self._builtin))
        if not IS_MAC and not IS_STORE:   # Mac: aplikacja jest w Aplikacjach; Store: skrót w menu Start robi paczka
            self.steps.append(Step("shortcut", tr("Skrót na pulpicie"), 0.02, self._shortcut))

    # ------------------------------------------------------------------ sterowanie
    def start(self):
        threading.Thread(target=self._run_all, name="setup", daemon=True).start()

    def stop(self):
        self.cancel.set()
        p = self._proc
        if p and p.poll() is None:
            try:
                p.kill()
            except Exception:  # noqa: BLE001
                pass

    def overall(self) -> float:
        tot = sum(st.weight for st in self.steps) or 1.0
        return sum(st.weight * (1.0 if st.state in ("done", "warn", "skipped") else st.frac) for st in self.steps) / tot

    def _report(self, i: int, frac: float, detail: str):
        self.steps[i].frac = max(0.0, min(1.0, frac))
        self.progress.emit(self.overall(), detail)

    def _check(self):
        if self.cancel.is_set():
            raise Cancelled()

    def _run_all(self):
        for i, st in enumerate(self.steps):
            try:
                self._check()
                st.state = "active"
                self.step_changed.emit(i, "active")
                self._report(i, 0.0, st.title + "…")
                res = st.run(i)
                st.state = res or "done"
                st.frac = 1.0
                self.step_changed.emit(i, st.state)
                self._report(i, 1.0, st.title)
            except Cancelled:
                return
            except Exception as e:  # noqa: BLE001
                log.exception("krok %s", st.key)
                if st.key == "pip":          # bez bibliotek aplikacja nie ruszy
                    st.state = "pending"
                    self.step_changed.emit(i, "error")
                    self.failed.emit(self._friendly(e))
                    return
                st.state = "warn"             # reszta dociągnie się później (np. model przy pierwszych notatkach)
                st.note = str(e)[:200]
                self.step_changed.emit(i, "warn")
        state.save_marker(complete=True, req_hash=state.req_hash(), version=self._version())
        self.progress.emit(1.0, tr("Gotowe"))
        self.completed.emit()

    @staticmethod
    def _version() -> str:
        try:
            from ..version import VERSION
            return VERSION
        except Exception:  # noqa: BLE001
            return ""

    @staticmethod
    def _friendly(e: Exception) -> str:
        t = str(e)
        if "getaddrinfo" in t or "Temporary failure" in t or "NewConnectionError" in t or "urlopen error" in t:
            return tr("Brak połączenia z internetem. Sprawdź sieć i spróbuj ponownie.")
        if "No space" in t or "Errno 28" in t:
            return tr("Za mało miejsca na dysku. Zwolnij kilka GB i spróbuj ponownie.")
        return t[-600:]

    # ------------------------------------------------------------------ pomocnicze
    def _run_proc(self, args: list, on_line: Optional[Callable[[str], None]] = None, cwd=None) -> int:
        self._check()
        p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=cwd,
                             creationflags=NO_WINDOW, text=True, encoding="utf-8", errors="replace", bufsize=1,
                             env={**os.environ, "PYTHONUTF8": "1", "PIP_NO_COLOR": "1"})
        self._proc = p
        tail: list[str] = []
        for line in p.stdout:
            if self.cancel.is_set():
                p.kill()
                raise Cancelled()
            line = line.rstrip()
            tail = (tail + [line])[-25:]
            if on_line and line:
                on_line(line)
        rc = p.wait()
        self._proc = None
        if rc != 0:
            raise RuntimeError("\n".join(x for x in tail if x.strip())[-800:] or tr("kod błędu {rc}", rc=rc))
        return rc

    def _download(self, url: str, dest: Path, on_bytes: Callable[[int, int], None]):
        mac_ssl_certs()           # certifi jest już po kroku bibliotek
        req = urllib.request.Request(url, headers={"User-Agent": "Wyklady"})
        with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            done = 0
            while True:
                self._check()
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                on_bytes(done, total)

    # ------------------------------------------------------------------ 1. biblioteki
    def _pip(self, i: int):
        if self.marker.get("req_hash") == state.req_hash():
            return "done"
        py = state.python_console()
        seen = {"total": 0.0, "cur": 0.0, "cur_total": 0.0, "name": ""}
        est = 2.6e9

        def on_line(line: str):
            m = re.match(r"Collecting ([\w.\-\[\]]+)", line)  # i18n: nie
            if m:
                seen["name"] = m.group(1).split("[")[0]
                self._report(i, (seen["total"] + seen["cur"]) / max(est, seen["total"] + 1),
                             tr("Sprawdzam: {x}", x=seen['name']))
                return
            m = re.match(r"\s*Downloading \S+ \(([\d.]+) (kB|MB|GB)\)", line)
            if m:
                seen["total"] += seen["cur_total"]
                size = float(m.group(1)) * {"kB": 1e3, "MB": 1e6, "GB": 1e9}[m.group(2)]
                seen["cur_total"], seen["cur"] = size, 0.0
                return
            m = re.match(r"Progress (\d+) of (\d+)", line)
            if m:
                seen["cur"] = float(m.group(1))
                done = seen["total"] + seen["cur"]
                self._report(i, min(0.95, done / max(est, done + 1)),
                             tr("Pobieram biblioteki: {x} · {gb} z {gb2}", x=seen['name'], gb=_gb(seen['cur']), gb2=_gb(float(m.group(2)))))
                return
            if line.startswith("Installing collected packages"):
                self._report(i, 0.96, tr("Instaluję biblioteki…"))

        base = [py, "-m", "pip", "install", "--disable-pip-version-check", "--no-warn-script-location",
                "--progress-bar", "raw"]
        req = self._requirements()
        try:
            self._run_proc(base + ["-r", req], on_line, cwd=str(state.BASE))
        except RuntimeError as e:
            if "--progress-bar" in str(e) and "invalid choice" in str(e):     # stary pip bez trybu „raw”
                base.remove("--progress-bar")
                base.remove("raw")
                self._run_proc(base + ["-r", req], on_line, cwd=str(state.BASE))
            else:
                raise
        if not IS_MAC:        # Windows OCR osobno – bez niego aplikacja działa (Mac: Apple Vision jest w głównej liście)
            try:
                self._report(i, 0.98, tr("Odczyt tekstu ze slajdów (OCR)…"))
                self._run_proc(base + ["-r", str(state.BASE / "requirements-ocr.txt")], None, cwd=str(state.BASE))
            except Exception as e:  # noqa: BLE001
                log.warning("OCR niedostępny: %s", e)
        import importlib
        importlib.invalidate_caches()
        state.save_marker(req_hash=state.req_hash())
        return "done"

    def _requirements(self) -> str:
        """requirements.txt – bez bibliotek CUDA (ok. 1,4 GB), gdy w komputerze nie ma karty NVIDIA.
        Mac: requirements-mac.txt (bez CUDA i bibliotek Windows)."""
        if IS_MAC:
            return str(state.BASE / "requirements-mac.txt")
        src = state.BASE / "requirements.txt"
        from ..perf import has_nvidia, hardware
        try:
            if has_nvidia(hardware(self.s)):
                return str(src)
            lines = [x for x in src.read_text(encoding="utf-8").splitlines() if not x.strip().startswith("nvidia-")]
            dst = state.RUNTIME / "requirements-cpu.txt"
            dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return str(dst)
        except Exception:  # noqa: BLE001
            return str(src)

    # ------------------------------------------------------------------ 2. model mowy
    def _whisper(self, i: int):
        name = self.s.whisper_model
        if self.marker.get("whisper") == name:
            return "done"
        from faster_whisper.utils import _MODELS, download_model
        try:
            download_model(name, local_files_only=True)
            state.save_marker(whisper=name)
            return "done"
        except Exception:  # noqa: BLE001
            pass
        repo = _MODELS.get(name, name)
        total = 3.1e9
        try:
            from huggingface_hub import HfApi
            info = HfApi().model_info(repo, files_metadata=True)
            total = float(sum((s.size or 0) for s in info.siblings)) or total
        except Exception:  # noqa: BLE001
            pass
        try:
            from huggingface_hub.constants import HF_HUB_CACHE
            folder = Path(HF_HUB_CACHE) / ("models--" + repo.replace("/", "--"))
        except Exception:  # noqa: BLE001
            folder = Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + repo.replace("/", "--"))
        err: list = []
        t = threading.Thread(target=lambda: self._safe(lambda: download_model(name), err), daemon=True)
        t.start()
        while t.is_alive():
            self._check()
            size = _dir_size(folder / "blobs")
            self._report(i, min(0.99, size / total), tr("Pobieram model rozpoznawania mowy · {gb} z {gb2}", gb=_gb(size), gb2=_gb(total)))
            time.sleep(0.5)
        if err:
            raise err[0]
        state.save_marker(whisper=name)
        state.remember("whisper_models", name)
        return "done"

    @staticmethod
    def _safe(fn, err: list):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            err.append(e)

    # ------------------------------------------------------------------ 3. Ollama
    @staticmethod
    def find_ollama() -> Optional[str]:
        return ollama_local.find_ollama()

    def _api(self, path: str, data: Optional[dict] = None, timeout: float = 5):
        url = self.s.ollama_url.rstrip("/") + path
        body = json.dumps(data).encode() if data is not None else None
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        return urllib.request.urlopen(req, timeout=timeout)

    def _ollama_up(self) -> bool:
        try:
            with self._api("/api/version", timeout=2) as r:
                return r.status == 200
        except Exception:  # noqa: BLE001
            return False

    def _ollama(self, i: int):
        from ..perf import ollama_env
        ollama_env()                  # zmienne przed instalacją – Ollama wystartuje już z nimi
        exe = self.find_ollama()
        if exe and "ollama_installed_by_app" not in self.marker:
            state.save_marker(ollama_installed_by_app=False)      # była przed nami – przy odinstalowaniu zostaje
            self.marker["ollama_installed_by_app"] = False
        if not exe and IS_MAC:
            exe = self._install_ollama_mac(i)
        elif not exe:
            import tempfile
            dest = Path(tempfile.gettempdir()) / "OllamaSetup.exe"
            self._download(OLLAMA_SETUP_URL, dest, lambda d, t: self._report(
                i, 0.85 * d / t if t else 0.3, (tr("Pobieram Ollamę · {gb} z {total}", gb=_gb(d), total=_gb(t)) if t else
                                             tr("Pobieram Ollamę · {gb}", gb=_gb(d)))))
            self._report(i, 0.9, tr("Instaluję Ollamę…"))
            self._run_proc([str(dest), "/VERYSILENT", "/NORESTART", "/SUPPRESSMSGBOXES", "/SP-"])
            for _ in range(20):
                exe = self.find_ollama()
                if exe:
                    break
                time.sleep(1)
            if not exe:
                raise RuntimeError(tr("Nie udało się zainstalować Ollamy – pobierz ją z ollama.com/download."))
            state.save_marker(ollama_installed_by_app=True)
        if not self._ollama_up():
            self._report(i, 0.95, tr("Uruchamiam Ollamę…"))
            ollama_local.start(self.s.ollama_url, wait=20, exe=exe)
        if not self._ollama_up():
            raise RuntimeError(tr("Ollama nie odpowiada."))
        return "done"

    def _install_ollama_mac(self, i: int) -> str:
        """Ollama.app z ollama.com do ~/Applications (bez hasła administratora). ditto zachowuje podpis i dowiązania."""
        import tempfile
        dest = Path(tempfile.gettempdir()) / "Ollama-darwin.zip"
        self._download(OLLAMA_MAC_URL, dest, lambda d, t: self._report(
            i, 0.85 * d / t if t else 0.3, (tr("Pobieram Ollamę · {gb} z {total}", gb=_gb(d), total=_gb(t)) if t else
                                             tr("Pobieram Ollamę · {gb}", gb=_gb(d)))))
        self._report(i, 0.9, tr("Rozpakowuję Ollamę…"))
        apps = ollama_local.MAC_APP_DIR
        apps.mkdir(parents=True, exist_ok=True)
        shutil.rmtree(apps / "Ollama.app", ignore_errors=True)
        self._run_proc(["/usr/bin/ditto", "-x", "-k", str(dest), str(apps)])
        try:
            dest.unlink()
        except OSError:
            pass
        exe = self.find_ollama()
        if not exe:
            raise RuntimeError(tr("Nie udało się zainstalować Ollamy – pobierz ją z ollama.com/download."))
        state.save_marker(ollama_installed_by_app=True)
        return exe

    # ------------------------------------------------------------------ 4. modele AI
    def _models(self) -> list[str]:
        out = [self.s.ollama_model] + ([self.s.live_model] if getattr(self.s, "live_notes", True) else [])
        if getattr(self.s, "describe_slides", True) and getattr(self.s, "vision_model", ""):
            out.append(self.s.vision_model)
        return [m for m in dict.fromkeys(out) if m]

    @staticmethod
    def _model_gb(name: str) -> float:
        low = name.lower()
        return next((v for k, v in MODEL_GB.items() if k in low), 5.0)

    def _installed(self) -> set[str]:
        try:
            with self._api("/api/tags", timeout=5) as r:
                return {m["name"] for m in json.loads(r.read()).get("models", [])}
        except Exception:  # noqa: BLE001
            return set()

    def _models_step(self, i: int):
        if self.marker.get("ai_done"):
            return "done"
        if not self._ollama_up():
            raise RuntimeError(tr("Ollama nie działa – modele pobiorą się przy pierwszych notatkach."))
        models = self._models()
        have = self._installed()
        todo = [m for m in models if m not in have and f"{m}:latest" not in have]
        weights = [self._model_gb(m) for m in todo]
        tot = sum(weights) or 1.0
        done_w = 0.0
        problems = []
        for m, w in zip(todo, weights):
            short = m.split("/")[-1]
            try:
                with self._api("/api/pull", {"model": m, "stream": True}, timeout=60) as r:
                    for raw in r:
                        self._check()
                        if not raw.strip():
                            continue
                        d = json.loads(raw)
                        if "error" in d:
                            raise RuntimeError(d["error"])
                        total, comp = d.get("total") or 0, d.get("completed") or 0
                        f = comp / total if total else 0.0
                        big = total > 2e8
                        det = (tr("Pobieram model {short} · {gb} z {total}", short=short, gb=_gb(comp), total=_gb(total))
                               if big else tr("Pobieram model {short}", short=short) + "…")
                        self._report(i, (done_w + w * (f if big else 0.02)) / tot, det)
                state.remember("ollama_models", m)
            except Cancelled:
                raise
            except Exception as e:  # noqa: BLE001
                log.warning("model %s: %s", m, e)
                problems.append(short)
            done_w += w
        if problems:
            raise RuntimeError(tr("Nie pobrano: {models} – pobiorą się przy pierwszych notatkach.",
                                  models=", ".join(problems)))
        state.save_marker(ai_done=True)
        return "done"

    # ------------------------------------------------------------------ AI wbudowane (zamiast 3 i 4)
    def _builtin_gb(self) -> float:
        """Waga kroku: brakujące modele (rozmiar silnika zależy od sprzętu – poprawia go sam krok)."""
        from ..ai import builtin, catalog, engine
        return 0.02 + sum(catalog.MODELS[k].size for k in builtin.needed_models(self.s) if not engine.has_model(k)) / 1e9

    def _builtin(self, i: int):
        from ..ai import Cancelled as AICancelled
        from ..ai import builtin, engine
        if self.marker.get("complete"):
            # aktualizacja aplikacji: nie pobieramy modeli, których użytkownik nie ma (mógł je usunąć) – najwyżej nową
            # wersję silnika do modeli, które już są
            have = [k for k in builtin.needed_models(self.s) if engine.has_model(k)]
            if not have or engine.installed():
                return "done"
            todo = lambda: builtin.BuiltinBackend(self.s).ensure_model(have[0], report, stop)  # noqa: E731
        else:
            todo = lambda: builtin.install(self.s, report, stop)  # noqa: E731
        stop = _AnyEvent(self.cancel, self.skip_ai)

        def report(text: str, frac: float):
            self._report(i, max(0.0, frac), text)
        self._report(i, 0.0, tr("Przygotowuję pobieranie…"))
        self.steps[i].weight = max(0.02, sum(p.size for p in builtin.install_plan(self.s) if not p.present) / 1e9)
        try:
            todo()
        except AICancelled:
            self._check()                 # zamknięcie okna przerywa całość, „Dokończ później” – tylko ten krok
            raise RuntimeError(tr("Pobieranie odłożone na później.")) from None
        return "done"

    def problems(self) -> list[tuple[str, str]]:
        """Kroki, które się nie udały: [(krok, powód)] – aplikacja i tak wystartuje, a resztę dociągnie później."""
        return [(st.key, st.note) for st in self.steps if st.state == "warn"]

    # ------------------------------------------------------------------ 5. skrót
    def _shortcut(self, i: int):
        if sys.platform != "win32":
            return "skipped"
        exe = state.launcher_exe()
        if not exe.exists():
            return "skipped"
        create_shortcuts(exe)
        return "done"


class _AnyEvent:
    """Przerwij, gdy ustawiono którekolwiek ze zdarzeń (pakiet AI pyta tylko o is_set())."""

    def __init__(self, *events: threading.Event):
        self.events = events

    def is_set(self) -> bool:
        return any(e.is_set() for e in self.events)


def ensure_requests() -> None:
    """Logowanie do chmury potrzebuje biblioteki requests, a na świeżej instalacji jest dopiero PySide6 – pobierz ją od
    razu (ok. 1 MB), zanim ruszy krok bibliotek. Blokuje; RuntimeError, gdy się nie uda."""
    import importlib
    try:
        importlib.import_module("requests")
        return
    except ImportError:
        pass
    try:
        r = subprocess.run([state.python_console(), "-m", "pip", "install", "--disable-pip-version-check",
                            "--no-warn-script-location", "requests"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=180, creationflags=NO_WINDOW, cwd=str(state.BASE),
                           env={**os.environ, "PYTHONUTF8": "1", "PIP_NO_COLOR": "1"})
        if r.returncode:
            log.warning("requests: %s", (r.stdout + r.stderr)[-800:])
        importlib.invalidate_caches()
        importlib.import_module("requests")
    except (OSError, subprocess.SubprocessError, ImportError) as e:
        log.warning("requests: %s", e)
        raise RuntimeError(tr("Nie udało się przygotować logowania. Sprawdź internet albo zaloguj się później.")) from e
    mac_ssl_certs()


def create_shortcuts(exe: Path) -> None:
    """Skrót „Wykłady” na pulpicie i w menu Start (PowerShell bez okna)."""
    import tempfile
    # i18n: nie – skrypt PowerShell
    ps = f"""
$ws = New-Object -ComObject WScript.Shell
foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {{
  if (-not $dir) {{ continue }}
  $old = Join-Path $dir 'Wykłady AI.lnk'
  if (Test-Path $old) {{ Remove-Item $old -Force }}
  $s = $ws.CreateShortcut((Join-Path $dir 'Wykłady.lnk'))
  $s.TargetPath = '{str(exe).replace("'", "''")}'
  $s.WorkingDirectory = '{str(exe.parent).replace("'", "''")}'
  $s.IconLocation = '{str(exe).replace("'", "''")},0'
  $s.Description = 'Wykłady – notatki z wykładów'
  $s.Save()
}}
"""
    f = Path(tempfile.gettempdir()) / "wyklady_skrot.ps1"
    f.write_text(ps, encoding="utf-8-sig")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", str(f)],
                   creationflags=NO_WINDOW, timeout=60, capture_output=True)


def _dir_size(p: Path) -> float:
    tot = 0
    try:
        for f in p.iterdir():
            try:
                tot += f.stat().st_size
            except OSError:
                pass
    except OSError:
        pass
    return float(tot)
