"""Original background music for Cyber Jaal episodes (synthesised, no samples, no copyright).
Usage: python3 -I music.py <mood> <seconds> <out.wav> [episode]
The mood follows the crime (tension, dark, romance, investigate, drive, pulse, sad, hopeful); the episode number
varies key, tempo, drum pattern, arpeggio and texture so no two episodes share the same track."""
import sys, numpy as np, soundfile as sf

mood, DUR, OUT = sys.argv[1], float(sys.argv[2]), sys.argv[3]
EP = int(sys.argv[4]) if len(sys.argv) > 4 else 1
SR = 48000
MOODS = {  # bpm, root midi, chord progression, arp pattern, drum style
    'tension':     (96, 49, [[0, 3, 7], [1, 5, 8], [-2, 3, 7], [-4, 0, 3]], [0, 1, 2, 3, 1, 2, 3, 2], 'half'),
    'dark':        (78, 45, [[0, 3, 7], [-1, 3, 6], [-4, 0, 3], [-5, -2, 2]], [0, 2, 1, 3, 0, 2, 1, 3], 'sparse'),
    'romance':     (84, 55, [[0, 4, 7], [-3, 0, 4], [-4, -1, 3], [-5, -2, 2]], [0, 2, 1, 2, 3, 2, 1, 2], 'soft'),
    'investigate': (100, 52, [[0, 3, 7], [0, 3, 8], [-2, 3, 7], [-4, 0, 3]], [0, 2, 3, 2, 1, 2, 3, 2], 'tick'),
    'drive':       (112, 50, [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -1, 2]], [0, 1, 2, 1, 3, 2, 1, 2], 'four'),
    'pulse':       (106, 52, [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], [0, 2, 1, 3, 0, 2, 1, 3], 'four'),
    'sad':         (72, 53, [[0, 3, 7], [-4, 0, 3], [-7, -4, 0], [-5, -1, 2]], [0, 1, 2, 3, 2, 1, 0, 2], 'none'),
    'hopeful':     (98, 57, [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]], [0, 1, 2, 3, 2, 1, 0, 2], 'soft'),
}
BPM, ROOT, PROG, ARP, DRUMS = MOODS.get(mood, MOODS['tension'])
rng = np.random.default_rng(1000 + EP)
ROOT += [0, 2, -2, 3, -3, 1, -1][EP % 7]                     # key
BPM *= [1.0, .95, 1.05, .97, 1.03][EP % 5]                  # tempo
ARP = ARP[EP % 8:] + ARP[:EP % 8]                           # arpeggio starts on a different note
PROG = PROG[EP % 2:] + PROG[:EP % 2] if EP % 3 == 0 else PROG
BRIGHT = [1.0, .7, 1.3][EP % 3]                             # pad timbre
BEAT = 60 / BPM; BAR = 4 * BEAT
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(t0, sig, pan=0.0):
    a = int(t0 * SR); b = min(N, a + len(sig))
    if b <= a: return
    s = sig[:b - a]; L[a:b] += s * (1 - pan) ** .5 * .9; R[a:b] += s * (1 + pan) ** .5 * .9
def tt(d): return np.arange(int(d * SR)) / SR
def saw(f, t): return 2 * ((f * t) % 1) - 1
def pad(freqs, d):
    t = tt(d); env = np.minimum(1, t / .8) * np.minimum(1, (d - t) / .8)
    s = sum(np.sin(2 * np.pi * f * det * t) + .3 * BRIGHT * np.sin(4 * np.pi * f * det * t) for f in freqs for det in (.996, 1.004))
    return .045 * env * s
def bass(f, d):
    t = tt(d); env = np.minimum(1, t / .005) * np.exp(-t * 3) * np.minimum(1, (d - t) / .03)
    return .3 * env * (np.sin(2 * np.pi * f * t) + .25 * np.tanh(3 * np.sin(2 * np.pi * f * t)))
def kick():
    t = tt(.35); f = 48 + 110 * np.exp(-t * 35); return .75 * np.exp(-t * 10) * np.sin(2 * np.pi * np.cumsum(f) / SR)
def snare():
    t = tt(.25); return .22 * np.exp(-t * 18) * rng.uniform(-1, 1, len(t)) + .12 * np.exp(-t * 25) * np.sin(2 * np.pi * 190 * t)
def hat(): t = tt(.06); return .06 * np.exp(-t * 70) * rng.uniform(-1, 1, len(t))
def tick(): t = tt(.03); return .05 * np.exp(-t * 200) * np.sin(2 * np.pi * 2400 * t)
def pluck(f):
    t = tt(.45); return .085 * np.exp(-t * 7) * (np.sin(2 * np.pi * f * t) + .35 * saw(f * 2, t) * np.exp(-t * 15))
def drone(f, d):
    t = tt(d); return .03 * np.minimum(1, t / 2) * np.sin(2 * np.pi * f * t) * (1 + .3 * np.sin(2 * np.pi * .15 * t))

put(0, drone(hz(ROOT - 24), DUR))
bars = int(DUR / BAR) + 1
for bi in range(bars):
    t0 = bi * BAR; ch = [ROOT + n for n in PROG[bi % len(PROG)]]
    put(t0, pad([hz(n) for n in ch], BAR))
    on = 1 <= bi and t0 < DUR - BAR * 1.2
    for k in range(4):
        tb = t0 + k * BEAT
        if DRUMS != 'none' or k == 0: put(tb, bass(hz(ch[0] - 12), BEAT * .9) * (.6 if DRUMS in ('none', 'soft') else 1))
        if not on: continue
        if DRUMS == 'four': put(tb, kick()); put(tb + BEAT / 2, hat(), .35)
        if DRUMS == 'four' and k in (1, 3): put(tb, snare(), .1)
        if DRUMS == 'half' and k == 0: put(tb, kick())
        if DRUMS == 'half' and k == 2: put(tb, snare(), .1)
        if DRUMS == 'half': put(tb + BEAT / 2, hat() * .7, .35)
        if DRUMS == 'sparse' and k == 0 and bi % 2 == 0: put(tb, kick() * .8)
        if DRUMS == 'soft' and k in (0, 2): put(tb, kick() * .45)
        if DRUMS == 'tick': [put(tb + j * BEAT / 4, tick(), (-.3, .3)[j % 2]) for j in range(4)]; put(tb, kick() * .6) if k == 0 else None
    if bi >= 2 and t0 < DUR - BAR and DRUMS != 'none' or (DRUMS == 'none' and bi % 2 == 1):
        notes = ch + [ch[1] + 12]
        for k in range(8): put(t0 + k * BEAT / 2, pluck(hz(notes[ARP[k] % 4] + 12)), (-.4, .4)[k % 2])

x = np.stack([L, R], 1); t = np.arange(N) / SR
x *= (np.minimum(1, t / 1.0) * np.minimum(1, (DUR - t) / 2.0))[:, None]
x /= np.abs(x).max() or 1
sf.write(OUT, (x * .89).astype(np.float32), SR, subtype='PCM_16')
print('music', mood, EP, round(DUR, 1), 's')
