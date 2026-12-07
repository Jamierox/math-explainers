"""Video 01 (Short / Reel cut): Your phone deletes 90% of every photo.

Vertical 9:16, ~80 s, burned-in captions. Same math as videos/01_jpeg, told for
non-technical viewers: pixels -> tiles -> neighbours are similar -> patterns ->
rebuild the tile -> most pattern amounts are tiny -> round them to zero -> too
far = blocky meme -> "a photo is a recipe".

Every section starts on exactly the frame the previous one ended on (the
`*_end()` builders below), so the joined video has no cuts to black.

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
from toolkit.components import pixel_image, number_grid, gray_fill, contrast_text  # noqa: E402
import jpeg_math as J  # noqa: E402

use_vertical()

PHOTO = J.make_photo()
LUMA = np.round(J.luma(PHOTO))
BLOCK = J.demo_block(PHOTO)
COEF = J.dct2(BLOCK)
QCOEF = J.quantize(COEF, 50)
ORDER = np.argsort(-np.abs(COEF).ravel())       # patterns by importance for our tile
N_ZERO = int(np.sum(QCOEF == 0))                  # 54
N_KEEP = 64 - N_ZERO                              # 10

VIS_Y = 1.5                                       # centre of the main visual band
HEAD_Y = SAFE_TOP_Y - 0.55                        # on-screen headline position
CROP_H = 6.6                                      # zoomed 24x24-pixel view
GRID_C = np.array([0, VIS_Y - 0.4, 0])           # the 8x8 number grid
PAIR_Y = -0.7                                     # "our tile" vs rebuilt tile
PHOTO_W = 7.2
QUALITIES = [85, 72, 60, 50, 42, 35, 28, 23, 19, 16, 13, 11, 9, 7, 6, 5, 4]

LINES = {
    "hook": "Your phone deletes ninety percent of every photo you take. And you've never noticed.",
    "zoom": "So what's it throwing away? Let's zoom in.",
    "squares": "A photo is just tiny squares. Each one is a number: how bright it is.",
    "tiles": "JPEG cuts it into tiles, eight squares by eight.",
    "smooth": "But look: neighbours are almost the same. Photos are mostly smooth, "
              "so storing all sixty-four numbers is wasteful.",
    "trick": "Here's the trick. JPEG builds each tile from simple patterns: a flat shade, "
             "a gentle fade, then finer and finer stripes.",
    "menu": "Sixty-four patterns, mixed in the right amounts, can make any tile.",
    "watch": "Watch. Flat shade. Add the fade. A few stripes... and there's our tile.",
    "recipe": "And look at the recipe: almost everything is in the first few smooth patterns. "
              "The fine stripes barely matter, and your eyes can hardly see them anyway.",
    "zero": "So JPEG rounds those tiny amounts to zero. Fifty-four of sixty-four, gone. "
            "And a pile of zeros costs almost nothing to store.",
    "crunchy": "That's how thirty-six megabytes becomes three. Push it too far, though, "
               "and you get this: a meme that's been forwarded a hundred times.",
    "outro": "So your photo isn't saved as pixels. It's saved as a recipe.",
    "follow": "Follow for more hidden math.",
}


# ---------------------------------------------------------------- helpers ---
def X(s: str, size: float = 40, color=INK) -> Tex:
    return Tex(s, font_size=size, color=color)


def headline(s: str, color=YELLOW, size=58) -> Tex:
    t = X(s, size, color)
    if t.width > 7.0:
        t.scale_to_fit_width(7.0)
    return t.move_to([0, HEAD_Y, 0])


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


def smooth_photo(width=PHOTO_W) -> ImageMobject:
    p = ImageMobject(PHOTO)
    p.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
    p.width = width
    return p


def photo_img(rgb, width=PHOTO_W) -> ImageMobject:
    p = pixel_image(rgb, width * rgb.shape[0] / rgb.shape[1])
    p.width = width
    return p


def crop_rgb(src):
    br, bc = J.BLOCK_RC
    return src[br - 8:br + 16, bc - 8:bc + 16]


def make_menu(cell=0.74, gap=0.07, center=(0, VIS_Y - 0.2, 0)) -> Group:
    menu = Group()
    for r in range(8):
        for c in range(8):
            menu.add(tile(r, c, cell).move_to([c * (cell + gap), -r * (cell + gap), 0]))
    return menu.move_to(np.array(center))


def menu_small() -> Group:
    return make_menu().scale(0.6).move_to([0, 3.75, 0])


def tex_grid() -> VGroup:
    return number_grid(BLOCK, cell=0.8, font_size=17, fill_fn=gray_fill, text_color_fn=contrast_text,
                       tex=True).move_to(GRID_C)


# --------------------------------------------- section end states (shared) ---
def hook_end():
    crop = pixel_image(crop_rgb(PHOTO), CROP_H).move_to([0, VIS_Y, 0])
    box = Square(CROP_H / 3, color=YELLOW, stroke_width=3).move_to(crop)
    head = headline("What's being thrown away?")
    return crop, box, head


def pixels_end():
    grid = tex_grid()
    left = VGroup(*[grid[r * 8 + c] for r in range(8) for c in range(4)])
    right = VGroup(*[grid[r * 8 + c] for r in range(8) for c in range(5, 8)])
    lb = SurroundingRectangle(left, color=YELLOW, buff=0.04, stroke_width=3)
    rb = SurroundingRectangle(right, color=YELLOW, buff=0.04, stroke_width=3)
    lt = X(r"all $\approx 165$", 46, YELLOW).next_to(lb, UP, buff=0.18)
    rt = X(r"all $\approx 238$", 46, YELLOW).next_to(rb, UP, buff=0.18)
    head = headline(r"64 numbers\ldots\ for 2 shades?", RED)
    return grid, lb, rb, lt, rt, head


def patterns_end():
    menu = menu_small()
    our = pixel_image(BLOCK, 2.5).move_to([-1.75, PAIR_Y, 0])
    rebuilt = pixel_image(recon(N_KEEP), 2.5).move_to([1.75, PAIR_Y, 0])
    o_l = X("our tile", 42, DIM).next_to(our, DOWN, buff=0.18)
    n_l = X(f"{N_KEEP} patterns", 42, YELLOW).next_to(rebuilt, DOWN, buff=0.18)
    hls = VGroup(*[SurroundingRectangle(menu[int(i)], color=YELLOW, buff=0.01, stroke_width=2)
                   for i in ORDER[:N_KEEP]])
    check = X(r"looks the same \checkmark", 46, GREEN).move_to([0, PAIR_Y - 2.05, 0])
    return menu, our, rebuilt, o_l, n_l, hls, check


def board_layout():
    """The recipe board: the 64 patterns (dimmed) with a bubble for each amount."""
    menu = make_menu().scale_to_fit_width(6.4).move_to([0, VIS_Y + 0.05, 0])
    vmax = np.abs(COEF).max()
    cell = menu[0].height
    bubbles = VGroup()
    for i in range(64):
        v = COEF.ravel()[i]
        rad = max(0.03, 0.55 * cell * np.sqrt(abs(v) / vmax))
        bubbles.add(Circle(rad, stroke_width=0, fill_opacity=0.95,
                           fill_color=BLUE if v >= 0 else RED).move_to(menu[i]))
    return menu, bubbles


def recipe_end():
    menu, bubbles = board_layout()
    for m in menu:
        m.set_opacity(0.3)
    zero_idx = [i for i in range(64) if QCOEF.ravel()[i] == 0]
    keep = VGroup(*[bubbles[i] for i in range(64) if i not in zero_idx])
    zeros = VGroup(*[MathTex("0", font_size=24, color=DIM).move_to(menu[i]) for i in zero_idx])
    head = headline(r"tiny amounts $\to 0$")
    store = X(rf"store {N_KEEP} numbers $+$ ``{N_ZERO} zeros''", 48, TEAL).next_to(menu, DOWN, buff=0.45)
    return menu, keep, zeros, head, store


def crunchy_layout():
    imgs = Group(*[photo_img(compress_rgb(PHOTO, q)).move_to([0, 2.4, 0]) for q in QUALITIES])
    line = NumberLine(x_range=[0, 100, 10], length=5.6, color=DIM).move_to([0, -1.35, 0])
    return imgs, line


# ----------------------------------------------------------------- scenes ---
class ShortScene(NarratedScene):
    captions = True
    gap = 0.2

    def at(self, line, phrase: str):
        """Wait until the narrator reaches `phrase` (estimated from its position in the line)."""
        i = line.text.find(phrase)
        if i < 0:
            return
        if line.word_starts:  # real timing from the voice model
            t = line.word_starts[min(len(line.text[:i].split()), len(line.word_starts) - 1)]
        else:
            t = line.duration * i / len(line.text)
        w = t - line.elapsed
        if w > 1 / 30:
            self.wait(w)


class Hook(ShortScene):
    def construct(self):
        photo = smooth_photo().move_to([0, 2.7, 0])
        mb = ValueTracker(36)
        size = always_redraw(lambda: X(f"{mb.get_value():.0f} MB", 96,
                                       interpolate_color(TEAL, RED, (mb.get_value() - 3) / 33))
                             .move_to([0, -1.0, 0]))
        pct = MathTex(r"-90\%", font_size=110, color=RED).move_to([0, -2.4, 0])

        with self.say(LINES["hook"]) as l:
            self.play(FadeIn(photo, shift=UP * 0.3), run_time=1.0)
            self.play(FadeIn(size, shift=UP * 0.2), run_time=0.6)
            self.play(mb.animate.set_value(3), run_time=2.0, rate_func=smooth)
            self.play(Write(pct), run_time=0.9)
        self.wait(0.25)

        br, bc = J.BLOCK_RC
        ps = PHOTO_W / PHOTO.shape[1]
        target = photo.get_corner(UL) + np.array([(bc + 4) * ps, -(br + 4) * ps, 0])
        k = (CROP_H / 24) / ps
        crop, box_end, head = hook_end()
        with self.say(LINES["zoom"]) as l:
            self.play(FadeOut(size, shift=DOWN * 0.2), FadeOut(pct, shift=DOWN * 0.2),
                      FadeIn(head, shift=DOWN * 0.2), run_time=0.8)
            sharp = pixel_image(PHOTO, photo.height).move_to(photo)
            self.play(FadeIn(sharp), run_time=0.4)
            self.remove(photo)
            self.bring_to_front(head)
            box = Square(8 * ps, color=YELLOW, stroke_width=3).move_to(target)
            self.play(Create(box), run_time=0.6)
            self.play(Group(sharp, box).animate.scale(k, about_point=target).shift([0, VIS_Y, 0] - target),
                      run_time=max(1.0, l.remaining - 0.3), rate_func=smooth)
        self.add(crop, box)
        self.bring_to_front(box, head)
        self.play(FadeOut(sharp), run_time=0.3)


class Pixels(ShortScene):
    def construct(self):
        crop, box, head = hook_end()
        self.add(crop, box, head)
        crop_g = pixel_image(crop_rgb(LUMA), CROP_H).move_to(crop)
        cell = CROP_H / 24

        with self.say(LINES["squares"]) as l:
            self.play(FadeOut(head, shift=UP * 0.2), run_time=0.6)
            self.add(crop_g)
            self.bring_to_front(box)
            self.play(FadeIn(crop_g), run_time=1.0)
            self.remove(crop)
            self.at(l, "Each one")
            picks = [(4, 3), (13, 5), (20, 9), (6, 19), (16, 20)]
            labels = VGroup()
            br, bc = J.BLOCK_RC
            for (r, c) in picks:
                v = int(LUMA[br - 8 + r, bc - 8 + c])
                pos = crop_g.get_corner(UL) + np.array([(c + 0.5) * cell, -(r + 0.5) * cell, 0])
                sq = Square(cell, color=RED, stroke_width=3).move_to(pos)
                num = MathTex(str(v), font_size=50, color=RED).move_to(pos + UP * 0.5)
                num.set_stroke(BLACK if v < 140 else WHITE, width=4, background=True)
                labels.add(VGroup(sq, num))
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.15) for x in labels], lag_ratio=0.3),
                      run_time=max(1.2, l.remaining - 0.2))

        with self.say(LINES["tiles"]) as l:
            self.play(FadeOut(labels), run_time=0.5)
            L, R = crop_g.get_left()[0], crop_g.get_right()[0]
            Tp, B = crop_g.get_top()[1], crop_g.get_bottom()[1]
            lines = VGroup()
            for i in (1, 2):
                x = L + i * CROP_H / 3
                y = Tp - i * CROP_H / 3
                lines.add(Line([x, Tp, 0], [x, B, 0], color=BLUE, stroke_width=3))
                lines.add(Line([L, y, 0], [R, y, 0], color=BLUE, stroke_width=3))
            self.play(Create(lines), run_time=1.3)
            self.play(box.animate.set_stroke(width=6), run_time=0.5)

        grid, lb, rb, lt, rt, head2 = pixels_end()
        squares = VGroup(*[g[0] for g in grid])
        nums = VGroup(*[g[1] for g in grid])
        with self.say(LINES["smooth"]) as l:
            blk = pixel_image(BLOCK, CROP_H / 3).move_to(crop_g)
            self.add(blk)
            self.bring_to_front(box)
            self.play(FadeOut(crop_g), FadeOut(lines),
                      blk.animate.set(height=grid.height).move_to(grid),
                      box.animate.set(width=grid.width).move_to(grid), run_time=1.2, rate_func=smooth)
            self.add(squares)
            self.bring_to_front(blk, box)
            self.play(FadeOut(blk), FadeOut(box), LaggedStart(*[FadeIn(n) for n in nums], lag_ratio=0.015),
                      run_time=1.2)
            self.at(l, "almost the same")
            self.play(Create(lb), FadeIn(lt, shift=DOWN * 0.15), run_time=0.8)
            self.play(Create(rb), FadeIn(rt, shift=DOWN * 0.15), run_time=0.8)
            self.at(l, "so storing")
            self.play(Write(head2), run_time=1.0)


class Patterns(ShortScene):
    def construct(self):
        grid, lb, rb, lt, rt, head = pixels_end()
        self.add(grid, lb, rb, lt, rt, head)
        our = pixel_image(BLOCK, grid.height).move_to(grid)

        big = 1.9
        first = Group(tile(0, 0, big), tile(0, 1, big), tile(0, 2, big)).arrange(RIGHT, buff=0.4)
        more = Group(tile(1, 1, big), tile(2, 3, big), tile(5, 6, big)).arrange(RIGHT, buff=0.4)
        rows = Group(first, more).arrange(DOWN, buff=1.0).move_to([0, VIS_Y - 0.6, 0])
        names = VGroup(*[X(s, 40, INK).next_to(first[i], DOWN, buff=0.18)
                         for i, s in enumerate(["flat shade", "gentle fade", "stripes"])])
        finer = X(r"finer and finer $\to$", 40, DIM).next_to(more, DOWN, buff=0.18)
        our_small_pos = np.array([-2.35, 4.75, 0])

        with self.say(LINES["trick"]) as l:
            self.play(FadeOut(VGroup(lb, rb, lt, rt, head)), run_time=0.6)
            self.add(our)
            self.play(FadeIn(our), FadeOut(grid), run_time=0.9)
            self.play(our.animate.set(height=1.6).move_to(our_small_pos), run_time=0.9, rate_func=smooth)
            our_l = X("our tile", 40, DIM).next_to(our, RIGHT, buff=0.25)
            self.play(FadeIn(our_l), run_time=0.4)
            for i, phrase in enumerate(["flat shade", "gentle fade", "finer"]):
                self.at(l, phrase)
                self.play(FadeIn(first[i], shift=UP * 0.2), FadeIn(names[i]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in more], lag_ratio=0.3), FadeIn(finer),
                      run_time=max(0.9, l.remaining - 0.1))

        menu = make_menu()
        shown = {0: first[0], 1: first[1], 2: first[2], 9: more[0], 19: more[1], 46: more[2]}
        with self.say(LINES["menu"]) as l:
            self.play(FadeOut(names), FadeOut(finer), FadeOut(our), FadeOut(our_l), run_time=0.6)
            moves = [m.animate.move_to(menu[i]).set(height=menu[i].height) for i, m in shown.items()]
            self.play(*moves, run_time=1.0, rate_func=smooth)
            for i, m in shown.items():
                self.remove(m)
                self.add(menu[i])
            rest = [i for i in sorted(range(64), key=lambda i: (i // 8 + i % 8, i // 8)) if i not in shown]
            self.play(LaggedStart(*[FadeIn(menu[i], scale=0.7) for i in rest], lag_ratio=0.03),
                      run_time=max(1.4, l.remaining - 0.1))

        small = menu_small()
        _, our2, rebuilt_end, o_l, n_l_end, hls_end, check = patterns_end()
        rebuilt = pixel_image(recon(1), 2.5).move_to(rebuilt_end)
        n_l = X("1 pattern", 42, YELLOW).next_to(rebuilt, DOWN, buff=0.18)
        with self.say(LINES["watch"]) as l:
            self.play(*[m.animate.move_to(s).set(height=s.height) for m, s in zip(menu, small)],
                      FadeIn(our2, shift=UP * 0.2), FadeIn(o_l), run_time=0.6, rate_func=smooth)
            done = 0
            hl = VGroup()
            for n, phrase in [(1, "Flat shade"), (2, "Add the fade"), (5, "A few stripes"), (N_KEEP, "and there's")]:
                self.at(l, phrase)
                new_idx = [int(i) for i in ORDER[done:n]]
                fly = [menu[i].copy() for i in new_idx]
                new_img = pixel_image(recon(n), 2.5).move_to(rebuilt_end)
                new_lab = X(f"{n} pattern" + ("s" if n > 1 else ""), 42, YELLOW).move_to(n_l)
                new_hl = VGroup(*[SurroundingRectangle(menu[i], color=YELLOW, buff=0.01, stroke_width=2)
                                  for i in new_idx])
                self.play(LaggedStart(*[f.animate.move_to(rebuilt_end).set(height=2.5).set_opacity(0.0)
                                        for f in fly], lag_ratio=0.12),
                          Create(new_hl), run_time=0.4)
                anims = [FadeIn(new_img), FadeTransform(n_l, new_lab) if done else FadeIn(new_lab)]
                if done:
                    anims.append(FadeOut(rebuilt))
                self.play(*anims, run_time=0.35)
                for f in fly:
                    self.remove(f)
                rebuilt, n_l = new_img, new_lab
                hl.add(*new_hl)
                done = n
            self.play(Write(check), run_time=0.5)


class Recipe(ShortScene):
    def construct(self):
        menu, our, rebuilt, o_l, n_l, hls, check = patterns_end()
        self.add(menu, our, rebuilt, o_l, n_l, hls, check)
        board, bubbles = board_layout()
        head = headline("our tile's recipe")
        key = X("bigger dot $=$ more of that pattern", 38, DIM).next_to(board, DOWN, buff=0.3)

        with self.say(LINES["recipe"]) as l:
            self.play(FadeOut(Group(our, rebuilt, o_l, n_l, check)), FadeOut(hls), run_time=0.6)
            self.play(*[m.animate.move_to(b).set(height=b.height).set_opacity(0.3) for m, b in zip(menu, board)],
                      FadeIn(head, shift=DOWN * 0.2), run_time=1.1, rate_func=smooth)
            self.play(LaggedStart(*[GrowFromCenter(b) for b in bubbles], lag_ratio=0.015), FadeIn(key),
                      run_time=1.6)
            self.at(l, "first few")
            corner = SurroundingRectangle(Group(*[menu[r * 8 + c] for r in range(2) for c in range(5)]),
                                          color=YELLOW, buff=0.03, stroke_width=3)
            self.play(Create(corner), run_time=0.7)
            self.at(l, "The fine stripes")
            fine = SurroundingRectangle(Group(*[menu[r * 8 + c] for r in range(3, 8) for c in range(3, 8)]),
                                        color=DIM, buff=0.03, stroke_width=3)
            self.play(Create(fine), run_time=0.7)

        _, keep_end, zeros, head2, store = recipe_end()
        zero_idx = [i for i in range(64) if QCOEF.ravel()[i] == 0]
        count = X(rf"{N_ZERO} of 64 $\to 0$", 64, YELLOW).move_to(store)
        with self.say(LINES["zero"]) as l:
            self.play(FadeOut(corner), FadeOut(fine), FadeOut(key), run_time=0.5)
            self.play(LaggedStart(*[bubbles[i].animate.scale(0.01).set_opacity(0) for i in zero_idx],
                                  lag_ratio=0.01),
                      LaggedStart(*[FadeIn(z) for z in zeros], lag_ratio=0.01),
                      FadeTransform(head, head2), run_time=1.6)
            self.at(l, "Fifty-four")
            self.play(Write(count), run_time=0.8)
            self.at(l, "And a pile")
            self.play(FadeTransform(count, store), run_time=0.9)
        for i in zero_idx:
            self.remove(bubbles[i])


class Crunchy(ShortScene):
    def construct(self):
        menu, keep, zeros, head, store = recipe_end()
        self.add(menu, keep, zeros, head, store)
        imgs, line = crunchy_layout()
        qt = ValueTracker(QUALITIES[0])
        state = {"idx": -1}

        def show(g):
            v = qt.get_value()
            idx = int(np.argmin([abs(q - v) for q in QUALITIES]))
            if idx != state["idx"]:
                for i, m in enumerate(g):
                    m.set_opacity(1.0 if i == idx else 0.0)
                state["idx"] = idx

        for i, m in enumerate(imgs):
            m.set_opacity(1.0 if i == 0 else 0.0)
        knob = always_redraw(lambda: Dot(line.n2p(qt.get_value()), color=YELLOW, radius=0.14))
        lab = always_redraw(lambda: X(f"quality {int(round(qt.get_value()))}", 48,
                                      YELLOW if qt.get_value() > 12 else RED).next_to(line, DOWN, buff=0.3))
        head2 = headline(r"36 MB $\to$ 3 MB", TEAL)
        note = X(r"after many forwards\ldots", 44, RED).next_to(line, DOWN, buff=1.05)

        with self.say(LINES["crunchy"]) as l:
            self.play(FadeOut(Group(menu, keep, zeros, store)), FadeIn(imgs[0]), FadeTransform(head, head2),
                      run_time=1.0)
            head = head2
            self.remove(imgs[0])
            imgs.add_updater(show)
            self.add(imgs)
            self.play(Create(line), FadeIn(knob), FadeIn(lab), run_time=0.7)
            self.at(l, "Push it")
            self.play(qt.animate.set_value(QUALITIES[-1]), run_time=2.8, rate_func=smooth)
            self.at(l, "a meme")
            self.play(FadeIn(note, shift=UP * 0.15),
                      FadeTransform(head, headline(r"too far $=$ blocks", RED)), run_time=0.8)
        imgs.clear_updaters()


class Outro(ShortScene):
    def construct(self):
        imgs, line = crunchy_layout()
        blocky = imgs[-1]
        knob = Dot(line.n2p(QUALITIES[-1]), color=YELLOW, radius=0.14)
        lab = X(f"quality {QUALITIES[-1]}", 48, RED).next_to(line, DOWN, buff=0.3)
        note = X(r"after many forwards\ldots", 44, RED).next_to(line, DOWN, buff=1.05)
        head = headline(r"too far $=$ blocks", RED)
        self.add(blocky, line, knob, lab, note, head)

        final_w = 5.6
        clean = smooth_photo(final_w).move_to([0, 1.9, 0])
        recipe = Group(*[tile(r, c, 0.5) for r, c in J.zigzag_order()[:16]]).arrange_in_grid(rows=2, buff=0.07)
        recipe.move_to([0, -1.75, 0])
        stored = X(r"is stored as $\downarrow$", 42, DIM).move_to([0, -0.75, 0])

        with self.say(LINES["outro"]) as l:
            self.play(FadeOut(VGroup(line, knob, lab, note, head)),
                      blocky.animate.set(width=final_w).move_to(clean), run_time=0.9, rate_func=smooth)
            self.add(clean)
            self.play(FadeIn(clean), run_time=1.0)
            self.remove(blocky)
            self.at(l, "It's saved")
            self.play(FadeIn(stored, shift=DOWN * 0.15),
                      LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in recipe], lag_ratio=0.06),
                      run_time=max(1.2, l.remaining))

        name = X(CHANNEL_NAME, 64, INK).move_to([0, HEAD_Y, 0])
        btn = RoundedRectangle(width=2.8, height=0.72, corner_radius=0.36, fill_color=RED, fill_opacity=1,
                               stroke_width=0)
        btn_t = X(r"\textsc{Follow}", 36, "#ffffff").move_to(btn)
        follow = VGroup(btn, btn_t).move_to([0, HEAD_Y - 0.95, 0])
        with self.say(LINES["follow"]) as l:
            self.play(Write(name), run_time=0.9)
            self.play(FadeIn(follow, shift=DOWN * 0.15), run_time=0.6)
        self.wait(0.8)


SCENES = ["Hook", "Pixels", "Patterns", "Recipe", "Crunchy", "Outro"]
