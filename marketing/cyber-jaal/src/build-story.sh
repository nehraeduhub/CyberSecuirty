#!/usr/bin/env bash
# Cyber Jaal story video in the owner's voice.
# Usage: src/build-story.sh <stories/epNN.json> <work dir> <out.mp4>
# Env: KOKORO_DIR, ASR_DIR (narration), CLONE_REF (owner's reference wav), CONVERT (voice-clone convert.py), JOBS (4)
# Steps: narration (Kokoro hm_omega, voice direction + QC) -> owner's voice (kNN-VC convert.py, +3 Hz like the reels)
#        -> music (tension) + sfx, ducked under the voice, -14 LUFS -> frames (story.html) -> H.264 MP4 + cover.
set -euo pipefail
SRC=$(cd "$(dirname "$0")" && pwd); T=$(cd "$SRC/../../reels/tools" && pwd)
EP=$1; W=$2; OUT=$3; J=${JOBS:-4}; mkdir -p "$W" "$(dirname "$OUT")"
[ -f "$W/timeline.json" ] || SPEED=${SPEED:-1.0} python3 "$SRC/voice.py" "$EP" "$W"
[ -f "$W/clone/voice.wav" ] || python3 "$CONVERT" "$CLONE_REF" "$W/clone" "$W/voice.wav"
HZ=$(python3 -c "
import sys, soundfile as sf, numpy as np; sys.path.insert(0, '$T'); import voice_qc
s, sr = sf.read('$W/clone/voice.wav'); s = s / max(1e-9, np.abs(s).max()); print(voice_qc.f0_median(s.astype('float32'), sr))")
ffmpeg -nostdin -v error -y -i "$W/clone/voice.wav" -af "rubberband=pitch=$(python3 -c "print(($HZ+3)/$HZ)"):formant=preserved:pitchq=quality" "$W/owner.wav"
# TEMPO (e.g. 1.05 = 5 % faster): the owner's voice is sped up and every time in the timeline scaled to match
TEMPO=${TEMPO:-1.0}
python3 - "$W" "$TEMPO" <<'PY'
import json, os, sys
W, k = sys.argv[1], float(sys.argv[2]); o, t = W + '/timeline.orig.json', W + '/timeline.json'
if not os.path.exists(o): os.rename(t, o)
T = json.load(open(o, encoding='utf-8')); f = lambda x: round(x / k, 3)
T['total'] = f(T['total'])
for s in T['scenes']:
    for key in ('start', 'end', 'until'): s[key] = f(s[key])
    s['sents'] = [[f(a), f(b), x] for a, b, x in s['sents']]
json.dump(T, open(t, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
PY
[ "$TEMPO" = "1.0" ] || { ffmpeg -nostdin -v error -y -i "$W/owner.wav" -af "rubberband=tempo=$TEMPO:pitchq=quality" "$W/owner-t.wav" && mv "$W/owner-t.wav" "$W/owner.wav"; }
TOTAL=$(python3 -c "import json;print(json.load(open('$W/timeline.json'))['total'])")
python3 -I "$SRC/music.py" "$(python3 -c "import json;print(json.load(open('$W/timeline.json')).get('music','tension'))")" "$TOTAL" "$W/music.wav" "$(python3 -c "import json;print(json.load(open('$W/timeline.json'))['ep'])")" >/dev/null
# soft music under the shayari (scenes with "music": "soft"), full level elsewhere
MV=$(python3 -c "
import json;T=json.load(open('$W/timeline.json'));r=[(s['start']-.3,s['until']) for s in T['scenes'] if s.get('music')=='soft']
print('*'.join(f'(1-0.55*between(t,{a:.2f},{b:.2f}))' for a,b in r) or '1')")
python3 - "$W" <<'PY'
import json, sys
W = sys.argv[1]; T = json.load(open(W + '/timeline.json', encoding='utf-8'))
sc = {f"{i}-{s['type']}": [s['start'], s['until']] for i, s in enumerate(T['scenes'])}
cards = [s['start'] + .2 + k * .9 for s in T['scenes'] if s['type'] in ('reveal', 'tips') for k in range(4)]
spark = [s['start'] + .5 for s in T['scenes'] if s['type'] in ('lesson', 'help', 'cta')]
json.dump({'total': T['total'], 'scenes': sc, 'marks': {'cards': cards, 'sparkles': spark}}, open(W + '/sfx.json', 'w'))
PY
python3 -I "$T/sfx.py" "$W/sfx.json" "$W/sfx.wav" >/dev/null
VG=$(python3 -c "
import subprocess,re;o=subprocess.run(['ffmpeg','-i','$W/owner.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
i=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]);print(round(10**((-16-i)/20),3))")
ffmpeg -nostdin -v error -y -i "$W/music.wav" -i "$W/sfx.wav" -i "$W/owner.wav" -filter_complex \
 "[2]aresample=48000,volume=$VG,apad,asplit[vo1][sc];[0]volume='0.55*$MV':eval=frame[m];[m][sc]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500[md];[1]volume=0.35[fx];[md][vo1][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map "[a]" -ar 48000 -ac 2 "$W/mix.wav"
N=$(python3 -c "import math;print(math.ceil($TOTAL*30))"); rm -rf "$W/frames"; mkdir -p "$W/frames"
for k in $(seq 0 $((J-1))); do node "$SRC/render.js" "$W" "$W/frames" "$((N*k/J)),$((N*(k+1)/J))" & done; wait
[ "$(ls "$W/frames" | wc -l)" -eq "$N" ] || { echo "FRAMES MISSING"; exit 1; }
ffmpeg -nostdin -v error -y -framerate 30 -i "$W/frames/f%05d.jpg" -i "$W/mix.wav" -c:v libx264 -preset medium -crf 26 -tune animation -pix_fmt yuv420p \
 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
node "$SRC/render.js" "$W" "$W/frames" cover "${OUT%.mp4}.jpg"
echo "done: $OUT ($TOTAL s, voice $HZ Hz +3)"
