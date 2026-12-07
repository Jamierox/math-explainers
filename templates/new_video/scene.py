"""Video NN: <title>.

Copy this folder to videos/NN_topic, then fill in the scenes and list them in SCENES.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np  # noqa: F401
from manim import *  # noqa: F401,F403

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from toolkit.narrated_scene import NarratedScene  # noqa: E402
from toolkit.style import INK, DIM, BLUE, YELLOW  # noqa: E402,F401
from toolkit.components import T, title_card, end_card  # noqa: E402


class Hook(NarratedScene):
    def construct(self):
        with self.say("Start with an everyday object and the question nobody asks about it.") as line:
            q = T("?", 120, YELLOW)
            self.play(FadeIn(q, scale=0.5), run_time=line.duration * 0.4)
        with self.say("Then name the video.") as line:
            title = title_card("Video Title", "the one-line promise")
            self.play(FadeOut(q), FadeIn(title, shift=DOWN * 0.3))
        self.play(FadeOut(title))


class Outro(NarratedScene):
    def construct(self):
        with self.say("Close by tying the idea back to the everyday object.") as line:
            self.play(FadeIn(end_card(), shift=UP * 0.3))
        self.wait(3)


SCENES = ["Hook", "Outro"]
