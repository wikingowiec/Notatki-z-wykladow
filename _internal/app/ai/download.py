"""Pobieranie dużych plików: wznawianie po przerwie (plik .part), postęp, anulowanie, sprawdzenie sumy SHA-256."""
from __future__ import annotations

import hashlib
import logging
import os
import re
import shutil
import time
from pathlib import Path
from typing import Callable, Optional

from ..i18n import tr
from .base import Cancelled, LLMError

log = logging.getLogger(__name__)
CHUNK = 1 << 20
RETRIES = 6                 # tyle prób z rzędu bez żadnego postępu
MARGIN = 500 * 1024 ** 2    # tyle miejsca na dysku ma zostać
TIMEOUT = (15, 30)          # połączenie, przerwa w danych (s)


def part_path(dest: Path, url: str) -> Path:
    """Niedokończony plik; skrót adresu w nazwie = po zmianie wersji nie doklejamy do starego."""
    return dest.with_name(f"{dest.name}.{hashlib.sha1(url.encode()).hexdigest()[:8]}.part")


def check_space(folder: Path, need: int) -> None:
    """LLMError, gdy na dysku nie zmieści się need bajtów (z zapasem)."""
    p = Path(folder)
    while not p.exists() and p != p.parent:
        p = p.parent
    try:
        free = shutil.disk_usage(p).free
    except OSError:
        return
    if need > 0 and free < need + MARGIN:
        from ..perf import fmt_gb
        raise LLMError(tr("Za mało miejsca na dysku: potrzeba {need}, wolne jest {free}.",
                          need=fmt_gb((need + MARGIN) / 1e9), free=fmt_gb(free / 1e9)))


def _cancelled(cancel) -> bool:
    return cancel is not None and cancel.is_set()


def _sleep(seconds: float, cancel) -> None:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if _cancelled(cancel):
            raise Cancelled()
        time.sleep(0.1)


def _linked(r) -> tuple[int, str]:
    """Hugging Face podaje w pierwszej odpowiedzi (przed przekierowaniem) rozmiar i SHA-256 pliku."""
    for x in [*r.history, r]:
        tag = x.headers.get("X-Linked-Etag", "").removeprefix("W/").strip('"').lower()
        if re.fullmatch(r"[0-9a-f]{64}", tag):
            size = x.headers.get("X-Linked-Size", "")
            return int(size) if size.isdigit() else 0, tag
    return 0, ""


def download(url: str, dest: Path, size: int = 0, sha256: str = "",
             progress: Optional[Callable[[int, int], None]] = None, cancel=None) -> None:
    """Pobiera url do dest (gotowy plik pojawia się dopiero po sprawdzeniu). size = dokładny rozmiar albo 0.
    progress(pobrane, całość). Przerwane pobieranie zostawia .part i następnym razem zaczyna od tego miejsca."""
    import requests
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = part_path(dest, url)
    want_sha, total = sha256.lower(), size
    digest, have = hashlib.sha256(), 0
    if part.exists():
        with open(part, "rb") as f:                     # suma tego, co już jest
            while chunk := f.read(CHUNK * 4):
                if _cancelled(cancel):
                    raise Cancelled()
                digest.update(chunk)
                have += len(chunk)
        log.info("Pobieranie %s: wznawiam od %d B", dest.name, have)

    def restart() -> None:
        nonlocal digest, have
        part.unlink(missing_ok=True)
        digest, have = hashlib.sha256(), 0

    fails, bad_sums, last = 0, 0, 0.0
    while True:
        if _cancelled(cancel):
            raise Cancelled()
        start = have
        try:
            if total and have > total:
                restart()
            if not total or have < total:
                headers = {"Accept-Encoding": "identity"}
                if have:
                    headers["Range"] = f"bytes={have}-"
                with requests.get(url, headers=headers, stream=True, timeout=TIMEOUT) as r:
                    lsize, lsha = _linked(r)
                    want_sha = want_sha or lsha
                    total = total or lsize
                    if r.status_code == 416:            # .part dłuższy niż plik na serwerze albo już cały
                        if not total or have != total:
                            restart()
                            raise OSError("416")
                    elif not r.ok:
                        if r.status_code in (401, 403, 404, 410):
                            raise LLMError(tr("Serwer odmówił pobrania pliku {name} (błąd {code}).",
                                              name=dest.name, code=r.status_code))
                        raise OSError(f"HTTP {r.status_code}")
                    else:
                        if have and r.status_code != 206:       # serwer nie umie wznawiać
                            restart()
                        length = r.headers.get("Content-Length", "")
                        if length.isdigit():
                            full = have + int(length)
                            if total and full != total:
                                raise OSError(f"rozmiar {full} zamiast {total}")
                            total = full
                        check_space(dest.parent, max(0, total - have))
                        with open(part, "ab") as f:
                            for chunk in r.iter_content(CHUNK):
                                f.write(chunk)
                                digest.update(chunk)
                                have += len(chunk)
                                if _cancelled(cancel):
                                    raise Cancelled()
                                now = time.monotonic()
                                if progress and now - last > 0.25:
                                    last = now
                                    progress(have, total or have)
                if total and have < total:
                    raise OSError(f"połączenie przerwane po {have} z {total} B")    # i18n: nie
            if want_sha and digest.hexdigest() != want_sha:
                bad_sums += 1
                log.warning("Pobieranie %s: zła suma SHA-256", dest.name)
                restart()
                if bad_sums >= 2:
                    raise LLMError(tr("Pobrany plik {name} jest uszkodzony. Spróbuj ponownie później.", name=dest.name))
                continue
            break
        except (requests.RequestException, OSError) as e:
            if isinstance(e, OSError) and e.errno == 28:        # ENOSPC
                raise LLMError(tr("Zabrakło miejsca na dysku.")) from e
            fails = 1 if have > start else fails + 1
            # nie logujemy adresu z wyjątku: podpisany adres CDN jest tymczasowym kluczem
            log.warning("Pobieranie %s: %s (próba %d)", dest.name, type(e).__name__, fails)
            if fails >= RETRIES:
                raise LLMError(tr("Pobieranie przerwane – sprawdź internet i spróbuj ponownie. "
                                  "Zacznie się od miejsca, w którym stanęło.")) from e
            _sleep(min(15, 2 ** (fails - 1)), cancel)
    if not want_sha:
        log.warning("Pobieranie %s: brak sumy SHA-256, sprawdzono tylko rozmiar", dest.name)
    os.replace(part, dest)
    if progress:
        progress(have, have)
