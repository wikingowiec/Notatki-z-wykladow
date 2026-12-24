"""Wybór AI (nowe w 2.4) – wspólne widżety instalatora i Ustawień.

AiModeChooser – karty „Na tym komputerze” / „W chmurze” (i mała opcja „Mam już Ollamę”).
CloudPanel    – dostawca, logowanie albo klucz, zgoda, modele, sprawdzenie połączenia.
BuiltinPanel  – modele wbudowane: wybór, pobieranie, usuwanie (tylko Ustawienia).
BuiltinTask   – pobieranie AI wbudowanego w tle; jedno na aplikację, postęp widać w Ustawieniach i w banerach.

Instalator pokazuje te widżety, zanim powstaną biblioteki aplikacji: bez numpy przy imporcie (dlatego nie ma tu
ui/widgets.run_async), a moduł chmury (requests) ładuje się dopiero w CloudPanel."""
from __future__ import annotations

import copy
import logging
import re
import threading
import weakref
from pathlib import Path
from typing import Callable, Optional

from PySide6.QtCore import QObject, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QIcon, QImage, QPainter, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QComboBox, QCompleter, QHBoxLayout, QLineEdit, QMenu, QMessageBox, QProgressBar,
                               QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from .. import perf
from ..ai.registry import provider_title
from ..i18n import gb as gb_text
from ..i18n import tr
from . import theme as TH
from .cloud_dialogs import ChatGPTNotice, ConsentDialog, browser_name_note, open_url
from .controls import (AdaptiveBox, GroupSection, StatusDot, ToggleSwitch, editable_combo, hbox, label, set_icon,
                       show_if)
from .profile_card import common_px, fit_title, same_titles
from .theme import T, icon_pixmap, qcolor

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------------------------- praca w tle
class _Bridge(QObject):
    done = Signal(object, object)

    def __init__(self):
        super().__init__()
        self.done.connect(lambda cb, res: cb(res), Qt.ConnectionType.QueuedConnection)


_bridge: Optional[_Bridge] = None


def in_thread(owner: QObject, fn: Callable, done: Callable, failed: Optional[Callable] = None) -> threading.Thread:
    """fn() w wątku, done(wynik) / failed(wyjątek) w wątku interfejsu – o ile owner jeszcze istnieje. Wątek „daemon”:
    logowanie czekające na przeglądarkę nie może wstrzymać zamknięcia aplikacji."""
    global _bridge
    if _bridge is None:
        _bridge = _Bridge()
    bridge, ref = _bridge, weakref.ref(owner)

    def deliver(cb):
        def call(res):
            import shiboken6
            o = ref()
            if o is not None and shiboken6.isValid(o) and cb is not None:
                cb(res)
        return call

    def work():
        try:
            out, cb = fn(), done
        except Exception as e:  # noqa: BLE001
            out, cb = e, failed
            if failed is None:
                log.exception("zadanie w tle")
        try:
            bridge.done.emit(deliver(cb), out)
        except RuntimeError:            # aplikacja się zamyka
            pass
    th = threading.Thread(target=work, name="AI-UI", daemon=True)
    th.start()
    return th


# ---------------------------------------------------------------------------------------------- sprzęt, rozmiary, profile
def short_hw(hw: dict) -> str:
    """„RTX 4060, 16 GB RAM” / „Apple M2, 16 GB pamięci”."""
    ram = f"{round(hw.get('ram_gb') or 0)} GB"
    if hw.get("apple"):
        return tr("{chip}, {gb} pamięci", chip=hw.get("cpu") or "Apple", gb=ram)
    gpus = hw.get("gpus") or []
    if gpus:
        name = re.sub(r"\((R|TM)\)|®|™|\bNVIDIA\b|\bGeForce\b|\bLaptop GPU\b", "", gpus[0]["name"])
        name = re.sub(r"\s+", " ", name).strip()
    else:
        name = tr("bez karty graficznej")
    return f"{name}, {ram} RAM" if hw.get("ram_gb") else name


def hw_level(hw: dict) -> str:
    """Czy AI na tym komputerze ma sens: "good" / "slow" / "weak" / "no" (nieobsługiwane) / "" (nie wiadomo)."""
    from ..ai import engine
    if hw.get("t") and not engine.pick_variant(hw):
        return "no"
    ram = hw.get("ram_gb") or 0
    if not ram:
        return ""
    if hw.get("apple"):
        return "good" if ram >= 15 else "slow"
    vram = max([g.get("vram_gb") or 0 for g in hw.get("gpus") or []] + [0])
    if vram >= 7.5:
        return "good"
    # najmniejszy model zajmuje ok. 6 GB pamięci – obok systemu i rozpoznawania mowy musi zostać miejsce
    return "slow" if ram >= 11 else "weak"


def setup_gb(mode: str, key: str, hw: dict, with_libs: bool = True) -> float:
    """Ile GB pobiera instalator w danym trybie AI. "builtin" może uruchomić nvidia-smi – wołaj w wątku."""
    if mode == "ollama":
        return perf.download_gb(key, hw, with_libs)
    if mode == "builtin":
        return perf.builtin_download_gb(key, hw, with_libs)
    tot = perf.WHISPER_GB.get(perf.values(key, hw)["whisper_model"], 1.5)
    if with_libs:
        tot += perf.MAC_LIBS_GB if hw.get("apple") else perf.LIBS_GB - (0 if perf.has_nvidia(hw) else perf.CUDA_LIBS_GB)
    return round(tot, 1)


def hw_report(settings, refresh: bool = False) -> dict:
    """Sprzęt i wszystko, co z niego wynika, dla obu ekranów wyboru. Wołaj w wątku (do kilku sekund)."""
    from ..ollama_local import find_ollama
    try:
        hw = perf.hardware(settings, refresh=refresh)
    except Exception:  # noqa: BLE001
        log.exception("wykrywanie sprzętu")
        hw = {}
    base = hw or {"cpu": "", "threads": 4, "ram_gb": 0, "gpus": []}
    key, why = perf.recommend(base)
    return {"hw": base, "known": bool(hw), "key": key, "why": why, "level": hw_level(base) if hw else "",
            "ollama": bool(find_ollama()),
            "setup": {m: {k: setup_gb(m, k, base) for k in perf.ORDER} for m in ("builtin", "cloud", "ollama")},
            "models": {m: {k: setup_gb(m, k, base, False) for k in perf.ORDER} for m in ("builtin", "cloud", "ollama")}}


def level_text(rep: dict) -> tuple[str, str]:
    """(kropka, zdanie) o tym komputerze."""
    pc = short_hw(rep["hw"])
    return {"good": ("green", tr("Twój komputer: {pc} – da radę.", pc=pc)),
            "slow": ("orange", tr("Twój komputer: {pc} – da radę, ale wolno.", pc=pc)),
            "weak": ("red", tr("Twój komputer: {pc} – za słaby, wybierz AI w chmurze.", pc=pc)),
            "no": ("red", tr("AI na tym komputerze potrzebuje Maca z układem Apple M1 lub nowszym – wybierz chmurę.")),
            }.get(rep["level"], ("gray", tr("Nie udało się sprawdzić sprzętu.")))


# pola profilu, które mają znaczenie w danym trybie (modele Ollamy nie obchodzą innych trybów)
_CLOUD_FIELDS = ("whisper_model", "whisper_beam", "live_chunk_seconds")
_OLLAMA_ONLY = ("ollama_model", "live_model", "vision_model")


def current_profile(settings, hw: dict) -> str:
    """Profil wydajności odpowiadający ustawieniom w bieżącym trybie AI ("" = własne)."""
    from ..ai import ai_mode
    mode = ai_mode(settings)
    if mode == "ollama":
        return perf.current(settings, hw)
    fields = _CLOUD_FIELDS if mode == "cloud" else tuple(f for f in perf.FIELDS if f not in _OLLAMA_ONLY)
    if mode == "builtin" and any((settings.builtin_model, settings.builtin_model_fast, settings.builtin_vision_model)):
        return ""
    for key in perf.ORDER:
        vals = perf.values(key, hw)
        if all(perf._eq(getattr(settings, f, None), vals[f]) for f in fields):
            return key
    return ""


def apply_profile(settings, key: str, hw: dict) -> None:
    """Profil dla bieżącego trybu: w chmurze ustawia tylko rozpoznawanie mowy, wbudowane AI wraca do zalecanych modeli."""
    from ..ai import ai_mode
    mode = ai_mode(settings)
    keep = {f: getattr(settings, f) for f in ("live_notes", "describe_slides")} if mode == "cloud" else {}
    perf.apply(settings, key, hw)
    for f, v in keep.items():
        setattr(settings, f, v)
    if mode == "builtin":
        settings.builtin_model = settings.builtin_model_fast = settings.builtin_vision_model = ""


def set_profile_mode(card, mode: str, hw: Optional[dict] = None) -> None:
    """Opis karty profilu. W chmurze profil dotyczy tylko rozpoznawania mowy: model i dokładność (whisper_beam). Bez
    karty NVIDIA dwa profile mają ten sam model – wtedy opis mówi, czym się naprawdę różnią."""
    if mode == "cloud":
        model = {k: perf.values(k, hw or {})["whisper_model"] for k in perf.ORDER}
        same = {"zrownowazony": model["zrownowazony"] == model["lekki"], "pelna": model["pelna"] == model["zrownowazony"]}
        card.for_text = {"lekki": tr("Najszybszy tekst"), "zrownowazony": tr("Dokładniej i nadal na bieżąco"),
                         "pelna": tr("Najdokładniejszy tekst")}[card.key]
        card.desc = {
            "lekki": tr("Nie obciąża komputera podczas wykładu. Może być trochę więcej pomyłek w tekście."),
            "zrownowazony": tr("Ten sam model mowy co „Lekki”, ale sprawdza każde zdanie dokładniej.") if
            same["zrownowazony"] else tr("Większy model mowy: mniej pomyłek w tekście. Dobry na nowszy komputer."),
            "pelna": tr("Ten sam model mowy co „Zrównoważony”, ale sprawdza każde zdanie najdokładniej – pracuje dłużej, "
                        "więc potrzebuje mocnego komputera.") if same["pelna"] else
            tr("Największy model mowy i najmniej pomyłek. Potrzebuje mocnej karty NVIDIA."),
        }[card.key]
    else:
        card.for_text, card.desc = perf.FOR.get(card.key, ""), perf.DESC.get(card.key, "")
    card.updateGeometry()
    card.update()


# ---------------------------------------------------------------------------------------------- karty wyboru
class AiCard(QWidget):
    """Duża karta wyboru (jak profile_card.ProfileCard): ikona, nazwa, opis i fakty z kolorową kropką."""
    clicked = Signal(str)

    def __init__(self, key: str, icon: str, title: str, desc: str, compact: bool = False):
        super().__init__()
        self.key, self.icon, self.title, self.desc, self.compact = key, icon, title, desc, compact
        self.peers = [self]             # karty tego samego rzędu (profile_card.same_titles)
        self.facts: list[tuple[str, str]] = []
        self.selected = self.recommended = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumWidth(220)
        sp = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sp.setHeightForWidth(True)
        self.setSizePolicy(sp)
        self.setAccessibleName(title)
        self.setAccessibleDescription(desc)

    TITLE_PX = (20, 19, 18, 17, 16, 15)

    def title_px(self) -> int:
        return fit_title(self.title, self._title_room(self.width()), self.TITLE_PX)

    @staticmethod
    def _title_room(width: int) -> float:
        """Miejsce na nazwę: bez marginesów, ikony i „ptaszka” – on ma swoje miejsce także na niezaznaczonej karcie,
        żeby nazwa nie zmieniała rozmiaru po kliknięciu."""
        return width - 3 - 36 - 34 - 24

    def resizeEvent(self, e):
        super().resizeEvent(e)
        for c in self.peers:
            c.update()

    def set_state(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.setAccessibleDescription(" ".join([self.desc] + [x for _k, x in self.facts]))
        self.updateGeometry()
        self.update()

    def sizeHint(self):
        return QSize(300, self.heightForWidth(300))

    def minimumSizeHint(self):
        return QSize(220, 120)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w: int) -> int:
        return self._draw(None, w)

    def mousePressEvent(self, _e):
        if self.isEnabled():
            self.clicked.emit(self.key)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.clicked.emit(self.key)
        else:
            super().keyPressEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(0.55)
        self._draw(p, self.width())
        p.end()

    def _draw(self, p: Optional[QPainter], width: int) -> int:
        """Ten sam układ do mierzenia (p=None) i rysowania; zwraca potrzebną wysokość."""
        t = T()
        r = QRectF(1.5, 11.5, width - 3, self.height() - 13)          # nad ramką miejsce na znaczek „Polecany”
        if p:
            p.setPen(QPen(qcolor(t.accent if self.selected else t.line), 2.4 if self.selected else 1))
            p.setBrush(qcolor(t.accent_soft if self.selected else t.surface))
            p.drawRoundedRect(r, t.r("lg"), t.r("lg"))
            if self.hasFocus():
                p.setPen(QPen(qcolor(t.accent, 120), 1, Qt.PenStyle.DashLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r.adjusted(4, 4, -4, -4), max(2, t.r("lg") - 3), max(2, t.r("lg") - 3))
        x, y, w = r.left() + 18, r.top() + 16, r.width() - 36
        f = QFont(TH.DISPLAY_FAMILY)
        f.setWeight(QFont.Weight.DemiBold)
        room = self._title_room(width)
        f.setPixelSize(common_px(self))
        if p:
            p.drawPixmap(int(x), int(y + 3), icon_pixmap(self.icon, t.accent, 22, self.devicePixelRatioF()))
            p.setFont(f)
            p.setPen(qcolor(t.text))
            p.drawText(QRectF(x + 34, y, room, 28), Qt.AlignmentFlag.AlignVCenter, self.title)
            if self.selected:
                c = QRectF(r.right() - 36, y + 3, 22, 22)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(t.accent))
                p.drawEllipse(c)
                p.setPen(QPen(qcolor(t.on_accent), 2))
                p.drawPolyline([c.center() + d for d in (QPointF(-5, 0), QPointF(-1.5, 3.5), QPointF(5, -3.5))])
        y += 36

        def text(s: str, px: int, color: str, left: float = 0, bold: bool = False) -> float:
            fu = QFont(TH.UI_FAMILY)
            fu.setPixelSize(px)
            if bold:
                fu.setWeight(QFont.Weight.DemiBold)
            flags = int(Qt.TextFlag.TextWordWrap)
            h = QFontMetrics(fu).boundingRect(0, 0, int(w - left), 2000, flags, s).height()
            if p:
                p.setFont(fu)
                p.setPen(qcolor(color))
                p.drawText(QRectF(x + left, y, int(w - left), h + 3), flags | int(Qt.AlignmentFlag.AlignLeft), s)
            return h
        y += text(self.desc, 13, t.text2) + (8 if self.compact else 12)
        for kind, s in self.facts:
            if p:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor({"green": t.green, "orange": t.orange, "red": t.red}.get(kind, t.text3)))
                p.drawEllipse(QRectF(x + 1, y + 5, 7, 7))
            y += text(s, 12, t.text if kind in ("green", "orange", "red") else t.text2, 18) + 6
        if self.recommended and p:
            fb = QFont(TH.UI_FAMILY)
            fb.setPixelSize(11)
            fb.setWeight(QFont.Weight.Bold)
            fb.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.6)
            p.setFont(fb)
            txt = tr("POLECANY")
            bw = p.fontMetrics().horizontalAdvance(txt) + 22
            badge = QRectF(r.right() - 18 - bw, r.top() - 10, bw, 21)
            p.setPen(QPen(qcolor(t.surface), 2))
            p.setBrush(qcolor(t.green))
            p.drawRoundedRect(badge, 10.5, 10.5)
            p.setPen(qcolor(t.on_accent))
            p.drawText(badge, Qt.AlignmentFlag.AlignCenter, txt)
        return int(y + 12)


class AiModeChooser(QWidget):
    """„Na tym komputerze” albo „W chmurze” (i Ollama, gdy jest). Tylko pokazuje wybór – zapisuje go ekran."""
    chosen = Signal(str)

    def __init__(self, compact: bool = False):
        super().__init__()
        self.mode = ""
        self.compact = compact
        self.cards = {
            "builtin": AiCard("builtin", "display", tr("Na tym komputerze"),
                              tr("Prywatnie, bez internetu i za darmo. Notatki i slajdy nie opuszczają komputera."), compact),
            "cloud": AiCard("cloud", "cloud", tr("W chmurze"),
                            tr("Szybko na każdym komputerze. Wymaga internetu i konta u dostawcy AI."), compact)}
        box = AdaptiveBox(threshold=520, spacing=12)
        for c in self.cards.values():
            c.clicked.connect(self._click)
            box.add(c, 1)
        same_titles(self.cards.values())
        self.btn_ollama = QPushButton(tr("Mam już Ollamę – użyj jej"))
        self.btn_ollama.setObjectName("chipBtn")
        self.btn_ollama.setCheckable(True)
        self.btn_ollama.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_ollama.clicked.connect(lambda: self._click("ollama"))
        self.btn_ollama.hide()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        v.addWidget(box)
        v.addWidget(self.btn_ollama, 0, Qt.AlignmentFlag.AlignLeft)
        self.cards["builtin"].set_state(facts=[("gray", tr("Sprawdzam sprzęt…"))])
        self.cards["cloud"].set_state(facts=self._cloud_facts())

    @staticmethod
    def _cloud_facts() -> list[tuple[str, str]]:
        return [("orange", tr("Do wybranej firmy trafiają: transkrypcja, notatki, pytania i – jeśli "
                              "pozwolisz – obrazy slajdów.")),
                ("green", tr("Nagranie dźwięku zostaje na komputerze."))]

    def set_report(self, rep: dict, installer: bool = False, downloaded: bool = False):
        """Ocena sprzętu i rozmiary z hw_report(). installer – rozmiary razem z bibliotekami i modelem mowy."""
        local, cloud = self.cards["builtin"], self.cards["cloud"]
        key, m = rep["key"], rep["models"]
        # w Ustawieniach model mowy już jest – liczy się tylko silnik i modele AI
        size = perf.fmt_gb(rep["setup"]["builtin"][key] if installer else m["builtin"][key] - m["cloud"][key])
        facts = [level_text(rep)]
        if rep["level"] != "no":
            facts.append(("green", tr("Modele AI są pobrane.")) if downloaded else
                         ("gray", tr("Do pobrania ok. {fmt_gb}", fmt_gb=size)))
        local.set_state(facts=facts, recommended=rep["level"] == "good")
        local.setEnabled(rep["level"] != "no")
        facts = self._cloud_facts()
        if installer:
            facts.append(("gray", tr("Do pobrania ok. {fmt_gb}", fmt_gb=perf.fmt_gb(rep["setup"]["cloud"][rep["key"]]))))
        cloud.set_state(facts=facts, recommended=rep["level"] in ("slow", "weak", "no"))
        show_if(self.btn_ollama, rep["ollama"] or self.mode == "ollama")

    def recommended(self) -> str:
        return next((k for k, c in self.cards.items() if c.recommended), "builtin")

    def set_mode(self, mode: str):
        self.mode = mode
        for k, c in self.cards.items():
            c.set_state(selected=k == mode)
        self.btn_ollama.setChecked(mode == "ollama")
        self.btn_ollama.setText(tr("Ollama – wybrana") if mode == "ollama" else tr("Mam już Ollamę – użyj jej"))
        if mode == "ollama":
            show_if(self.btn_ollama, True)

    def _click(self, mode: str):
        self.set_mode(mode)
        self.chosen.emit(mode)


# ---------------------------------------------------------------------------------------------- pobieranie AI wbudowanego
class BuiltinTask(QObject):
    """Pobieranie silnika i modeli w tle. Przerwane – wznowi się od tego samego miejsca."""
    changed = Signal()
    finished = Signal(bool)
    _progress = Signal(str, float)
    _inst: Optional["BuiltinTask"] = None

    @classmethod
    def get(cls, settings) -> "BuiltinTask":
        if cls._inst is None:
            cls._inst = cls()
        cls._inst.settings = settings
        return cls._inst

    def __init__(self):
        super().__init__()
        self.settings = None
        self.busy, self.text, self.frac, self.error = False, "", 0.0, ""
        self._cancel = threading.Event()
        self._progress.connect(self._on_progress)

    def start(self, models: Optional[list[str]] = None) -> None:
        """models – tylko te modele (i silnik); None – wszystko, czego trzeba przy obecnych ustawieniach."""
        if self.busy:
            return
        self.busy, self.text, self.frac, self.error = True, tr("Przygotowuję pobieranie…"), -1.0, ""
        self._cancel = cancel = threading.Event()
        settings = self.settings
        self.changed.emit()

        def work():
            from ..ai import builtin
            if models is None:
                builtin.install(settings, self._progress.emit, cancel)
                return
            b = builtin.BuiltinBackend(settings)
            for m in models:
                b.ensure_model(m, self._progress.emit, cancel)
        in_thread(self, work, lambda _r: self._end(""), self._failed)

    def cancel(self) -> None:
        self._cancel.set()
        self.text = tr("Zatrzymuję…")
        self.changed.emit()

    def _on_progress(self, text: str, frac: float):
        if self.busy and not self._cancel.is_set():
            self.text, self.frac = text, frac
            self.changed.emit()

    def _failed(self, e: Exception):
        from ..ai import Cancelled, LLMError
        if isinstance(e, Cancelled):
            self._end(None)
            return
        if not isinstance(e, LLMError):
            log.error("Pobieranie AI wbudowanego", exc_info=e)
        self._end(str(e) if isinstance(e, LLMError) else tr("Nie udało się pobrać AI. Sprawdź internet i spróbuj ponownie."))

    def _end(self, err: Optional[str]):
        """err: "" = pobrano, None = przerwane przez użytkownika."""
        self.busy, self.text, self.frac, self.error = False, "", 0.0, err or ""
        self.changed.emit()
        self.finished.emit(err == "")


# ---------------------------------------------------------------------------------------------- panel AI wbudowanego
class BuiltinPanel(QWidget):
    """Ustawienia → AI, tryb „Na tym komputerze”: modele, pobieranie i usuwanie."""
    changed = Signal()              # inny model albo zmienił się stan pobrania
    FIELDS = (("main", "builtin_model"), ("fast", "builtin_model_fast"), ("vision", "builtin_vision_model"))

    def __init__(self, settings, busy: Callable[[], str] = lambda: ""):
        super().__init__()
        self.s, self.busy = settings, busy
        self.state: dict = {}
        self._loading = False
        self.task = BuiltinTask.get(settings)
        self.dot = StatusDot("gray")
        self.text = label(tr("Sprawdzanie…"), "secondary", wrap=True)
        self.btn_get = QPushButton(tr("Pobierz brakujące"))
        self.btn_get.setObjectName("primary")
        self.btn_get.clicked.connect(lambda: self.task.start())
        self.btn_retry = QPushButton(tr("Spróbuj ponownie"))
        self.btn_retry.clicked.connect(self._retry)
        self.btn_cancel = QPushButton(tr("Przerwij"))
        self.btn_cancel.clicked.connect(self.task.cancel)
        for b in (self.btn_get, self.btn_retry, self.btn_cancel):
            b.hide()
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.hide()
        top = QWidget()
        tv = QVBoxLayout(top)
        tv.setContentsMargins(16, 12, 16, 12)
        tv.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(self.dot)
        head.addWidget(self.text, 1)
        for b in (self.btn_retry, self.btn_get, self.btn_cancel):
            head.addWidget(b)
        tv.addLayout(head)
        tv.addWidget(self.bar)
        self.group = g = GroupSection(tr("Modele na tym komputerze"))
        g.add(top)
        self.combos: dict[str, QComboBox] = {}
        for kind, title, sub in (
                ("main", tr("Model notatek (po wykładzie)"), tr("Pełna notatka, podsumowanie, fiszki, pytania i egzaminy.")),
                ("fast", tr("Model na żywo (w trakcie)"), tr("Lżejszy – pisze notatki podczas nagrywania.")),
                ("vision", tr("Model do slajdów (widzi obrazy)"), tr("Opisuje zdjęcia, schematy i wykresy."))):
            c = QComboBox()
            c.setMinimumWidth(270)
            c.currentIndexChanged.connect(self._picked)
            self.combos[kind] = c
            g.add_row(title, c, sub)
        self.btn_del = QPushButton(tr("Usuń…"))
        self.btn_del.clicked.connect(self._delete_menu)
        self.row_del = g.add_row(tr("Usuń pobrane modele"), self.btn_del)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(g)
        self.task.changed.connect(self._render)
        self.task.finished.connect(lambda _ok: self.refresh())
        self._fill()

    # -- stan
    def refresh(self):
        s = self.s

        def work() -> dict:
            from ..ai import LLMError, builtin, catalog, engine
            out = {"plan": [], "error": "", "used": builtin.disk_usage(), "have": {}, "engine": bool(engine.installed()),
                   "failed": "" if engine.server.alive else engine.server.recent_error()}
            for k, m in catalog.MODELS.items():
                if engine.has_model(k):
                    out["have"][k] = m.size
            try:
                out["plan"] = builtin.install_plan(s)
            except LLMError as e:
                out["error"] = str(e)
            return out
        in_thread(self, work, self._loaded)

    def _loaded(self, st: dict):
        self.state = st
        self._fill()
        self._render()
        self.changed.emit()

    def missing(self) -> list:
        return [i for i in self.state.get("plan", []) if not i.present]

    def downloaded(self) -> bool:
        return bool(self.state) and not self.state["error"] and not self.missing()

    def _fill(self):
        from ..ai import builtin, catalog
        have, prof = self.state.get("have", {}), builtin._profile(self.s)
        opts = {"main": (catalog.BIELIK_11, catalog.BIELIK_45), "fast": (catalog.BIELIK_45, catalog.BIELIK_11),
                "vision": (catalog.QWEN_VL8, catalog.QWEN_VL4)}
        self._loading = True
        for kind, field in self.FIELDS:
            c = self.combos[kind]
            c.clear()
            rec = perf.builtin_models(prof)[kind]
            c.addItem(tr("Zalecany: {name}", name=catalog.MODELS[rec].title), "")
            for k in opts[kind]:
                m = catalog.MODELS[k]
                c.addItem(f"{m.title} · " + (tr("pobrany") if k in have else gb_text(m.size)), k)
            c.setCurrentIndex(max(0, c.findData(getattr(self.s, field, "") or "")))
        self._loading = False

    def _render(self):
        t, st = self.task, self.state
        show_if(self.bar, t.busy)
        show_if(self.btn_cancel, t.busy)
        if t.busy:
            self.bar.setRange(0, 1000 if t.frac >= 0 else 0)
            self.bar.setValue(int(1000 * max(0.0, t.frac)))
        if not st:
            if t.busy:
                self.text.setText(t.text)
            return
        miss = self.missing()
        size = sum(i.size for i in miss)
        show_if(self.btn_get, bool(miss) and not t.busy)
        self.btn_get.setText(tr("Pobierz · {size}", size=gb_text(size)))
        show_if(self.btn_retry, bool(st["failed"]) and not miss and not t.busy)
        self.dot.set("orange" if t.busy or miss else "red" if st["failed"] or st["error"] else "green")
        if t.busy:
            self.text.setText(t.text)
        elif t.error:
            self.dot.set("red")
            self.text.setText(t.error)
        elif st["error"]:
            self.text.setText(st["error"])
        elif miss:
            self.text.setText(tr("Do pobrania: {items}.", items=", ".join(i.label for i in miss)) + " " +
                              tr("Pobieranie idzie w tle i można je przerwać."))
        elif st["failed"]:
            self.text.setText(st["failed"])
        else:
            self.text.setText(tr("Gotowe – silnik i modele są pobrane."))
        used = st["used"]
        self.btn_del.setEnabled(bool(used) and not t.busy)
        self.row_del.subtitle.setText(tr("Zwolnisz {size}. Notatki i nagrania zostają.", size=gb_text(used)) if used else
                                      tr("Nic nie jest pobrane."))
        show_if(self.row_del.subtitle, True)

    # -- działania
    def _picked(self, _i: int):
        if self._loading:
            return
        for kind, field in self.FIELDS:
            setattr(self.s, field, self.combos[kind].currentData() or "")
        self.s.save()
        self.refresh()

    def _retry(self):
        s = self.s
        self.text.setText(tr("Uruchamiam silnik AI…"))
        self.btn_retry.setEnabled(False)

        def done(_err: str):
            try:
                self.refresh()                    # powód niepowodzenia pamięta silnik – pokaże go _render()
            finally:
                self.btn_retry.setEnabled(True)

        def failed(e: Exception):                 # nieoczekiwany błąd: przycisk musi wrócić, a powód – być widoczny
            log.error("ponowne uruchomienie silnika AI", exc_info=e)
            try:
                self.dot.set("red")
                self.text.setText(tr("Nie udało się uruchomić silnika AI. Spróbuj ponownie albo zobacz szczegóły w logu."))
            finally:
                self.btn_retry.setEnabled(True)
        in_thread(self, lambda: retry_engine(s), done, failed)

    def _delete_menu(self):
        from ..ai import catalog
        have = self.state.get("have", {})
        m = QMenu(self)
        for k, size in have.items():
            m.addAction(f"{catalog.MODELS[k].title} · {gb_text(size)}", lambda k=k: self._delete(k))
        if have:
            m.addSeparator()
        m.addAction(tr("Wszystko (silnik i modele) · {size}", size=gb_text(self.state.get("used", 0))), lambda: self._delete(""))
        m.exec(self.btn_del.mapToGlobal(self.btn_del.rect().bottomLeft()))

    def _delete(self, key: str):
        """key "" = silnik i wszystkie modele."""
        from ..ai import catalog
        why = self.busy()
        if why:
            QMessageBox.information(self, tr("Usuń pobrane modele"), why)
            return
        size = self.state.get("have", {}).get(key, 0) if key else self.state.get("used", 0)
        name = catalog.MODELS[key].title if key else tr("silnik AI i wszystkie pobrane modele")
        if QMessageBox.question(self, tr("Usuń pobrane modele"),
                                tr("Usunąć: {name}? Zwolnisz {size}. W każdej chwili można pobrać je ponownie.", name=name,
                                   size=gb_text(size))) != QMessageBox.StandardButton.Yes:
            return
        self.btn_del.setEnabled(False)

        def work():
            from ..ai import LLMError, builtin
            if key:
                builtin.remove_model(key)
            elif not builtin.remove_all():
                raise LLMError(tr("Część plików jest zajęta. Zamknij aplikację i spróbuj ponownie."))

        def failed(e):
            QMessageBox.warning(self, tr("Usuń pobrane modele"), str(e))
            self.refresh()
        in_thread(self, work, lambda _r: self.refresh(), failed)


def retry_engine(settings) -> str:
    """Uruchom silnik wbudowany od nowa (blokuje – także kilka minut). Zwraca powód niepowodzenia albo ""."""
    from ..ai import LLMError, engine, get_llm
    engine.server.last_error = ("", 0.0)
    try:
        c = get_llm(settings, "notes")
        c.backend.warm_up(c.model, c.num_ctx)
        return c.backend.status()[1]
    except LLMError as e:
        return str(e)


# ---------------------------------------------------------------------------------------------- chmura
# Ikony dostawców. Znaków firmowych nie rysujemy ani nie dołączamy – oficjalne pliki wgrywa autor (icons/providers/
# README.md). Bez pliku: neutralny kafelek z pierwszą literą nazwy.
ICONS_DIR = Path(__file__).with_name("icons")


def provider_icon_file(pid: str, dark: bool) -> Optional[Path]:
    """Plik ikony na ciemne (dark) albo jasne tło; None = nie ma. Dla ChatGPT działają też starsze nazwy
    icons/chatgpt.svg i icons/chatgpt-white.svg."""
    d = ICONS_DIR / "providers"
    old = {"": ICONS_DIR / "chatgpt.svg", "-dark": ICONS_DIR / "chatgpt-white.svg"} if pid == "chatgpt" else {}
    for suffix in ("-dark", "") if dark else ("",):
        for f in (d / f"{pid}{suffix}.svg", d / f"{pid}{suffix}.png", old.get(suffix)):
            if f is not None and f.is_file():
                return f
    return None


def _load_icon(f: Path, px: int) -> Optional[QImage]:
    """Obraz wpisany w kwadrat px × px (z zachowaniem proporcji); None, gdy pliku nie da się odczytać."""
    out = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
    out.fill(Qt.GlobalColor.transparent)
    svg = QSvgRenderer(str(f)) if f.suffix == ".svg" else None
    img = QImage() if svg else QImage(str(f))
    size = svg.defaultSize() if svg else img.size()
    if (svg and not svg.isValid()) or size.isEmpty():
        log.warning("ikona dostawcy: nie da się odczytać %s", f.name)
        return None
    s = size.scaled(px, px, Qt.AspectRatioMode.KeepAspectRatio)
    r = QRectF((px - s.width()) / 2, (px - s.height()) / 2, s.width(), s.height())
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    if svg:
        svg.render(p, r)
    else:
        p.drawImage(r.topLeft(), img.scaled(s, Qt.AspectRatioMode.IgnoreAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
    p.end()
    return out


def _too_dark(img: QImage) -> bool:
    """Czy znak jest (prawie) czarny – na ciemnym tle nie byłoby go widać."""
    small = img.scaled(16, 16, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    px = [small.pixelColor(x, y) for x in range(16) for y in range(16)]
    alpha = sum(c.alphaF() for c in px)
    return alpha > 0 and sum(c.lightnessF() * c.alphaF() for c in px) / alpha < 0.25


def provider_icon(pid: str, size: int, dark: bool, dpr: float = 2.0) -> QPixmap:
    """Ikona dostawcy: z pliku, a gdy go nie ma (albo jest uszkodzony) – kafelek z literą w kolorach motywu.
    Czarny znak bez wersji „-dark” dostaje na ciemnym tle jasną podkładkę (samego znaku nie zmieniamy)."""
    t, f = T(), provider_icon_file(pid, dark)
    letter = provider_title(pid)[:1].upper()
    key = ("provider", pid, str(f or ""), letter, size, dark, dpr, t.surface2, t.text2)
    pm = TH._pixmap_cache.get(key)
    if pm is not None:
        return pm
    px = max(1, round(size * dpr))
    img = _load_icon(f, px) if f else None
    out = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    edge = max(1.0, dpr)
    box = QRectF(0, 0, px, px).adjusted(edge / 2, edge / 2, -edge / 2, -edge / 2)
    if img is None:
        p.setPen(QPen(qcolor(t.line2), edge))
        p.setBrush(qcolor(t.surface2))
        p.drawRoundedRect(box, px * 0.24, px * 0.24)
        font = QFont(TH.UI_FAMILY)
        font.setPixelSize(max(1, round(px * 0.5)))
        font.setWeight(QFont.Weight.DemiBold)
        p.setFont(font)
        p.setPen(qcolor(t.text2))
        # wyśrodkowany kształt litery, a nie jej wiersz (ten ma zapas na ogonki i litera siedziałaby za wysoko)
        g = QFontMetrics(font).tightBoundingRect(letter)
        p.drawText(QPointF((px - g.width()) / 2 - g.x(), (px - g.height()) / 2 - g.y()), letter)
    elif dark and _too_dark(img):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(qcolor("#FFFFFF"))
        p.drawRoundedRect(QRectF(0, 0, px, px), px * 0.24, px * 0.24)
        m = px * 0.14
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.drawImage(QRectF(m, m, px - 2 * m, px - 2 * m), img)
    else:
        p.drawImage(0, 0, img)
    p.end()
    pm = QPixmap.fromImage(out)
    pm.setDevicePixelRatio(dpr)
    TH._pixmap_cache[key] = pm
    return pm


class _ProviderRow(QWidget):
    """Wiersz dostawcy: kółko wyboru, ikona, nazwa, opis, cena. Zwinięta lista = nagłówek wybranego dostawcy."""
    clicked = Signal(str)
    ICON, ICON_X, ICON_Y = 28, 44, 10            # ciasno, bo w oknie 720 px opisy mają się zmieścić bez łamania
    TEXT_X = ICON_X + ICON + 8

    def __init__(self, info):
        super().__init__()
        self.info, self.on = info, False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(info.name)
        v = QVBoxLayout(self)
        v.setContentsMargins(self.TEXT_X, 8, 16, 8)
        v.setSpacing(1)
        self.setMinimumHeight(self.ICON + 2 * self.ICON_Y)
        v.addWidget(label(info.name, "headline"))
        self.details = [label(info.description, "footnote", wrap=True), label(info.price, "caption", wrap=True)]
        for x in self.details:
            v.addWidget(x)

    def set_on(self, on: bool):
        self.on = on
        self.update()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.info.id)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.clicked.emit(self.info.id)
        else:
            super().keyPressEvent(e)

    def paintEvent(self, _e):
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.hasFocus():
            p.setPen(QPen(qcolor(t.accent, 120), 1, Qt.PenStyle.DashLine))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(4, 3, -4, -3), 6, 6)
        p.drawPixmap(self.ICON_X, self.ICON_Y, provider_icon(self.info.id, self.ICON, t.dark, self.devicePixelRatioF()))
        c = QRectF(17, self.ICON_Y + (self.ICON - 17) / 2, 17, 17)
        p.setPen(QPen(qcolor(t.accent if self.on else t.line2), 1.6))
        p.setBrush(qcolor(t.accent if self.on else t.surface))
        p.drawEllipse(c)
        if self.on:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(t.on_accent))
            p.drawEllipse(c.adjusted(5, 5, -5, -5))
        p.end()


def style_chatgpt_button(b: QPushButton) -> None:
    """Przycisk w kolorach dostawcy, nie motywu: czarny na jasnym tle, biały na ciemnym (czarny zlewał się z kartą).
    Logo tylko z pliku (provider_icon_file) – kafelka z literą tu nie ma, bo udawałby logo."""
    def paint():
        import shiboken6
        if not shiboken6.isValid(b):
            return
        dark = T().dark
        bg, fg, hover, edge = ("#FFFFFF", "#0D0D0D", "#E8E8E8", "#FFFFFF") if dark else \
            ("#000000", "#FFFFFF", "#262626", "#000000")
        b.setStyleSheet(f"QPushButton {{ background: {bg}; color: {fg}; border: 1px solid {edge}; }} "
                        f"QPushButton:hover {{ background: {hover}; }} "
                        f"QPushButton:focus {{ border: 2px solid {T().accent}; }}")
        if provider_icon_file("chatgpt", not dark):         # tło przycisku jest odwrotne niż motyw
            b.setIcon(QIcon(provider_icon("chatgpt", 18, not dark)))
            b.setIconSize(QSize(18, 18))
    paint()
    TH.theme().changed.connect(paint)
    b.destroyed.connect(lambda *_a: _disconnect(paint))


def _disconnect(fn) -> None:
    try:
        TH.theme().changed.disconnect(fn)
    except (RuntimeError, TypeError):
        pass


class CloudPanel(QWidget):
    """Dostawca AI w chmurze i konto. Wybór innego dostawcy to na razie podgląd: w ustawieniach zapisuje się dopiero po
    zgodzie i zalogowaniu (commit), więc działająca konfiguracja nie psuje się od samego przeglądania listy."""
    changed = Signal()                  # zmiana konta, dostawcy albo opcji
    ready = Signal()                    # zgoda i konto gotowe – można włączyć chmurę

    def __init__(self, settings, busy: Callable[[], str] = lambda: "", setup: bool = False):
        super().__init__()
        from ..ai import cloud
        self.cloud = cloud
        self.s, self.busy, self.setup = settings, busy, setup
        self.infos = {i.id: i for i in cloud.providers()}
        self.sel = settings.cloud_provider if settings.cloud_provider in self.infos else next(iter(self.infos))
        self.phase = ""                 # "" / "wait" (logowanie w przeglądarce) / "work" (krótka praca w tle)
        self.message: tuple[str, str] = ("", "")       # (rodzaj: error/info, tekst) pod kontem
        self.login_url = ""
        self._agreed: dict[str, str] = {}              # zgody udzielone przed zapisaniem dostawcy
        self._n = 0                                    # numer próby logowania – wynik starszych pomijamy
        self._live = [threading.Event()]               # przerywa bieżące logowanie (także po usunięciu panelu)
        self._thread: Optional[threading.Thread] = None
        self._editing = False
        self._open_list = not self.connected()

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14 if setup else 18)
        self.g_prov = GroupSection("" if setup else tr("Dostawca AI"))       # w instalatorze mówi o tym tytuł strony
        self.rows: dict[str, _ProviderRow] = {}
        for i in self.infos.values():
            r = _ProviderRow(i)
            r.clicked.connect(self.select)
            self.g_prov.add(r)
            self.rows[i.id] = r
        self.btn_more = QPushButton(tr("Zmień dostawcę"))
        self.btn_more.setObjectName("plain")
        self.btn_more.clicked.connect(self._expand)
        self.more_box = hbox(self.btn_more, "stretch", margins=(_ProviderRow.ICON_X - 8, 0, 0, 8))
        self.g_prov.inner.addWidget(self.more_box)
        v.addWidget(self.g_prov)

        self.acc: Optional[QWidget] = None        # logowanie / klucz / konto – od razu pod wybranym dostawcą

        self.g_opt = GroupSection(tr("Opcje"))
        self.models: dict[str, QComboBox] = {}
        for field, title, sub in (("cloud_model", tr("Model dokładny"), tr("Notatki, pytania, egzaminy i opisy slajdów.")),
                                  ("cloud_model_fast", tr("Model szybki"), tr("Notatki na żywo i szybkie egzaminy."))):
            c = editable_combo(min_width=270)          # długie listy (OpenRouter) – wpisz fragment nazwy
            c.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
            comp = QCompleter(c.model(), c)
            comp.setFilterMode(Qt.MatchFlag.MatchContains)
            comp.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            comp.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            c.setCompleter(comp)
            c.activated.connect(lambda _i, f=field: self._model_picked(f))
            c.lineEdit().editingFinished.connect(lambda f=field: self._model_picked(f))
            self.models[field] = c
            if not setup:                     # instalator bierze zalecane modele
                self.g_opt.add_row(title, c, sub)
        self.images = ToggleSwitch(bool(settings.cloud_send_images))
        self.images.toggled.connect(self._images)
        self.g_opt.add_row(tr("Wysyłaj obrazy slajdów"), self.images,
                           tr("Dzięki temu notatki opisują schematy, wykresy i wzory. Wyłączone – wysyłany jest tylko tekst."))
        self.btn_test = QPushButton(tr("Sprawdź połączenie"))
        self.btn_test.clicked.connect(self.test)
        self.test_dot = StatusDot("gray")
        self.test_text = label("", "footnote", wrap=True)
        tw = QWidget()
        tl = QHBoxLayout(tw)
        tl.setContentsMargins(16, 10, 16, 10)
        tl.setSpacing(10)
        tl.addWidget(self.test_dot)
        tl.addWidget(self.test_text, 1)
        tl.addWidget(self.btn_test)
        self.test_row = tw
        self.g_opt.add(tw)
        v.addWidget(self.g_opt)
        self._set_test("gray", "")
        self._fill_models([], {})
        self.render()
        self.destroyed.connect(lambda *_a, live=self._live: live[0].set())
        if self.connected():
            self._after_connect(refresh_only=True)

    # ------------------------------------------------------------------ stan
    def draft(self):
        """Ustawienia z oglądanym dostawcą (kopia, gdy to jeszcze nie jest zapisany wybór)."""
        if self.sel == self.s.cloud_provider:
            return self.s
        d = copy.copy(self.s)
        d.cloud_provider, d.cloud_model, d.cloud_model_fast = self.sel, "", ""
        return d

    def connected(self) -> bool:
        """Jest logowanie, klucz albo adres (bez sieci)."""
        try:
            if self.sel == "custom":
                return not self.cloud.make_cloud_backend(self.draft()).credentials_problem()
            return self.cloud.account(self.sel) is not None
        except Exception:  # noqa: BLE001 – np. zablokowany magazyn haseł
            log.warning("konto w chmurze: nie udało się odczytać")
            return False

    def plan_ok(self) -> bool:
        a = self.cloud.account(self.sel) if self.sel == "chatgpt" else None
        return a is None or a.plan_ok

    def is_ready(self) -> bool:
        """Oglądany dostawca jest zapisany, ma zgodę i konto."""
        return self.sel == self.s.cloud_provider and bool(self.s.cloud_consent) and self.connected() and self.plan_ok()

    # ------------------------------------------------------------------ wybór dostawcy
    def _expand(self):
        self._open_list = True
        self.render()

    def select(self, pid: str):
        if pid == self.sel:
            return
        self.cancel_login()
        self.sel, self.message, self._editing, self.phase = pid, ("", ""), False, ""
        if not self.s.cloud_consent:            # nic jeszcze nie działa – wybór można od razu zapamiętać
            self._save_provider()
        self._set_test("gray", "")
        self._fill_models([], {})
        self.render()
        if self.connected():
            self._after_connect(refresh_only=True)
        self.changed.emit()

    def _save_provider(self):
        if self.s.cloud_provider != self.sel:   # modele i zgoda dotyczą konkretnej firmy
            self.s.cloud_provider = self.sel
            self.s.cloud_model = self.s.cloud_model_fast = self.s.cloud_consent = ""
        self.s.save()
        self._reset()

    @staticmethod
    def _reset():
        from ..ai import reset_cache
        reset_cache()

    # ------------------------------------------------------------------ zgoda i zapis
    def _consent(self) -> bool:
        """Zgoda na wysyłanie do tej firmy; pyta raz. False = „Anuluj”."""
        if self.sel in self._agreed or (self.s.cloud_consent and self.s.cloud_provider == self.sel):
            return True
        when = ConsentDialog.ask(self.sel, self.s.cloud_base_url, bool(self.s.cloud_send_images), self.window())
        if when:
            self._agreed[self.sel] = when
        return bool(when)

    def commit(self) -> bool:
        """Zgoda + konto → zapisz dostawcę. False, gdy użytkownik się wycofał albo trwa nagrywanie."""
        if not self.connected() or not self.plan_ok() or not self._consent():
            self.render()
            return False
        if self.s.cloud_provider != self.sel and self.s.cloud_consent and self.busy():
            QMessageBox.information(self, tr("AI w chmurze"), self.busy())
            return False
        self._save_provider()
        self.s.cloud_consent = self._agreed.pop(self.sel, "") or self.s.cloud_consent
        self.s.save()
        self._reset()
        self._open_list = False
        self.render()
        self.changed.emit()
        self.ready.emit()
        return True

    # ------------------------------------------------------------------ logowanie
    def cancel_login(self):
        self._live[0].set()
        self._n += 1
        if self.phase:
            self.phase = ""
            self.render()

    def login(self, new_account: bool = False, reconsent: bool = False):
        if self.phase or not self._consent():
            return
        self._n += 1
        n, pid, prev, cloud = self._n, self.sel, self._thread, self.cloud
        self._live[0] = cancel = threading.Event()
        self.phase, self.login_url, self.message = "wait", "", ("", "")
        kw = {k: True for k, on in (("new_account", new_account), ("reconsent", reconsent)) if on and pid == "chatgpt"}

        def work():
            from ..ai import Cancelled, oauth
            if prev is not None:
                prev.join(40)              # anulowana próba mogła jeszcze czekać na sieć
            if cancel.is_set():
                raise Cancelled()
            # przeglądarkę otwiera wątek interfejsu, po numerze próby – anulowane logowanie niczego już nie otworzy
            oauth.set_browser_opener(lambda _url: True)
            return cloud.login(pid, None, cancel, lambda url: _bridge.done.emit(self._on_url, (n, url)), **kw)
        self._thread = in_thread(self, work, lambda a: self._logged(n, a), lambda e: self._login_failed(n, e))
        self.render()

    def _on_url(self, arg: tuple[int, str]):
        import shiboken6
        n, url = arg
        if not shiboken6.isValid(self) or n != self._n or self.phase != "wait":
            return
        self.login_url = url
        self.reopen()

    def reopen(self):
        if self.login_url and not open_url(self.login_url):
            self.message = ("error", tr("Nie udało się otworzyć przeglądarki. Skopiuj adres i otwórz go samodzielnie."))
        self.render()

    def _logged(self, n: int, account):
        if n != self._n:
            return
        self.phase = ""
        self.message = ("", "")
        if self.sel == "chatgpt" and account.plan_ok:
            ChatGPTNotice.show_once(self.s, self.window())
        if self.commit():
            self._after_connect()

    def _login_failed(self, n: int, e: Exception):
        from ..ai import Cancelled, LLMError
        if n != self._n:
            return
        self.phase = ""
        if not isinstance(e, Cancelled):
            if not isinstance(e, LLMError):
                log.error("logowanie: %s", type(e).__name__)       # bez treści – może zawierać adres z kodem
            self.message = ("error", str(e) if isinstance(e, LLMError) else tr("Nie udało się zalogować. Spróbuj ponownie."))
        self.render()

    def paste(self, text: str) -> bool:
        ok = self.cloud.submit_code(text)
        self.message = ("info", tr("Kończę logowanie…")) if ok else \
            ("error", tr("To nie jest adres z tego logowania. Skopiuj cały adres z paska przeglądarki."))
        self.render()
        return ok

    def logout(self):
        why = self.busy() if self.is_ready() else ""
        if why:
            QMessageBox.information(self, tr("AI w chmurze"), why)
            return
        pid, cloud = self.sel, self.cloud
        self.phase = "work"
        self.render()

        def done(ok: bool):
            self.phase = ""
            if pid == self.sel:
                self._open_list = True
                self.message = ("", "") if ok else ("info", tr(
                    "Wylogowano na tym komputerze. Żeby całkiem odłączyć aplikację, usuń ją też na stronie {name}.",
                    name=self.infos[pid].name))
                self._set_test("gray", "")
                self._fill_models([], {})
            self.render()
            self.changed.emit()

        def failed(e):
            self.phase, self.message = "", ("error", str(e))
            self.render()
        in_thread(self, lambda: cloud.logout(pid), done, failed)

    # ------------------------------------------------------------------ klucz
    def save_key(self, key: str, address: str = "") -> bool:
        from ..ai import LLMError
        if self.sel == "custom":
            address = address.strip().rstrip("/")
            if not re.match(r"https?://[^/\s]+", address):
                self.message = ("error", tr("Adres musi zaczynać się od https:// albo http://."))
                self.render()
                return False
        elif not key.strip():
            self.message = ("error", tr("Wklej klucz API."))
            self.render()
            return False
        if self.is_ready() and self.busy():
            QMessageBox.information(self, tr("AI w chmurze"), self.busy())
            return False
        old = self.s.cloud_base_url
        if self.sel == "custom" and not self._confirm_http(address):
            return False
        if self.sel == "custom":
            if address != old and self.s.cloud_provider == "custom":
                self.s.cloud_consent = ""             # inny serwer = inny odbiorca danych
                self._agreed.pop("custom", None)
            self.s.cloud_base_url = address
        if not self._consent():
            return False
        try:
            if key.strip() or self.sel != "custom":
                self.cloud.set_api_key(self.sel, key)
        except LLMError as e:
            self.message = ("error", str(e))
            self.render()
            return False
        self._editing, self.message = False, ("", "")
        if self.commit():
            self._after_connect()
            self.test()
        return True

    def _confirm_http(self, address: str) -> bool:
        """Adres http:// spoza sieci lokalnej: zapis dopiero po wyraźnym potwierdzeniu. Potwierdzenie dotyczy tylko tego
        adresu (Settings.cloud_http_ok) – bez niego backend niczego tam nie wyśle."""
        from ..ai.cloud_openai import insecure_address
        if not insecure_address(address):
            self.s.cloud_http_ok = ""
            return True
        if self.s.cloud_http_ok == address:
            return True
        box = QMessageBox(QMessageBox.Icon.Warning, tr("Połączenie nieszyfrowane"),
                          tr("Połączenie nieszyfrowane – klucz i tekst mogą zostać podejrzane.") + "\n\n" + address,
                          QMessageBox.StandardButton.NoButton, self)
        box.setInformativeText(tr("Każdy po drodze (np. w tej samej sieci Wi-Fi) może odczytać wysyłane notatki i klucz. "
                                  "Jeśli serwer to obsługuje, użyj adresu https://."))
        go = box.addButton(tr("Zapisz mimo to"), QMessageBox.ButtonRole.DestructiveRole)
        no = box.addButton(tr("Anuluj"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(no)
        box.setEscapeButton(no)
        box.exec()
        if box.clickedButton() is not go:
            return False
        self.s.cloud_http_ok = address
        return True

    @staticmethod
    def _http_warning() -> QWidget:
        return label(tr("Połączenie nieszyfrowane – klucz i tekst mogą zostać podejrzane."), "errorText", wrap=True)

    def edit_key(self, on: bool = True):
        self._editing, self.message = on, ("", "")
        self.render()

    # ------------------------------------------------------------------ modele, obrazy, test
    def _after_connect(self, refresh_only: bool = False):
        """W tle: lista modeli i (OpenRouter) stan środków."""
        pid, d, cloud = self.sel, self.draft(), self.cloud

        def work():
            b = cloud.make_cloud_backend(d)
            models = b.list_models()
            cloud.account(pid, refresh=True)
            return models, {"cloud_model": b.default_model("main", d), "cloud_model_fast": b.default_model("fast", d)}

        def done(res):
            if pid == self.sel:
                self._fill_models(*res)
                if not self.phase and not self._editing:       # nie kasuj tego, co użytkownik właśnie wpisuje
                    self.render()
        in_thread(self, work, done, lambda e: log.info("lista modeli: %s", type(e).__name__))

    def _fill_models(self, models: list[str], defaults: dict):
        d = self.draft()
        for field, c in self.models.items():
            c.blockSignals(True)
            c.clear()
            rec = defaults.get(field, "")
            c.addItem(tr("Zalecany: {name}", name=rec) if rec else tr("Zalecany"), "")
            for m in models:
                c.addItem(m, m)
            cur = getattr(d, field, "") or ""
            if cur and c.findData(cur) < 0:
                c.addItem(cur, cur)
            c.setCurrentIndex(max(0, c.findData(cur)))
            c.lineEdit().setCursorPosition(0)
            c.blockSignals(False)

    def _model_picked(self, field: str):
        c = self.models[field]
        text = c.currentText().strip()
        i = c.findText(text)
        val = (c.itemData(i) or "") if i >= 0 else text
        if self.sel != self.s.cloud_provider or val == getattr(self.s, field):
            return
        setattr(self.s, field, val)
        self.s.save()
        self._set_test("gray", "")
        self.changed.emit()

    def _images(self, on: bool):
        self.s.cloud_send_images = on
        self.s.save()
        self.changed.emit()

    def _set_test(self, kind: str, text: str):
        self.test_dot.set(kind)
        self.test_text.setText(text or tr("Wysyła jedno krótkie zapytanie „OK”, bez Twoich danych."))

    def test(self):
        d, pid, cloud = self.draft(), self.sel, self.cloud
        self.btn_test.setEnabled(False)
        self._set_test("orange", tr("Sprawdzam…"))

        def done(res):
            self.btn_test.setEnabled(True)
            if pid == self.sel:
                self._set_test("green" if res[0] else "red", res[1])
        in_thread(self, lambda: cloud.test_connection(d), done, lambda e: done((False, str(e))))

    # ------------------------------------------------------------------ rysowanie
    def render(self):
        on = self.connected()
        # małe okno instalatora: w trakcie logowania i po nim liczy się tylko wybrana firma
        short = self.setup and (bool(self.phase) or (on and not self._open_list and not self._editing))
        listed = (self._open_list or not on) and not short
        for pid, r in self.rows.items():
            r.set_on(pid == self.sel)
            show_if(r, listed or pid == self.sel)
            for x in r.details:
                show_if(x, not short)
        show_if(self.more_box, not listed and not self.phase)
        show_if(self.g_opt, on and self.plan_ok())
        # instalator: logowanie właśnie potwierdziło połączenie; przy kluczu wynik próby jest potrzebny
        show_if(self.test_row, not self.setup or self.infos[self.sel].method != "login")
        if self.acc is not None:
            self.g_prov.inner.removeWidget(self.acc)
            self.acc.hide()
            self.acc.deleteLater()
        self.acc = w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(_ProviderRow.ICON_X, 2, 16, 14)
        v.setSpacing(10)
        info = self.infos[self.sel]
        if self.phase == "wait":
            self._waiting(v)
        elif self.phase == "work":
            v.addWidget(label(tr("Chwileczkę…"), "secondary"))
        elif info.method == "login":
            (self._account if on else self._login_form)(v, info)
        elif on and not self._editing:
            self._account(v, info)
        else:
            self._key_form(v, info, on)
        kind, text = self.message
        if text:
            v.addWidget(label(text, "errorText" if kind == "error" else "footnote", wrap=True))
        self.g_prov.inner.insertWidget(self.g_prov.inner.indexOf(self.rows[self.sel]) + 1, w)

    @staticmethod
    def _button(text: str, fn: Callable, obj: str = "") -> QPushButton:
        b = QPushButton(text)
        if obj:
            b.setObjectName(obj)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.clicked.connect(lambda _c=False: fn())
        return b

    def _login_form(self, v: QVBoxLayout, info):
        chatgpt = info.id == "chatgpt"
        # napis wymagany przez wytyczne OpenAI – bez tłumaczenia
        self.btn_login = b = self._button("Continue with ChatGPT" if chatgpt else info.button, self.login, "primary")
        if chatgpt:
            style_chatgpt_button(b)
        hint = tr("Zaloguj się kontem ChatGPT. Strona logowania otworzy się w przeglądarce.") if chatgpt else \
            tr("Strona logowania otworzy się w przeglądarce.")
        if browser_name_note(info.id):         # krótko – trzeci wiersz zabrałby miejsce liście w małym oknie instalatora
            hint = tr("Strona logowania otworzy się w przeglądarce. Zobaczysz tam nazwę {name}.", name=self.cloud.APP_TITLE)
        box = AdaptiveBox(threshold=430, spacing=14, vspacing=8)
        box.add(b, 0, align_v=Qt.AlignmentFlag.AlignLeft)
        box.add(label(hint, "footnote", wrap=True), 1)
        v.addWidget(box)
        if chatgpt and self.message[0] == "error":
            v.addWidget(self._button(tr("Użyj innego konta"), lambda: self.login(new_account=True), "plain"), 0,
                        Qt.AlignmentFlag.AlignLeft)

    def _waiting(self, v: QVBoxLayout):
        v.addWidget(label(tr("Otwieram przeglądarkę… dokończ logowanie w przeglądarce."), "headline", wrap=True))
        if note := browser_name_note(self.sel):
            v.addWidget(label(note, "footnote", wrap=True))
        bar = QProgressBar()
        bar.setTextVisible(False)
        bar.setRange(0, 0)
        v.addWidget(bar)
        again = self._button(tr("Otwórz ponownie"), self.reopen)
        copy_ = self._button(tr("Skopiuj adres"), lambda: QGuiApplication.clipboard().setText(self.login_url))
        for b in (again, copy_):
            b.setEnabled(bool(self.login_url))
        v.addWidget(hbox(again, copy_, "stretch", self._button(tr("Anuluj"), self.cancel_login, "plain")))
        v.addWidget(label(tr("Po zalogowaniu strona się nie otwiera? Skopiuj jej adres z paska przeglądarki i wklej tutaj:"),
                          "footnote", wrap=True))
        self.paste_field = f = QLineEdit()
        f.setPlaceholderText(tr("Wklej adres z przeglądarki"))
        f.returnPressed.connect(lambda: self.paste(f.text()))
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(f, 1)
        row.addWidget(self._button(tr("Dalej"), lambda: self.paste(f.text())))
        v.addLayout(row)

    def _account(self, v: QVBoxLayout, info):
        a = self.cloud.account(self.sel)
        login = info.method == "login"
        if self.sel == "custom":
            name, sub = self.s.cloud_base_url, tr("Klucz: ••••") if a else tr("Bez klucza")
        elif login:
            name = (a.name or a.email or info.name) if a else info.name
            sub = a.email if a and a.email and a.email != name else ""
        else:
            name, sub = tr("Klucz: ••••"), tr("Zapisany w magazynie haseł systemu.")
        texts = QVBoxLayout()
        texts.setSpacing(1)
        texts.addWidget(label(name, "headline", wrap=True))
        if sub:
            texts.addWidget(label(sub, "footnote", wrap=True))
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addLayout(texts, 1)
        if not login:
            row.addWidget(self._button(tr("Zmień"), self.edit_key))
        row.addWidget(self._button(tr("Wyloguj") if login else tr("Usuń"), self.logout if self.sel != "custom" or a
                                   else self._forget_custom))
        v.addLayout(row)
        if self.sel == "custom" and self.s.cloud_http_ok:
            v.addWidget(self._http_warning())
        if self.sel == "chatgpt":
            if not self.plan_ok():
                v.addWidget(label(tr("Zalogowano, ale nie pozwolono na użycie planu."), "errorText", wrap=True))
                v.addWidget(hbox(self._button(tr("Pozwól na użycie planu"), lambda: self.login(reconsent=True), "primary"),
                                 self._button(tr("Użyj innego konta"), lambda: self.login(new_account=True), "plain"),
                                 "stretch"))
                return
            v.addWidget(hbox(label("Using ChatGPT plan", "footnote"),
                             self._button("Manage usage", lambda: open_url(a.manage_url), "plain"), "stretch"))
        elif a and a.manage_url:
            note = label(a.note if login else "", "footnote", wrap=True)
            v.addWidget(hbox(note, self._button(tr("Zużycie i opłaty"), lambda: open_url(a.manage_url), "plain"), "stretch"))
        if not self.is_ready():           # konto jest (np. z wcześniejszego logowania), ale nie jest używane
            v.addWidget(hbox(self._button(tr("Używaj: {name}", name=info.name), self.commit, "primary"), "stretch"))

    def _forget_custom(self):
        self.s.cloud_base_url = ""
        self.s.save()
        self._reset()
        self._open_list = True
        self.render()
        self.changed.emit()

    def _key_form(self, v: QVBoxLayout, info, on: bool):
        self.addr_field = QLineEdit(self.s.cloud_base_url)
        self.addr_field.setPlaceholderText("https://…/v1")
        if self.sel == "custom":
            v.addWidget(label(tr("Adres serwera"), "headline"))
            v.addWidget(self.addr_field)
            from ..ai.cloud_openai import insecure_address
            self.http_warn = warn = self._http_warning()
            v.addWidget(warn)
            show_if(warn, insecure_address(self.addr_field.text()))
            self.addr_field.textChanged.connect(lambda t: show_if(warn, insecure_address(t)))
            v.addWidget(label(tr("Klucz API (jeśli serwer go wymaga)"), "headline"))
        self.key_field = f = QLineEdit()
        f.setEchoMode(QLineEdit.EchoMode.Password)
        f.setPlaceholderText(tr("Wklej klucz API"))
        eye = QPushButton(tr("Pokaż"))
        eye.setCheckable(True)

        def show(x: bool):
            f.setEchoMode(QLineEdit.EchoMode.Normal if x else QLineEdit.EchoMode.Password)
            eye.setText(tr("Ukryj") if x else tr("Pokaż"))
        eye.toggled.connect(show)
        self.btn_save = save = self._button(tr("Zapisz"), lambda: self.save_key(f.text(), self.addr_field.text()), "primary")
        f.returnPressed.connect(save.click)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(f, 1)
        row.addWidget(eye)
        row.addWidget(save)
        if on:
            row.addWidget(self._button(tr("Anuluj"), lambda: self.edit_key(False), "plain"))
        v.addLayout(row)
        if info.key_url:
            link = self._button(tr("Skąd wziąć klucz?"), lambda: open_url(info.key_url), "plain")
            set_icon(link, "open", "accent", 14)
            v.addWidget(link, 0, Qt.AlignmentFlag.AlignLeft)
        v.addWidget(label(tr("Opłaty za użycie nalicza dostawca, nie ta aplikacja. Klucz trafia tylko do magazynu haseł "
                             "systemu."), "footnote", wrap=True))
