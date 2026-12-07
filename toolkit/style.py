"""Channel look: a 3b1b-inspired dark palette and default render settings."""
from manim import config, ManimColor

CHANNEL_NAME = "Hidden Math"          # placeholder: change once the channel is named
TAGLINE = "the math hiding in everyday things"

BG = ManimColor("#0f0f14")
INK = ManimColor("#ece6e2")           # main text colour (off-white)
DIM = ManimColor("#7a7a85")
BLUE = ManimColor("#58c4dd")          # 3b1b-ish signature blue
TEAL = ManimColor("#5cd0b3")
YELLOW = ManimColor("#ffd15c")
RED = ManimColor("#fc6255")
GREEN = ManimColor("#83c167")
PURPLE = ManimColor("#9a72ac")
WAVE_COLORS = [YELLOW, BLUE, TEAL, GREEN, PURPLE, RED, "#f0ac5f", "#c7e9f1"]

FONT = "DejaVu Sans"                  # always available; swap for a brand font later


def apply_defaults():
    config.background_color = BG


# --- Vertical (Shorts / Reels) ----------------------------------------------
# 9:16 frame in Manim units: 8 wide x 14.22 tall (1 unit = 135 px at 1080x1920).
V_FRAME_W, V_FRAME_H = 8.0, 8.0 * 16 / 9
# App UI covers the top ~8% (search/camera) and bottom ~22% (caption, handle,
# music); the like/comment/share column sits on the right edge.
SAFE_TOP_Y = V_FRAME_H / 2 - 0.08 * V_FRAME_H        # ≈ 5.97
SAFE_BOTTOM_Y = -V_FRAME_H / 2 + 0.22 * V_FRAME_H    # ≈ -3.98
SAFE_RIGHT_X = V_FRAME_W / 2 - 0.9                   # keep text left of the buttons
CAPTION_Y = -4.3                                     # low, just inside the bottom UI band


def use_vertical():
    """Switch the render to 9:16. Call at the top of a scene file, before any Scene class.

    Keeps the quality chosen on the command line: -ql (854x480) becomes 480x854,
    -qh (1920x1080) becomes 1080x1920; an explicit `-r 1080,1920` is left as is.
    """
    w, h = config.pixel_width, config.pixel_height
    if w > h:
        config.pixel_width, config.pixel_height = h, w
    config.frame_height = V_FRAME_H
    config.frame_width = V_FRAME_W
    config.background_color = BG
