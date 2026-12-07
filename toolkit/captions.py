"""Burned-in, word-by-word captions for Shorts / Reels.

A line of narration is split into short phrases (up to 4 words, breaking at
punctuation). When the voice clip carries word timings (see voice.py) each
phrase appears, and each word lights up, exactly when it is spoken; otherwise
timing is estimated from word length, with extra weight for pauses.
"""
from __future__ import annotations

import re

from manim import BLACK, VGroup, Tex

from .style import YELLOW, INK, CAPTION_Y, V_FRAME_W

_TEX_ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
            "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "…": r"\ldots{}"}


def _tex_word(w: str) -> str:
    return r"\textbf{" + "".join(_TEX_ESC.get(ch, ch) for ch in w) + "}"

PAUSE = {",": 3, ";": 4, ":": 4, ".": 7, "?": 7, "!": 7, "…": 7}


def _weight(word: str) -> float:
    w = len(re.sub(r"[^\w]", "", word)) + 2.0
    return w + PAUSE.get(word[-1], 0)


def chunk_words(words: list[str], max_words=4, max_chars=22) -> list[list[str]]:
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if (len(cur) >= max_words or sum(len(x) + 1 for x in cur) >= max_chars
                or w[-1] in PAUSE):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


class CaptionTrack(VGroup):
    """Shows the right chunk/word as time passes. Add it to the scene when the line starts."""

    def __init__(self, text: str, duration: float, word_starts: list[float] | None = None,
                 font_size=46, y=CAPTION_Y, max_width=V_FRAME_W - 1.0, x=0.0, clock=None, **kw):
        super().__init__(**kw)
        words = text.split()
        chunks = chunk_words(words)
        if word_starts is None or len(word_starts) != len(words):
            # estimate: share the clip out in proportion to word length
            total = sum(_weight(w) for w in words)
            word_starts, t = [], 0.0
            for w in words:
                word_starts.append(t)
                t += duration * 0.97 * _weight(w) / total
        # (start_time, chunk_index, word_index_in_chunk)
        self.schedule = []
        i = 0
        for ci, ch in enumerate(chunks):
            for wi in range(len(ch)):
                self.schedule.append((max(0.0, word_starts[i] - 0.04), ci, wi))
                i += 1
        # Every frame is built up front and stays in the group; only visibility changes.
        # (Swapping submobjects mid-animation leaves ghosts, because Manim snapshots
        # a group's family when each animation starts.)
        self.frames = {}
        for ci, ch in enumerate(chunks):
            for wi in range(len(ch)):
                # One Tex per chunk: LaTeX sets every word on the same baseline. Invisible
                # brackets at both ends give every chunk the same height, so the
                # baseline doesn't jump between chunks and centring stays exact.
                g = Tex(r"\textbf{(}", *[_tex_word(w) for w in ch], r"\textbf{)}", arg_separator=" ",
                        font_size=font_size, color=INK)
                g[wi + 1].set_color(YELLOW)
                g.set_stroke(BLACK, width=5, background=True)
                for bracket in (g[0], g[-1]):
                    bracket.set_fill(opacity=0).set_stroke(opacity=0, background=True)
                if g.width > max_width:
                    g.scale_to_fit_width(max_width)
                g.move_to([x, y, 0])
                self.frames[(ci, wi)] = g
                _visible(g, False)
                self.add(g)
        # `clock()` gives seconds since the line started. Pass the scene's own clock:
        # summing per-frame dt drops a frame at every play()/wait() and drifts late.
        self.clock = clock
        self.t = 0.0
        self.key = None
        # when each phrase first appears, so a new phrase can fade in softly
        self.chunk_start = {}
        for start, ci, wi in self.schedule:
            self.chunk_start.setdefault(ci, start)
        self._show(self.schedule[0][1:])
        self.add_updater(self._tick)  # time-based (takes dt) so wait() keeps rendering frames

    FADE = 0.15

    def _show(self, key):
        a = min(1.0, max(0.0, (self.t - self.chunk_start[key[0]]) / self.FADE + 0.25))
        if key != self.key:
            if self.key is not None:
                _visible(self.frames[self.key], 0.0)
            self.key = key
        _visible(self.frames[key], a)

    def _tick(self, mob, dt):
        self.t = self.clock() if self.clock else self.t + dt
        key = self.schedule[0][1:]
        for start, ci, wi in self.schedule:
            if start <= self.t:
                key = (ci, wi)
            else:
                break
        self._show(key)


def _visible(group: VGroup, a: float):
    a = float(a)
    for m in VGroup(*group[1:-1]).family_members_with_points():
        m.set_fill(opacity=a)
        m.set_stroke(opacity=a, background=True)
