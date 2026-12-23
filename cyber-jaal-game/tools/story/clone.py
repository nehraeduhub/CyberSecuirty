"""Speaks story lines in a cloned voice (XTTS-v2, free and offline once downloaded; Coqui Public Model License: non-commercial use).
Run by build.py with the Python that has coqui-tts and faster-whisper installed (set XTTS_PY).
Input: a JSON file of [{"text", "out"}] and the reference voice wav (or several, comma-separated). XTTS_SPEED sets the speaking speed.
XTTS sometimes adds babble, above all on short Hindi sentences, so each sentence is spoken on its own, heard back with
Whisper, and re-spoken (up to TRIES times) until what was heard matches the text; the best take is kept."""
import json, os, sys, re, difflib
os.environ.setdefault("COQUI_TOS_AGREED", "1"); os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np, torch, torchaudio
from TTS.api import TTS
from faster_whisper import WhisperModel
TRIES = 6
jobs = json.load(open(sys.argv[1], encoding="utf-8")); refs = sys.argv[2].split(","); SPEED = float(os.environ.get("XTTS_SPEED", "1.0"))
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2"); SR = tts.synthesizer.output_sample_rate
XM = tts.synthesizer.tts_model
LAT, EMB = XM.get_conditioning_latents(audio_path=refs)   # the voice, worked out once from every reference clip
asr = WhisperModel("small", compute_type="int8")

def pieces(text):   # sentences, with very short ones joined to the next
    out, cur = [], ""
    for s in [x.strip() for x in re.split(r"(?<=[।?!])\s+", text) if x.strip()]:
        cur = (cur + " " + s).strip() if cur else s
        if len(cur) >= 28: out.append(cur); cur = ""
    if cur: out[-1:] = [out[-1] + " " + cur] if out else [cur]
    return out

norm = lambda s: re.sub(r"[^\u0900-\u097F]", "", s).translate(str.maketrans("", "", "़ंँ्"))
def score(wav, text):
    a = torch.tensor(wav).unsqueeze(0); a = torchaudio.functional.resample(a, SR, 16000)[0].numpy().astype(np.float32)
    heard = " ".join(x.text for x in asr.transcribe(a, language="hi", beam_size=1)[0])
    r = difflib.SequenceMatcher(None, norm(heard), norm(text)).ratio()
    rate = len(text) / (len(wav) / SR)          # characters per second; babble makes this low
    return r - (0.3 if rate < 7 else 0), heard

for i, j in enumerate(jobs):
    takes = []
    for p in pieces(j["text"]):
        best = None
        for k in range(TRIES):
            torch.manual_seed(1000 * i + k)
            w = np.array(XM.inference(p, "hi", LAT, EMB, temperature=0.4 + 0.05 * k, speed=SPEED, enable_text_splitting=False)["wav"], dtype=np.float32)
            sc, heard = score(w, p)
            if not best or sc > best[0]: best = (sc, w, heard)
            if sc >= 0.8: break
        print(f"  {i + 1}/{len(jobs)} [{best[0]:.2f} x{k + 1}] {p[:40]}", flush=True)
        takes += [best[1], np.zeros(int(0.18 * SR), np.float32)]
    torchaudio.save(j["out"], torch.tensor(np.concatenate(takes)).unsqueeze(0), SR)
