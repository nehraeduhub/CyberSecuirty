"""Builds one chapter of the 'साइबर जाल' audio series from chNN/script.json, then chNN/audio.mp3 and chNN/script.md
(the recording script with timestamps and directions). With "level" in the script it also writes the game's story:
../cyber-jaal-game/audio/storyN.mp3 and js/storyN.js (lines with times, for the story player's subtitles and pictures).

Voices, by each line's "who" (free voices the author chose from samples/voices):
  nar (default) - Piper hi_IN pratham, male: the storyteller (sample 02)
  f             - Piper hi_IN priyamvada, female (sample 03)
  x             - Meta MMS-TTS Hindi, male: the criminals and other men (sample 08)
  me            - the author's own voice, cloned with Chatterbox (MIT) from his recording (CBX_REF: folder with ref.wav, real_all.wav)
  mx            - the same cloned voice, sterner, lower and on a phone line (the caller in the story)
  xme           - older XTTS-v2 clone (non-commercial; XTTS_REF: wav files, comma-separated)
Voice directions (tag) are small changes of speed, pitch and level; music is generated here (no outside music).

Usage: python3 build.py 01
  needs piper-tts (system python); MMS_PY = a python with transformers + torch (for who "x"); XTTS_PY only for "me"."""
import json, os, sys, subprocess, hashlib, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "cyber-jaal-game")
STORY = os.path.join(GAME, "tools", "story"); VDIR = os.path.join(GAME, "tools", "voice", ".voices")
REF = os.environ.get("XTTS_REF") or ",".join(os.path.join(STORY, ".voice", "rj3", f"ref_{k}.wav") for k in "ab")   # kept out of git (public repo)
CBX_REF = os.environ.get("CBX_REF") or os.path.join(STORY, ".voice", "rjA")   # kept out of git (public repo)
CBX_PY = os.environ.get("CBX_PY", "python3"); XTTS_PY = os.environ.get("XTTS_PY", "python3"); MMS_PY = os.environ.get("MMS_PY", "python3")
CH = sys.argv[1]; D = os.path.join(HERE, f"ch{CH}"); S = json.load(open(os.path.join(D, "script.json"), encoding="utf-8"))
if S.get("plain"):   # plain mode: the voice over one light music bed, no sound effects or phone-line voice
    for ln in S["lines"]:
        for k in ("sfx", "sfx_before", "rise", "drop", "phone", "music"): ln.pop(k, None)
    S["lines"][0]["music"] = "light"
CACHE = os.path.join(HERE, ".cache"); os.makedirs(CACHE, exist_ok=True)
SR = 24000
TEMPO = S.get("tempo", 1.0)
# who: (engine, model, own tempo, own pitch)
VOICES = {"nar": ("piper", "pratham", 1.0, 1.0), "f": ("piper", "priyamvada", 1.0, 1.0), "x": ("mms", "hin", 1.1, 1.0),
          "me": ("cbx", "rjA", 1.4, 1.0), "mx": ("cbx", "rjAx", 1.3, 0.94), "xme": ("xtts", "rj3", 1.1, 1.0)}
WHO_NAME = {"nar": "कथावाचक", "f": "महिला आवाज़", "x": "पुरुष पात्र", "me": "आर जे नेहरा", "mx": "आर जे नेहरा (पात्र)", "xme": "आर जे नेहरा"}
# loud and clear: cut the boom and mud, lift presence and air, even out the level (no reverb, it blurs words)
CLEAR = ("highpass=f=90,equalizer=f=250:t=o:w=1.2:g=-3,equalizer=f=3500:t=o:w=1.4:g=3,highshelf=f=8000:g=2,"
         "acompressor=threshold=-22dB:ratio=3:attack=4:release=100:makeup=2")
# the author's voice: warm and soft on the ear (a little body, less boxiness, gentle presence, softer "s"), no harsh treble
WARM = ("highpass=f=80,afftdn=nr=8:nf=-50,equalizer=f=170:t=o:w=1:g=1.5,equalizer=f=420:t=o:w=1.2:g=-2.5,equalizer=f=2700:t=o:w=1.4:g=2,"
        "deesser=i=0.45:m=0.5:f=0.5,highshelf=f=9500:g=-1.5,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=2")
PHONE = "highpass=f=320,lowpass=f=3300,acompressor=threshold=-20dB:ratio=4"
# voice direction: (name, tempo factor, pitch factor, gain, extra filter)
TAGS = {
    "n":       ("सामान्य आवाज़", 1.00, 1.00, 1.00, None),
    "slow":    ("धीमी आवाज़",   0.90, 1.00, 0.95, None),
    "heavy":   ("भारी आवाज़",   0.94, 0.96, 1.00, "bass=g=3"),
    "emo":     ("भावुक आवाज़",  0.92, 0.99, 0.97, None),
    "stern":   ("सख़्त आवाज़",   1.00, 0.97, 1.05, None),
    "whisper": ("फुसफुसाकर",    0.90, 1.00, 0.78, "highpass=f=200,treble=g=4"),
    "stress":  ("ज़ोर देकर",     0.95, 0.99, 1.10, None),
}
MUSIC = {"suspense": "Low cinematic suspense", "soft": "Soft emotional (piano)", "tension": "Subtle tension, mysterious ambience",
         "dark": "Dark suspense atmosphere", "emotional": "Soft piano, emotional", "calm": "Calm, informative",
         "inspire": "Inspiring, memorable", "light": "Light, soft music throughout", "none": "Silence"}
SFXNAME = {"ring": "फोन की घंटी", "connect": "कॉल कनेक्ट", "ding": "मैसेज टोन", "tick": "घड़ी की टिक-टिक"}

def speak_text(ln):   # what the engine reads: "say" (numbers and English spelled out) or the line
    t = ln.get("say", ln["t"])
    for a, b in (("…", ","), ("‘", ""), ("’", ""), ("“", ""), ("”", "")): t = t.replace(a, b)
    if VOICES[ln.get("who", "nar")][0] != "piper": t = t.replace(":", ",")
    return t
def raw(ln):
    eng, model = VOICES[ln.get("who", "nar")][:2]
    return os.path.join(CACHE, eng + "-" + model + "-" + hashlib.sha1(speak_text(ln).encode()).hexdigest()[:16] + ".raw.wav")

# 1. speak every line not yet in the cache
need = {}
for ln in S["lines"]:
    if not os.path.exists(raw(ln)): need.setdefault(VOICES[ln.get("who", "nar")][0], {})[raw(ln)] = (ln, speak_text(ln))
if need.get("piper"):
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    pv = {}
    for out, (ln, txt) in need["piper"].items():
        m = VOICES[ln.get("who", "nar")][1]
        if m not in pv: pv[m] = PiperVoice.load(os.path.join(VDIR, f"hi_IN-{m}-medium.onnx"))
        with wave.open(out, "wb") as w: pv[m].synthesize_wav(txt, w, syn_config=SynthesisConfig(length_scale=1.0))
    print(f"piper: {len(need['piper'])} lines", flush=True)
for eng, script in (("mms", "mms.py"), ("xtts", None), ("cbx", None)):
    if not need.get(eng): continue
    jobs = [{"text": txt, "out": out, "ex": 0.6 if ln.get("who") == "mx" else 0.4} for out, (ln, txt) in need[eng].items()]
    jf = os.path.join(CACHE, "jobs.json"); json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{eng}: {len(jobs)} lines", flush=True)
    if eng == "mms": subprocess.run([MMS_PY, os.path.join(HERE, "mms.py"), jf], check=True)
    elif eng == "cbx": subprocess.run([CBX_PY, os.path.join(HERE, "cbx.py"), jf, CBX_REF], check=True)
    else: subprocess.run([XTTS_PY, os.path.join(STORY, "clone.py"), jf, REF], check=True)

def load(path):
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
def voice(ln):
    _, tf, pf, gain, extra = TAGS[ln.get("tag", "n")]
    eng, _, vt, vp = VOICES[ln.get("who", "nar")]
    with wave.open(raw(ln)) as w: rate = w.getframerate()
    who = ln.get("who", "nar")
    if eng in ("xtts", "cbx") and who != "mx": pf = 1.0   # the author's own pitch stays as it is; tags change only pace and level
    p = vp * pf; tempo = TEMPO * vt * tf
    f = [f"asetrate={int(rate * p)}", f"aresample={SR}", f"atempo={tempo / p:.4f}", WARM if eng in ("xtts", "cbx") else CLEAR]
    if extra: f.append(extra)
    if ln.get("phone") or who == "mx": f.append(PHONE)
    f += ["silenceremove=start_periods=1:start_threshold=-45dB", "areverse", "silenceremove=start_periods=1:start_threshold=-45dB", "areverse",
          "loudnorm=I=-15:TP=-1", f"volume={gain}"]
    out = os.path.join(CACHE, "line.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw(ln), "-af", ",".join(f), "-ac", "1", "-ar", str(SR), out], check=True)
    return load(out)

# 2. sound effects
T = lambda s: np.arange(int(s * SR)) / SR
def env(x, a=0.01, r=0.05):
    n = len(x); e = np.ones(n); na, nr = min(int(a * SR), n), min(int(r * SR), n)
    e[:na] = np.linspace(0, 1, na); e[n - nr:] = np.linspace(1, 0, nr); return x * e
def ring():
    b = env(0.22 * (np.sin(2 * np.pi * 440 * T(0.9)) + np.sin(2 * np.pi * 480 * T(0.9))) * (0.6 + 0.4 * np.sin(2 * np.pi * 20 * T(0.9))))
    g = np.zeros(int(0.35 * SR)); return np.concatenate([b, g, b, g, b, np.zeros(int(0.2 * SR))])
def connect():
    c = env(np.random.default_rng(3).standard_normal(int(0.02 * SR)) * 0.3, 0.001, 0.015)
    b = env(0.15 * np.sin(2 * np.pi * 620 * T(0.12)), 0.005, 0.03)
    return np.concatenate([c, np.zeros(int(0.25 * SR)), b, np.zeros(int(0.3 * SR))])
def ding():
    a = env(0.3 * np.sin(2 * np.pi * 988 * T(0.12)) * np.exp(-T(0.12) * 18), r=0.02)
    b = env(0.3 * np.sin(2 * np.pi * 1319 * T(0.35)) * np.exp(-T(0.35) * 9)); return np.concatenate([a, b])
def tick():
    out = np.zeros(int(3 * SR)); k = env(0.35 * np.random.default_rng(1).standard_normal(int(0.012 * SR)), 0.001, 0.008)
    for i in range(6): s = int(i * 0.5 * SR); out[s:s + len(k)] += k * (1 if i % 2 == 0 else 0.6)
    return out
def impact():   # deep hit for a music drop
    t = T(2.5); f = 70 * np.exp(-t * 1.2) + 32
    return env(0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + 0.15 * np.random.default_rng(5).standard_normal(len(t)) * np.exp(-t * 14), 0.002, 0.3)
def riser(d=2.2):   # music rise: a swelling tone and noise
    t = T(d); f = 180 * (2 ** (t / d * 1.5)); n = np.random.default_rng(9).standard_normal(len(t))
    n = np.convolve(n, np.ones(6) / 6, "same")
    return env((0.08 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.05 * n) * (t / d) ** 2, 0.05, 0.02)
SFX = {"ring": ring, "connect": connect, "ding": ding, "tick": tick}

# 3. background music beds (generated: drones, pads and soft piano)
def piano(f, d=3.0, v=1.0):
    t = T(d); x = sum(w * np.sin(2 * np.pi * f * h * t) for h, w in ((1, 0.6), (2, 0.25), (3, 0.1), (4, 0.05)))
    return env(v * x * np.exp(-t * 1.6), 0.004, 0.3)
def pad(freqs, n, lfo=0.07):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t + i) * (0.8 + 0.2 * np.sin(2 * np.pi * lfo * t + i)) for i, f in enumerate(freqs)) / len(freqs)
def brown(n, seed):
    b = np.cumsum(np.random.default_rng(seed).standard_normal(n)); b -= np.convolve(b, np.ones(3000) / 3000, "same")
    return b / (np.abs(b).max() + 1e-9)
def notes(n, seq, step, v=0.35, d=3.0):
    out = np.zeros(n + int(d * SR)); i = 0; k = 0
    while i < n: p = piano(seq[k % len(seq)], d, v); out[i:i + len(p)] += p; i += int(step * SR); k += 1
    return out[:n]
CM = [261.6, 329.6, 392.0, 329.6, 220.0, 261.6, 329.6, 261.6, 174.6, 220.0, 261.6, 220.0, 196.0, 246.9, 293.7, 246.9]
AM = [220.0, 261.6, 329.6, 261.6, 174.6, 220.0, 261.6, 220.0, 261.6, 329.6, 392.0, 329.6, 196.0, 246.9, 293.7, 246.9]
def bed(name, n):
    t = np.arange(n) / SR
    if name == "suspense": return 0.10 * pad([55, 82.4, 110], n, 0.05) + 0.05 * brown(n, 1)
    if name == "soft":     return 0.05 * pad([130.8, 164.8, 196], n) + notes(n, CM, 0.9, 0.09)
    if name == "tension":
        hb = np.zeros(n); k = piano(45, 0.25, 1.0) * 1.2
        for s in range(0, n - 2 * len(k), int(1.1 * SR)): hb[s:s + len(k)] += k; hb[s + int(0.22 * SR):s + int(0.22 * SR) + len(k)] += 0.6 * k
        return 0.09 * pad([58.3, 82.4], n, 0.04) + 0.012 * pad([1760, 1865], n, 3) + 0.10 * hb
    if name == "dark":     return 0.11 * pad([41.2, 61.7, 82.4], n, 0.03) + 0.07 * brown(n, 2)
    if name == "emotional": return 0.05 * pad([110, 130.8, 164.8], n) + notes(n, AM, 1.4, 0.10, 4.0)
    if name == "calm":     return 0.045 * pad([130.8, 164.8, 196, 261.6], n, 0.05) + notes(n, [523.3, 587.3, 659.3, 784, 880], 2.2, 0.05)
    if name == "light":    return 0.04 * pad([130.8, 196, 261.6, 329.6], n, 0.04) + notes(n, [523.3, 659.3, 784, 659.3, 587.3, 523.3], 2.6, 0.045, 4.0)
    if name == "inspire":
        sw = np.clip(t / max(t[-1], 1) * 1.5, 0.4, 1)
        return sw * (0.07 * pad([146.8, 185, 220, 293.7], n) + notes(n, [293.7, 370, 440, 587.3, 440, 370], 0.45, 0.07))
    return np.zeros(n)

# 4. lay out the narration
parts, lines, music, drops, pos = [], [], [], [], 1.5
music.append((0.0, S["lines"][0].get("music", "suspense")))
for ln in S["lines"]:
    if ln.get("music") and ln is not S["lines"][0]: music.append((pos - 0.4, ln["music"]))
    if ln.get("sfx_before"):
        fx = SFX[ln["sfx_before"]](); parts.append((pos, fx * 0.8)); pos += len(fx) / SR
    a = voice(ln); start = pos; parts.append((start, a)); pos += len(a) / SR
    lines.append(dict(ln, s=start, e=pos))
    gap = ln.get("gap", 0.6)
    if ln.get("sfx"):
        fx = SFX[ln["sfx"]](); parts.append((pos + 0.15, fx * 0.8)); pos += 0.15 + len(fx) / SR
    if ln.get("rise"):
        r = riser(); parts.append((pos + 0.1, r)); gap = max(gap, len(r) / SR + 0.2)
    if ln.get("drop"):
        im = impact(); parts.append((pos + 0.25, im)); drops.append((pos, pos + gap + 0.8)); gap += 0.8
    pos += gap
total = pos + 2.5
N = int(total * SR) + SR
vo = np.zeros(N)
for s, a in parts:
    i = int(s * SR); vo[i:i + len(a)] += a
# music: each bed runs to the next change, with crossfades
mus = np.zeros(N); X = int(1.5 * SR)
for k, (s, name) in enumerate(music):
    e = music[k + 1][0] if k + 1 < len(music) else total
    i, j = int(s * SR), min(N, int(e * SR) + X); b = bed(name, j - i)
    f = np.ones(len(b)); f[:X] = np.linspace(0, 1, X); f[-X:] = np.linspace(1, 0, X); mus[i:j] += b * f
for s, e in drops:   # music drop: a hard stop, then silence until the next line
    i, j = int(s * SR), int(e * SR); mus[i:j] *= np.linspace(1, 0, j - i) ** 6
speech = np.convolve((np.abs(vo) > 0.03).astype(np.float32), np.ones(int(0.35 * SR)) / int(0.35 * SR), "same")
mus *= 0.8 * (1 - 0.6 * np.clip(speech * 3, 0, 1))   # music stays well under the voice
fade = np.ones(N); f2 = int(2 * SR); fade[-f2:] = np.linspace(1, 0, f2)
mix = (vo + mus) * fade; mix /= max(1.0, np.abs(mix).max() / 0.95)
tmp = os.path.join(CACHE, "mix.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
mp3 = os.path.join(D, "audio.mp3")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=200:makeup=3,loudnorm=I=-11:TP=-0.8:LRA=5,volume=2dB,alimiter=limit=0.88:attack=2:release=60", "-ac", "1", "-ar", "44100", "-b:a", "128k",
                "-metadata", f"title={S['title']}", "-metadata", "artist=RJ Nehra | Tech Guardians", "-metadata", "album=साइबर जाल", mp3], check=True)

# 5. the recording script with timestamps
mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
o = [f"# अध्याय {S['chapter']} · {S['title']}", "", f"> {S['hook']}", "", "**RJ NEHRA | TECH GUARDIANS** · साइबर जाल · डर नहीं, जागरूकता ज़रूरी है।", "",
     "## 1–3. शीर्षक, हुक और संदर्भ", f"- **स्रोत:** {S['source']}", f"- **घटना-संदर्भ:** {S['context']}", "",
     "## 4–7. रिकॉर्डिंग स्क्रिप्ट (टाइमस्टैम्प, आवाज़ के निर्देश और म्यूज़िक)",
     "आवाज़ें: " + " · ".join(f"{WHO_NAME[w]} ({VOICES[w][0]} {VOICES[w][1]})" for w in dict.fromkeys(l.get("who", "nar") for l in S["lines"])) + " · समय इस ऑडियो से नापा गया है।", ""]
cur = None
for k, ln in enumerate(lines):
    if ln.get("part"): o += ["", f"### {ln['part']}"]
    m = ln.get("music") or (music[0][1] if k == 0 else None)
    if m and m != cur: o.append(f"🎵 *Music: {MUSIC[m]}*"); cur = m
    d = [f"**{ln.get('lab') or WHO_NAME[ln.get('who', 'nar')]}**", f"[{TAGS[ln.get('tag', 'n')][0]}]"] + (["[फोन पर]"] if ln.get("phone") else [])
    if ln.get("sfx_before"): d.insert(0, f"[SFX: {SFXNAME[ln['sfx_before']]}]")
    tail = []
    if ln.get("sfx"): tail.append(f"[SFX: {SFXNAME[ln['sfx']]}]")
    if ln.get("rise"): tail.append("[Music Rise]")
    if ln.get("drop"): tail.append("[Music Drop]")
    tail.append(f"[Pause {ln.get('gap', 0.6):g}s]")
    o.append(f"- **{mm(ln['s'])}** {' '.join(d)} {ln['t']} {' '.join(tail)}")
o += ["", "## 8. साइबर जागरूकता और बचाव"] + [f"- {g}" for g in S.get("guide", [])]
o += ["", "## 9. ऑडियो की अवधि", f"**{mm(total)}** (रफ़्तार {TEMPO}x पर, पूरे म्यूज़िक और ठहराव सहित)", "",
      "## 10. तथ्य-जाँच नोट और स्रोत"] + [f"- {n}" for n in S.get("notes", [])]
open(os.path.join(D, "script.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")
# 6. the game's story (the story player shows these lines as subtitles, with a picture per scene)
if S.get("level"):
    N = S["level"]; sc = "title"; out = []
    for ln in lines:
        sc = ln.get("scene", sc)
        out.append({k: v for k, v in (("t", ln["t"]), ("who", ln.get("who", "nar")), ("lab", ln.get("lab")), ("scene", sc), ("s", round(ln["s"], 2)), ("e", round(ln["e"], 2))) if v is not None})
    gmp3 = os.path.join(GAME, "audio", f"story{N}.mp3")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "24000", "-b:a", "56k", gmp3], check=True)
    data = {"title": S.get("gtitle", S["title"].split("–")[0].strip()), "sub": S.get("gsub", S["title"].split("–")[-1].strip()), "chapter": S["chapter"],
            "source": S.get("gsource", S["source"]), "audio": f"audio/story{N}.mp3", "dur": round(total, 1), "lines": out}
    open(os.path.join(GAME, "js", f"story{N}.js"), "w", encoding="utf-8").write(
        f"/* The story told before level {N}: book chapter {S['chapter']} (made by cyber-jaal-audiobook/build.py from ch{CH}/script.json; do not edit by hand). */\n"
        f"(window.CJ=window.CJ||{{}}).stories=CJ.stories||{{}};CJ.stories[{N}]={json.dumps(data, ensure_ascii=False)};\n")
    print(f"game: level {N} story -> {gmp3} ({os.path.getsize(gmp3) // 1024} KB)")
print(f"chapter {CH}: {mm(total)}, {len(lines)} lines -> {mp3} ({os.path.getsize(mp3) // 1024} KB)")
