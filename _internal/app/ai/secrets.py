"""Magazyn haseł systemu na klucze API i tokeny: Windows – Menedżer poświadczeń, macOS – Pęk kluczy,
Linux – plik 0600 w katalogu ustawień (tylko do testów). Wartości nigdy nie trafiają do logu ani wyjątków.

Windows przyjmuje najwyżej 2560 bajtów na wpis, a tokeny ChatGPT bywają dłuższe, dlatego wartość dzielimy na części:
„<nazwa>” trzyma nagłówek (pokolenie, liczba części), a „<nazwa>.<pokolenie>.<nr>” – dane. Nagłówek zapisujemy na końcu,
więc przerwany zapis zostawia poprzednią, całą wartość."""
from __future__ import annotations

import base64
import json
import logging
import os
import subprocess
import sys
import threading
import uuid
from typing import Optional

from ..i18n import tr
from .base import LLMError

log = logging.getLogger(__name__)
SERVICE = "Wyklady"
NAMES = ("chatgpt", "chatgpt_client", "chatgpt_host", "openrouter", "openai", "anthropic", "gemini", "custom")
_CHUNK = 1300              # znaków base64 na wpis; na Macu cały wiersz polecenia „security -i” musi mieć < 4096 znaków
_lock = threading.RLock()
_cache: dict[str, Optional[str]] = {}      # bez niej każde sprawdzenie stanu na Macu uruchamiałoby program security


class SecretStoreError(LLMError):
    """Magazyn haseł systemu odmówił zapisu albo odczytu."""


def _store_error() -> SecretStoreError:
    return SecretStoreError(tr("Nie udało się użyć magazynu haseł systemu. Odblokuj go i spróbuj ponownie."))


# ------------------------------------------------------------------------------------------------ Windows
class _Windows:
    TYPE_GENERIC, PERSIST_LOCAL_MACHINE, NOT_FOUND = 1, 2, 1168

    def __init__(self):
        import ctypes
        from ctypes import wintypes as w

        class CREDENTIALW(ctypes.Structure):
            _fields_ = [("Flags", w.DWORD), ("Type", w.DWORD), ("TargetName", w.LPWSTR), ("Comment", w.LPWSTR),
                        ("LastWritten", w.FILETIME), ("CredentialBlobSize", w.DWORD),
                        ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)), ("Persist", w.DWORD),
                        ("AttributeCount", w.DWORD), ("Attributes", ctypes.c_void_p), ("TargetAlias", w.LPWSTR),
                        ("UserName", w.LPWSTR)]
        self.ct, self.cred = ctypes, CREDENTIALW
        self.api = ctypes.WinDLL("advapi32", use_last_error=True)
        self.api.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIALW), w.DWORD]
        self.api.CredWriteW.restype = w.BOOL
        self.api.CredReadW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.POINTER(ctypes.POINTER(CREDENTIALW))]
        self.api.CredReadW.restype = w.BOOL
        self.api.CredDeleteW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD]
        self.api.CredDeleteW.restype = w.BOOL
        self.api.CredFree.argtypes = [ctypes.c_void_p]
        self.api.CredFree.restype = None

    def write(self, name: str, data: str) -> None:
        raw = data.encode("ascii")
        buf = (self.ct.c_ubyte * len(raw)).from_buffer_copy(raw)
        c = self.cred()
        c.Type, c.Persist = self.TYPE_GENERIC, self.PERSIST_LOCAL_MACHINE
        c.TargetName, c.UserName = f"{SERVICE}/{name}", SERVICE
        c.CredentialBlobSize = len(raw)
        c.CredentialBlob = self.ct.cast(buf, self.ct.POINTER(self.ct.c_ubyte))
        if not self.api.CredWriteW(self.ct.byref(c), 0):
            log.error("Menedżer poświadczeń: zapis nieudany (kod %d)", self.ct.get_last_error())
            raise _store_error()

    def read(self, name: str) -> Optional[str]:
        p = self.ct.POINTER(self.cred)()
        if not self.api.CredReadW(f"{SERVICE}/{name}", self.TYPE_GENERIC, 0, self.ct.byref(p)):
            code = self.ct.get_last_error()
            if code == self.NOT_FOUND:
                return None
            log.error("Menedżer poświadczeń: odczyt nieudany (kod %d)", code)
            raise _store_error()
        try:
            c = p.contents
            return self.ct.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("ascii") \
                if c.CredentialBlobSize else ""
        finally:
            self.api.CredFree(p)

    def delete(self, name: str) -> None:
        if not self.api.CredDeleteW(f"{SERVICE}/{name}", self.TYPE_GENERIC, 0):
            code = self.ct.get_last_error()
            if code != self.NOT_FOUND:
                log.error("Menedżer poświadczeń: usuwanie nieudane (kod %d)", code)
                raise _store_error()


# ------------------------------------------------------------------------------------------------ macOS
class _Mac:
    NOT_FOUND = 44

    def _run(self, args: list[str], stdin: Optional[str] = None):
        try:
            return subprocess.run(["/usr/bin/security", *args], input=stdin, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError) as e:
            log.error("Pęk kluczy: %s", type(e).__name__)
        raise _store_error()          # poza except: wyjątek podprocesu nie zostaje w łańcuchu

    def write(self, name: str, data: str) -> None:
        # przez standardowe wejście – argumenty programu widzą inne procesy użytkownika
        cmd = f'add-generic-password -U -a "{name}" -s "{SERVICE}" -X {data.encode("ascii").hex()}\n'
        r = self._run(["-i"], cmd)
        if r.returncode or self.read(name) != data:        # „security -i” potrafi zwrócić 0 mimo błędu
            log.error("Pęk kluczy: zapis nieudany (kod %d)", r.returncode)
            raise _store_error()

    def read(self, name: str) -> Optional[str]:
        r = self._run(["find-generic-password", "-a", name, "-s", SERVICE, "-w"])
        if r.returncode == self.NOT_FOUND:
            return None
        if r.returncode:
            log.error("Pęk kluczy: odczyt nieudany (kod %d)", r.returncode)
            raise _store_error()
        return r.stdout.rstrip("\n")

    def delete(self, name: str) -> None:
        r = self._run(["delete-generic-password", "-a", name, "-s", SERVICE])
        if r.returncode not in (0, self.NOT_FOUND):
            log.error("Pęk kluczy: usuwanie nieudane (kod %d)", r.returncode)
            raise _store_error()


# ------------------------------------------------------------------------------------------------ Linux (testy)
class _File:
    def _path(self):
        from ..system import data_dir
        return data_dir() / "secrets.json"

    def _load(self) -> dict:
        try:
            return json.loads(self._path().read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            pass
        raise _store_error()

    def _save(self, d: dict) -> None:
        p = self._path()
        tmp = p.with_suffix(".tmp")
        try:
            tmp.unlink(missing_ok=True)
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(d, f)
            os.replace(tmp, p)
            return
        except OSError:
            pass
        raise _store_error()

    def write(self, name: str, data: str) -> None:
        d = self._load()
        d[name] = data
        self._save(d)

    def read(self, name: str) -> Optional[str]:
        return self._load().get(name)

    def delete(self, name: str) -> None:
        d = self._load()
        if d.pop(name, None) is not None:
            self._save(d)


_impl = None


def _store():
    global _impl
    if _impl is None:
        _impl = _Windows() if sys.platform == "win32" else _Mac() if sys.platform == "darwin" else _File()
    return _impl


# ------------------------------------------------------------------------------------------------ API
def _header(name: str) -> tuple[str, int]:
    h = _store().read(name)
    if not h:
        return "", 0
    try:
        ver, gen, n = h.split(":")
        return (gen, int(n)) if ver == "v1" else ("", 0)
    except ValueError:
        return "", 0


def set_secret(name: str, value: str) -> None:
    """Zapisz (nadpisuje). Rzuca SecretStoreError."""
    data = base64.b64encode(value.encode("utf-8")).decode("ascii")
    parts = [data[i:i + _CHUNK] for i in range(0, len(data), _CHUNK)]
    with _lock:
        s = _store()
        old_gen, old_n = _header(name)
        gen = uuid.uuid4().hex[:8]
        for i, part in enumerate(parts):
            s.write(f"{name}.{gen}.{i}", part)
        s.write(name, f"v1:{gen}:{len(parts)}")
        _cache[name] = value
        _drop_parts(name, old_gen, old_n)


def _drop_parts(name: str, gen: str, n: int) -> None:
    for i in range(n):
        try:
            _store().delete(f"{name}.{gen}.{i}")
        except SecretStoreError:
            pass                      # osierocona część poprzedniej wartości – nie blokuje pracy


def get_secret(name: str, fresh: bool = False) -> Optional[str]:
    """Wartość albo None. fresh=True – prosto z magazynu (z pominięciem pamięci podręcznej)."""
    with _lock:
        if not fresh and name in _cache:
            return _cache[name]
        gen, n = _header(name)
        value = None
        if gen:
            parts = [_store().read(f"{name}.{gen}.{i}") for i in range(n)]
            if all(p is not None for p in parts):
                try:
                    value = base64.b64decode("".join(parts)).decode("utf-8")   # type: ignore[arg-type]
                except ValueError:
                    value = None
        _cache[name] = value
        return value


def delete_secret(name: str) -> None:
    with _lock:
        gen, n = _header(name)
        _store().delete(name)
        _cache[name] = None
        _drop_parts(name, gen, n)


def delete_all() -> None:
    """Wszystkie klucze i tokeny aplikacji (np. przy odinstalowaniu)."""
    for name in NAMES:
        try:
            delete_secret(name)
        except SecretStoreError:
            pass


def known_values() -> list[str]:
    """Wartości używane w tej sesji (także tokeny z zapisów JSON) – do maskowania w komunikatach."""
    out: list[str] = []
    for value in list(_cache.values()):
        if not value:
            continue
        try:
            d = json.loads(value)
        except ValueError:
            d = None
        out += [str(d[k]) for k in ("access", "refresh") if d.get(k)] if isinstance(d, dict) else [value]
    return sorted((v for v in out if len(v) >= 6), key=len, reverse=True)
