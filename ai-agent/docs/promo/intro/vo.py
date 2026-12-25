import json, sys, soundfile as sf
from kokoro_onnx import Kokoro
D = "/tmp/claude-0/s/269850736061/scratchpad/video3/"
M = "/tmp/claude-0/s/269850736061/scratchpad/video/"
LINES = [
 ("hook", "Every second, somewhere, a network is under attack. And every log file hides a story."),
 ("prob", "Your evidence cannot leave your network. Logs arrive in a dozen formats. CERT-In expects a report in six hours, and reports still take days."),
 ("logo", "Introducing A.I. Guardians SOC. The offline A.I. security operations centre, designed and developed by R.J. Nehra and the Tech Guardians team."),
 ("pillars", "One portal, six capabilities. Log analysis, threat hunting, digital forensics, case management, automatic reporting, and a local A.I. analyst. All on your own server."),
 ("flow", "How it works: import your evidence. The portal normalises it, detects threats, maps them to MITRE ATTACK, stores them for hunting, and writes the report."),
 ("dash", "The SOC dashboard shows the whole picture at a glance: open alerts, systems up or down, and ranked actions for every team."),
 ("alerts", "Every detection lands in one alert queue. Duplicates are merged, so counts go up instead of noise. Triage, assign, and open cases."),
 ("ana", "Log analysis is the core. Drop any log, even gigabytes. Get findings, correlated incidents, the attack path step by step, and a response plan."),
 ("rules", "Behind it are ninety one detection rules. Forty nine signature rules check every line for web attacks, exploits, brute force and credential dumping. Forty two behaviour rules find lateral movement, beaconing and exfiltration across events."),
 ("fam", "It recognises eighteen log families automatically. Windows, Linux, E.D.R., cloud, e-mail, firewalls, V.P.N., D.N.S., databases and more."),
 ("hunt", "Threat hunting searches your whole log history, with sixty six MITRE ATTACK hunt packs, Sigma rules, and automatic retro-hunts."),
 ("map", "Forensics draws the attack as a picture, from initial access to impact., branded with your logo."),
 ("ep", "For a compromised P.C., run the collector from a U.S.B. stick, import the zip, and get a prioritised evidence report."),
 ("lib", "The case library learns from every past report. The knowledge library holds your policies and CERT-In guidance."),
 ("case", "Case Builder drops in the evidence and writes a complete case study, in handbook format."),
 ("rep", "Every report is one click away, carrying your name, logo and classification."),
 ("ai", "Need a second opinion? Ask the private A.I. analyst. It runs on your own server and answers from your own library."),
 ("sec", "Security is built in. Offline mode, role based access, a full audit trail, and a SHA two fifty six chain of custody."),
 ("dep", "Deployment takes under an hour. Install Python, copy the portal, and start."),
 ("who", "Built for government departments, banks, police cyber crime cells, and training labs."),
 ("outro", "A.I. Guardians SOC. Your data. Your network. Your defence."),
 ("credit", "Designed and developed by R.J. Nehra and the Tech Guardians team. Keep learning, and keep sharing."),
]
sp = float(sys.argv[1]) if len(sys.argv) > 1 else 1.3
k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
out = []
for key, text in LINES:
    s, sr = k.create(text, voice="am_michael", speed=sp, lang="en-us")
    sf.write(f"{D}vo/{key}.wav", s, sr); out.append({"key": key, "dur": round(len(s) / sr, 3)})
json.dump(out, open(D + "vo/lines.json", "w"), indent=1)
print("speech", round(sum(o["dur"] for o in out), 1), "words", sum(len(t.split()) for _, t in LINES))
