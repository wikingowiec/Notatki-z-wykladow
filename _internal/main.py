"""Wykłady – nagrywanie wykładów, transkrypcja, slajdy, notatki i fiszki (wszystko lokalnie).

Uruchamiane przez Wykłady.exe (bez okna konsoli), na Macu przez Wykłady.app (Contents/MacOS/Wyklady). Przy pierwszym uruchomieniu – albo po aktualizacji, która
potrzebuje nowych bibliotek – najpierw pokazuje się ekran przygotowania (notes z postępem), a potem od razu
okno aplikacji, w tym samym procesie."""
from __future__ import annotations

import logging
import os
import sys
import traceback
from logging.handlers import RotatingFileHandler

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    # wersja ze Store: runtime jest poza _internal, więc „..\..” z python312._pth nie wskazuje tego folderu,
    # a Python z plikiem ._pth nie dodaje sam folderu skryptu
    sys.path.insert(0, BASE)
INSTANCE_KEY = "Wyklady-jedno-okno"


def _setup_logging():
    from app.config import log_path
    handlers = [RotatingFileHandler(log_path(), maxBytes=2_000_000, backupCount=2, encoding="utf-8")]
    if sys.stderr is not None:
        handlers.append(logging.StreamHandler())
    logging.basicConfig(level=logging.INFO, handlers=handlers,
                        format="%(asctime)s %(levelname)s %(name)s [%(threadName)s]: %(message)s")


def _instance_alive() -> bool:
    from PySide6.QtNetwork import QLocalSocket
    s = QLocalSocket()
    s.connectToServer(INSTANCE_KEY)
    ok = s.waitForConnected(200)
    s.abort()
    return ok


def _already_running() -> bool:
    """Drugie kliknięcie Wykłady.exe: pokaż istniejące okno zamiast otwierać nowe."""
    from PySide6.QtNetwork import QLocalSocket
    s = QLocalSocket()
    s.connectToServer(INSTANCE_KEY)
    if s.waitForConnected(300):
        s.write(b"show")
        s.flush()
        s.waitForBytesWritten(300)
        s.disconnectFromServer()
        return True
    return False


def create_app(settings):
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication
    from app.config import APP_NAME
    from app.ui.theme import load_fonts, theme, ui_font

    if sys.platform == "win32":
        try:
            import ctypes
            from app.system import package_family
            # wersja ze Store: identyfikator aplikacji z paczki – okno na pasku zadań łączy się z kafelkiem z menu Start
            fam = package_family()
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"{fam}!App" if fam else "Wyklady.App")
        except Exception:
            pass
    elif sys.platform == "darwin":
        _mac_app_name(APP_NAME)
    try:        # rozmiar interfejsu (Ustawienia → Wygląd) – działa po ponownym uruchomieniu
        scale = float(getattr(settings, "ui_scale", 1.0) or 1.0)
        if abs(scale - 1.0) > 0.01 and "QT_SCALE_FACTOR" not in os.environ:
            os.environ["QT_SCALE_FACTOR"] = f"{scale:.2f}"
    except (TypeError, ValueError):
        pass
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    from app.ui.controls import install_wheel_guard
    install_wheel_guard(app)          # kółko myszy przewija stronę, a nie zmienia wartości pól
    load_fonts()
    app.setFont(ui_font(10.5))
    icon = os.path.join(BASE, "icon.ico")
    if os.path.exists(icon) and sys.platform != "darwin":     # na Macu ikona w Docku jest z Wykłady.app (icon.icns)
        app.setWindowIcon(QIcon(icon))
    theme().apply(getattr(settings, "theme_name", "zeszyt"), settings.theme)
    return app


def _mac_app_name(name: str) -> None:
    """Nazwa w pasku menu i w Docku zamiast „Python” (proces to Python uruchomiony ze skryptu w Wykłady.app)."""
    try:
        from Foundation import NSBundle
        info = NSBundle.mainBundle().localizedInfoDictionary() or NSBundle.mainBundle().infoDictionary()
        if info is not None:
            info["CFBundleName"] = name
    except Exception:  # noqa: BLE001 – pyobjc jeszcze niezainstalowane (pierwszy start)
        pass


def open_main_window(app, settings, fade_in: bool = False):
    """Okno aplikacji: rozmiar i układ ustalone przed pokazaniem, pasek tytułu w kolorach motywu –
    pojawia się raz, od razu gotowe (bez mignięć)."""
    log = logging.getLogger("main")
    from app.system import IS_STORE, IS_WIN
    if IS_WIN:
        from app.transcriber import setup_cuda_dll_paths
        setup_cuda_dll_paths()    # biblioteki CUDA z pakietów pip – przed importem faster_whisper
    from app.ai.registry import ai_mode
    use_ollama = ai_mode(settings) == "ollama"
    try:
        from app.perf import ollama_env
        if use_ollama:
            ollama_env()              # flash attention i mniejsza pamięć kontekstu dla Ollamy (od jej następnego startu)
    except Exception:  # noqa: BLE001
        pass
    # Mac i wersja ze Store: po ponownym uruchomieniu komputera nikt inny nie uruchomi Ollamy (autostart zapisany
    # przez instalator Ollamy z wnętrza paczki MSIX zostaje w paczce)
    if use_ollama and (sys.platform == "darwin" or IS_STORE):
        import threading
        from app import ollama_local
        threading.Thread(target=ollama_local.start, args=(settings.ollama_url,), name="ollama", daemon=True).start()
    from PySide6.QtNetwork import QLocalServer
    from app.ui.main_window import MainWindow
    from app.ui.theme import apply_titlebar

    win = MainWindow(settings)
    win.restore_window_geometry()
    win.winId()                   # natywne okno istnieje → kolor paska tytułu ustawiony przed pokazaniem
    apply_titlebar(win)
    win.prepare_layout()
    if fade_in:
        win.setWindowOpacity(0.0)
    if settings.window_maximized:
        win.showMaximized()
    else:
        win.show()
    if fade_in:
        from PySide6.QtCore import QPropertyAnimation
        a = QPropertyAnimation(win, b"windowOpacity", win)
        a.setDuration(260)
        a.setStartValue(0.0)
        a.setEndValue(1.0)
        a.start()
        win._fade = a

    server = QLocalServer(win)
    QLocalServer.removeServer(INSTANCE_KEY)
    if server.listen(INSTANCE_KEY):
        def on_conn():
            c = server.nextPendingConnection()
            if c:
                c.readyRead.connect(lambda: (c.readAll(), win.bring_to_front()))
        server.newConnection.connect(on_conn)
    win._instance_server = server
    log.info("Start aplikacji")
    return win


def stop_builtin_ai() -> None:
    """Zamykanie: zatrzymaj silnik AI wbudowanego. Tylko gdy był używany – w innych trybach nie ładuj jego modułu."""
    b = sys.modules.get("app.ai.builtin")
    if b is not None:
        try:
            b.shutdown()
        except Exception:  # noqa: BLE001
            logging.getLogger("main").exception("zatrzymywanie silnika AI")


def main():
    os.chdir(BASE)
    if BASE not in sys.path:
        sys.path.insert(0, BASE)
    _setup_logging()
    log = logging.getLogger("main")
    from app.system import mac_ssl_certs
    mac_ssl_certs()
    from app.config import Settings
    settings = Settings.load()
    from app.i18n import set_language
    log.info("Język interfejsu: %s", set_language(getattr(settings, "ui_language", "")))   # przed oknami
    app = create_app(settings)
    app.aboutToQuit.connect(stop_builtin_ai)
    if "--wait" in sys.argv:          # ponowne uruchomienie po aktualizacji – poczekaj, aż stare okno się zamknie
        import time
        for _ in range(60):
            if not _instance_alive():
                break
            time.sleep(0.1)
    if _already_running():
        return

    from PySide6.QtWidgets import QMessageBox

    def excepthook(t, v, tb):
        log.error("Nieobsłużony wyjątek:\n%s", "".join(traceback.format_exception(t, v, tb)))
        try:
            from app.i18n import tr
            QMessageBox.critical(None, tr("Błąd"), f"{t.__name__}: {v}\n\n"
                                 + tr("Szczegóły w logu (Ustawienia → Otwórz log)."))
        except Exception:
            pass
    sys.excepthook = excepthook

    from app.setup.state import embedded, save_marker, setup_needed
    if "--setup" in sys.argv and embedded():      # ponowne sprawdzenie wszystkiego (np. gdy GPU nie działa)
        save_marker(complete=False, req_hash="", whisper="", ai_done=False)
    if setup_needed():
        from app.setup.window import SetupWindow
        sw = SetupWindow(settings)
        holder = {}

        def done():
            holder["win"] = open_main_window(app, settings, fade_in=True)
        sw.finished.connect(done)
        sw.start()
        holder["setup"] = sw
    else:
        holder = {"win": open_main_window(app, settings)}
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
