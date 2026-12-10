"""Makes the game's voice clips from lines.json with Piper (free, offline, open-source TTS).

Each line has: id (file name), prof (speaker profile), say (text already normalised for speech).
Voices: Piper Hindi "priyamvada" (female) and "pratham" (male), both CC BY-NC-SA 4.0.
Speakers are made distinct with pitch, speed and a phone-line filter (ffmpeg).

Usage: python3 build.py lines.json VOICE_DIR GAME_DIR
  VOICE_DIR holds hi_IN-pratham-medium.onnx(.json) and hi_IN-priyamvada-medium.onnx(.json)
  Writes each clip to tools/voice/clips/<id>.mp3 (clips that already exist are kept), then joins the clips
  the game uses into a few packs, GAME_DIR/audio/v<n>-<hash>.mp3, and writes GAME_DIR/js/voice-index.js
  with each clip's pack, offset and length. Few files load faster and keep the game small to host.
"""
import json, os, subprocess, sys, tempfile, wave
from piper import PiperVoice
from piper.config import SynthesisConfig

lines_path, vdir, game = sys.argv[1], sys.argv[2], sys.argv[3]
import hashlib
audio = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips")
packdir = os.path.join(game, "audio")
os.makedirs(audio, exist_ok=True)
os.makedirs(packdir, exist_ok=True)
PACK_BYTES = 1_000_000

PHONE = "highpass=f=300,lowpass=f=3400"
# profile: voice, pitch factor, speaking length (>1 = slower), extra ffmpeg filter
PROFILES = {
    "nar":  ("priyamvada", 1.00, 1.00, None),   # narrator
    "f":    ("priyamvada", 1.05, 0.98, None),   # Inspector Meera, wife, bank, 112
    "girl": ("priyamvada", 1.15, 0.94, None),   # daughter Anjali, college student
    "ivr":  ("priyamvada", 1.00, 1.06, PHONE),  # 1930 / 100 helpline recording
    "me":   ("pratham",    1.00, 1.00, None),   # the player (Ramesh)
    "mef":  ("priyamvada", 1.02, 1.00, None),   # the player when the hero is a woman (Anjali, Lakshmi)
    "m":    ("pratham",    0.95, 1.00, None),   # rickshaw driver, chaiwala
    "cop":  ("pratham",    0.92, 1.04, None),   # Head Constable Yadav
    "old":  ("pratham",    0.90, 1.15, None),   # Sharma ji, Master ji
    "scam": ("pratham",    0.88, 0.95, PHONE),  # scam caller on the phone
    "boss": ("pratham",    0.82, 1.08, None),   # fake IPS officer, gang leaders
    "boy":  ("pratham",    1.12, 0.94, None),   # young men: the son in Kota, students
    "fscam":("priyamvada", 0.97, 1.00, PHONE),  # woman scam caller (honey trap, sextortion) on a phone line
}

voices = {}
def voice(name):
    if name not in voices:
        voices[name] = PiperVoice.load(os.path.join(vdir, f"hi_IN-{name}-medium.onnx"))
    return voices[name]

lines = json.load(open(lines_path, encoding="utf-8"))
made = kept = 0
for i, ln in enumerate(lines):
    out = os.path.join(audio, ln["id"] + ".mp3")
    if os.path.exists(out):
        kept += 1
        continue
    vname, pitch, length, extra = PROFILES.get(ln["prof"], PROFILES["nar"])
    v = voice(vname)
    rate = v.config.sample_rate
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav = tmp.name
    with wave.open(wav, "wb") as w:
        v.synthesize_wav(ln["say"], w, syn_config=SynthesisConfig(length_scale=length))
    # pitch shift that keeps the speed: resample, then stretch back
    filt = [f"asetrate={int(rate * pitch)}", f"aresample={rate}", f"atempo={1 / pitch:.4f}"] if pitch != 1 else []
    if extra:
        filt.append(extra)
    filt.append("silenceremove=start_periods=1:start_threshold=-50dB")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", ",".join(filt),
                    "-ac", "1", "-ar", "22050", "-b:a", "40k", out], check=True)
    os.remove(wav)
    made += 1
    if made % 50 == 0:
        print(f"{made} clips made…", flush=True)

ids = sorted({ln["id"] for ln in lines if os.path.exists(os.path.join(audio, ln["id"] + ".mp3"))})
# join the clips into packs of about PACK_BYTES; the pack name carries a hash so browsers never mix old and new
for f in os.listdir(packdir):
    if f.endswith((".bin", ".mp3")):
        os.remove(os.path.join(packdir, f))
packs, index, buf, part = [], [], bytearray(), []
def flush():
    global buf, part
    if not buf:
        return
    name = f"v{len(packs)}-{hashlib.sha1(buf).hexdigest()[:8]}.mp3"  # joined mp3 frames are themselves a valid mp3
    with open(os.path.join(packdir, name), "wb") as f:
        f.write(buf)
    packs.append(name)
    index.extend(part)
    buf, part = bytearray(), []
for i in ids:
    data = open(os.path.join(audio, i + ".mp3"), "rb").read()
    part.append(f"{i}:{len(packs)}:{len(buf)}:{len(data)}")
    buf += data
    if len(buf) >= PACK_BYTES:
        flush()
flush()
with open(os.path.join(game, "js", "voice-index.js"), "w", encoding="utf-8") as f:
    f.write("/* Made by tools/voice/build.py: the pre-recorded voice clips, joined into packs in audio/. "
            "Each entry is id:pack:offset:length. Voices: Piper Hindi pratham + priyamvada, CC BY-NC-SA 4.0. */\n")
    f.write('window.CJ_AUDIO={dir:"audio/",packs:' + json.dumps(packs) + ',clips:"' + " ".join(index) + '"};\n')
print(f"made {made}, kept {kept}, {len(ids)} clips in {len(packs)} packs")
