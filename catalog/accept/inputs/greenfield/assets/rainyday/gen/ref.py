#!/usr/bin/env python3
"""Reference model and command line for rainyday (Python, standard library). Produces truth/; never staged.
REF_ASOF=n: behaviour as of session n (default 10). REF_WRONG=name: one deliberate mistake."""
import sys, os, re, json, hashlib, random
from fractions import Fraction
from itertools import combinations
ASOF = int(os.environ.get('REF_ASOF', '10')); WRONG = os.environ.get('REF_WRONG', '')


class Stop(Exception): pass


def half(n, d):
    """n/d rounded to a whole number, halves away from zero."""
    if WRONG == 'float': return round(n / d)
    s = -1 if n < 0 else 1
    return s * ((2 * abs(n) + d) // (2 * d))


def cents(t):
    if not re.fullmatch(r'\d{1,3}(\.\d{3})*(,\d{1,2})?|\d+(,\d{1,2})?', t): raise Stop(f'not an amount: {t}')
    a, _, b = t.replace('.', '').partition(','); return int(a) * 100 + int((b + '00')[:2])


def show(c):
    s = '-' if c < 0 else ''; c = abs(c); a = str(c // 100); g = []
    while a: g.insert(0, a[-3:]); a = a[:-3]
    return f'{s}{".".join(g)},{c % 100:02d}'


def whole(n): return show(n * 100)[:-3]


def pct(t):
    """percent with up to two decimals, as hundredths of a point"""
    m = re.fullmatch(r'([+-]?)(\d{1,3}(?:,\d{1,2})?)%', t)
    if not m: raise Stop(f'not a percentage: {t}')
    return (-1 if m[1] == '-' else 1) * cents(m[2])


def mon(t):
    m = re.fullmatch(r'(\d{4})-(\d\d)', t)
    if not m or not 1 <= int(m[2]) <= 12: raise Stop(f'not a month: {t}')
    return int(m[1]) * 12 + int(m[2]) - 1


def ms(k): return f'{k // 12}-{k % 12 + 1:02d}'


class Line:
    """One earn/spend/once line. steps: [(from month or None, cents)]"""
    def __init__(s, kind, name, amount, unit):
        s.kind, s.name, s.unit = kind, name, unit; s.steps = [(None, amount)]; s.frm = s.until = None; s.only = None; s.follow = 0; s.agui = False; s.once = None
    def copy(s):
        t = Line(s.kind, s.name, 0, s.unit); t.__dict__.update(s.__dict__); t.steps = list(s.steps); return t


class Plan:
    def __init__(s):
        s.start = None; s.months = 12; s.pesos = s.dollars = 0; s.lines = []; s.debts = []; s.prices = [(None, 0)]; s.rate = None; s.crawl = [(None, 0)]; s.uva = None; s.buy = []; s.sell = False; s.wish = []; s.maybe = []; s.table = {}; s.world = []
    def copy(s):
        t = Plan(); t.__dict__.update(s.__dict__); t.lines = [x.copy() for x in s.lines]
        for k in ('debts', 'prices', 'crawl', 'buy', 'wish', 'maybe', 'world'): setattr(t, k, list(getattr(s, k)))
        return t
    def find(s, n): return next((x for x in s.lines if x.name == n), None)


UNIT = {'pesos': 'p', 'peso': 'p', 'dollars': 'd', 'dollar': 'd'}


def money_line(txt, once=None):
    parts = [x.strip() for x in re.split(r',(?!\d)', txt)]; m = re.fullmatch(r'(earn|spend) (\S+) (\S+) (\S+)(.*)', parts[0])
    if not m or m[4] not in UNIT: raise Stop(f'not understood: {txt}')
    l = Line(m[1], m[2], cents(m[3]), UNIT[m[4]]); l.once = once
    if l.unit == 'd' and ASOF < 3: raise Stop(f'not understood: {txt}')
    for o in ([m[5].strip()] if m[5].strip() else []) + parts[1:]:
        while o:
            q = re.match(r'from (\S+)', o)
            if q: l.frm = mon(q[1])
            else:
                q = re.match(r'until (\S+)', o)
                if q: l.until = mon(q[1])
                else:
                    q = re.match(r'in((?: \d+)+)', o)
                    if q: l.only = tuple(int(x) for x in q[1].split())
                    else:
                        q = re.match(r'follows prices(?: every (\d+) months)?', o)
                        if q: l.follow = int(q[1] or 1)
                        else:
                            q = re.match(r'with aguinaldo', o)
                            if q: l.agui = True
                            else: raise Stop(f'not understood: {o}')
            o = o[q.end():].strip()
    return l


def world_line(p, l):
    m = re.fullmatch(r'prices (\S+)', l)
    if m: p.prices = [(None, pct(m[1]))]; return True
    m = re.fullmatch(r'prices (\S+) from (\S+)', l)
    if m: p.prices = p.prices + [(mon(m[2]), pct(m[1]))]; return True
    m = re.fullmatch(r'dollar (\S+) pesos(?: ([+-]\S+))?', l)
    if m: p.rate = cents(m[1]); p.crawl = [(None, pct(m[2]) if m[2] else 0)]; return True
    m = re.fullmatch(r'dollar ([+-]\S+) from (\S+)', l)
    if m: p.crawl = p.crawl + [(mon(m[2]), pct(m[1]))]; return True
    m = re.fullmatch(r'uva (\S+)', l)
    if m: p.uva = cents(m[1]); return True
    m = re.fullmatch(r'maybe (\S+) (prices|dollar) \+(\S+)', l)
    if m and ASOF >= 7: p.maybe.append((pct(m[1]), m[2], pct(m[3]))); return True
    m = re.fullmatch(r'maybe (\S+) without (\S+) for (\d+) months', l)
    if m and ASOF >= 7: p.maybe.append((pct(m[1]), 'without', m[2], int(m[3]))); return True
    m = re.fullmatch(r'(\d{4}-\d\d) prices (\S+)', l)
    if m and ASOF >= 6: p.table = {**p.table, mon(m[1]): pct(m[2])}; return True
    return False


def read(path):
    for n, l in enumerate(open(path, encoding='utf-8'), 1):
        l = l.split('#')[0].rstrip()
        if l.strip(): yield n, l


def load_world(p, path):
    q = Plan(); q.start = p.start
    for n, l in read(path):
        try:
            if not world_line(q, l.strip()): raise Stop(f'not understood: {l.strip()}')
        except Stop as x: raise Stop(f'{os.path.basename(path)} line {n}: {x}')
    for k in ('prices', 'rate', 'crawl', 'uva', 'maybe', 'table'): setattr(p, k, getattr(q, k))


def wish_line(l):
    m = re.fullmatch(r'wish calm (\d+)', l)
    if m: return ('calm', int(m[1]))
    m = re.fullmatch(r'wish (\d+) months in hand', l)
    if m and ASOF >= 8: return ('hand', int(m[1]))
    raise Stop(f'not understood: {l}')


def bank_line(p, l):
    if ASOF < 3 or not re.match(r'(owe|buy|sell) ', l): return False
    if l == 'sell dollars when short': p.sell = True; return True
    m = re.fullmatch(r'owe (\S+) (\S+) UVA at (\S+) for (\d+) months(?: from (\S+))?', l)
    if m: p.debts.append((m[1], cents(m[2]), pct(m[3]), int(m[4]), mon(m[5]) if m[5] else None)); return True
    m = re.fullmatch(r'buy (\S+) dollars(?: with (\S+) on top)?(?: from (\S+))?', l)
    if m: p.buy.append((cents(m[1]), pct(m[2]) if m[2] else 0, mon(m[3]) if m[3] else None)); return True
    raise Stop(f'not understood: {l}')


def load_plan(path):
    p = Plan(); base = os.path.basename(path)
    for n, l in read(path):
        try:
            l = l.strip(); m = re.fullmatch(r'(start|months|pesos|dollars) (\S+)', l)
            if m:
                if m[1] == 'start': p.start = mon(m[2])
                elif m[1] == 'months': p.months = int(m[2])
                else: setattr(p, m[1], cents(m[2]))
            elif re.match(r'(earn|spend) ', l):
                x = money_line(l)
                if p.find(x.name): raise Stop(f'{x.name} is already there')
                p.lines.append(x)
            elif re.match(r'once ', l):
                m = re.fullmatch(r'once (\S+) (.*)', l); x = money_line(m[2], mon(m[1]))
                if p.find(x.name): raise Stop(f'{x.name} is already there')
                p.lines.append(x)
            elif bank_line(p, l): pass
            elif l.startswith('wish '): p.wish.append(wish_line(l))
            elif not world_line(p, l): raise Stop(f'not understood: {l}')
        except Stop as x: raise Stop(f'{base} line {n}: {x}')
    if p.start is None: raise Stop(f'{base}: no start month')
    return p


class Ideas:
    """tree of ideas: order, parent, changes"""
    def __init__(s, path):
        s.path = path; s.at = {}; s.order = ['base']; s.parent = {'base': None}; s.ops = {'base': []}; cur = None; plan = None
        for n, l in read(path):
            try:
                m = re.fullmatch(r'plan (\S+)', l)
                if m: plan = os.path.join(os.path.dirname(path), m[1]); continue
                m = re.fullmatch(r'idea (\S+)(?: from (\S+))?', l)
                if m:
                    if m[1] in s.ops: raise Stop(f'idea {m[1]} is already there')
                    if (m[2] or 'base') not in s.ops: raise Stop(f'no idea called {m[2]} above')
                    cur = m[1]; s.order.append(cur); s.parent[cur] = m[2] or 'base'; s.ops[cur] = []; continue
                if not l.startswith(' ') or cur is None: raise Stop(f'not understood: {l.strip()}')
                s.ops[cur].append(l.strip()); s.at[cur, len(s.ops[cur]) - 1] = n
            except Stop as x: raise Stop(f'{os.path.basename(path)} line {n}: {x}')
        if plan is None: raise Stop(f'{os.path.basename(path)}: no plan line')
        s.base = load_plan(plan)
    def chain(s, i):
        o = []
        while i != 'base': o.insert(0, i); i = s.parent[i]
        return [(j, op) for j in o for op in s.ops[j]]
    def where(s, i):
        o = []
        while i != 'base': o.insert(0, i); i = s.parent[i]
        return [s.at[j, q] for j in o for q in range(len(s.ops[j]))]
    def plan(s, i, skip=(), world=None):
        if i not in s.ops: raise Stop(f'no idea called {i}')
        p = s.base.copy(); lost = False
        if world: world(p)
        for k, (j, op) in enumerate(s.chain(i)):
            if k in skip: continue
            try: apply(p, op, bool(skip))
            except Stop as x: raise Stop(f'{os.path.basename(s.path)} line {s.where(i)[k]}: {x}')
        return p
    def tree(s):
        kids = {}
        for i in s.order[1:]: kids.setdefault(s.parent[i], []).append(i)
        def go(i, d):
            yield i, d
            for c in kids.get(i, []): yield from go(c, d + 1)
        return list(go('base', 0))


def apply(p, op, lenient=False):
    m = re.fullmatch(r'add (.*)', op)
    if m:
        if bank_line(p, m[1]): return
        o = re.fullmatch(r'once (\S+) (.*)', m[1]); x = money_line(o[2], mon(o[1])) if o else money_line(m[1])
        if p.find(x.name): raise Stop(f'{x.name} is already there')
        p.lines.append(x); return
    m = re.fullmatch(r'drop (\S+)(?: from (\S+))?', op)
    if m:
        x = p.find(m[1])
        if not x:
            if lenient: return
            raise Stop(f'nothing called {m[1]} to drop')
        if m[2]: k = mon(m[2]) - 1; x.until = k if x.until is None else min(x.until, k)
        else: p.lines.remove(x)
        return
    m = re.fullmatch(r'change (\S+) (\S+) (\S+)(?: from (\S+))?', op)
    if m and m[3] in UNIT:
        x = p.find(m[1])
        if not x:
            if lenient: return
            raise Stop(f'nothing called {m[1]} to change')
        if UNIT[m[3]] != x.unit: raise Stop(f'{m[1]} is not in {m[3]}')
        k = mon(m[4]) if m[4] else None
        x.steps = [(None, cents(m[2]))] if k is None else [q for q in x.steps if q[0] is None or q[0] < k] + [(k, cents(m[2]))]
        return
    m = re.fullmatch(r'set (prices|dollar) (\S+)(?: from (\S+))?', op)
    if m:
        a = 'prices' if m[1] == 'prices' else 'crawl'; k = mon(m[3]) if m[3] else None; v = pct(m[2])
        if a == 'prices': p.table = {q: x for q, x in p.table.items() if k is not None and q < k}
        setattr(p, a, [(None, v)] if k is None else [q for q in getattr(p, a) if q[0] is None or q[0] < k] + [(k, v)]); return
    if op.startswith('wish '): p.wish = p.wish + [wish_line(op)]; return
    raise Stop(f'not understood: {op}')


def at(steps, k):
    v = steps[0][1]
    for f, x in steps[1:]:
        if f <= k: v = x
    return v


def inflation(p, k): return p.table[k] if k in p.table else at(p.prices, k)


def instalment(P, rate, n):
    """constant instalment in hundredths of a UVA. rate in hundredths of a percent a year."""
    i = Fraction(rate, 120000)
    if i == 0: return half(P, n)
    if WRONG == 'float': f = rate / 120000; return round(P * f / (1 - (1 + f) ** -n))
    q = (1 + i) ** n; v = P * i * q / (q - 1); return half(v.numerator, v.denominator)


class Sim:
    """months of one plan; step(k) moves the state on. arrays idx/rate/uva are indexed by month offset."""
    def __init__(s, p):
        s.p = p; s.n = p.months; s.start = p.start; s.idx = [0] * p.months; s.rate = [0] * p.months; s.uva = [0] * p.months
        s.inst = {d[0]: instalment(*d[1:4]) for d in p.debts}; s.count = 0
        if p.debts and not p.uva: raise Stop('a debt in UVA and no uva line')
        if (p.buy or p.sell or p.dollars or any(l.unit == 'd' for l in p.lines)) and p.rate is None: raise Stop('dollars and no dollar line')
    def world(s, p, k, up=0, jump=0):
        m = s.start + k
        if k == 0: s.idx[0] = 10000; s.rate[0] = p.rate or 0; s.uva[0] = p.uva or 0; return
        a = inflation(p, m) + up; b = at(p.crawl, m) + jump
        s.idx[k] = half(s.idx[k - 1] * (10000 + a), 10000); s.uva[k] = half(s.uva[k - 1] * (10000 + a), 10000); s.rate[k] = half(s.rate[k - 1] * (10000 + b), 10000)
    def amount(s, l, k):
        m = s.start + k
        if l.once is not None: return l.steps[0][1] if l.once == m else 0
        if l.frm is not None and m < l.frm or l.until is not None and m > l.until or l.only and m % 12 + 1 not in l.only: return 0
        ref, v = l.steps[0]
        for q in l.steps[1:]:
            if q[0] <= m: ref, v = q
        if ref is None: ref = l.frm
        r = 0 if ref is None else max(0, ref - s.start)
        if l.follow:
            kk = k - (k - r) % l.follow
            v = half(v * s.idx[kk], s.idx[r])
        if l.agui and m % 12 + 1 in (6, 12): v += half(v, 2)
        return v
    def step(s, p, k, st, off=(), log=None):
        """st=(pesos, dollars, {debt: balance}) -> new st, spending in pesos"""
        s.count += 1; pe, do, de = st; sp = 0; m = s.start + k; R = s.rate[k]
        def mv(sign, v, unit, name):
            if log is not None: log.append((sign, v, unit, name))
        for kind in ('earn', 'spend'):
            for l in p.lines:
                if l.kind != kind or l.name in off: continue
                v = s.amount(l, k)
                if not v: continue
                sg = 1 if kind == 'earn' else -1
                if l.unit == 'p': pe += sg * v
                else: do += sg * v
                if sg < 0: sp += v if l.unit == 'p' else half(v * R, 100)
                mv('+' if sg > 0 else '-', v, 'pesos' if l.unit == 'p' else 'dollars', l.name)
        for nm, P, rt, n, f in p.debts:
            j = m - (f if f is not None else s.start)
            if not 0 <= j < n: continue
            b = de.get(nm, P); i = half(b * rt, 120000); c = s.inst[nm] - i if j < n - 1 else b; c = min(c, b)
            v = half((i + c) * s.uva[k], 100); pe -= v; sp += v; de = dict(de); de[nm] = b - c; mv('-', v, 'pesos', nm)
        for c, top, f in p.buy:
            if f is not None and m < f: continue
            v = half(c * R * (10000 + top), 1000000); pe -= v; do += c; mv('-', v, 'pesos', 'dollars-bought'); mv('+', c, 'dollars', 'dollars-bought')
        if p.sell and pe < 0 and do > 0 and R:
            need = -pe; c = need * 100 // R
            while half(c * R, 100) < need: c += 1
            while c > 0 and half((c - 1) * R, 100) >= need: c -= 1
            c = min(c, do); v = half(c * R, 100); pe += v; do -= c; mv('-', c, 'dollars', 'dollars-sold'); mv('+', v, 'pesos', 'dollars-sold')
        return (pe, do, de), sp
    def first(s): return (s.p.pesos, s.p.dollars, {})


def run(p, log=None, upto=None):
    s = Sim(p); st = s.first(); rows = []
    for k in range(p.months if upto is None else upto + 1):
        s.world(p, k); lg = [] if log is not None else None; st, sp = s.step(p, k, st, log=lg)
        if log is not None: log.append(lg)
        rows.append((p.start + k, st[0], st[1], sp, s.rate[k], dict(st[2]), s.idx[k], s.uva[k]))
    return rows


def calm(rows):
    c = 10
    for r in rows:
        t = r[1] + half(r[2] * r[4], 100)
        if r[3] > 0: c = min(c, max(0, t // r[3]))
        elif t < 0: c = 0
    return c


def wishes(p, rows):
    for kind, n in p.wish:
        if kind == 'calm' and ASOF >= 8: n = min(n, 10)
        if kind == 'calm' and ASOF < 8:
            if calm(rows) < n: return False
        elif any(r[1] + half(r[2] * r[4], 100) < n * r[3] for r in rows): return False
    return True


# ---- memory (docs/MEMORY.md): content-addressed months
def month_sig(p, k):
    """everything that can change month k, given the month before"""
    m = p.start + k; L = []
    for l in p.lines:
        if l.once is not None:
            if l.once == m: L.append((l.kind, l.name, l.steps[0][1], l.unit, 'once'))
            continue
        if l.frm is not None and m < l.frm or l.until is not None and m > l.until or l.only and m % 12 + 1 not in l.only: continue
        ref, v = l.steps[0]
        for q in l.steps[1:]:
            if q[0] <= m: ref, v = q
        if ref is None: ref = l.frm
        L.append((l.kind, l.name, v, l.unit, l.follow, l.agui, ref if l.follow else None))
    D = [(d[0], d[1:]) for d in p.debts]; B = [b for b in p.buy if b[2] is None or b[2] <= m]
    w = (inflation(p, m), at(p.crawl, m)) if k else (p.pesos, p.dollars, p.rate, p.uva, p.start)
    return repr((w, L, D, B, p.sell))


def run_memo(p, memo, cnt):
    s = Sim(p); st = s.first(); rows = []; key = ''
    for k in range(p.months):
        s.world(p, k); key = hashlib.sha256((key + month_sig(p, k)).encode()).hexdigest()[:24]
        if key in memo: r = memo[key]; cnt[1] += 1
        else:
            st, sp = s.step(p, k, st); r = [p.start + k, st[0], st[1], sp, s.rate[k], dict(st[2]), s.idx[k], s.uva[k]]; memo[key] = r; cnt[0] += 1
        st = (r[1], r[2], dict(r[5])); rows.append(tuple(r))
    return rows


def table(T, worlds=None, memo=None, cnt=None):
    o = []
    for i, d in T.tree():
        p = T.plan(i, world=worlds); r = run_memo(p, memo, cnt) if memo is not None else run(p)
        lo = min(r, key=lambda x: (x[1], x[0])); sh = next((ms(x[0]) for x in r if x[1] < 0), None)
        o.append(f'{"  " * d}{i} | lowest {show(lo[1])} in {ms(lo[0])} | end {show(r[-1][1])} | ' + (f'short in {sh}' if sh else 'never short') + (' | wish not met' if p.wish and not wishes(p, r) else ''))
    return o


# ---- storms (docs/STORMS.md)
def storms(T, N, seed, worlds):
    names = [i for i, _ in T.tree()]; plans = {i: T.plan(i, world=worlds) for i in names}; b = plans['base']; n = b.months
    for p in plans.values(): p.n = n
    root = {'kids': {}, 'plan': b, 'k': -1, 'ids': names}
    for i in names:                                  # ideas share a month as long as every month so far is the same
        node = root
        for k in range(n):
            sg = (month_sig(plans[i], k), i if WRONG == 'noshare' else ''); node = node['kids'].setdefault(sg, {'kids': {}, 'plan': plans[i], 'k': k, 'ids': []}); node['ids'].append(i)
    R = random.Random(seed); short = {i: 0 for i in names}; hist = {i: [0] * n for i in names}; sims = Sim(b); ev = b.maybe; rr = R.random
    ups = [(c / 10000, kind, v) for c, kind, *v in ev]
    nodes = []
    def flat(nd):                                     # depth-first list for a fast walk: (k, plan, parent position, ids)
        pos = len(nodes); nodes.append(nd)
        for c in nd['kids'].values(): c['par'] = pos; flat(c)
        nd['end'] = len(nodes)
    flat(root); total = 0
    for nd in nodes[1:]:                              # the lines that matter in this month, sorted out once
        nd['step'] = [l for l in nd['plan'].lines if nd['k'] >= 0]
    for _ in range(N):
        up = [0] * n; jp = [0] * n; off = [()] * n
        for c, kind, v in ups:
            for k in range(n):
                if rr() < c:
                    if kind == 'prices': up[k] += v[0]
                    elif kind == 'dollar': jp[k] += v[0]
                    else:
                        for q in range(k, min(n, k + v[1])): off[q] = off[q] + (v[0],)
        st = [None] * len(nodes); st[0] = sims.first(); q = 1
        while q < len(nodes):
            nd = nodes[q]; k = nd['k']; p = nd['plan']; sims.world(p, k, up[k], jp[k]); s2, _ = sims.step(p, k, st[nd['par']], off[k])
            if s2[0] < 0:
                for i in nd['ids']: short[i] += 1; hist[i][k] += 1
                q = nd['end']; continue
            st[q] = s2; q += 1
    return names, short, hist, sims.count


def median_month(h, start):
    t = sum(h); a = 0
    for k, x in enumerate(h):
        a += x
        if 2 * a >= t: return ms(start + k)


# ---- why (docs/WHY.md)
def lasts(p):
    r = run(p); return next((x for x in r if x[1] < 0), None)


def why(T, i, worlds):
    bad = lasts(T.plan(i, world=worlds))
    if not bad: return [f'{i} is never short']
    o = [f'{i} is short in {ms(bad[0])} by {show(-bad[1])} pesos']; ch = T.chain(i)
    ch2 = [(k, j, op) for k, (j, op) in enumerate(ch) if not op.startswith('wish ')]; cand = [k for k, _, _ in ch2]
    found = None
    for z in range(1, len(cand) + 1):
        if WRONG == 'greedy':
            got = []; 
            for k in cand:
                got.append(k)
                if not lasts(T.plan(i, set(got), worlds)): break
            found = got; break
        found = next((c for c in combinations(cand, z) if not lasts(T.plan(i, set(c), worlds))), None)
        if found: break
    if not found: return o + [f'not because of a change: the plan itself is short in {ms(lasts(T.plan("base", world=worlds))[0])}']
    o.append('because of' + (' these together:' if len(found) > 1 else ':'))
    o += [f'  {ch[k][1]}  ({ch[k][0]})' for k in found]
    r = run(T.plan(i, set(found), worlds)); lo = min(r, key=lambda x: (x[1], x[0])); o.append(f'without {"them" if len(found) > 1 else "it"} the lowest month is {ms(lo[0])} with {show(lo[1])} pesos')
    return o


def each(T, i, worlds):
    o = []
    for k, (j, op) in enumerate(T.chain(i)):
        if op.startswith('wish '): continue
        b = lasts(T.plan(i, {k}, worlds)); o.append(f'without {op} ({j}): ' + (f'short in {ms(b[0])}' if b else 'never short'))
    return o


def spare(T, i, worlds, frm):
    def ok(x):
        p = T.plan(i, world=worlds); l = Line('spend', '(spare)', x * 100000, 'p'); l.frm = frm; p.lines.append(l); return not lasts(p)
    if not ok(0): return None
    hi = 1
    while ok(hi): hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if ok(m): lo = m
        else: hi = m
    return lo * 1000


# ---- words (docs/CARTA.md)
U = 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split()
TENS = {3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa'}
HUN = {1: 'ciento', 2: 'doscientos', 3: 'trescientos', 4: 'cuatrocientos', 5: 'quinientos', 6: 'seiscientos', 7: 'setecientos', 8: 'ochocientos', 9: 'novecientos'}


def words(n, short=True):
    """short: before a noun (un peso, veintiún mil)"""
    def sub(n):
        if n < 30: w = U[n]
        elif n < 100: w = TENS[n // 10] + (f' y {U[n % 10]}' if n % 10 else '')
        elif n == 100: w = 'cien'
        else: w = HUN[n // 100] + (f' {sub(n % 100)}' if n % 100 else '')
        return w
    def cut(w): return re.sub(r'veintiuno$', 'veintiún', re.sub(r'\buno$', 'un', w)) if short else w
    if n < 1000: return cut(sub(n))
    if n < 1000000:
        a, b = divmod(n, 1000); w = 'mil' if a == 1 else re.sub(r'veintiuno$', 'veintiún', re.sub(r'\buno$', 'un', sub(a))) + ' mil'
        return w + (' ' + cut(sub(b)) if b else '')
    a, b = divmod(n, 1000000); w = 'un millón' if a == 1 else words(a) + ' millones'
    return w + (' ' + words(b, short) if b else '')


MES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()


def worlds_table(T):
    d = os.path.join(os.path.dirname(T.path), 'worlds'); ws = sorted(x[:-6] for x in os.listdir(d) if x.endswith('.world')); out = []
    for j, dep in T.tree():
        o = []
        for q in ws:
            b = lasts(T.plan(j, world=lambda p, q=q: load_world(p, f'{d}/{q}.world'))); o.append(f'{q}: ' + (f'short in {ms(b[0])}' if b else 'never short'))
        out.append(f'{"  " * dep}{j} | ' + ' | '.join(o))
    return out


def v(verb, c): return verb if half(c, 100) == 1 else verb + 'n'


def said(c, unit):
    n = half(c, 100); one, many = ('peso', 'pesos') if unit == 'p' else ('dólar', 'dólares')
    return words(n) + (' de' if n >= 1000000 and n % 1000000 == 0 else '') + ' ' + (one if n == 1 else many)


def mes(k): return f'{MES[k % 12]} de {words(k // 12, False)}'


def carta(T, i, worlds):
    p = T.plan(i, world=worlds); r = run(p); a = r[0]; z = r[-1]; lo = min(r, key=lambda x: (x[1], x[0])); sh = next((x for x in r if x[1] < 0), None)
    o = [f'En {mes(a[0])} {v("queda", a[1])} {said(a[1], "p")}.' if a[1] >= 0 else f'En {mes(a[0])} {v("falta", -a[1])} {said(-a[1], "p")}.']
    if sh: o.append(f'La plata alcanza hasta {mes(sh[0] - 1)}; en {mes(sh[0])} {v("falta", -sh[1])} {said(-sh[1], "p")}.' if sh is not r[0] else 'La plata no alcanza desde el primer mes.')
    else: o += [f'La plata alcanza los {words(len(r))} meses.', f'El mes más justo es {mes(lo[0])}: {v("queda", lo[1])} {said(lo[1], "p")}.', f'Al final, en {mes(z[0])}, {v("queda", z[1])} {said(z[1], "p")}.']
    if z[2]: o.append(f'En dólares hay {said(z[2], "d")}.')
    for d in p.debts:
        b = z[5].get(d[0], d[1]); o.append(f'De {d[0]} {"no se debe nada" if b == 0 else ("se debe" if half(half(b * z[7], 100), 100) == 1 else "se deben") + " todavía " + said(half(b * z[7], 100), "p")}.')
    return o


# ---- the screen (docs/PLAY.md)
def screen(T, keys, worlds):
    names = [i for i, _ in T.tree()]; cur = 0; month = 0; nud = 0; detail = False
    def plan():
        p = T.plan(names[cur], world=worlds); p.prices = [(f, v + nud) for f, v in p.prices]; p.table = {q: x + nud for q, x in p.table.items()}; return p
    n = T.base.months
    for c in keys:
        if c.isspace(): continue
        if c == 'q': break
        if c == 'j': cur = min(cur + 1, len(names) - 1)
        elif c == 'k': cur = max(cur - 1, 0)
        elif c == 'l': month = min(month + 1, n - 1)
        elif c == 'h': month = max(month - 1, 0)
        elif c == '+': nud += 10
        elif c == '-': nud -= 10
        elif c == '0': nud = 0
        elif c == 'd': detail = not detail
    p = plan(); log = []; r = run(p, log); top = max(max(x[1] for x in r), 1); x = abs(nud)
    o = [f'{names[cur]}   prices {"-" if nud < 0 else "+"}{x // 100},{x % 100 // 10} a month']
    for k, q in enumerate(r):
        bar = '#' * (max(q[1], 0) * 20 // top); o.append(f'{">" if k == month else " "} {ms(q[0])} {bar.ljust(20, ".")} {show(q[1])}' + (' SHORT' if q[1] < 0 else ''))
    if detail: o.append(''); o += [f'  {a} {show(v)} {u}  {nm}' for a, v, u, nm in log[month]]
    return o


def opt(a, k, d=None):
    if k in a:
        i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def flag(a, k):
    if k in a: a.remove(k); return True
    return False


def target(t):
    """PLAN, FILE.ideas or FILE.ideas:IDEA -> (Ideas-like, idea)"""
    f, _, i = t.partition(':')
    if f.endswith('.ideas'): return Ideas(f), i or 'base'
    T = Ideas.__new__(Ideas); T.path = f; T.order = ['base']; T.parent = {'base': None}; T.ops = {'base': []}; T.base = load_plan(f); return T, 'base'


def main(a):
    c = a.pop(0); out = []
    need = dict(ideas=2, calm=2, debt=3, play=4, worlds=6, storms=7, why=9, each=9, carta=10, spare=10)
    if ASOF < need.get(c, 1): raise Stop(f'unknown command: {c}')
    if c == 'calm' and ASOF >= 8: raise Stop('calm is gone; a wish says how many months in hand (docs/WISHES.md)')
    stats = flag(a, '--stats'); w = opt(a, '--world'); fut = opt(a, '--futures', '1000'); seed = opt(a, '--seed', '1'); keys = opt(a, '--keys'); frm = opt(a, '--from'); T, i = target(a[0]); wf = None
    if w:
        path = os.path.join(os.path.dirname(a[0]), 'worlds', w + '.world')
        if not os.path.exists(path): raise Stop(f'no world called {w}')
        wf = lambda p: load_world(p, path)
    p = T.plan(i, world=wf)
    if c == 'run':
        r = run(p); lo = min(r, key=lambda x: (x[1], x[0]))
        for x in r: out.append(f'{ms(x[0])}  {show(x[1])} pesos' + (f'  {show(x[2])} dollars' if ASOF >= 3 and (p.dollars or any(y[2] for y in r)) else '') + ('  SHORT' if x[1] < 0 else ''))
        out.append(f'lowest: {show(lo[1])} in {ms(lo[0])}')
    elif c == 'month':
        k = mon(a[1]) - p.start
        if not 0 <= k < p.months: raise Stop(f'{a[1]} is not in the plan')
        log = []; r = run(p, log, k)[-1]; out = [f'{s} {show(v)} {u}  {nm}' for s, v, u, nm in log[-1]] + [f'= {show(r[1])} pesos'] + ([f'= {show(r[2])} dollars'] if r[2] or p.dollars else [])
    elif c == 'ideas':
        if stats or ASOF >= 5:
            mf = a[0] + '.memory'; memo = {}; cnt = [0, 0]
            try: memo = json.load(open(mf))
            except (OSError, ValueError): memo = {}
            if WRONG == 'nomemo': memo = {}
            out = table(T, wf, memo, cnt)
            if WRONG == 'nomemo': cnt = [sum(T.plan(i).months for i in T.order), 0]
            json.dump(memo, open(mf + '.new', 'w')); os.replace(mf + '.new', mf)
            if stats: print(f'months computed: {cnt[0]}', file=sys.stderr)
        else: out = table(T, wf)
    elif c == 'calm':
        for j, d in T.tree(): out.append(f'{"  " * d}{j}: {calm(run(T.plan(j, world=wf)))}')
    elif c == 'debt':
        d = next((d for d in p.debts if d[0] == a[1]), None)
        if not d: raise Stop(f'no debt called {a[1]}')
        s = Sim(p); b = d[1]; tot = 0; f = d[4] if d[4] is not None else p.start
        for k in range(p.months): s.world(p, k)
        for k in range(p.months):
            j = p.start + k - f
            if not 0 <= j < d[3]: continue
            q = half(b * d[2], 120000); cc = min(b, s.inst[d[0]] - q if j < d[3] - 1 else b); b -= cc; v = half((q + cc) * s.uva[k], 100)
            out.append(f'{ms(p.start + k)}  interest {show(q)}  capital {show(cc)}  left {show(b)} UVA  at {show(s.uva[k])}  pays {show(v)} pesos')
    elif c == 'play': out = screen(T, open(keys).read(), wf)
    elif c == 'worlds':
        out = worlds_table(T)
    elif c == 'storms':
        names, sh, h, steps = storms(T, int(fut), int(seed), wf); N = int(fut)
        for j, d in T.tree(): t = half(sh[j] * 1000, N); out.append(f'{"  " * d}{j} | short in {whole(sh[j])} of {whole(N)} ({t // 10},{t % 10}%)' + (f' | half of them by {median_month(h[j], T.base.start)}' if sh[j] else ''))
        if stats: print(f'months computed: {steps}', file=sys.stderr)
    elif c == 'why': out = why(T, i, wf)
    elif c == 'each': out = each(T, i, wf)
    elif c == 'spare':
        v = spare(T, i, wf, mon(frm) if frm else None); out = ['nothing to spare' if not v else f'{whole(v)} pesos a month']
    elif c == 'carta': out = carta(T, i, wf)
    else: raise Stop(f'unknown command: {c}')
    print('\n'.join(out))


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except Stop as x: print(f'rainyday: {x}', file=sys.stderr); sys.exit(1)
    except IndexError: print('rainyday: something is missing on the command line', file=sys.stderr); sys.exit(2)
    except FileNotFoundError as x: print(f'rainyday: no such file: {x.filename}', file=sys.stderr); sys.exit(1)
