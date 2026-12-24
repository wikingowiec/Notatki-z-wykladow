"""Pomiar czasu kolejnych kroków (do logu) – lekki moduł bez zależności, do użycia także w wątku UI."""
from __future__ import annotations

import logging
import time

log = logging.getLogger("czasy")


class StepTimer:
    """Czasy kolejnych kroków do logu: „Start nagrywania: meta.json 3 ms, engine_for 5 ms, … (razem 120 ms)”."""

    def __init__(self, title: str):
        self.title = title
        self.t0 = self.last = time.perf_counter()
        self.parts: list[str] = []

    def step(self, name: str) -> None:
        now = time.perf_counter()
        self.parts.append(f"{name} {1000 * (now - self.last):.0f} ms")
        self.last = now

    def done(self) -> float:
        total = time.perf_counter() - self.t0
        log.info("%s: %s (razem %.0f ms)", self.title, ", ".join(self.parts), 1000 * total)
        return total


# ---------------------------------------------------------------------------------------------------------------------
# Szacunki czasu zadań AI. Lokalnie i w chmurze czas rozkłada się zupełnie inaczej: lokalnie prawie wszystko zajmuje
# pisanie notatek po kolei, w chmurze fragmenty idą równolegle, a podsumowanie (jedna długa odpowiedź) waży dużo więcej.
# ---------------------------------------------------------------------------------------------------------------------
# lokalnie: stałe części paska (jak przed 2.4)
LOCAL_NOTES = {"slides": (0.01, 0.15), "notes": (0.15, 0.55), "titles": (0.555, 0.555), "marks": (0.56, 0.56),
               "exam": (0.58, 0.58), "topics": (0.59, 0.59), "cards": (0.60, 0.85), "summary": (0.86, 0.92),
               "save": (0.97, 0.97)}
# chmura: orientacyjne czasy jednego zapytania w sekundach (szybki start odpowiedzi, ok. 80–100 tokenów/s)
CLOUD_SLIDE_S, CLOUD_NOTE_S, CLOUD_NOTE_WORD_S, CLOUD_CARDS_S = 7.0, 6.0, 0.012, 7.0
CLOUD_SMALL_S, CLOUD_SUMMARY_S = 5.0, 22.0
CLOUD_EXAM_Q_S, CLOUD_SOLVE_Q_S = 2.4, 1.6          # na pytanie w partii


def rounds(n: int, parallel: int) -> int:
    """Ile kolejek zajmie n zapytań, gdy naraz idzie `parallel`."""
    return -(-n // max(1, parallel))


def cloud_notes(parallel: int, slides: int, batches: int, words: int, marks: int, titles: bool,
                card_calls: int) -> dict[str, tuple[float, float]]:
    """Części paska postępu notatek w chmurze, proporcjonalne do przewidywanego czasu kroków (0..0,99)."""
    per_batch = CLOUD_NOTE_S + CLOUD_NOTE_WORD_S * words / max(1, batches)
    secs = {"slides": rounds(slides, parallel) * CLOUD_SLIDE_S, "notes": rounds(batches, parallel) * per_batch,
            "titles": CLOUD_SMALL_S if titles else 0.0, "marks": rounds(marks + 1, parallel) * CLOUD_SMALL_S,
            "topics": CLOUD_SMALL_S, "cards": rounds(card_calls, parallel) * CLOUD_CARDS_S,
            "summary": CLOUD_SUMMARY_S, "save": 0.5}
    total, at, out = sum(secs.values()), 0.0, {}
    for k, s in secs.items():
        out[k] = (0.99 * at / total, 0.99 * (at + s) / total)
        at += s
    out["exam"] = out["marks"]
    return out


class Eta:
    """Ile zostało przy pracy partiami w chmurze: najpierw szacunek, potem zmierzone tempo (partie idą równolegle,
    więc liczy się tempo całości, a nie czas jednej partii)."""

    def __init__(self, total: int, first_guess_s: float):
        self.total, self.guess, self.t0 = max(1, total), first_guess_s, time.monotonic()

    def left(self, done: int) -> float:
        el = time.monotonic() - self.t0
        if done <= 0:
            return max(5.0, self.guess - el)
        measured = el / done * (self.total - done)
        trust = min(1.0, done / self.total * 2)          # od połowy pracy liczy się tylko pomiar
        return max(0.0, trust * measured + (1 - trust) * self.guess * (1 - done / self.total))


def cloud_batches_s(items: int, per_batch: int, parallel: int, per_item_s: float) -> float:
    """Szacowany czas pracy partiami (egzamin, test) w chmurze."""
    return rounds(rounds(items, per_batch), parallel) * (4.0 + per_item_s * min(items, per_batch))
