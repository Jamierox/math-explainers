"""Text-to-speech with word timings and an on-disk cache.

Backend: Kokoro (open model, runs locally on CPU, no API key). Use the export
that reports phoneme durations, so captions can follow the voice word by word:

    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx
      -> save as $KOKORO_DIR/kokoro-v1.0-timed.onnx
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

KOKORO_DIR defaults to /opt/tts. Without the timed model the older
kokoro-v1.0.onnx still works, and captions fall back to estimated timing.

Every clip is cached by a hash of (model, voice, speed, text); its word timings
sit next to it as JSON, so re-rendering only synthesises lines that changed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

import soundfile as sf

VOICE = os.environ.get("NARRATOR_VOICE", "af_heart")
SPEED = float(os.environ.get("NARRATOR_SPEED", "1.0"))
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", "/opt/tts"))
CACHE = Path(os.environ.get("VOICE_CACHE", Path(__file__).resolve().parent.parent / ".voice_cache"))
LANG = "en-us"

_engine = None


def _model_path() -> Path:
    timed = KOKORO_DIR / "kokoro-v1.0-timed.onnx"
    return timed if timed.exists() else KOKORO_DIR / "kokoro-v1.0.onnx"


def _kokoro():
    global _engine
    if _engine is None:
        from kokoro_onnx import Kokoro
        _engine = Kokoro(str(_model_path()), str(KOKORO_DIR / "voices-v1.0.bin"))
    return _engine


@dataclass
class Clip:
    path: Path
    duration: float
    word_starts: list[float] | None  # one start time (s) per whitespace-separated word of the text


_SKIP = set(" ,.!?;:—–-…\"'()ˈˌ")


def _phones(s: str) -> str:
    return "".join(ch for ch in s if ch not in _SKIP)


def _word_starts(text: str, timings) -> list[float] | None:
    """Map phoneme timings back onto the words of `text`.

    The phonemiser works on whole sentences and may merge short words ("in the"
    becomes one sound group), so words are matched by aligning each word's own
    phonemes against the timed phoneme stream rather than by counting gaps.
    """
    import difflib

    spoken = [(t.phoneme, t.start) for t in timings if t.phoneme not in _SKIP]
    if not spoken:
        return None
    a = "".join(p for p, _ in spoken)
    tok = _kokoro().tokenizer
    words = text.split()
    b, word_at = "", []
    for w in words:
        word_at.append(len(b))
        b += _phones(tok.phonemize(w, LANG))
    b_to_a = {}
    for blk in difflib.SequenceMatcher(None, b, a, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            b_to_a[blk.a + k] = blk.b + k
    ends = word_at[1:] + [len(b)]
    starts = []
    for i0, i1 in zip(word_at, ends):
        hit = next((b_to_a[i] for i in range(i0, i1) if i in b_to_a), None)
        if hit is None:  # nothing matched: place it proportionally inside the stream
            hit = min(len(a) - 1, round(len(a) * i0 / max(len(b), 1)))
        starts.append(spoken[hit][1])
    # keep them in order
    for i in range(1, len(starts)):
        starts[i] = max(starts[i], starts[i - 1])
    return starts


def synth(text: str, voice: str = VOICE, speed: float = SPEED) -> Clip:
    """Synthesise (or load from cache) one narration line."""
    CACHE.mkdir(parents=True, exist_ok=True)
    model = _model_path().name
    key = hashlib.sha1(f"{model}|{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    path = CACHE / f"{key}.wav"
    meta = CACHE / f"{key}.json"
    if not path.exists() or not meta.exists():
        k = _kokoro()
        if getattr(k, "has_timings", False):
            samples, sr, timings = k.create_timed(text, voice=voice, speed=speed, lang=LANG)
            starts = _word_starts(text, timings)
        else:
            samples, sr = k.create(text, voice=voice, speed=speed, lang=LANG)
            starts = None
        sf.write(path, samples, sr)
        meta.write_text(json.dumps({"text": text, "word_starts": starts}))
    info = sf.info(path)
    starts = json.loads(meta.read_text())["word_starts"]
    return Clip(path, info.frames / info.samplerate, starts)
