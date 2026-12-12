#!/usr/bin/env bash
# Makes the upload for Hostinger (or any static host): dist/cyber-jaal-hostinger.zip
# Holds only what players need: index.html, manifest, service worker, .htaccess, js/, assets/, audio/.
# Run after the full build (game.js, i18n, voice, build-sw.js). See HOSTINGER.md.
set -euo pipefail
GAME="$(cd "$(dirname "$0")/../.." && pwd)"; OUT="$GAME/dist"; PKG="$OUT/cyber-jaal"
rm -rf "$OUT"; mkdir -p "$PKG"
cd "$GAME"
if grep -q "DBG" js/game.js js/en/game.js; then echo "js/game.js is a DEBUG build: run 'bash tools/src/build.sh' first" >&2; exit 1; fi
cp index.html manifest.webmanifest sw.js .htaccess "$PKG/"
cp -r js assets audio "$PKG/"
mkdir -p "$PKG/.well-known"
# for the Play Store app later: fill in and rename to assetlinks.json (see HOSTINGER.md, step 7)
cp tools/app/assetlinks.template.json "$PKG/.well-known/assetlinks.template.json"
(cd "$OUT" && zip -qr -9 cyber-jaal-hostinger.zip cyber-jaal)
echo "Ready: $OUT/cyber-jaal-hostinger.zip ($(du -h "$OUT/cyber-jaal-hostinger.zip" | cut -f1), $(find "$PKG" -type f | wc -l) files)"
