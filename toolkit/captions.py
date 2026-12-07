"""Burned-in, word-by-word captions for Shorts / Reels.

A line of narration is split into short chunks (2-4 words, breaking at
punctuation). Chunks and the words inside them are timed in proportion to
their length, with extra weight for pauses at commas and full stops, so the
highlighted word tracks the voice closely enough for muted viewing.
"""
from __future__ import annotations

import re

from manim import BLACK, BOLD, VGroup, Text, RIGHT

from .style import FONT, YELLOW, CAPTION_Y, V_FRAME_W

PAUSE = {",": 3, ";": 4, ":": 4, ".": 7, "?": 7, "!": 7, "…": 7}


def _weight(word: str) -> float:
    w = len(re.sub(r"[^\w]", "", word)) + 2.0
    return w + PAUSE.get(word[-1], 0)


def chunk_words(words: list[str], max_words=3, max_chars=16) -> list[list[str]]:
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

    def __init__(self, text: str, duration: float, font_size=52, y=CAPTION_Y,
                 max_width=V_FRAME_W - 1.6, x=-0.3, **kw):
        super().__init__(**kw)
        words = text.split()
        chunks = chunk_words(words)
        total = sum(_weight(w) for w in words)
        span = duration * 0.97
        # (start_time, chunk_index, word_index_in_chunk)
        self.schedule = []
        t = 0.0
        for ci, ch in enumerate(chunks):
            for wi, w in enumerate(ch):
                self.schedule.append((t, ci, wi))
                t += span * _weight(w) / total
        # Every frame is built up front and stays in the group; only visibility changes.
        # (Swapping submobjects mid-animation leaves ghosts, because Manim snapshots
        # a group's family when each animation starts.)
        self.frames = {}
        for ci, ch in enumerate(chunks):
            for wi in range(len(ch)):
                g = VGroup(*[
                    Text(w, font=FONT, weight=BOLD, font_size=font_size,
                         color=YELLOW if i == wi else "#ffffff")
                    for i, w in enumerate(ch)
                ]).arrange(RIGHT, buff=0.22, aligned_edge=[0, -1, 0])
                for m in g:
                    m.set_stroke(BLACK, width=8, background=True)
                if g.width > max_width:
                    g.scale_to_fit_width(max_width)
                g.move_to([x, y, 0])
                self.frames[(ci, wi)] = g
                _visible(g, False)
                self.add(g)
        self.t = 0.0
        self.key = None
        self._show(self.schedule[0][1:])
        self.add_updater(self._tick)  # time-based (takes dt) so wait() keeps rendering frames

    def _show(self, key):
        if key != self.key:
            if self.key is not None:
                _visible(self.frames[self.key], False)
            _visible(self.frames[key], True)
            self.key = key

    def _tick(self, mob, dt):
        self.t += dt
        key = self.schedule[0][1:]
        for start, ci, wi in self.schedule:
            if start <= self.t:
                key = (ci, wi)
            else:
                break
        self._show(key)


def _visible(group: VGroup, on: bool):
    a = 1.0 if on else 0.0
    for m in group:
        m.set_fill(opacity=a)
        m.set_stroke(opacity=a, background=True)
