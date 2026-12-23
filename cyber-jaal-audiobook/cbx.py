"""Speaks story lines in the author's cloned voice with Chatterbox Multilingual (Resemble AI, MIT license: commercial use allowed;
each output carries Resemble's inaudible Perth watermark). Run by build.py with the Python that has chatterbox-tts, faster-whisper
and librosa (CBX_PY). Input: a JSON file of [{"text", "out", "ex"}] and a folder holding ref.wav (the voice prompt) and
real_all.wav (all of the author's clean speech, used to judge likeness and to match tone).
Each sentence gets up to TRIES takes; a take is judged on how close it sounds to the real voice (speaker embedding) and
on whether Whisper hears the right words. The best take is kept, long pauses are shortened and the tone is moved
part of the way toward the real recording."""
import json, os, sys, re, difflib, wave
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np, torch, librosa, scipy.signal as ss
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
TRIES = 3; MATCH = 0.6
jobs = json.load(open(sys.argv[1], encoding="utf-8")); VD = sys.argv[2]
REF = os.path.join(VD, "ref.wav")
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); SR = m.sr
asr = WhisperModel("small", compute_type="int8")
real16, _ = librosa.load(os.path.join(VD, "real_all.wav"), sr=16000)
remb = m.ve.embeds_from_wavs([real16], sample_rate=16000).mean(0)
realsr, _ = librosa.load(os.path.join(VD, "real_all.wav"), sr=SR)
FQ, PREAL = ss.welch(realsr, SR, nperseg=2048)

def pieces(text):   # sentences, with very short ones joined to the next
    out, cur = [], ""
    for s in [x.strip() for x in re.split(r"(?<=[।?!])\s+", text) if x.strip()]:
        cur = (cur + " " + s).strip() if cur else s
        if len(cur) >= 28: out.append(cur); cur = ""
    if cur: out[-1:] = [out[-1] + " " + cur] if out else [cur]
    return out

norm = lambda s: re.sub(r"[^\u0900-\u097F]", "", s).translate(str.maketrans("", "", "़ंँ्ािीुूेैोौ"))
def judge(w, text):
    w16 = librosa.resample(w, orig_sr=SR, target_sr=16000)
    e = m.ve.embeds_from_wavs([w16], sample_rate=16000).mean(0)
    sim = float(np.dot(e, remb) / np.linalg.norm(e) / np.linalg.norm(remb))
    heard = " ".join(x.text for x in asr.transcribe(w16, language="hi", beam_size=3)[0])
    r = difflib.SequenceMatcher(None, norm(heard), norm(text)).ratio()
    rate = len(text) / (len(w) / SR)              # babble or long hums make this low
    return sim + 0.5 * r - (0.3 if rate < 6 else 0), sim, r

def squeeze_pauses(w, top=0.22, keep=0.14):   # shorten every silence longer than `top` seconds to `keep`
    hop = int(0.01 * SR); env = np.array([np.sqrt(np.mean(w[i:i + hop] ** 2) + 1e-12) for i in range(0, len(w), hop)])
    quiet = 20 * np.log10(env) < -42; out, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]: j += 1
        seg = w[i * hop:j * hop]
        if quiet[i] and (j - i) * 0.01 > top: seg = np.concatenate([seg[:int(keep / 2 * SR)], seg[-int(keep / 2 * SR):]])
        out.append(seg); i = j
    return np.concatenate(out)

def match_tone(w):
    _, pc = ss.welch(w, SR, nperseg=2048)
    g = 10 * np.log10((PREAL + 1e-12) / (pc + 1e-12)); g -= np.median(g[(FQ > 300) & (FQ < 3000)])
    g = np.clip(np.convolve(g, np.ones(15) / 15, mode="same"), -6, 6) * MATCH
    X = librosa.stft(w, n_fft=2048, hop_length=512)
    X *= (10 ** (np.interp(librosa.fft_frequencies(sr=SR, n_fft=2048), FQ, g) / 20))[:, None]
    return librosa.istft(X, hop_length=512, length=len(w))

for i, j in enumerate(jobs):
    takes = []
    for p in pieces(j["text"]):
        best = None
        for k, (dx, cfg) in enumerate([(0.0, 0.5), (0.1, 0.4), (-0.05, 0.6)][:TRIES]):
            torch.manual_seed(1000 * i + k + int(os.environ.get("CBX_SEED", "0")))
            w = m.generate(p, language_id="hi", audio_prompt_path=REF, exaggeration=j.get("ex", 0.4) + dx,
                           cfg_weight=cfg, temperature=0.7).squeeze().numpy().astype(np.float32)
            sc, sim, r = judge(w, p)
            if not best or sc > best[0]: best = (sc, w, sim, r)
            if r >= 0.85 and sim >= 0.88: break
        print(f"  {i + 1}/{len(jobs)} [sim {best[2]:.2f} text {best[3]:.2f} x{k + 1}] {p[:40]}", flush=True)
        takes += [best[1], np.zeros(int(0.16 * SR), np.float32)]
    w = match_tone(squeeze_pauses(np.concatenate(takes)))
    w = np.clip(w / (np.max(np.abs(w)) + 1e-9) * 0.9, -1, 1)
    with wave.open(j["out"], "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((w * 32767).astype(np.int16).tobytes())
