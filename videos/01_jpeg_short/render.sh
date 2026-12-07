#!/usr/bin/env bash
# Render the vertical Short / Reel and join the sections into final_short.mp4.
#   ./render.sh          1080x1920, 30 fps (upload-ready)
#   ./render.sh -ql      quick 480x854 preview
#   NARRATION=off ./render.sh -ql   silent layout pass
set -euo pipefail
cd "$(dirname "$0")"
QUALITY="${1:--qh}"
MANIM="${MANIM:-manim}"
EXTRA=()
[ "$QUALITY" = "-qh" ] && EXTRA=(--frame_rate 30)
SCENES=$(python3 - <<'PY'
import ast
tree = ast.parse(open("scene.py").read())
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SCENES":
        print(" ".join(ast.literal_eval(node.value)))
PY
)
STAMP=$(mktemp); sleep 1
for s in $SCENES; do
  echo ">> $s"
  "$MANIM" "$QUALITY" "${EXTRA[@]}" --disable_caching scene.py "$s"
done
# Join the sections. Each section's audio stops when the last word ends, but its video
# can run on a little longer, so the audio is padded with silence to the exact video
# length first. (Joining the raw tracks would slide the voice ahead of the picture.)
TMP=$(mktemp -d)
: > "$TMP/v.txt"; : > "$TMP/a.txt"
for s in $SCENES; do
  # scene.py switches the frame to 9:16, so the output folder is e.g. 1920p30 or 854p15
  f=$(find media/videos/scene -name "$s.mp4" -newer "$STAMP" -not -path "*partial*" | head -1)
  vd=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$f")
  ffmpeg -v error -y -i "$f" -map 0:a:0 -af "apad,atrim=end=$vd" -ar 48000 -ac 2 "$TMP/$s.wav"
  echo "file '$PWD/$f'" >> "$TMP/v.txt"
  echo "file '$TMP/$s.wav'" >> "$TMP/a.txt"
done
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/v.txt" -map 0:v -c copy "$TMP/video.mp4"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/a.txt" -c copy "$TMP/audio.wav"
ffmpeg -v error -y -i "$TMP/video.mp4" -i "$TMP/audio.wav" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 192k -movflags +faststart -shortest final_short.mp4
rm -rf "$TMP" "$STAMP"
python3 ../../toolkit/export_script.py scene.py > script.md
echo "done: $(pwd)/final_short.mp4  ($(ffprobe -v error -show_entries format=duration -of csv=p=0 final_short.mp4)s)"
