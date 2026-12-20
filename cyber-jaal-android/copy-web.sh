#!/usr/bin/env bash
# Copies the finished web game (../cyber-jaal-game) into www/, the folder Capacitor packs into the app.
# Run the web build first (tools/src/build.sh, i18n, voice, build-sw.js), as for the Hostinger zip.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; GAME="$HERE/../cyber-jaal-game"
if grep -q "DBG" "$GAME/js/game.js" "$GAME/js/en/game.js"; then echo "game.js is a DEBUG build: run 'bash tools/src/build.sh' in cyber-jaal-game first" >&2; exit 1; fi
rm -rf "$HERE/www"; mkdir -p "$HERE/www"
cp "$GAME/index.html" "$GAME/manifest.webmanifest" "$HERE/www/"
cp -r "$GAME/js" "$GAME/assets" "$GAME/audio" "$HERE/www/"
echo "www ready: $(du -sh "$HERE/www" | cut -f1), $(find "$HERE/www" -type f | wc -l) files"
