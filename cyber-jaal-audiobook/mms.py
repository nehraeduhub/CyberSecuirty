"""Speaks lines with Meta's MMS-TTS Hindi voice (facebook/mms-tts-hin, CC-BY-NC 4.0: non-commercial use).
Run by build.py with a python that has transformers and torch (MMS_PY). Input: a JSON file of [{"text", "out"}]."""
import json, os, sys, wave
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np, torch
from transformers import VitsModel, AutoTokenizer
m = VitsModel.from_pretrained("facebook/mms-tts-hin").eval(); tok = AutoTokenizer.from_pretrained("facebook/mms-tts-hin")
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    torch.manual_seed(1)
    with torch.no_grad(): a = m(**tok(j["text"], return_tensors="pt")).waveform[0].numpy()
    with wave.open(j["out"], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(m.config.sampling_rate); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
