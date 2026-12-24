"""Ekran przygotowania aplikacji: otwarty notes na spirali.

Lewa strona – lista kroków (odhaczane na bieżąco), prawa – duży procent i opis tego, co się teraz dzieje.
Co kilka sekund przewraca się kartka. Na koniec notes się zamyka i otwiera się okno aplikacji."""
from __future__ import annotations

import math
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton, QScrollArea,
                               QToolButton, QVBoxLayout, QWidget)

from ..config import APP_NAME
from ..ui.controls import label, later
from ..ui.theme import DISPLAY_FAMILY, T, UI_FAMILY, icon_pixmap, logo_pixmap, mix, qcolor
from ..i18n import tr

FLIP_EVERY = 4.2      # s między przewróceniami kartki
FLIP_TIME = 1.15
CLOSE_TIME = 1.25


def _ease(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


class NotebookView(QWidget):
    """Rysuje notes (bez widżetów w środku – tylko QPainter, płynnie w 60 kl./s)."""
    closed = Signal()

    def __init__(self):
        super().__init__()
        self.percent = 0.0
        self.shown_percent = 0.0
        self.detail = ""
        self.steps: list[list] = []          # [tytuł, stan]
        self.error = ""
        self.heading = tr("Przygotowanie")   # nagłówek na lewej stronie
        self.reverse = False                 # kartki przewracają się w drugą stronę (odinstalowywanie)
        self.phase = "working"               # working / closing / closed
        self.t0 = time.monotonic()
        self.close_t0 = 0.0
        self.setMinimumSize(420, 260)
        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

    # ------------------------------------------------------------------
    def start_closing(self):
        if self.phase == "working":
            self.phase = "closing"
            self.close_t0 = time.monotonic()

    def _tick(self):
        self.shown_percent += (self.percent - self.shown_percent) * 0.12
        if self.phase == "closing" and time.monotonic() - self.close_t0 > CLOSE_TIME:
            self.phase = "closed"
            QTimer.singleShot(1100, self.closed.emit)       # przesunięcie na środek + chwila z okładką
        self.update()

    # ------------------------------------------------------------------ geometria
    def _book(self) -> QRectF:
        W, H = self.width(), self.height()
        bw = min(W * 0.94, H * 1.62)
        bh = bw / 1.62
        return QRectF((W - bw) / 2, (H - bh) / 2, bw, bh)

    # ------------------------------------------------------------------ rysowanie
    def paintEvent(self, _e):
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        book = self._book()
        cover = QColor("#2F6B55" if not t.dark else "#357A60")
        paper = QColor(t.surface if t.dark else "#FFFEF8")
        spine = book.center().x()
        m = book.width() * 0.018
        left = QRectF(book.left() + m, book.top() + m, spine - book.left() - m - 4, book.height() - 2 * m)
        right = QRectF(spine + 4, book.top() + m, book.right() - m - spine - 4, book.height() - 2 * m)

        if self.phase == "closed":
            self._closed(p, book, cover)
            p.end()
            return

        # cień i okładka
        close_f = _ease((time.monotonic() - self.close_t0) / CLOSE_TIME) if self.phase == "closing" else 0.0
        self._shadow(p, book if close_f < 0.5 else QRectF(book.left(), book.top(), spine - book.left() + 6,
                                                         book.height()), 14)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(cover)
        if close_f < 0.5:
            p.drawRoundedRect(book, 14, 14)
        else:          # prawa połowa okładki już przerzucona
            p.drawRoundedRect(QRectF(book.left(), book.top(), spine - book.left() + 6, book.height()), 14, 14)
        # kartki pod spodem (grubość bloku)
        for k in (3, 2, 1):
            c = QColor(paper).darker(100 + k * 5)
            p.setBrush(c)
            p.drawRoundedRect(left.adjusted(-k, k * 1.2, 0, k * 1.2), 6, 6)
            if close_f < 0.5:
                p.drawRoundedRect(right.adjusted(0, k * 1.2, k, k * 1.2), 6, 6)
        self._page(p, left, paper, t, side="left")
        if close_f < 0.5:
            self._page(p, right, paper, t, side="right")
            self._right_content(p, right, t)
        self._left_content(p, left, t)

        # przewracana kartka / zamykanie
        if self.phase == "closing":
            self._flip(p, spine, right, close_f, paper, cover, t, closing=True)
        else:
            cyc = (time.monotonic() - self.t0) % FLIP_EVERY
            if cyc < FLIP_TIME and not self.error and self.shown_percent < 0.995:
                if self.reverse:     # lewa kartka na prawą stronę – lustrzane odbicie względem grzbietu
                    p.save()
                    p.translate(2 * spine, 0)
                    p.scale(-1, 1)
                    self._flip(p, spine, QRectF(2 * spine - left.right(), left.top(), left.width(), left.height()),
                               _ease(cyc / FLIP_TIME), paper, cover, t)
                    p.restore()
                else:
                    self._flip(p, spine, right, _ease(cyc / FLIP_TIME), paper, cover, t)
        self._rings(p, spine, book, m)
        p.end()

    def _shadow(self, p, r: QRectF, rad: float):
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        for i, (g, a) in enumerate(((2, 26), (6, 14), (12, 7), (20, 3))):
            p.setBrush(QColor(0, 0, 0, a * (2 if T().dark else 1)))
            p.drawRoundedRect(r.adjusted(-g, -g + g * 0.6, g, g + g * 0.6), rad + g, rad + g)
        p.restore()

    def _page(self, p, r: QRectF, paper: QColor, t, side: str):
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        g = QLinearGradient(r.topLeft(), r.topRight())
        dark = QColor(paper).darker(108)
        if side == "left":
            g.setColorAt(0, paper)
            g.setColorAt(0.9, paper)
            g.setColorAt(1, dark)
        else:
            g.setColorAt(0, dark)
            g.setColorAt(0.1, paper)
            g.setColorAt(1, paper)
        p.setBrush(g)
        p.drawRoundedRect(r, 6, 6)
        # linie jak w zeszycie
        line = qcolor(t.accent if not t.dark else "#5B7FA8", 38 if not t.dark else 55)
        p.setPen(QPen(line, 1))
        step = max(18.0, r.height() / 13)
        y = r.top() + step * 2.1
        while y < r.bottom() - step * 0.5:
            p.drawLine(QPointF(r.left() + 10, y), QPointF(r.right() - 10, y))
            y += step
        if side == "left":
            p.setPen(QPen(qcolor(t.red, 90), 1.2))
            x = r.left() + r.width() * 0.13
            p.drawLine(QPointF(x, r.top() + 6), QPointF(x, r.bottom() - 6))
        p.restore()

    def _rings(self, p, spine: float, book: QRectF, m: float):
        p.save()
        n = 11
        top, bot = book.top() + m + 18, book.bottom() - m - 18
        for i in range(n):
            y = top + (bot - top) * i / (n - 1)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 0, 0, 60))
            p.drawEllipse(QPointF(spine - 11, y + 1), 3.2, 3.2)
            p.drawEllipse(QPointF(spine + 11, y + 1), 3.2, 3.2)
            pen = QPen(QColor("#8C8F94"), 3.2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(pen)
            p.drawLine(QPointF(spine - 11, y), QPointF(spine + 11, y))
            p.setPen(QPen(QColor(255, 255, 255, 150), 1.2))
            p.drawLine(QPointF(spine - 8, y - 1), QPointF(spine + 8, y - 1))
        p.restore()

    def _left_content(self, p, r: QRectF, t):
        p.save()
        step = max(18.0, r.height() / 13)
        x0 = r.left() + r.width() * 0.13 + 12
        f = QFont(DISPLAY_FAMILY)
        f.setPointSizeF(max(11.0, step * 0.62))
        f.setItalic(True)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.setPen(qcolor(t.accent))
        p.drawText(QRectF(x0, r.top() + step * 0.45, r.right() - x0 - 8, step * 1.5),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.heading)
        fi = QFont(UI_FAMILY)
        fi.setPointSizeF(max(8.5, step * 0.42))
        now = time.monotonic()
        y = r.top() + step * 2.1
        for title, st in self.steps:
            row = QRectF(x0, y + step * 0.25, r.right() - x0 - 10, step * 0.95)
            cy = row.center().y() + step * 0.12
            cx = x0 + step * 0.32
            rad = step * 0.26
            p.setPen(Qt.PenStyle.NoPen)
            fb = QFont(fi)
            if st == "done" or st == "skipped":
                p.setBrush(qcolor(t.accent))
                p.drawEllipse(QPointF(cx, cy), rad, rad)
                pm = icon_pixmap("check", t.on_accent, int(rad * 1.5), self.devicePixelRatioF())
                p.drawPixmap(int(cx - rad * 0.75), int(cy - rad * 0.75), pm)
                p.setPen(qcolor(t.text2))
            elif st == "later":      # usunie się po zamknięciu aplikacji
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(qcolor(t.accent), 1.6))
                p.drawEllipse(QPointF(cx, cy), rad * 0.92, rad * 0.92)
                pm = icon_pixmap("check", t.accent, int(rad * 1.4), self.devicePixelRatioF())
                p.drawPixmap(int(cx - rad * 0.7), int(cy - rad * 0.7), pm)
                p.setPen(qcolor(t.text2))
            elif st == "warn":
                p.setBrush(qcolor(t.orange))
                p.drawEllipse(QPointF(cx, cy), rad, rad)
                p.setPen(qcolor("#FFFFFF"))
                p.setFont(fb)
                p.drawText(QRectF(cx - rad, cy - rad, 2 * rad, 2 * rad), Qt.AlignmentFlag.AlignCenter, "!")
                p.setPen(qcolor(t.text2))
            elif st in ("active", "error"):
                pulse = 0.5 + 0.5 * math.sin(now * 5)
                c = qcolor(t.red if st == "error" else t.accent)
                c.setAlpha(int(70 + 80 * pulse))
                p.setBrush(c)
                p.drawEllipse(QPointF(cx, cy), rad * (1.0 + 0.25 * pulse), rad * (1.0 + 0.25 * pulse))
                p.setBrush(qcolor(t.red if st == "error" else t.accent))
                p.drawEllipse(QPointF(cx, cy), rad * 0.5, rad * 0.5)
                fb.setWeight(QFont.Weight.DemiBold)
                p.setPen(qcolor(t.text))
            else:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(qcolor(t.text3), 1.4))
                p.drawEllipse(QPointF(cx, cy), rad * 0.8, rad * 0.8)
                p.setPen(qcolor(t.text3))
            p.setFont(fb)
            p.drawText(QRectF(cx + rad + 8, row.top(), row.right() - cx - rad - 8, row.height() + step * 0.24),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(title, Qt.TextElideMode.ElideRight,
                                                  int(row.right() - cx - rad - 8)))
            y += step
        p.restore()

    def _right_content(self, p, r: QRectF, t):
        p.save()
        inner = r.adjusted(r.width() * 0.08, 0, -r.width() * 0.08, 0)
        if self.error:
            f = QFont(DISPLAY_FAMILY)
            f.setPointSizeF(max(14.0, r.height() * 0.07))
            f.setWeight(QFont.Weight.DemiBold)
            p.setFont(f)
            p.setPen(qcolor(t.red))
            p.drawText(QRectF(inner.left(), r.top() + r.height() * 0.1, inner.width(), r.height() * 0.16),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, tr("Coś poszło nie tak"))
            fi = QFont(UI_FAMILY)
            fi.setPointSizeF(max(8.5, r.height() * 0.031))
            p.setFont(fi)
            p.setPen(qcolor(t.text))
            p.drawText(QRectF(inner.left(), r.top() + r.height() * 0.28, inner.width(), r.height() * 0.5),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
                       self.error)
            p.restore()
            return
        pct = int(round(self.shown_percent * 100))
        f = QFont(DISPLAY_FAMILY)
        f.setPointSizeF(max(28.0, r.height() * 0.2))
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.setPen(qcolor(t.text))
        big = QRectF(inner.left(), r.top() + r.height() * 0.16, inner.width(), r.height() * 0.36)
        p.drawText(big, Qt.AlignmentFlag.AlignCenter, f"{pct}%")
        # podkreślenie jak zakreślaczem pod procentem
        fm = p.fontMetrics()
        w = fm.horizontalAdvance(f"{pct}%")
        hl = qcolor(t.highlight, 120 if not t.dark else 70)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(hl)
        p.drawRoundedRect(QRectF(big.center().x() - w / 2 - 6, big.bottom() - r.height() * 0.07, w + 12,
                                 r.height() * 0.05), 4, 4)
        fi = QFont(UI_FAMILY)
        fi.setPointSizeF(max(8.5, r.height() * 0.034))
        p.setFont(fi)
        p.setPen(qcolor(t.text2))
        p.drawText(QRectF(inner.left(), big.bottom() + r.height() * 0.05, inner.width(), r.height() * 0.3),
                   Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap, self.detail)
        p.restore()

    def _flip(self, p, spine: float, right: QRectF, f: float, paper: QColor, cover: QColor, t, closing=False):
        """Kartka (albo – przy zamykaniu – prawa połowa z okładką) obracana wokół grzbietu."""
        a = math.pi * f
        c = math.cos(a)
        pw = right.width() + (right.left() - spine) + (8 if closing else 0)
        top, bot = right.top() - (8 if closing else 0), right.bottom() + (8 if closing else 0)
        xe = spine + pw * c
        lift = math.sin(a) * pw * 0.07
        # cień rzucany na stronę pod spodem
        p.save()
        if c > 0:
            g = QLinearGradient(QPointF(xe, 0), QPointF(xe + 40, 0))
            g.setColorAt(0, QColor(0, 0, 0, int(50 * math.sin(a))))
            g.setColorAt(1, QColor(0, 0, 0, 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(g)
            p.drawRect(QRectF(xe, top, 40, bot - top))
        path = QPainterPath()
        path.moveTo(spine, top)
        path.quadTo(QPointF((spine + xe) / 2, top - lift * 0.9), QPointF(xe, top - lift))
        path.lineTo(xe, bot + lift)
        path.quadTo(QPointF((spine + xe) / 2, bot + lift * 0.9), QPointF(spine, bot))
        path.closeSubpath()
        front = c > 0
        if closing and not front:
            base = cover
        elif closing:
            base = paper
        else:
            base = paper
        g = QLinearGradient(QPointF(spine, 0), QPointF(xe, 0))
        shade = 1.0 - 0.18 * math.sin(a)
        c1 = QColor(base).darker(int(100 / max(0.6, shade)) + 6)
        c2 = QColor(base).darker(int(100 / max(0.6, shade)))
        g.setColorAt(0, c1)
        g.setColorAt(0.25, c2)
        g.setColorAt(1, QColor(base).lighter(103))
        p.setPen(QPen(QColor(0, 0, 0, 25), 1))
        p.setBrush(g)
        p.drawPath(path)
        if not (closing and not front):     # linie na kartce
            p.setClipPath(path)
            line = qcolor(t.accent if not t.dark else "#5B7FA8", 30)
            p.setPen(QPen(line, 1))
            step = max(18.0, right.height() / 13)
            y = right.top() + step * 2.1
            x0, x1 = sorted((spine, xe))
            while y < right.bottom() - step * 0.5:
                p.drawLine(QPointF(x0 + 6, y), QPointF(x1 - 6, y))
                y += step
        p.restore()

    def _closed(self, p, book: QRectF, cover: QColor):
        """Zamknięty notes na środku z tytułem na okładce."""
        k = min(1.0, (time.monotonic() - self.close_t0 - CLOSE_TIME) / 0.4)
        k = _ease(k)
        half = QRectF(book.left(), book.top(), book.width() / 2 + 6, book.height())
        dx = (book.center().x() - half.center().x()) * k
        r = half.translated(dx, 0)
        self._shadow(p, r, 14)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(cover)
        p.drawRoundedRect(r, 14, 14)
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawRect(QRectF(r.right() - 16, r.top() + 6, 3, r.height() - 12))
        pm = logo_pixmap(int(r.height() * 0.22), self.devicePixelRatioF())
        s = int(r.height() * 0.22)
        p.drawPixmap(int(r.center().x() - s / 2), int(r.top() + r.height() * 0.26), pm)
        f = QFont(DISPLAY_FAMILY)
        f.setPointSizeF(max(16.0, r.height() * 0.085))
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.setPen(QColor("#F6F3EC"))
        p.drawText(QRectF(r.left(), r.top() + r.height() * 0.52, r.width(), r.height() * 0.16),
                   Qt.AlignmentFlag.AlignCenter, APP_NAME)


def _scroll(w: QWidget) -> QScrollArea:
    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    sc.setWidget(w)
    # tło okna rysuje NotebookWindow – strona ma być przezroczysta
    sc.viewport().setAutoFillBackground(False)
    w.setAutoFillBackground(False)
    return sc


class _FullRows(QWidget):
    """Przewijana strona o wysokości dopasowanej do pełnych wierszy: na górze strony dolna krawędź widocznej części
    wypada zawsze między wierszami, a gdy niżej jest coś jeszcze, mówi o tym przycisk „Pokaż więcej”."""
    HINT = 30

    def __init__(self, body: QWidget):
        super().__init__()
        self.body = body
        self.area = _scroll(body)
        self.area.setParent(self)
        self.more = QPushButton(tr("Pokaż więcej"), self)
        self.more.setObjectName("plain")
        self.more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.more.setStyleSheet("QPushButton { min-height: 26px; }")       # i18n: nie
        from ..ui.controls import set_icon
        set_icon(self.more, "chevron-down", "accent", 14)
        self.more.clicked.connect(self._down)
        self.more.hide()
        bar = self.area.verticalScrollBar()
        bar.valueChanged.connect(self._hint)
        bar.rangeChanged.connect(lambda *_a: self._hint())
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(0)
        self._timer.timeout.connect(self.fit)
        body.installEventFilter(self)

    def _edges(self) -> list[int]:
        """Dolne krawędzie wierszy (współrzędne treści): wiersze grup, a poza grupami – całe elementy strony."""
        from ..ui.controls import GroupSection
        out = []

        def walk(w: QWidget):
            for i in range(w.layout().count()):
                c = w.layout().itemAt(i).widget()
                if c is None or c.isHidden() or not c.height():
                    continue
                if isinstance(c, GroupSection):
                    lay = c.inner
                    for k in range(lay.count()):
                        r = lay.itemAt(k).widget()
                        if r is not None and not r.isHidden() and r.height() > 4:
                            out.append(r.mapTo(self.body, r.rect().bottomLeft()).y() + 2)      # z linią pod wierszem
                    out[-1:] = [c.mapTo(self.body, c.rect().bottomLeft()).y() + 1]       # ostatni wiersz – z ramką
                elif c.property("rows"):
                    walk(c)
                else:
                    out.append(c.mapTo(self.body, c.rect().bottomLeft()).y() + 1)
        walk(self.body)
        return out

    def fit(self):
        w, h = self.width(), self.height()
        need = self.body.heightForWidth(w) if self.body.hasHeightForWidth() else self.body.sizeHint().height()
        if need <= h:
            self.area.setGeometry(0, 0, w, h)
            self.more.hide()
            return
        room = h - self.HINT
        self.area.setGeometry(0, 0, w, room)
        self.body.layout().activate()
        full = [y for y in self._edges() if y <= room]
        self.area.setGeometry(0, 0, w, max(full) if full else room)
        self._hint()

    def _hint(self, *_a):
        bar = self.area.verticalScrollBar()
        on = bar.maximum() > 0 and bar.value() < bar.maximum() - 2
        self.more.setVisible(on)
        s = self.more.sizeHint()
        self.more.setGeometry((self.width() - s.width()) // 2, self.area.height() + 2, s.width(), self.HINT - 2)

    def _down(self):
        bar = self.area.verticalScrollBar()
        bar.setValue(bar.value() + int(self.area.viewport().height() * 0.8))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def eventFilter(self, obj, ev):
        if ev.type() == ev.Type.LayoutRequest:
            self._timer.start()
        return False


class _Page(QWidget):
    """Strona wyboru przed instalacją: przewijana jako całość (tytuł i treść), na dole uwaga i przyciski."""
    back = Signal()

    def __init__(self, title: str, back: bool):
        super().__init__()
        self.body = QWidget()
        self.col = QVBoxLayout(self.body)
        self.col.setContentsMargins(0, 0, 0, 4)
        self.col.setSpacing(10)
        self.note = QLabel("")
        self.note.setObjectName("footnote")
        self.note.setWordWrap(True)
        self.btn_back = QPushButton(tr("Wstecz"))
        self.btn_back.clicked.connect(self.back.emit)
        self.btn_back.setVisible(False)
        self._back = back
        self.btn = QPushButton(tr("Dalej"))
        self.btn.setObjectName("primary")
        self.row = QHBoxLayout()
        self.row.setSpacing(8)
        self.row.addWidget(self.note, 1)
        self.row.addSpacing(8)
        for b in (self.btn_back, self.btn):
            self.row.addWidget(b, 0, Qt.AlignmentFlag.AlignBottom)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 6, 0, 0)
        v.setSpacing(10)
        self.title = label(title, "title2", wrap=True)
        self.sub = QLabel("")
        self.sub.setObjectName("secondary")
        self.sub.setWordWrap(True)
        self.sub.setTextFormat(Qt.TextFormat.RichText)
        self.col.addWidget(self.title)
        self.col.addWidget(self.sub)
        self.pager = _FullRows(self.body)
        v.addWidget(self.pager, 1)
        v.addLayout(self.row)

    def set_back(self, on: bool):
        self.btn_back.setVisible(on and self._back)


class ModePage(_Page):
    """„Jak ma działać AI?” – pierwszy krok. Polecany tryb jest zaznaczony po sprawdzeniu sprzętu."""
    chosen = Signal(str)

    def __init__(self):
        super().__init__(tr("Jak ma działać AI?"), False)
        from ..ui.ai_setup import AiModeChooser
        self.sub.setText(tr("AI pisze notatki, fiszki i odpowiada na pytania. Wybór zmienisz później w Ustawieniach."))
        self.cards = AiModeChooser()
        self.cards.chosen.connect(self._pick)
        self.col.addWidget(self.cards)
        self.col.addStretch(1)
        self.rep: dict = {}
        self._touched = False
        self.btn.setMinimumWidth(130)
        self.btn.setEnabled(False)
        self.btn.clicked.connect(lambda: self.chosen.emit(self.cards.mode))

    def set_report(self, rep: dict):
        self.rep = rep
        self.cards.set_report(rep, installer=True)
        if not self._touched:
            self.cards.set_mode(self.cards.recommended())
        self._pick(self.cards.mode, user=False)

    def _pick(self, mode: str, user: bool = True):
        self._touched = self._touched or user
        self.btn.setEnabled(bool(mode and self.rep))
        if not self.rep:
            return
        if mode == "cloud" and self.rep["level"] != "no":
            self.note.setText(saved_text(self.rep))
        elif mode == "builtin" and self.rep["level"] in ("slow", "weak"):
            self.note.setText(tr("Na tym komputerze notatki z wykładu mogą powstawać nawet godzinę albo dłużej."))
        else:
            self.note.setText("")


def saved_text(rep: dict) -> str:
    """Ile miejsca i czasu oszczędza wybór chmury."""
    from .. import perf
    gb = rep["models"]["builtin"][rep["key"]] - rep["models"]["cloud"][rep["key"]]
    return tr("Silnik i modele AI się nie pobiorą: oszczędzasz ok. {gb} na dysku i ok. {min} min pobierania (łącze "
              "50 Mb/s).", gb=perf.fmt_gb(gb), min=max(1, round(gb * 8000 / 50 / 60 / 5) * 5))


class CloudPage(_Page):
    """Dostawca, logowanie i zgoda. Można przejść dalej bez logowania."""
    done = Signal()
    prepared = Signal(object)          # None = gotowe, tekst = błąd
    state_changed = Signal(bool)       # True = konto połączone

    def __init__(self, settings):
        super().__init__(tr("Wybierz firmę i zaloguj się"), True)
        self.settings = settings
        self.panel = None
        self.wait = QLabel(tr("Przygotowuję logowanie…"))
        self.wait.setObjectName("secondary")
        self.wait.setWordWrap(True)
        self.btn_retry = QPushButton(tr("Spróbuj ponownie"))
        self.btn_retry.clicked.connect(self.prepare)
        self.btn_retry.hide()
        self.col.addWidget(self.wait)
        self.col.addWidget(self.btn_retry, 0, Qt.AlignmentFlag.AlignLeft)
        self.col.addStretch(1)
        self.btn_later = QPushButton(tr("Zaloguję się później"))
        self.row.insertWidget(self.row.count() - 1, self.btn_later, 0, Qt.AlignmentFlag.AlignBottom)
        self.btn_later.clicked.connect(self._leave)
        self.btn.setMinimumWidth(110)
        self.btn.clicked.connect(self._leave)
        self.prepared.connect(self._prepared)

    def prepare(self):
        """Świeża instalacja nie ma jeszcze biblioteki do połączeń – najpierw ją pobierz (w tle)."""
        self.btn_retry.hide()
        self._buttons()
        if self.panel is not None:
            return
        self.wait.setText(tr("Przygotowuję logowanie…"))
        self.wait.show()
        import threading

        def work():
            from .installer import ensure_requests
            try:
                ensure_requests()
                self.prepared.emit(None)
            except Exception as e:  # noqa: BLE001
                self.prepared.emit(str(e))
        threading.Thread(target=work, name="chmura-przygotowanie", daemon=True).start()

    def _prepared(self, err):
        if err:
            self.wait.setText(err)
            self.btn_retry.show()
            return
        if self.panel is None:
            from ..ui.ai_setup import CloudPanel
            self.wait.hide()
            self.panel = CloudPanel(self.settings, setup=True)
            self.panel.setProperty("rows", True)          # _FullRows: strona może się kończyć na dowolnym wierszu
            self.panel.changed.connect(self._buttons)
            self.panel.changed.connect(lambda: later(self, 50, self._reveal))
            self.panel.ready.connect(self._buttons)
            self.col.insertWidget(2, self.panel)
        self._buttons()

    def _reveal(self):
        """Formularz logowania albo klucza wybranej firmy ma być widać także na dole przewijanej listy."""
        if self.panel is not None and self.panel.acc is not None and not self.connected():
            self.pager.area.ensureWidgetVisible(self.panel.acc, 0, 12)

    def connected(self) -> bool:
        return self.panel is not None and self.panel.is_ready()

    def _buttons(self):
        ok = self.connected()
        self.btn.setVisible(ok)
        self.btn_later.setVisible(not ok)
        if not ok:
            self.title.setText(tr("Wybierz firmę i zaloguj się"))
            self.sub.setText(tr("Bez konta też nagrasz wykład i zrobisz transkrypcję – notatki zrobisz po zalogowaniu."))
        else:
            self.title.setText(tr("AI w chmurze jest połączone"))
            self.sub.setText(tr("Możesz przejść dalej. Konto i opcje zmienisz też później w Ustawieniach → AI."))
        self.state_changed.emit(ok)

    def _leave(self):
        if self.panel is not None:
            self.panel.cancel_login()
        self.done.emit()


class ProfileChooser(_Page):
    """Przed pobieraniem: na jaki sprzęt przygotować aplikację. Profil polecany po sprawdzeniu sprzętu
    jest zaznaczony od razu – wystarczy kliknąć „Zainstaluj”. W trybie chmury dotyczy tylko rozpoznawania mowy."""
    chosen = Signal(str, dict)

    def __init__(self):
        super().__init__(tr("Na jaki komputer przygotować aplikację?"), True)
        from .. import perf
        from ..ui.controls import AdaptiveBox
        from ..ui.profile_card import ProfileCard, same_titles
        self.hw: dict = {}
        self.key = ""
        self.mode = "ollama"
        self.sub.setText(tr("Sprawdzam procesor, pamięć i kartę graficzną…"))
        self.cards = {}
        box = AdaptiveBox(threshold=600, spacing=12)
        for k in perf.ORDER:
            c = ProfileCard(k)
            c.clicked.connect(self._pick)
            c.setEnabled(False)
            box.add(c, 1)
            self.cards[k] = c
        same_titles(self.cards.values())
        self.col.addWidget(box)
        self.col.addStretch(1)
        self.btn.setText(tr("Zainstaluj"))
        self.btn.setEnabled(False)
        self.btn.setMinimumWidth(170)
        self.btn.clicked.connect(lambda: self.chosen.emit(self.key, self.hw))

    def set_report(self, rep: dict, mode: str):
        from .. import perf
        from ..ui.ai_setup import set_profile_mode
        self.hw, self.mode = rep["hw"], mode
        self.rec, self.why = rep["key"], rep["why"]
        self.sizes = rep["setup"][mode]
        self.title.setText(tr("Jak dokładnie zapisywać mowę?") if mode == "cloud" else
                           tr("Na jaki komputer przygotować aplikację?"))
        text = f"{perf.describe(self.hw)}<br>"
        self.sub.setText(text + (tr("Notatki pisze AI w chmurze. Mowę zamienia na tekst Twój komputer – profil "
                                    "dotyczy tylko tego.")
                                 if mode == "cloud" else self.why))
        for k, c in self.cards.items():
            c.setEnabled(True)
            set_profile_mode(c, mode, self.hw)
            c.set_state(recommended=k == self.rec,
                        size_text=tr("Do pobrania ok. {fmt_gb}", fmt_gb=perf.fmt_gb(self.sizes[k])))
        self.btn.setEnabled(True)
        self._pick(self.key or self.rec)

    def _pick(self, key: str):
        from .. import perf
        self.key = key
        for k, c in self.cards.items():
            c.set_state(selected=k == key)
        gb = perf.fmt_gb(self.sizes[key])
        if key == self.rec:
            msg = tr("Wybrano automatycznie po sprawdzeniu sprzętu.")
        elif perf.ORDER.index(key) > perf.ORDER.index(self.rec):
            msg = tr("Ten profil może być za ciężki dla tego komputera – tekst może nie nadążać za wykładem.") \
                if self.mode == "cloud" else \
                tr("Ten profil może być za ciężki dla tego komputera – notatki będą powstawać wolno.")
        elif self.mode == "cloud":
            msg = tr("Lżejszy niż polecany – szybciej, ale tekst może mieć trochę więcej pomyłek.")
        else:
            msg = tr("Lżejszy niż polecany – szybciej, ale notatki mogą być trochę mniej dokładne.")
        self.note.setText(tr("{msg} Pobierze się ok. {gb}. Profil zmienisz później w Ustawieniach → Wydajność.", msg=msg, gb=gb))
        self.btn.setText(tr("Zainstaluj · {x}", x=perf.LABELS[key]))


class NotebookWindow(QWidget):
    """Okno bez ramki (ok. ¼ ekranu) z zaokrągloną kartą i cieniem – wspólne dla instalacji i odinstalowania."""

    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._drag = None

    def _place(self):
        scr = QApplication.primaryScreen().availableGeometry()
        w = int(min(1180, max(700, scr.width() * 0.5)))
        h = int(min(760, max(560, scr.height() * 0.52)))
        self.setGeometry(scr.left() + (scr.width() - w) // 2, scr.top() + (scr.height() - h) // 2, w, h)

    def _header(self, sub: str, on_close) -> tuple[QHBoxLayout, QLabel, QToolButton]:
        """Logo, nazwa aplikacji, podtytuł; przyciski „zminimalizuj” i „zamknij”."""
        logo = QLabel()
        logo.setPixmap(logo_pixmap(30, self.devicePixelRatioF() or 2.0))
        title = QLabel(APP_NAME)
        title.setObjectName("title3")
        f = QFont(DISPLAY_FAMILY)
        f.setPointSizeF(17)
        f.setWeight(QFont.Weight.DemiBold)
        title.setFont(f)
        lab = QLabel(sub)
        lab.setObjectName("secondary")
        b_min = QToolButton()
        b_min.setObjectName("icon")
        b_min.setText("–")
        b_min.setToolTip(tr("Zminimalizuj"))
        b_min.clicked.connect(self.showMinimized)
        b_close = QToolButton()
        b_close.setObjectName("icon")
        from ..ui.theme import svg_icon
        b_close.setIcon(svg_icon("xmark", T().text2, 16))
        b_close.clicked.connect(on_close)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(logo)
        tv = QVBoxLayout()
        tv.setSpacing(0)
        tv.addWidget(title)
        tv.addWidget(lab)
        head.addLayout(tv, 1)
        head.addWidget(b_min, 0, Qt.AlignmentFlag.AlignTop)
        head.addWidget(b_close, 0, Qt.AlignmentFlag.AlignTop)
        return head, lab, b_close

    # ------------------------------------------------------------------ tło okna i przesuwanie
    def paintEvent(self, _e):
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(14, 12, -14, -16)
        for g, a in ((1, 30), (4, 16), (8, 8), (12, 4)):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 0, 0, a * (2 if t.dark else 1)))
            p.drawRoundedRect(r.adjusted(-g, -g + 3, g, g + 3), 22 + g, 22 + g)
        p.setBrush(qcolor(t.window))
        p.setPen(QPen(qcolor(mix(t.window, t.text, 0.12)), 1))
        p.drawRoundedRect(r, 22, 22)
        p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, _e):
        self._drag = None


class SetupWindow(NotebookWindow):
    """Przygotowanie aplikacji: wybór AI → (chmura: konto) → profil wydajności → notes z postępem."""
    finished = Signal()
    report = Signal(dict)

    def __init__(self, settings):
        super().__init__()
        self.setWindowTitle(tr("{app} – przygotowanie", app=APP_NAME))
        self.settings = settings
        from .installer import Installer
        self.inst = Installer(settings)
        first = not (self.inst.marker.get("complete"))
        # Pierwsza instalacja: tryb AI, potem profil sprzętu – każde pytanie tylko raz (wybór trybu zapisuje znacznik
        # w setup.json). Tryb „ollama” bez znacznika = ustawienia sprzed 2.4: o tryb nie pytamy (karta w oknie głównym).
        self.choose = first and not getattr(settings, "hw_profile", "")
        self.mode_known = bool(self.inst.marker.get("ai_choice")) or settings.ai_mode == "ollama"
        if not self.choose and first and not self.mode_known:       # profil bez trybu – np. przywrócone ustawienia
            self.choose = True
        self.rep: dict = {}

        head, self.sub, b_close = self._header(tr("Przygotowuję wszystko do pierwszego wykładu") if first else
                                               tr("Doinstalowuję nowości po aktualizacji"), self._ask_close)
        b_close.setToolTip(tr("Przerwij"))

        self.book = NotebookView()
        self.book.steps = [[s.title, "pending"] for s in self.inst.steps]
        self.book.closed.connect(self._closed)
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.hint = QLabel(tr("Pobieranie może potrwać od kilkunastu minut do godziny. Możesz w tym czasie korzystać "
                              "z komputera.") if first else tr("To zajmie chwilę."))
        self.hint.setObjectName("footnote")
        self.hint.setWordWrap(True)
        self.btn_retry = QPushButton(tr("Spróbuj ponownie"))
        self.btn_retry.setObjectName("primary")
        self.btn_retry.clicked.connect(self._retry)
        self.btn_quit = QPushButton(tr("Zamknij"))
        self.btn_quit.clicked.connect(QApplication.quit)
        self.err_row = QWidget()
        er = QHBoxLayout(self.err_row)
        er.setContentsMargins(0, 0, 0, 0)
        er.addStretch()
        er.addWidget(self.btn_quit)
        er.addWidget(self.btn_retry)
        self.err_row.hide()
        # AI wbudowane: modele można dociągnąć później, a gdy coś się nie pobrało – powiedzieć o tym przed startem
        self.btn_skip = QPushButton(tr("Dokończ później"))
        self.btn_skip.setToolTip(tr("Otwórz aplikację już teraz. Modele AI pobierzesz jednym kliknięciem w aplikacji."))
        self.btn_skip.clicked.connect(self._skip_ai)
        self.btn_open = QPushButton(tr("Otwórz aplikację"))
        self.btn_open.setObjectName("primary")
        self.btn_open.clicked.connect(self._open_app)
        for b in (self.btn_skip, self.btn_open):
            b.hide()
        hint_row = QHBoxLayout()
        hint_row.setSpacing(14)
        hint_row.addWidget(self.hint, 1)
        hint_row.addWidget(self.btn_skip)
        hint_row.addWidget(self.btn_open)

        v = QVBoxLayout(self)
        v.setContentsMargins(40, 34, 40, 34)
        v.setSpacing(14)
        v.addLayout(head)
        self.mode_page = ModePage()
        self.cloud_page = CloudPage(settings)
        self.chooser = ProfileChooser()
        self.pages = (self.mode_page, self.cloud_page, self.chooser)
        self.mode_page.chosen.connect(self._mode_chosen)
        self.cloud_page.done.connect(lambda: self._show_page(self.chooser))
        self.cloud_page.state_changed.connect(self._step_header)
        self.cloud_page.back.connect(lambda: self._show_page(self.mode_page))
        self.chooser.back.connect(self._profile_back)
        self.chooser.chosen.connect(self._profile_chosen)
        self.report.connect(self._on_report)
        for p in self.pages:
            v.addWidget(p, 1)
        v.addWidget(self.book, 1)
        v.addWidget(self.bar)
        v.addLayout(hint_row)
        v.addWidget(self.err_row)
        self._show_page(None if not self.choose else self.mode_page if not self.mode_known else
                        self.cloud_page if settings.ai_mode == "cloud" else self.chooser)

        self._connect()
        self._place()

    # ------------------------------------------------------------------
    def _connect(self):
        self.inst.step_changed.connect(self._step)
        self.inst.progress.connect(self._progress)
        self.inst.failed.connect(self._failed)
        self.inst.completed.connect(self._completed)

    def start(self):
        self.show()
        if self.choose:
            self._detect()
        else:
            self.inst.start()

    # ------------------------------------------------------------------ strony wyboru
    def _show_page(self, page):
        """None = notes z postępem."""
        for p in self.pages:
            p.setVisible(p is page)
        for w in (self.book, self.bar, self.hint):
            w.setVisible(page is None)
        if page is not None:
            page.set_back(not self.mode_known)          # wrócić można tylko do pytania, które padło w tym oknie
            self._step_header()
        if page is self.cloud_page:
            page.prepare()
            page.note.setText(saved_text(self.rep) if self.rep and self.rep["level"] != "no" else "")
        elif page is self.chooser and self.rep:
            page.set_report(self.rep, self.settings.ai_mode)

    def _step_header(self, *_a):
        """Podtytuł okna: który to krok i czy jest już zrobiony."""
        cloud = self.settings.ai_mode == "cloud"
        if not self.mode_page.isHidden():
            self.sub.setText(tr("Najpierw wybierz, jak ma działać AI"))
        elif not self.cloud_page.isHidden():
            self.sub.setText(tr("Konto AI jest gotowe") if self.cloud_page.connected() else tr("Teraz połącz konto AI"))
        elif not self.chooser.isHidden():
            self.sub.setText(tr("Na koniec wybierz dokładność rozpoznawania mowy") if cloud else
                             tr("Na koniec dopasuj aplikację do komputera"))

    def _detect(self):
        import threading
        s = self.settings

        def work():
            from ..ui.ai_setup import hw_report
            self.report.emit(hw_report(s, refresh=True))
        threading.Thread(target=work, name="sprzet", daemon=True).start()

    def _on_report(self, rep: dict):
        self.rep = rep
        self.mode_page.set_report(rep)
        if not self.chooser.isHidden():
            self.chooser.set_report(rep, self.settings.ai_mode)

    def _mode_chosen(self, mode: str):
        from . import state
        self.settings.ai_mode = mode
        self.settings.seen_ai_news = True           # wybór już padł – karta „Nowość” niepotrzebna
        self.settings.save()
        state.save_marker(ai_choice=mode)
        self._show_page(self.cloud_page if mode == "cloud" else self.chooser)

    def _profile_back(self):
        self._show_page(self.cloud_page if self.settings.ai_mode == "cloud" else self.mode_page)

    def _profile_chosen(self, key: str, hw: dict):
        from .. import perf
        from .installer import Installer
        perf.apply(self.settings, key, hw)
        mode = self.settings.ai_mode
        if mode == "cloud":                           # AI nie obciąża komputera – pełne możliwości także w „Lekkim”
            self.settings.live_notes = self.settings.describe_slides = True
        self.settings.save()
        self.inst = Installer(self.settings)          # kroki i rozmiary według wybranego profilu
        self._connect()
        self.book.steps = [[st.title, "pending"] for st in self.inst.steps]
        size = perf.fmt_gb(self.rep["setup"][mode][key])
        self.hint.setText(tr("Pobiera się ok. {fmt_gb} (biblioteki i model mowy) – zwykle kilka–kilkanaście minut. Możesz "
                             "w tym czasie korzystać z komputera.", fmt_gb=size) if mode == "cloud" else
                          tr("Pobiera się ok. {fmt_gb} (biblioteki i modele AI) – to może potrwać od kilkunastu "
                             "minut do godziny. Możesz w tym czasie korzystać z komputera.", fmt_gb=size))
        self._show_page(None)
        self.sub.setText(tr("Przygotowuję wszystko do pierwszego wykładu"))
        self.book.t0 = time.monotonic() - FLIP_TIME      # bez przewracania kartki w pierwszej chwili
        self.inst.start()

    def _step(self, i: int, st: str):
        if 0 <= i < len(self.book.steps):
            self.book.steps[i][1] = st
        self.btn_skip.setVisible(st == "active" and self.inst.steps[i].key == "builtin")

    def _skip_ai(self):
        self.btn_skip.setEnabled(False)
        self.inst.skip_ai.set()

    def _progress(self, frac: float, detail: str):
        self.book.percent = frac
        self.book.detail = detail
        self.bar.setValue(int(frac * 1000))

    def _failed(self, msg: str):
        self.book.error = msg
        self.err_row.show()

    def _retry(self):
        self.book.error = ""
        self.err_row.hide()
        from .installer import Installer
        old = self.inst
        self.inst = Installer(self.settings)
        self._connect()
        del old
        self.inst.start()

    def _completed(self):
        self.book.percent = 1.0
        self.book.detail = tr("Gotowe! Otwieram aplikację…")
        self.bar.setValue(1000)
        ai = dict(self.inst.problems()).get("builtin")
        if ai is None:
            QTimer.singleShot(700, self.book.start_closing)
            return
        # brak modeli AI nie blokuje startu, ale użytkownik ma o nim wiedzieć
        self.book.detail = tr("Aplikacja jest gotowa, brakuje tylko modeli AI.")
        self.hint.setText(ai + " " + tr("Możesz już nagrywać. Modele AI pobierzesz jednym kliknięciem na ekranie „Nowa "
                                        "notatka” albo w Ustawieniach → AI."))
        self.btn_open.show()

    def _open_app(self):
        self.btn_open.setEnabled(False)
        self.book.start_closing()

    def _closed(self):
        self.finished.emit()          # okno aplikacji się buduje i pojawia
        from PySide6.QtCore import QPropertyAnimation
        a = QPropertyAnimation(self, b"windowOpacity", self)
        a.setDuration(300)
        a.setStartValue(1.0)
        a.setEndValue(0.0)
        a.finished.connect(self.close)
        a.start()
        self._fade = a

    def _ask_close(self):
        if any(not p.isHidden() for p in self.pages):
            if self.cloud_page.panel is not None:
                self.cloud_page.panel.cancel_login()
            QApplication.quit()
            return
        if self.book.phase != "working":
            return
        if QMessageBox.question(self, tr("Przerwać?"), tr("Przerwać przygotowanie? Dokończy się przy następnym "
                                                   "uruchomieniu aplikacji.")) == QMessageBox.StandardButton.Yes:
            self.inst.stop()
            QApplication.quit()


class UninstallWindow(NotebookWindow):
    """Odinstalowywanie: ten sam notes co przy instalacji, kartki przewracają się w drugą stronę. Na końcu
    „Gotowe – zwolniono X GB” i „Zamknij” (aplikacja się zamyka; wersja ze Store otwiera Ustawienia Windows)."""

    def __init__(self, settings, plan, keys: list[str]):
        super().__init__()
        from ..uninstall import DRY, Uninstaller
        self.setWindowTitle(tr("{app} – odinstalowywanie", app=APP_NAME))
        self.settings = settings
        self.un = Uninstaller(settings, plan, keys)
        sub = tr("Usuwam to, co zainstalowała aplikacja")
        if DRY:
            sub += " · " + tr("tryb próbny – nic nie jest usuwane")
        head, self.sub, self.b_x = self._header(sub, self._close_clicked)
        self.b_x.setToolTip(tr("Zamknij"))
        self.b_x.setEnabled(False)               # w trakcie nie przerywamy – część rzeczy jest już usunięta
        self.book = NotebookView()
        self.book.heading = tr("Odinstalowywanie")
        self.book.reverse = True
        self.book.steps = [[st.title, "pending"] for st in self.un.steps]
        self.book.closed.connect(QApplication.quit)
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.hint = QLabel(tr("Nie wyłączaj komputera – to potrwa chwilę."))
        self.hint.setObjectName("footnote")
        self.hint.setWordWrap(True)
        self.btn = QPushButton(tr("Zamknij"))
        self.btn.setObjectName("primary")
        self.btn.setMinimumWidth(150)
        self.btn.clicked.connect(self._close_clicked)
        self.btn.hide()
        row = QHBoxLayout()
        row.addWidget(self.hint, 1)
        row.addSpacing(16)
        row.addWidget(self.btn, 0, Qt.AlignmentFlag.AlignBottom)
        v = QVBoxLayout(self)
        v.setContentsMargins(40, 34, 40, 34)
        v.setSpacing(14)
        v.addLayout(head)
        v.addWidget(self.book, 1)
        v.addWidget(self.bar)
        v.addLayout(row)
        self.un.step_changed.connect(self._step)
        self.un.progress.connect(self._progress)
        self.un.completed.connect(self._completed)
        self._done = False
        self._place()

    def start(self):
        self.show()
        self.book.t0 = time.monotonic() - FLIP_TIME      # bez przewracania kartki w pierwszej chwili
        self.un.start()

    def _step(self, i: int, st: str):
        if 0 <= i < len(self.book.steps):
            self.book.steps[i][1] = st

    def _progress(self, frac: float, detail: str):
        self.book.percent = frac
        self.book.detail = detail
        self.bar.setValue(int(frac * 1000))

    def _completed(self, res: dict):
        from ..i18n import gb
        from ..system import IS_STORE
        self._done = True
        self.book.percent = 1.0
        self.book.detail = tr("Gotowe – zwolniono {x}", x=gb(res.get("freed", 0)))
        self.bar.setValue(1000)
        lines = [tr("Nie wszystko się udało – {title}: {note}", title=title, note=note or tr("szczegóły w logu"))
                 for title, note in res.get("warnings") or []]
        if res.get("later"):
            lines.append(tr("Reszta plików usunie się sama zaraz po zamknięciu aplikacji."))
        if IS_STORE:
            lines.append(tr("Na koniec usuń sam pakiet: po kliknięciu „Zamknij” otworzą się Ustawienia Windows – "
                            "kliknij SlideScribe → Odinstaluj."))
        self.hint.setText("\n".join(lines) or tr("Wszystko usunięte."))
        self.btn.show()
        self.b_x.setEnabled(True)

    def _close_clicked(self):
        if not self._done:
            return
        from ..system import IS_STORE
        if IS_STORE:
            from PySide6.QtCore import QUrl
            from PySide6.QtGui import QDesktopServices
            QDesktopServices.openUrl(QUrl("ms-settings:appsfeatures"))
        self.btn.setEnabled(False)
        self.book.start_closing()        # notes się zamyka, potem aplikacja kończy pracę
