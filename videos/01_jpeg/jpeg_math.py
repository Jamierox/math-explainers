"""The actual JPEG math used by the animation, so every number on screen is real.

Pure numpy: an 8x8 DCT-II (orthonormal), the standard JPEG luminance
quantisation table, zig-zag ordering, and a procedurally drawn photo (no
copyrighted imagery needed).
"""
from __future__ import annotations

import numpy as np

N = 8

# Orthonormal DCT-II matrix: row k is the k-th cosine wave sampled at 8 pixels.
_n = np.arange(N)
C = np.array([np.cos(np.pi * (2 * _n + 1) * k / (2 * N)) for k in range(N)])
C *= np.sqrt(2 / N)
C[0] /= np.sqrt(2)

# Standard JPEG luminance quantisation table (ITU T.81, Annex K) at quality 50.
Q50 = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99],
], dtype=float)


def wave(k: int, x):
    """k-th DCT cosine as a continuous function of pixel position x (pixel centres at 0..7)."""
    return np.cos(np.pi * (2 * np.asarray(x) + 1) * k / (2 * N))


def dct1(row):
    return C @ np.asarray(row, float)


def idct1(coef):
    return C.T @ np.asarray(coef, float)


def dct2(block):
    return C @ (np.asarray(block, float) - 128) @ C.T


def idct2(coef):
    return C.T @ coef @ C + 128


def basis_tile(u: int, v: int) -> np.ndarray:
    """2D basis pattern for vertical frequency u, horizontal frequency v (values -1..1)."""
    return np.outer(wave(u, _n), wave(v, _n))


def qtable(quality: int) -> np.ndarray:
    """libjpeg's quality scaling of the base table."""
    q = max(1, min(100, quality))
    s = 5000 / q if q < 50 else 200 - 2 * q
    return np.clip(np.floor((Q50 * s + 50) / 100), 1, 255)


def quantize(coef, quality=50):
    return np.round(coef / qtable(quality))


def dequantize(qcoef, quality=50):
    return qcoef * qtable(quality)


def zigzag_order(n=N):
    """(row, col) pairs in JPEG zig-zag order."""
    idx = sorted(((r, c) for r in range(n) for c in range(n)),
                 key=lambda rc: (rc[0] + rc[1], rc[0] if (rc[0] + rc[1]) % 2 else -rc[0]))
    return idx


def compress_image(img: np.ndarray, quality: int) -> np.ndarray:
    """Round-trip a grayscale image through block DCT + quantisation."""
    h, w = img.shape
    out = np.zeros_like(img, dtype=float)
    for r in range(0, h, N):
        for c in range(0, w, N):
            b = img[r:r + N, c:c + N]
            out[r:r + N, c:c + N] = idct2(dequantize(quantize(dct2(b), quality), quality))
    return np.clip(out, 0, 255)


def make_photo(h=192, w=256, seed=3) -> np.ndarray:
    """A small procedural 'photo': sky gradient, sun, layered hills, a lake with ripples. RGB uint8."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    sky_top, sky_bot = np.array([40, 70, 140]), np.array([250, 170, 110])
    t = (y / (h * 0.62))[..., None]
    img = sky_top * (1 - t) + sky_bot * t
    # sun
    d = np.hypot(x - w * 0.68, y - h * 0.40)
    sun = np.clip(1 - (d - 17) / 2.0, 0, 1)[..., None]
    glow = np.exp(-(d / 45) ** 2)[..., None] * 0.35
    img = img * (1 - glow) + np.array([255, 220, 150]) * glow
    img = img * (1 - sun) + np.array([255, 240, 200]) * sun
    # hills (back and front)
    for base, amp, freq, phase, col in [
        (0.52, 10, 2.2, 0.4, [95, 80, 120]),
        (0.60, 8, 3.7, 1.9, [45, 70, 60]),
    ]:
        ridge = h * base + amp * np.sin(freq * np.pi * x / w + phase) + 3 * np.sin(11 * np.pi * x / w)
        m = np.clip((y - ridge) / 1.2, 0, 1)[..., None]
        img = img * (1 - m) + np.array(col) * m
    # lake with reflected light and ripples
    lake_top = h * 0.72
    m = np.clip((y - lake_top) / 1.0, 0, 1)[..., None]
    ripple = 12 * np.sin(y * 1.3 + 2 * np.sin(x / 9.0))
    shine = np.exp(-((x - w * 0.68) / 14) ** 2) * 90
    lake = np.stack([30 + shine * 0.9 + ripple, 50 + shine * 0.7 + ripple, 90 + shine * 0.4 + ripple], -1)
    img = img * (1 - m) + lake * m
    img += rng.normal(0, 2.0, img.shape)  # a little sensor noise
    return np.clip(img, 0, 255).astype(np.uint8)


def luma(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


# The block the video zooms into: it straddles the sun's edge, so it has real structure.
BLOCK_RC = (72, 152)  # top-left pixel (row, col), multiple of 8


def demo_block(photo=None) -> np.ndarray:
    photo = make_photo() if photo is None else photo
    r, c = BLOCK_RC
    return np.round(luma(photo)[r:r + N, c:c + N])
