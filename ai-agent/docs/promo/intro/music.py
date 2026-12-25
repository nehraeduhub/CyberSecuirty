"""Original cinematic underscore synced to the timeline: dark pad, pulse from the logo reveal, impacts on logo and outro."""
import json
import wave

import numpy as np

D = "/tmp/claude-0/s/269850736061/scratchpad/video3/"
tl = json.load(open(D + "timeline.json"))
SC = {s["key"]: s for s in tl["scenes"]}
SR = 48000
DUR = tl["total"]
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# chord progression (A minor feel): Am, F, C, G  as midi roots
PROG = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
BAR = 4 * 60 / 96  # 96 BPM


def pad(freqs, d):
    t = t_(d)
    s = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t) * 0.6) + 0.5 * np.sin(2 * np.pi * f * 2.003 * t) for f in freqs)
    e = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.2)
    return s * e / len(freqs)


# pads over whole piece
t0 = 0.0
k = 0
while t0 < DUR:
    root, ch = PROG[k % 4]
    add(pad([hz(m) for m in ch], BAR * 1.15), t0, 0.10, -0.3)
    add(pad([hz(root - 12), hz(root)], BAR * 1.15), t0, 0.16, 0.2)
    t0 += BAR
    k += 1

# low drone + noise riser during hook/problem
hook_end = SC["logo"]["start"] + SC["logo"]["vo"] + 1.2
t = t_(hook_end)
drone = np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 55.4 * t) * 0.5
add(drone * np.minimum(1, t / 3) * 0.18, 0)
rise_d = 4.0
tr = t_(rise_d)
noise = rng.standard_normal(len(tr))
noise = np.convolve(noise, np.ones(6) / 6, mode="same")
add(noise * (tr / rise_d) ** 2.5 * 0.12, hook_end - rise_d)


def impact(at, g=1.0):
    d = 3.0
    t = t_(d)
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 9)) * t) * np.exp(-t * 1.6)
    hit = rng.standard_normal(len(t)) * np.exp(-t * 14)
    add(boom * 0.75 * g + hit * 0.18 * g, at)


impact(hook_end)
impact(SC["outro"]["start"] + SC["outro"]["vo"] + 0.4)

# pulse (kick + hat) from logo reveal until outro
beat = 60 / 96
kt = t_(0.35)
kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9)
ht = t_(0.06)
hat = rng.standard_normal(len(ht)) * np.exp(-ht * 70)
hat = np.diff(hat, prepend=0)
start = hook_end + BAR
stop = SC["outro"]["start"]
b = 0
x = start
while x < stop:
    add(kick, x, 0.42)
    add(hat, x + beat / 2, 0.08, 0.4)
    if b % 4 == 3:
        add(hat, x + beat * 0.75, 0.05, -0.4)
    x += beat
    b += 1

# arpeggio after numbers scene for energy
arp_s, arp_e = SC["rules"]["start"], SC["sec"]["end"]
x, i = arp_s, 0
while x < arp_e:
    root, ch = PROG[int((x - 0) / BAR) % 4]
    f = hz(ch[i % 3] + 12)
    tt = t_(0.22)
    add(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 12), x, 0.07, 0.5 if i % 2 else -0.5)
    x += beat / 2
    i += 1

# fade out
fade = int(4 * SR)
for ch in (L, R):
    ch[-fade:] *= np.linspace(1, 0, fade)
m = np.max(np.abs(np.stack([L, R]))) + 1e-9
st = (np.stack([L, R], 1) / m * 0.9 * 32767).astype(np.int16)
with wave.open(D + "music_raw.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(st.tobytes())
print("music", DUR)
