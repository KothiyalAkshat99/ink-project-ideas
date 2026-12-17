"""Independent reference model for plotfern: sketch language, strokes, planning, exact hidden lines, HP-GL, parts, studio."""
import os, re, math, random, zlib
from fractions import Fraction as F
BUG = os.environ.get('REF_BUG', ''); AS_OF = int(os.environ.get('REF_S', '10') or 10)


class FernError(Exception): pass


TOK = re.compile(r'[ \t\r]*(?:#[^\n]*)?(?:(\n)|(\d+\.?\d*|\.\d+)|([A-Za-z_]\w*)|(<=|>=|==|!=|[-+*/%(),{}=<>])|("[^"\n]*"))')


def tokens(path, text):
    out, i, ln = [], 0, 1
    while i < len(text):
        m = TOK.match(text, i)
        if not m or m.end() == i:
            if not text[i:].strip(): break
            j = i
            while text[j] in ' \t': j += 1
            raise FernError(f'{path}:{ln}: cannot read {text[j:j+10]!r}')
        i = m.end()
        if m[1]: ln += 1; out.append(('nl', '\n', ln - 1))
        elif m[2]: out.append(('num', float(m[2]), ln))
        elif m[3]: out.append(('id', m[3], ln))
        elif m[4]: out.append(('op', m[4], ln))
        elif m[5]: out.append(('str', m[5][1:-1], ln))
    out.append(('end', '', ln)); return out


class Parser:
    """-> nested statement lists; expressions as tuples"""
    def __init__(s, path, text): s.p, s.t, s.i = path, tokens(path, text), 0
    def err(s, msg, ln=None): raise FernError(f'{s.p}:{ln or s.t[s.i][2]}: {msg}')
    def pk(s): return s.t[s.i]
    def nx(s): s.i += 1; return s.t[s.i - 1]
    def nl(s):
        while s.pk()[0] == 'nl': s.i += 1
    def op(s, x):
        if s.pk()[:2] != ('op', x): s.err(f'{x} expected')
        s.i += 1
    def is_(s, x): return s.pk()[:2] == ('op', x)
    def block(s):
        s.op('{'); ln = s.pk()[2]; out = []
        while True:
            s.nl()
            if s.is_('}'): s.i += 1; return out
            if s.pk()[0] == 'end': s.err('a { is never closed', ln)
            out.append(s.stmt())
    def prog(s):
        out = []; s.nl()
        while s.pk()[0] != 'end': out.append(s.stmt()); s.nl()
        return out
    def args(s):
        a = [s.ex()]
        while s.is_(','): s.i += 1; s.nl(); a.append(s.ex())
        return a
    def stmt(s):
        k, w, ln = s.nx()
        if k != 'id': s.err(f'a line cannot begin with {w}', ln)
        if w == 'let': n = s.nx()[1]; s.op('='); r = ('let', ln, n, s.ex())
        elif w == 'repeat':
            e = s.ex(); n = None
            if s.pk()[:2] == ('id', 'as'): s.i += 1; n = s.nx()[1]
            r = ('repeat', ln, e, n, s.block())
        elif w in ('at', 'turn', 'size'): a = s.args(); r = (w, ln, a, s.block())
        elif w == 'shape':
            n = s.nx()[1]; s.op('('); ps = []
            while not s.is_(')'):
                ps.append(s.nx()[1])
                if s.is_(','): s.i += 1
            s.op(')'); r = ('shape', ln, n, ps, s.block())
        elif w == 'if':
            c = s.ex(); a = s.block(); b = []
            if s.pk()[:2] == ('id', 'else'): s.i += 1; b = s.block()
            r = ('if', ln, c, a, b)
        elif w == 'part':
            n = s.nx()[1]; pen = None
            if s.pk()[:2] == ('id', 'pen'): s.i += 1; pen = s.ex()
            r = ('part', ln, n, pen, s.block())
        elif s.is_('('):
            s.i += 1; a = [] if s.is_(')') else s.args(); s.op(')'); r = ('call', ln, w, a)
        elif w in ('paper', 'line', 'path', 'close', 'ring', 'circle', 'pen', 'seed', 'fit', 'solid'): r = (w, ln, s.args())
        else: s.err(f'{w}: no such thing', ln)
        if s.pk()[0] not in ('nl', 'end') and not s.is_('}'): s.err(f'{s.pk()[1]} cannot stand here')
        return r
    def ex(s):
        a = s.add()
        if s.pk()[0] == 'op' and s.pk()[1] in ('<', '>', '<=', '>=', '==', '!='): o = s.nx()[1]; return ('bin', o, a, s.add())
        return a
    def add(s):
        a = s.mul()
        while s.pk()[0] == 'op' and s.pk()[1] in '+-': o = s.nx()[1]; a = ('bin', o, a, s.mul())
        return a
    def mul(s):
        a = s.un()
        while s.pk()[0] == 'op' and s.pk()[1] in '*/%': o = s.nx()[1]; a = ('bin', o, a, s.un())
        return a
    def un(s):
        if s.is_('-'): s.i += 1; return ('neg', s.un())
        k, v, ln = s.nx()
        if k == 'num': return ('num', v)
        if k == 'id':
            if s.is_('('):
                s.i += 1; a = [] if s.is_(')') else s.args(); s.op(')'); return ('fn', v, a, ln)
            return ('var', v, ln)
        if (k, v) == ('op', '('): a = s.ex(); s.op(')'); return a
        s.err(f'a number goes here, not {v if k != "nl" else "the end of the line"}', ln)


DEG = math.pi / 180
FN = {'sin': lambda x: math.sin(x * DEG), 'cos': lambda x: math.cos(x * DEG), 'sqrt': math.sqrt, 'abs': abs, 'min': min, 'max': max, 'floor': math.floor}


class Sketch:
    """strokes: list of dicts part, pen, pts (tuples of micrometres after finish()), solid"""
    def __init__(s, path, seed=None, text=None, only=None, seeds=None):
        s.path = path; s.prog = Parser(path, text if text is not None else open(path, encoding='utf-8').read()).prog(); s.paper = (210.0, 148.0)
        s.st = []; s.shapes = {}; s.fit = None; s.parts = []; s.depth = 0; s.seeds = seeds or {}
        base = [x for x in s.prog if x[0] == 'seed']; s.seed = seed if seed is not None else (int(s.ev(base[0][2][0], {}, 0)) if base else 1)
        s.rng = random.Random(s.seed); s.pen, s.part = 1, ''; s.glob = {}; s.run(s.prog, s.glob, (1, 0, 0, 1, 0, 0))
        if s.fit is not None:
            if AS_OF >= 5: raise FernError(f'{path}:{s.fit[1]}: fit is gone; fern unfit {os.path.basename(path)} writes the same drawing with at and size')
            m, (x0, y0, x1, y1) = s.fit[0], s.box(); k = min((s.paper[0] - 2 * m) / (x1 - x0), (s.paper[1] - 2 * m) / (y1 - y0))
            dx, dy = s.paper[0] / 2 - k * (x0 + x1) / 2, s.paper[1] / 2 - k * (y0 + y1) / 2; s.fitted = (dx, dy, k)
            for q in s.st: q['pts'] = [(x * k + dx, y * k + dy) for x, y in q['pts']]
    def box(s):
        X = [x for q in s.st for x, _ in q['pts']]; Y = [y for q in s.st for _, y in q['pts']]; return min(X), min(Y), max(X), max(Y)
    def err(s, ln, m): raise FernError(f'{s.path}:{ln}: {m}')
    def ev(s, e, env, ln):
        k = e[0]
        if k == 'num': return e[1]
        if k == 'neg': return -s.ev(e[1], env, ln)
        if k == 'var':
            if e[1] in env: return env[e[1]]
            s.err(e[2], f'{e[1]}: no such name')
        if k == 'fn':
            a = [s.ev(x, env, ln) for x in e[2]]
            if e[1] == 'rand': return a[0] + (a[1] - a[0]) * s.rng.random()
            if e[1] not in FN: s.err(e[3], f'{e[1]}: no such function')
            return float(FN[e[1]](*a))
        a, b = s.ev(e[2], env, ln), s.ev(e[3], env, ln); o = e[1]
        if o in '/%' and b == 0: s.err(ln, 'divided by zero')
        return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: a / b, '%': lambda: a - b * math.floor(a / b),
                '<': lambda: a < b, '>': lambda: a > b, '<=': lambda: a <= b, '>=': lambda: a >= b, '==': lambda: a == b, '!=': lambda: a != b}[o]()
    def run(s, prog, env, M):
        a, b, c, d, e, f = M; P = lambda x, y: (a * x + c * y + e, b * x + d * y + f)
        for q in prog:
            k, ln = q[0], q[1]; v = lambda x: s.ev(x, env, ln)
            if k == 'let': env[q[2]] = v(q[3])
            elif k == 'repeat':
                for i in range(int(v(q[2]))):
                    s.run(q[4], dict(env, **({q[3]: float(i)} if q[3] else {})), M)
            elif k == 'at': x, y = map(v, q[2]); s.run(q[3], dict(env), (a, b, c, d, *P(x, y)))
            elif k == 'turn':
                t = v(q[2][0]) * DEG; C, S = math.cos(t), math.sin(t); s.run(q[3], dict(env), (a * C + c * S, b * C + d * S, c * C - a * S, d * C - b * S, e, f))
            elif k == 'size': z = v(q[2][0]); s.run(q[3], dict(env), (a * z, b * z, c * z, d * z, e, f))
            elif k == 'shape': s.shapes[q[2]] = q
            elif k == 'if': s.run(q[3] if v(q[2]) else q[4], dict(env), M)
            elif k == 'call':
                if q[2] not in s.shapes: s.err(ln, f'{q[2]}: no such shape')
                d_ = s.shapes[q[2]]
                if len(d_[3]) != len(q[3]): s.err(ln, f'{q[2]} takes {len(d_[3])} numbers, not {len(q[3])}')
                s.depth += 1
                if s.depth > 200: s.err(ln, f'{q[2]} calls itself more than 200 deep')
                s.run(d_[4], dict(s.glob, **dict(zip(d_[3], map(v, q[3])))), M); s.depth -= 1
            elif k == 'part':
                old = s.rng, s.pen, s.part; s.part = q[2]; s.parts.append(q[2])
                if q[3]: s.pen = int(v(q[3]))
                sd = s.seeds.get(q[2], s.seed); s.rng = s.rng if BUG == 'stream' else random.Random(zlib.crc32(f'{sd}/{q[2]}'.encode()))
                s.run(q[4], dict(env), M); s.rng, s.pen, s.part = old
            elif k == 'paper': s.paper = tuple(map(v, q[2]))
            elif k == 'pen': s.pen = int(v(q[2][0]))
            elif k == 'seed': pass
            elif k == 'fit': s.fit = (v(q[2][0]), ln)
            else:
                n = [v(x) for x in q[2]]; solid = k == 'solid'
                if k == 'line':
                    if len(n) != 4: s.err(ln, 'line takes 4 numbers')
                    p = [(n[0], n[1]), (n[2], n[3])]
                elif k in ('path', 'close', 'solid'):
                    if len(n) < 4 or len(n) % 2: s.err(ln, f'{k} takes pairs of numbers, at least two')
                    p = list(zip(n[::2], n[1::2])); p = p + [p[0]] if k != 'path' else p
                elif k == 'ring': x, y, r, m = n; p = [(x + r * math.cos(2 * math.pi * i / m), y + r * math.sin(2 * math.pi * i / m)) for i in range(int(m))]; p.append(p[0])
                elif k == 'circle':
                    x, y, r = n; z = math.hypot(a, b) * r; m = max(12, math.ceil(math.pi / math.acos(max(-1, 1 - .04 / z)))) if z > .05 else 12
                    p = [(x + r * math.cos(2 * math.pi * i / m), y + r * math.sin(2 * math.pi * i / m)) for i in range(m)]; p.append(p[0])
                s.st.append(dict(part=s.part, pen=s.pen, pts=[P(*xy) for xy in p], solid=solid))


def um(v): return math.floor(abs(v) * 1000 + .5) * (1 if v >= 0 else -1)


def finish(st): return [dict(q, pts=[(um(x), um(y)) for x, y in q['pts']]) for q in st]


# ---------------------------------------------------------------- hidden lines, exact on the micrometre grid
def inside(poly, x, y):
    """strictly inside (even-odd), on the border counts as outside"""
    r = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
        cr = (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)
        if cr == 0 and min(x0, x1) <= x <= max(x0, x1) and min(y0, y1) <= y <= max(y0, y1): return BUG == 'border'
        if (y0 > y) != (y1 > y) and (cr > 0) == (y1 > y0): r = not r
    return r


def visible(a, b, polys):
    """visible parts [(t0, t1)] of the segment a-b under the solids in polys"""
    (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; hid = []
    for poly, (x0, y0, x1, y1) in polys:
        if max(ax, bx) <= x0 or min(ax, bx) >= x1 or max(ay, by) <= y0 or min(ay, by) >= y1: continue
        ts = {F(0), F(1)}
        for (px, py), (qx, qy) in zip(poly, poly[1:]):
            ex, ey = qx - px, qy - py; den = dx * ey - dy * ex
            if den:
                t = F((px - ax) * ey - (py - ay) * ex, den); u = F((px - ax) * dy - (py - ay) * dx, den)
                if 0 < t < 1 and 0 <= u <= 1: ts.add(t)
            elif (px - ax) * dy == (py - ay) * dx:
                for x, y in ((px, py), (qx, qy)):
                    t = F(x - ax, dx) if dx else F(y - ay, dy)
                    if 0 < t < 1: ts.add(t)
        ts = sorted(ts)
        for t0, t1 in zip(ts, ts[1:]):
            m = (t0 + t1) / 2
            if inside(poly, ax + m * dx, ay + m * dy): hid.append((t0, t1))
    out, at = [], F(0)
    for t0, t1 in sorted(hid):
        if t0 > at: out.append((at, t0))
        at = max(at, t1)
    if at < 1: out.append((at, F(1)))
    return out


CRUMB = 50


def hide(st):
    polys = [(q['pts'], (min(x for x, _ in q['pts']), min(y for _, y in q['pts']), max(x for x, _ in q['pts']), max(y for _, y in q['pts']))) if q['solid'] else None for q in st]; out = []
    for i, q in enumerate(st):
        above = [p for p in polys[i + 1:] if p]; cur = []
        def flush():
            nonlocal cur
            if len(cur) > 1 and (BUG == 'sliver' or sum(math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(cur, cur[1:])) >= CRUMB): out.append(dict(q, pts=[(x, y) for x, y in cur], solid=False))
            cur = []
        for a, b in zip(q['pts'], q['pts'][1:]):
            if a == b: continue
            for t0, t1 in visible(a, b, above):
                p0, p1 = [(a[0] + float(t) * (b[0] - a[0]), a[1] + float(t) * (b[1] - a[1])) for t in (t0, t1)]
                if t0 != 0 or not cur: flush(); cur = [p0]
                cur.append(p1)
                if t1 != 1: flush()
            if not visible(a, b, above): flush()
        flush()
    return out


def once(st):
    """ink lies on every place once: later repeats of the same place are dropped (segments, exact on the grid, same pen)"""
    lines = {}; out = []
    for q in st:
        cur = []
        def flush():
            nonlocal cur
            if len(cur) > 1: out.append(dict(q, pts=cur))
            cur = []
        for a, b in zip(q['pts'], q['pts'][1:]):
            a_, b_ = [(round(x), round(y)) for x, y in (a, b)]; dx, dy = b_[0] - a_[0], b_[1] - a_[1]; g = math.gcd(int(dx), int(dy)) or 1; d = (dx // g, dy // g)
            if d < (0, 0): d = (-d[0], -d[1])
            key = (q['pen'], d, d[0] * a_[1] - d[1] * a_[0]); ax = 0 if d[0] else 1; lo, hi = sorted((a_[ax], b_[ax])); free = [(lo, hi)]
            for l, h in lines.get(key, []): free = [z for f0, f1 in free for z in ((f0, min(f1, l)), (max(f0, h), f1)) if z[0] < z[1]]
            lines.setdefault(key, []).append((lo, hi))
            if free == [(lo, hi)]:
                if not cur: cur = [a]
                cur.append(b); continue
            flush()
            for f0, f1 in free:
                pt = lambda c: (a[0] + (b[0] - a[0]) * (c - a_[ax]) / (b_[ax] - a_[ax]), a[1] + (b[1] - a[1]) * (c - a_[ax]) / (b_[ax] - a_[ax]))
                out.append(dict(q, pts=[pt(f0), pt(f1)]))
        flush()
    return out


# ---------------------------------------------------------------- planning
LOOK = [0]


def plan(st):
    """pen by pen; nearest free end through a grid"""
    out = []; at = (0, 0)
    for pen in sorted({q['pen'] for q in st}):
        S = [q for q in st if q['pen'] == pen]; X = [c for q in S for p in (q['pts'][0], q['pts'][-1]) for c in [p]]
        x0, x1, y0, y1 = min(p[0] for p in X), max(p[0] for p in X), min(p[1] for p in X), max(p[1] for p in X); cell = max(500, math.sqrt((x1 - x0 + 1) * (y1 - y0 + 1) / len(S))); grid = {}
        key = lambda p: (int((p[0] - x0) // cell), int((p[1] - y0) // cell))
        for i, q in enumerate(S):
            for e in (0, 1): grid.setdefault(key(q['pts'][-e]), []).append((i, e))
        done = [False] * len(S); nx, ny = key((x1, y1))
        for _ in S:
            cx, cy = key(at); best = None; r = 0
            while True:
                for gx in range(cx - r, cx + r + 1):
                    for gy in ((range(cy - r, cy + r + 1)) if abs(gx - cx) == r else (cy - r, cy + r)):
                        c = grid.get((gx, gy))
                        if not c: continue
                        for i, e in list(c):
                            LOOK[0] += 1
                            if done[i]: c.remove((i, e)); continue
                            p = S[i]['pts'][-e]; d = math.hypot(p[0] - at[0], p[1] - at[1])
                            if best is None or (d, i, e) < best: best = (d, i, e)
                if best and best[0] <= (r - 0.0) * cell or r > max(nx, ny) + max(abs(cx), abs(cy)) + 2: break
                r += 1
            _, i, e = best; done[i] = True; q = S[i]
            if e: q = dict(q, pts=q['pts'][::-1])
            out.append(q); at = q['pts'][-1]
    return out


def travel(st):
    t, at = 0.0, (0, 0)
    for q in st: t += math.hypot(q['pts'][0][0] - at[0], q['pts'][0][1] - at[1]); at = q['pts'][-1]
    return t / 1e6


# ---------------------------------------------------------------- files
def mm(v): s = f'{v / 1000:.3f}'; return '0.000' if s == '-0.000' else s


def svg(st, paper):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{paper[0]:g}mm" height="{paper[1]:g}mm" viewBox="0 0 {paper[0]:g} {paper[1]:g}">']
    pen = None
    for q in st:
        if q['pen'] != pen:
            if pen is not None: o.append('</g>')
            pen = q['pen']; o.append(f'<g id="pen-{pen}" fill="none" stroke="black" stroke-width="0.3">')
        o.append('<path d="M ' + ' L '.join(f'{mm(x)} {mm(y)}' for x, y in q['pts']) + '"/>')
    if pen is not None: o.append('</g>')
    return '\n'.join(o + ['</svg>']) + '\n'


def clip(st, paper):
    W, H = paper[0] * 1000, paper[1] * 1000; out = []
    for q in st:
        cur = []
        for (x0, y0), (x1, y1) in zip(q['pts'], q['pts'][1:]):
            t0, t1 = 0.0, 1.0; dx, dy = x1 - x0, y1 - y0; ok = True
            for p, r in ((-dx, x0), (dx, W - x0), (-dy, y0), (dy, H - y0)):
                if p == 0: ok = ok and r >= 0
                elif p < 0: t0 = max(t0, r / p)
                else: t1 = min(t1, r / p)
            if not ok or t0 >= t1:
                if len(cur) > 1: out.append(dict(q, pts=cur))
                cur = []; continue
            a, b = (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)
            if t0 > 0 or not cur:
                if len(cur) > 1: out.append(dict(q, pts=cur))
                cur = [a]
            cur.append(b)
            if t1 < 1: out.append(dict(q, pts=cur)); cur = []
        if len(cur) > 1: out.append(dict(q, pts=cur))
    return out


def hpgl(st, paper, limit=200):
    """one or more lines per stroke, none longer than `limit` characters"""
    H = paper[1] * 1000; u = lambda p: f'{math.floor(p[0] / 25 + .5)},{math.floor((H - p[1]) / 25 + .5)}'; L = ['IN;']; pen = None
    for q in st:
        if q['pen'] != pen: pen = q['pen']; L.append(f'PU;SP{pen};')
        pts = [u(p) for p in q['pts']]; ln = f'PU{pts[0]};PD{pts[1]}'
        for p in pts[2:]:
            if len(ln) + len(p) + 2 > limit: L.append(ln + ';'); ln = 'PD' + p
            else: ln += ',' + p
        L.append(ln + ';')
    return L + ['PU;SP0;']
