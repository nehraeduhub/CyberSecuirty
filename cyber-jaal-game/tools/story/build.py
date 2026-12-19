"""Builds a level's story narration (the story told before the level starts) from tools/story/levelN.json.

Each line is spoken with Piper (the same free offline Hindi voices as the game: pratham = male, priyamvada = female),
then the lines are joined with dramatic pauses over a soft background bed, with a few sound effects (phone ring,
message tone, clock). Writes audio/storyN.mp3 and js/storyN.js (the lines with their start and end times, for subtitles).

Usage: python3 build.py N   (voices are read from tools/voice/.voices; run tools/voice/build.sh once to fetch them)
Lines with who "me" use the author's cloned voice: put the voice sample at tools/story/.voice/ref.wav and set XTTS_PY
to a Python that has coqui-tts (pip install coqui-tts torch torchaudio torchcodec).
"""
import json, os, subprocess, sys, tempfile, wave, hashlib
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig

HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
VDIR = os.path.join(GAME, "tools", "voice", ".voices"); CACHE = os.path.join(HERE, ".cache")
os.makedirs(CACHE, exist_ok=True)
N = sys.argv[1]; S = json.load(open(os.path.join(HERE, f"level{N}.json"), encoding="utf-8"))
SR = 22050
PHONE = "highpass=f=300,lowpass=f=3400"
ROOM = "aecho=0.8:0.6:40:0.25"
# who: (voice, pitch, length (>1 slower), extra ffmpeg filter, gain)
WHO = {
    "nar":  ("pratham",    0.95, 1.12, None, 1.0),    # storyteller
    "f":    ("priyamvada", 1.02, 1.06, None, 0.95),   # the voice of 'remember'
    "wife": ("priyamvada", 0.98, 1.08, ROOM, 0.8),    # from the next room
    "old":  ("pratham",    0.90, 1.18, None, 0.95),   # Ramesh
    "scam": ("pratham",    0.86, 0.98, PHONE, 1.0),   # the caller, on a phone line
    "boss": ("pratham",    0.82, 1.05, PHONE + "," + ROOM, 1.0),  # the 'officer' on the video call
    "me":   ("clone",      1.0,  1.0,  None, 1.0),    # the author's own voice (cloned, see clone.py)
}
TEMPO = S.get("tempo", 1.0)   # speech speed for the cloned voice (1.2 = 20% faster, pitch kept)
REF = os.path.join(HERE, ".voice", "ref.wav")   # the author's voice sample: kept out of git
XTTS_PY = os.environ.get("XTTS_PY", "python3")
def ckey(who, text):
    extra = [TEMPO, os.path.getsize(REF)] if who == "me" else []
    return hashlib.sha1(json.dumps([who, WHO[who], text] + extra, ensure_ascii=False).encode()).hexdigest()[:16]
def xtext(text):   # the cloned voice reads plain sentences best
    for a, b in (("…", ","), ("‘", ""), ("’", ""), (":", ","), ("?", "?")): text = text.replace(a, b)
    return text
# speak every missing cloned line in one run (the model takes a while to load)
jobs = []
for ln in S["lines"]:
    if ln["who"] == "me":
        txt = ln.get("say", ln["t"]); out = os.path.join(CACHE, ckey("me", txt) + ".wav")
        if not os.path.exists(out): jobs.append({"text": xtext(txt), "out": out + ".raw.wav"})
if jobs:
    jf = os.path.join(CACHE, "jobs.json"); json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"cloned voice: {len(jobs)} lines"); subprocess.run([XTTS_PY, os.path.join(HERE, "clone.py"), jf, REF], check=True)
voices = {}
def synth(who, text):
    v, pitch, length, extra, gain = WHO[who]
    out = os.path.join(CACHE, ckey(who, text) + ".wav")
    if who == "me" and not os.path.exists(out):
        filt = [f"atempo={TEMPO}", "highpass=f=60", "silenceremove=start_periods=1:start_threshold=-45dB", "areverse",
                "silenceremove=start_periods=1:start_threshold=-45dB", "areverse", "loudnorm=I=-17:TP=-1.5"]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + ".raw.wav", "-af", ",".join(filt), "-ac", "1", "-ar", str(SR), out], check=True)
        os.unlink(out + ".raw.wav")
    if not os.path.exists(out):
        if v not in voices:
            voices[v] = PiperVoice.load(os.path.join(VDIR, f"hi_IN-{v}-medium.onnx"))
        pv = voices[v]; rate = pv.config.sample_rate
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
        with wave.open(tmp, "wb") as w:
            pv.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=length))
        filt = [f"asetrate={int(rate * pitch)}", f"aresample={rate}", f"atempo={1 / pitch:.4f}"] if pitch != 1 else []
        if extra: filt.append(extra)
        filt += ["silenceremove=start_periods=1:start_threshold=-50dB", "areverse", "silenceremove=start_periods=1:start_threshold=-50dB", "areverse", f"volume={gain}"]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", ",".join(filt), "-ac", "1", "-ar", str(SR), out], check=True)
        os.unlink(tmp)
    with wave.open(out) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

t = lambda s: np.arange(int(s * SR)) / SR
def env(x, a=0.01, r=0.05):
    n = len(x); e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[n - nr:] = np.linspace(1, 0, nr); return x * e
def ring():   # an old-style phone ring: two bursts of 440+480 Hz
    b = env(0.25 * (np.sin(2 * np.pi * 440 * t(0.9)) + np.sin(2 * np.pi * 480 * t(0.9))) * (0.6 + 0.4 * np.sin(2 * np.pi * 20 * t(0.9))))
    g = np.zeros(int(0.35 * SR)); return np.concatenate([b, g, b, np.zeros(int(0.3 * SR))])
def ding():   # a message tone
    a = env(0.3 * np.sin(2 * np.pi * 988 * t(0.12)) * np.exp(-t(0.12) * 18), r=0.02)
    b = env(0.3 * np.sin(2 * np.pi * 1319 * t(0.35)) * np.exp(-t(0.35) * 9))
    return np.concatenate([a, b])
def tick():   # a clock, 4 seconds
    out = np.zeros(int(4 * SR)); k = env(0.35 * np.random.default_rng(1).standard_normal(int(0.012 * SR)), 0.001, 0.008)
    for i in range(8): s = int(i * 0.5 * SR); out[s:s + len(k)] += k * (1 if i % 2 == 0 else 0.6)
    return out
SFX = {"ring": ring, "ding": ding, "tick": tick}

parts, lines, pos = [], [], 1.2
parts.append((0, np.zeros(int(1.2 * SR))))
for ln in S["lines"]:
    a = synth(ln["who"], ln.get("say", ln["t"]))
    start = pos; parts.append((start, a)); pos += len(a) / SR
    lines.append({"t": ln["t"], "who": ln["who"], "scene": ln["scene"], "s": round(start, 2), "e": round(pos, 2)})
    if ln.get("sfx"):
        fx = SFX[ln["sfx"]](); parts.append((pos + 0.15, fx * 0.9)); pos += 0.15 + len(fx) / SR
    pos += ln.get("gap", 0.6) / (TEMPO if ln["who"] == "me" else 1)
total = pos + 1.0
voice = np.zeros(int(total * SR) + SR)
for s, a in parts:
    i = int(s * SR); voice[i:i + len(a)] += a
# background bed: a low, slow pad with a little brown noise; quieter under speech
tt = np.arange(len(voice)) / SR
pad = 0.035 * (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt) + 0.4 * np.sin(2 * np.pi * 110.3 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.08 * tt))
br = np.cumsum(np.random.default_rng(7).standard_normal(len(voice))); br -= np.convolve(br, np.ones(4000) / 4000, "same"); br = br / (np.abs(br).max() + 1e-9)
pad += 0.02 * br
duck = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
pad *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
fade = np.ones(len(pad)); f = int(2 * SR); fade[:f] = np.linspace(0, 1, f); fade[-f:] = np.linspace(1, 0, f)
mix = voice + pad * fade
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
tmp = os.path.join(CACHE, "mix.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
mp3 = os.path.join(GAME, "audio", f"story{N}.mp3")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-ac", "1", "-ar", str(SR), "-b:a", "56k", mp3], check=True)
data = {"title": S["title"], "sub": S["sub"], "source": S["source"], "audio": f"audio/story{N}.mp3", "dur": round(total, 1), "lines": lines}
open(os.path.join(GAME, "js", f"story{N}.js"), "w", encoding="utf-8").write(
    f"/* The story told before level {N} (made by tools/story/build.py from tools/story/level{N}.json; do not edit by hand). */\n"
    f"(window.CJ=window.CJ||{{}}).stories=CJ.stories||{{}};CJ.stories[{N}]={json.dumps(data, ensure_ascii=False)};\n")
print(f"story {N}: {total:.0f} s, {len(lines)} lines -> {mp3} ({os.path.getsize(mp3)//1024} KB)")
