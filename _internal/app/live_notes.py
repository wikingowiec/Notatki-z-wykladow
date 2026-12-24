"""Notatki na żywo: w trakcie nagrywania zamknięte fragmenty wykładu (po zmianie slajdu albo co kilka minut)
od razu trafiają do modelu AI, a notes.md aktualizuje się na bieżąco.

W chmurze aktualizacje są rzadsze i większe (kilka fragmentów jednym zapytaniem), żeby nie mnożyć kosztu. Gdy zniknie
internet, notatki na żywo czekają i same wracają – nagranie i transkrypcja idą dalej.

Po zakończeniu nagrania pełne generowanie korzysta z tej samej pamięci podręcznej (notes_cache.json),
więc liczy już tylko ostatni fragment, fiszki i podsumowanie.
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Callable, Optional

from .notes_pipeline import (MIN_WORDS, assemble_markdown, attach_marks, build_sections, is_blank, lang_key,
                             lecture_lang, load_cache, note_batches, notes_lang, save_cache, section_key, section_note,
                             section_notes)
from .prompts import texts
from .ai_tasks import Meter, check_ready, code_of, context, error_text, is_cloud, merge_usage
from .storage import Lecture
from .i18n import tr

log = logging.getLogger(__name__)

# chmura
CLOUD_MIN_WORDS = 900        # aktualizacja, gdy zbierze się tyle słów (ok. 7 min mowy)…
CLOUD_FIRST_WORDS = 300      # …pierwsza szybciej, żeby było widać, że działa
CLOUD_MAX_WAIT = 600.0       # …albo gdy najstarszy fragment czeka tyle sekund
PAUSE_S, PAUSE_MAX_S = 30.0, 300.0     # przerwy między próbami, gdy chmura nie odpowiada
# tych błędów nie naprawi czekanie w trakcie wykładu – notatki powstaną po nagraniu
GIVE_UP = ("auth", "funds", "plan_limit", "plan_off", "consent", "region", "model")
MAX_FAILS = 3                # tyle nieudanych prób tego samego zapytania (poza brakiem internetu) i koniec na to nagranie

LIVE_HEADING = "Na żywo – ostatnie minuty (transkrypcja)"   # i18n: nie – nagłówek w treści notatki


class _Paused(Exception):
    """Chmura chwilowo niedostępna (powód jako tekst)."""


class LiveNotes:
    def __init__(self, lecture: Lecture, settings, on_update: Optional[Callable[[], None]] = None,
                 on_status: Optional[Callable[[str], None]] = None, interval: float = 15.0):
        self.lecture = lecture
        self.s = settings
        self.llm = None              # silnik, model i kontekst ustala _run (w wątku – błąd AI nie rusza nagrywania)
        self.model = ""
        self.ctx = 8192
        self.on_update = on_update or (lambda: None)
        self.on_status = on_status or (lambda m: None)
        self.interval = interval
        self.cache: dict = load_cache(lecture)
        self.done_sections = 0
        self.open_text = ""          # transkrypcja fragmentu, który jeszcze trwa (do pytań na żywo)
        self.open_start = 0.0
        self.busy = False
        self.available = False
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._usage0 = list(lecture.meta.ai_usage or [])      # zużycie sprzed tego nagrania
        self._skip: set[str] = set()     # fragmenty odrzucone przez filtr treści (chmura) – nie pytaj znowu
        self._request = ""               # klucz pierwszego fragmentu wysyłanego teraz zapytania (chmura)
        self._pending_since = 0.0        # od kiedy czeka najstarszy fragment (chmura)

    def start(self):
        self._thread = threading.Thread(target=self._run, name="LiveNotes", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 5.0):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout)

    # ------------------------------------------------------------------
    def _run(self):
        from .ai import get_llm
        try:
            c, main = get_llm(self.s, "live"), get_llm(self.s, "notes").model
            self.llm, self.model, self.ctx = Meter(c.backend), c.model, c.num_ctx
            if is_cloud(self.llm):
                self._run_cloud()
                return
            ok, why = self.llm.status()
        except Exception as e:  # noqa: BLE001 – AI niedostępne; nagrywanie idzie dalej
            log.warning("Notatki na żywo: %s", e)
            ok, why = False, str(e)
        if not ok:
            self.on_status(tr("Notatki na żywo wyłączone: Ollama nie działa. Notatki powstaną po zakończeniu.")
                           if self.llm is not None and self.llm.kind == "ollama" else
                           tr("Notatki na żywo wyłączone: {why} Notatki powstaną po zakończeniu.", why=why))
            return
        if self.llm.is_local and not self.llm.has_model(self.model):
            if self.model != main and self.llm.has_model(main):
                self.model = main            # brak lżejszego modelu – używamy głównego
            else:
                self.on_status(tr("Notatki na żywo wyłączone: model AI nie jest pobrany (Ustawienia → AI)."))
                return
        self.available = True
        self.on_status(tr("Notatki na żywo: czekam na pierwszy pełny fragment (zmiana slajdu albo kilka minut mowy)."))
        while not self._stop.wait(self.interval):
            try:
                self.step()
            except Exception as e:  # noqa: BLE001
                if self._stop.is_set():
                    break
                log.exception("live notes")
                self.on_status(tr("Notatki na żywo: błąd ({e}) – spróbuję ponownie.", e=e))

    def _run_cloud(self):
        """Chmura: pętla, która przeżywa brak internetu. Stan „wstrzymane” ogłasza raz, a nie przy każdej próbie.
        Inny błąd, który wraca przy tym samym zapytaniu, wyłącza notatki na żywo do końca nagrania."""
        pause, paused = 0.0, False
        failed, fails = "", 0            # zapytanie, które się nie udaje, i liczba prób
        waiting = tr("Notatki na żywo: czekam na pierwszy pełny fragment (zmiana slajdu albo kilka minut mowy).")
        while True:
            try:
                if not self.available:
                    ok, why = self.llm.status()
                    if not ok:
                        check_ready(self.llm, self.s)          # brak zgody albo logowania – nie ma na co czekać
                        raise _Paused(why)
                    self.available = True
                    self.on_status(tr("Notatki na żywo: wznowione.") if paused else waiting)
                self._request = ""
                self.step_cloud()
                pause, paused, failed, fails = 0.0, False, "", 0
            except Exception as e:  # noqa: BLE001 – żaden błąd AI nie może ruszyć nagrywania
                if self._stop.is_set():
                    return
                code = code_of(e)
                if code in GIVE_UP:
                    self.available = False
                    self._stopped(e)
                    return
                if not code and not isinstance(e, _Paused):
                    log.exception("live notes")
                lasting = code != "offline" and not isinstance(e, _Paused)
                if lasting:
                    fails = fails + 1 if fails and self._request == failed else 1
                    failed = self._request
                    log.warning("Notatki na żywo: błąd „%s”, próba %d z %d", code or type(e).__name__, fails, MAX_FAILS)
                    if fails >= MAX_FAILS:
                        self._stopped(e)
                        return
                self.available = False
                pause = min(PAUSE_MAX_S, max(PAUSE_S, pause * 2))
                if not paused:
                    self.on_status(tr("Notatki na żywo: AI nie odpowiada, próbuję ponownie. Nagranie trwa dalej.") if lasting
                                   else tr("Notatki na żywo wstrzymane: {why} Nagranie trwa dalej, a notatki na żywo wrócą, "
                                           "gdy AI znów odpowie.", why=error_text(e)))
                paused = True
            finally:
                self._count_usage()
            if self._stop.wait(pause or self.interval):
                return

    def _stopped(self, e: BaseException) -> None:
        """Koniec notatek na żywo w tym nagraniu – jeden komunikat; nagranie i transkrypcja idą dalej."""
        self.available = False
        self.on_status(tr("Notatki na żywo wstrzymane do końca nagrania: {why} Nagranie i transkrypcja trwają dalej, "
                          "a notatki zrobisz po wykładzie.", why=error_text(e)))

    def _count_usage(self) -> None:
        self.lecture.meta.ai_usage = merge_usage(self._usage0, self.llm.usage())   # meta.json zapisuje sesja

    def step_cloud(self, final: bool = False) -> bool:
        """Jeden przebieg w chmurze: zaległe fragmenty jednym zapytaniem, gdy zbierze się ich dość."""
        got = self._sections()
        if got is None:
            return False
        sections, src, lang, lk = got
        closed = sections if final else sections[:-1]
        if closed and not final and sections[-1].words < MIN_WORDS:
            closed = closed[:-1]        # krótki trwający fragment może się jeszcze dokleić do poprzedniego
        keys = [section_key(s, self.model, lk) for s in closed]
        todo = [(i, s) for i, (s, k) in enumerate(zip(closed, keys), 1)
                if k not in self.cache and k not in self._skip and not is_blank(s)]
        if not todo:
            self._pending_since = 0.0
            return False
        now = time.monotonic()
        self._pending_since = self._pending_since or now
        enough = CLOUD_MIN_WORDS if self.cache else CLOUD_FIRST_WORDS
        if not final and sum(s.words for _i, s in todo) < enough and now - self._pending_since < CLOUD_MAX_WAIT:
            return False
        ctx = context(self.llm, self.model, self.ctx)
        title, subject = self.lecture.meta.title, self.lecture.meta.subject
        for batch in note_batches(todo, ctx):
            if self._stop.is_set():
                break
            self.busy, self._request = True, keys[batch[0][0] - 1]
            self.on_status(tr("Notatki na żywo: piszę fragment {i}…", i=batch[0][0]))
            try:
                found, _refusal = section_notes(self.llm, self.model, batch, 0, title, subject, ctx, self._stop, lang, src)
            finally:
                self.busy = False
            for i, _s in batch:
                if i in found:
                    self.cache[keys[i - 1]] = found[i]
                else:
                    self._skip.add(keys[i - 1])
            save_cache(self.lecture, self.cache)
            self._write(closed, lang, lk)
        self._pending_since = 0.0
        self._report(closed, lk)
        return True

    def _sections(self):
        """(fragmenty, język wykładu, język notatek, klucz języka) albo None, gdy nic jeszcze nie ma. Zapamiętuje też
        tekst trwającego fragmentu (do pytań na żywo)."""
        segs = self.lecture.load_segments()
        if not segs:
            return None
        sections = build_sections(segs, self.lecture.load_slides(), segs[-1]["end"])
        attach_marks(sections, self.lecture.load_marks())
        src, lang = lecture_lang(self.lecture), notes_lang(self.lecture)   # język wykładu i notatek
        if sections:
            with self._lock:
                self.open_text, self.open_start = sections[-1].text, sections[-1].start
        return sections, src, lang, lang_key(lang, src)

    def _report(self, closed, lk: str) -> None:
        self.done_sections = sum(1 for s in closed if section_key(s, self.model, lk) in self.cache)
        self.on_status(tr("Notatki na żywo: gotowe fragmenty – {done_sections}. Następny po zmianie slajdu albo po "
                          "kilku minutach.", done_sections=self.done_sections))
        self.on_update()

    def step(self, final: bool = False) -> bool:
        """Jeden przebieg: zrób notatki dla nowych zamkniętych fragmentów. Zwraca True, gdy coś dopisano."""
        got = self._sections()
        if got is None:
            return False
        sections, src, lang, lk = got
        closed = sections if final else sections[:-1]
        changed = False
        title, subject = self.lecture.meta.title, self.lecture.meta.subject
        for i, sec in enumerate(closed, 1):
            if self._stop.is_set():
                break
            key = section_key(sec, self.model, lk)
            if key in self.cache:
                continue
            self.busy = True
            self.on_status(tr("Notatki na żywo: piszę fragment {i}…", i=i))
            try:
                note = section_note(self.llm, self.model, sec, i, 0, title, subject, self.ctx,
                                    cancel=self._stop, keep_alive="30m", lang=lang, src=src)
            finally:
                self.busy = False
            self.cache[key] = note
            save_cache(self.lecture, self.cache)
            changed = True
            self._write(closed, lang, lk)
        if changed:
            self._count_usage()
            self._report(closed, lk)
        return changed

    def _write(self, closed, lang: str, lk: str):
        notes = [self.cache.get(section_key(s, self.model, lk), "") for s in closed]
        md = assemble_markdown(self.lecture, closed, notes, texts(lang).live_banner, marks=self.lecture.load_marks())
        tmp = self.lecture.notes_path.with_suffix(".tmp")
        tmp.write_text(md, encoding="utf-8")
        tmp.replace(self.lecture.notes_path)

    # ------------------------------------------------------------------
    def qa_markdown(self) -> str:
        """Źródło dla pytań w trakcie wykładu: gotowe notatki + transkrypcja trwającego fragmentu."""
        md = self.lecture.read_text(self.lecture.notes_path) if self.lecture.notes_path.exists() else \
            f"# {self.lecture.meta.title}\n"
        with self._lock:
            text = self.open_text
        if not text:
            segs = self.lecture.load_segments()
            text = " ".join(s["text"] for s in segs[-60:])
        if text:
            from .storage import fmt_time
            md += f"\n\n## {LIVE_HEADING}\n*{fmt_time(self.open_start)}–teraz*\n\n{text}\n"  # i18n: nie
        return md
