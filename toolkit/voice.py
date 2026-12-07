"""Text-to-speech with an on-disk cache.

Backend: Kokoro (open model, runs locally on CPU, no API key).
Model files: download kokoro-v1.0.onnx and voices-v1.0.bin from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
and point KOKORO_DIR at their folder (default /opt/tts).

Every clip is cached by a hash of (voice, speed, text), so re-rendering a scene
only synthesises lines whose wording changed.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import soundfile as sf

VOICE = os.environ.get("NARRATOR_VOICE", "af_heart")
SPEED = float(os.environ.get("NARRATOR_SPEED", "1.0"))
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", "/opt/tts"))
CACHE = Path(os.environ.get("VOICE_CACHE", Path(__file__).resolve().parent.parent / ".voice_cache"))

_engine = None


def _kokoro():
    global _engine
    if _engine is None:
        from kokoro_onnx import Kokoro
        _engine = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    return _engine


def synth(text: str, voice: str = VOICE, speed: float = SPEED) -> tuple[Path, float]:
    """Return (wav_path, duration_seconds) for a narration line."""
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    path = CACHE / f"{key}.wav"
    if not path.exists():
        samples, sr = _kokoro().create(text, voice=voice, speed=speed, lang="en-us")
        sf.write(path, samples, sr)
    info = sf.info(path)
    return path, info.frames / info.samplerate
