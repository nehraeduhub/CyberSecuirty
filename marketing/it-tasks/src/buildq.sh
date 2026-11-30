#!/usr/bin/env bash
# Build every episode that has its cloned voice ($WORK/clone-out/epNNN.wav) but no finished video in out/ (or those given).
# Usage: WORK=... src/buildq.sh [N ...]
set -uo pipefail
SRC=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$SRC/.." && pwd)
if [ $# -gt 0 ]; then L="$*"; else
  L=$(for f in "$WORK"/clone-out/ep*.wav; do n=$(basename "$f" .wav); n=$((10#${n#ep})); ls "$ROOT"/out/$(printf '%03d' $n)-*.mp4 >/dev/null 2>&1 || echo $n; done)
fi
for n in $L; do JOBS=${JOBS:-3} "$SRC/batch.sh" build "$n" 2>&1 | grep -E "^done|FRAMES|rror"; done
echo "queue done"
