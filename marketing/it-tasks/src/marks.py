"""Sound marks for a Daily IT Task reel: keyboard ticks while text is typed, clicks where the pointer clicks.
Mirrors the timing rules in it-scenes.js. Usage: python3 marks.py <work dir>  (reads timeline.json, writes sfx.json)"""
import json, sys
W = sys.argv[1]; T = json.load(open(W + '/timeline.json', encoding='utf-8'))
TY = lambda n, cap: min(.055, cap / max(1, n))
keys, taps, cards, spark = [], [], [], []
def typing(t0, text, cap):
    r = TY(len(text), cap); step = max(1, round(.06 / r))
    keys.extend(t0 + i * r for i in range(0, len(text), step)); return t0 + len(text) * r
for s in T['scenes']:
    S, d, ty = s['start'], s['end'] - s['start'], s['type']
    if ty == 'keys':
        taps.extend(S + .5 + i * .35 for i in range(len(s['keys'])))
    elif ty == 'run':
        te = typing(S + .7, s['cmd'], 1.6) - S; taps.append(S + min(d - .2, max(te + .8, d * .8)))
    elif ty == 'regedit':
        Q = [[a - S, b - S] for a, b, _ in s['sents']]; nav = not s.get('ready') and len(Q) >= 3
        te = -9 if s.get('ready') else (typing(S + (Q[1][0] if nav else .5), 'Computer\\' + s['path'], max(1, (Q[1][1] - Q[1][0]) * .9) if nav else 2) - S)
        th = .4 if s.get('ready') else Q[-1][0] + .4 if nav else max(te + .8, d * .45)
        if s.get('hl') or s.get('edit'): taps.extend([S + th - .1, S + th + .15])
        if s.get('edit'):
            two = len(Q) >= 2
            t1 = Q[0][1] if two else max(th + .8, d * .6); t2 = (Q[1][0] + Q[1][1]) / 2 if two else max(t1 + .7, d * .75)
            t3 = Q[1][1] - .2 if two else min(d - .1, max(t2 + .8, d * .9))
            keys.append(S + t2); taps.append(S + t3)
    elif ty == 'term':
        n = len(s['lines'])
        for i, l in enumerate(s['lines']):
            keys.append(typing(S + .4 + i * (d * .8) / n, l[0], 1.8))
    elif ty == 'explorer':
        te = typing(S + .5, s['path'], 2) - S
        if s.get('hl') is not None: taps.append(S + max(te + 1, d * .6))
    elif ty == 'window':
        acts = [r for r in s['rows'] if r.get('to') is not None or r.get('k') == 'btn']
        for j, r in enumerate(acts):
            A = .6 + (j + .5) * (d * .85 - .6) / len(acts); taps.append(S + A)
            if r.get('k') == 'field': typing(S + A + .1, str(r['to']), 1.2)
    elif ty == 'start':
        Q = [[a - S, b - S] for a, b, _ in s['sents']]; k = len(Q) > 1
        tc = Q[1][0] + (Q[1][1] - Q[1][0]) * .45 if k else d * .55; ty_ = Q[1][1] - .15 if k else d * .85
        taps.append(S + .3); typing(S + .9, s.get('query', 'cmd'), .6); taps.extend([S + tc, S + ty_])
    elif ty == 'browser2':
        te = typing(S + .4, s.get('url', 'www.example.com'), 1.1); keys.append(te)
    elif ty == 'notepad':
        Q = [[a - S, b - S] for a, b, _ in s['sents']]; L = Q[1] if len(Q) > 1 else [.3, d]; dur = L[1] - L[0]
        typing(S + L[0], s['text'], dur * .55); tS = L[0] + dur * .62; tF = tS + .4; tv = L[1] - .1
        typing(S + tF, s.get('file', 'NetFix.bat'), max(.4, tv - tF - .4)); taps.append(S + tv)
    elif ty == 'desk':
        taps.extend([S + d * .18, S + d * .36, S + d * .5])
    elif ty == 'laptop':
        taps.append(S + .85)
        if s.get('mode') == 'block': spark.append(S + 1.2)
    elif ty == 'engage':
        cards.extend(S + .2 + i * d * .18 for i in range(4))
    elif ty in ('reveal', 'tips', 'recap'):
        n = len(s.get('steps') or s.get('tips') or s.get('items'))
        cards.extend(S + .2 + k * d * .8 / n for k in range(n))
    if ty in ('lesson', 'help', 'cta'): spark.append(S + .5)
sc = {f"{i}-{s['type']}": [s['start'], s['until']] for i, s in enumerate(T['scenes'])}
json.dump({'total': T['total'], 'scenes': sc, 'marks': {'cards': cards, 'sparkles': spark, 'taps': taps, 'keys': keys}}, open(W + '/sfx.json', 'w'))
