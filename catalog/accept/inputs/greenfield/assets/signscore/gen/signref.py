"""Reference model of signscore: python3 signref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, math, json, hashlib, unicodedata
from fractions import Fraction as Fr
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
ROOT = os.environ.get('SIGN_ROOT') or '.'
class Err(Exception):
    def __init__(s, l, c, m): s.l, s.c, s.m = l, c, m
class Fail(Exception):
    def __init__(s, m, rc=1): s.m, s.rc = m, rc
def table(n): return [l.split('#')[0].split() for l in open(f'{ROOT}/data/{n}.txt', encoding='utf-8') if l.split('#')[0].strip()]
HANDS = {}; BODY = {}
V = {'a': (0, 1, 0), 'b': (0, -1, 0), 'd': (1, 0, 0), 'i': (-1, 0, 0), 'f': (0, 0, 1), 'c': (0, 0, -1)}; OPP = {'a': 'b', 'b': 'a', 'd': 'i', 'i': 'd', 'f': 'c', 'c': 'f'}
def dirv(d): return tuple(sum(V[c][k] for c in d) for k in range(3))
def flip(d): return d.translate(str.maketrans('di', 'id'))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def add(a, b, k=1): return tuple(x + k * y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a): n = norm(a); return tuple(x / n for x in a)
NAME = re.compile(r'[A-ZÑÁÉÍÓÚÜ0-9-]+')
class Post: # place: ('mano', off) or ('abs', xyz, name)
    def __init__(p, hand, f, pa, place, off, pos=None): p.hand, p.f, p.p, p.place, p.off, p.pos = hand, f, pa, place, off, pos
class Hand:
    def __init__(h): h.first = None; h.steps = []; h.mirror = None; h.mano = None; h.written = True
class Sign:
    def __init__(s, name, line): s.name, s.line = name, line; s.H = {}; s.C = []; s.mir = {}
class File:
    def __init__(f, path):
        f.path = path; f.signs = []; f.errs = []; f.edits = []; f.stars = []; f.v2 = False; f.raw = open(path, encoding='utf-8', newline='').read(); lines = f.raw.split('\n'); cur = None; skip = False
        for n, l in enumerate(lines, 1):
            t = l.split('#')[0].rstrip()
            if not t.strip(): continue
            if n == 1 and t == 'notacion 2' and STAGE >= 9: f.v2 = True; continue
            try:
                if not t[0].isspace():
                    skip = False; m = NAME.fullmatch(t); cur = None
                    if not m: k = NAME.match(t); skip = True; raise Err(n, (k.end() if k else 0) + 1, 'a name has capital letters, digits and hyphens')
                    if any(s.name == t for s in f.signs): skip = True; raise Err(n, 1, f'{t} is there twice')
                    cur = Sign(t, n); f.signs.append(cur); cur.bad = None; cur.rows = []; continue
                if skip: continue
                if cur is None: raise Err(n, len(t) - len(t.lstrip()) + 1, 'no sign begins here')
                if cur.bad: continue
                if re.fullmatch(r'  \* [1-5]', t) and 4 <= STAGE and n == cur.line + 1: f.stars.append(n); continue
                f.line(cur, t, n)
            except Err as e:
                if cur is None: f.errs.append(e); skip = True
                else: cur.bad = e
        for s in f.signs:
            if not s.bad:
                try: f.finish(s)
                except Err as e: s.bad = e
            if s.bad: f.errs.append(s.bad)
        f.good = [s for s in f.signs if not s.bad]; f.errs.sort(key=lambda e: (e.l, e.c)); f.by = {s.name: s for s in f.good}
    def line(f, s, t, n):
        i = len(t) - len(t.lstrip()); who = t[i]; W = {'D': 'D'} if STAGE < 3 else {'F': 'D', 'S': 'I', 'C': 'C'} if f.v2 else {'D': 'D', 'I': 'I', 'C': 'C'}
        if who not in W or i + 1 < len(t) and not t[i + 1].isspace(): raise Err(n, i + 1, 'a line begins with ' + ', '.join(W))
        k = W[who]
        if k in s.H or k == 'C' and s.C: raise Err(n, i + 1, f'{who} is there twice')
        if who in 'DI' and not f.v2: f.edits.append((n, i, 1, 'F' if who == 'D' else 'S'))
        toks = [(m.start(), m[0]) for m in re.finditer(r'\S+', t) if m.start() > i]
        if not toks: raise Err(n, len(t) + 1, 'nothing is written here')
        if k == 'C': s.C = [f.face(s, x, n, a) for a, x in toks]; return
        h = Hand(); s.H[k] = h; h.line = n; a, x = toks[0]
        if x[0] == '=' and x[1:2].isalpha():
            if STAGE < 3: raise Err(n, a + 1, 'a posture comes first')
            m = re.fullmatch(r'=([A-Z])(?:\+(\d+))?', x); o = 'I' if k == 'D' else 'D'
            if not m or W.get(m[1]) != o or len(toks) > 1 or m[2] and not 1 <= int(m[2]) <= 5000: raise Err(n, a + 1 if m or len(toks) == 1 else toks[1][0] + 1, 'a mirror is =D, =I or =D+200, and nothing else')
            h.mirror = int(m[2] or 0); h.mcol = a + 1; h.written = False
            if not f.v2: f.edits.append((n, a + 1, 1, 'F' if m[1] == 'D' else 'S'))
            return
        h.first = f.post(None, x, n, a, k, h); cur = h.first; q = 1; grp = None; gq = 0
        while q < len(toks):
            a, x = toks[q]; q += 1
            if x == '(' and STAGE >= 3:
                if grp is not None: raise Err(n, a + 1, 'no brackets in brackets')
                grp = []; ga = a; continue
            if x[0] == ')' and STAGE >= 3:
                m = re.fullmatch(r'\)\*(\d+)', x)
                if grp is None or not m or not 2 <= int(m[1]) <= 20 or not grp: raise Err(n, a + 1, 'a group is ( ... )*2 to 20')
                # what is left out is taken from the posture before, also in the second round
                for r in range(int(m[1])):
                    for st in grp:
                        if st[0] == 'hold': h.steps.append(st)
                        else:
                            cur = f.fill(cur, st[2]); h.steps.append(('go', st[1], cur, st[3]))
                grp = None; continue
            m = re.fullmatch(r'=(\d+)', x)
            if m:
                if not 1 <= int(m[1]) <= 5000: raise Err(n, a + 1, '1 to 5000 ms')
                (h.steps if grp is None else grp).append(('hold', int(m[1]))); continue
            m = re.fullmatch(r'>(\d+)(?:\^([a-z]+)(\d+))?', x)
            if not m or m[2] and STAGE < 3: raise Err(n, a + 1, 'a step is >300 or =300')
            if not 1 <= int(m[1]) <= 5000: raise Err(n, a + 1, '1 to 5000 ms')
            arc = None
            if m[2]:
                d = f.dir(m[2], n, a + m.start(2), k)
                if not 1 <= int(m[3]) <= 30: raise Err(n, a + m.start(3) + 1, 'a bow has 1 to 30 cm')
                arc = (d, int(m[3]))
            if q >= len(toks): raise Err(n, a + 1, 'where to?')
            b, y = toks[q]; q += 1; part = f.post(grp[-1][2] if False else cur, y, n, b, k, h, True)
            if grp is None: cur = f.fill(cur, part); f.right(cur, n, part, b); h.steps.append(('go', int(m[1]), cur, arc))
            else:
                last = cur
                for st in grp:
                    if st[0] == 'go': last = f.fill(last, st[2])
                f.right(f.fill(last, part), n, part, b); grp.append(('go', int(m[1]), part, arc))
        if grp is not None: raise Err(n, ga + 1, 'this bracket is never closed')
    def right(f, p, n, part, b):
        if dot(dirv(p.f), dirv(p.p)): raise Err(n, (part.pcol or part.fcol or b) + 1, f'palm {p.p} and fingers {p.f} are not at a right angle')
    def fill(f, old, p): return Post(p.hand or old.hand, p.f or old.f, p.p or old.p, *((p.place, p.off) if p.place else (old.place, old.off)))
    def dir(f, d, n, c, k, look=False):
        ok = 'abdifc' if not f.v2 or look else 'aboefc'
        if not d or not set(d) <= set(ok) or len(d) > 3: raise Err(n, c + 1, f'{d or "nothing"} is no direction')
        if f.v2 and not look: d = d.translate(str.maketrans('oe', 'di' if k == 'D' else 'id'))
        if len(set(d)) < len(d) or any(OPP[x] in d for x in d): raise Err(n, c + 1, f'{d} is no direction')
        if not f.v2 and not look:
            for j, x in enumerate(d):
                if x in 'di': f.edits.append((n, c + j, 1, 'o' if (x == 'd') == (k == 'D') else 'e'))
        return d
    def post(f, _, x, n, a, k, h, part=False):
        m = re.fullmatch(r'([^/@]*)(?:/([^/@]*)(?:/([^/@]*))?)?(?:@(.*))?', x)
        if not m: raise Err(n, a + 1, 'a posture is hand/fingers/palm@place')
        hand, fi, pa, pl = m[1], m[2], m[3], m[4]
        if not part and not (hand and fi and pa and pl): raise Err(n, a + 1, 'the first posture has everything: hand/fingers/palm@place')
        if hand and hand not in HANDS: raise Err(n, a + 1, f'there is no hand {hand}')
        P = Post(hand, None, None, None, None); P.fcol = P.pcol = None
        if fi: P.f = f.dir(fi, n, a + m.start(2), k); P.fcol = a + m.start(2)
        if pa: P.p = f.dir(pa, n, a + m.start(3), k); P.pcol = a + m.start(3)
        if pl is not None:
            c = a + m.start(4); w = re.match(r'[a-z]*', pl)[0]; rest = pl[len(w):]
            if w not in BODY and not (w == 'mano' and STAGE >= 3): raise Err(n, c + 1, f'there is no place {w}')
            z = re.fullmatch(r'(?:\((-?\d+),(-?\d+),(-?\d+)\))?', rest)
            if not z: raise Err(n, c + len(w) + 1, 'a distance is (right,up,forward) in whole cm')
            off = tuple(int(g or 0) for g in z.groups())
            if f.v2: off = (off[0] if k == 'D' else -off[0], *off[1:])
            elif k == 'I' and off[0]: f.edits.append((n, c + len(w) + 1, len(z[1]), str(-off[0])))
            if w == 'mano':
                P.place = 'mano'; P.off = off; h.mano = h.mano or c + 1
            else: x0, y0, z0, st = BODY[w]; P.place = w; P.off = ((-x0 if st and k == 'I' else x0) + off[0], y0 + off[1], z0 + off[2])
        if not part: f.right(P, n, P, a)
        return P
    def face(f, s, x, n, a):
        m = re.fullmatch(r'([a-z]+):([a-z+-]+)(?:\[(\d+)-(\d*)\])?', x)
        if not m or m[3] is None: raise Err(n, a + 1, 'a face is what:how[from-to]')
        OK = {'ceja': '+ -', 'ojos': '+ -', 'boca': 'a o m s', 'cabeza': 'si no + -'}
        if m[1] == 'mirada': f.dir(m[2], n, a + m.start(2), 'D', True)
        elif m[1] not in OK: raise Err(n, a + 1, f'a face has no {m[1]}')
        elif m[2] not in OK[m[1]].split(): raise Err(n, a + m.start(2) + 1, f'{m[1]} cannot be {m[2]}')
        return (m[1], m[2], int(m[3]), int(m[4]) if m[4] else None, n, a + 1, a + m.start(4) + 1)
    def finish(f, s):
        if not s.H: raise Err(s.line, 1, 'a sign needs a hand')
        ms = [k for k in s.H if s.H[k].mirror is not None]; ma = [k for k in s.H if s.H[k].mano]
        if len(ms) == 2: h = max(s.H.values(), key=lambda h: h.line); raise Err(h.line, h.mcol, 'both hands are mirrors')
        if ms:
            o = 'I' if ms[0] == 'D' else 'D'
            if o not in s.H: raise Err(s.H[ms[0]].line, s.H[ms[0]].mcol, 'there is no other hand')
            if s.H[o].mano:
                h, c = max(((s.H[o], s.H[o].mano), (s.H[ms[0]], s.H[ms[0]].mcol)), key=lambda x: x[0].line); raise Err(h.line, c, 'each hand waits for the other')
        if ma and len(s.H) < 2: raise Err(s.H[ma[0]].line, s.H[ma[0]].mano, 'there is no other hand')
        if len(ma) == 2: h = max(s.H.values(), key=lambda h: h.line); raise Err(h.line, h.mano, 'each hand waits for the other')
        f.resolve(s); seen = []
        for ch, v, a, b, n, c, c2 in s.C:
            if b is not None and (b <= a or b > s.ms): raise Err(n, c2, 'it ends before it begins' if b <= a else f'the sign has only {s.ms} ms')
            if b is None and a >= s.ms: raise Err(n, c, f'the sign has only {s.ms} ms')
            b = s.ms if b is None else b
            if any(q == ch and a < z and y < b for q, y, z in seen): raise Err(n, c, f'{ch} twice at the same time')
            seen.append((ch, a, b))
    def resolve(f, s):
        """-> s.K[hand] = [(t, kind, Post with pos, arc, ms)]  key moments; s.ms"""
        s.K = {}; todo = sorted(s.H, key=lambda k: (s.H[k].mirror is not None, s.H[k].mano is not None))
        for k in todo:
            h = s.H[k]
            if h.mirror is not None:
                o = s.K['I' if k == 'D' else 'D']; g = lambda p: Post(p.hand, flip(p.f), flip(p.p), p.place, None, (-p.pos[0], p.pos[1], p.pos[2])); L = [(0, 'go', g(o[0][2]), None, 0)]
                if h.mirror: L.append((h.mirror, 'hold', L[0][2], None, h.mirror))
                s.K[k] = L + [(t + h.mirror, kd, g(p), (flip(a[0]), a[1]) if a else None, ms) for t, kd, p, a, ms in o[1:]]; continue
            t = 0; other = s.K.get('I' if k == 'D' else 'D')
            def put(p, t): return Post(p.hand, p.f, p.p, p.place, p.off, tuple(map(Fr, p.off)) if p.place != 'mano' else add(at(other, t if BUG != 'manolate' else 10 ** 9)[0], p.off))
            p = put(h.first, 0); L = [(0, 'go', p, None, 0)]
            for st in h.steps:
                t += st[1]
                if st[0] == 'go': p = put(st[2], t); L.append((t, 'go', p, st[3], st[1]))
                else: L.append((t, 'hold', p, None, st[1]))
            s.K[k] = L
        s.ms = max(L[-1][0] for L in s.K.values())
def at(L, t):
    """the palm and the posture at time t, straight and even"""
    cur = L[0]
    for x in L:
        if x[0] <= t: cur = x
        else:
            if x[1] == 'go': u = Fr(t - cur[0]) / (x[0] - cur[0]); return tuple(a + (b - a) * u for a, b in zip(cur[2].pos, x[2].pos)), cur[2]
            break
    return cur[2].pos, cur[2]
def zurda(s):
    if getattr(s, 'z', 0): return s
    s.z = 1; s.K = {('I' if k == 'D' else 'D'): [(t, kd, Post(p.hand, flip(p.f), flip(p.p), p.place, p.off, (-p.pos[0], p.pos[1], p.pos[2])), (flip(a[0]), a[1]) if a else None, ms) for t, kd, p, a, ms in L] for k, L in s.K.items()}
    s.C = [(c[0], flip(c[1]) if c[0] == 'mirada' else c[1], *c[2:]) for c in s.C]; return s
def num(x):
    x = Fr(x)
    if x.denominator == 1: return str(int(x))
    v = int(abs(x) * 10 + Fr(1, 2)); t = f'{v // 10}.{v % 10}' if v % 10 else str(v // 10); return '-' + t if x < 0 and v else t
CH = ['ceja', 'ojos', 'boca', 'cabeza', 'mirada']
def rows(s, t0=0):
    R = []
    for i, k in enumerate('DI'):
        for j, (t, kd, p, a, ms) in enumerate(s.K.get(k, [])): R.append(((t, i, j, 0), [str(t0 + t), k, p.hand, p.f, p.p, ','.join(map(num, p.pos))] + ([f'^{a[0]}{a[1]}'] if a else [])))
    for c in s.C:
        e = s.ms if c[3] is None else c[3]; R += [((c[2], 2, 1, CH.index(c[0])), [str(t0 + c[2]), 'C', f'{c[0]}:{c[1]}', 'on']), ((e, 2, 0, CH.index(c[0])), [str(t0 + e), 'C', f'{c[0]}:{c[1]}', 'off'])]
    return [r for _, r in sorted(R, key=lambda x: x[0])]
# ---- the body
UP, FO, HA = 28.0, 26.0, 8.0
def rest(k): return Post('5', 'b', 'c', 'vi', None, (12 if k == 'D' else -12, -25, 15))
def elbow(S, W, phi=0.0):
    d = add(W, S, -1); n = norm(d); e = unit(d); x = (UP * UP - FO * FO + n * n) / (2 * n); r = math.sqrt(max(0, UP * UP - x * x)); dn = add((0, -1, 0), e, e[1])
    dn = unit(dn) if norm(dn) > 1e-9 else (0, 0, -1); sd = cross(e, dn); c = add(S, e, x); return add(c, add(tuple(math.cos(phi) * q for q in dn), sd, math.sin(phi)), r)
def frame(s, t, k):
    L = s.K.get(k)
    if not L: p = rest(k); return p.pos, p
    return at(L, t)
def figure(s, t, out):
    ln = []; ci = [(0, 32, 10)]; ln += [((0, 20), (0, -28)), ((-18, 14), (18, 14))]
    for k, name in (('D', 'right'), ('I', 'left')):
        pos, p = frame(s, t, k); pos = tuple(map(float, pos)); F, P = unit(dirv(p.f)), unit(dirv(p.p)); S = (18.0 if k == 'D' else -18.0, 14.0, 0.0); W = add(pos, F, -HA); d = norm(add(W, S, -1))
        if not 12 <= d <= 54: raise Fail(f'{s.name} at {t}: the {name} arm cannot reach')
        E = elbow(S, W) if BUG != 'elbowup' else elbow(S, W, math.pi); ln += [(S, E), (E, W), (W, pos)]; Q = cross(F, P) if k == 'D' or BUG == 'thumb' else cross(P, F); n = HANDS[p.hand]
        for o, b in zip((2.4, .8, -.8, -2.4), n[1:]): a = add(add(pos, F, 3), Q, o); ln.append((a, add(add(a, F, 6 * (9 - b) / 9), P, 4 * b / 9)))
        a = add(pos, Q, 3); ln.append((a, add(add(a, Q, 5 * (9 - n[0]) / 9), P, n[0] / 3)))
    if STAGE >= 3:
        st = {c[0]: c[1] for c in s.C if c[2] <= t and (t < c[3] if c[3] is not None else True)}; b = st.get('ceja')
        for q in (1, -1): ln.append(((q * 2, {'+': 38, '-': 33.5}.get(b, 36)), (q * 6, {'+': 38, '-': 35}.get(b, 36))))
        for q in (4, -4): ln.append(((q - 1, 33), (q + 1, 33))) if st.get('ojos') == '-' else ci.append((q, 33, 1.6 if st.get('ojos') == '+' else 1))
        m = st.get('boca')
        if m in ('a', 'o'): ci.append((0, 27, 3 if m == 'a' else 1.5))
        else: w = {'m': 1.5, 's': 4.5}.get(m, 3); ln.append(((-w, 27), (w, 27)))
    X = lambda p: f'{150 - 3 * p[0]:.1f}'; Y = lambda p: f'{150 - 3 * p[1]:.1f}'
    o = '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="260" viewBox="0 0 300 260">\n<g stroke="black" stroke-width="2" fill="none" stroke-linecap="round">\n' + ''.join(f'<circle cx="{X(c)}" cy="{Y(c)}" r="{c[2] * 3:.1f}"/>\n' for c in ci) + ''.join(f'<line x1="{X(a)}" y1="{Y(a)}" x2="{X(b)}" y2="{Y(b)}"/>\n' for a, b in ln) + '</g>\n</svg>\n'
    open(out, 'w').write(o)
# ---- looks like
def vec(s):
    v = []; R = lambda x: int(abs(Fr(x)) + Fr(1, 2)) * (1 if x > 0 else -1)
    for k in 'DI':
        L = s.K.get(k); a, b = (L[0][2], L[-1][2]) if L else (rest(k), rest(k))
        for p in (a, b): v += [2 * x for x in HANDS[p.hand]] + [6 * x for x in (*dirv(p.f), *dirv(p.p))] + [R(x) for x in p.pos]
        v.append(40 if L else 0)
    return tuple(v + [s.ms // 50])
class Count: n = 0
def dist(a, b): Count.n += 1; return sum(abs(x - y) for x, y in zip(a, b))
def near(path, name, k, other, stats):
    f = load(path); g = load(other) if other else f
    if name not in g.by: raise Fail(f'there is no sign {name}', 2)
    q = vec(g.by[name]); cand = [s.name for s in f.good if other or s.name != name]; Vs = None; ix = None
    if STAGE >= 5 and os.path.exists(path + '.idx'):
        ix = json.load(open(path + '.idx'))
        if ix['sum'] != hashlib.sha256(f.raw.encode()).hexdigest(): ix = None; print('index is old', file=sys.stderr)
    vv = {s.name: vec(s) for s in f.good}
    if ix:
        T = ix['t']; dq = T[name] if not other else [dist(q, vv[p]) for p in ix['p']]; lb = sorted((max(abs(x - y) for x, y in zip(dq, T[n])), n) for n in cand); best = []
        for b, n in lb:
            if len(best) >= k and b > best[k - 1][0]: break
            best.append((dist(q, vv[n]), n)); best.sort(); del best[k:]
    else: best = sorted((dist(q, vv[n]), n) for n in cand)[:k]
    if stats and STAGE >= 5: print(f'compared {Count.n} of {len(f.good)}', file=sys.stderr)
    for d, n in best: print(f'{d}\t{n}')
def index(path):
    f = load(path); vv = {s.name: vec(s) for s in f.good}; names = list(vv); P = [names[0]]; T = {n: [] for n in names}; far = {n: 10 ** 9 for n in names}
    while len(P) <= min(48, len(names) - 1):
        for n in names: d = dist(vv[P[-1]], vv[n]); T[n].append(d); far[n] = min(far[n], d)
        P.append(max(names, key=lambda n: far[n]))
    json.dump({'sum': hashlib.sha256(f.raw.encode()).hexdigest(), 'p': P[:-1], 't': T}, open(path + '.idx', 'w')); print(f'index: {len(names)} signs')
def level(s):
    h = s.H; R = [len(L) for L in s.K.values()]; return 1 + (len(h) == 2 and all(x.mirror is None for x in h.values())) + bool(s.C) + (max(R) > 3) + any(len({x[2].hand for x in L}) > 1 for L in s.K.values())
# ---- motion
def ang(a, b): return math.degrees(math.acos(max(-1, min(1, dot(a, b) / norm(a) / norm(b)))))
PH = [math.radians(5 * i) for i in range(72)]
def slerp(a, b, u, side):
    w = math.acos(max(-1, min(1, dot(a, b))))
    if w < 1e-6: return a
    if w > math.pi - 1e-3: m = unit(side); return slerp(a, m, 2 * u, side) if u < .5 else slerp(m, b, 2 * u - 1, side)
    return unit(add(tuple(math.sin((1 - u) * w) / math.sin(w) * x for x in a), b, math.sin(u * w) / math.sin(w)))
def motion(signs, out):
    keys = {'D': [], 'I': []}; t0 = 0
    for i, s in enumerate(signs):
        if i: t0 += 300
        for k in 'DI':
            L = s.K.get(k) or [(0, 'go', rest(k), None, 0)]
            for t, kd, p, a, ms in L: keys[k].append((t0 + t, kd if t or not i else 'go', tuple(map(float, p.pos)), unit(dirv(p.f)), unit(dirv(p.p)), a, s.name, t))
        t0 += s.ms
    N = -(-t0 // 20) + 1; rowsD = {}
    for k in 'DI':
        S = (18.0 if k == 'D' else -18.0, 14.0, 0.0); K = keys[k]; fr = []; j = 0
        for x in K:
            W = add(x[2], x[3], -HA); n = norm(add(W, S, -1)); ok = 14.3 <= n <= 53.99 and any(ang(add(W, elbow(S, W, p), -1), x[3]) <= 84 for p in PH)
            if not ok: raise Fail(f"{x[6]} at {x[7]}: the {'right' if k == 'D' else 'left'} arm cannot do this")
        for i in range(N):
            t = i * 20
            while j + 1 < len(K) and K[j + 1][0] <= t: j += 1
            a = K[j]
            if j + 1 == len(K) or K[j + 1][1] == 'hold': fr.append((add(a[2], a[3], -HA), a[3], j)); continue
            b = K[j + 1]; u = (t - a[0]) / (b[0] - a[0]); s = u if BUG == 'linear' else u ** 3 * (10 - 15 * u + 6 * u * u); W0, W1 = (add(add(x[2], x[3], -HA), S, -1) for x in (a, b)); mid = add(W0, W1); F = slerp(a[3], b[3], s, add(mid, a[3], -dot(mid, a[3])) if dot(a[3], b[3]) < -.9 else a[4]); d = add(W1, W0, -1); dd = dot(d, d)
            q = max(0, min(1, -dot(W0, d) / dd)) if dd else 0; B = b[5]; bow = (lambda z: tuple(z * B[1] * c for c in unit(dirv(B[0]))))(math.sin(math.pi * u) ** 2) if B else (0, 0, 0)
            if norm(add(W0, d, q)) >= 17 or BUG == 'through': W = add(W0, d, s)
            else: r = norm(W0) * (1 - s) + norm(W1) * s; W = tuple(r * c for c in slerp(unit(W0), unit(W1), s, (0, 0, 1)))
            W = add(W, bow); n = norm(W); W = tuple(c * max(15, min(53.5, n)) / n for c in W) if B else W; fr.append((add(W, S), F, j if u == 0 else -1))
        # the elbow: the cheapest way round the circle
        cost = []; back = []
        for i, (W, F, h) in enumerate(fr):
            c = []
            for m, p in enumerate(PH): g = ang(add(W, elbow(S, W, p), -1), F); c.append((1e6 if g > 84 else 3 * max(0, g - 60)) + .4 * min(m, 72 - m) ** 1.5)
            if i == 0: cost = c; back.append(None); continue
            still = h >= 0 and fr[i - 1][2] == h and norm(add(W, fr[i - 1][0], -1)) < 1e-9; nb = [0] if still else [0, 1, -1, 2, -2]; nc = []; bk = []
            for m in range(72): z = min(nb, key=lambda z: cost[(m + z) % 72] + 8 * z * z); bk.append((m + z) % 72); nc.append(cost[bk[-1]] + 8 * z * z + c[m])
            cost = nc; back.append(bk)
        m = min(range(72), key=lambda m: cost[m]); ph = []
        for i in range(N - 1, -1, -1): ph.append(m); m = back[i][m] if i else m
        ph.reverse()
        if BUG == 'noelbow': ph = [0] * N
        rowsD[k] = [f'{i * 20}\t{k}\t' + '\t'.join(f'{v:.3f}' for v in (*elbow(S, W, PH[ph[i]]), *W, *add(W, F, HA), *F)) for i, (W, F, h) in enumerate(fr)]
    open(out, 'w').write(''.join(a + '\n' + b + '\n' for a, b in zip(rowsD['D'], rowsD['I'])))
# ---- pairs, phrase, upgrade
def pairs(f):
    G = []
    for s in f.good: R = rows(s); H = [r for r in R if r[1] != 'C']; G.append((s.name, tuple((r[0], r[1]) + ((r[6],) if len(r) > 6 else ()) for r in H), tuple(r[2] for r in H), tuple(dirv(r[3]) for r in H), tuple(dirv(r[4]) for r in H), [x[2].pos for k in 'DI' for x in s.K.get(k, [])], tuple(tuple(r) for r in R if r[1] == 'C')))
    G.sort(); out = []
    for i, a in enumerate(G):
        for b in G[i + 1:]:
            if a[1] != b[1]: continue
            d = [n for n, j in (('mano', 2), ('dedos', 3), ('palma', 4)) if a[j] != b[j]] + (['lugar'] if any(abs(x - y) > 2 for p, q in zip(a[5], b[5]) for x, y in zip(p, q)) else []) + (['cara'] if a[6] != b[6] else [])
            if len(d) < 2: out.append('\t'.join((a[0], b[0], d[0] if d else 'igual')))
    return sorted(out)
ALLD = [x + y + z for x in ('', 'a', 'b') for y in ('', 'd', 'i') for z in ('', 'f', 'c') if x + y + z]
def phrase(f, path):
    LO = {'1': (-25, 0, 35), '2': (25, 0, 35), '3': (0, 10, 45), '4': (0, -15, 30)}; who = {}; errs = []; out = []; t0 = 0
    import copy
    for n, l in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        first = True
        for m in re.finditer(r'\S+', l.split('#')[0]):
            x, c = m[0], m.start() + 1; z = re.fullmatch(r'([^:(]+?)(?::([1-4])|\(([1-4]),([1-4])\))?', x); s = None
            if x in LO:
                if x not in who: errs.append((n, c, f'nobody is at {x}')); continue
                s = Sign('', 0); h = Hand(); h.first = Post('1', 'f', 'b', 'es', LO[x]); h.steps = [('hold', 300)]; s.H['D'] = h
            else:
                if not z or z[1] not in f.by: errs.append((n, c, f'no sign {z[1] if z else x}')); continue
                bad = [(m.start() + z.start(g) + 1, z[g]) for g in (3, 4) if z[g] and z[g] not in who]
                if bad: errs += [(n, q, f'nobody is at {w}') for q, w in bad]; continue
                s = copy.deepcopy(f.by[z[1]])
                if z[2]:
                    who[z[2]] = 1; dx = Fr(6, 10) * LO[z[2]][0]
                    for h in s.H.values():
                        for p in {id(p): p for p in [h.first] + [q[2] for q in h.steps if q[0] == 'go'] if p}.values():
                            if p.place == 'es': p.off = (p.off[0] + dx, *p.off[1:])
                if z[3]:
                    h = s.H.get('D'); go = [i for i, q in enumerate(h.steps) if q[0] == 'go'] if h and h.mirror is None else []
                    if not go: errs.append((n, c, f'{z[1]} goes nowhere')); continue
                    A, B = LO[z[3]], LO[z[4]]; v = add(B, A, -1); L = [h.first] + [h.steps[i][2] for i in go]
                    if any(v): d = max(ALLD, key=lambda d: (round(dot(unit(dirv(d)), v), 9), -len(d)))
                    for i, p in enumerate(L):
                        q = copy.copy(p)
                        if any(v): q.f = d; q.p = next(w for w in (p.p, 'b', 'i', 'ai', 'ad') if not dot(dirv(w), dirv(d)))
                        if i in (0, len(L) - 1): q.place = 'es'; q.off = A if i == 0 else B
                        if i == 0: h.first = q
                        else: g = h.steps[go[i - 1]]; h.steps[go[i - 1]] = (*g[:2], q, *g[3:])
            if errs: continue
            if t0 or out: t0 += 600 if first else 300
            first = False; f.resolve(s); out += rows(s, t0); t0 += s.ms
    return errs, out
def upgrade(f, out):
    L = f.raw.split('\n'); by = {}
    for n, c, k, t in set(f.edits): by.setdefault(n, []).append((c, k, t))
    for n, es in by.items():
        l = L[n - 1]
        for c, k, t in sorted(es, reverse=True): l = l[:c] + t + l[c + k:]
        L[n - 1] = l
    open(out, 'w', encoding='utf-8', newline='').write('notacion 2\n' + '\n'.join(L))
def load(p):
    if not os.path.exists(p): raise Fail(f'cannot read {p}', 2)
    return File(p)
def main(a):
    need = {'figure': 2, 'near': 4, 'level': 4, 'index': 5, 'clean': 6, 'motion': 7, 'pairs': 8, 'upgrade': 9, 'phrase': 10}
    if not a or a[0] in ('-h', '--help'): print('signscore read|figure|near|index|clean|motion|pairs|upgrade|phrase'); return 0
    for r in table('hands'): HANDS[r[0]] = tuple(map(int, r[1:]))
    for r in table('body'): BODY[r[0]] = (*map(int, r[1:4]), len(r) > 4)
    cmd, a = a[0], a[1:]; op = {}; pos = []
    while a:
        x = a.pop(0)
        if x in ('--stats', '--write', '--zurda'): op[x] = 1
        elif x.startswith('--'): op[x] = a.pop(0)
        else: pos.append(x)
    if cmd not in ('read', *need) or STAGE < need.get(cmd, 0) or cmd == 'level' and STAGE >= 6 and BUG != 'stars' or '--zurda' in op and STAGE < 9: raise Fail(f'{cmd}: ' + ('stars are gone, see docs/NO-STARS.md' if cmd == 'level' else 'I do not know that'), 2)
    f = load(pos[0]) if cmd not in ('near',) else None
    def get(n):
        bad = [s.bad for s in f.signs if s.name == n and s.bad]
        if bad: raise Fail(f'{pos[0]}:{bad[0].l}:{bad[0].c}: {bad[0].m}')
        if n not in f.by: raise Fail(f'there is no sign {n}', 2)
        return zurda(f.by[n]) if '--zurda' in op else f.by[n]
    def mist(es): [print(f'{pos[0]}:{e.l}:{e.c}: {e.m}', file=sys.stderr) for e in es]; return 1 if es else 0
    if cmd == 'read':
        if len(pos) > 1: print('\n'.join('\t'.join(r) for r in rows(get(pos[1])))); return 0
        for s in f.good: print(s.name); print('\n'.join('\t'.join(r) for r in rows(get(s.name))))
        return mist(f.errs)
    if cmd == 'figure': figure(get(pos[1]), int(op.get('--at', 0)), op['--out']); return 0
    if cmd == 'near': near(pos[0], pos[1], int(op.get('--count', 10)), op.get('--like'), '--stats' in op); return 0
    if cmd == 'index': index(pos[0]); return 0
    if cmd == 'level':
        for s in f.good: print(f'{s.name}\t{level(s)}')
        if '--write' in op:
            L = f.raw.split('\n'); st = set(f.stars); by = {s.line: s for s in f.good}; o = []
            for n, l in enumerate(L, 1):
                if n in st and n - 1 in by: continue
                o.append(l)
                if n in by: o.append(f'  * {level(by[n])}')
            open(pos[0], 'w', encoding='utf-8', newline='').write('\n'.join(o))
        return mist(f.errs)
    if cmd == 'clean': st = set(f.stars); open(op['--out'], 'w', encoding='utf-8', newline='').write('\n'.join(l for n, l in enumerate(f.raw.split('\n'), 1) if n not in st)); print(f'stars gone: {len(st)}'); return 0
    if cmd == 'motion': motion([get(n) for n in pos[1:]], op['--out']); return 0
    if cmd == 'pairs': p = pairs(f); print('\n'.join(p)) if p else None; return mist(f.errs)
    if cmd == 'upgrade':
        if f.errs: return mist(f.errs)
        if f.v2: open(op['--out'], 'w', encoding='utf-8', newline='').write(f.raw); print('already 2'); return 0
        upgrade(f, op['--out']); print(f'{len(f.signs)} signs'); return 0
    if cmd == 'phrase':
        es, out = phrase(f, pos[1])
        for l, c, m in sorted(es): print(f'{pos[1]}:{l}:{c}: {m}', file=sys.stderr)
        if not es: print('\n'.join('\t'.join(r) for r in out))
        return 1 if es else 0
if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print('signscore: ' + e.m, file=sys.stderr); sys.exit(e.rc)
