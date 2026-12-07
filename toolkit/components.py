"""Reusable visual pieces shared across videos."""
from __future__ import annotations

import numpy as np
from manim import (
    DOWN, UP, LEFT, RIGHT, ORIGIN,
    VGroup, Text, MathTex, Square, RoundedRectangle, Line, Arrow, ImageMobject,
    FadeIn, FadeOut, Write, LaggedStart, GrowFromCenter,
)
from manim.constants import RESAMPLING_ALGORITHMS

from .style import FONT, INK, DIM, BLUE, YELLOW, CHANNEL_NAME, TAGLINE


def T(text: str, size: float = 36, color=INK, **kw) -> Text:
    """Channel-standard text."""
    return Text(text, font=FONT, font_size=size, color=color, **kw)


def pixel_image(arr: np.ndarray, height: float) -> ImageMobject:
    """Show a small array (H x W grayscale 0-255, or H x W x 3) with crisp, blocky pixels."""
    a = np.asarray(np.clip(arr, 0, 255), dtype=np.uint8)
    if a.ndim == 2:
        a = np.stack([a] * 3, axis=-1)
    img = ImageMobject(a)
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return img


def number_grid(values: np.ndarray, cell: float = 0.6, fmt="{:d}", font_size=18,
                fill_fn=None, text_color_fn=None, tex: bool = False) -> VGroup:
    """Grid of squares with a number in each. fill_fn(v) -> (color, opacity)."""
    rows, cols = values.shape
    cells = VGroup()
    for r in range(rows):
        for c in range(cols):
            v = values[r, c]
            sq = Square(side_length=cell, stroke_width=1, stroke_color=DIM)
            if fill_fn:
                col, op = fill_fn(v)
                sq.set_fill(col, op)
            tc = text_color_fn(v) if text_color_fn else INK
            label = fmt.format(int(round(v))) if "d" in fmt else fmt.format(v)
            if tex:
                num = MathTex(label, font_size=font_size * 1.5, color=tc)
            else:
                num = Text(label.replace("-", "−"), font=FONT, font_size=font_size, color=tc)
            num.move_to(sq)
            g = VGroup(sq, num)
            g.move_to(np.array([c * cell, -r * cell, 0]))
            cells.add(g)
    cells.move_to(ORIGIN)
    return cells


def gray_fill(v):
    """fill_fn for pixel values: the square is painted with the pixel's own brightness."""
    g = int(np.clip(v, 0, 255))
    return (f"#{g:02x}{g:02x}{g:02x}", 1.0)


def contrast_text(v):
    return "#111111" if v > 140 else INK


def title_card(title: str, subtitle: str | None = None) -> VGroup:
    t = T(title, 54)
    g = VGroup(t)
    if subtitle:
        s = T(subtitle, 28, DIM).next_to(t, DOWN, buff=0.35)
        g.add(s)
    underline = Line(LEFT, RIGHT, color=BLUE, stroke_width=3)
    underline.set_width(t.width * 0.6).next_to(t, DOWN, buff=0.15)
    g.add(underline)
    if subtitle:
        g[1].next_to(underline, DOWN, buff=0.3)
    return g


def end_card() -> VGroup:
    name = T(CHANNEL_NAME, 60)
    tag = T(TAGLINE, 28, DIM).next_to(name, DOWN, buff=0.3)
    sub = RoundedRectangle(width=3.6, height=0.8, corner_radius=0.2,
                           fill_color="#cc2222", fill_opacity=1, stroke_width=0)
    sub_t = T("SUBSCRIBE", 30, "#ffffff").move_to(sub)
    btn = VGroup(sub, sub_t).next_to(tag, DOWN, buff=0.8)
    return VGroup(name, tag, btn)


def pipeline(steps: list[str], color=BLUE, size=26) -> VGroup:
    """Boxes joined by arrows, left to right."""
    boxes = VGroup()
    for s in steps:
        t = T(s, size)
        b = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.5, corner_radius=0.15,
                             stroke_color=color, stroke_width=2)
        boxes.add(VGroup(b, t.move_to(b)))
    boxes.arrange(RIGHT, buff=0.7)
    arrows = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.1,
                            stroke_width=3, color=DIM, max_tip_length_to_length_ratio=0.3)
                      for i in range(len(boxes) - 1)])
    return VGroup(boxes, arrows)
