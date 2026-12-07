"""Video 01: How your phone shrinks a photo 10x without you noticing (JPEG).

Render one section:   manim -ql scene.py Hook
Render everything:    ./render.sh            (see README)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import *  # noqa: F401,F403

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from toolkit.narrated_scene import NarratedScene  # noqa: E402
from toolkit.style import BG, INK, DIM, BLUE, TEAL, YELLOW, RED, GREEN, WAVE_COLORS  # noqa: E402
from toolkit.components import (  # noqa: E402
    T, pixel_image, number_grid, gray_fill, contrast_text, title_card, end_card, pipeline,
)
import jpeg_math as J  # noqa: E402

PHOTO = J.make_photo()
LUMA = np.round(J.luma(PHOTO))
BLOCK = J.demo_block(PHOTO)
COEF = J.dct2(BLOCK)
QCOEF = J.quantize(COEF, 50)
ROW_IDX = 3
ROW = BLOCK[ROW_IDX]
ROW_COEF = J.dct1(ROW)
NORM = np.array([np.sqrt(1 / 8)] + [np.sqrt(2 / 8)] * 7)


def tile_img(arr_pm1: np.ndarray, height: float) -> ImageMobject:
    """Basis pattern (-1..1) as a crisp grayscale image."""
    return pixel_image(127.5 + 127.5 * arr_pm1 / np.abs(arr_pm1).max(), height)


def framed(mob: Mobject, color=DIM, buff=0.0, width=2) -> VGroup:
    return SurroundingRectangle(mob, buff=buff, color=color, stroke_width=width)


# ---------------------------------------------------------------------------
class Hook(NarratedScene):
    def construct(self):
        phone = RoundedRectangle(width=7.4, height=4.6, corner_radius=0.45, stroke_color=INK, stroke_width=4)
        lens = Circle(radius=0.12, color=DIM).move_to(phone.get_right() + LEFT * 0.35)
        photo = ImageMobject(PHOTO)
        photo.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        photo.height = 4.0
        photo.move_to(phone).shift(LEFT * 0.15)
        device = Group(phone, lens, photo).shift(UP * 0.6)

        with self.say("Take a photo with your phone. The camera captures about twelve million pixels, "
                      "and each one stores three numbers: how much red, green, and blue.") as l:
            self.play(Create(phone), FadeIn(lens), run_time=1.2)
            flash = Rectangle(width=14.5, height=8.5, fill_color=WHITE, fill_opacity=1, stroke_width=0)
            self.add(photo)
            self.play(FadeOut(flash, run_time=0.6))
            txt = T("12,000,000 pixels  ×  3 numbers", 34).next_to(phone, DOWN, buff=0.5)
            self.play(Write(txt), run_time=max(1.0, l.remaining - 0.5))

        raw = Rectangle(width=7.5, height=0.55, fill_color=RED, fill_opacity=0.85, stroke_width=0)
        jpg = Rectangle(width=7.5 * 3 / 36, height=0.55, fill_color=TEAL, fill_opacity=0.95, stroke_width=0)
        bars = VGroup(raw, jpg).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(DOWN * 0.3 + LEFT * 0.2)
        raw_l = T("raw", 30).next_to(raw, LEFT, buff=0.3)
        jpg_l = T("JPEG", 30).next_to(jpg, LEFT, buff=0.3)
        raw_v = T("≈ 36 MB", 30, RED).next_to(raw, RIGHT, buff=0.25).shift(LEFT * 1.6 + UP * 0.6)
        jpg_v = T("≈ 3 MB", 30, TEAL).next_to(jpg, RIGHT, buff=0.3)
        raw_l.align_to(jpg_l, RIGHT)

        with self.say("That's roughly thirty-six megabytes of raw numbers. Yet the file saved to your gallery "
                      "is around three. Over ninety percent of the data is just... gone. And you can't tell.") as l:
            self.play(device.animate.scale(0.45).to_edge(UP, buff=0.4), FadeOut(txt), run_time=1.0)
            self.play(GrowFromEdge(raw, LEFT), FadeIn(raw_l), run_time=1.0)
            raw_v.next_to(raw, UP, buff=0.15).align_to(raw, RIGHT)
            self.play(FadeIn(raw_v), run_time=0.5)
            self.wait(max(0, l.remaining * 0.35))
            self.play(GrowFromEdge(jpg, LEFT), FadeIn(jpg_l), FadeIn(jpg_v), run_time=1.0)
            gone = Rectangle(width=7.5 - jpg.width, height=0.55, stroke_color=RED, stroke_width=2,
                             fill_opacity=0).next_to(jpg, RIGHT, buff=0)
            q = T("?", 40, RED).move_to(gone)
            self.play(Create(gone), FadeIn(q), jpg_v.animate.next_to(gone, RIGHT, buff=0.3), run_time=1.0)

        with self.say("Where did it go? The answer is one of the loveliest ideas in mathematics: "
                      "any picture can be rewritten as a sum of waves.") as l:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
            waves = VGroup(*[
                FunctionGraph(lambda x, k=k: 0.5 * np.cos((k + 1) * 0.9 * x + k), x_range=[-6.5, 6.5],
                              color=WAVE_COLORS[k], stroke_width=3).shift(DOWN * (1.4 - 0.55 * k) + DOWN * 0.4)
                for k in range(5)
            ])
            self.play(LaggedStart(*[Create(w) for w in waves], lag_ratio=0.15), run_time=2.0)
            title = title_card("The Math Hiding in Every Photo", "how JPEG works").to_edge(UP, buff=0.8)
            self.play(FadeIn(title, shift=DOWN * 0.3), waves.animate.set_stroke(opacity=0.35), run_time=1.2)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------------------------------------------------------------------------
class PixelsAreNumbers(NarratedScene):
    def construct(self):
        H = 6.0
        ps = H / PHOTO.shape[0]
        photo = pixel_image(PHOTO, H)
        br, bc = J.BLOCK_RC
        tl = photo.get_corner(UL)
        block_center = tl + np.array([(bc + 4) * ps, -(br + 4) * ps, 0])

        # 3x3 blocks of context around the demo block
        r0, c0 = br - 8, bc - 8
        crop_rgb = PHOTO[r0:r0 + 24, c0:c0 + 24]
        crop_gray = LUMA[r0:r0 + 24, c0:c0 + 24]
        CROP_H = 6.0
        k = (CROP_H / 24) / ps  # zoom factor that makes photo pixels match crop pixels

        with self.say("First, what is a picture, really? Zoom in far enough, and it's a grid of tiny coloured squares.") as l:
            self.play(FadeIn(photo), run_time=0.8)
            box = Square(side_length=8 * ps, color=YELLOW, stroke_width=3).move_to(block_center)
            self.play(Create(box), run_time=0.6)
            self.wait(0.4)
            zoom = Group(photo, box)
            self.play(zoom.animate.scale(k, about_point=block_center).shift(-block_center),
                      run_time=max(1.5, l.remaining - 0.6), rate_func=smooth)
            crop = pixel_image(crop_rgb, CROP_H)
            self.add(crop)
            self.remove(photo)
            box_big = box  # now 2 units wide around the centre block

        crop_g = pixel_image(crop_gray, CROP_H)
        with self.say("To keep things simple, we'll look only at brightness, which is the part JPEG treats most carefully. "
                      "Each square becomes a number, from zero for black, up to two hundred and fifty-five for white.") as l:
            self.play(FadeOut(crop), FadeIn(crop_g), run_time=1.5)
            scale = VGroup(*[Square(0.35, stroke_width=0, fill_opacity=1,
                                    fill_color=f"#{v:02x}{v:02x}{v:02x}") for v in range(0, 256, 17)]
                           ).arrange(RIGHT, buff=0).to_edge(DOWN, buff=0.3)
            lo = T("0", 24).next_to(scale, LEFT)
            hi = T("255", 24).next_to(scale, RIGHT)
            self.play(Group(crop_g, box_big).animate.shift(UP * 0.4), FadeIn(scale), FadeIn(lo), FadeIn(hi), run_time=1.2)

        with self.say("JPEG chops the whole image into blocks of eight by eight pixels, and deals with each block entirely on its own.") as l:
            lines = VGroup()
            c = crop_g.get_center()
            for i in (1, 2):
                x = crop_g.get_left()[0] + i * CROP_H / 3
                y = crop_g.get_top()[1] - i * CROP_H / 3
                lines.add(Line([x, crop_g.get_top()[1], 0], [x, crop_g.get_bottom()[1], 0], color=BLUE, stroke_width=3))
                lines.add(Line([crop_g.get_left()[0], y, 0], [crop_g.get_right()[0], y, 0], color=BLUE, stroke_width=3))
            self.play(Create(lines), run_time=1.5)
            self.play(box_big.animate.set_stroke(width=6), run_time=0.6)

        grid = number_grid(BLOCK, cell=0.72, font_size=18, fill_fn=gray_fill, text_color_fn=contrast_text)
        with self.say("So everything we need to understand happens inside this one little grid of sixty-four numbers.") as l:
            centre = crop_g.get_center()
            self.play(FadeOut(lines), FadeOut(scale), FadeOut(lo), FadeOut(hi), run_time=0.5)
            block_img = pixel_image(BLOCK, 2.0).move_to(centre)
            self.add(block_img)
            self.play(FadeOut(crop_g), run_time=0.6)
            self.play(block_img.animate.set(height=8 * 0.72).move_to(ORIGIN),
                      box_big.animate.set(width=8 * 0.72).move_to(ORIGIN), run_time=1.0)
            self.add(grid)
            self.play(FadeOut(block_img), FadeOut(box_big), LaggedStart(*[FadeIn(g[1]) for g in grid], lag_ratio=0.01),
                      run_time=1.2)
        self.play(FadeOut(grid), run_time=0.6)


# ---------------------------------------------------------------------------
def mini_wave(k: int, w=2.6, h=0.5, color=YELLOW) -> VGroup:
    """Small plot of the k-th cosine across the 8-pixel row, with dots at the pixel centres."""
    xs = np.linspace(-0.5, 7.5, 200)
    pts = [np.array([(x + 0.5) / 8 * w - w / 2, J.wave(k, x) * h / 2, 0]) for x in xs]
    curve = VMobject(stroke_color=color, stroke_width=2.5).set_points_smoothly(pts)
    dots = VGroup(*[Dot([(n + 0.5) / 8 * w - w / 2, J.wave(k, n) * h / 2, 0], radius=0.035, color=color)
                    for n in range(8)])
    axis = Line([-w / 2, 0, 0], [w / 2, 0, 0], stroke_color=DIM, stroke_width=1)
    return VGroup(axis, curve, dots)


class WavesBuildRow(NarratedScene):
    def construct(self):
        axes = Axes(x_range=[-0.5, 7.5, 1], y_range=[0, 280, 50], x_length=7.2, y_length=4.4, tips=False,
                    axis_config={"color": DIM, "stroke_width": 2}).to_edge(LEFT, buff=0.7).shift(DOWN * 0.6)
        unit = axes.x_axis.get_unit_size()
        bars = VGroup(*[
            Rectangle(width=unit * 0.78, height=max(axes.y_axis.get_unit_size() * v, 0.01),
                      fill_color=gray_fill(v)[0], fill_opacity=1, stroke_color=DIM, stroke_width=1)
            .move_to(axes.c2p(n, 0), aligned_edge=DOWN)
            for n, v in enumerate(ROW)
        ])
        strip = VGroup(*[Square(0.62, stroke_color=DIM, stroke_width=1, fill_opacity=1, fill_color=gray_fill(v)[0])
                         for v in ROW]).arrange(RIGHT, buff=0).to_edge(UP, buff=0.5).align_to(axes, LEFT).shift(RIGHT * 0.3)
        nums = VGroup(*[T(str(int(v)), 18, contrast_text(v)).move_to(s) for v, s in zip(ROW, strip)])

        with self.say("Let's simplify even further, and take a single row of eight pixels. "
                      "Plotted as heights, it's a jagged little skyline.") as l:
            self.play(LaggedStart(*[FadeIn(s) for s in strip], lag_ratio=0.08), FadeIn(nums), run_time=1.2)
            self.play(Create(axes), run_time=0.8)
            self.play(LaggedStart(*[TransformFromCopy(s, b) for s, b in zip(strip, bars)], lag_ratio=0.08),
                      run_time=max(1.2, l.remaining - 0.3))

        with self.say("Now for the key move. Instead of describing this row pixel by pixel, "
                      "we'll describe it as a mix of cosine waves.") as l:
            self.play(bars.animate.set_fill(opacity=0.35), run_time=1)

        thumbs = VGroup(*[mini_wave(k, color=WAVE_COLORS[k]) for k in range(8)]).arrange(DOWN, buff=0.28)
        thumbs.to_edge(RIGHT, buff=1.6).shift(DOWN * 0.2)
        labels = VGroup(*[T(f"wave {k}", 18, DIM).next_to(t, LEFT, buff=0.25) for k, t in enumerate(thumbs)])
        with self.say("The first wave is perfectly flat: it just captures the average brightness. "
                      "The next sways once across the row. The next sways twice, and so on, eight waves in all.") as l:
            per = l.duration / 10
            for k in range(8):
                self.play(Create(thumbs[k]), FadeIn(labels[k]), run_time=per * (1.6 if k < 3 else 0.7))

        def partial(m):
            def f(x):
                return sum(ROW_COEF[k] * NORM[k] * J.wave(k, x) for k in range(m))
            return f

        weights = VGroup(*[T(f"× {ROW_COEF[k] * NORM[k]:.0f}".replace("-", "−").replace("−0", "0"), 20, WAVE_COLORS[k]).next_to(thumbs[k], RIGHT, buff=0.25)
                           for k in range(8)])
        curve = axes.plot(partial(1), x_range=[-0.5, 7.5], color=YELLOW, stroke_width=4)
        dots = VGroup(*[Dot(axes.c2p(n, partial(1)(n)), color=YELLOW, radius=0.06) for n in range(8)])
        counter = T("1 wave", 26, YELLOW).next_to(axes, UP, buff=0.2).align_to(axes, RIGHT)

        with self.say("Scale each wave by just the right amount, then add them up. One wave. Two. Three. "
                      "And with all eight, we land exactly on the original row.") as l:
            self.play(LaggedStart(*[FadeIn(w) for w in weights], lag_ratio=0.1), run_time=1.0)
            self.play(Create(curve), FadeIn(dots), FadeIn(counter), Indicate(thumbs[0], color=WHITE), run_time=0.9)
            schedule = [2, 3, 4, 5, 6, 7, 8]
            step_t = max(0.35, (l.remaining - 1.2) / len(schedule))
            for m in schedule:
                new_curve = axes.plot(partial(m), x_range=[-0.5, 7.5], color=YELLOW, stroke_width=4)
                new_dots = VGroup(*[Dot(axes.c2p(n, partial(m)(n)), color=YELLOW, radius=0.06) for n in range(8)])
                new_counter = T(f"{m} waves", 26, YELLOW).move_to(counter, aligned_edge=RIGHT)
                self.play(Transform(curve, new_curve), Transform(dots, new_dots), FadeTransform(counter, new_counter),
                          Indicate(thumbs[m - 1], color=WHITE, scale_factor=1.1), run_time=step_t)
                counter = new_counter
            self.play(bars.animate.set_fill(opacity=1), Flash(dots[5], color=YELLOW), run_time=0.8)

        formula = MathTex(r"X_k = \sum_{n=0}^{7} x_n \cos\!\left[\tfrac{\pi}{8}\left(n+\tfrac12\right)k\right]",
                          font_size=40, color=INK)
        formula.to_edge(UP, buff=0.4).align_to(axes, LEFT)
        with self.say("Those eight amounts are called the discrete cosine transform. Same information, different language. "
                      "Not, how bright is each pixel, but, how much of each wave.") as l:
            self.play(FadeOut(strip), FadeOut(nums), run_time=0.5)
            self.play(Write(formula), run_time=2.0)
            self.play(Circumscribe(weights, color=YELLOW), run_time=1.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.7)


# ---------------------------------------------------------------------------
class BasisTiles(NarratedScene):
    def construct(self):
        u, v = 2, 3
        across = np.tile(J.wave(v, np.arange(8)), (8, 1))
        down = np.tile(J.wave(u, np.arange(8))[:, None], (1, 8))
        a_img, d_img, p_img = tile_img(across, 2.2), tile_img(down, 2.2), tile_img(J.basis_tile(u, v), 2.2)
        times, eq = T("×", 48), T("=", 48)
        row = Group(a_img, times, d_img, eq, p_img).arrange(RIGHT, buff=0.5).shift(UP * 0.3)
        cap_a = T("wave across", 22, DIM).next_to(a_img, DOWN)
        cap_d = T("wave down", 22, DIM).next_to(d_img, DOWN)
        cap_p = T("a 2D pattern", 22, YELLOW).next_to(p_img, DOWN)

        with self.say("In two dimensions, the same trick works with patterns. Take a wave going across, "
                      "multiply it by a wave going down, and you get a little tile like this.") as l:
            self.play(FadeIn(a_img), FadeIn(cap_a), run_time=0.8)
            self.play(FadeIn(times), FadeIn(d_img), FadeIn(cap_d), run_time=0.8)
            self.wait(max(0, l.remaining - 2.2))
            self.play(FadeIn(eq), FadeIn(p_img, scale=1.2), FadeIn(cap_p), run_time=1.0)

        cell, gap = 0.78, 0.08
        tiles = Group()
        for r in range(8):
            for c in range(8):
                t = tile_img(J.basis_tile(r, c) + 1e-9 * (r + c == 0), cell)
                if r == 0 and c == 0:
                    t = pixel_image(np.full((8, 8), 200.0), cell)
                t.move_to(np.array([c * (cell + gap), -r * (cell + gap), 0]))
                tiles.add(t)
        tiles.move_to(ORIGIN)
        order = sorted(range(64), key=lambda i: (i // 8 + i % 8, i // 8))

        with self.say("There are sixty-four of these tiles. Smooth ones up in the top-left corner, "
                      "and finer and finer checkerboards toward the bottom right.") as l:
            self.play(FadeOut(Group(row, cap_a, cap_d, cap_p)), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(tiles[i], scale=0.6) for i in order], lag_ratio=0.04),
                      run_time=max(2.0, l.remaining - 1.2))
            smooth_l = T("smooth", 22, YELLOW).next_to(tiles[0], LEFT, buff=0.3)
            fine_l = T("fine detail", 22, YELLOW).next_to(tiles[63], RIGHT, buff=0.3)
            self.play(FadeIn(smooth_l), FadeIn(fine_l), run_time=0.8)

        with self.say("And here's the remarkable part: every eight by eight block, any block at all, "
                      "is just a weighted mix of these sixty-four tiles.") as l:
            self.play(FadeOut(smooth_l), FadeOut(fine_l), tiles.animate.scale(0.45).to_edge(UP, buff=0.35), run_time=1.0)
            picks = [(0, 0), (0, 1), (0, 2), (1, 0)]
            blk = pixel_image(BLOCK, 1.5)
            terms = Group(blk, T("=", 44))
            for i, (r, c) in enumerate(picks):
                w = COEF[r, c]
                sign = "" if i == 0 else ("+" if w >= 0 else "−")
                terms.add(T(f"{sign} {abs(w):.0f}" if i else f"{w:.0f}", 32, WAVE_COLORS[i]))
                terms.add(tiles[r * 8 + c].copy().set(height=1.1))
            terms.add(T("+ ⋯", 36))
            terms.arrange(RIGHT, buff=0.25)
            if terms.width > 13:
                terms.scale_to_fit_width(13)
            terms.move_to(DOWN * 2.0)
            self.play(FadeIn(terms[0]), FadeIn(terms[1]), run_time=0.8)
            per = max(0.4, (l.remaining - 0.8) / 5)
            for i in range(4):
                src = tiles[picks[i][0] * 8 + picks[i][1]]
                self.play(FadeIn(terms[2 + 2 * i]), TransformFromCopy(src, terms[3 + 2 * i]), run_time=per)
            self.play(FadeIn(terms[-1]), run_time=0.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.7)


# ---------------------------------------------------------------------------
def coef_fill(v, vmax=300):
    a = min(abs(v) / vmax, 1) ** 0.5
    return (BLUE if v >= 0 else RED, 0.08 + 0.85 * a)


class ThrowAway(NarratedScene):
    def construct(self):
        cell = 0.62
        cg = number_grid(np.round(COEF), cell=cell, font_size=17, fill_fn=coef_fill).to_edge(LEFT, buff=0.8).shift(DOWN * 0.2)
        head = T("weights for our block", 26, DIM).next_to(cg, UP, buff=0.3)

        with self.say("Now look at the actual weights for our block. A few numbers in the top-left are big. "
                      "Nearly everything else is tiny.") as l:
            self.play(FadeIn(head), LaggedStart(*[FadeIn(g) for g in cg], lag_ratio=0.01), run_time=1.6)
            big = VGroup(cg[0], cg[1], cg[2])
            self.play(Circumscribe(big, color=YELLOW), run_time=1.2)

        with self.say("That's because real photos are mostly smooth. Sharp, pixel-to-pixel flicker is rare, "
                      "and our eyes are bad at noticing it anyway.") as l:
            eye = T("fine detail: rare in photos, and hard for eyes to see", 22, DIM)
            eye.next_to(cg, DOWN, buff=0.35).align_to(cg, LEFT)
            corner = SurroundingRectangle(VGroup(*[cg[r * 8 + c] for r in range(4, 8) for c in range(4, 8)]),
                                          color=DIM, buff=0.02)
            self.play(Create(corner), run_time=0.8)
            self.play(FadeIn(eye), run_time=1.0)

        qt = number_grid(J.Q50, cell=0.5, font_size=14, fill_fn=lambda v: (GREEN, 0.1 + 0.6 * v / 121)).to_edge(RIGHT, buff=0.9).shift(UP * 0.6)
        qt_head = T("step sizes", 24, GREEN).next_to(qt, UP, buff=0.25)
        rule = MathTex(r"\text{round}\!\left(\frac{\text{weight}}{\text{step}}\right)", font_size=38).next_to(qt, DOWN, buff=0.45)

        with self.say("So JPEG does something bold. It divides each weight by a step size, with bigger steps for the "
                      "finer patterns, and rounds to the nearest whole number. Small weights simply become zero.") as l:
            self.play(FadeOut(eye), FadeOut(corner), FadeIn(qt_head), LaggedStart(*[FadeIn(g) for g in qt], lag_ratio=0.01), run_time=1.4)
            self.play(Write(rule), run_time=1.2)
            self.wait(max(0, l.remaining - 3.4))
            newg = number_grid(QCOEF, cell=cell, font_size=17,
                               fill_fn=lambda v: (BLUE if v > 0 else RED, 0.0 if v == 0 else 0.75),
                               text_color_fn=lambda v: DIM if v == 0 else INK).move_to(cg)
            self.play(LaggedStart(*[Transform(a, b) for a, b in zip(cg, newg)], lag_ratio=0.02), run_time=2.0)
            head2 = T("after rounding", 26, DIM).move_to(head)
            self.play(Transform(head, head2), run_time=0.4)

        zeros = int(np.sum(QCOEF == 0))
        with self.say("Fifty-four of the sixty-four numbers are now zero. Can we really rebuild our block from what's left? "
                      "Let's add the tiles back in, biggest first.") as l:
            zc = T(f"{zeros} of 64 are zero", 30, YELLOW).next_to(cg, DOWN, buff=0.4)
            self.play(Write(zc), run_time=1.0)
            self.wait(max(0, l.remaining - 1.6))
            self.play(FadeOut(Group(qt, qt_head, rule)), Group(cg, head, zc).animate.scale(0.75).to_edge(LEFT, buff=0.3),
                      run_time=1.0)

        # Rebuild from the N largest true coefficients, then the actual JPEG result.
        order = np.argsort(-np.abs(COEF).ravel())

        def recon(n):
            m = np.zeros(64)
            m[order[:n]] = COEF.ravel()[order[:n]]
            return np.clip(J.idct2(m.reshape(8, 8)), 0, 255)

        orig = pixel_image(BLOCK, 3.2)
        rec = pixel_image(recon(1), 3.2)
        pair = Group(orig, rec).arrange(RIGHT, buff=0.9).to_edge(RIGHT, buff=0.7).shift(UP * 0.3)
        o_l = T("original", 24, DIM).next_to(orig, DOWN)
        n_l = T("1 tile", 26, YELLOW).next_to(rec, DOWN)

        with self.say("One tile gives a flat grey. Three, and the edge of the sun appears. Six. Ten. "
                      "And now it's very hard to tell from the original.") as l:
            self.play(FadeIn(orig), FadeIn(o_l), FadeIn(rec), FadeIn(n_l), run_time=0.8)
            steps = [3, 6, 10]
            per = max(0.6, (l.remaining - 0.6) / len(steps))
            for n in steps:
                new = pixel_image(recon(n), 3.2).move_to(rec)
                nl = T(f"{n} tiles", 26, YELLOW).move_to(n_l)
                self.play(FadeOut(rec), FadeIn(new), Transform(n_l, nl), run_time=per * 0.5)
                rec = new
                self.wait(per * 0.5)
        self.wait(0.3)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


class QualitySlider(NarratedScene):
    def construct(self):
        H = 5.2
        img = pixel_image(J.compress_image(LUMA, 90), H).shift(UP * 0.5)
        line = NumberLine(x_range=[0, 100, 10], length=6, color=DIM, include_numbers=False).next_to(img, DOWN, buff=0.5)
        knob = Dot(line.n2p(90), color=YELLOW, radius=0.12)
        q_lab = T("quality 90", 26, YELLOW).next_to(line, DOWN, buff=0.2)

        with self.say("That quality slider you see when saving an image? It just sets how coarse the rounding is. "
                      "Push it too far, and you get the blocky eight by eight squares you've definitely seen "
                      "in an over-shared meme.") as l:
            self.play(FadeIn(img), Create(line), FadeIn(knob), FadeIn(q_lab), run_time=1.0)
            qs = [50, 20, 8, 3]
            per = max(0.8, (l.remaining - 0.5) / len(qs))
            for q in qs:
                new = pixel_image(J.compress_image(LUMA, q), H).move_to(img)
                nl = T(f"quality {q}", 26, YELLOW if q > 10 else RED).move_to(q_lab)
                self.play(knob.animate.move_to(line.n2p(q)), FadeOut(img), FadeIn(new), FadeTransform(q_lab, nl),
                          run_time=per * 0.55)
                q_lab = nl
                img = new
                self.wait(per * 0.45)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------------------------------------------------------------------------
class ZigZag(NarratedScene):
    def construct(self):
        cell = 0.6
        g = number_grid(QCOEF, cell=cell, font_size=17,
                        fill_fn=lambda v: (BLUE if v > 0 else RED, 0.0 if v == 0 else 0.75),
                        text_color_fn=lambda v: DIM if v == 0 else INK).shift(UP * 0.9)
        zz = J.zigzag_order()
        pts = [g[r * 8 + c].get_center() for r, c in zz]
        path = VMobject(stroke_color=YELLOW, stroke_width=2.5, stroke_opacity=0.85).set_points_as_corners(pts)

        with self.say("One last trick. Read the rounded grid in a zigzag, from the smoothest pattern to the finest.") as l:
            self.play(FadeIn(g), run_time=0.8)
            self.play(Create(path), run_time=max(1.5, l.remaining - 0.3), rate_func=linear)

        seq = [int(QCOEF[r, c]) for r, c in zz]
        last = max(i for i, v in enumerate(seq) if v != 0)
        tail = 63 - last
        head_items = VGroup(*[T(str(v).replace("-", "−"), 22, INK if v else DIM) for v in seq[:last + 1]])
        zeros = VGroup(*[T("0", 22, DIM) for _ in range(tail)])
        line1 = VGroup(*head_items, *zeros[:12]).arrange(RIGHT, buff=0.22)
        dots = T("…", 22, DIM)
        stream = VGroup(line1, dots).arrange(RIGHT, buff=0.22).to_edge(DOWN, buff=1.1)
        if stream.width > 13:
            stream.scale_to_fit_width(13)

        with self.say("The few nonzero numbers bunch up at the front, followed by a long tail of zeros.") as l:
            self.play(g.animate.scale(0.8).shift(UP * 0.4), path.animate.scale(0.8, about_point=g.get_center()).shift(UP * 0.4),
                      run_time=0.6)
            self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.2) for m in line1], lag_ratio=0.05), FadeIn(dots),
                      run_time=max(1.5, l.remaining - 0.3))

        with self.say("And a run of zeros is almost free to store. You just write: and then, forty-nine zeros.") as l:
            tz = VGroup(*line1[last + 1:], dots)
            brace = Brace(tz, DOWN, color=YELLOW)
            lab = T(f"“then {tail} zeros”", 26, YELLOW).next_to(brace, DOWN, buff=0.15)
            self.play(GrowFromCenter(brace), FadeIn(lab), run_time=1.0)
            self.wait(max(0, l.remaining - 2.0))
            short = T(f"“{tail}×0”", 22, YELLOW).move_to(tz, aligned_edge=LEFT)
            self.play(ReplacementTransform(tz, short), FadeOut(brace), lab.animate.set_opacity(0.0), run_time=0.8)

        steps = pipeline(["cut into 8×8 blocks", "rewrite as waves", "round off the tiny ones", "pack the zeros"], size=22)
        steps.scale_to_fit_width(13).move_to(ORIGIN)
        with self.say("So that's the whole recipe. Cut the image into blocks. Rewrite each block as waves. "
                      "Round away what your eye won't miss. And pack up the zeros.") as l:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
            boxes, arrows = steps
            per = max(0.5, (l.duration - 1.0) / 4)
            for i in range(4):
                anims = [FadeIn(boxes[i], shift=RIGHT * 0.2)]
                if i:
                    anims.append(GrowArrow(arrows[i - 1]))
                self.play(*anims, run_time=min(0.8, per))
                self.wait(max(0, per - 0.8))
        self.play(FadeOut(steps), run_time=0.6)


# ---------------------------------------------------------------------------
class Outro(NarratedScene):
    def construct(self):
        axes = Axes(x_range=[0, 10, 1], y_range=[-2.5, 2.5, 1], x_length=10, y_length=3, tips=False,
                    axis_config={"color": DIM, "stroke_width": 1}).shift(DOWN * 0.2)
        comps = [(1.0, 0.7), (0.55, 1.9), (0.3, 3.3), (0.15, 5.1)]
        signal = axes.plot(lambda x: sum(a * np.sin(f * x) for a, f in comps), color=INK, stroke_width=3)
        parts = VGroup(*[axes.plot(lambda x, a=a, f=f: a * np.sin(f * x), color=WAVE_COLORS[i], stroke_width=2)
                         for i, (a, f) in enumerate(comps)])
        labels = VGroup(T("music → MP3", 30, BLUE), T("video calls", 30, TEAL), T("streaming", 30, YELLOW)
                        ).arrange(RIGHT, buff=1.2).to_edge(UP, buff=0.8)

        with self.say("This idea, describe a signal by its frequencies, then drop the ones that don't matter, "
                      "is everywhere. MP3s do it to music. Video calls do it thirty times a second.") as l:
            self.play(Create(signal), run_time=1.5)
            self.play(TransformFromCopy(VGroup(signal), parts), signal.animate.set_stroke(opacity=0.3), run_time=1.5)
            self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.2) for x in labels], lag_ratio=0.5),
                      run_time=max(1.0, l.remaining - 0.2))

        photo = pixel_image(LUMA, 4.2)
        tiles = Group(*[tile_img(J.basis_tile(r, c) + 1e-9, 0.85) for r, c in J.zigzag_order()[1:13]])
        tiles.arrange_in_grid(rows=3, buff=0.1)
        pair = Group(photo, T("=", 48), tiles).arrange(RIGHT, buff=0.6).shift(DOWN * 0.3)
        with self.say("So the next time you snap a photo, remember: what your phone really saves isn't a grid of pixels. "
                      "It's a recipe of waves.") as l:
            self.play(FadeOut(Group(axes, signal, parts, labels)), run_time=0.6)
            self.play(FadeIn(photo), run_time=0.8)
            self.wait(max(0, l.remaining - 2.0))
            self.play(FadeIn(pair[1]), LaggedStart(*[FadeIn(t, scale=0.5) for t in tiles], lag_ratio=0.08), run_time=1.2)

        self.wait(0.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
        card = end_card()
        self.play(FadeIn(card, shift=UP * 0.3), run_time=1.0)
        self.wait(3)


SCENES = ["Hook", "PixelsAreNumbers", "WavesBuildRow", "BasisTiles", "ThrowAway", "QualitySlider", "ZigZag", "Outro"]
