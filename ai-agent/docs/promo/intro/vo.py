import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/tmp/claude-0/s/269850736061/scratchpad/video/"
LINES = [
 ("hook",   "Every second, somewhere, a network is under attack. And every log file hides a story."),
 ("prob",   "But your evidence cannot leave your network. And your team cannot wait days for answers."),
 ("logo",   "Introducing Guardian SOC. The offline A.I. security operations centre, from Tech Guardians."),
 ("ana",    "Drop any log. Windows events, firewalls, V.P.N., cloud, or SIEM exports. Guardian SOC parses, correlates, and maps every step to MITRE ATTACK, in minutes."),
 ("nums",   "Ninety one detection rules. Sixty six threat hunt packs. Eighteen log families. And zero internet."),
 ("hunt",   "Hunt across your entire history, and retro-hunt every new indicator automatically."),
 ("map",    "See the attack as a picture. From initial access, all the way to impact."),
 ("ep",     "Collect a compromised P.C. with one tool, and get a prioritised evidence report."),
 ("case",   "Then let Guardian SOC write the case study and the CERT-In ready report, branded with your own logo."),
 ("ai",     "Need a second opinion? Ask the private A.I. analyst. It runs on your own server, and answers from your own policies."),
 ("sec",    "Role based access. A full audit trail. And a SHA two fifty six chain of custody."),
 ("outro",  "Guardian SOC. Your data. Your network. Your defence."),
 ("credit", "Developed by R.J. Nehra. Tech Guardians. Keep learning, and keep sharing."),
]
voice = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
k = Kokoro(D + "kokoro-v1.0.onnx", D + "voices-v1.0.bin")
out = []
for key, text in LINES:
    s, sr = k.create(text, voice=voice, speed=0.92, lang="en-us")
    sf.write(f"{D}vo/{key}.wav", s, sr)
    out.append({"key": key, "text": text, "dur": round(len(s) / sr, 3)})
    print(key, out[-1]["dur"])
json.dump(out, open(D + "vo/lines.json", "w"), indent=1)
print("total", round(sum(o["dur"] for o in out), 1), "sr", sr)
