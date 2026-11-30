"""Compact script builder for Daily IT Task reels.
Write narration with {English|देवनागरी} marks: the voice reads the Devanagari, the captions show the English.
Every reel follows the viral format: hook → open loop → steps → (result) → secret → engage → closing.
Usage (in a spec file):  from spec import *;  reel(3, title=..., hook=..., steps=[...], ...)  → writes tasks/epNNN.json"""
import json, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
_pairs = {}
def V(t):
    """'{ipconfig|आई पी कॉन्फ़िग}' → spoken Devanagari; remembers the caption spelling."""
    def f(m):
        en, hi = m.group(1), m.group(2); _pairs[hi] = en; return hi
    return re.sub(r'\{([^{}|]+)\|([^{}|]+)\}', f, t)
def S(type, vo, **k): return {'type': type, 'style': k.pop('style', 'CALM'), 'vo': V(vo), **k}

# --- scenes -------------------------------------------------------------------------------------------------
def hook(l1, l2, l3, emoji, vo, **k): return S('hook', vo, line1=l1, line2=l2, line3=l3, emoji=emoji, style='SERIOUS', **k)
def lap(head, screen, vo, **k): return S('laptop', vo, mode='screen', head=head, screen=screen, style='SERIOUS', bg=k.pop('bg', '#0b0f1a'), **k)
def steal(head, vo, **k): return S('laptop', vo, mode='steal', head=head, style='SERIOUS', bg='#0b0f1a', **k)
def block(head, vo, **k): return S('laptop', vo, mode='block', head=head, style='CONFIDENT', bg='#f7f9fd', **k)
def browser(head, vo, mode='fail', **k): return S('browser2', vo, head=head, mode=mode, **k)
def keys(ks, label, vo, head='स्टेप 1'): return S('keys', vo, head=head, keys=ks, label=label)
def run(cmd, vo, head='Run में टाइप करें', **k): return S('run', vo, head=head, cmd=cmd, **k)
def start(vo, head='Admin CMD खोलें', app='Command Prompt', query='cmd', **k): return S('start', vo, head=head, app=app, query=query, **k)
def term(lines, vo, head, shell='cmd', **k): return S('term', vo, head=head, shell=shell, lines=lines, **k)
def win(title, rows, vo, head, **k): return S('window', vo, head=head, title=title, rows=rows, **k)
def reg(path, values, vo, head, **k): return S('regedit', vo, head=head, path=path, values=values, **k)
def exp(path, items, vo, head, **k): return S('explorer', vo, head=head, path=path, items=items, **k)
def note(text, file, vo, head='🤫 Secret · 1-Click File'): return S('notepad', vo, head=head, text=text, file=file, style='CONFIDENT')
def desk(file, runlines, done, vo, head='अब बस Double-Click 🖱️'): return S('desk', vo, head=head, file=file, run=runlines, done=done, style='CONFIDENT')
def card(emoji, title, lines, vo, head, bg='#ffffff', **k): return S('cards', vo, head=head, emoji=emoji, title=title, lines=lines, bg=bg, **k)
def recap(steps, vo, head='याद रखिए'): return S('recap', vo, head=head, steps=steps, style='CONFIDENT')

# --- one reel -----------------------------------------------------------------------------------------------
def reel(ep, title, tagline, thumb, source, hook, loop, steps, word, friend, nxt, music='drive', loop_vo=None, accent='#e11d2e', os_=None):
    sc = [hook, S('text', loop_vo or 'और आख़िर में, एक सीक्रेट ट्रिक भी बताऊँगा।', bg='#ffffff', big='आख़िर तक देखिए 👀', small=loop, size=120, style='CONFIDENT')]
    sc += steps
    sc.append(S('engage', f'इसे सेव कीजिए, और {friend} को भेजिए। कमेंट में लिखिए, {word[1]}।', word=word[0], style='CONFIDENT'))
    sc.append(S('closing', 'मैं हूँ {RJ Nehra|आर जे नेहरा}। फ़ॉलो कीजिए, कल, एक और टास्क।', line='रोज़ 1 टास्क · 1 नया हुनर', style='CONFIDENT'))
    th = {'layout': 'it', 'usb': False, **thumb}
    J = {'ep': ep, 'series': 'RJ NEHRA | DAILY IT TASK', 'label': 'TASK', 'pov': True, 'title': title, 'tagline': tagline, 'source': source,
         'accent': accent, 'music': music, **({'os': os_} if os_ else {}), 'next': nxt, 'thumb': th, 'scenes': sc,
         'show': sorted(([h, e] for h, e in _pairs.items()), key=lambda p: -len(p[0]))}
    p = os.path.join(ROOT, 'tasks', f'ep{ep:03d}.json')
    json.dump(J, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    _pairs.clear()
    return p

def scr(title, sub, rows, reveal, color='#16a34a', icon='💻'):
    """White panel for a laptop hook screen: title, rows [label, value], and a badge revealed later."""
    r = ''.join(f'<div style="display:flex;justify-content:space-between;gap:14px;margin-top:12px;font:600 24px Mukta"><span style="color:#556">{a}</span><b>{b}</b></div>' for a, b in rows)
    return (f'<div style="position:absolute;inset:26px 36px;background:#fff;border-radius:14px;padding:22px 28px;color:#1b1f2a">'
            f'<div style="font:800 32px Mukta">{icon} {title}</div><div style="font:600 22px Mukta;color:#556">{sub}</div>{r}'
            f'<div class="rv" style="margin-top:18px;display:inline-block;padding:8px 22px;border-radius:10px;background:{color};color:#fff;font:800 32px Mukta">{reveal}</div></div>')
