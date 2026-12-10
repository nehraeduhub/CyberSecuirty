#!/usr/bin/env bash
# Rebuild all voice clips: collect the lines the game speaks, then synthesise them with Piper.
# Free and offline after the first run (voices are cached in tools/voice/.voices, not committed).
# Needs: python3, ffmpeg, node with Playwright (npm i playwright), and access to huggingface.co once.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; GAME="$(cd "$HERE/../.." && pwd)"; VDIR="$HERE/.voices"
pip install -q piper-tts
mkdir -p "$VDIR"
for v in pratham priyamvada; do
  for f in "hi_IN-$v-medium.onnx" "hi_IN-$v-medium.onnx.json"; do
    [ -s "$VDIR/$f" ] || curl -fL "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/$v/medium/$f" -o "$VDIR/$f"
  done
done
for v in arctic l2arctic; do
  for f in "en_US-$v-medium.onnx" "en_US-$v-medium.onnx.json"; do
    [ -s "$VDIR/$f" ] || curl -fL "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/$v/medium/$f" -o "$VDIR/$f"
  done
done
node "$HERE/collect.js" "$HERE/lines.json"
python3 -W ignore "$HERE/build.py" "$HERE/lines.json" "$VDIR" "$GAME"
