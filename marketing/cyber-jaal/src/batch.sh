#!/usr/bin/env bash
# Batch production for Cyber Jaal episodes.
#   src/batch.sh voice 3 4 5     narration for each episode (Kokoro + QC) -> $WORK/epNNN/voice.wav, timeline.json,
#                                and a copy in $WORK/clone-in/epNNN.wav for the voice-clone step
#   (clone step, run by hand:  python3 <vc>/convert.py <owner ref> $WORK/clone-out $WORK/clone-in/ep003.wav ...)
#   src/batch.sh build 3 4 5     owner's voice from $WORK/clone-out -> music, sfx, frames -> out/NNN-Title.mp4 + .jpg
# Env: WORK (default: scratchpad/cj/work), KOKORO_DIR, ASR_DIR, JOBS (3), TEMPO (1.05)
set -euo pipefail
SRC=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$SRC/.." && pwd)
WORK=${WORK:?set WORK}; mode=$1; shift
mkdir -p "$WORK/clone-in" "$WORK/clone-out" "$ROOT/out"
for n in "$@"; do
  e=$(printf '%03d' "$n"); J="$ROOT/stories/ep$e.json"; W="$WORK/ep$e"
  [ -f "$J" ] || { echo "missing $J"; continue; }
  if [ "$mode" = voice ]; then
    [ -f "$W/timeline.json" ] || [ -f "$W/timeline.orig.json" ] || SPEED=1.0 python3 "$SRC/voice.py" "$J" "$W" 2>&1 | grep -E "QC:|total" || true
    cp "$W/voice.wav" "$WORK/clone-in/ep$e.wav"
  else
    [ -f "$WORK/clone-out/ep$e.wav" ] || { echo "no clone for $e"; continue; }
    mkdir -p "$W/clone"; cp "$WORK/clone-out/ep$e.wav" "$W/clone/voice.wav"
    name=$(python3 -c "import json,re;t=json.load(open('$J',encoding='utf-8'))['title'];print(re.sub(r'[^A-Za-z0-9]+','-',t).strip('-'))")
    TEMPO=${TEMPO:-1.05} JOBS=${JOBS:-3} "$SRC/build-story.sh" "$J" "$W" "$ROOT/out/$e-$name.mp4" 2>&1 | grep -E "^done|FRAMES|Error" || true
    rm -rf "$W/frames"
  fi
done
