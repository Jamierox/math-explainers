# math-explainers

Short (under 5 min) 3Blue1Brown-style explainers about **the math hiding in everyday things**, animated with [Manim](https://www.manim.community/) and narrated with a local text-to-speech model.

| # | Video | Status |
|---|-------|--------|
| 01 | [How your phone shrinks a photo 10× (JPEG)](videos/01_jpeg/) | ✅ 16:9, 4:00: [`renders/01_jpeg_v1_landscape.mp4`](renders/) |
| 01s | [Your phone deletes 90% of every photo](videos/01_jpeg_short/): Shorts/Reels cut | ✅ 9:16, ~76 s, synced captions: [`renders/01_jpeg_v5_short.mp4`](renders/) |
| … | 23 more in the [idea bank](IDEAS.md) | 💡 |

## Repo layout
```
IDEAS.md                  idea bank: hooks, core math and visual beats for future videos
toolkit/
  style.py                channel palette, font, channel name
  narrated_scene.py       NarratedScene: keeps animations in step with the voiceover
  voice.py                Kokoro TTS with a clip cache
  components.py           title/end cards, pixel images, number grids, pipelines
  export_script.py        pulls the narration out of a scene file into script.md
videos/NN_topic/
  scene.py                the video, one Manim Scene class per section
  script.md               narration (generated, read-only)
  render.sh               render all sections and join them into final.mp4
  captions.py             word-by-word burned-in captions for Shorts / Reels
templates/new_video/      starting point for the next video
renders/                  finished videos kept in the repo (force-added; *.mp4 is otherwise ignored)
```

## Setup (once)
```bash
# system libraries (Debian/Ubuntu; on macOS: brew install cairo pango ffmpeg + MacTeX)
sudo apt-get install -y libcairo2-dev libpango1.0-dev pkg-config ffmpeg \
    texlive-latex-base texlive-latex-extra texlive-fonts-recommended dvisvgm cm-super
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# voice model (~350 MB), from the kokoro-onnx releases
mkdir -p ~/tts && cd ~/tts
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
# same voice with word timings (used for caption sync; preferred when present)
curl -L -o kokoro-v1.0-timed.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx
export KOKORO_DIR=~/tts
```

## Rendering
```bash
cd videos/01_jpeg
NARRATION=off manim -ql scene.py WavesBuildRow   # fast silent preview of one section
./render.sh -ql                                  # whole video, 480p, with voice
./render.sh                                      # final 1080p30 → final.mp4
```
Voice settings: `NARRATOR_VOICE` (default `af_heart`; try `am_michael`, `bm_george`, `af_bella`) and `NARRATOR_SPEED` (default `1.0`). Voice clips are cached in `.voice_cache/`, so only edited lines are re-synthesised.

## Writing narration
Narration lives next to the animation it describes:
```python
with self.say("Each square becomes a number from 0 to 255.") as line:
    self.play(FadeIn(grid), run_time=line.duration * 0.5)
    self.play(Indicate(grid[0]), run_time=line.remaining)
```
`say()` synthesises the line, places the audio at the current time, and on exit waits until the line has finished. `line.duration`, `line.elapsed` and `line.remaining` let animations stretch to fit the voice.

## Shorts / Reels (vertical)
`videos/01_jpeg_short/` shows the vertical workflow:
- Call `use_vertical()` (from `toolkit/style.py`) at the top of the scene file. The frame becomes 8 × 14.22 units, and the render is 1080×1920 with `./render.sh`.
- Subclass `NarratedScene` with `captions = True` to get word-by-word captions synced to each `say()` line. With the timed model, each word lights up when it is actually spoken; captions read the scene clock, so they never drift.
- `NARRATION_LOG=1` prints, per line, the speech length and how long its animations ran (an overrun means dead air after the voice).
- `render.sh` pads each section's audio to its video length before joining, so the voice can't slide ahead of the picture.
- Keep visuals between `SAFE_TOP_Y` and `SAFE_BOTTOM_Y`, and left of `SAFE_RIGHT_X`. The YouTube/Instagram buttons and text cover the rest.
- Aim for a hook in the first 2 s and something new every 5–8 s. End on an image that echoes the opening so the video loops.

## Making the next video
1. Pick an idea from `IDEAS.md`.
2. `cp -r templates/new_video videos/02_check_digits`
3. Write the scenes and narration in `scene.py`, previewing with `NARRATION=off manim -ql`.
4. `./render.sh`, then upload `final.mp4`.

Rendered videos (`*.mp4`), `media/` and the voice cache are git-ignored.
