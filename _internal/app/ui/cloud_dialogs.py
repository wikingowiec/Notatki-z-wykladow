"""Okna AI w chmurze (nowe w 2.4): zgoda na wysyłanie danych i jednorazowa informacja o planie ChatGPT.

Używa ich też instalator, zanim powstaną biblioteki aplikacji – dlatego bez importów numpy / requests."""
from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from .. import system
from ..i18n import tr
from .controls import label
from .theme import T, icon_pixmap

PRIVACY_URL = "https://wikingowiec.github.io/Notatki-z-wykladow/prywatnosc.html"


def open_url(url: str) -> bool:
    """Otwórz stronę w przeglądarce (tylko w wątku interfejsu)."""
    return bool(url) and QDesktopServices.openUrl(QUrl(url))


def company(provider: str, base_url: str = "") -> str:
    """Do kogo trafiają dane."""
    return {"chatgpt": "OpenAI", "openai": "OpenAI", "anthropic": "Anthropic", "gemini": "Google",
            "openrouter": tr("OpenRouter (i firma, której model wybierzesz)"),
            }.get(provider) or (base_url or tr("serwer pod Twoim adresem"))


def browser_name_note(provider: str) -> str:
    """Zdanie o nazwie widocznej na stronie dostawcy, gdy jest inna niż w oknie aplikacji („Wykłady”); inaczej ""."""
    from ..ai.cloud_common import APP_TITLE
    if system.APP_DISPLAY_NAME == APP_TITLE:
        return ""
    if provider == "chatgpt":
        return tr("W przeglądarce aplikacja przedstawi się jako {name}.", name=APP_TITLE)
    if provider == "openrouter":          # strona OpenRoutera pokazuje nazwę jako etykietę tworzonego klucza
        return tr("Klucz na stronie OpenRouter będzie się nazywał {name}.", name=APP_TITLE)
    return ""


class _FitDialog(QDialog):
    """Okno o stałej szerokości i wysokości dopasowanej do zawijanych tekstów."""
    WIDTH = 540

    def _fit(self):
        lay = self.layout()
        need = lay.totalHeightForWidth(self.WIDTH) if lay.hasHeightForWidth() else lay.sizeHint().height()
        self.setFixedSize(self.WIDTH, need)

    def showEvent(self, e):
        super().showEvent(e)
        self._fit()


def _point(icon: str, role: str, title: str, text: str) -> QHBoxLayout:
    row = QHBoxLayout()
    row.setSpacing(12)
    ic = QLabel()
    ic.setFixedSize(20, 22)
    ic.setPixmap(icon_pixmap(icon, getattr(T(), role), 18))
    col = QVBoxLayout()
    col.setSpacing(1)
    col.addWidget(label(title, "headline", wrap=True))
    col.addWidget(label(text, "footnote", wrap=True))
    row.addWidget(ic, 0, Qt.AlignmentFlag.AlignTop)
    row.addLayout(col, 1)
    return row


class ConsentDialog(_FitDialog):
    """Zgoda przed pierwszym wysłaniem czegokolwiek: co, do kogo, czego nie wysyłamy, praca w tle."""

    def __init__(self, provider: str, base_url: str = "", images: bool = True, parent=None):
        super().__init__(parent)
        who = company(provider, base_url)
        self.setWindowTitle(tr("AI w chmurze"))
        v = QVBoxLayout(self)
        v.setContentsMargins(26, 24, 26, 20)
        v.setSpacing(14)
        v.addWidget(label(tr("Włączyć AI w chmurze?"), "title2", wrap=True))
        v.addWidget(label(tr("Notatki będzie pisać AI firmy zewnętrznej, a nie Twój komputer. Zanim włączysz, sprawdź, "
                             "co to oznacza."), "secondary", wrap=True))
        box = QFrame()
        box.setObjectName("group")
        b = QVBoxLayout(box)
        b.setContentsMargins(16, 14, 16, 14)
        b.setSpacing(12)
        sent = tr("Tekst transkrypcji, notatki, Twoje pytania oraz obrazy slajdów (wysyłanie obrazów możesz wyłączyć).") \
            if images else tr("Tekst transkrypcji, notatki i Twoje pytania. Wysyłanie obrazów slajdów jest wyłączone.")
        b.addLayout(_point("share", "accent", tr("Co jest wysyłane"), sent))
        b.addLayout(_point("info", "accent", tr("Do kogo: {name}", name=who),
                           tr("Obowiązuje regulamin i polityka prywatności tej firmy.") +
                           (" " + tr("W darmowej wersji Google może używać wysłanych treści do ulepszania usług.")
                            if provider == "gemini" else "") +
                           (" " + note if (note := browser_name_note(provider)) else "")))
        b.addLayout(_point("mic", "green", tr("Czego nie wysyłamy"),
                           tr("Nagranie dźwięku zostaje na komputerze. Mowę zamienia na tekst Twój komputer.")))
        b.addLayout(_point("clock", "accent", tr("Praca w tle"),
                           tr("Aplikacja wysyła dane także wtedy, gdy nic nie klikasz: notatki na żywo podczas "
                              "nagrywania i automatyczne notatki po nagraniu.") +
                           (" " + tr("Zużywają one limit Twojego planu ChatGPT.") if provider == "chatgpt" else "")))
        v.addWidget(box)
        v.addWidget(label(tr("W każdej chwili możesz wrócić do AI na tym komputerze: Ustawienia → AI."), "footnote", wrap=True))
        row = QHBoxLayout()
        row.setSpacing(8)
        link = QPushButton(tr("Polityka prywatności"))
        link.setObjectName("plain")
        link.setAutoDefault(False)
        link.clicked.connect(lambda: open_url(PRIVACY_URL))
        no = QPushButton(tr("Anuluj"))
        no.setAutoDefault(False)
        no.clicked.connect(self.reject)
        self.ok = QPushButton(tr("Rozumiem, włącz"))
        self.ok.setObjectName("primary")
        self.ok.clicked.connect(self.accept)
        row.addWidget(link)
        row.addStretch(1)
        row.addWidget(no)
        row.addWidget(self.ok)
        v.addLayout(row)

    @staticmethod
    def ask(provider: str, base_url: str = "", images: bool = True, parent=None) -> str:
        """Pokaż okno. Zwraca datę zgody (do settings.cloud_consent) albo "" po „Anuluj”."""
        dlg = ConsentDialog(provider, base_url, images, parent)
        return date.today().isoformat() if dlg.exec() == QDialog.DialogCode.Accepted else ""


class ChatGPTNotice(_FitDialog):
    """Jednorazowo po pierwszym logowaniu (wytyczne OpenAI: tytuł i przycisk po angielsku)."""
    WIDTH = 460

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ChatGPT")
        v = QVBoxLayout(self)
        v.setContentsMargins(26, 24, 26, 20)
        v.setSpacing(10)
        v.addWidget(label("You’re using your ChatGPT plan", "title2", wrap=True))
        # treść z wytycznych OpenAI – bez tłumaczenia; niżej to samo po ludzku, w języku aplikacji
        v.addWidget(label("Eligible usage in this app uses your ChatGPT plan. Manage usage in your ChatGPT settings.",
                          "secondary", wrap=True))
        v.addWidget(label(tr("Notatki, fiszki i odpowiedzi na pytania korzystają teraz z Twojego planu ChatGPT i z jego "
                             "limitów. Zużycie sprawdzisz w ustawieniach ChatGPT – link „Manage usage” jest też "
                             "w Ustawieniach aplikacji."), "footnote", wrap=True))
        ok = QPushButton("Got it")
        ok.setObjectName("primary")
        ok.setMinimumWidth(120)
        ok.clicked.connect(self.accept)
        v.addSpacing(6)
        v.addWidget(ok, 0, Qt.AlignmentFlag.AlignRight)

    @staticmethod
    def show_once(settings, parent=None) -> None:
        if getattr(settings, "seen_chatgpt_notice", False):
            return
        settings.seen_chatgpt_notice = True
        settings.save()
        ChatGPTNotice(parent).exec()
