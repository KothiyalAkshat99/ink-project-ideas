"""The chip's registers a second time for `chiproll 1` at 60 frames: no formulas, every voice is counted on by one step in each frame. make.py compares it with roll.py."""
from fractions import Fraction as Fr
import roll as Q
class L:                                     # a list that is walked
    def __init__(s, q): s.q = q; s.i = 0
    def now(s): return s.q[0][s.i]
    def step(s): s.i += 1; n = len(s.q[0]); s.i = s.i if s.i < n else n - 1 if s.q[1] is None else s.q[1]
def walk(v):
    w, a = v['mv']
    if w == 'by': v['off'] += a
    elif abs(v['off']) <= a: v['off'] = 0
    else: v['off'] += -a if v['off'] > 0 else a
def registers(s):
    t = Fr(0); sec = None; R = [0] * 11; R[7] = 0xB8; out = []; V = [dict(on=0, vol=15, ins={}, n=0, off=0, mv=None, vib=None, arp=None, cut=None) for _ in range(3)]; pd = {p[0]: p[1] for p in s.pat}; ins = {n: dict(l) for n, l, _ in s.ins}; bpm = Fr(s.h('tempo')); sw = s.h('swing', (1, 1)); evs = []
    for n in s.h('order'):
        for r, c in enumerate(pd[n]):
            for x in c:
                for f in x[3]:
                    if f[:6] == 'tempo:': bpm = Fr(f[6:])
            evs.append((t, c)); t += Fr(60, 1) / bpm / s.h('beat', 4) * Fr(2 * sw[r % 2], sw[0] + sw[1])
    k = 0; frame = 0
    while Fr(frame + 1, 60) <= t or (Fr(frame, 60) < t and int(t * 60) > frame):
        if k < len(evs) and evs[k][0] < Fr(frame + 1, 60):
            for i, (n, vol, inst, fx) in enumerate(evs[k][1]):
                v = V[i]; fx = dict(x.split(':') for x in fx); v['vol'] = v['vol'] if vol is None else vol; v['ins'] = ins[inst] if inst else v['ins']
                if v['on'] and v['mv'] and (n is None or 'to' in fx) and ('up' in fx or 'down' in fx or 'to' in fx): walk(v)
                if n == -1: v['on'] = 0
                elif n is not None and 'to' in fx and v['on']: v['off'] += Q.CUT[v['n']] - Q.CUT[n]; v['n'] = n; v['mv'] = ('to', int(fx['to'])); v['fresh'] = 1
                elif n is not None: v.update(on=1, n=n, off=0, mv=None, vib=None, arp=None, cut=None, vp=0, vd=1, ap=0); v['l'] = {a: L(b) for a, b in v['ins'].items()}; v['new'] = 1
                if 'up' in fx: v['mv'] = ('by', -int(fx['up'])); v['fresh'] = 1
                if 'down' in fx: v['mv'] = ('by', int(fx['down'])); v['fresh'] = 1
                if 'vib' in fx: v['vib'] = None if fx['vib'] == '0' else (int(fx['vib'][0], 16), int(fx['vib'][1], 16)); v['vs'] = v.get('age', 0) if not v.get('new') else 0
                if 'arp' in fx: v['arp'] = [int(x, 16) for x in fx['arp']] or None
                if 'cut' in fx: v['cut'] = int(fx['cut']) + 1
            k += 1
        noise = None
        for i, v in enumerate(V):
            if not v['on']: R[8 + i] = 0; continue
            if v.pop('new', 0): v['age'] = 0
            else:
                v['age'] += 1; [x.step() for x in v['l'].values()]
            if not v.pop('fresh', 0) and v['mv'] and v['age']:
                walk(v)
            if v['cut'] and v['cut'] > 0:
                v['cut'] -= 1
                if not v['cut']: v['cut'] = -1
            a = v['arp'][v['age'] % len(v['arp'])] if v['arp'] else v['l']['arp'].now() if 'arp' in v['l'] else 0; p = Q.CUT[max(0, min(95, v['n'] + a))] + v['off']
            if v['vib']:
                d, w = v['vib']; x = 0; up = 1
                for _ in range(v['age'] % (4 * w)):
                    x += up
                    if x == w: up = -1
                    if x == -w: up = 1
                p += int(Fr(d * x, w))
            p = max(1, min(4095, p)); R[2 * i:2 * i + 2] = [p % 256, p // 256]; lv = v['l']['volume'].now() if 'volume' in v['l'] else 15; R[8 + i] = 0 if v['cut'] == -1 else int(Fr(lv * v['vol'], 15)); n = v['l']['noise'].now() if 'noise' in v['l'] else None; tn = v['l']['tone'].now() if 'tone' in v['l'] else 1
            bits = format(R[7], '08b'); b = list(bits); b[7 - i] = '0' if tn else '1'; b[4 - i] = '1' if n is None else '0'; R[7] = int(''.join(b), 2); noise = n if n is not None else noise
        if noise is not None: R[6] = noise
        out.append(R[:]); frame += 1
    return out
