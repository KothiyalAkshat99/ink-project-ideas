"""Independent reference model for talalang: the pattern language, exact stroke times, tempo steps, lean, live edits, sheets, tihais.
Exact rational arithmetic (fractions.Fraction); no clock, no randomness except the seeded `human` of sessions 2-6."""
import os, re, math, unicodedata, zlib
from fractions import Fraction as F
from functools import reduce

RATE = 48000
BUG = os.environ.get('REF_BUG', '')
AS_OF = int(os.environ.get('REF_S', '10') or 10)


class TalaError(Exception):
    def __init__(s, path, line, col, msg):
        super().__init__(f'{path}:{line}:{col}: {msg}'); s.line, s.col = line, col


TWO_SPELLINGS = [('ড়', 'ড়'), ('ঢ়', 'ঢ়'), ('য়', 'য়'), ('ো', 'ো'), ('ৌ', 'ৌ')]


def fold(name):
    for a, b in TWO_SPELLINGS: name = name.replace(a, b)
    return name.replace('‌', '').replace('‍', '')


def is_name(c): return c == '_' or c.isalnum() or unicodedata.category(c) in ('Mn', 'Mc') or c in '‌‍'


# ---------------------------------------------------------------- kit
def load_kit(path):
    """-> {bol: [names it is made of]} and {voice: [(kind, numbers)]}"""
    made, voices, cur = {}, {}, None
    for ln in open(path, encoding='utf-8-sig').read().splitlines():
        t = ln.split('#')[0].split()
        if not t: continue
        if t[0] == 'bol':
            n = fold(t[1])
            if len(t) > 2: made[n] = [fold(x) for x in t[3:] if x != '+']; cur = None
            else: cur = voices[n] = []; made[n] = [n]
        else: cur.append((t[0], [float(x) for x in t[1:]]))
    def base(n):
        return [n] if n in voices else [y for x in made[n] for y in base(x)]
    return {n: base(n) for n in made}, voices


def voice_ms(v): return max([p[-1] for _, p in v] or [0])


def wave(v):
    """one bol, level 1, as floats"""
    n = int(RATE * voice_ms(v) / 1000); out = [0.0] * n; seed = 1
    for kind, p in v:
        d = p[-1] * RATE / 1000; k = math.log(1000) / d
        if kind == 'partial':
            w = 2 * math.pi * p[0] / RATE
            for i in range(min(n, int(d))): out[i] += p[1] * math.exp(-k * i) * math.sin(w * i)
        elif kind == 'glide':
            ph = 0.0
            for i in range(min(n, int(d))):
                out[i] += p[2] * math.exp(-k * i) * math.sin(ph); ph += 2 * math.pi * (p[1] + (p[0] - p[1]) * math.exp(-4 * i / d)) / RATE
        elif kind == 'noise':
            for i in range(min(n, int(d))):
                seed = (seed * 1103515245 + 12345) & 0x7fffffff; out[i] += p[0] * math.exp(-k * i) * (seed / 0x40000000 - 1)
    return out


# ---------------------------------------------------------------- the language
TOK = re.compile(r'\s+|#.*')


class Pat:
    """strokes = [(start, slot length, bol, accent)] inside `length` matras"""
    __slots__ = ('st', 'len')
    def __init__(s, st, ln): s.st, s.len = st, ln
    def scale(s, to):
        k = to / s.len; return Pat([(a * k, d * k, b, v) for a, d, b, v in s.st], to)


def cat(ps):
    st, at = [], F(0)
    for p in ps: st += [(at + a, d, b, v) for a, d, b, v in p.st]; at += p.len
    return Pat(st, at)


KHALI = {'dha': 'ta', 'dhin': 'tin', 'dhe': 'te', 'ge': 'ke', 'ধা': 'তা', 'ধিন': 'তিন', 'ধে': 'তে', 'গে': 'কে'}
LIMIT = 100000; DEPTH = 64


class Parser:
    def __init__(s, path, text, piece):
        s.path, s.t, s.i, s.p, s.depth, s.bars, s.line, s.ls = path, text, 0, piece, 0, None, 1, 0
        s.starts = [0] + [m.end() for m in re.finditer('\n', text)]
    def err(s, at, msg):
        ln = max(k for k, a in enumerate(s.starts) if a <= at); raise TalaError(s.path, ln + 1, at - s.starts[ln] + 1, msg)
    def skip(s, nl=False):
        """blanks and comments; a line end only when the next line starts with a blank (a continued line)"""
        while s.i < len(s.t):
            c = s.t[s.i]
            if c == '#':
                while s.i < len(s.t) and s.t[s.i] != '\n': s.i += 1
            elif c == '\n':
                if not nl:
                    j = s.i + 1
                    while j < len(s.t) and s.t[j] in ' \t': j += 1
                    if j == s.i + 1 or j >= len(s.t): return
                    if s.t[j] in '#\n' : s.i = j; continue
                s.i += 1
            elif c in ' \t\r\u200c\u200d': s.i += 1
            else: return
    def peek(s):
        s.skip(); return s.t[s.i] if s.i < len(s.t) and s.t[s.i] != '\n' else ''
    def word(s):
        j = s.i
        while s.i < len(s.t) and is_name(s.t[s.i]): s.i += 1
        return s.t[j:s.i]
    def number(s, what, frac=False, dec=False, positive=True):
        c = s.peek(); at = s.i; m = re.compile(r'\d+(/\d+)?' if frac else (r'\d+(\.\d+)?' if dec else r'\d+'), re.A).match(s.t, s.i)
        if not m: s.err(at if c else s.i, f'{what} needs a number here')
        s.i = m.end()
        if s.i < len(s.t) and is_name(s.t[s.i]): s.err(at, f'not a number for {what}')
        try: v = F(m[0])
        except ZeroDivisionError: s.err(at, f'{what} cannot be divided by zero')
        if positive and v <= 0: s.err(at, f'{what} must be more than zero')
        return v
    def size(s, p, at):
        if AS_OF >= 9 and BUG != 'nolimit' and len(p.st) > LIMIT: s.err(at, f'this line makes more than {LIMIT} strokes')
        return p
    def seq(s, close, opened):
        items, at = [], F(0)
        while True:
            c = s.peek()
            if not c:
                if close: s.err(opened, f'this is never closed (a {close} is missing)')
                break
            if c == close: s.i += 1; break
            if close == ')' and c == ',' : break
            if c == '|':
                if s.depth: s.err(s.i, 'a vibhag bar cannot stand inside brackets')
                s.bars.append((s.i, at)); s.i += 1; continue
            p = s.item(); items.append(p); at += p.len
        return items
    def need(s, items, opened):
        if not items: s.err(opened, 'there is nothing inside')
        return cat(items)
    def enter(s, at):
        s.depth += 1
        if s.depth > DEPTH and AS_OF >= 9: s.err(at, f'brackets are more than {DEPTH} deep')
    def item(s):
        c, at = s.peek(), s.i
        if c == '-': s.i += 1; p = Pat([], F(1))
        elif c in '[({':
            s.i += 1; s.enter(at); q = s.need(s.seq({'[': ']', '(': ')', '{': '}'}[c], at), at); s.depth -= 1
            if c == '(' and s.t[s.i:s.i+1] == ',': s.err(s.i, 'a comma has no place here')
            if c == '[': p = q.scale(F(1))
            elif c == '(': p = q
            else:
                if s.t[s.i:s.i+1] != ':': s.err(at, '{ } needs :N after it, the matras it is spread over')
                s.i += 1; p = q.scale(s.number('the spread', frac=True))
        elif c and is_name(c) and not (c.isdigit() and c.isascii()):
            w = fold(s.word())
            if s.t[s.i:s.i+1] == '(' and w in ('khali', 'double', 'rev', 'tihai'): p = s.func(w, at)
            elif w in s.p.kit:
                v = F(1)
                if s.t[s.i:s.i+1] in ('!', '?') and s.i < len(s.t): v = F(3, 2) if s.t[s.i] == '!' else F(1, 2); s.i += 1
                p = Pat([(F(0), F(1), w, v)], F(1))
            elif w in s.p.lets: p = s.p.lets[w]; s.p.used.add(w)
            else: s.err(at, f'{w}: no bol and no name like that')
        else: s.err(at, f'{c} cannot stand here')
        if s.peek() == '*':
            star = s.i; s.i += 1; n = int(s.number('*'))
            if AS_OF >= 9 and BUG != 'nolimit' and (len(p.st) * n > LIMIT or n > LIMIT): s.err(star, f'this line makes more than {LIMIT} strokes')
            p = cat([p] * n)
        return s.size(p, at)
    def func(s, w, at):
        op = s.i; s.i += 1; s.enter(op); p = s.need(s.seq(')', op), op)
        gap = None; closed = s.t[s.i-1] == ')'
        if not closed:
            if w != 'tihai': s.err(s.i, f'{w} takes one thing only')
            s.i += 1; gap = s.number('the gap', frac=True, positive=False)
            if s.peek() != ')': s.err(op if not s.peek() else s.i, 'the bracket of tihai( should close here')
            s.i += 1
        elif w == 'tihai': s.err(at, 'tihai needs a phrase and a gap: tihai(dha ti, 1)')
        s.depth -= 1
        if w == 'khali': return Pat([(a, d, KHALI.get(b, b), v) for a, d, b, v in p.st], p.len)
        if w == 'double': return p.scale(p.len / 2)
        if w == 'rev': return Pat(sorted([(p.len - a - d, d, b, v) for a, d, b, v in p.st], key=lambda x: x[0]), p.len)
        g = Pat([], gap); return cat([p, g, p, g, p])


class Layer:
    def __init__(s, name, level, pat, uses): s.name, s.level, s.pat, s.uses = name, level, pat, uses
    def key(s): return (s.level, s.pat.len, tuple(s.pat.st))


class Piece: pass


def load(path, text=None):
    if text is None: text = open(path, encoding='utf-8-sig' if AS_OF >= 9 or 1 else 'utf-8', newline='').read()
    text = text.replace('\r\n', '\n')
    P = Piece(); P.path, P.lets, P.layers, P.tempo, P.human, P.kit, P.voices, P.taal, P.lean = path, {}, [], [], None, {}, {}, None, {}
    P.used = set(); s = Parser(path, text, P)
    while True:
        s.skip(nl=True)
        if s.i >= len(s.t): break
        at = s.i; w = s.word()
        if w == 'taal':
            s.peek(); P.taal = s.word(); s.peek(); m = re.compile(r'\d+(\+\d+)*').match(s.t, s.i)
            if not m: s.err(s.i, 'the vibhags go here, like 4+4+4+4')
            P.vib = [int(x) for x in m[0].split('+')]; P.n = sum(P.vib); s.i = m.end(); P.marks = []
            if s.peek():
                if s.word() != 'marks': s.err(s.i, 'marks expected')
                while s.peek():
                    P.marks.append(s.word())
                    if not P.marks[-1]: s.err(s.i, 'a mark is X, 0 or a number')
            else: P.marks = ['X'] + [str(k) for k in range(2, len(P.vib) + 1)]
        elif w == 'tempo':
            v = s.number('tempo', dec=True); c = 1
            if s.peek():
                a2 = s.i
                if s.word() != 'from': s.err(a2, 'only "from cycle N" can follow a tempo')
                s.peek(); a2 = s.i
                if s.word() != 'cycle': s.err(a2, 'only "from cycle N" can follow a tempo')
                c = int(s.number('cycle'))
            P.tempo.append((c, v))
        elif w == 'kit':
            s.peek(); j = s.i
            while s.i < len(s.t) and s.t[s.i] not in ' \t\n#': s.i += 1
            k, v = load_kit(os.path.join(os.path.dirname(path), s.t[j:s.i])); P.kit.update(k); P.voices.update(v)
        elif w == 'human':
            ms = s.number('human'); s.peek(); s.word(); P.human = (int(ms), int(s.number('seed')))
        elif w == 'lean':
            s.peek(); m = re.compile(r'(\d+)\s+([+-]?\d+(?:\.\d+)?)ms', re.A).match(s.t, s.i)
            if not m: s.err(s.i, 'lean MATRA MILLISECONDS, like: lean 3 +12ms')
            P.lean[int(m[1])] = F(m[2]); s.i = m.end()
        elif w == 'let':
            s.peek(); a2 = s.i; n = fold(s.word())
            if not n: s.err(a2, 'a name goes here')
            if n in P.kit: s.err(a2, f'{n} is a bol already')
            if n in P.lets: s.err(a2, f'{n} has been named already')
            if s.peek() != '=': s.err(s.i, '= expected')
            s.i += 1; s.bars = []; s.depth = 0; P.used = set(); items = s.seq('', at)
            if not items: s.err(at, 'there is nothing to play')
            P.lets[n] = s.size(cat(items), at)
        elif w in ('play', 'layer'):
            nm, lev = 'play', F(1)
            if w == 'layer':
                s.peek(); a2 = s.i; nm = fold(s.word())
                if not nm: s.err(a2, 'the layer needs a name')
                if nm in [l.name for l in P.layers]: s.err(a2, f'there is a layer {nm} already')
                if s.peek() != ':':
                    a2 = s.i
                    if s.word() != 'level': s.err(a2, 'a : or a level goes here')
                    lev = s.number('level', dec=True, positive=False)
                    if s.peek() != ':': s.err(s.i, ': expected')
                s.i += 1
            s.bars = []; s.depth = 0; P.used = set(); items = s.seq('', at)
            if not items: s.err(at, 'there is nothing to play')
            pat = s.size(cat(items), at); edges = [sum(P.vib[:k]) for k in range(len(P.vib))]
            for b, t in s.bars:
                if t % P.n not in edges: s.err(b, 'this bar does not stand where a vibhag begins')
            P.layers.append(Layer(nm, lev, pat, set(P.used)))
        else: s.err(at, f'{w or s.t[at]} is not something a line can begin with')
        if s.peek(): s.err(s.i, 'nothing more can stand on this line')
    P.tempo.sort(key=lambda x: x[0])
    if not P.tempo or P.tempo[0][0] != 1: P.tempo.insert(0, (1, P.tempo[0][1] if P.tempo else F(60)))
    return P


# ---------------------------------------------------------------- time
def cycle_start(P, c):
    """seconds at the start of cycle c (from 1)"""
    t = F(0)
    for k, (c0, v) in enumerate(P.tempo):
        c1 = P.tempo[k+1][0] if k + 1 < len(P.tempo) else None
        n = (c if c1 is None else min(c, c1)) - c0
        if n > 0: t += n * P.n * 60 / v
    return t


def tempo_at(P, c): return [v for c0, v in P.tempo if c0 <= c][-1]


def to_sample(t):
    if BUG == 'float': return int(round(float(t) * RATE / 8) * 8)
    return math.floor(t * RATE + F(1, 2))


def lean_of(P, m):
    return F(P.lean.get(int(m) + 1, 0)) / 1000


def human_of(P, layer, k):
    if not P.human or AS_OF >= 7: return F(0)
    ms, seed = P.human; h = zlib.crc32(f'{seed}/{layer}/{k}'.encode()) % (2 * ms * 48 + 1); return F(h - ms * 48, RATE)


def layer_strokes(P, L, c, base=1):
    """strokes of layer L in cycle c, when its line began on the sam of cycle `base`: (matra in cycle from 0, bol, level, index)"""
    a = F((c - base) * P.n); b = a + P.n; out = []
    if b <= 0: return out
    ln = L.pat.len; k = a // ln
    while k * ln < b:
        for j, (t, d, bol, v) in enumerate(L.pat.st):
            x = k * ln + t
            if a <= x < b and x >= 0: out.append((x - a, bol, L.level * v, int(k) * len(L.pat.st) + j))
        k += 1
    return out


def strokes(P, c0, n, only=None, mute=()):
    rows = []
    for c in range(c0, c0 + n):
        s0, v = cycle_start(P, c), tempo_at(P, c); cyc = []
        for li, L in enumerate(P.layers):
            if (only and L.name not in only) or L.name in mute: continue
            for m, bol, lev, k in layer_strokes(P, L, c):
                cyc.append((m, li, k, bol, L.name, lev, max(0, to_sample(s0 + m * 60 / v + lean_of(P, m) + human_of(P, L.name, k)))))
        cyc.sort(key=lambda x: x[:3]); rows += [(c,) + (r[0],) + r[3:] for r in cyc]
    return rows


def fmt_m(m):
    w = int(m); f = m - w; return f'{w + 1}' + (f'+{f}' if f else '')


def fmt_w(x):
    w = int(x); f = x - w; return str(w) if not f else (f'{w}+{f}' if w else f'{f}')


def fmt_level(x):
    q = math.floor(x * 100 + F(1, 2)); return f'{q // 100}.{q % 100:02d}'


HEAD = 'cycle,matra,bol,layer,level,sample\n'


def csv(rows): return HEAD + ''.join(f'{c},{fmt_m(m)},{b},{l},{fmt_level(v)},{s}\n' for c, m, b, l, v, s in rows)


# ---------------------------------------------------------------- where, sheet
def parse_time(t):
    p = t.split(':'); x = F(0)
    for q in p: x = x * 60 + F(q)
    return x


def where(P, t):
    c = 1
    while cycle_start(P, c + 1) <= t: c += 1
    m = (t - cycle_start(P, c)) * tempo_at(P, c) / 60; w = int(m)
    return f'cycle {c} matra {w + 1}\n'


def sheet(P, layer, c0, n, names):
    L = [x for x in P.layers if x.name == layer][0]; out = [f'{P.taal} {P.n} matras, {fmt_tempo(P.tempo[0][1])} a minute, {layer}']; blocks = []
    for c in range(c0, c0 + n):
        st = layer_strokes(P, L, c); cells = []
        for m in range(P.n):
            here = [(x - m, b) for x, b, _, _ in st if m <= x < m + 1]; q = reduce(math.lcm, [x.denominator for x, _ in here], 1)
            slot = ['-'] * q
            for x, b in here: slot[int(x * q)] = names.get(b, b)
            cells.append('.'.join(slot))
        ln, at = [], 0
        for v, mk in zip(P.vib, P.marks): ln.append(f'{mk}\t' + ' '.join(cells[at:at + v])); at += v
        blocks.append((c, ln))
    k = 0
    while k < len(blocks):
        j = k
        while j + 1 < len(blocks) and blocks[j + 1][1] == blocks[k][1]: j += 1
        a, b = blocks[k][0], blocks[j][0]; out += ['', f'cycle {a}' if a == b else f'cycles {a}-{b}'] + blocks[k][1]; k = j + 1
    return '\n'.join(out) + '\n'


def fmt_tempo(v): return str(v) if v.denominator == 1 else f'{float(v):g}'


# ---------------------------------------------------------------- tihai
def tihais(P, pat, maxcycles=3, maxgap=4, step=F(1, 4)):
    """three times the phrase with equal gaps, the last stroke of the third on sam. start = matra (from 1) in the first cycle"""
    last = pat.st[-1][0]; out = []; g = F(0)
    while g <= maxgap:
        total = 2 * (pat.len + g) + last
        for cy in range(1, maxcycles + 1):
            st = cy * P.n - total
            if 0 <= st < P.n: out.append((cy, total, g, st))
        g += step
    out.sort(key=lambda x: (x[1], x[2])); return out


# ---------------------------------------------------------------- live
class Live:
    """tempo, taal and kit stay those of the first file; edits change layers at the next sam"""
    def __init__(s, path, edits):
        s.P = load(path); s.log = []; s.slots = [(L, 1, None) for L in s.P.layers]; s.built = len(s.P.layers); cur = s.P.layers
        s.hist = []   # (layer, base cycle, first cycle, last cycle or None)
        active = {L.name: [L, 1, 1] for L in s.P.layers}
        for t, ts, f, rel in edits:
            c = 1
            while cycle_start(s.P, c) < t: c += 1
            if BUG == 'now': c = max(1, c - 1)
            try: Q = load(f)
            except TalaError as e: s.log.append(f'{ts} refused {rel}:{e.line}:{e.col}'); continue
            new = {L.name: L for L in Q.layers}; ch, nw, gone = [], [], []
            for n, L in new.items():
                if n not in active: nw.append(n); active[n] = [L, c, c]
                elif active[n][0].key() != L.key() or BUG == 'restart':
                    ch.append(n); o = active[n]; s.hist.append((o[0], o[1], o[2], c)); active[n] = [L, 1 if BUG == 'phase' else c, c]
            for n in [x for x in active if x not in new]: o = active.pop(n); gone.append(n); s.hist.append((o[0], o[1], o[2], c))
            if active and not (ch or nw or gone): s.log.append(f'{ts} {rel}: nothing changed'); continue
            s.built += len(ch) + len(nw)
            s.log.append(f'{ts} {rel}: on cycle {c}' + ''.join(f' {w} {",".join(sorted(v))}' for w, v in (('changed', ch), ('new', nw), ('gone', gone)) if v))
        s.hist += [(o[0], o[1], o[2], None) for o in active.values()]
    def strokes(s, upto, only=None):
        rows = []; c = 1
        while cycle_start(s.P, c) < upto:
            v, s0, cyc = tempo_at(s.P, c), cycle_start(s.P, c), []
            for L, base, a, b in s.hist:
                if c < a or (b is not None and c >= b) or (only and L.name not in only): continue
                for m, bol, lev, k in layer_strokes(s.P, L, c, base):
                    t = s0 + m * 60 / v + lean_of(s.P, m)
                    if t < upto: cyc.append((m, L.name, k, c, m, bol, L.name, lev, to_sample(t)))
            cyc.sort(key=lambda x: x[:3]); rows += [r[3:] for r in cyc]; c += 1
        return rows


# ---------------------------------------------------------------- sound
def render(P, rows, s0, s1, stats=None):
    """16-bit samples s0..s1 of the strokes in `rows` (must include those still ringing at s0)"""
    import array
    W = {}; mix = array.array('d', bytes(8 * (s1 - s0)))
    for c, m, b, l, v, at in rows:
        g = float(v)
        for x in P.kit[b]:
            if x not in W: W[x] = array.array('d', wave(P.voices[x]))
            w = W[x]; i0 = max(0, s0 - at)
            for i in range(i0, min(len(w), s1 - at)): mix[at + i - s0] += g * w[i]
    return array.array('h', [max(-32768, min(32767, int(round(x * 32767)))) for x in mix])


def write_wav(path, data):
    import struct
    b = data.tobytes(); open(path, 'wb').write(b'RIFF' + struct.pack('<I', 36 + len(b)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, RATE, RATE * 2, 2, 16) + b'data' + struct.pack('<I', len(b)) + b)
