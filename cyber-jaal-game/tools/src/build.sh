#!/usr/bin/env bash
# Joins the game source parts into js/game.js (one IIFE). Edit the parts, then run this.
# DEBUG=1 keeps the lines marked /*DBG*/ (test hooks for the automated play-through).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$HERE/../../js/game.js"
if [ "${DEBUG:-0}" = 1 ]; then cat "$HERE"/[0-9]_*.js > "$OUT"; else cat "$HERE"/[0-9]_*.js | grep -v '/\*DBG\*/' > "$OUT"; fi
echo "js/game.js: $(wc -c < "$OUT") bytes"
