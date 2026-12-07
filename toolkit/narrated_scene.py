"""NarratedScene: keeps animation in step with the voiceover.

    with self.say("A photo is just a grid of numbers.") as line:
        self.play(Create(grid), run_time=line.duration * 0.6)
    # on exit the scene waits until the line has finished (plus a small pause)

Audio is attached with Scene.add_sound, so Manim muxes it into the scene's MP4.
Set NARRATION=off to render silently (fast layout passes).
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass

from manim import Scene

from .style import BG, apply_defaults
from .voice import synth

NARRATION_ON = os.environ.get("NARRATION", "on") != "off"
WORDS_PER_SEC = 2.6  # used to estimate timing when narration is off


@dataclass
class Line:
    text: str
    duration: float
    start: float
    scene: Scene
    word_starts: list[float] | None = None  # when each word is spoken, from the line's start

    @property
    def elapsed(self) -> float:
        return self.scene.time - self.start

    @property
    def remaining(self) -> float:
        return max(self.duration - self.elapsed, 0.0)


class NarratedScene(Scene):
    gap = 0.35        # breathing room after each line
    captions = False  # burned-in word-by-word captions (for Shorts / Reels)

    def setup(self):
        apply_defaults()
        self.camera.background_color = BG

    @contextmanager
    def say(self, text: str, gap: float | None = None):
        text = " ".join(text.split())
        starts = None
        if NARRATION_ON:
            clip = synth(text)
            dur, starts = clip.duration, clip.word_starts
            self.add_sound(str(clip.path))
        else:
            dur = len(text.split()) / WORDS_PER_SEC
        line = Line(text, dur, self.time, self, starts)
        cap = None
        if self.captions:
            from .captions import CaptionTrack
            t0 = self.time
            cap = CaptionTrack(text, dur, starts, clock=lambda: self.time - t0)
            self.add_foreground_mobject(cap)
        yield line
        pad = self.gap if gap is None else gap
        if os.environ.get("NARRATION_LOG"):
            print(f"[line] {type(self).__name__} t={line.start:6.2f} speech={line.duration:5.2f} "
                  f"block={line.elapsed:5.2f} overrun={line.elapsed - line.duration:+5.2f} | {text[:40]}")
        left = line.duration + pad - line.elapsed
        if left > 1 / 60:
            self.wait(left)
        if cap is not None:
            self.remove_foreground_mobject(cap)
            self.remove(cap)
