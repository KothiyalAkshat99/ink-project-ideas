"""Reference model of chordcoach: python3 chordref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, math, random, array, wave, datetime
from fractions import Fraction as Fr
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
class Fail(Exception): pass
VOICES = ['fasi', 'kanokano', 'tenoa', 'laulalo']; SEMI = [0, 2, 4, 5, 7, 9, 11]; LET = 'CDEFGAB'; LS = dict(zip(LET, SEMI))
def tonic(k): return LS[k[0]] + {'': 0, 'b': -1, '#': 1}[k[1:]]
def reg(v): return {'tenoa': -12, 'laulalo': -24}.get(v, 0)
class Sym:
    """a written number: degree 0..6, x, octave"""
    __slots__ = ('d', 'x', 'o')
    def __init__(s, d, x, o): s.d, s.x, s.o = d, x, o
    def __str__(s): return str(s.d + 3) + ('x' if s.x else '') + ("'" * s.o if s.o > 0 else ',' * -s.o)
    def __eq__(s, t): return isinstance(t, Sym) and (s.d, s.x, s.o) == (t.d, t.x, t.o)
    def h(s): return s.d + 7 * s.o
    def midi(s, k, v): return 60 + tonic(k) + reg(v) + SEMI[s.d] + s.x + 12 * s.o
    def name(s, k, v):
        i = LET.index(k[0]) + s.d; l = LET[i % 7]; m = s.midi(k, v); o = 4 + s.o + i // 7 + reg(v) // 12; a = m - (12 * (o + 1) + LS[l]); return l + ('b' * -a if a < 0 else '#' * a) + str(o)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def sym(t):
    m = re.fullmatch(r"([3-9])(x?)('*|,*)", t); return Sym(int(m[1]) - 3, bool(m[2]), len(m[3]) * (-1 if m[3][:1] == ',' else 1)) if m else None
def fs(x): return str(x) if x.denominator == 1 else (f'{x.numerator // x.denominator}+' if x > 1 else '') + f'{x.numerator % x.denominator}/{x.denominator}'
def pf(t): a, _, b = t.partition('+'); return Fr(a) + Fr(b) if b else Fr(a)
class Song:
    def __init__(s): s.title = None; s.key = 'C'; s.time = '4/4'; s.speed = 80; s.v = {}; s.first = None; s.bars = 0; s.dbl = []; s.lea = []; s.rem = []; s.chords = None; s.click = False
    def beats(s): a, b = map(int, s.time.split('/')); return a // 3 if b == 8 else a
    def total(s): return s.beats() * s.bars if not s.first else s.first + s.beats() * (s.bars - 2) + s.beats() - s.first
    def start(s, b): return Fr(s.beats() * b) if not s.first or b == 0 else Fr(s.first + s.beats() * (b - 1))
    def place(s, t):
        """(bar, beat from 1)"""
        b = 0
        while b + 1 < s.bars and s.start(b + 1) <= t: b += 1
        return b + 1, t - s.start(b) + 1 + (s.beats() - s.first if s.first and b == 0 else 0)
def parse(f):
    try: L = open(f, encoding='utf-8').read().split('\n')
    except OSError: raise Fail(f'cannot read {f}')
    s = Song(); V = {}; D = {}; ends = {}
    for n, l in enumerate(L, 1):
        def bad(w): raise Fail(f'{f}:{n}: {w}')
        t = l.strip(); w, _, r = t.partition(' '); r = r.strip(); wl = w.lower().replace('ā', 'a').replace('ē', 'e') if STAGE >= 3 else w
        if not t: continue
        if t[0] == '#': s.rem.append(t); continue
        if wl == 'title': s.title = r
        elif wl == 'key':
            if not re.fullmatch(r'[A-G][b#]?', r) or r in ('Cb', 'B#', 'E#', 'Fb'): bad(f'{r} is not a key')
            s.key = r
        elif wl == 'time':
            if not re.fullmatch(r'[234]/4|[23]/2|(6|9|12)/8' if STAGE >= 3 else r'[234]/4', r): bad(f'{r} is not a time')
            s.time = r
        elif wl == 'speed':
            if not r.isdigit() or int(r) == 0: bad(f'{r} is not a speed')
            s.speed = int(r)
        elif wl == 'lea' and STAGE >= 3: s.lea.append(r)
        elif wl == 'chords' and STAGE >= 5: s.chords = r.split(); s.cl = n
        elif wl in (VOICES if STAGE >= 3 else VOICES[:1]):
            B = V.setdefault(wl, []); x = r; parts = re.split(r'(\|\|?)', x)
            if parts[0].strip() == '' and len(parts) > 1: parts = parts[2:] 
            bars = []; dd = []
            for i in range(0, len(parts), 2):
                if i == len(parts) - 1 and parts[i].strip() == '' and i: break
                bars.append(parts[i]); dd.append(i + 1 < len(parts) and parts[i + 1] == '||')
            if any(dd) and STAGE < 3: bad('I do not know ||')
            for b, q in zip(bars, dd):
                cells = re.split(r'[:/]' if STAGE >= 3 else ':', b); C = []
                for c in cells:
                    c = re.sub(r'\s', '', c); it = []
                    while c:
                        m = re.match(r"([3-9])([x',]*)", c)
                        if m:
                            k = m[2]; q2 = m[1] + 'x' * k.count('x') + k.replace('x', ''); y = sym(q2)
                            if not y or k.count('x') > 1 or "'" in k and ',' in k: bad(f'{m[0]} is not a tone')
                            if y.x and y.d in (2, 6): bad(f'there is no {y.d + 3}x')
                            if STAGE < 3 and k != q2[1:]: bad(f'{m[0]} is not a tone')
                            it.append(y); c = c[m.end():]
                        elif c[0] in '-0': it.append(c[0]); c = c[1:]
                        else: bad(f'I do not understand {c[0]}')
                    if len(it) > 1 and STAGE < 3: bad('more than one number in a beat')
                    if not it and STAGE < 3: bad('an empty beat')
                    C.append(it or ['0'])
                B.append((C, n)); D.setdefault(wl, []).append(q)
        else: bad(f'I do not understand {w}')
    if not V: raise Fail(f'{f}:{len(L)}: no voice')
    per = s.beats(); N = {len(b) for b in V.values()}
    ref_ = next(iter(V.values()))
    for v, B in V.items():
        a, z = len(B[0][0]), len(B[-1][0])
        if a < per and len(B) > 1 and a + z == per and STAGE >= 3 and BUG != 'nopickup': fst = a
        else: fst = None
        for i, (C, n) in enumerate(B):
            want = per if fst is None else fst if i == 0 else per - fst if i == len(B) - 1 else per
            if len(C) != want: raise Fail(f'{f}:{n}: bar {i + 1} has {len(C)} beats, {want} would be right')
        if len(B) != len(ref_): raise Fail(f'{f}:{B[-1][1]}: {v} has {len(B)} bars, {next(iter(V))} has {len(ref_)}')
        if v != next(iter(V)) and fst != s.first: raise Fail(f'{f}:{B[0][1]}: bar 1 has {len(B[0][0])} beats')
        s.first = fst; E = []; t = Fr(0)
        for C, n in B:
            for it in C:
                for y in it:
                    u = Fr(1, len(it))
                    if y == '-':
                        if not E: raise Fail(f'{f}:{n}: nothing to go on with')
                        if BUG == 'again' and t.denominator == 1 and E[-1][2] is not None: E.append([t, u, E[-1][2]])
                        else: E[-1][1] += u
                    elif y == '0':
                        if E and E[-1][2] is None: E[-1][1] += u
                        else: E.append([t, u, None])
                    else: E.append([t, u, y])
                    t += u
        s.v[v] = E
    s.bars = len(ref_); s.dbl = sorted({i + 1 for d in D.values() for i, q in enumerate(d) if q}); s.v = {v: s.v[v] for v in VOICES if v in s.v}
    return s
# ---------- writing
def cells(s, E):
    """for each beat the numbers in it, as few as possible"""
    T = int(s.total()); o = []; i = 0
    for b in range(T):
        P = []
        for t, u, y in E:
            if t + u <= b or t >= b + 1: continue
            P.append((max(t, Fr(b)) - b, t >= b, y))
        n = 1
        while any((p * n).denominator != 1 for p, _, _ in P): n += 1
        c = ['-'] * n
        for p, new, y in P: c[int(p * n)] = ('0' if y is None else str(y) if new else '-')
        if P[0][2] is None:
            for k in range(n):
                q = [x for x in P if x[0] * n <= k][-1]
                if q[2] is None: c[k] = '0'
        else:
            for k in range(n):
                q = [x for x in P if x[0] * n <= k][-1]
                if q[2] is None: c[k] = '0'
        o.append(c)
    return o
def bars(s, cs):
    o = []; i = 0; per = s.beats()
    for b in range(s.bars): n = per if not s.first else s.first if b == 0 else per - s.first if b == s.bars - 1 else per; o.append(cs[i:i + n]); i += n
    return o
def seps(s, b, n):
    """separators inside bar b of n beats"""
    off = s.beats() - n if s.first and b == 0 else 0; return ['/' if s.beats() == 4 and off + k == 2 else ':' for k in range(1, n)]
def wsong(s):
    H = s.rem + ([f'title {s.title}'] if s.title is not None else []) + [f'key {s.key}', f'time {s.time}', f'speed {s.speed}', '']; B = {v: bars(s, cells(s, E)) for v, E in s.v.items()}
    for a in range(0, s.bars, 4):
        for v in s.v:
            l = f'{v:9}|'
            for b in range(a, min(a + 4, s.bars)):
                x = B[v][b]; p = seps(s, b, len(x)) + ['']; l += ''.join(''.join(c) + q for c, q in zip(x, p)) + ('||' if b + 1 in s.dbl else '|')
            H.append(l)
        H.append('')
    if s.chords: H += ['chords ' + ' '.join(s.chords), '']
    H += [f'lea {x}' for x in s.lea] + ([''] if s.lea else [])
    return '\n'.join(H[:-1]) + '\n'
def tones(s):
    o = ([f'title {s.title}'] if s.title is not None else []) + [f'key {s.key}', f'time {s.time}', f'speed {s.speed}'] + ([f'first {s.first}'] if s.first else [])
    for v, E in s.v.items():
        for t, u, y in E:
            if y is not None: b, q = s.place(t); o.append(f'{v} {b} {fs(q)} {fs(u)} {y} {y.name(s.key, v)} {hz(y.midi(s.key, v)):.2f}')
    if STAGE >= 3: o += [f'double after {d}' for d in s.dbl] + (['chords ' + ' '.join(s.chords)] if s.chords else []) + [f'lea {x}' for x in s.lea] + [f'bars {s.bars}']
    return '\n'.join(o) + '\n'
def untones(f):
    s = Song(); s.title = None; R = {}
    for l in open(f, encoding='utf-8').read().split('\n'):
        w, _, r = l.partition(' ')
        if w in ('title', 'key', 'time'): setattr(s, w, r)
        elif w == 'speed': s.speed = int(r)
        elif w == 'first': s.first = int(r)
        elif w == 'bars': s.bars = int(r)
        elif w == 'double': s.dbl.append(int(r.split()[1]))
        elif w == 'chords': s.chords = r.split()
        elif w == 'lea': s.lea.append(r)
        elif w in VOICES: R.setdefault(w, []).append(r.split())
        elif w: raise Fail(f'{f}: I do not understand {w}')
    for v in VOICES:
        if v not in R: continue
        E = []; t = Fr(0)
        for b, q, u, y, *_ in R[v]:
            at = s.start(int(b) - 1) + pf(q) - 1 - (s.beats() - s.first if s.first and b == '1' else 0)
            if at > t: E.append([t, at - t, None])
            E.append([at, pf(u), sym(y)]); t = at + pf(u)
        if t < s.total(): E.append([t, s.total() - t, None])
        s.v[v] = E
    return s
# ---------- sound
RATE = 22050; TAB = [(math.sin(2 * math.pi * i / 4096) + .3 * math.sin(4 * math.pi * i / 4096) + .12 * math.sin(6 * math.pi * i / 4096)) for i in range(4096)]
def render(s, parts, speed, f, click=False, t0=Fr(0), t1=None):
    """parts: [(events, voice, level)] in beats"""
    t1 = t1 or s.total(); at = lambda t: int((t - t0) * 60 * RATE / speed + Fr(1, 2)); n = at(t1); X = array.array('d', bytes(8 * n)); ramp = 220
    for E, v, lev in parts:
        for t, u, y in E:
            if y is None or t + u <= t0 or t >= t1: continue
            a, b = at(max(t, t0)), at(min(t + u, t1)); st = hz(y.midi(s.key, v)) * 4096 / RATE; ph = 0.; L = b - a
            if BUG == 'flat': st *= .97
            for i in range(a, b): k = i - a; X[i] += lev * TAB[int(ph) & 4095] * min(1, k / ramp, (L - k) / ramp); ph += st
    if click:
        for b in range(int(t1 - t0)):
            a = at(t0 + b)
            for i in range(a, min(n, a + 550)): X[i] += .18 * math.sin(2 * math.pi * 1500 * (i - a) / RATE) * (1 - (i - a) / 550)
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(array.array('h', [max(-32767, min(32767, int(x * 32767))) for x in X]).tobytes())
def full(s): return [(E, v, .6 / len(s.v)) for v, E in s.v.items()]
# ---------- lines for first sight
LEV = {1: ('3', '8', 1), 2: ('9,', "3'", 2), 3: ('7,', "5'", 4), 4: ('7,', "5'", 4)}
def hsym(h): return Sym(h % 7, False, h // 7)
def rhythm(r, per, nb, lev):
    o = []
    for b in range(nb - 1):
        k = 0
        while k < per:
            c = [1]
            if k % 2 == 0 and k + 2 <= per: c += [2] * (2 if lev == 1 else 1)
            if lev >= 3: c.append('p')
            x = r.choice(c)
            if x == 'p': o += [Fr(1, 2)] * 2; k += 1
            else: o.append(Fr(x)); k += x
    return o + [Fr(per)]
def line(r, lev, per, nb, want=None):
    lo, hi, big = LEV[lev]; lo, hi = sym(lo).h(), sym(hi).h()
    while True:
        R = rhythm(r, per, nb, lev); n = len(R); H = [r.choice([0, 2, 4])]; end = r.choice([(1, 0)] + ([(6, 7), (-1, 0)] if lev > 1 else []))
        if lev >= 3 and sum(x == Fr(1, 2) for x in R) == 0: continue
        for i in range(1, n - 2):
            c = [h for h in range(lo, hi + 1) if abs(h - H[-1]) <= big and not (len(H) > 1 and H[-1] == H[-2] == h) and not (len(H) > 1 and abs(H[-1] - H[-2]) >= 3 and (h - H[-1]) * (H[-1] - H[-2]) >= 0 or len(H) > 1 and abs(H[-1] - H[-2]) >= 3 and abs(h - H[-1]) != 1)]
            if not c: break
            if lev == 1: H.append(r.choice([h for h in c if h != H[-1]] * 4 + c) if c else 0)
            else: H.append(r.choice([h for h in c if abs(h - H[-1]) == 1] * 3 + c))
        if len(H) < n - 2: continue
        H += end
        if not sight_ok(H, lev, big): continue
        S = [hsym(h) for h in H]
        if lev == 4:
            c = [i for i in range(1, n - 1) if H[i - 1] % 7 == 4 and H[i + 1] == H[i - 1] and H[i] == H[i - 1] - 1]
            if len(c) != 1: continue
            S[c[0]].x = True
        return S, R
def sight_ok(H, lev, big):
    if H.count(max(H)) != 1 or any(a == b == c for a, b, c in zip(H, H[1:], H[2:])): return False
    D = [b - a for a, b in zip(H, H[1:])]
    if any(abs(d) > big for d in D) or any(abs(a) >= 3 and (b * a >= 0 or abs(b) != 1) for a, b in zip(D, D[1:])) or abs(D[-1]) >= 3: return False
    return not (lev == 2 and not any(abs(d) == 2 for d in D) or lev >= 3 and not any(abs(d) >= 3 for d in D))
def lsong(S, R, key, time_, title, speed=72):
    s = Song(); s.title, s.key, s.time, s.speed = title, key, time_, speed; t = Fr(0); E = []
    for y, u in zip(S, R): E.append([t, u, y]); t += u
    s.v['fasi'] = E; s.bars = int(t / s.beats()); return s
# ---------- four voices
CH = {'1': (0, 4, 7), '2': (2, 5, 9), '4': (5, 9, 0), '5': (7, 11, 2), '57': (7, 11, 2, 5), '6': (9, 0, 4)}; NAMES = ['1', '1b', '2', '2b', '4', '4b', '5', '5b', '57', '6']
class Rules:
    def __init__(r):
        r.off = set(); r.range = {'fasi': (60, 79), 'kanokano': (55, 74), 'tenoa': (48, 67), 'laulalo': (40, 62)}; r.far = 12; r.par = (7, 0); r.leap = {v: (7 if v in ('kanokano', 'tenoa') else 12, (6, 10, 11)) for v in VOICES}; r.chords = NAMES[:]
        r.order = {'1': NAMES, '1b': NAMES, '2': ['5', '5b', '57'], '4': ['1', '1b', '2', '2b', '5', '5b', '57'], '5': ['1', '1b', '6', '57', '5', '5b'], '57': ['1', '6'], '6': ['2', '2b', '4', '4b', '5', '5b']}
        for x in ('2', '4', '5'): r.order[x + 'b'] = r.order[x]
RN = ['crossing', 'far', 'missing', 'other', 'double', 'parallel', 'hidden', 'leading', 'seventh', 'leap', 'overlap', 'order', 'end']
def nmidi(t):
    m = re.fullmatch(r'([A-G])([b#]?)(\d)', t); return 12 * (int(m[3]) + 1) + LS[m[1]] + {'': 0, 'b': -1, '#': 1}[m[2]] if m else None
def rules(f):
    r = Rules()
    if not f or STAGE < 8: return r
    for n, l in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
        w = l.split(); ok = True
        if not w or w[0][0] == '#': continue
        if w[0] == 'without' and len(w) == 2 and w[1] in RN: r.off.add(w[1])
        elif w[0] == 'range' and len(w) == 4 and w[1] in VOICES and nmidi(w[2]) and nmidi(w[3]): r.range[w[1]] = (nmidi(w[2]), nmidi(w[3]))
        elif w[0] == 'far' and len(w) == 2 and w[1].isdigit(): r.far = int(w[1])
        elif w[:2] == ['only', 'parallel'] and len(w) > 2 and set(w[2:]) <= {'5', '8'}: r.par = tuple({'5': 7, '8': 0}[x] for x in w[2:])
        elif w[0] == 'leap' and len(w) > 2 and w[1] in VOICES and all(x.isdigit() for x in w[2:]): r.leap[w[1]] = (int(w[2]), tuple(map(int, w[3:])) or (6, 10, 11))
        elif w[0] == 'order' and len(w) > 2 and set(w[1:]) <= set(NAMES): r.order[w[1]] = w[2:]
        elif w[0] == 'chords' and len(w) > 1 and set(w[1:]) <= set(NAMES): r.chords = w[1:]
        else: raise Fail(f'{f}:{n}: I do not understand this')
    return r
def alone(ch, T, k, R, i=0, n=1):
    """mistakes of one chord: [(rule, text)]; T = tones fasi..laulalo"""
    o = []; c = CH[ch.rstrip('b')]; pc = [(t - k) % 12 for t in T]
    for v, t in zip(VOICES, T):
        if not R.range[v][0] <= t <= R.range[v][1]: o.append((0, f'range {v}'))
    if 'crossing' not in R.off: o += [(1, f'crossing {VOICES[a]} {VOICES[a + 1]}') for a in range(3) if T[a] < T[a + 1]]
    if 'far' not in R.off: o += [(2, f'far {VOICES[a]} {VOICES[a + 1]}') for a in range(2) if T[a] - T[a + 1] > R.far]
    bass = c[1] if ch.endswith('b') else c[0]
    if 'missing' not in R.off:
        free = {'57': 2, '1': 7 if i == n - 1 else None}.get(ch); deg = lambda p: SEMI.index(p) + 3
        o += [(3, f'missing {deg(p)}') for p in sorted(c) if p not in pc and p != free]
    if 'other' not in R.off: o += [(4, f'other {v}') for v, p in zip(VOICES, pc) if p not in c or v == 'laulalo' and p != bass]
    if 'double' not in R.off:
        for p in c:
            m = pc.count(p); third = p == c[1] and ch not in ('2', '6')
            if m > 1 and (p == 11 or p == 5 and ch == '57' or third): o.append((5, f'double {SEMI.index(p) + 3}'))
    return o
def between(a, A, b, B, k, R):
    o = []; mv = [y - x for x, y in zip(A, B)]; same_ = a == b; P = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    if 'parallel' not in R.off: o += [(6, f'parallel {VOICES[i]} {VOICES[j]}') for i, j in P if mv[i] and mv[j] and (A[i] - A[j]) % 12 == (B[i] - B[j]) % 12 in R.par and not (BUG == 'contrary' and mv[i] * mv[j] < 0)]
    if 'hidden' not in R.off and mv[0] * mv[3] > 0 and (B[0] - B[3]) % 12 in (0, 7) and abs(mv[0]) > 2 and BUG != 'nohidden': o.append((7, 'hidden fasi laulalo'))
    if 'leading' not in R.off and a in ('5', '5b', '57') and b in ('1', '1b', '6') and BUG != 'noleading': o += [(8, f'leading {VOICES[i]}') for i in range(4) if (A[i] - k) % 12 == 11 and mv[i] != 1]
    if 'seventh' not in R.off and a == '57' and b != '57': o += [(9, f'seventh {VOICES[i]}') for i in range(4) if (A[i] - k) % 12 == 5 and mv[i] != -1]
    if 'leap' not in R.off: o += [(10, f'leap {v}') for v, m in zip(VOICES, mv) if abs(m) > R.leap[v][0] or abs(m) in R.leap[v][1]]
    if 'overlap' not in R.off and BUG != 'nooverlap':
        for i in range(3):
            if B[i + 1] > A[i] or B[i] < A[i + 1]: o.append((11, f'overlap {VOICES[i]} {VOICES[i + 1]}'))
    if 'order' not in R.off and b not in R.order[a] and not same_: o.append((12, 'order'))
    return o
class Harm:
    looked = 0
    def __init__(h, R, k): h.R, h.k, h.c = R, k, {}
    def voicings(h, m, last):
        """all chords under this fasi tone"""
        if (m, last) in h.c and BUG != 'nocache': return h.c[m, last]
        o = []; R = h.R; rg = R.range; k = h.k
        for ch in R.chords:
            c = CH[ch.rstrip('b')]
            if (m - k) % 12 not in c: continue
            bass = c[1] if ch.endswith('b') else c[0]; S = {v: [t for t in range(rg[v][0], rg[v][1] + 1) if (t - k) % 12 in c] for v in VOICES[1:]}; top = 'crossing' not in R.off
            for a in S['kanokano']:
                if 'far' not in R.off and m - a > R.far or top and a > m: continue
                for t in S['tenoa']:
                    if 'far' not in R.off and a - t > R.far or top and t > a: continue
                    for b in S['laulalo']:
                        if top and b > t or 'other' not in R.off and (b - k) % 12 != bass: continue
                        Harm.looked += 1
                        if not alone(ch, (m, a, t, b), k, R, 1 if last else 0, 2): o.append((ch, (m, a, t, b)))
        h.c[m, last] = o; return o
    def find(h, M, r, bad=lambda row: False, limit=None):
        n = len(M); dead = set(); V = [h.voicings(m, i == n - 1) for i, m in enumerate(M)]; end = 'end' not in h.R.off; row = []; steps = [0]
        if not all(h.R.range['fasi'][0] <= m <= h.R.range['fasi'][1] for m in M): return None
        def go(i, prev):
            if i == n: return not bad(tuple(c for c, _ in row))
            c = V[i][:]; r.shuffle(c); c.sort(key=lambda x: sum(abs(a - b) for a, b in zip(x[1], prev[1])) // 6 if prev else 0)
            for x in c:
                if (i, x) in dead: continue
                if end and (i in (0, n - 1) and x[0] != '1' or i == n - 2 and x[0] not in ('5', '57')): continue
                if prev: steps[0] += 1
                if limit and steps[0] > limit: return None
                if prev and between(prev[0], prev[1], x[0], x[1], h.k, h.R): continue
                row.append(x); q = go(i + 1, x)
                if q or q is None: return q
                row.pop()
                if limit is None or True: dead.add((i, x))
            return False
        return row if go(0, None) else None
def w2(s, M):
    """adds three voices"""
    E = s.v['fasi']
    for i, v in enumerate(VOICES[1:], 1): s.v[v] = [[t, u, msym(x[1][i], s.key, v)] for (t, u, _), x in zip(E, M)]
    s.chords = [x[0] for x in M]; return s
def msym(m, k, v): q = m - 60 - tonic(k) - reg(v); return Sym(SEMI.index(q % 12), False, q // 12)
def parts(s, R, r):
    E = s.v.get('fasi')
    if not E or any(y is None or y.x for _, _, y in E): return None
    M = Harm(R, tonic(s.key)).find([y.midi(s.key, 'fasi') for _, _, y in E], r); return w2(s, M) if M else None
def check(s, f, R):
    if not s.chords or len(s.v) < 4: raise Fail(f'{f}: four voices and chords are needed')
    n = len(s.chords); k = tonic(s.key); T = []
    for c in s.chords:
        if c not in NAMES: raise Fail(f'{f}:{s.cl}: {c} is not a chord')
    if len({tuple((t, u) for t, u, _ in E) for E in s.v.values()}) > 1 or any(len(E) != n for E in s.v.values()): raise Fail(f'{f}:{s.cl}: {n} chords, and the voices have other tones')
    T = [tuple(s.v[v][i][2].midi(s.key, v) for v in VOICES) for i in range(n)]; o = []
    for i in range(n):
        q = [(-1, 'chord')] if s.chords[i] not in R.chords else []; q += alone(s.chords[i], T[i], k, R, i, n)
        if i: q += between(s.chords[i - 1], T[i - 1], s.chords[i], T[i], k, R)
        if 'end' not in R.off and (i == 0 and s.chords[0] != '1' or i == n - 1 and (s.chords[-1] != '1' or n > 1 and s.chords[-2] not in ('5', '57'))): q.append((13, 'end'))
        o += [f'{i + 1}: {t}' for _, t in sorted(q, key=lambda x: x[0])]
    return o
# ---------- marks
def slips(F, A):
    """F, A: [(height or None, x, length)] -> (number, set of explanations)"""
    n, m = len(F), len(A); INF = 10 ** 6; f = {}; B = {}
    def put(key, c, prev, lab):
        q = f.get(key, INF)
        if c < q: f[key] = c; B[key] = [(prev, lab)]
        elif c == q: B[key].append((prev, lab))
    def pair(i, j, d):
        """-> (cost, new d, labels)"""
        a, b = F[i], A[j]
        if (a[0] is None) != (b[0] is None): return 1, d, [(i, 'silence')]
        if a[0] is None: return 0, d, []
        e = b[0] - a[0]; L = [(i, 'x wrong')] if a[1] != b[1] else []; c = len(L)
        if BUG == 'absolute': return c + (e != 0), 0, L + ([(i, ('shift', e))] if e else [])
        if e != d and e != 0: return c + 1, e, L + [(i, ('shift', e))]
        return c, e, L
    f[0, 0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            for d in sorted({k[2] for k in list(f) if k[0] == i and k[1] == j}):
                c = f[i, j, d]; K = (i, j, d)
                if i < n: put((i + 1, j, d), c + 1, K, [(i, 'missing')])
                if j < m: put((i, j + 1, d), c + 1, K, [(i - .5, 'too many')])
                if i < n and j < m:
                    x, e, L = pair(i, j, d); same_ = F[i][2] == A[j][2]; put((i + 1, j + 1, e), c + x + (not same_), K, L + ([] if same_ else [(i, 'wrong length')]))
                    if not same_ and i + 1 < n and j + 1 < m and F[i][2] + F[i + 1][2] == A[j][2] + A[j + 1][2] and BUG != 'nopair': y, g, L2 = pair(i + 1, j + 1, e); put((i + 2, j + 2, g), c + x + y + 1, K, L + [(i, 'wrong length, with the next one')] + L2)
    best = min(v for k, v in f.items() if k[:2] == (n, m)); P = set(); st = [(k, ()) for k, v in f.items() if k[:2] == (n, m) and v == best]
    while st and len(P) < 50:
        k, L = st.pop()
        if k == (0, 0, 0): P.add(L); continue
        for prev, lab in B[k]: st.append((prev, tuple(lab) + L))
    return best, P
def mark(fs_, fa, why):
    s, a = parse(fs_), parse(fa); g = lambda s: [(None if y is None else y.h(), y is not None and y.x, u) for _, u, y in s.v['fasi']]; F, X = g(s), g(a); n, P = slips(F, X); o = [f'{max(0, len(F) - n)} of {len(F)}']
    if why:
        L = min(P, key=repr); run = None; H = [y[0] for y in F]
        for i, l in L:
            if i < 0: o.append('at the beginning: too many'); continue
            b, q = s.place(s.v['fasi'][int(i)][0]); p = f'bar {b} beat {fs(q)}: '
            if l == 'too many': o.append(p + 'too many, after this one')
            elif l[0] == 'shift': o.append(p + f'{abs(l[1])} too {"high" if l[1] > 0 else "low"}, {runlen(F, X, L, i, l[1])} tones long')
            else: o.append(p + l)
    return o, len(P)
def runlen(F, X, L, i0, e):
    """how many tones from i0 on are e away, along this explanation"""
    miss = {i for i, l in L if l == 'missing'}; many = [i for i, l in L if l == 'too many']; j = 0; n = 0; on = False; j = 0
    for i in range(len(F)):
        j += sum(1 for q in many if i - 1 <= q < i)
        if i in miss: continue
        if i >= i0:
            if F[i][0] is not None and X[j][0] is not None:
                if X[j][0] - F[i][0] == e: n += 1
                else: break
        j += 1
    return n
# ---------- a year
def year(op, R):
    d0 = datetime.date.fromisoformat(op['--from']); W = int(op['--weeks']); r = random.Random('year' + op.get('--seed', '1')); out = op['--out']; seenL, seenC = set(), set(); firsts = []
    if '--after' in op and BUG != 'noafter':
        for p, _, fs_ in os.walk(op['--after']):
            for f in fs_:
                if f.endswith('.song'): s = parse(os.path.join(p, f)); seenL.add(tuple((str(y), u) for _, u, y in s.v['fasi'])); seenC.add(tuple(s.chords))
    H = {}
    for w in range(W):
        mon = d0 + datetime.timedelta(7 * w); may = datetime.date(mon.year, 5, 1); fm = may + datetime.timedelta((6 - may.weekday()) % 7)
        if mon <= fm - datetime.timedelta(1) and mon + datetime.timedelta(6) >= fm - datetime.timedelta(7) and (fm - mon).days in range(1, 8) and BUG != 'nofaka': firsts.append([]); continue
        key = 'FGDEC'[w % 5]; lev = 1 if w < 15 else 2 if w < 35 else 3; h = H.setdefault(key, Harm(R, tonic(key))); now = []; old = [x for q in firsts[-3:] for x in q]; os.makedirs(f'{out}/{w + 1:02}', exist_ok=True)
        for i in range(4):
            while True:
                S, L = line(r, lev, 4, 4); t = tuple((str(y), u) for y, u in zip(S, L)); fr = tuple(str(y) for y in S[:4])
                if (t in seenL or fr in old + now) and BUG != 'repeats': continue
                M = h.find([y.midi(key, 'fasi') for y in S], r, bad=lambda row: row in seenC and BUG != 'repeats', limit=None if BUG == 'blind' else 1500)
                if M: break
            seenL.add(t); seenC.add(tuple(x[0] for x in M)); now.append(fr); s = lsong(S, L, key, '4/4', f'{mon + datetime.timedelta(2 * (i // 2))} {"abcd"[i]}'); open(f'{out}/{w + 1:02}/{"abcd"[i]}.song', 'w', encoding='utf-8').write(wsong(w2(s, M)))
        firsts.append(now)
    if '--stats' in op: print(f'looked at {Harm.looked} chords', file=sys.stderr)
# ---------- sheet
CAP = dict(fasi='Fasi', kanokano='Kānokano', tenoa='Tēnoa', laulalo='Laulalo')
def sheet(s, names):
    def cell(c, v): return ' '.join(x if x in '-0' else sym(x).name(s.key, v) for x in c) if names else ''.join(c)
    B = {v: [[cell(c, v) for c in b] for b in bars(s, cells(s, E))] for v, E in s.v.items()}; W = [[max(3, *(len(B[v][b][k]) for v in B)) for k in range(len(B[next(iter(B))][b]))] for b in range(s.bars)]; o = ([s.title, ''] if s.title is not None else []) + [f'3 = {s.key}, {s.time}, {s.speed}', '']; wid = [sum(w) + 3 * (len(w) - 1) + 3 + (b + 1 in s.dbl) for b, w in enumerate(W)]; i = 0; hd = 12
    while i < s.bars:
        j = i; l = hd
        while j < s.bars and (j == i or l + wid[j] - 1 <= 76): l += wid[j]; j += 1
        n = ''; p = hd
        for b in range(i, j): n = n.ljust(p) + str(b + (0 if s.first else 1)); p += wid[b]
        o.append(n)
        for v in B:
            t = f'{CAP[v]:10}| '
            for b in range(i, j):
                q = seps(s, b, len(W[b])) + ['']; t += ''.join(f'{c:{w}} {x} ' if x else f'{c:{w}} ' for c, w, x in zip(B[v][b], W[b], q)); t += ('||' if b + 1 in s.dbl else '|') + (' ' if b + 1 < j else '')
            o.append(t)
        o.append(''); i = j
    o += [f'{x}' for x in s.lea]
    if not s.lea: o.pop()
    return '\n'.join(x.rstrip() for x in o) + '\n'
def tape(s, v, f, slow=100, rng=None):
    if v not in s.v: raise Fail(f'there is no {v}')
    a, b = (s.start(rng[0] - 1), s.start(rng[1]) if rng[1] < s.bars else Fr(s.total())) if rng else (Fr(0), Fr(s.total())); y = next((y for t, u, y in s.v[v] if y is not None and t + u > a), None); sp = Fr(s.speed * slow, 100); g = [[a - 3, Fr(2), y]]
    if BUG == 'nolead': g = []
    P = [(g + [[max(t, a), min(t + u, b) - max(t, a), y] for t, u, y in E if t + u > a and t < b], x, .55) if x == v else ([[max(t, a), min(t + u, b) - max(t, a), y] for t, u, y in E if t + u > a and t < b], x, .55 / 4 if BUG != 'allloud' else .2) for x, E in s.v.items()]; k = sum(p[2] for p in P); P = [(E, x, l * min(1, .65 / k)) for E, x, l in P]; render(s, P, sp, f, False, a - 3, b)
def main(a):
    if not a or a[0] in ('help', '--help'): print('chordcoach play|tones|line|write|notes|sheet|parts|check|mark|year|tape|tapes ...'); return 0
    cmd = a[0]; op = {}; pos = []; i = 1
    while i < len(a):
        if a[i] in ('--click', '--names', '--why', '--stats'): op[a[i]] = 1
        elif a[i].startswith('--') and i + 1 < len(a): op[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    if STAGE < dict(play=1, tones=1, line=2, write=3, notes=3, sheet=4, parts=5, check=5, mark=7, year=9, tape=10, tapes=10).get(cmd, 99): raise Fail(f'I do not know {cmd}')
    def out(t):
        if '--out' in op: open(op['--out'], 'w', encoding='utf-8').write(t)
        else: sys.stdout.write(t)
    R = rules(op.get('--rules')); rnd = random.Random(cmd + op.get('--seed', '1'))
    if cmd == 'play':
        s = parse(pos[0]); c = '--click' in op
        if c and STAGE >= 6: print('the click is gone, listen to each other', file=sys.stderr)
        render(s, full(s), s.speed, op['--out'], c and (STAGE < 6 or BUG == 'click'))
    elif cmd == 'tones': sys.stdout.write(tones(parse(pos[0])))
    elif cmd == 'line':
        s = Song(); s.time = op.get('--time', '4/4'); l = int(op['--level']); S, L = line(rnd, l, s.beats(), int(op['--bars'])); out(wsong(lsong(S, L, op.get('--key', 'C'), s.time, f'Level {l}, number {op.get("--seed", "1")}')))
    elif cmd == 'write': out(wsong(parse(pos[0])))
    elif cmd == 'notes': out(wsong(untones(pos[0])))
    elif cmd == 'sheet': out(sheet(parse(pos[0]), '--names' in op))
    elif cmd == 'parts':
        s = parts(parse(pos[0]), R, rnd)
        if not s: raise Fail('no way')
        out(wsong(s))
    elif cmd == 'check': print('\n'.join(check(parse(pos[0]), pos[0], R)) or 'nothing to say')
    elif cmd == 'mark': print('\n'.join(mark(op['--for'], pos[0], '--why' in op)[0]))
    elif cmd == 'year': year(op, R)
    elif cmd == 'tape':
        g = op.get('--bars'); tape(parse(pos[0]), op['--voice'], op['--out'], int(op.get('--slow', 100)), tuple(map(int, g.split('-'))) if g else None)
    elif cmd == 'tapes':
        os.makedirs(op['--out'], exist_ok=True)
        for f in sorted(os.listdir(pos[0])):
            if f.endswith('.song'):
                s = parse(os.path.join(pos[0], f))
                for v in s.v: tape(s, v, f'{op["--out"]}/{f[:-5]}-{v}.wav')
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(e, file=sys.stderr); sys.exit(1)
