#!/usr/bin/env bash
# Render every section of this video and join them into final.mp4.
#   ./render.sh          1080p30 final render (YouTube-ready)
#   ./render.sh -ql      quick 480p preview
#   NARRATION=off ./render.sh -ql   silent layout pass
set -euo pipefail
cd "$(dirname "$0")"
QUALITY="${1:--qh}"
EXTRA=()
[ "$QUALITY" = "-qh" ] && EXTRA=(--frame_rate 30)
MANIM="${MANIM:-manim}"
SCENES=$(python3 - <<'PY'
import ast
tree = ast.parse(open("scene.py").read())
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SCENES":
        print(" ".join(ast.literal_eval(node.value)))
PY
)
for s in $SCENES; do
  echo ">> $s"
  "$MANIM" "$QUALITY" "${EXTRA[@]}" --disable_caching scene.py "$s"
done
case "$QUALITY" in
  -ql) DIR=480p15 ;; -qm) DIR=720p30 ;; -qh) DIR=1080p30 ;; -qp) DIR=1440p60 ;; -qk) DIR=2160p60 ;; *) DIR=1080p60 ;;
esac
LIST=$(mktemp)
for s in $SCENES; do echo "file '$PWD/media/videos/scene/$DIR/$s.mp4'" >> "$LIST"; done
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -c copy final.mp4
rm -f "$LIST"
python3 ../../toolkit/export_script.py scene.py > script.md
echo "done: $(pwd)/final.mp4  ($(ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4)s)"
