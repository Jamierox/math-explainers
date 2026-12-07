"""Video 01 (Short / Reel cut): Your phone deletes 90% of every photo.

Vertical 9:16, ~70 s, burned-in captions. Same math as videos/01_jpeg, told for
non-technical viewers: pixels -> tiles -> neighbours are similar -> patterns ->
rebuild the tile -> most pattern amounts are tiny -> round them to zero -> too
far = blocky meme -> "a photo is a recipe".

Preview:  NARRATION=off manim -ql scene.py Hook
Final:    ./render.sh
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "videos" / "01_jpeg"))

from toolkit.style import (  # noqa: E402
    use_vertical, INK, DIM, BLUE, TEAL, YELLOW, RED, GREEN, CHANNEL_NAME, SAFE_TOP_Y,
)
from toolkit.narrated_scene import NarratedScene  # noqa: E402
from toolkit.components import T, pixel_image, number_grid, gray_fill, contrast_text  # noqa: E402
import jpeg_math as J  # noqa: E402

use_vertical()

PHOTO = J.make_photo()
LUMA = np.round(J.luma(PHOTO))
BLOCK = J.demo_block(PHOTO)
COEF = J.dct2(BLOCK)
QCOEF = J.quantize(COEF, 50)
ORDER = np.argsort(-np.abs(COEF).ravel())       # patterns by importance for our tile
N_ZERO = int(np.sum(QCOEF == 0))                  # 54
VIS_Y = 1.6                                       # centre of the main visual band
HEAD_Y = SAFE_TOP_Y - 0.55                        # on-screen headline position


def recon(n: int) -> np.ndarray:
    m = np.zeros(64)
    m[ORDER[:n]] = COEF.ravel()[ORDER[:n]]
    return np.clip(J.idct2(m.reshape(8, 8)), 0, 255)


def tile(r: int, c: int, h: float) -> ImageMobject:
    if r == 0 and c == 0:
        return pixel_image(np.full((8, 8), 200.0), h)
    b = J.basis_tile(r, c)
    return pixel_image(127.5 + 127.5 * b / np.abs(b).max(), h)


def compress_rgb(rgb: np.ndarray, quality: int) -> np.ndarray:
    """JPEG-style round trip in YCbCr, so the artifacts look like a real over-compressed photo."""
    x = rgb.astype(float)
    y = 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]
    cb = 128 - 0.168736 * x[..., 0] - 0.331264 * x[..., 1] + 0.5 * x[..., 2]
    cr = 128 + 0.5 * x[..., 0] - 0.418688 * x[..., 1] - 0.081312 * x[..., 2]
    y, cb, cr = (J.compress_image(ch, quality) for ch in (y, cb, cr))
    r = y + 1.402 * (cr - 128)
    g = y - 0.344136 * (cb - 128) - 0.714136 * (cr - 128)
    b = y + 1.772 * (cb - 128)
    return np.clip(np.stack([r, g, b], -1), 0, 255)


def headline(text: str, color=INK, size=40) -> Text:
    t = T(text, size, color, weight=BOLD)
    if t.width > 7.0:
        t.scale_to_fit_width(7.0)
    return t.move_to([0, HEAD_Y, 0])


class ShortScene(NarratedScene):
    captions = True
    gap = 0.12


# ---------------------------------------------------------------------------
class Hook(ShortScene):
    def construct(self):
        photo = ImageMobject(PHOTO)
        photo.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        photo.width = 7.2
        photo.move_to([0, VIS_Y + 0.6, 0])
        mb = ValueTracker(36)
        size_pos = photo.get_bottom() + DOWN * 1.0
        size = always_redraw(lambda: T(f"{mb.get_value():.0f} MB", 80, RED if mb.get_value() > 3.5 else TEAL,
                                       weight=BOLD).move_to(size_pos))

        with self.say("Your phone deletes ninety percent of every photo you take. "
                      "And you've never noticed.") as l:
            self.add(photo, size)
            self.play(FadeIn(photo, scale=1.04), run_time=0.4)
            self.play(mb.animate.set_value(3), run_time=min(2.2, l.duration * 0.45), rate_func=rush_into)
            stamp = T("−90%", 96, RED, weight=BOLD).rotate(0.12).move_to(photo)
            stamp.set_stroke("#000000", width=10, background=True)
            self.play(FadeIn(stamp, scale=2.2), run_time=0.35, rate_func=rush_into)
            self.play(photo.animate.set_opacity(0.85), run_time=max(0.2, l.remaining))

        br, bc = J.BLOCK_RC
        ps = photo.width / PHOTO.shape[1]
        target = photo.get_corner(UL) + np.array([(bc + 4) * ps, -(br + 4) * ps, 0])
        crop_h = 6.6
        k = (crop_h / 24) / ps
        with self.say("So what's it throwing away? Let's zoom in.") as l:
            q = headline("What's being thrown away?", YELLOW)
            self.play(FadeOut(stamp), FadeOut(size), FadeIn(q, shift=DOWN * 0.2), run_time=0.5)
            box = Square(8 * ps, color=YELLOW, stroke_width=3).move_to(target)
            sharp = pixel_image(PHOTO, photo.height).move_to(photo)
            self.add(sharp)
            self.remove(photo)
            self.bring_to_front(q)
            self.play(Create(box), run_time=0.4)
            self.play(Group(sharp, box).animate.scale(k, about_point=target).shift([0, VIS_Y, 0] - target),
                      run_time=max(1.0, l.remaining), rate_func=smooth)
        r0, c0 = br - 8, bc - 8
        crop = pixel_image(PHOTO[r0:r0 + 24, c0:c0 + 24], crop_h).move_to([0, VIS_Y, 0])
        self.add(crop, box)
        self.bring_to_front(q)
        self.play(FadeOut(sharp), run_time=0.3)


# ---------------------------------------------------------------------------
class Pixels(ShortScene):
    def construct(self):
        br, bc = J.BLOCK_RC
        r0, c0 = br - 8, bc - 8
        crop_h = 6.6
        crop = pixel_image(PHOTO[r0:r0 + 24, c0:c0 + 24], crop_h).move_to([0, VIS_Y, 0])
        crop_g = pixel_image(LUMA[r0:r0 + 24, c0:c0 + 24], crop_h).move_to(crop)
        q = headline("What's being thrown away?", YELLOW)
        box = Square(crop_h / 3, color=YELLOW, stroke_width=3).move_to(crop)
        self.add(crop, q, box)

        cell = crop_h / 24
        with self.say("A photo is just tiny squares. Each one is a number: how bright it is.") as l:
            self.play(FadeOut(q), run_time=0.3)
            self.play(FadeOut(crop), FadeIn(crop_g), run_time=0.8)
            # label a handful of squares with their brightness
            picks = [(4, 3), (13, 5), (20, 9), (6, 19), (16, 20)]
            labels = VGroup()
            for (r, c) in picks:
                v = LUMA[r0 + r, c0 + c]
                pos = crop_g.get_corner(UL) + np.array([(c + 0.5) * cell, -(r + 0.5) * cell, 0])
                lab = T(str(int(v)), 30, "#111111" if v > 140 else INK, weight=BOLD).move_to(pos + UP * 0.45)
                dot = Square(cell, color=RED, stroke_width=3).move_to(pos)
                labels.add(VGroup(dot, lab))
            self.play(LaggedStart(*[FadeIn(x, scale=0.6) for x in labels], lag_ratio=0.25),
                      run_time=max(0.8, l.remaining - 0.2))

        with self.say("JPEG cuts it into tiles, eight squares by eight.") as l:
            self.play(FadeOut(labels), run_time=0.3)
            lines = VGroup()
            L, R, Tp, B = crop_g.get_left()[0], crop_g.get_right()[0], crop_g.get_top()[1], crop_g.get_bottom()[1]
            for i in (1, 2):
                x = L + i * crop_h / 3
                y = Tp - i * crop_h / 3
                lines.add(Line([x, Tp, 0], [x, B, 0], color=BLUE, stroke_width=4))
                lines.add(Line([L, y, 0], [R, y, 0], color=BLUE, stroke_width=4))
            self.play(Create(lines), run_time=0.8)
            self.play(box.animate.set_stroke(width=7), run_time=0.4)

        grid = number_grid(BLOCK, cell=0.8, font_size=18, fill_fn=gray_fill,
                           text_color_fn=contrast_text).move_to([0, VIS_Y - 0.4, 0])
        with self.say("But look: neighbours are almost the same. Photos are mostly smooth, "
                      "so storing all sixty-four numbers is wasteful.") as l:
            blk = pixel_image(BLOCK, crop_h / 3).move_to(crop_g)
            self.add(blk)
            self.play(FadeOut(crop_g), FadeOut(lines), run_time=0.4)
            self.play(blk.animate.set(height=grid.height).move_to(grid), box.animate.set(width=grid.width).move_to(grid),
                      run_time=0.6)
            self.add(grid)
            self.play(FadeOut(blk), FadeOut(box), run_time=0.3)
            left = VGroup(*[grid[r * 8 + c] for r in range(8) for c in range(4)])
            right = VGroup(*[grid[r * 8 + c] for r in range(8) for c in range(5, 8)])
            lb = SurroundingRectangle(left, color=YELLOW, buff=0.04, stroke_width=4)
            rb = SurroundingRectangle(right, color=YELLOW, buff=0.04, stroke_width=4)
            ltxt = T("all ≈ 165", 34, YELLOW, weight=BOLD).next_to(lb, UP, buff=0.2)
            rtxt = T("all ≈ 238", 34, YELLOW, weight=BOLD).next_to(rb, UP, buff=0.2)
            self.play(Create(lb), FadeIn(ltxt), run_time=0.6)
            self.play(Create(rb), FadeIn(rtxt), run_time=0.6)
            waste = headline("64 numbers… for 2 shades?", RED)
            self.play(FadeIn(waste, shift=DOWN * 0.2), run_time=max(0.4, l.remaining - 0.2))
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ---------------------------------------------------------------------------
class Patterns(ShortScene):
    def construct(self):
        big = 1.9
        first = Group(tile(0, 0, big), tile(0, 1, big), tile(0, 2, big)).arrange(RIGHT, buff=0.35)
        more = Group(tile(1, 1, big), tile(2, 3, big), tile(5, 6, big)).arrange(RIGHT, buff=0.35)
        rows = Group(first, more).arrange(DOWN, buff=0.9).move_to([0, VIS_Y, 0])
        names = VGroup(
            T("flat shade", 26, INK).next_to(first[0], DOWN, buff=0.15),
            T("gentle fade", 26, INK).next_to(first[1], DOWN, buff=0.15),
            T("stripes", 26, INK).next_to(first[2], DOWN, buff=0.15),
        )
        finer = T("finer and finer →", 26, DIM).next_to(more, DOWN, buff=0.15)

        with self.say("Here's the trick. JPEG builds each tile from simple patterns: a flat shade, "
                      "a gentle fade, then finer and finer stripes.") as l:
            h = headline("The trick: patterns", YELLOW)
            self.play(FadeIn(h, shift=DOWN * 0.2), run_time=0.4)
            self.wait(max(0, l.duration * 0.3 - 0.4))
            for i in range(3):
                self.play(FadeIn(first[i], scale=0.7), FadeIn(names[i]), run_time=0.45)
                self.wait(0.35)
            self.play(LaggedStart(*[FadeIn(m, scale=0.7) for m in more], lag_ratio=0.25), FadeIn(finer),
                      run_time=max(0.6, l.remaining - 0.1))

        cell, gap = 0.74, 0.07
        menu = Group()
        for r in range(8):
            for c in range(8):
                menu.add(tile(r, c, cell).move_to([c * (cell + gap), -r * (cell + gap), 0]))
        menu.move_to([0, VIS_Y, 0])
        diag = sorted(range(64), key=lambda i: (i // 8 + i % 8, i // 8))
        with self.say("Sixty-four patterns, mixed in the right amounts, can make any tile.") as l:
            self.play(FadeOut(Group(rows, names, finer)), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(menu[i], scale=0.5) for i in diag], lag_ratio=0.03),
                      run_time=max(1.2, l.remaining - 0.2))
            h2 = headline("64 patterns", YELLOW)
            self.play(Transform(h, h2), run_time=0.2)

        orig = pixel_image(BLOCK, 2.6)
        rebuilt = pixel_image(recon(1), 2.6)
        pair = Group(orig, rebuilt).arrange(RIGHT, buff=0.8).move_to([0, -0.9, 0])
        o_l = T("our tile", 28, DIM).next_to(orig, DOWN, buff=0.15)
        n_l = T("1 pattern", 30, YELLOW, weight=BOLD).next_to(rebuilt, DOWN, buff=0.15)
        with self.say("Watch. Flat shade. Add the fade. A few stripes... and there's our tile.") as l:
            self.play(menu.animate.scale(0.62).move_to([0, 3.5, 0]), FadeOut(h), run_time=0.5)
            self.play(FadeIn(orig), FadeIn(o_l), run_time=0.3)
            steps = [1, 2, 5, 10]
            per = max(0.5, (l.duration - 1.0) / len(steps))
            hl = None
            for j, n in enumerate(steps):
                new = pixel_image(recon(n), 2.6).move_to(rebuilt)
                label = T(f"{n} pattern" + ("s" if n > 1 else ""), 30, YELLOW, weight=BOLD).move_to(n_l)
                used = Group(*[menu[int(i)] for i in ORDER[:n]])
                new_hl = VGroup(*[SurroundingRectangle(m, color=YELLOW, buff=0.02, stroke_width=3) for m in used])
                anims = [FadeIn(new), FadeTransform(n_l, label)]
                anims.append(FadeIn(new_hl) if hl is None else Transform(hl, new_hl))
                if j:
                    anims.append(FadeOut(rebuilt))
                self.play(*anims, run_time=min(0.5, per * 0.5))
                if hl is None:
                    hl = new_hl
                rebuilt, n_l = new, label
                self.wait(max(0, per - 0.5))
            check = T("✓ looks the same", 30, GREEN, weight=BOLD).next_to(pair, DOWN, buff=0.75)
            self.play(FadeIn(check, scale=1.3), run_time=0.3)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ---------------------------------------------------------------------------
class Recipe(ShortScene):
    def construct(self):
        cell, gap = 0.82, 0.06
        menu = Group()
        bubbles = VGroup()
        vmax = np.abs(COEF).max()
        for r in range(8):
            for c in range(8):
                pos = np.array([c * (cell + gap), -r * (cell + gap), 0])
                menu.add(tile(r, c, cell).move_to(pos).set_opacity(0.28))
                v = COEF[r, c]
                rad = max(0.035, 0.44 * np.sqrt(abs(v) / vmax))
                bubbles.add(Circle(rad, stroke_width=0, fill_opacity=0.95,
                                   fill_color=BLUE if v >= 0 else RED).move_to(pos))
        board = Group(menu, bubbles).move_to([0, VIS_Y, 0])
        key = T("bigger bubble = more of that pattern", 24, DIM).next_to(board, DOWN, buff=0.3)

        with self.say("And look at the recipe: almost everything is in the first few smooth patterns. "
                      "The fine stripes barely matter, and your eyes can hardly see them anyway.") as l:
            h = headline("Our tile's recipe", YELLOW)
            self.play(FadeIn(h), FadeIn(menu), run_time=0.4)
            self.play(LaggedStart(*[GrowFromCenter(b) for b in bubbles], lag_ratio=0.015), FadeIn(key), run_time=1.6)
            corner = SurroundingRectangle(Group(*[menu[r * 8 + c] for r in range(2) for c in range(5)]),
                                          color=YELLOW, buff=0.03, stroke_width=4)
            self.play(Create(corner), run_time=0.5)
            self.wait(max(0, l.remaining * 0.45))
            fine = SurroundingRectangle(Group(*[menu[r * 8 + c] for r in range(3, 8) for c in range(3, 8)]),
                                        color=DIM, buff=0.03, stroke_width=3)
            self.play(Create(fine), run_time=0.5)

        zero_idx = [i for i in range(64) if QCOEF.ravel()[i] == 0]
        with self.say("So JPEG rounds those tiny amounts to zero. Fifty-four of sixty-four, gone. "
                      "And a pile of zeros costs almost nothing to store.") as l:
            self.play(FadeOut(corner), FadeOut(fine), FadeOut(key), run_time=0.3)
            zeros = VGroup(*[T("0", 22, DIM).move_to(bubbles[i]) for i in zero_idx])
            self.play(LaggedStart(*[b.animate.scale(0.01).set_opacity(0) for b in [bubbles[i] for i in zero_idx]],
                                  lag_ratio=0.01),
                      LaggedStart(*[FadeIn(z) for z in zeros], lag_ratio=0.01), run_time=1.2)
            count = T(f"{N_ZERO} of 64 → 0", 48, YELLOW, weight=BOLD).next_to(board, DOWN, buff=0.35)
            self.play(Transform(h, headline("Tiny amounts → 0", YELLOW)), FadeIn(count, scale=1.4), run_time=0.5)
            self.wait(max(0, l.remaining - 1.5))
            store = T(f"store: 10 numbers + “{N_ZERO} zeros”", 30, TEAL, weight=BOLD).move_to(count)
            self.play(FadeTransform(count, store), run_time=0.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ---------------------------------------------------------------------------
class Crunchy(ShortScene):
    def construct(self):
        W = 7.2
        img = pixel_image(compress_rgb(PHOTO, 85), W * 3 / 4).move_to([0, VIS_Y + 0.6, 0])
        img.width = W
        line = NumberLine(x_range=[0, 100, 10], length=5.6, color=DIM).next_to(img, DOWN, buff=0.6)
        knob = Dot(line.n2p(85), color=YELLOW, radius=0.14)
        lab = T("quality 85", 32, YELLOW, weight=BOLD).next_to(line, DOWN, buff=0.25)
        mb = T("36 MB → 3 MB", 44, TEAL, weight=BOLD).move_to([0, HEAD_Y, 0])

        with self.say("That's how thirty-six megabytes becomes three. Push it too far, though, "
                      "and you get this: a meme that's been forwarded a hundred times.") as l:
            self.play(FadeIn(img), FadeIn(mb, shift=DOWN * 0.2), Create(line), FadeIn(knob), FadeIn(lab), run_time=0.6)
            self.wait(max(0, l.duration * 0.38 - 0.6))
            for q in (30, 10, 4):
                new = pixel_image(compress_rgb(PHOTO, q), W * 3 / 4).move_to(img)
                new.width = W
                nl = T(f"quality {q}", 32, YELLOW if q > 10 else RED, weight=BOLD).move_to(lab)
                self.play(knob.animate.move_to(line.n2p(q)), FadeOut(img), FadeIn(new), FadeTransform(lab, nl),
                          run_time=0.45)
                img, lab = new, nl
                self.wait(0.25)
            fwd = T("forwarded ×100", 40, RED, weight=BOLD).rotate(-0.1).move_to(img.get_center() + UP * 1.6)
            fwd.set_stroke("#000000", width=8, background=True)
            self.play(FadeIn(fwd, scale=1.8), Transform(mb, T("too far = blocks!", 44, RED, weight=BOLD).move_to(mb)),
                      run_time=0.4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ---------------------------------------------------------------------------
class Outro(ShortScene):
    def construct(self):
        photo = ImageMobject(PHOTO)
        photo.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        photo.width = 6.4
        photo.move_to([0, 2.4, 0])
        recipe = Group(*[tile(r, c, 0.56) for r, c in J.zigzag_order()[:16]]).arrange_in_grid(rows=2, buff=0.08)
        recipe.next_to(photo, DOWN, buff=0.75)
        eq = T("is stored as ↓", 28, DIM).move_to((photo.get_bottom() + recipe.get_top()) / 2)

        with self.say("So your photo isn't saved as pixels. It's saved as a recipe.") as l:
            self.play(FadeIn(photo), run_time=0.4)
            self.play(FadeIn(eq), LaggedStart(*[FadeIn(t, scale=0.5) for t in recipe], lag_ratio=0.06),
                      run_time=max(0.8, l.remaining - 0.1))

        with self.say("Follow for more hidden math.") as l:
            name = T(CHANNEL_NAME, 56, INK, weight=BOLD).move_to([0, HEAD_Y - 0.1, 0])
            btn = RoundedRectangle(width=3.4, height=0.9, corner_radius=0.3, fill_color=RED, fill_opacity=1,
                                   stroke_width=0)
            btn_t = T("FOLLOW", 34, "#ffffff", weight=BOLD).move_to(btn)
            follow = VGroup(btn, btn_t).next_to(recipe, DOWN, buff=0.45)
            self.play(FadeIn(name, shift=DOWN * 0.2), FadeIn(follow, scale=1.2), run_time=max(0.5, l.remaining))
        self.wait(0.6)


SCENES = ["Hook", "Pixels", "Patterns", "Recipe", "Crunchy", "Outro"]
