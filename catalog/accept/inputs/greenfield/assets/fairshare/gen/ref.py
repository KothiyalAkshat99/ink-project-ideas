#!/usr/bin/env python3
"""Reference model of fairshare: all ten sessions. REF_ASOF=N: the program as it is after session N. REF_WRONG: one deliberate mistake."""
import hashlib, hmac, itertools, math, os, re, sys
from decimal import Decimal
from fractions import Fraction as F
ASOF = int(os.environ.get('REF_ASOF') or 10); WRONG = os.environ.get('REF_WRONG', ''); STEPS = 0


class Stop(Exception): pass


class Estate:
    def __init__(s, d, need=True):
        s.d = d; s.h = {}; s.things = []; s.will = {}; tog = []; s.order = []; inside = False
        for l in open(d + '/estate.txt', encoding='utf-8').read().split('\n'):
            if l.startswith(' ') and l.strip() and inside: a, r, t = [x.strip() for x in l.split('|', 2)]; s.things.append((a, r, t)); continue
            k, q, v = l.partition(':'); k = k.strip(); v = v.strip(); inside = k == 'things'
            if k == 'will': a, w = v.split(); s.will[a] = w
            elif k == 'together': tog.append([x.strip() for x in v.split(',')])
            elif q: s.h[k] = v
        s.people = [x.strip() for x in s.h['people'].split(',')]; s.ids = [t[0] for t in s.things]; s.desc = {t[0]: t[2] for t in s.things}; s.room = {t[0]: t[1] for t in s.things}; kind = s.h.get('kind', 'things') if ASOF >= 8 else 'things'
        if kind not in ('things', 'chores'): raise Stop(f'kind is things or chores, not {kind}')
        s.bad = kind == 'chores'; s.groups = []; done = set(s.will); tog = tog if ASOF >= 3 else []
        for i in s.ids:
            if i in done: continue
            g = [i] + [j for t in tog if i in t for j in s.ids if j in t and j != i and j not in s.will]; g.sort(key=s.ids.index); done |= set(g); s.groups.append(tuple(g))
        s.gn = ['+'.join(g) for g in s.groups]
        if need: s.check(); s.all(); s.V = [[sum(s.pts[p][0][i] for i in g) for g in s.groups] for p in s.people]

    sealed = property(lambda s: s.h.get('sealed') == 'yes' and ASOF >= 5); closed = property(lambda s: [x.strip().lower() for x in s.h.get('closed', '').split(',') if x.strip()])

    def table(s):
        if s.sealed and os.path.isdir(s.d + '/wishes') and os.listdir(s.d + '/wishes'): raise Stop(f'wishes/{sorted(os.listdir(s.d + "/wishes"))[0]} is open on the table')

    def check(s):
        if not s.sealed: return
        s.table(); a = [p for p in s.people if p.lower() not in s.closed]; m = [p for p in a if not os.path.exists(f'{s.d}/sealed/{p.lower()}.txt')]
        if m: raise Stop('not sealed yet: ' + ', '.join(m))
        m = [p for p in a if not os.path.exists(f'{s.d}/opened/{p.lower()}.key')]
        if m: raise Stop('not opened yet: ' + ', '.join(m))
        for p in a: s.verify(p, f'{s.d}/opened/{p.lower()}.key')

    def verify(s, p, f):
        t = open(f, encoding='utf-8').read(); a, _, b = t.partition('\n'); salt = a.removeprefix('salt '); want = open(f'{s.d}/sealed/{p.lower()}.txt').read().strip()
        if not re.fullmatch('[0-9a-f]{64}', salt) or hmac.new(bytes.fromhex(salt), b.encode(), 'sha256').hexdigest() != want: raise Stop(f'{p.lower()}: this is not what was sealed')
        return b

    def all(s):
        s.pts = {}; e = []
        for p in s.people:
            try: s.pts[p] = s.read(p)
            except Stop as x: e.append(str(x))
        if e: raise Stop('\n'.join(e))

    def read(s, p, f=None, only=True):
        """-> points per thing, what was written"""
        if f is None and s.sealed:
            if p.lower() in s.closed: return s.scale({})
            return {l.split()[0]: int(l.split()[1]) for l in open(f'{s.d}/opened/{p.lower()}.key', encoding='utf-8').read().split('\n')[1:] if l}, None
        f = f or f'{s.d}/wishes/{p.lower()}.txt'; e = []; w = {}; nm = os.path.basename(f); key = {x.lower(): i for i, _, t in s.things for x in (i, t)}
        if not os.path.exists(f): return s.scale({})
        for n, l in enumerate(open(f, encoding='utf-8-sig').read().split('\n'), 1):
            l = re.sub(r'\([^)]*\)', ' ', l.replace('﻿', '').split('#')[0]).strip()
            if not l: continue
            hit = [k for k in key if l.lower().startswith(k) and re.fullmatch(r'(?:\s*[:=;]\s*|\s+-\s+|\s+)(\d[\d ]*(?:[.,]\d+)?)\s*(?:%|points)?', l[len(k):], re.I)]; head = max(hit, key=len) if hit else ''; rest = l[len(head):]
            m = re.fullmatch(r'(.*?)(?:\s*[:=;]\s*|\s+-\s+|\s+)(\d[\d ]*(?:[.,]\d+)?)\s*(?:%|points)?', rest, re.I)
            if not m: e.append(f'{nm}:{n}: cannot read this: {l}'); continue
            t = head or m[1].strip(); v = F(Decimal(m[2].replace(' ', '').replace(',', '.'))); i = key.get(t.lower())
            if not i:
                near = [x for x in s.ids if dist(x, t.lower()) <= 2]; e.append(f'{nm}:{n}: no such thing: {t}' + (f' ({near[0]}?)' if len(near) == 1 else '')); continue
            if i in w and w[i] != v: e.append(f'{nm}:{n}: {i} twice, {num(w[i])} and {num(v)}'); continue
            w[i] = v
        if e: raise Stop('\n'.join(e))
        return s.scale(w)

    def scale(s, w):
        t = sum(w.values(), F(0)); wrote = t
        if not t: w = {i: F(1) for i in s.ids}; t = F(len(w)); wrote = None
        o = {i: w.get(i, F(0)) * 1000 / t for i in s.ids}; r = {i: int(v) for i, v in o.items()}; k = 1000 - sum(r.values())
        for i in sorted(s.ids, key=lambda i: (-(o[i] - r[i]), s.ids.index(i)))[:k]: r[i] += 1
        return r, wrote

    def split(s, f='split.txt'):
        sh = {}; 
        for l in open(f'{s.d}/{f}', encoding='utf-8').read().split('\n'):
            p, q, v = l.partition(':')
            if q: sh[p.strip()] = [x for x in re.split(r'[,\s+]+', v.strip()) if x and x != 'nothing']
        al = [i for p in s.people for i in sh.get(p, [])]
        for i in s.ids:
            if (i not in al) != (i in s.will) or al.count(i) > 1: raise Stop(f'{i}: given by will, and in the split' if i in s.will else f'{i} is ' + ('missing' if i not in al else 'there twice'))
        for i in al:
            if i not in s.ids: raise Stop(f'no such thing: {i}')
        return [sorted((k for k, g in enumerate(s.groups) if set(g) & set(sh.get(p, []))), key=int) for p in s.people], [sorted(sh.get(p, []), key=s.ids.index) for p in s.people]


def dist(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        o = d; d = [i]
        for j, y in enumerate(b, 1): d.append(min(o[j] + 1, d[-1] + 1, o[j - 1] + (x != y)))
    return d[-1]


def num(v): return str(v.numerator) if v.denominator == 1 else f'{Decimal(v.numerator) / Decimal(v.denominator):f}'


def kept1(sh, V, bad=False):
    """-> pairs (i, j) for which the first promise is broken"""
    o = []
    for i, v in enumerate(V):
        own = sum(v[g] for g in sh[i])
        for j in range(len(V)):
            if i == j: continue
            w = [v[g] for g in sh[j]]
            if (own - max([v[g] for g in sh[i]], default=0) > sum(w)) if bad else (sum(w) - max(w, default=0) > own): o.append((i, j))
    return o


def turns(V, bad=False):
    left = list(range(len(V[0]))); o = []; i = 0
    while left: v = V[i % len(V)]; g = (min if bad else max)(left, key=lambda g: (v[g] if bad else v[g], g if bad else -g)); left.remove(g); o.append((i % len(V), g)); i += 1
    return o


def shares(V, o): return [[g for j, g in o if j == i] for i in range(len(V))]


def improve(V):
    """local best of (people with something, product): keeps both promises"""
    n = len(V); sh = shares(V, turns(V)); val = [sum(V[i][g] for g in sh[i]) for i in range(n)]
    if WRONG == 'turns': return sh
    if WRONG == 'sum': sh = [[] for _ in V]; [sh[max(range(n), key=lambda i: V[i][g])].append(g) for g in range(len(V[0]))]; return sh
    def better(a, b, c, d): return (bool(c) + bool(d), (c or 1) * (d or 1)) > (bool(a) + bool(b), (a or 1) * (b or 1))
    go = True
    while go:
        go = False
        for i in range(n):
            for j in range(n):
                if i == j: continue
                for g in list(sh[i]):
                    for h in [None] + list(sh[j]):
                        a = val[i] - V[i][g] + (V[i][h] if h is not None else 0); b = val[j] + V[j][g] - (V[j][h] if h is not None else 0)
                        if better(val[i], val[j], a, b):
                            sh[i].remove(g); sh[j].append(g); val[i] = a; val[j] = b; go = True
                            if h is not None: sh[j].remove(h); sh[i].append(h)
                            break
                    else: continue
                    break
    return [sorted(x) for x in sh]


def best(V, bad, floor={}):
    """the least as large as possible (chores: the most as small as possible) with the first promise -> shares"""
    global STEPS
    n, m = len(V), len(V[0]); W = [[-x for x in v] for v in V] if bad else V; S = 10**6; free = [i for i in range(n) if i not in floor]
    if not free: raise Stop('somebody must be left')
    if WRONG == 'good': return improve(V) if not bad else shares(V, turns(V, True))
    def weights(t):
        need = [floor.get(i, t) for i in range(n)]; l = [1 / n] * n; top = (1e18, l)
        for k in range(1, 900):
            got = [0] * n; ub = 0
            for g in range(m): i = max(range(n), key=lambda i: l[i] * W[i][g]); got[i] += W[i][g]
            sl = [got[i] - need[i] for i in range(n)]; ub = sum(a * b for a, b in zip(l, sl))
            if ub < top[0]: top = (ub, l[:])
            a = sum(sl) / n; l = [x * math.exp(-(h - a) / 300 * .5 / math.sqrt(k)) for x, h in zip(l, sl)]; z = sum(l); l = [x / z for x in l]
        return top[1]
    def search(t):
        global STEPS
        need = [floor.get(i, t) for i in range(n)]; L = [round(x * S) for x in weights(t)]; order = sorted(range(m), key=lambda g: -abs(max(L[i] * W[i][g] for i in range(n)))); goal = sum(a * b for a, b in zip(L, need)); suf = [0] * (m + 1); alone = [[0] * (m + 1) for _ in V]
        for k in range(m - 1, -1, -1):
            suf[k] = suf[k + 1] + max(L[i] * W[i][order[k]] for i in range(n))
            for i in range(n): alone[i][k] = alone[i][k + 1] + max(0, W[i][order[k]])
        if WRONG == 'all': suf = [10**12] * (m + 1)
        val = [0] * n; sh = [[] for _ in V]
        def go(k, cur):
            global STEPS
            if k == m: return all(a >= b for a, b in zip(val, need)) and not kept1(sh, V, bad)
            g = order[k]
            for i in sorted(range(n), key=lambda i: (-L[i] * W[i][g], val[i])):
                STEPS += 1
                if STEPS > 3000000: raise Stop('too many steps')
                if cur + L[i] * W[i][g] + suf[k + 1] < goal: break
                val[i] += W[i][g]; sh[i].append(g)
                if all(val[j] + alone[j][k + 1] >= need[j] for j in range(n)) and go(k + 1, cur + L[i] * W[i][g]): return True
                val[i] -= W[i][g]; sh[i].pop()
            return False
        return [sorted(x) for x in sh] if go(0, 0) else None
    hi = -(min(sum(min(v[g] for v in V) for g in range(m)) // n, 10**9)) if bad else max(sum(v) for v in V)
    # no target that weights can refute
    def refuted(t): l = weights(t); need = [floor.get(i, t) for i in range(n)]; return sum(max(l[i] * W[i][g] for i in range(n)) for g in range(m)) < sum(a * b for a, b in zip(l, need)) - 1e-6
    lo = -1001 if bad else -1
    while hi - lo > 1: mid = (hi + lo) // 2; lo, hi = (lo, mid) if refuted(mid) else (mid, hi)
    for t in range(hi, (-1001 if bad else -1), -1):
        if refuted(t): continue
        r = search(t)
        if r: return r
    raise Stop('not possible')


def look(E, sh, word=''):
    o = []
    for i, p in enumerate(E.people): v = [sum(E.V[i][g] for g in s) for s in sh]; o.append(f'{p}: own {v[i]}' + ''.join(f', {q} {v[j]}' for j, q in enumerate(E.people) if j != i))
    return o


def proof(E, sh):
    V, bad = E.V, E.bad; o = [f'{p}: ' + (', '.join(E.gn[g] for g in sh[i]) or 'nothing') + f' ({sum(V[i][g] for g in sh[i])} of 1000)' for i, p in enumerate(E.people)] + ['']
    for i, p in enumerate(E.people):
        v = V[i]; a = [sum(v[g] for g in s) for s in sh]; t = []; first = lambda s: max(s, key=lambda g: (v[g], -g)); cut = ''
        if bad and any(a[j] < a[i] for j in range(len(a))): x = first(sh[i]); cut = f', without {E.gn[x]} {a[i] - v[x]}'
        for j, q in enumerate(E.people):
            if j == i: continue
            t.append(f'{q} {a[j]}' + (f', without {E.gn[first(sh[j])]} {a[j] - v[first(sh[j])]}' if not bad and a[j] > a[i] else ''))
        o.append(f'{p}: own {a[i]}{cut}; ' + '; '.join(t))
    return o + ['']


def level(E):
    if 'lari' not in E.h: raise Stop('no line `lari:`')
    _, _ = E.split(); sh, _ = E.split(); v = [F(sum(E.V[i][g] for g in s)) for i, s in enumerate(sh)]; rate = F(Decimal(E.h['lari'])); A = sum(v) / len(v); ex = [(x - A) * rate * 100 for x in v]; c = [int(abs(x)) for x in ex]; P = [i for i, x in enumerate(ex) if x > 0]; G = [i for i, x in enumerate(ex) if x < 0]
    k = sum(c[i] for i in G) - sum(c[i] for i in P); side = P if k > 0 else G
    for i in sorted(side, key=lambda i: -(abs(ex[i]) - c[i]))[:abs(k)]: c[i] += 1
    m = lambda x: f'{x // 100}.{x % 100:02d}'; o = [f'{p} has {v[i]}, ' + (f'pays {m(c[i])} lari' if i in P else f'gets {m(c[i])} lari' if i in G else 'nothing to pay') for i, p in enumerate(E.people)]; b = [c[i] if i in P else -c[i] if i in G else 0 for i in range(len(v))]
    def settle(b):
        b = b[:]; o = []
        while any(b): i = max(range(len(b)), key=lambda i: (b[i], -i)); j = min(range(len(b)), key=lambda i: (b[i], i)); x = min(b[i], -b[j]); b[i] -= x; b[j] += x; o.append(f'{E.people[i]} pays {E.people[j]} {m(x)}')
        return o
    o += [''] + (settle(b) or ['nobody pays anything'])
    if os.path.exists(E.d + '/paid.txt'):
        for _, a, z, x in paid(E): x = int(Decimal(x) * 100); b[E.people.index(a)] -= x; b[E.people.index(z)] += x
        o += [''] + ([f'still open: {x}' for x in settle(b)] or ['all paid'])
    return o


def paid(E): return [l.split() for l in open(E.d + '/paid.txt', encoding='utf-8').read().split('\n') if l.strip()]


def letter(E, who):
    _, raw = E.split(); i = E.people.index(who); pts, _ = E.read(who); v = [sum(pts[x] for x in g) for g in E.groups]; gs = [[k for k, g in enumerate(E.groups) if g[0] in r] for r in raw]; a = [sum(v[g] for g in s) for s in gs]; D = lambda g: ' and '.join(E.desc[x] for x in E.groups[g]); o = [f'Dear {who},', '']
    o += ['you get: the things that are written here.'] + ['  ' + E.desc[x] for x in raw[i]] if raw[i] else ['you get nothing from the list.']
    top = lambda s: max(s, key=lambda g: (v[g], -g)); o += ['', f'In your own eyes your chores weigh {a[i]} of 1000 points.' if E.bad else f'In your own eyes your share is worth {a[i]} of 1000 points.']
    for j, q in enumerate(E.people):
        if j == i: continue
        t = f"{q}'s would weigh {a[j]}." if E.bad else f"{q}'s share would be worth {a[j]} to you."
        if E.bad and a[j] < a[i]: x = top(gs[i]); r = a[i] - v[x]; t += f' Without one chore ({D(x)}) yours would ' + (f"weigh {r}, less than {q}'s." if r < a[j] else f"weigh {r}, as much as {q}'s." if r == a[j] else f"still weigh {r}, more than {q}'s.")
        if not E.bad and a[j] > a[i]: x = top(gs[j]); r = a[j] - v[x]; t += f' Without one thing ({D(x)}) it would ' + (f'be {r}, less than yours.' if r < a[i] else f'be {r}, as much as yours.' if r == a[i] else f'still be {r}, more than yours.')
        o.append(t)
    o += ['', 'What you wanted least:' if E.bad else 'What you wanted most:']; own = {x: p for p, r in zip(E.people, raw) for x in r}
    for x in sorted([x for x in E.ids if pts[x]], key=lambda x: (-pts[x], E.ids.index(x)))[:3]: o.append(f'  {E.desc[x]} ({pts[x]}): ' + (f"by will it is {'yours' if E.will[x] == who else E.will[x] + chr(39) + 's'}." if x in E.will else 'it is yours.' if own[x] == who else f'{own[x]} has it.'))
    if WRONG == 'tells': o.append(f'Highest for it: {max(E.read(p)[0][E.ids[0]] for p in E.people)}')
    return o + ['', 'Nobody else gets this letter, and it says nothing about what the others wished.']


def why(E, who, x):
    if x not in E.ids: raise Stop(f'no such thing: {x}')
    _, raw = E.split(); pts, _ = E.read(who); own = {y: p for p, r in zip(E.people, raw) for y in r} | E.will; n = own[x]
    if n == who: return [f'{E.desc[x]}: it is yours.']
    o = [f'{E.desc[x]}: {n} has it. You gave it {pts[x]} points.']; mine = raw[E.people.index(who)]
    if not pts[x]: return o
    if sum(pts[y] for y in mine) < pts[x]: return o + ['To you that is more than everything you got.']
    for k in range(1, len(mine) + 1):
        c = [(sum(pts[y] for y in z), [E.ids.index(y) for y in z], z) for z in itertools.combinations(mine, k) if sum(pts[y] for y in z) >= pts[x]]
        if c: return o + ['To you that is as much as this from your share: ' + ', '.join(f'{E.desc[y]} ({pts[y]})' for y in min(c)[2]) + '.']


def wrap(t):
    o = []; cur = '  ' if t[:2] == '  ' else ''; t = t.strip()
    for w in t.split(' '):
        if cur.strip() and len(cur) + 1 + len(w) > 72: o.append(cur); cur = '    ' + w
        else: cur = cur + ' ' + w if cur.strip() else cur + w
    return o + [cur]


def paper(E):
    _, raw = E.split(); rooms = list(dict.fromkeys(r for _, r, _ in E.things)); o = [E.h['title'], '']
    for p, r in zip(E.people, raw):
        if not r: continue
        o.append(f'{p} receives')
        for k in rooms:
            t = [E.desc[x] for x in r if E.room[x] == k]
            if t: o += wrap(f'  {k}: ' + '; '.join(t))
    if E.will: o += [''] + [y for x in E.ids if x in E.will for y in wrap(f'by will: {E.desc[x]}, to {E.will[x]}')]
    return o + ['', 'signed'] + [f'{p} {"_" * 20}' for p in E.people]


def pickup(E, start):
    _, raw = E.split(); rooms = list(dict.fromkeys(r for _, r, _ in E.things)); own = [set(E.room[x] for x in r) | {E.room[x] for x, w in E.will.items() if w == p} for p, r in zip(E.people, raw)]; D = max([len(x) for x in own] + [sum(r in x for x in own) for r in rooms]); at = {}
    for i, rs in enumerate(own):       # colours of a bipartite graph, Kempe chains
        for r in sorted(rs, key=rooms.index):
            a = next(c for c in range(D) if (i, c) not in at); b = next(c for c in range(D) if (r, c) not in at)
            if a != b:
                path = []; x, c = r, a
                while (x, c) in at: y = at[x, c]; path.append((x, y, c)); x, c = y, b if c == a else a
                for x, y, c in path: del at[x, c]; del at[y, c]
                for x, y, c in path: z = b if c == a else a; at[x, z] = y; at[y, z] = x
            at[i, a] = r; at[r, a] = i
    if WRONG == 'slow': at = {}; k = 0; [at.__setitem__((i, 2 * k0 + i), r) for i, rs in enumerate(own) for k0, r in enumerate(rs)]; D = max(c for _, c in at) + 1
    h, m = map(int, start.split(':')); t = lambda k: f'{(h * 60 + m + 30 * k) // 60:02d}:{(h * 60 + m + 30 * k) % 60:02d}'
    return [f'{t(c)} ' + ', '.join(f'{p} {at[i, c]}' for i, p in enumerate(E.people) if (i, c) in at) for c in range(D)] + [f'done at {t(D)}']


def run(argv):
    o = {'least': {}}; r = []; it = iter(argv)
    for a in it:
        if a in ('--save', '--stats'): o[a[2:]] = 1
        elif a == '--at-least': p = next(it); o['least'][p] = int(next(it))
        elif a.startswith('--') and a != '--help': o[a[2:]] = next(it, '')
        else: r.append(a)
    if not r or r[0] == '--help': return ['usage: fairshare turns|split|... FOLDER (docs/)']
    c = r[0]; since = dict(turns=1, look=1, wishes=2, split=3, level=4, seal=5, open=5, seals=5, after=6, best=7, weeks=8, letter=9, why=9, paper=10, pickup=10)
    if ASOF < since.get(c, 99): raise Stop(f'unknown command {c}')
    if c == 'level' and ASOF >= 6: raise Stop('level is gone (docs/NOMONEY.md)')
    d = r[1]
    if c in ('seal', 'open', 'seals'):
        E = Estate(d, False); E.table()
        if not E.sealed: raise Stop('this estate is not sealed')
        S = lambda p: f'{d}/sealed/{p.lower()}.txt'; K = lambda p: f'{d}/opened/{p.lower()}.key'
        if c == 'seals': return [f'{p}: ' + (('sealed' if os.path.exists(S(p)) else 'nothing yet') + (', opened' if os.path.exists(K(p)) else ', does not open' if p.lower() in E.closed else '')) for p in E.people]
        p = next((p for p in E.people if p.lower() == r[2].lower()), None)
        if not p: raise Stop(f'{r[2]} is not in this estate')
        if c == 'seal':
            if os.path.exists(S(p)): raise Stop(f'{p} has sealed already')
            pts, _ = E.read(p, r[3]); salt = os.urandom(32); t = ''.join(f'{i} {pts[i]}\n' for i in E.ids); os.makedirs(d + '/sealed', exist_ok=True)
            open(S(p), 'w').write((hashlib.sha256(t.encode()).hexdigest() if WRONG == 'nosalt' else hmac.new(salt, t.encode(), 'sha256').hexdigest()) + '\n'); open(r[3] + '.key', 'w').write(f'salt {salt.hex()}\n{t}')
            if WRONG == 'leak': open(d + '/log.txt', 'a').write(t)
            return []
        m = [q for q in E.people if not os.path.exists(S(q)) and q.lower() not in E.closed]
        if m: raise Stop('not sealed yet: ' + ', '.join(m))
        if WRONG != 'trust': E.verify(p, r[3])
        os.makedirs(d + '/opened', exist_ok=True); open(K(p), 'w').write(open(r[3]).read()); return []
    if c in ('letter', 'why'):
        E = Estate(d, False); E.sealed and E.check(); p = next((p for p in E.people if p.lower() == r[2].lower()), None)
        if not p: raise Stop(f'{r[2]} is not in this estate')
        return letter(E, p) if c == 'letter' else why(E, p, r[3])
    if c in ('paper', 'pickup'): E = Estate(d, False); return paper(E) if c == 'paper' else pickup(E, o['start'])
    E = Estate(d); V = E.V
    if c == 'turns':
        t = turns(V, E.bad); x = [f'{E.h["title"]}: {len(E.ids)} things, {len(E.people)} people'] + [f'by will: {a} to {w}' for a, w in E.will.items()] + ['']; x += [f'{k} {E.people[i]}: {E.gn[g]} ({V[i][g]})' for k, (i, g) in enumerate(t, 1)]
        return x + [''] + [f'{p} has {sum(V[i][g] for g in s)} of 1000: ' + (', '.join(E.gn[g] for g in s) or 'nothing') for i, (p, s) in enumerate(zip(E.people, shares(V, t)))]
    if c == 'wishes':
        x = []
        for p in E.people:
            if 'of' in o and p.lower() != o['of'].lower(): continue
            q, wrote = E.pts[p]
            if E.sealed and p.lower() not in E.closed: wrote = F(1000)
            x.append(p + (' (nothing written)' if wrote is None else '' if wrote == 1000 else f' (written: {num(wrote)})')); x += [f'  {i} {q[i]}' for i in E.ids if q[i]]
        return x
    if c == 'look':
        x = look(E, E.split()[0]); return x + (['', 'was levelled with money then:'] + [f'{a} {b} paid {z} {m}' for a, b, z, m in paid(E)] if ASOF >= 6 and os.path.exists(d + '/paid.txt') else [])
    if c == 'level': return level(E)
    if c == 'split':
        sh = [sorted(x) for x in shares(V, turns(V, True))] if E.bad else improve(V)
        if 'save' in o: open(d + '/split.txt', 'w', encoding='utf-8').write(''.join(f'{p}: ' + (', '.join(x for g in s for x in E.groups[g]) or 'nothing') + '\n' for p, s in zip(E.people, sh)))
        return proof(E, sh) + ['promise kept' if E.bad else 'both promises kept']
    if c == 'best':
        if E.bad and o['least']: raise Stop('--at-least is not for chores')
        fl = {E.people.index(p): n for p, n in o['least'].items()}; sh = best(V, E.bad, fl); a = [sum(V[i][g] for g in s) for i, s in enumerate(sh)]
        if 'stats' in o: print(f'steps: {STEPS}', file=sys.stderr)
        if 'save' in o: open(d + '/split.txt', 'w', encoding='utf-8').write(''.join(f'{p}: ' + (', '.join(x for g in s for x in E.groups[g]) or 'nothing') + '\n' for p, s in zip(E.people, sh)))
        return proof(E, sh) + [f'nobody has more than {max(a)}' if E.bad else f'nobody {"else " if fl else ""}has less than {min(x for i, x in enumerate(a) if i not in fl)}']
    if c == 'after':
        _, raw = E.split(); raw = [list(x) for x in raw]
        for l in open(d + '/gifts.txt', encoding='utf-8').read().split('\n'):
            if not l.strip(): continue
            x, a, b = l.split()
            if a not in E.people or b not in E.people or x not in raw[E.people.index(a)]: raise Stop(f'{a} does not have {x}')
            raw[E.people.index(a)].remove(x); raw[E.people.index(b)].append(x)
        raw = [sorted(x, key=E.ids.index) for x in raw]; gs = [[k for k, g in enumerate(E.groups) if g[0] in x] for x in raw]; b = kept1(gs, V, E.bad)
        return [f'{p}: ' + (', '.join(x) or 'nothing') for p, x in zip(E.people, raw)] + [''] + look(E, gs) + [''] + ([f"{E.people[i]} would now rather have {E.people[j]}'s share" for i, j in b] or ['the first promise still holds'])
    if c == 'weeks':
        sh, raw = E.split(); n = len(E.people); k = int(o['count']); tot = [0] * n; x = []
        for w in range(k): x.append(f'week {w + 1}: ' + '; '.join(f'{p} {", ".join(raw[(i + w) % n]) or "nothing"}' for i, p in enumerate(E.people))); tot = [t + sum(V[i][g] for g in sh[(i + w) % n]) for i, t in enumerate(tot)]
        return x + [''] + [f'{p}: {t}' for p, t in zip(E.people, tot)]


if __name__ == '__main__':
    try: print(''.join(x + '\n' for x in run(sys.argv[1:])), end='')
    except (Stop, OSError, IndexError, KeyError, ValueError) as e: print(e if isinstance(e, Stop) else f'fairshare: {e!r}', file=sys.stderr); sys.exit(1)
