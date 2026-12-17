"""Reference model of punchroom: python3 punchref.py COMMAND ...   (env REF_STAGE, REF_BUG)"""
import sys, os, re, random, itertools, unicodedata
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG') or ''
class Fail(Exception): pass
ROWS = ['12', '11', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']; BIT = {r: 1 << (11 - i) for i, r in enumerate(ROWS)}
def H(*r): return sum(BIT[str(x)] for x in r)
OFFICE = {' ': 0, **{str(d): H(d) for d in range(10)}, **{c: H(12, i + 1) for i, c in enumerate('ABCDEFGHI')}, **{c: H(11, i + 1) for i, c in enumerate('JKLMNOPQR')}, **{c: H(0, i + 2) for i, c in enumerate('STUVWXYZ')},
          '&': H(12), '-': H(11), '/': H(0, 1), '{': H(12, 0), '}': H(11, 0), '.': H(12, 3, 8), '$': H(11, 3, 8), ',': H(0, 3, 8), '#': H(3, 8), '<': H(12, 4, 8), '*': H(11, 4, 8), '%': H(0, 4, 8), '@': H(4, 8)}
SWAP = {'&': '+', '#': '=', '@': "'", '%': '(', '<': ')'}; ENG = {SWAP.get(c, c): h for c, h in OFFICE.items()}; CODE = OFFICE; CHAR = {h: c for c, h in CODE.items()}
def setcode(n):
    global CODE, CHAR
    if n not in ('office', 'engineers'): raise Fail(f'I do not know the code {n}')
    CODE = OFFICE if n == 'office' else ENG; CHAR = {h: c for c, h in CODE.items()}
def ch(h): return CHAR.get(h, '?')
def names(h): return '-'.join(r for r in ROWS if h & BIT[r])
def lines(f):
    try: return open(f, encoding='utf-8').read().split('\n')
    except (OSError, UnicodeDecodeError): raise Fail(f'cannot read {f}')
def load(f):
    L = lines(f); D = []
    if L and L[-1] == '': L.pop()
    if f.endswith('.holes') and STAGE >= 6:
        for n, l in enumerate(L, 1):
            if not l.strip(): continue
            if not re.fullmatch('[0-9a-fA-F]{240}', l.strip()): raise Fail(f'{f}:{n}: not 240 characters 0 to F')
            l = l.strip(); c = [int(l[i:i + 3], 16) for i in range(0, 240, 3)]; D.append([h if h in CHAR or BUG != 'lossy' else 0 for h in c])
        return D
    for n, l in enumerate(L, 1):
        l = l.rstrip(' ')
        for i, c in enumerate(l.upper() if len(l.upper()) == len(l) else l):
            if i == 80: raise Fail(f'{f}:{n}:81: there is no such column')
            if c not in CODE: raise Fail(f'{f}:{n}:{i + 1}: {c} ' + (f'is {"office" if CODE is ENG else "engineers"}' if STAGE >= 6 and c in (OFFICE if CODE is ENG else ENG) else 'is not a character of a card'))
        D.append([CODE[c] for c in l.upper()] + [0] * (80 - len(l)))
    return D
def text(D, f):
    if f.endswith('.holes') and STAGE >= 6: return ''.join(''.join(f'{h:03x}' for h in c) + '\n' for c in D)
    for n, c in enumerate(D, 1):
        for i, h in enumerate(c, 1):
            if h not in CHAR: raise Fail(f'card {n} column {i}: {names(h)} is not a character')
    return ''.join(''.join(CHAR[h] for h in c).rstrip() + '\n' for c in D)
def save(D, f): t = text(D, f); open(f, 'w', encoding='utf-8').write(t)
def field(t):
    m = re.fullmatch(r'(\d+)(?:-(\d+))?', t or ''); a, b = (int(m[1]), int(m[2] or m[1])) if m else (0, 0)
    if not 1 <= a <= b <= 80: raise Fail(f'{t} is not a field')
    return a, b
# ---------- keypunch
def punch(data, lay, number):
    F = []; used = set(range(73, 81)) if number else set()
    for n, l in enumerate(lines(lay), 1):
        if not l.strip(): continue
        m = re.fullmatch(r'(\d+)(?:-(\d+))? (\S+)(?: (number|signed))?', l.strip())
        if not m: raise Fail(f'{lay}:{n}: I cannot read this')
        a, b = int(m[1]), int(m[2] or m[1])
        if not 1 <= a <= b <= 80: raise Fail(f'{lay}:{n}: a card has no such column')
        if used & set(range(a, b + 1)): raise Fail(f'{lay}:{n}: columns used twice')
        used |= set(range(a, b + 1)); F.append((a, b, m[4]))
    D = []
    L = lines(data); L = L[:-1] if L[-1] == '' else L
    for n, l in enumerate(L, 1):
        P = l.split(','); c = [0] * 80
        def bad(w): raise Fail(f'{data}:{n}: {w}')
        if len(P) != len(F): bad(f'{len(P)} things, the layout has {len(F)}')
        for (a, b, k), v in zip(F, P):
            v = v.strip().upper(); w = b - a + 1
            if not v: continue
            if k:
                m = re.fullmatch(r'(-?)(\d+)' if k == 'signed' else r'()(\d+)', v)
                if not m: bad(f'{v} is not a number')
                q = m[2].zfill(w) if len(m[2]) <= w else m[2]; neg = m[1] and int(m[2])
            else: q = v; neg = False
            if len(q) > w: bad(f'{v} is too long')
            for x in q:
                if x not in CODE: bad(f'{x} is not a character of a card')
            for i, x in enumerate(q): c[a - 1 + i] = CODE[x]
            if neg: c[b - 1] |= BIT['11']
        if number: c[72:] = [CODE[x] for x in f'{len(D) * 10 + 10:08}']
        D.append(c)
    return D
def show(D, n):
    if not 1 <= n <= len(D): raise Fail(f'there is no card {n}')
    c = D[n - 1]; o = [f'card {n} of {len(D)}', ('   ' + ''.join(map(ch, c))).rstrip()]
    return '\n'.join(o + [f'{r:>2} ' + ''.join('O' if h & BIT[r] else '.' for h in c) for r in ROWS]) + '\n'
def readpic(f):
    L = lines(f); D = []; i = 0
    while i < len(L):
        if not L[i].strip(): i += 1; continue
        c = [0] * 80
        if i + 14 > len(L): raise Fail(f'{f}:{len(L)}: half a picture')
        for k, r in enumerate(ROWS):
            m = re.fullmatch(r'\s*(\d+) ([O.]{80})\s*', L[i + 2 + k])
            if not m or m[1] != r: raise Fail(f'{f}:{i + 3 + k}: row {r} is expected')
            for j, x in enumerate(m[2]): c[j] |= BIT[r] if x == 'O' else 0
        D.append(c); i += 14
    return D
# ---------- shop
class Shop:
    def __init__(s): s.name = ''; s.sorter = dict(speed=650, gather=1); s.tab = dict(print=120, counters=10, wheels=8, selectors=8, positions=10, minus='CR'); s.other = dict(speed=100)
def shop(f):
    s = Shop()
    if not f: return s
    s.name = os.path.basename(f); first = True
    for n, l in enumerate(lines(f), 1):
        l = l.strip()
        if l.startswith('#'):
            if first: s.name = l[1:].strip(); first = False
            continue
        if not l: continue
        w = l.split(); d = {'sorter': s.sorter, 'tabulator': s.tab, 'other': s.other}.get(w[0], {})
        if len(w) != 3 or w[1] not in d: raise Fail(f'{f}:{n}: I cannot read this')
        if w[1] == 'minus':
            if len(w[2]) > 4 or any(c not in OFFICE for c in w[2]): raise Fail(f'{f}:{n}: not a minus')
            d['minus'] = w[2]
        elif not re.fullmatch('[1-9][0-9]{0,2}', w[2]): raise Fail(f'{f}:{n}: not a number from 1 to 999')
        else: d[w[1]] = int(w[2])
    return s
# ---------- sorter
def digit(h):
    for d in range(9, -1, -1):
        if h & BIT[str(d)]: return str(d)
    return 'R'
def zone(h):
    for z in ('0', '11', '12'):
        if h & BIT[z]: return z
    return 'R'
PICK = {digit: ['R'] + list('0123456789'), zone: ['R', '12', '11', '0']}
def onepass(D, col, f):
    P = {}
    for c in D: P.setdefault(f(c[col - 1]), []).append(c)
    return P
def sortfield(D, a, b, letters, S, say=None):
    n = t = 0
    for col in (range(a, b + 1) if BUG == 'firstcolumn' else range(b, a - 1, -1)):
        for f in (digit, zone) if letters else (digit,):
            P = onepass(D, col, f); D = [c for k in PICK[f] if k in P for c in (P[k][::-1] if BUG == 'unstable' else P[k])]; n += 1; t += -(-len(D) // S.sorter['speed']) + S.sorter['gather']
            if say is not None: say.append(f'column {col}{" zone" if f is zone else ""}: ' + ', '.join(f'{k} {len(P[k])}' for k in PICK[f] if k in P))
    if say is not None: say.append(f'{n} passes, {n * len(D)} cards, {t} minutes')
    return D, t
def fkey(c, a, b): return [-1 if d == 'R' else int(d) for d in (digit(h) for h in c[a - 1:b])]
def merge(A, B, a, b, na, nb):
    for D, n in ((A, na), (B, nb)):
        for i in range(1, len(D)):
            if fkey(D[i], a, b) < fkey(D[i - 1], a, b): raise Fail(f'{n}: card {i + 1} is out of order')
    o = []; i = j = 0
    while i < len(A) or j < len(B):
        if j == len(B) or i < len(A) and fkey(A[i], a, b) <= fkey(B[j], a, b): o.append(A[i]); i += 1
        else: o.append(B[j]); j += 1
    return o
# ---------- board
GIVE = ['card', 'x', 'emit', 'total', 'cr']; TAKE = ['print', 'counter', 'minor', 'major']; SEL = ['common', 'normal', 'transferred']; MOM = ['minor', 'major', 'final']
class Board: pass
class Lines(Fail): pass
def hubs(side, S, what=False):
    """-> list of hubs; hub = (kind, number, position) or a str with what is wrong"""
    m = re.fullmatch(r'(card|x|print|pickup|minus|minor|major) (\d+)(?:-(\d+))?', side); T = S.tab
    if m:
        k = m[1]
        if k in ('minus', 'minor', 'major') and STAGE < 5: return None
        top = dict(card=80, x=80, print=T['print'], pickup=T['selectors'], minus=T['counters'], minor=10, major=10)[k]; a, b = int(m[2]), int(m[3] or m[2])
        if b < a: return None
        for i in range(a, b + 1):
            if not 1 <= i <= top: return (f'{k} {i}', top)
        return [(k, i, 0) for i in range(a, b + 1)]
    m = re.fullmatch(r'emit (\S)', side)
    if m: return [('emit', ord(m[1]), 0)] if m[1].upper() in CODE else None
    m = re.fullmatch(r'(common|normal|transferred|counter|total|cr) (\d+)\.(\d+)(?:-(\d+))?', side)
    if m:
        k, n, a = m[1], int(m[2]), int(m[3]); b = int(m[4] or a)
        if k not in SEL and STAGE < 5 or b < a: return None
        top, wid = (T['selectors'], T['positions']) if k in SEL else (T['counters'], len(T['minus']) if k == 'cr' else T['wheels'])
        for i in range(a, b + 1):
            if not 1 <= n <= top: return (f'{k} {n}.{i}', top)
            if not 1 <= i <= wid: return (f'{k} {n}.{i}', wid)
        return [(k, n, i) for i in range(a, b + 1)]
def hname(h): return f'emit {chr(h[1])}' if h[0] == 'emit' else f'{h[0]} {h[1]}' + (f'.{h[2]}' if h[2] else '')
def okey(h): return ((GIVE + TAKE).index(h[0]), h[1], h[2])
def board(f, S):
    B = Board(); B.S = S; B.wires = []; B.at = {}; B.keep = set(); B.tabulate = False; bad = []
    for n, l in enumerate(lines(f), 1):
        l = ' '.join(l.split())
        if not l or l[0] == '#': continue
        m = re.fullmatch(r'counter (\d+) at (minor|major|final)( keep)?', l)
        if m and STAGE >= 5:
            c = int(m[1])
            if not 1 <= c <= S.tab['counters']: bad.append(f'{n}: no such hub: counter {c}')
            elif c in B.at: bad.append(f'{n}: I cannot read this')
            else: B.at[c] = m[2]; m[3] and B.keep.add(c)
            continue
        if l == 'tabulate' and STAGE >= 5: B.tabulate = True; continue
        P = l.split(' -> '); s = [hubs(p, S) for p in P] if len(P) == 2 else [None]
        if None in s: bad.append(f"{n}: I can't read this"); continue
        w = next((q for q in s if isinstance(q, tuple)), None)
        if w: bad.append(f'{n}: no such hub: {w[0]}'); continue
        a, b = s
        if len(a) == 1: a = a * len(b)
        if len(a) != len(b): bad.append(f'{n}: {len(a)} hubs to {len(b)}'); continue
        B.wires += zip(a, b)
    if bad: raise Lines('\n'.join(b.replace('I cannot', "I can't") for b in bad))
    B.hubs = {h for w in B.wires for h in w}; electric(B); return B
def comps(B, edges, extra=()):
    p = {h: h for h in B.hubs}
    def g(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for a, b in itertools.chain(edges, extra): p[g(a)] = g(b)
    return g
def electric(B):
    bad = []; g = comps(B, B.wires); C0 = {}
    for h in B.hubs: C0.setdefault(g(h), set()).add(h)
    B.pick = {}; B.minus = {}
    for k in ('pickup', 'minus'):
        for h in sorted(x for x in B.hubs if x[0] == k):
            q = [x for x in C0[g(h)] if x[0] in GIVE]
            if len(q) != 1 or q[0][0] != 'x': bad.append(f'{hname(h)} wants one x and nothing else')
            else: (B.pick if k == 'pickup' else B.minus)[h[1]] = q[0][1]
    if bad: raise Lines('\n'.join(bad))
    xs = sorted(set(B.pick.values())); sel = sorted({(h[1], h[2]) for h in B.hubs if h[0] in SEL}); B.hubs |= {(k, n, p) for n, p in sel for k in SEL}; meet = {}; got = set(); reach = set(); B.net = {}
    states = [('card', s) for r in range(len(xs) + 1) for s in itertools.combinations(xs, r)] + ([(m, ()) for m in MOM] if STAGE >= 5 else [])
    if BUG == 'alloff': states = [s for s in states if not s[1]]
    free = BUG == 'independent'  # two selectors with the same x differ
    if free: states = [('card', s) for r in range(len(B.pick) + 1) for s in itertools.combinations(sorted(B.pick), r)] + states[2 ** len(xs):]
    for st in states:
        m, on = st; ex = [(('common', n, p), ('transferred' if n in B.pick and (n if free else B.pick[n]) in on else 'normal', n, p)) for n, p in sel]; g = comps(B, B.wires, ex); C = {}
        for h in B.hubs: C.setdefault(g(h), []).append(h)
        net = {}
        for q in C.values():
            E = sorted((h for h in q if h[0] in GIVE and (h[0] in ('card', 'x', 'emit') if m == 'card' else h[0] in ('total', 'cr') and B.at.get(h[1]) == m)), key=okey); N = [h for h in q if h[0] in TAKE or h[0] in ('pickup', 'minus')]
            for a, b in itertools.combinations(E, 2): meet.setdefault((a, b), 'when ' + (m if m != 'card' else ', '.join(f'x {x}' for x in (sorted({B.pick[n] for n in on}) if free else on)) or 'no x'))
            if m != 'card': N = [h for h in N if h[0] == 'print']
            if E: got |= set(N)
            if N: reach |= set(E)
            for h in N:
                if E: net[h] = E[0]
        if free and m == 'card' and {n for n in B.pick if B.pick[n] in {B.pick[q] for q in on}} == set(on): B.net['card', tuple(sorted({B.pick[n] for n in on}))] = net
        if not free or m != 'card': B.net[st] = net
    bad += [f'two givers: {hname(a)} and {hname(b)} {w}' for (a, b), w in sorted(meet.items(), key=lambda x: (okey(x[0][0]), okey(x[0][1])))]
    cdone = set(); cg = {h[1] for h in got if h[0] == 'counter'}
    for h in sorted((h for h in B.hubs if h[0] in TAKE), key=okey):
        if h in got: continue
        if h[0] == 'counter':
            if h[1] in cg or h[1] in cdone: continue
            cdone.add(h[1]); bad.append(f'nothing arrives: counter {h[1]}')
        else: bad.append(f'nothing arrives: {hname(h)}')
    bad += [f'goes nowhere: {hname(h)}' for h in sorted((h for h in B.hubs if h[0] in GIVE and h not in reach and not (h[0] in ('total', 'cr') and h[1] not in B.at)), key=okey)]
    used = {h[1] for h in B.hubs if h[0] in ('counter', 'total', 'cr', 'minus')}; takes = {h[1] for h in B.hubs if h[0] == 'counter'}
    for c in sorted(used | set(B.at)):
        if c not in B.at: bad.append(f'counter {c} is never printed')
        elif c not in takes: bad.append(f'counter {c} is printed and takes nothing')
    if bad: raise Lines('\n'.join(bad))
# ---------- tabulator
class Tab:
    """state: wheels, previous card, last line, lines, totals"""
    passed = 0
    def __init__(t, B, D):
        t.B, t.D = B, D; T = B.S.tab; t.w = T['wheels']; t.top = 10 ** t.w - 1; t.c = {c: 0 for c in sorted(B.at)}; t.k = 0; t.last = ''; t.n = t.tot = 0; t.ended = False; t.xs = sorted(set(B.pick.values())); t.out = None; t.clr = {c: 0 for c in B.at}
        t.lv = {m: [h for h in B.hubs if h[0] == m] for m in ('minor', 'major')}; t.src = B.net[('card', ())]
    def save(t): return dict(t.c), t.k, t.last, t.n, t.tot, t.ended, dict(t.clr)
    def put(t, s): c, t.k, t.last, t.n, t.tot, t.ended, r = s; t.c = dict(c); t.clr = dict(r)
    def emit(t, P, total):
        l = ''.join(P.get(i, ' ') for i in range(1, max(P, default=0) + 1)).rstrip(); t.last = l; t.n += 1; t.tot += total
        if t.out is not None: t.out.append((l, total, t.k))
    def value(t, c):
        v = t.c[c]; neg = v // 10 ** (t.w - 1) == 9; return (t.top - v if neg else v), neg
    def total(t, m):
        C = [c for c in t.c if t.B.at[c] == m]
        if not C: return
        P = {}; S = {}
        for c in C: v, neg = t.value(c); s = str(v).rjust(t.w); S[c] = s, neg
        for h, e in t.B.net[(m, ())].items():
            s, neg = S[e[1]]; q = s[e[2] - 1] if e[0] == 'total' else (t.B.S.tab['minus'][e[2] - 1] if neg else ' ')
            if q != ' ': P[h[1]] = q
        t.emit(P, 1)
        for c in C:
            if c not in t.B.keep: t.c[c] = 0; t.clr[c] = t.k
    def net(t, c): on = tuple(x for x in t.xs if c[x - 1] & BIT['11']); return t.B.net[('card', on)]
    def breaks(t, c, prev):
        mj = any(t.hole(c, h) != t.hole(prev, h) for h in t.lv['major']); mi = any(t.hole(c, h) != t.hole(prev, h) for h in t.lv['minor']); return mi or mj, mj
    def hole(t, c, h): e = t.net(c).get(h); return 0 if e is None else t.give(c, e)
    def give(t, c, e): return c[e[1] - 1] if e[0] == 'card' else (c[e[1] - 1] & BIT['11']) if e[0] == 'x' else CODE[chr(e[1]).upper()]
    def amounts(t, c):
        o = {}
        for h, e in t.net(c).items():
            if h[0] == 'counter':
                d = digit(t.give(c, e)); o[h[1]] = o.get(h[1], 0) + (0 if d == 'R' else int(d)) * 10 ** (t.w - h[2])
        return {k: (v, k in t.B.minus and bool(c[t.B.minus[k] - 1] & BIT['11'])) for k, v in o.items()}
    def step(t):
        """one card"""
        c = t.D[t.k]
        if t.k:
            mi, mj = t.breaks(c, t.D[t.k - 1])
            if mi: t.total('minor')
            if mj: t.total('major')
        Tab.passed += 1; t.k += 1
        for k, (v, neg) in t.amounts(c).items():
            if k not in t.c: continue
            if BUG == 'python': t.c[k] = (t.c[k] + (-v if neg else v)) % (t.top + 1); continue
            q = t.c[k] + (t.top - v if neg else v)
            if q > t.top: q = q - t.top - 1 + (BUG != 'nocarry')
            t.c[k] = q
        if not t.B.tabulate:
            P = {}
            for h, e in t.net(c).items():
                if h[0] == 'print':
                    q = t.give(c, e); s = ch(q)
                    if s != ' ': P[h[1]] = s
            t.emit(P, 0)
    def end(t):
        if t.ended: return
        t.ended = True
        if t.D:
            for m in MOM: t.total(m)
def listing(B, D):
    t = Tab(B, D); t.out = []
    for _ in D: t.step()
    t.end(); return t
# ---------- desk
def desk(B, D, keys, paper, stats, kf):
    t = Tab(B, D); N = len(D); t.out = None; snaps = {0: t.save()}; win = {}; o = []; info = None; gap = max(64, N // 90)
    def at(k):
        if t.k == k and not t.ended: return
        if k in win and BUG != 'restart': t.put(win[k]); return
        if k in snaps and BUG != 'restart': t.put(snaps[k]); return
        b = max(x for x in snaps if x <= k)
        if BUG == 'restart': b = 0
        if not (not t.ended and b <= t.k <= k and BUG != 'restart'): t.put(snaps[b])
        if len(win) > 4 * gap: win.clear()
        while t.k < k:
            t.step(); win[t.k] = t.save()
            if len(win) > 4 * gap: win.pop(next(iter(win)))
            if t.k % gap == 0: snaps[t.k] = t.save()
    def end(): at(N); t.end()
    def place():
        o.append(f'after the end of {N}' if t.ended else f'after card {t.k} of {N}'); o.extend(f'counter {c} {v:0{t.w}}' for c, v in t.c.items()); o.append(f'paper: {t.last}'.rstrip())
    for n, l in enumerate(lines(kf), 1):
        w = l.split()
        if not w: continue
        num = int(w[1]) if len(w) == 2 and w[1].isdigit() else 1 if len(w) == 1 else None
        if w[0] in ('on', 'back', 'to') and num is not None and not (w[0] == 'to' and len(w) == 1):
            if w[0] == 'on': end() if t.k + num > N else at(t.k + num)
            elif w[0] == 'back':
                k = N - (num - 1) if t.ended and BUG != 'backend' else t.k - num; at(max(0, k))
            elif num > N: end()
            else: at(num)
        elif l.strip() == 'end': end()
        elif l.strip() == 'wrong' and paper is not None:
            me = t.save(); t2 = Tab(B, D); t2.out = []
            for _ in D:
                t2.step()
                if t2.k % gap == 0: snaps.setdefault(t2.k, t2.save())
            t2.end(); P = lines(paper); P = [x.rstrip() for x in (P[:-1] if P[-1] == '' else P)]; M = t2.out; info = None
            if len(P) != len(M): o.append(f'the paper has {len(P)} lines, the machine {len(M)}')
            else:
                q = next((i for i, (x, tt, k) in enumerate(M) if tt and x != P[i]), None)
                if q is None: o.append('the paper is right')
                else: o += [f'total {sum(x[1] for x in M[:q + 1])}, line {q + 1}', f'  paper   {P[q]}'.rstrip(), f'  machine {M[q][0]}'.rstrip()]; info = (q, M[q], P[q], M); at(M[q][2] if BUG != 'nextcard' else min(N, M[q][2] + 1))
        elif l.strip() == 'suspects': o += suspects(t, info) if info else ['say wrong first']; continue
        else: raise Fail(f'{kf}:{n}: I cannot read this')
        place()
    if stats: print(f'passed {Tab.passed} cards', file=sys.stderr)
    return '\n'.join(o) + '\n'
def suspects(t, info):
    q, (line, _, k), pl, M = info; B = t.B; t2 = Tab(B, t.D); P0 = Tab.passed
    # which moment is this line: replay
    rec = []; orig = t2.total
    def tot(m):
        C = [c for c in t2.c if B.at[c] == m]
        if C: rec.append((t2.n, m, {c: t2.clr[c] for c in C}, {c: t2.value(c) for c in C}))
        orig(m)
    t2.total = tot
    for _ in range(k): t2.step()
    if k == len(t.D): t2.end()
    else: t2.step()
    Tab.passed = P0 + 0
    n, m, clr, val = next(r for r in rec if r[0] == q); pl = pl.ljust(B.S.tab['print']); net = B.net[(m, ())]; mark = B.S.tab['minus']
    for c in sorted(clr):
        ds = {e[2]: pl[h[1] - 1] for h, e in net.items() if e[0] == 'total' and e[1] == c}; s = ''.join(ds[i] for i in sorted(ds)).strip(); cr = any(e[0] == 'cr' and e[1] == c and pl[h[1] - 1] == mark[e[2] - 1] for h, e in net.items())
        if not s.isdigit(): continue
        pv = -int(s) if cr else int(s); v, neg = val[c]; D = pv - (-v if neg else v)
        if D == 0: continue
        o = []
        for i in range(clr[c], k):
            a = t.amounts(t.D[i]).get(c)
            if not a or not a[0]: continue
            v, neg = a; A = -v if neg else v; p = f'card {i + 1}: '
            if -A == D: o.append(p + f'left out on paper, {v}')
            if A == D: o.append(p + f'twice on paper, {v}')
            if -2 * A == D: o.append(p + f'a minus {"lost" if neg else "too many"} on paper, {v}')
            d = str(v)
            for j in range(len(d) - 1):
                w = int(d[:j] + d[j + 1] + d[j] + d[j + 2:])
                if w != v and (-w if neg else w) - A == D: o.append(p + f'{w} for {v}')
        return o or ['no single card']
    return ['no single card']
# ---------- souvenir
LET = {'ø': 'O', 'ł': 'L', 'đ': 'D', 'ı': 'I', 'ß': 'SS', 'æ': 'AE', 'œ': 'OE', 'þ': 'TH', 'ð': 'D'}
def souvenir(name):
    t = ''
    for c in unicodedata.normalize('NFC', name):
        c = LET.get(c.lower(), c)
        for x in unicodedata.normalize('NFD', c):
            if unicodedata.combining(x) or x in "'’‘ʼ": continue
            t += '-' if x in '–—‐' else x.upper()
    if not t.strip() or any(x not in OFFICE for x in t): raise Fail('ask how she writes it on a form')
    t = t[:80]; o = ['<svg xmlns="http://www.w3.org/2000/svg" width="7.375in" height="3.25in" viewBox="0 0 7375 3250">', '<path d="M250 0 L7375 0 L7375 3250 L0 3250 L0 433 Z" fill="#f3e6c4" stroke="#888" stroke-width="6"/>']
    for i in range(80):
        x = 251 + 87 * i; h = OFFICE[t[i]] if i < len(t) else 0
        if h: o.append(f'<text class="top" x="{x}" y="150" font-size="110" text-anchor="middle">{t[i].replace("&", "&amp;").replace("<", "&lt;")}</text>')
        for k, r in enumerate(ROWS):
            y = 250 + 250 * k
            if h & BIT[r]: o.append(f'<rect class="hole" x="{x - 27.5}" y="{y - 62.5}" width="55" height="125" fill="#222"/>')
            elif k > 1: o.append(f'<text class="digit" x="{x}" y="{y + 35}" font-size="90" fill="#999" text-anchor="middle">{r}</text>')
    return '\n'.join(o + ['</svg>']) + '\n'
# ---------- job
def job(f, S):
    d = os.path.dirname(f); J = []; live = {}; gone = {}
    for n, l in enumerate(lines(f), 1):
        l = ' '.join(l.split())
        def bad(w): raise Fail(f'{f}:{n}: {w}')
        if not l or l[0] == '#': continue
        def need(x):
            if x in gone: bad(f'{x} was merged in line {gone[x]}')
            if x not in live: bad(f'there is no {x}')
        def new(x):
            if x in live or x in gone: bad(f'{x} is there already')
        def fld(t):
            try: return field(t)
            except Fail as e: bad(str(e))
        m = re.fullmatch(r'(\w+) = deck (\S+)', l)
        if m:
            new(m[1]); p = os.path.join(d, m[2])
            if not os.path.exists(p): bad(f'there is no file {m[2]}')
            live[m[1]] = load(p); J.append(dict(n=n, k='deck', out=[m[1]], use=[], D=live[m[1]])); continue
        m = re.fullmatch(r'sort (\w+) (\S+)( letters)?', l)
        if m: need(m[1]); J.append(dict(n=n, k='sort', mc='sorter', use=[m[1]], out=[], f=fld(m[2]), l=bool(m[3]))); continue
        m = re.fullmatch(r'(\w+) = copy (\w+)', l)
        if m: need(m[2]); new(m[1]); live[m[1]] = 1; J.append(dict(n=n, k='copy', mc='reproducer', use=[m[2]], out=[m[1]])); continue
        m = re.fullmatch(r'(\w+) = merge (\w+) (\w+) (\S+)', l)
        if m:
            need(m[2]); need(m[3]); new(m[1])
            if m[2] == m[3]: bad('a deck cannot be merged with itself')
            J.append(dict(n=n, k='merge', mc='collator', use=[m[2], m[3]], out=[m[1]], f=fld(m[4]))); live[m[1]] = 1
            for x in (m[2], m[3]): live.pop(x); gone[x] = n
            continue
        m = re.fullmatch(r'tab (\w+) (\S+) -> (\S+)', l)
        if m:
            need(m[1]); p = os.path.join(d, m[2])
            if not os.path.exists(p): bad(f'there is no file {m[2]}')
            try: B = board(p, S)
            except Lines as e: bad('the board is not good: ' + str(e).split('\n')[0])
            J.append(dict(n=n, k='tab', mc='tabulator', use=[m[1]], out=[], B=B, to=m[3])); continue
        m = re.fullmatch(r'keep (\w+) -> (\S+)', l)
        if m: need(m[1]); J.append(dict(n=n, k='keep', use=[m[1]], out=[], to=m[2])); continue
        bad("I can't read this")
    return J
def runjob(f, shopt, seed, jam, out, S):
    J = job(f, S); M = []
    for p in shopt:
        for i in range(p[1]): M.append((p[0], i + 1))
    for j in J:
        if 'mc' in j and not any(m[0] == j['mc'] for m in M): raise Fail(f'there is no {j["mc"]}')
    r = random.Random(f'job{seed}'); R = {}; done = set(); files = {}; log = []; now = 0; busy = {}; jams = {}; todo = [j for j in J]
    # a line waits for every earlier line that changes or uses its trays in a way that matters
    ch_ = lambda j: set(j['out']) | (set(j['use']) if j['k'] in ('sort', 'merge') else set()); dep = {j['n']: {i['n'] for i in J if i['n'] < j['n'] and (ch_(i) & (set(j['use']) | set(j['out'])) or ch_(j) & set(i['use']))} for j in J}
    if BUG == 'nowait': dep = {j['n']: {i['n'] for i in J if i['n'] < j['n'] and set(i['out']) & set(j['use'])} for j in J}
    intray = lambda: {x for j, *_ in busy.values() for x in j['use']}
    def do(j):
        D = [R[x] for x in j['use']]
        if j['k'] == 'sort': R[j['use'][0]] = sortfield(D[0], *j['f'], j['l'], S)[0]
        elif j['k'] == 'copy': R[j['out'][0]] = D[0][:]
        elif j['k'] == 'merge': R[j['out'][0]] = merge(*D, *j['f'], *j['use'])
        elif j['k'] == 'tab': files[j['to']] = ''.join(l + '\n' for l, *_ in listing(j['B'], D[0]).out)
        elif j['k'] == 'keep': files[j['to']] = text(D[0], j['to'])
        else: R[j['out'][0]] = j['D']
        done.add(j['n'])
    while len(done) < len(J):
        moved = True
        while moved:
            moved = False; ready = [j for j in todo if dep[j['n']] <= done and not set(j['use']) & intray()]; r.shuffle(ready)
            for j in ready:
                if set(j['use']) & intray() or j not in todo or not dep[j['n']] <= done: continue
                if 'mc' not in j:
                    do(j); todo.remove(j); moved = True
                    if j['k'] == 'keep': log.append(f'{now} carry line {j["n"]}')
                    continue
                F = [m for m in M if m[0] == j['mc'] and m not in busy]
                if not F: continue
                m = r.choice(F); n = len(R[j['use'][0]]) + (len(R[j['use'][1]]) if j['k'] == 'merge' else 0); t = sortfield(R[j['use'][0]], *j['f'], j['l'], S)[1] if j['k'] == 'sort' else -(-n // S.other['speed']); t += r.randrange(4); jm = jams.get(j['n'], 0) < 3 and r.random() * 100 < jam
                if jm: t = r.randrange(0, t + 1); jams[j['n']] = jams.get(j['n'], 0) + 1
                busy[m] = (j, now + t, jm); todo.remove(j); log.append(f'{now} {m[0]} {m[1]} begins line {j["n"]}'); moved = True
        if not busy: break
        now = min(b[1] for b in busy.values())
        for m in [m for m, b in busy.items() if b[1] == now]:
            j, _, jm = busy.pop(m)
            if jm:
                log.append(f'{now} {m[0]} {m[1]} jams line {j["n"]}'); todo.append(j)
                if BUG == 'jamsorts' and j['k'] == 'sort': R[j['use'][0]] = sortfield(R[j['use'][0]], j['f'][1], j['f'][1], False, S)[0][::-1]
            else: log.append(f'{now} {m[0]} {m[1]} ends line {j["n"]}'); do(j)
    os.makedirs(out, exist_ok=True)
    for n, t in files.items(): open(f'{out}/{n}', 'w', encoding='utf-8').write(t)
    open(out + '/log.txt', 'w').write('\n'.join(log) + '\n')
def fits(f, S):
    big = Shop(); big.tab = {k: (v if k == 'minus' else 10 ** 6) for k, v in big.tab.items()}; big.tab['minus'] = 'X' * 999; o = []
    for n, l in enumerate(lines(f), 1):
        l = ' '.join(l.split())
        if not l or l[0] == '#' or l == 'tabulate': continue
        m = re.fullmatch(r'counter (\d+) at (minor|major|final)( keep)?', l)
        if m:
            if int(m[1]) > S.tab['counters']: o.append(f'{n}: counter {m[1]}: {S.name} has {S.tab["counters"]}')
            continue
        for p in l.split(' -> '):
            q = hubs(p, S)
            if isinstance(q, tuple): o.append(f'{n}: {p}: {S.name} has {q[1]}'); break
    return o
def main(a):
    if not a or a[0] in ('help', '--help'): print('punchroom punch|show|read|sort|merge|tab|board|odd|desk|souvenir|run|fits ...'); return 0
    cmd = a[0]; op = {}; pos = []; i = 1
    while i < len(a):
        if a[i] in ('--number', '--zone', '--letters', '--stats'): op[a[i]] = 1
        elif a[i].startswith('--') and i + 1 < len(a): op[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    if STAGE < dict(punch=1, show=1, read=1, sort=2, merge=2, tab=3, board=3, odd=6, desk=7, souvenir=8, run=9, fits=10).get(cmd, 99): raise Fail(f'I do not know {cmd}')
    if '--code' in op and STAGE >= 6: setcode(op['--code'])
    S = shop(op.get('--shop') if cmd != 'run' and STAGE >= 10 else None)
    if cmd == 'punch':
        if '--number' in op and STAGE >= 4 and BUG != 'numbers': raise Fail('nobody here numbers cards')
        save(punch(pos[0], op['--layout'], '--number' in op), op['--out'])
    elif cmd == 'show': sys.stdout.write(show(load(pos[0]), int(op['--card'])))
    elif cmd == 'read':
        D = readpic(pos[0]); save(D, op['--out']) if '--out' in op else sys.stdout.write(text(D, 'x.deck'))
    elif cmd == 'sort':
        D = load(pos[0])
        if '--column' in op:
            c = field(op['--column'])[0]; P = onepass(D, c, zone if '--zone' in op else digit); os.makedirs(op['--out'], exist_ok=True); e = '.holes' if pos[0].endswith('.holes') else '.deck'
            for k, x in P.items(): save(x, f'{op["--out"]}/{k}{e}')
        else: say = []; D, _ = sortfield(D, *field(op['--field']), '--letters' in op, S, say); save(D, op['--out']); print('\n'.join(say))
    elif cmd == 'merge': save(merge(load(pos[0]), load(pos[1]), *field(op['--field']), *pos[:2]), op['--out'])
    elif cmd == 'board': board(pos[0], S); print('the board is good')
    elif cmd == 'tab':
        t = ''.join(l + '\n' for l, *_ in listing(board(op['--board'], S), load(pos[0])).out); open(op['--out'], 'w').write(t) if '--out' in op else sys.stdout.write(t)
    elif cmd == 'odd':
        n = 0; C = set()
        for i, c in enumerate(load(pos[0]), 1):
            for j, h in enumerate(c, 1):
                if h not in CHAR: n += 1; C.add(i); print(f'card {i} column {j}: {names(h)}')
        print(f'{n} in {len(C)} cards' if n else 'nothing odd')
    elif cmd == 'desk': sys.stdout.write(desk(board(op['--board'], S), load(pos[0]), None, op.get('--paper'), '--stats' in op, op['--keys']))
    elif cmd == 'souvenir': t = souvenir(pos[0]); open(op['--out'], 'w', encoding='utf-8').write(t)
    elif cmd == 'run':
        if '--machines' in op and STAGE >= 10: S = shop(op['--machines'])
        q = []
        for p in op['--shop'].split(','):
            w = p.split()
            if len(w) != 2 or w[0] not in ('sorter', 'collator', 'tabulator', 'reproducer') or not w[1].isdigit(): raise Fail(f'I do not know {p.strip()}')
            q.append((w[0], int(w[1])))
        runjob(pos[0], q, op.get('--seed', '1'), int(op.get('--jam', 0)), op['--out'], S)
    elif cmd == 'fits':
        o = fits(pos[0], S)
        if o: raise Lines('\n'.join(o))
        print('it fits')
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    try: sys.exit(main(sys.argv[1:]))
    except Lines as e: print(e); sys.exit(1)
    except Fail as e: print(e, file=sys.stderr); sys.exit(1)
