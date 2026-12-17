"""Independent reference model for adlamforge: pen drawings as a distance field, outlines by contour following with fitted quadratics,
a TrueType writer with GSUB/GPOS, joining, sheets. Python standard library only."""
import os, re, math, struct
BUG = os.environ.get('REF_BUG', ''); AS_OF = int(os.environ.get('REF_S', '10') or 10)
UPEM, ASC, DESC = 1000, 800, -200


class PenError(Exception):
    def __init__(s, path, line, msg): super().__init__(f'{path}:{line}: {msg}'); s.line = line; s.path = path


NUM = r'-?\d+(?:\.\d+)?'
def nums(path, n, t, count=None, whole=False):
    v = []
    for w in t:
        if not re.fullmatch(NUM, w): raise PenError(path, n, f'{w} is no number')
        v.append(float(w))
        if abs(v[-1]) > 4000: raise PenError(path, n, f'{w} lies outside of -4000 to 4000')
    if count and len(v) != count: raise PenError(path, n, f'{count} numbers are needed here')
    return v
def points(path, n, t):
    p = []
    for w in t:
        if w.count(',') != 1: raise PenError(path, n, f'{w} is no point')
        p.append(tuple(nums(path, n, w.split(','), 2)))
    if not p: raise PenError(path, n, 'no points')
    return p


class Pen:
    """one drawing file: strokes (forms, pen, flattened points), joints, anchors"""
    def __init__(s, path, font):
        s.path = path; s.name = os.path.basename(path)[:-4]; s.char = None; s.advance = None; s.strokes = []; s.joint = {}; s.top = s.bottom = s.anchor = None; s.mark = None; s.pair = None; s.uses = []; s.lines = []
        try: t = open(path, 'rb').read().decode('utf-8-sig')
        except UnicodeDecodeError as e: raise PenError(path, open(path, 'rb').read()[:e.start].count(b'\n') + 1, 'no text')
        pen = font['pen']; seen = set()
        for n, l in enumerate(t.replace('\r', '').split('\n'), 1):
            l = l.split('#')[0].strip()
            if not l: continue
            forms = None; m = re.match(r'in\s+([a-z ]+?)\s*:\s*(.*)', l)
            if m:
                forms = set(m[1].split()); l = m[2]
                if forms - {'isol', 'init', 'medi', 'fina'}: raise PenError(path, n, f'{" ".join(sorted(forms))}: no such form')
                if not re.match(r'(stroke|curve|use)\b', l): raise PenError(path, n, 'only stroke, curve and use can stand after in')
            w = l.split(); k = w[0]
            if k in ('char', 'advance', 'mark', 'pair', 'top', 'bottom', 'anchor'):
                if k in seen: raise PenError(path, n, f'{k} is said twice')
                seen.add(k)
            if k == 'char' or k == 'mark':
                if len(w) != (2 if k == 'char' else 3) or not re.fullmatch(r'[0-9A-Fa-f]{4,6}', w[1]) or not 0x20 < int(w[1], 16) < 0x110000 or 0xd800 <= int(w[1], 16) < 0xe000: raise PenError(path, n, 'a character in hexadecimal is needed')
                s.char = int(w[1], 16)
                if k == 'mark':
                    if w[2] not in ('above', 'below'): raise PenError(path, n, 'mark CHARACTER above or below')
                    s.mark = w[2]
            elif k == 'advance':
                v = nums(path, n, w[1:], 1)
                if v[0] < 0 or v[0] != int(v[0]): raise PenError(path, n, 'the advance is a whole number, 0 or more')
                s.advance = int(v[0])
            elif k == 'pen':
                pen = nums(path, n, w[1:], 1)[0]
                if not 2 <= pen <= 400: raise PenError(path, n, 'a pen is between 2 and 400 thick')
            elif k == 'stroke': s.strokes.append((forms, pen, points(path, n, w[1:]), n))
            elif k == 'curve':
                p = points(path, n, w[1:])
                if len(p) < 3 or len(p) % 2 == 0: raise PenError(path, n, 'a curve has 3, 5, 7 ... points')
                q = [p[0]]
                for i in range(0, len(p) - 2, 2):
                    a, b, c = p[i:i + 3]; e = math.hypot(a[0] - 2 * b[0] + c[0], a[1] - 2 * b[1] + c[1]) / 4; N = max(1, math.ceil(math.sqrt(e / .05)))
                    q += [tuple((1 - t) ** 2 * a[j] + 2 * t * (1 - t) * b[j] + t * t * c[j] for j in (0, 1)) for t in (x / N for x in range(1, N + 1))]
                s.strokes.append((forms, pen, q, n))
            elif k == 'use':
                m = re.fullmatch(rf'use (\S+)(?: at ({NUM}),({NUM}))?', ' '.join(w))
                if not m: raise PenError(path, n, 'use NAME at X,Y')
                dx, dy = nums(path, n, [m[2] or '0', m[3] or '0']); P = font['part'](m[1], path, n); s.uses += [m[1]] + P.uses
                for f, r, p, _ in P.strokes: s.strokes.append((forms if f is None else f if forms is None else f & forms, r if BUG != 'partpen' else pen, [(x + dx, y + dy) for x, y in p], n))
            elif k == 'joint':
                if len(w) != 3 or w[1] not in ('left', 'right'): raise PenError(path, n, 'joint left X,Y or joint right X,Y')
                if w[1] in s.joint: raise PenError(path, n, f'joint {w[1]} is said twice')
                s.joint[w[1]] = points(path, n, w[2:])[0]
            elif k in ('top', 'bottom', 'anchor'): s.__dict__[k] = points(path, n, w[1:])[0]
            elif k == 'pair':
                if len(w) != 3: raise PenError(path, n, 'pair FIRST SECOND')
                s.pair = (w[1], w[2])
            else: raise PenError(path, n, f'{k} is nothing I know')
        s.last = t.count('\n') + (not t.endswith('\n')) or 1; s.pen = pen
        if BUG != 'nostyle': pass
    def segs(s, form, font):
        o = []; k = font.get('thick', 1)
        for f, r, p, _ in s.strokes:
            if f is None or form in f: o += [(a, b, r * k / 2) for a, b in (zip(p, p[1:]) if len(p) > 1 else [(p[0], p[0])])]
        L, R = s.joint.get('left'), s.joint.get('right'); y = font['line']; r = font['pen'] * (k if BUG != 'thin' else 1) / 2
        if form in ('init', 'medi') and L: o.append((L, (0.0, y), r))
        if form in ('fina', 'medi') and R: o.append((R, (float(s.advance), y), r))
        return o


def load_font(folder, style=None):
    """font.txt: family, pen, line; returns (font, {name: Pen}, errors)"""
    f = {'family': 'Untitled', 'pen': 70.0, 'line': 35.0, 'thick': 1, 'style': 'Regular'}; p = os.path.join(folder, 'font.txt')
    for n, l in enumerate(open(p, encoding='utf-8-sig').read().splitlines(), 1) if os.path.exists(p) else []:
        w = l.split('#')[0].split()
        if not w: continue
        if w[0] == 'family': f['family'] = ' '.join(w[1:])
        elif w[0] in ('pen', 'line'): f[w[0]] = nums(p, n, w[1:], 1)[0]
        else: raise PenError(p, n, f'{w[0]} is nothing I know')
    if style:
        for n, l in enumerate(open(style, encoding='utf-8-sig').read().splitlines(), 1):
            w = l.split('#')[0].split()
            if w and w[0] == 'style': f['style'] = ' '.join(w[1:])
            elif w and w[0] == 'weight': f['weight'] = int(w[1])
            elif w and w[0] == 'thick': f['thick'] = nums(style, n, w[1:], 1)[0]
            elif w: raise PenError(style, n, f'{w[0]} is nothing I know')
    files = {}; parts = {}
    for d, ds, fs in os.walk(folder):
        ds.sort()
        for x in sorted(fs):
            if x.endswith('.pen'): (parts if os.path.basename(d) == 'parts' else files).setdefault(x[:-4], []).append(os.path.join(d, x))
    busy = []; done = {}
    def part(name, path, n):
        if name in busy: raise PenError(path, n, f'{name} uses itself')
        if name not in parts: raise PenError(path, n, f'no part {name}')
        if name not in done:
            busy.append(name)
            try: done[name] = Pen(parts[name][0], f)
            except PenError as e: raise PenError(path, n, f'part {name}: {e}')
            finally: busy.pop()
        return done[name]
    f['part'] = part; G = {}; err = []; chars = {}
    for nm in sorted(files):
        for path in files[nm]:
            try:
                g = Pen(path, f)
                if not g.strokes: raise PenError(path, g.last, 'nothing is drawn')
                if g.char is None and not g.pair: raise PenError(path, g.last, 'no char')
                if g.advance is None and not g.mark: raise PenError(path, g.last, 'no advance')
                if g.mark and not g.anchor: raise PenError(path, g.last, 'a mark needs an anchor')
                if g.char in chars and g.char: raise PenError(path, 1, f'{g.char:X} is drawn in {chars[g.char]} already')
                if nm in G: raise PenError(path, 1, f'there are two {nm}')
                if g.mark: g.advance = 0
                chars[g.char] = nm; G[nm] = g
            except PenError as e: err.append(e)
    for nm, g in list(G.items()):
        if g.pair and (g.pair[0] not in G or g.pair[1] not in G): err.append(PenError(g.path, g.last, 'a letter of the pair is not there')); del G[nm]
    return f, G, err


def raw(x, y, L):
    b = 1e9; hyp = math.hypot
    for ax, ay, dx, dy, q, r in L:
        px, py = x - ax, y - ay
        if q:
            t = (px * dx + py * dy) / q; t = 0 if t < 0 else 1 if t > 1 else t; px -= t * dx; py -= t * dy
        d = hyp(px, py) - r
        if d < b: b = d
    return b


def field(segs):
    """signed distance to the drawn ink; a lookup by squares of 16 keeps the list short"""
    A = [(a[0], a[1], b[0] - a[0], b[1] - a[1], (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2, r) for a, b, r in segs]; big = {}; small = {}
    def pick(x, y, h, L): d = [raw(x + h / 2, y + h / 2, (q,)) for q in L]; m = min(d) + h * 1.4143 + .01; return [q for q, e in zip(L, d) if e <= m]
    def f(x, y, _=None):
        k = (int(x // 16), int(y // 16)); L = small.get(k)
        if L is None:
            K = (k[0] // 8, k[1] // 8); B = big.get(K)
            if B is None: B = big[K] = pick(K[0] * 128, K[1] * 128, 128, A)
            L = small[k] = pick(k[0] * 16, k[1] * 16, 16, B)
        return raw(x, y, L)
    return f


def outline(segs, fit=.45):
    """closed contours of {f <= 0}, ink on the right hand side (clockwise outside); list of [(x, y, on)] in whole units"""
    if not segs: return []
    f = field(segs); R = max(r for _, _, r in segs); x0 = math.floor(min(min(a[0], b[0]) for a, b, _ in segs) - R) - 3; y0 = math.floor(min(min(a[1], b[1]) for a, b, _ in segs) - R) - 3
    x1 = max(max(a[0], b[0]) for a, b, _ in segs) + R + 3; y1 = max(max(a[1], b[1]) for a, b, _ in segs) + R + 3; cells = []; val = {}
    def split(x, y, h, L):
        if abs(f(x + h / 2, y + h / 2)) > h * .7072 + .05: return
        if h == 1: cells.append((x, y, None)); return
        k = h // 4
        for i in range(4):
            for j in range(4): split(x + i * k, y + j * k, k, None)
    for X in range(int(x0), int(x1) + 1, 64):
        for Y in range(int(y0), int(y1) + 1, 64): split(X, Y, 64, segs)
    ox, oy = .0137, .0071        # grid a little off the whole numbers, so that nodes are never exactly on an edge
    def v(i, j, L):
        if (i, j) not in val: val[i, j] = f(i + ox, j + oy, L)
        return val[i, j]
    nxt = {}; pos = {}
    for x, y, L in cells:
        c = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]; s = [v(i, j, L) <= 0 for i, j in c]
        if all(s) or not any(s): continue
        cross = []
        for k in range(4):
            a, b = c[k], c[(k + 1) % 4]
            if s[k] != s[(k + 1) % 4]:
                e = (min(a, b), max(a, b))
                if e not in pos:
                    (p, q) = (a, b) if s[k] else (b, a); lo, hi = 0.0, 1.0
                    for _ in range(12):
                        m = (lo + hi) / 2; lo, hi = (m, hi) if f(p[0] + m * (q[0] - p[0]) + ox, p[1] + m * (q[1] - p[1]) + oy, L) <= 0 else (lo, m)
                    pos[e] = (p[0] + lo * (q[0] - p[0]) + ox, p[1] + lo * (q[1] - p[1]) + oy)
                cross.append((s[k], e))
        # ink on the right of the walk: leave the cell where the corner goes from white to ink (counter-clockwise round the cell)
        if len(cross) == 2: ins, outs = [e for a, e in cross if not a], [e for a, e in cross if a]; nxt[ins[0]] = outs[0] if False else outs[0]
        else:
            mid = f(x + .5 + ox, y + .5 + oy, L) <= 0; E = [e for _, e in cross]; A = [a for a, _ in cross]
            for k in range(4):
                if not A[k]: nxt[E[k]] = E[(k + (1 if not mid else 3)) % 4]
    rings = []; left = set(nxt)
    while left:
        e = min(left); poly = []
        while e in left: left.discard(e); poly.append(pos[e]); e = nxt[e]
        rings.append(poly)
    return [c for c in (fitring(r, f, fit) for r in rings) if c]


def area(p): return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


def cross2(p, u, q, v):
    d = u[0] * v[1] - u[1] * v[0]
    if abs(d) < 1e-9: return None
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d; return (p[0] + t * u[0], p[1] + t * u[1]), t


def fitring(r, f, lim):
    n = len(r)
    if n < 6: return None
    T = []
    for x, y in r:      # walking direction: the gradient of f points out of the ink, ink on the right
        gx, gy = f(x + .02, y) - f(x - .02, y), f(x, y + .02) - f(x, y - .02); h = math.hypot(gx, gy) or 1; T.append((-gy / h, gx / h) if True else None)
    d = sum((r[(i + 1) % n][0] - r[i][0]) * T[i][0] + (r[(i + 1) % n][1] - r[i][1]) * T[i][1] for i in range(n))
    if d < 0: T = [(-a, -b) for a, b in T]
    ang = lambda a, b: math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])
    pts = []       # (x, y, direction in, direction out)
    for i in range(n):
        a, b = T[i], T[(i + 1) % n]; pts.append((r[i][0], r[i][1], a, a))
        if abs(ang(a, b)) > .2:
            c = cross2(r[i], a, r[(i + 1) % n], b)
            if c and math.hypot(c[0][0] - r[i][0], c[0][1] - r[i][1]) < 4: pts[-1] = (c[0][0], c[0][1], a, b)
    k = next((i for i, q in enumerate(pts) if q[2] is not q[3]), 0); pts = pts[k:] + pts[:k] + [pts[k]]; m = len(pts) - 1
    R = lambda q: (round(q[0]), round(q[1])); out = []; i = 0; LIM = .95
    def tryfit(i, j):
        A, B = R(pts[i]), R(pts[j]); u, v = pts[i][3], pts[j][2]
        if A == B: return None
        turn = ang(u, v)
        if abs(turn) > 1.7: return None
        Q = sorted({i, j, *range(i, j, max(1, (j - i) // 24))})
        if sum(abs(ang(pts[q][3], pts[r][2])) for q, r in zip(Q, Q[1:])) > 1.9: return None
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        if all(abs(f(A[0] + (B[0] - A[0]) * t / 12, A[1] + (B[1] - A[1]) * t / 12)) <= LIM for t in range(1, 12)) and (L < 40 or all(abs(f(A[0] + (B[0] - A[0]) * t / 80, A[1] + (B[1] - A[1]) * t / 80)) <= LIM for t in range(1, 80))): return [None]
        c = cross2(pts[i], u, pts[j], v)
        if not c or c[1] <= 0: return None
        C = R(c[0])
        for t in (x / 24 for x in range(1, 24)):
            if abs(f((1 - t) ** 2 * A[0] + 2 * t * (1 - t) * C[0] + t * t * B[0], (1 - t) ** 2 * A[1] + 2 * t * (1 - t) * C[1] + t * t * B[1])) > LIM: return None
        return [C]
    while i < m:
        end = next((q for q in range(i + 1, m) if pts[q][2] is not pts[q][3]), m); best = None; step = end - i
        lo, hi = 1, end - i
        while step >= 1:          # doubling down: longest piece that fits
            t = tryfit(i, i + step)
            if t: best = (i + step, t); break
            step = min(step - 1, int(step * .8))
        if not best: best = (i + 1, [None])
        j, c = best; a = R(pts[i])
        if R(pts[j]) != a or j >= m:
            if not out or out[-1][:2] != a or not out[-1][2]: out.append((a[0], a[1], 1))
            if c[0]: out.append((c[0][0], c[0][1], 0))
        i = j
    while len(out) > 1 and out[-1] == out[0]: out.pop()
    if BUG == 'wind': return out[::-1] if len(out) > 2 else None
    return out if len(out) > 2 else None


def flat(c, n=8):
    """contour of on/off points as a polygon"""
    q = []; N = len(c); e = []
    for i in range(N):
        a, b = c[i], c[(i + 1) % N]; e.append(a)
        if not a[2] and not b[2]: e.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1))
    k = next(i for i, x in enumerate(e) if x[2]); e = e[k:] + e[:k]; N = len(e); i = 0
    while i < N:
        a, b = e[i], e[(i + 1) % N]
        if b[2]: q.append(a[:2]); i += 1
        else:
            d = e[(i + 2) % N]; q += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * d[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * d[1]) for t in (x / n for x in range(n))]; i += 2
    return q


def svgpath(C, dx=0, dy=0, k=1.0):
    g = lambda x, y: f'{round(dx + x * k, 3):g} {round(dy - y * k, 3):g}'; o = []
    for c in C:
        i = 1; o.append('M' + g(*c[0][:2]))
        while i < len(c):
            if c[i][2]: o.append('L' + g(*c[i][:2])); i += 1
            else: d = c[(i + 1) % len(c)]; o.append('Q' + g(*c[i][:2]) + ' ' + g(*d[:2])); i += 2
        o.append('Z')
    return ' '.join(o)


MEMO = os.environ.get('REF_MEMO')
def outlined(segs):
    if BUG == 'overlap':
        return [c for q in segs for c in outline([q])]
    if not MEMO: return outline(segs)
    import hashlib, json; p = os.path.join(MEMO, hashlib.sha256(repr((BUG in ('wind', 'overlap') and BUG, segs)).encode()).hexdigest()[:24])
    if not os.path.exists(p): os.makedirs(MEMO, exist_ok=True); t = p + str(os.getpid()); json.dump(outline(segs), open(t, 'w')); os.replace(t, p)
    return [[tuple(q) for q in c] for c in json.load(open(p))]


def strokes_only(segs):
    """session 1 way: every stroke for itself would do; the reference is stricter from the start"""
    return outlined(segs)


# ---- the font file
FORMS = ('isol', 'init', 'medi', 'fina')
def be(f, *a): return struct.pack('>' + f, *a)


def glyphdata(C):
    if not C: return b'', (0, 0, 0, 0), 0
    P = [q for c in C for q in c]; xs, ys = [q[0] for q in P], [q[1] for q in P]; bb = (min(xs), min(ys), max(xs), max(ys)); e = []; n = -1
    for c in C: n += len(c); e.append(n)
    d = be('hhhhh', len(C), *bb) + b''.join(be('H', x) for x in e) + be('H', 0); fl = b''; X = b''; Y = b''; px = py = 0
    for x, y, on in P: fl += bytes([on]); X += be('h', x - px); Y += be('h', y - py); px, py = x, y
    d += fl + X + Y; return d + b'\0' * (-len(d) % 4), bb, len(P)


def coverage(g): g = sorted(g); return be('HH', 1, len(g)) + b''.join(be('H', x) for x in g)


def tables(script, feats, lookups):
    """GSUB/GPOS: feats [(tag, [lookup])], lookups [(type, subtable)]"""
    F = sorted(range(len(feats)), key=lambda i: feats[i][0]); ls = be('HHH', 0, 0xffff, len(F)) + b''.join(be('H', i) for i in range(len(F))); sc = be('HH', 4, 0) + ls
    S = b''; tags = (b'DFLT', script); o = 2 + 6 * len(tags); S = be('H', len(tags)) + b''.join(t + be('H', o) for t in tags) + sc
    fl = be('H', len(F)); o = 2 + 6 * len(F); body = b''
    for i in F: fl += feats[i][0].encode() + be('H', o + len(body)); body += be('HH', 0, len(feats[i][1])) + b''.join(be('H', x) for x in feats[i][1])
    fl += body; ll = be('H', len(lookups)); o = 2 + 2 * len(lookups); body = b''
    for t, sub in lookups: ll += be('H', o + len(body)); body += be('HHHH', t, 0, 1, 8) + sub
    ll += body; return be('IHHH', 0x10000, 10, 10 + len(S), 10 + len(S) + len(fl)) + S + fl + ll


def cmap(m):
    b = sorted((c, g) for c, g in m.items() if c < 0xffff); seg = []
    for c, g in b:
        if seg and c == seg[-1][1] + 1 and g - c == seg[-1][2]: seg[-1][1] = c
        else: seg.append([c, c, g - c])
    seg.append([0xffff, 0xffff, 1]); n = len(seg); k = 2 ** int(math.log2(n)); f4 = be('HHHH', n * 2, k * 2, int(math.log2(k)), (n - k) * 2) + b''.join(be('H', s[1]) for s in seg) + be('H', 0) + b''.join(be('H', s[0]) for s in seg) + b''.join(be('H', s[2] & 0xffff) for s in seg) + be('H', 0) * n
    f4 = be('HHH', 4, len(f4) + 6, 0) + f4; seg = []
    for c, g in sorted(m.items()):
        if seg and c == seg[-1][1] + 1 and g == seg[-1][2] + c - seg[-1][0]: seg[-1][1] = c
        else: seg.append([c, c, g])
    f12 = be('HHIII', 12, 0, 16 + 12 * len(seg), 0, len(seg)) + b''.join(be('III', *s) for s in seg)
    return be('HH', 0, 2) + be('HHI', 3, 1, 20) + be('HHI', 3, 10, 20 + len(f4)) + f4 + f12


def keymap(G):
    """Latin keys of the first year: `keys.txt` in the folder"""
    return {}


class Font:
    def __init__(s, font, G, keys=None, cache=None, full=True):
        s.f = font; s.G = G; s.order = [('.notdef', 'isol'), ('space', 'isol')]; s.out = {}; s.adv = {0: 500, 1: 300}; s.pairs = {}; s.char = {0x20: 1}; s.forms = {}; s.done = []
        box = [(60, 0, 1), (60, 700, 1), (440, 700, 1), (440, 0, 1)]; s.con = {0: [box, [(110, 50, 1), (390, 50, 1), (390, 650, 1), (110, 650, 1)]], 1: []}
        joined = AS_OF >= 3 and full
        for nm in sorted(G, key=lambda n: (G[n].char or 1 << 30, n)):
            g = G[nm]
            if g.pair: continue
            base = None
            for fm in FORMS if joined and not g.mark else ('isol',):
                q = g.segs(fm, font)
                if base is not None and repr(q) == repr(base): continue
                s.add(nm, fm, q, g.advance, cache); base = q if base is None else base
            s.char[g.char] = s.forms[nm]['isol']
        for nm in sorted(G):
            g = G[nm]
            if not g.pair or AS_OF < 10: continue
            base = None
            for fm in FORMS:
                q = g.segs(fm, font)
                if base is not None and repr(q) == repr(base): continue
                s.add(nm, fm, q, g.advance, cache); base = q if base is None else base
        if keys:
            for k, nm in keys.items():
                if nm in s.forms: s.char[ord(k)] = s.forms[nm]['isol']
    def add(s, nm, fm, segs, adv, cache):
        i = len(s.order); s.order.append((nm, fm)); s.forms.setdefault(nm, {})[fm] = i; s.adv[i] = adv
        if cache: cache.now = (nm, fm, open(s.G[nm].path, 'rb').read())
        c = cache.get(segs) if cache else None
        if c is None: c = outlined(segs); s.done.append(nm); cache and cache.put(segs, c)
        s.con[i] = c
    def form(s, nm, fm): return s.forms[nm].get(fm, s.forms[nm]['isol'])
    def bytes(s):
        n = len(s.order); glyf = b''; loca = [0]; bbs = []; pts = cons = 0; hm = b''; adv = []; lsbs = []
        for i in range(n):
            d, bb, k = glyphdata(s.con[i]); glyf += d; loca.append(len(glyf)); bbs.append(bb if d else None); pts = max(pts, k); cons = max(cons, len(s.con[i])); hm += be('Hh', s.adv[i], bb[0]); lsbs.append(bb[0])
        B = [b for b in bbs if b]; bb = (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)); fam, sty = s.f['family'], s.f['style']; w = s.f.get('weight', 400)
        rsb = min(s.adv[i] - bbs[i][2] for i in range(n) if bbs[i]); asc, desc = max(ASC, bb[3]), min(DESC, bb[1])
        T = {}; T['head'] = be('IIIIHHqqhhhhHHhhh', 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, UPEM, 3849984000, 3849984000, *bb, 1 if w >= 600 else 0, 8, 2, 1, 0)
        T['hhea'] = be('IhhhHhhhhhhhhhhhH', 0x10000, asc, desc, 0, max(s.adv.values()), min(lsbs), rsb, max(bbs[i][2] for i in range(n) if bbs[i]), 1, 0, 0, 0, 0, 0, 0, 0, n)
        T['maxp'] = be('IHHHHHHHHHHHHHH', 0x10000, n, pts, cons, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0); T['hmtx'] = hm; T['glyf'] = glyf or b'\0' * 4; T['loca'] = b''.join(be('I', x) for x in loca); T['cmap'] = cmap(s.char)
        cs = sorted(s.char); T['OS/2'] = be('HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHIIhhHHH', 4, 500, w, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, bytes(10), 0, 1 << 25, 0, 0, b'FRGE', 0x20 if w == 700 else 0x40, min(cs[0], 0xffff), min(cs[-1], 0xffff), ASC, DESC, 100, asc, -desc, 1, 0, 500, 700, 0, 32, 2)
        ps = re.sub(r'[^A-Za-z0-9]', '', fam) + '-' + re.sub(r'[^A-Za-z0-9]', '', sty); N = {1: fam, 2: sty, 3: ps + ';1.0', 4: f'{fam} {sty}', 5: 'Version 1.000', 6: ps}; st = b''; rec = b''
        if sty not in ('Regular', 'Bold'): N[1], N[2], N[16], N[17] = f'{fam} {sty}', 'Regular', fam, sty
        for k in sorted(N): v = N[k].encode('utf-16-be'); rec += be('HHHHHH', 3, 1, 0x409, k, len(v), len(st)); st += v
        T['name'] = be('HHH', 0, len(N), 6 + len(rec)) + rec + st; T['post'] = be('IIhhIIIII', 0x30000, 0, -100, 50, 0, 0, 0, 0, 0)
        lk = []; ft = []
        for fm in FORMS[1:]:
            m = sorted((v['isol'], v[fm]) for nm, v in s.forms.items() if fm in v and not s.G[nm].pair)
            if BUG == 'swapped': m = sorted((v['isol'], v[{'init': 'fina', 'fina': 'init', 'medi': 'medi'}[fm]]) for nm, v in s.forms.items() if len(v) == 4 and not s.G[nm].pair)
            if m: cov = coverage([a for a, _ in m]); sub = be('HHH', 2, 6 + 2 * len(m), len(m)) + b''.join(be('H', b) for _, b in m) + cov; ft.append((fm, [len(lk)])); lk.append((1, sub))
        L = {}
        for nm, v in s.forms.items():
            g = s.G[nm]
            if g.pair:
                for fm, (a, b) in dict(isol=('init', 'fina'), init=('init', 'medi'), medi=('medi', 'medi'), fina=('medi', 'fina')).items(): L.setdefault(s.form(g.pair[0], a), {})[s.form(g.pair[1], b)] = s.form(nm, fm)
        if L:
            ks = sorted(L); sets = b''; off = []; o = 6 + 2 * len(ks)
            for k in ks:
                q = sorted(L[k].items()); t = be('H', len(q)) + b''.join(be('H', 2 + 2 * len(q) + 6 * i) for i in range(len(q))) + b''.join(be('HHH', b2, 2, a2) for a2, b2 in [(x[0], x[1]) for x in q]); off.append(o + len(sets)); sets += t
            ft.append(('rlig', [len(lk)])); lk.append((4, be('HHH', 1, o + len(sets), len(ks)) + b''.join(be('H', x) for x in off) + sets + coverage(ks)))
        if lk: T['GSUB'] = tables(b'adlm', ft, lk)
        mk = [(s.forms[nm]['isol'], g) for nm, g in s.G.items() if g.mark]
        if mk and AS_OF >= 3:
            mk.sort(key=lambda x: x[0]); bs = sorted((i, s.G[nm]) for nm, v in s.forms.items() for i in v.values() if not s.G[nm].mark and (s.G[nm].top or s.G[nm].bottom)); mc = coverage([i for i, _ in mk]); bc = coverage([i for i, _ in bs])
            an = lambda p: be('Hhh', 1, round(p[0]), round(p[1])); ma = be('H', len(mk)); o = 2 + 4 * len(mk); a = b''
            for _, g in mk: ma += be('HH', g.mark == 'below', o + len(a)); a += an(g.anchor)
            ma += a; ba = be('H', len(bs)); o = 2 + 4 * len(bs); a = b''
            for _, g in bs:
                for p in (g.top, g.bottom):
                    if p: ba += be('H', o + len(a)); a += an(p)
                    else: ba += be('H', 0)
            ba += a; sub = be('HHHHHH', 1, 12, 12 + len(mc), 2, 12 + len(mc) + len(bc), 12 + len(mc) + len(bc) + len(ma)) + mc + bc + ma + ba; T['GPOS'] = tables(b'adlm', [('mark', [0])], [(4, sub)])
            mi = {i for i, _ in mk}; T['GDEF'] = be('IHHHH', 0x10000, 12, 0, 0, 0) + be('HHH', 1, 0, n) + b''.join(be('H', 3 if i in mi else 1) for i in range(n))
        tg = sorted(T); k = 2 ** int(math.log2(len(tg))); h = be('IHHHH', 0x10000, len(tg), k * 16, int(math.log2(k)), (len(tg) - k) * 16); o = 12 + 16 * len(tg); body = b''
        ck = lambda d: sum(struct.unpack(f'>{(len(d) + 3) // 4}I', d + b'\0' * (-len(d) % 4))) & 0xffffffff
        for t in tg: h += t.encode().ljust(4) + be('III', ck(T[t]), o + len(body), len(T[t])); body += T[t] + b'\0' * (-len(T[t]) % 4)
        all_ = bytearray(h + body); i = next(struct.unpack('>I', h[12 + 16 * j + 8:12 + 16 * j + 12])[0] for j, t in enumerate(tg) if t == 'head'); all_[i + 8:i + 12] = be('I', (0xB1B0AFBA - ck(bytes(all_))) & 0xffffffff); return bytes(all_)
    def shape(s, text):
        """[(glyph, x, y)] with x of the glyph's origin, the line beginning at 0 and running to the left; and its length"""
        by = {g.char: nm for nm, g in s.G.items() if g.char}; T = []
        for ch in text: nm = by.get(ord(ch)); T.append([nm, ch])
        base = [i for i, (nm, _) in enumerate(T) if not (nm and s.G[nm].mark)]; J = lambda i: T[i][0] is not None and 0x1e900 <= ord(T[i][1]) <= 0x1e943; fm = {}
        for k, i in enumerate(base): r = k > 0 and J(i) and J(base[k - 1]); l = k + 1 < len(base) and J(i) and J(base[k + 1]); fm[i] = FORMS[(2 if r else 1) if l else (3 if r else 0)]
        pairs = {g.pair: nm for nm, g in s.G.items() if g.pair} if AS_OF >= 10 else {}; x = 0; o = []; k = 0; last = None
        while k < len(T):
            nm, ch = T[k]
            if nm and s.G[nm].mark:
                g = s.G[nm]; p = (last[0].top if g.mark == 'above' else last[0].bottom) if last else None
                if p: o.append((s.forms[nm]['isol'], last[1] + p[0] - g.anchor[0], p[1] - g.anchor[1]))
                else: o.append((s.forms[nm]['isol'], x, 0))
                k += 1; continue
            if k + 1 < len(T) and (nm, T[k + 1][0]) in pairs and k in fm and k + 1 in fm and fm[k] in ('init', 'medi'):
                q = pairs[nm, T[k + 1][0]]; f = {('init', 'fina'): 'isol', ('init', 'medi'): 'init', ('medi', 'medi'): 'medi', ('medi', 'fina'): 'fina'}[fm[k], fm[k + 1]]; i = s.form(q, f); x -= s.adv[i]; o.append((i, x, 0)); last = (s.G[q], x); k += 2; continue
            i = s.form(nm, fm[k]) if nm else (1 if ch == ' ' else 0); x -= s.adv[i]; o.append((i, x, 0)); last = (s.G[nm], x) if nm else None; k += 1
        return o, -x
