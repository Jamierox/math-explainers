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
