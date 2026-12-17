"""Independent reference model for stitchwise: stitches, pattern language, sizes, charts, leaflets, colours, editions. Integers and fractions only."""
import os, re, math
from fractions import Fraction as F
BUG = os.environ.get('REF_BUG', ''); AS_OF = int(os.environ.get('REF_S', '10') or 10)


class KnitError(Exception):
    def __init__(s, path, line, col, msg, row=None): super().__init__(f'{path}:{line}:{col}: ' + (f'row {row}: ' if row else '') + msg); s.line, s.col, s.row = line, col, row


def load_stitches(path, edition=1):
    """name -> dict(uses, makes, symbol, back, en, es).  `edition N` heads a block of changes on top of the one before"""
    class D(dict): pass
    d, cur = D(), 1
    for l in open(path, encoding='utf-8').read().splitlines():
        t = l.split('#')[0].split()
        if not t: continue
        if t[0] == 'edition':
            cur = int(t[1]); continue
        if cur > edition: continue
        if t[0] == 'gone': d.pop(t[1], None); continue
        e = dict(x.split('=', 1) for x in t[1:]); d[t[0]] = dict(uses=int(e['uses']), makes=int(e['makes']), symbol=e['symbol'], back=e.get('back', t[0]), en=e.get('en', t[0]).replace('_', ' '), es=e.get('es', t[0]).replace('_', ' '), d=d, ed=cur)
    d.edition = edition; return d


def readp(p):
    t = open(p, 'rb').read().decode('utf-8-sig' if BUG != 'bom' else 'utf-8'); return t.replace('\r\n', '\n').replace('\r', '\n')


class Pattern:
    def __init__(s, path, stitches, size=None, sizes=None):
        s.path, s.base = path, os.path.dirname(path); s.stfile = stitches; s.text = readp(path); s.lets = {}; s.filled = []; s.round = True; s.needle = None; s.rows = []; s.cast = None; s.end = None; s.pad = None
        s.gauge = (F(22), F(30)); s.size = sizes or {}; s.sizename = size; s.name = ''; s.edition = 1
        m = re.search(r'(?m)^\s*stitches\s+(\d+)', s.text); s.edition = int(m[1]) if m and BUG != 'edition' else (2 if BUG == 'edition' else 1); s.dic = load_stitches(stitches, s.edition); s.notes = []
        s.lines = s.text.split('\n'); s.ln = 0; s.run(len(s.lines), top=True)
        if s.pad and AS_OF >= 6: e = KnitError(path, s.padline + 1, s.lines[s.padline].index('pad') + 1, 'pad is gone'); e.args = ('\n'.join([str(e)] + [f'row {r}, line {l}: {n} {k}' for r, l, n, k in s.filled]),); raise e
    def err(s, col, msg, ln=None, row=None): raise KnitError(s.path, (s.ln if ln is None else ln) + 1, col + 1, msg, row)
    def clean(s, ln): l = s.lines[ln]; i = l.find('#'); return (l if i < 0 else l[:i]).rstrip()
    def run(s, end, top=False):
        while s.ln < end:
            l = s.clean(s.ln); t = l.strip(); c = len(l) - len(l.lstrip()); here = s.ln
            if not t: s.ln += 1; continue
            if t == '}': s.err(c, 'this } closes nothing')
            w = t.split()[0]
            if w == 'pattern': s.name = t[7:].strip()
            elif w == 'worked':
                if t.split()[1:] not in (['round'], ['flat']): s.err(c, 'worked round or worked flat')
                s.round = t.split()[1] == 'round'
            elif w == 'stitches': pass
            elif w == 'gauge':
                m = re.fullmatch(r'gauge\s+([\d.]+) stitches ([\d.]+) rows', t)
                if not m: s.err(c, 'gauge N stitches M rows')
                s.gauge = (F(m[1]), F(m[2]))
            elif w == 'pad': s.pad = t.split()[1]; s.padline = here
            elif w == 'let':
                m = re.match(r'let\s+(\w+)\s*=\s*', t)
                if not m: s.err(c, 'let NAME = ...')
                if m[1] in s.dic or m[1] in s.lets: s.err(c + t.index(m[1], 3), f'{m[1]} is taken')
                p = Items(s, c + m.end(), s.dic); it = p.seq(''); s.lets[m[1]] = (it, s.dic)
            elif w == 'use':
                m = re.fullmatch(r'use\s+(\w+)\s+from\s+(\S+)', t)
                if not m: s.err(c, 'use NAME from FILE')
                q = Motifs(os.path.join(s.base, m[2]), s.stfile)
                if m[1] not in q.lets: s.err(c + t.index(m[1], 3), f'no {m[1]} in {m[2]}')
                s.lets[m[1]] = q.lets[m[1]] if BUG != 'motif' else (q.lets[m[1]][0], s.dic)
            elif w == 'cast':
                m = re.match(r'cast on\s+', t)
                if not m: s.err(c, 'cast on N')
                s.cast = s.needle = s.num(c + m.end(), t[m.end():]); 
                if s.needle <= 0: s.err(c + m.end(), 'nothing on the needle')
            elif t == 'bind off': s.end = s.needle; s.needle = 0
            elif t.endswith('{') and re.search(r'\btimes\s*\{$', t):
                n = s.num(c, t[:re.search(r'\btimes\s*\{$', t).start()]); d, j = 1, s.ln + 1
                while j < len(s.lines) and d:
                    u = s.clean(j).strip()
                    d += u.endswith('{'); d -= u == '}'; j += 1
                if d: s.err(c + len(t) - 1, 'this { is never closed')
                for _ in range(n): s.ln = here + 1; s.run(j - 1)
                s.ln = j; continue
            elif w == 'colour' or w == 'colours':
                m = re.fullmatch(r'colours\s+(\S+)', t); s.colour(os.path.join(s.base, m[1]), c)
            else:
                m = re.match(r'(.*?)\brows?:\s*', t)
                if not m: s.err(c, f'{w} is not something a line can begin with')
                n = s.num(c, m[1]) if m[1].strip() else 1
                if s.needle is None: s.err(c, 'nothing is cast on yet')
                for _ in range(n): s.ln = here; p = Items(s, c + m.end(), s.dic); s.row(p.seq(''), c)
            s.ln = here + 1
    def num(s, col, t):
        try: v = Expr(s, t).value()
        except ValueError as e: s.err(col, str(e))
        if BUG == 'float': v = F(v).limit_denominator(1000)
        if v.denominator != 1 or v < 0: s.err(col, f'{float(v):g} is no whole number')
        return int(v)
    def row(s, items, c):
        no = len(s.rows) + 1; side = 'RS' if s.round or no % 2 else 'WS'; out = []; left = s.needle
        def emit(name, dic, col):
            nonlocal left
            if BUG == 'motif' and name in s.dic: dic = s.dic
            u = dic[name]['uses']
            if u > left: s.err(col, f'{name} needs {u} stitch{"es" * (u != 1)}, {left} left of {s.needle}', row=no)
            e = dic[name]; here = s.dic.get(name); same = here and (here['uses'], here['makes'], here['symbol']) == (e['uses'], e['makes'], e['symbol'])
            left -= u; out.append((name if same else f'{name}@{dic.edition}', e))
        def play(items, tail):
            for k, it in enumerate(items):
                kind, col = it[0], it[1]
                if kind == 'st':
                    for _ in range(it[3]): emit(it[2], it[4], col)
                elif kind == 'grp':
                    for _ in range(it[3]): play(it[2], 0)
                elif kind == 'to':
                    u = uses(it[2]); keep = it[3]; room = left - keep
                    if u <= 0: s.err(col, 'this takes no stitches and would never end', row=no)
                    if room < 0: s.err(col, f'only {left} stitches are left', row=no)
                    if room % u: s.err(col, f'{u} at a time does not fit into {room}, {room % u} left over', row=no)
                    for _ in range(room // u): play(it[2], 0)
                elif kind == 'dec':
                    n = it[2]; P = left - 2 * n
                    if P < 0: s.err(col, f'{n} decreases need {2 * n} stitches, {left} left', row=no)
                    for i in range(n):
                        for _ in range((i + 1) * P // n - i * P // n if BUG != 'uneven' else (P // n + (i < P % n))): emit('k', s.dic, col)
                        emit('k2tog', s.dic, col)
        play(items, 0)
        if left:
            if s.pad:
                s.filled.append((no, s.ln + 1, left, s.pad))
                for _ in range(left): out.append((s.pad, s.dic[s.pad]))
                left = 0
            else: s.err(c, f'{left} of {s.needle} stitches are not worked', row=no)
        made = sum(e['makes'] for _, e in out); s.rows.append((no, side, s.needle, made, out)); s.needle = made
    def colour(s, path, c):
        g = [l for l in open(path, encoding='utf-8').read().split('\n') if l.strip()]; w = len(g[0])
        if s.needle % w: s.err(c, f'{w} at a time does not fit into {s.needle}, {s.needle % w} left over', row=len(s.rows) + 1)
        for l in reversed(g):      # the lowest line of the picture is knitted first, from its right end
            no = len(s.rows) + 1; side = 'RS' if s.round or no % 2 else 'WS'; seq = list((l[::-1] if side == 'RS' or BUG == 'colourdir' else l) * (s.needle // w)); k = s.dic['k' if side == 'RS' else s.dic['k']['back']]; nm = 'k' if side == 'RS' else s.dic['k']['back']
            s.rows.append((no, side, s.needle, s.needle, [(nm, k, ch) for ch in seq]))


def uses(items):
    n = 0
    for it in items:
        if it[0] == 'st': n += it[3] * it[4][it[2]]['uses']
        elif it[0] == 'grp': n += it[3] * uses(it[2])
        else: n = -10**9
    return n


class Motifs(Pattern):
    def __init__(s, path, st):
        s.path, s.base = path, os.path.dirname(path); s.stfile = st; s.text = readp(path); s.lets = {}; m = re.search(r'(?m)^\s*stitches\s+(\d+)', s.text); s.edition = int(m[1]) if m else 1; s.dic = load_stitches(st, s.edition); s.size = {}; s.lines = s.text.split('\n')
        s.lines = [l if re.match(r'\s*let\b', l) else '' for l in s.lines]; s.ln = 0; s.run(len(s.lines))


class Items:
    """k3, p, yo, [ ... ] x4, [ ... ] to end, k to last 3, dec 8 evenly, NAME"""
    def __init__(s, pat, col, dic): s.p, s.l, s.i, s.d = pat, pat.clean(pat.ln), col, dic
    def ws(s):
        while s.i < len(s.l) and s.l[s.i] in ' \t': s.i += 1
    def seq(s, close, opened=0):
        out = []
        while True:
            s.ws()
            if s.i >= len(s.l):
                if close: s.p.err(opened, 'this [ is never closed')
                if not out: s.p.err(len(s.l) - 1 if len(s.l) else 0, 'a stitch is missing here')
                return out
            if out or False:
                if s.l[s.i] == close and close: s.i += 1; return out
                if s.l[s.i] != ',': s.p.err(s.i, f'a comma goes before {s.l[s.i:].split(",")[0].strip()}')
                s.i += 1; s.ws()
                if s.i >= len(s.l): s.p.err(len(s.l) - 1, 'a stitch is missing after the comma')
            out += s.item()
    def item(s):
        at = s.i; ch = s.l[s.i]
        if ch == '[': s.i += 1; s.ws(); body = s.seq(']', at); r = ('grp', at, body, 1)
        elif ch.isalpha():
            m = re.compile(r'\w+').match(s.l, s.i); w = m[0]; s.i = m.end()
            if w == 'dec':
                m = re.compile(r'\s+([^,\[\]]+?)\s+evenly\b').match(s.l, s.i)
                if not m: s.p.err(at, 'dec N evenly')
                s.i = m.end(); return [('dec', at, s.p.num(at, m[1]))]
            if w in s.d: r = ('st', at, w, 1, s.d)
            elif w in s.p.lets: it, d = s.p.lets[w]; r = ('grp', at, recol(it, at), 1)
            else:
                m = re.fullmatch(r'(.*\D)(\d+)', w)
                if m and m[1] in s.d:
                    if int(m[2]) == 0: s.p.err(at, 'no times is no stitch')
                    r = ('st', at, m[1], int(m[2]), s.d)
                else: s.p.err(at, f'{w} is no stitch and no name')
        else: s.p.err(at, f'{ch} cannot stand here')
        m = re.compile(r'\s+(?:x(\d+)|to end\b|to last (\d+))').match(s.l, s.i)
        if m:
            s.i = m.end()
            if m[1] is not None:
                if int(m[1]) == 0: s.p.err(m.start(1), 'no times is no repeat')
                if r[0] == 'grp': return [('grp', at, r[2], int(m[1]))]
                return [('grp', at, [r], int(m[1]))]
            return [('to', at, [r], int(m[2] or 0))]
        return [r]


def recol(items, at): return [(i[0], at) + ((recol(i[2], at),) + i[3:] if i[0] in ('grp', 'to') else i[2:]) for i in items]


class Expr:
    def __init__(s, pat, t): s.p = pat; s.t = re.findall(r'\d+\.?\d*|\w+|[-+*/(),]|\S', t); s.i = 0
    def pk(s): return s.t[s.i] if s.i < len(s.t) else ''
    def nx(s): s.i += 1; return s.t[s.i - 1] if s.i <= len(s.t) else ''
    def value(s):
        if not s.t: raise ValueError('a number is missing')
        v = s.add()
        if s.pk(): raise ValueError(f'{s.pk()} cannot stand here')
        return v
    def add(s):
        v = s.mul()
        while s.pk() in ('+', '-'): v = v + s.mul() if s.nx() == '+' else v - s.mul()
        return v
    def mul(s):
        v = s.atom()
        while s.pk() in ('*', '/'):
            if s.nx() == '*': v *= s.atom()
            else:
                d = s.atom()
                if not d: raise ValueError('divided by zero')
                v /= d
        return v
    def atom(s):
        t = s.nx()
        if re.match(r'\d', t): return F(t) if BUG != 'float' else float(t)
        if t == '(':
            v = s.add()
            if s.nx() != ')': raise ValueError(') expected')
            return v
        if t in ('fit', 'fitrows') and s.pk() == '(':
            s.nx(); a = [s.add()]
            while s.pk() == ',': s.nx(); a.append(s.add())
            if s.nx() != ')': raise ValueError(') expected')
            cm, m, plus = a[0], a[1], a[2] if len(a) > 2 else F(0); x = cm * s.p.gauge[t == 'fitrows'] / 10; x, m, plus = (float(x), float(m), float(plus)) if BUG == 'float' else (x, m, plus)
            k = (x - plus) / m; q = math.floor(k + F(1, 2)) if BUG != 'round' else round(float(k)); return F(max(q, 1) * m + plus)
        if t in s.p.size: return s.p.size[t] if BUG != 'float' else float(s.p.size[t])
        if t == 'stitches' and s.p.needle: return F(s.p.needle)
        raise ValueError(f'{t or "nothing"}: no number and no measure')


def read_sizes(path):
    L = [l.split(';') for l in open(path, encoding='utf-8-sig').read().replace('\r', '').split('\n') if l.strip()]; h = [x.strip() for x in L[0]]
    return {r[0].strip(): {k: F(v.strip().replace(',', '.')) for k, v in zip(h[1:], r[1:])} for r in L[1:]}


def runs(out):
    r = []
    for x in out:
        k = (x[0], x[2] if len(x) > 2 else '')
        if r and r[-1][0] == k: r[-1][1] += 1
        else: r.append([k, 1])
    return r


def one(k, n): nm, c = k; b = nm if n == 1 else (f'{nm}{n}' if not nm[-1].isdigit() and True else f'{nm}x{n}'); return b + (f':{c}' if c else '')


def worklist(P):
    o = [f'cast on {P.cast}'] + [f'row {n} {side} {a} -> {b}: ' + ' '.join(one(k, c) for k, c in runs(out)) for n, side, a, b, out in P.rows]
    if P.end is not None: o.append(f'bind off {P.end}')
    return '\n'.join(o) + '\n'


def chart(P, a, b):
    L = []; rows = [r for r in P.rows if a <= r[0] <= b]; used = {}
    for n, side, _, _, out in rows:
        s = []
        for x in out:
            e = x[1]
            if len(x) > 2: s.append(x[2]); continue
            if side == 'WS' and AS_OF >= 4 and BUG != 'front': e = e['d'][e['back']]
            s.append(e['symbol']); used[e['symbol']] = e['en']
        L.append((n, side, ''.join(reversed(s)) if side == 'RS' else ''.join(s)))
    w = max(len(x) for _, _, x in L)
    return '\n'.join((f'{n:>4} ' if side == 'WS' else '     ') + x.rjust(w) + (f' {n}' if side == 'RS' else '') for n, side, x in reversed(L)) + '\n\n' + ''.join(f'{k} {v}\n' for k, v in sorted(used.items()))


def compress(r, w):
    """cheapest bracketing of a run list; w(key, n) = text of one run"""
    n = len(r); from functools import lru_cache; ids = {}; a = [ids.setdefault((k, c), len(ids)) for k, c in r]
    best = [[None] * (n + 1) for _ in range(n + 1)]
    for L in range(1, n + 1):
        for i in range(n - L + 1):
            j = i + L; t = w(*r[i]) if L == 1 else None
            for p in range(1, L // 2 + 1):
                if L % p == 0 and a[i:j - p] == a[i + p:j]:
                    u = f'[{best[i][i + p]}] {L // p} {{times}}'; t = u if t is None or len(u) < len(t) else t
                    break
            for m in range(i + 1, j):
                u = len(best[i][m]) + 2 + len(best[m][j])
                if t is None or u < len(t): t = best[i][m] + ', ' + best[m][j]
            best[i][j] = t
    return best[0][n]


def short(out):
    """smallest period that repeats over the whole row, else as it is"""
    r = runs(out)
    for p in range(1, len(r) // 2 + 1):
        if len(r) % p == 0 and all(r[i] == r[i % p] for i in range(len(r))): return r[:p], len(r) // p
    return r, 1


def leaflet(P, lang, flat=False):
    en = lang == 'en'; o = [f'Cast on {P.cast} stitches.' if en else f'Montar {P.cast} puntos.']; R = P.rows; i = 0; times = 'times' if en else 'veces'
    nm = lambda k, n, e: e['en' if en else 'es'] if n == 1 else (f'{e["en"]} {n}' if en else f'{n} {e["es"]}')
    key = [(r[1], r[2], tuple((x[0],) + x[2:] for x in r[4])) for r in R]; shortrows = AS_OF >= 8 and BUG != 'long' and not flat; memo = {}
    while i < len(R):
        if shortrows and i:
            got = None
            for p in range(1, min(i, 40) + 1):      # rows i.. repeat the p rows before
                if P.round or p % 2 == 0:
                    n = 0
                    while i + n < len(R) and key[i + n] == key[i + n - p]: n += 1
                    n -= n % p
                    if n and (not got or n > got[0]): got = (n, p)
            if got and (got[0] > 1):
                n, p = got; a, b = i + 1, i + n
                o.append((f'Rows {a} to {b}: ' if en else f'Vueltas {a} a {b}: ') + (('the same.' if en else 'igual.') if p == 1 else (f'repeat rows {i - p + 1} to {i}.' if en else f'repetir vueltas {i - p + 1} a {i}.'))); i += n; continue
        n, side, _, b, out = R[i]; D = {x[0]: x[1] for x in out}; r, t = short(out)
        if shortrows:
            k = key[i]
            if k not in memo: memo[k] = compress([(tuple(a), c) for a, c in r], lambda q, c: nm(q[0], c, D[q[0]])).replace('{times}', times)
            s = memo[k]
        else: s = ', '.join(nm(k[0], c, D[k[0]]) for k, c in r)
        if t > 1: s = f'[{s}] {t} {times}'
        if BUG == 'count' and not en and n == 7: b += 1
        o.append(f'Row {n} ({"right" if side == "RS" else "wrong"} side): {s}. {b} stitches.' if en else f'Vuelta {n} ({"derecho" if side == "RS" else "revés"}): {s}. {b} puntos.'); i += 1
    if P.end is not None: o.append('Bind off all stitches.' if en else 'Cerrar todos los puntos.')
    return '\n'.join(o) + '\n'


def floats(P, mx):
    o = []
    for n, side, a, _, out in P.rows:
        if len(out[0]) < 3: continue
        s = [x[2] for x in out]; N = len(s)
        for c in sorted(set(s)):
            at = [i for i, x in enumerate(s) if x == c]
            for i, j in zip(at, at[1:] + ([at[0] + N] if P.round and BUG != 'nowrap' else [])):
                if j - i - 1 > mx: o.append((n, i + 1, c, j - i - 1))
    return ''.join(f'row {n} after stitch {i}: {c} floats over {k}\n' for n, i, c, k in sorted(o))
