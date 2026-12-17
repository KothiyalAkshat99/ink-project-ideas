#!/usr/bin/env python3
"""sunhoard reference model (all ten sessions). Judges specs, never ships to a project.
REF_ASOF=n: behaviour as of session n (default 10). REF_WRONG=name: one deliberate mistake."""
import os, re, sys, zlib
from fractions import Fraction as F
ASOF = int(os.environ.get('REF_ASOF', '10')); WRONG = os.environ.get('REF_WRONG', '')


class Bad(Exception): pass


def clock(t, top=24 * 60):
    m = re.fullmatch(r'(\d\d):(\d\d)', t)
    if not m or int(m[2]) > 59 or int(m[1]) * 60 + int(m[2]) > top: raise ValueError
    return int(m[1]) * 60 + int(m[2])


def hm(m): return f'{m // 60:02d}:{m % 60:02d}'


def lines(p):
    if not os.path.exists(p): raise Bad(f'{p}: no such file')
    for n, l in enumerate(open(p, encoding='utf-8'), 1):
        l = l.split('#')[0].strip()
        if l: yield n, l


class House:
    def __init__(s, p):
        s.cap = None; s.low = 50; s.stays = [(101, 85)]; s.maxin = s.maxout = None; s.inv = None; s.start = 100; s.load = {}; s.rank = {}; s.shed = {}; s.rest = {}; s.guards = []; s.rooms = []; s.allow = {}; s.wait = []
        for n, l in lines(p):
            if not s.line(l, p): raise Bad(f'{os.path.basename(p)}:{n}: I do not understand: {l}')
        if s.cap is None and not s.guards: raise Bad(f'{os.path.basename(p)}: no battery')
        s.start = (s.cap or 0) * 60 * s.start // 100

    def line(s, l, p):
        if m := re.fullmatch(r'battery (\d+) Wh', l): s.cap = int(m[1])
        elif (m := re.fullmatch(r'battery file (\S+)', l)) and ASOF >= 8: s.battery(os.path.join(os.path.dirname(p), m[1]))
        elif m := re.fullmatch(r'inverter (\d+) W', l): s.inv = int(m[1])
        elif (m := re.fullmatch(r'start (\d+) %', l)) and int(m[1]) <= 100: s.start = int(m[1])
        elif (m := re.fullmatch(r'load (\S+) (\d+) W(?: rank (\d+))?( can wait)?', l)) and m[1] not in s.load and (ASOF >= 2 or not m[3]) and (ASOF >= 6 or not m[4]):
            s.load[m[1]] = int(m[2])
            if m[3]: s.rank[m[1]] = int(m[3])
            if m[4]: s.wait.append(m[1])
        elif (m := re.fullmatch(r'shed (\d+) below (\d+) back (\d+)', l)) and ASOF >= 2: s.shed[int(m[1])] = (int(m[2]), int(m[3]))
        elif (m := re.fullmatch(r'rest (\S+) (\d+)', l)) and m[1] in s.load and ASOF >= 2: s.rest[m[1]] = int(m[2])
        elif (m := re.fullmatch(r'guard (\S+) (on|off) when (lowest|highest|average) (volts|sun) in (\d+) (<|>=) (\d+(?:\.\d\d)?)', l)) and ASOF >= 3:
            s.guards.append((m[1], m[2] == 'on', m[3], m[4], int(m[5]), m[6], round(float(m[7]) * 100) if m[4] == 'volts' else int(m[7])))
        elif (m := re.fullmatch(r'room (\S+) (.+)', l)) and ASOF >= 4: s.rooms.append((m[1], m[2].split()))
        elif (m := re.fullmatch(r'allow (\S+) (\d+) Wh', l)) and ASOF >= 4: s.allow[m[1]] = int(m[2])
        else: return False
        return True

    def battery(s, p):
        st = []
        for n, l in lines(p):
            if m := re.fullmatch(r'capacity (\d+) Wh', l): s.cap = int(m[1])
            elif m := re.fullmatch(r'lowest (\d+) %', l): s.low = int(m[1])
            elif m := re.fullmatch(r'stays (\d+) %(?: below (\d+))?', l): st.append((int(m[2]) if m[2] else 101, int(m[1])))
            elif m := re.fullmatch(r'most in (\d+) W', l): s.maxin = int(m[1])
            elif m := re.fullmatch(r'most out (\d+) W', l): s.maxout = int(m[1])
            else: raise Bad(f'{os.path.basename(p)}:{n}: I do not understand: {l}')
        s.stays = sorted(st)


def read_day(p, h):
    ev = []; last = 0
    for n, l in lines(p):
        try:
            t, w, *r = l.split(); t = clock(t, 1439)
            if t < last: raise ValueError
            last = t
            if w == 'sun' and len(r) == 1 and r[0].isdigit(): ev.append((t, 'sun', int(r[0])))
            elif w in ('on', 'off') and len(r) == 1 and r[0] in h.load: ev.append((t, r[0], w == 'on'))
            elif w == 'zesa' and r in (['on'], ['off']): ev.append((t, 'zesa', r == ['on']))
            else: raise ValueError
        except ValueError: raise Bad(f'{os.path.basename(p)}:{n}: I do not understand: {l}')
    return ev


class Sim:
    """one day, minute by minute; extra: (load, first, length) forced on"""
    def __init__(s, h, ev, extra=None, skip=None):
        cap = h.cap * 60; st = h.start; on = {l: False for l in h.load}; sun = 0; zesa = False; shed = {r: False for r in sorted(h.shed)}; s.hours = []; s.log = []; used = spill = bought = 0
        s.dark = []; s.trip = set(); s.shedmin = []; stop = {}; ran = {l: False for l in h.load}; waits = {l: False for l in h.load}; k = 0; roomof = {l: r for r, ls in h.rooms for l in ls if r in h.allow}; spent = {r: 0 for r, _ in h.rooms}; since = {}; low = cap * h.low // 100; s.everzesa = False
        for t in range(1440):
            if t % 60 == 0: s.hours.append(st)
            while k < len(ev) and ev[k][0] == t:
                _, w, v = ev[k]; k += 1
                if w == 'sun': sun = v
                elif w == 'zesa': zesa = v
                else: on[w] = v
            for r, (b, a) in sorted(h.shed.items()):
                new = shed[r]
                if zesa: new = False
                elif st * 100 < b * cap: new = True
                elif st * 100 >= a * cap: new = False
                if WRONG == 'nohyst' and not zesa: new = st * 100 < b * cap
                if new != shed[r]: s.log.append(f'{hm(t)} {"shed" if new else "back"} {r}'); shed[r] = new
                if new: s.shedmin.append((t, r))
            run = []
            for l in h.load:
                want = on[l]
                if skip and l == skip[0] and skip[1] <= t < skip[2]: want = False
                if extra and l == extra[0] and extra[1] <= t < extra[1] + extra[2]: want = True
                if h.rank.get(l) in shed and shed[h.rank[l]]: want = False
                r = roomof.get(l)
                if want and ASOF < 6 and r and spent[r] >= h.allow[r] * 60: want = False; since.setdefault(r, t)
                if want and not ran[l] and l in h.rest and l in stop and t - stop[l] < h.rest[l]:
                    if not waits[l]: s.log.append(f'{hm(t)} {l} waits'); waits[l] = True
                    want = False
                elif want: waits[l] = False
                else: waits[l] = False
                if want: run.append(l)
            load = sum(h.load[l] for l in run); dark = False; stays = next(p for b, p in h.stays if st * 100 < b * cap)
            def put(w):
                nonlocal st, spill
                over = max(0, w - h.maxin) if h.maxin is not None else 0; a = (w - over) * stays // 100; fit = min(a, cap - st); st += fit; spill += a - fit + over * stays // 100
            if zesa:
                s.everzesa = True; room = st < cap
                if load > 5000: dark = True; load = 0; put(sun + 600)
                else: put(sun + 600)
                bought += load + (600 if room else 0)
            else:
                if h.inv is not None and load > h.inv: dark = True; s.trip.add(t)
                elif load > sun and (h.maxout is not None and load - sun > h.maxout): dark = True; s.trip.add(t)
                elif load > sun:
                    if st - (load - sun) < low: dark = True
                    else: st -= load - sun
                if dark: load = 0
                if load <= sun: put(sun - load)
            if dark: s.dark.append(t); run = []
            used += load
            for l in h.load:
                r_ = l in run
                if ran[l] and not r_: stop[l] = t
                ran[l] = r_
            for r, ls in h.rooms: spent[r] += sum(h.load[l] for l in ls if l in run)
        s.hours.append(st); s.end = st; s.used, s.spill, s.bought, s.spent, s.since = used, spill, bought, spent, since


def day(h, ev, log):
    s = Sim(h, ev); o = []; cap = h.cap * 60
    if log: o += s.log + ['']
    o += [f'{hm(k * 60)}  {st * 100 // cap:3d}%  {st // 60} Wh' for k, st in enumerate(s.hours)]
    o += [f'used {s.used // 60} Wh', f'spilled {s.spill // 60} Wh']
    if s.everzesa: o.append(f'bought {s.bought // 60} Wh')
    o.append(f'dark {len(s.dark)} minutes' + (f', first at {hm(s.dark[0])}' if s.dark else ''))
    for r, _ in h.rooms:
        if r not in h.allow: continue
        u, a = s.spent[r] // 60, h.allow[r]
        if ASOF < 6: o.append(f'{r} used {u} of {a} Wh' + (f', off since {hm(s.since[r])}' if r in s.since else ''))
        else: o.append(f'{r} used {u} Wh, ' + (f'{u - a} more than {a}' if u > a else f'of {a}'))
    return o


def can(h, ev, load, n, at, base=None):
    if load not in h.load: raise Bad(f'no load called {load}')
    a = base or Sim(h, ev); b = Sim(h, ev, (load, at, n)); d = [t for t in b.dark if t not in set(a.dark)]; sh = [x for x in b.shedmin if x not in set(a.shedmin)]
    if len(b.dark) <= len(a.dark): d = []
    if d and (not sh or d[0] <= sh[0][0]): return 'no, the inverter does not carry it' if d[0] in b.trip else f'no, dark at {hm(d[0])}'
    if sh: return f'no, rank {sh[0][1]} goes off at {hm(sh[0][0])}'
    return f'yes, {b.end * 100 // (h.cap * 60)}% at the end of the day'


def tips(h, ev):
    o = []; base = Sim(h, ev); score = lambda s: (len(s.dark), len(s.shedmin)); st = []
    for l in h.wait:
        a = None
        for t, w, v in ev:
            if w == l and v and a is None: a = t
            if w == l and not v and a is not None: st.append((a, l, t)); a = None
        if a is not None: st.append((a, l, 1440))
    for a, l, b in sorted(st):
        n = b - a; best = None
        for t in range(0, 1441 - n, 10):
            s = Sim(h, ev, (l, t, n), (l, a, b)); k = (*score(s), -s.end, t)
            if best is None or k < best: best = k
        if best and best[:2] < score(base): o.append(f'{l} at {hm(a)} for {n} minutes: better at {hm(best[3])}')
    return o or ['nothing to move']


# ---- the controller (docs/CONTROL.md, docs/POWERLESS.md)
class Window:
    """ring of entries; min/max: monotonic queue cut by binary search, average: ring of prefix sums. Steps counted."""
    def __init__(s, kind, n): s.kind = kind; s.n = n; s.size = n + 1; s.t = [0] * s.size; s.v = [0] * s.size; s.head = 0; s.len = 0; s.steps = 0; s.sum = 0; s.cut = 0
    def at(s, k): s.steps += 1; return (s.head + k) % s.size
    def push(s, t, v):
        s.steps = 0
        if s.kind == 'average':
            s.sum += v; i = s.at(s.len); s.t[i], s.v[i] = t, s.sum; s.len += 1
        else:
            lo, hi = 0, s.len
            if WRONG == 'deque':
                while hi and (s.v[s.at(hi - 1)] >= v if s.kind == 'lowest' else s.v[s.at(hi - 1)] <= v): hi -= 1
                lo = hi
            while lo < hi:                          # values rise (lowest) or fall (highest) along the queue
                m = (lo + hi) // 2; x = s.v[s.at(m)]
                if x < v if s.kind == 'lowest' else x > v: lo = m + 1
                else: hi = m
            s.len = lo; i = s.at(s.len); s.t[i], s.v[i] = t, v; s.len += 1
        lo, hi = 0, s.len - 1                       # first entry younger than t - n
        while lo < hi:
            m = (lo + hi) // 2
            if s.t[s.at(m)] > t - s.n: hi = m
            else: lo = m + 1
        if WRONG == 'deque': s.steps += 2 * lo
        if lo:
            if s.kind == 'average': s.cut = s.v[s.at(lo - 1)]
            s.head = (s.head + lo) % s.size; s.len -= lo
    def test(s, op, x):
        if s.kind == 'average': a, b = s.v[s.at(s.len - 1)] - s.cut, x * s.len
        else: a, b = s.v[s.at(0)], x
        return a < b if op == '<' else a >= b


def control(h, inp, stats, keep):
    W = []; idx = []
    for g in h.guards:
        W.append(Window(g[2], g[4]))
    on = {g[0]: False for g in h.guards}; last = 0; most = 0; kept = 0; files = 0; out = []; nlog = 0; saved = 0; tail = ''
    def dump(): return repr((last, on, nlog, tail, [(w.head, w.len, w.sum, w.cut, w.t, w.v) for w in W]))
    if keep:
        os.makedirs(keep, exist_ok=True); best = None
        for f in ('a', 'b'):
            try: c, b = open(f'{keep}/state.{f}').read().split('\n', 1)
            except (OSError, ValueError): continue
            if c == str(zlib.crc32(b.encode())):
                st = eval(b)
                if best is None or st[0] > best[0][0]: best = (st, f)
        log = open(keep + '/relays.log', newline='').read() if os.path.exists(keep + '/relays.log') else ''; whole = log
        if best:                                    # nlog: bytes of relays.log when this was kept, tail: its last 1200
            st, f = best; last, on, nlog, tail = st[:4]; slot = 'b' if f == 'a' else 'a'
            for w, q in zip(W, st[4]): w.head, w.len, w.sum, w.cut, w.t, w.v = q
            if len(log) < nlog: whole = log + tail[-(nlog - len(log)):]
        else: slot = 'a'
        whole = whole[:whole.rfind('\n') + 1]
        if WRONG == 'torn': whole = log
        if whole != log: open(keep + '/relays.log', 'w', newline='').write(whole)
        pending = whole[nlog:].split('\n')[:-1]; saved = last
    for l in inp:
        p = l.split()
        if len(p) != 3: continue
        t = int(p[0]); v = int(p[1].replace('.', '')); s = int(p[2])
        if t <= last: continue
        last = t; c = 0; new = []
        for g, w in zip(h.guards, W): w.push(t, v if g[3] == 'volts' else s)
        for g, w in zip(h.guards, W):
            if w.test(g[5], g[6]) and on[g[0]] != g[1]: on[g[0]] = g[1]; new.append(f'{t} {g[0]} {"on" if g[1] else "off"}')
        if stats: most = max(most, sum(w.steps for w in W)); kept = max(kept, sum(w.len for w in W))
        for x in new:
            if keep:
                nlog += len(x) + 1; tail = (tail + x + '\n')[-1200:]
                if pending and pending[0] == x: pending.pop(0); continue
                open(keep + '/relays.log', 'a', newline='').write(x + '\n'); files += 1
            print(x)
        if keep and t - saved >= 120:
            b = dump(); open(f'{keep}/state.{slot}', 'w').write(f'{zlib.crc32(b.encode())}\n{b}'); slot = 'b' if slot == 'a' else 'a'; files += 1; saved = t
            if WRONG == 'onefile': slot = 'a'
    if stats:
        print(f'most steps in one tick: {most}\nmost entries kept: {kept}' + (f'\nfiles written: {files}' if keep else ''), file=sys.stderr)


# ---- rules in words (docs/WORDS.md)
class Rule: pass


def read_rules(p):
    o = []; bad = []
    for n, l in lines(p):
        r = Rule(); r.n = n; r.strong = False; t = l
        if t.endswith('!') and ASOF >= 7: r.strong = True; t = t[:-1].strip()
        m = re.fullmatch(r'(\S+) and (\S+) never together', t)
        if m: r.kind = 'together'; r.x, r.y = m[1], m[2]; o.append(r); continue
        m = re.fullmatch(r'(\S+) (always|never|only)(?: from (\S+) to (\S+))?(?: when battery (below|above) (\d+))?', t)
        try:
            if not m or m[2] == 'only' and not (m[3] or m[5]): raise ValueError
            a, b = (clock(m[3], 1439), clock(m[4])) if m[3] else (0, 1440); b = b or 1440
            if m[3] and a == b: raise ValueError
            iv = [(a, b)] if a < b else [(0, b), (a, 1440)]
            q = (0, 100) if not m[5] else (0, int(m[6]) - 1) if m[5] == 'below' else (int(m[6]) + 1, 100)
            if m[6] and int(m[6]) > 100: raise ValueError
        except ValueError: bad.append(f'{os.path.basename(p)}:{n}: I do not understand: {l}'); continue
        r.kind = m[2]; r.x = m[1]; r.box = [(x, y, *q) for x, y in iv if x < y and q[0] <= q[1]]
        if r.kind == 'only': r.on = None; r.off = outside(r.box)
        else: r.on, r.off = (r.box, None) if r.kind == 'always' else (None, r.box)
        o.append(r)
    if bad: raise Bad('\n'.join(bad))
    return o


def outside(bs):
    o = []; cuts = sorted({0, 1440, *[x for b in bs for x in b[:2]]})
    for a, b in zip(cuts, cuts[1:]):
        hit = [q for q in bs if q[0] <= a and b <= q[1]]
        if not hit: o.append((a, b, 0, 100)); continue
        lo, hi = hit[0][2:]
        if lo > 0: o.append((a, b, 0, lo - 1))
        if hi < 100: o.append((a, b, hi + 1, 100))
    return o


def meet(*bss):
    """earliest minute, lowest battery in which one box of each list holds"""
    cur = [(0, 1440, 0, 100)]
    for bs in bss: cur = [(max(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), min(a[3], b[3])) for a in cur for b in bs]; cur = [c for c in cur if c[0] < c[1] and c[2] <= c[3]]
    return min(((c[0], c[2]) for c in cur), default=None)


def rules(rs):
    o = []
    say = [r for r in rs if r.kind != 'together']
    for i, a in enumerate(say):
        for b in say[i + 1:]:
            if a.x != b.x or a.strong != b.strong: continue
            for p, q in ((a.on, b.off), (a.off, b.on)):
                if p is not None and q is not None and (m := meet(p, q)): o.append(((a.n, b.n), f'clash: {a.n} and {b.n}: {a.x}, first at {hm(m[0])} with battery {m[1]}'))
    for t in rs:
        if t.kind != 'together': continue
        for a in say:
            for b in say:
                if a.x == t.x and b.x == t.y and a.on and b.on and (not t.strong or a.strong and b.strong) and (t.strong or not (a.strong or b.strong)):
                    # moments in which a stronger rule already decides do not count
                    m = meet(a.on, b.on)
                    if m: k = tuple(sorted((a.n, b.n, t.n))); o.append((k, f'clash: {k[0]}, {k[1]} and {k[2]}: {t.x} and {t.y}, first at {hm(m[0])} with battery {m[1]}'))
    return [x for _, x in sorted(o)] or ['no clashes']


def now(rs, at, bat):
    names = []; st = {}
    for r in rs:
        for x in ([r.x, r.y] if r.kind == 'together' else [r.x]):
            if x not in names: names.append(x)
    hit = lambda bs: any(a <= at < b and c <= bat <= d for a, b, c, d in bs)
    for x in names:
        s = [(r, r.on is not None) for r in rs if r.kind != 'together' and r.x == x and hit(r.on if r.on is not None else r.off)]
        if any(r.strong for r, _ in s): s = [q for q in s if q[0].strong]
        k = {v for _, v in s}; strong = any(r.strong for r, _ in s)
        st[x] = ('free', [], False) if not s else ('clash', [r.n for r, _ in s], strong) if len(k) == 2 else ('on' if s[0][1] else 'off', [s[0][0].n], strong)
    note = {x: '' for x in names}
    for t in rs:
        if t.kind != 'together' or st[t.x][0] != 'on' or st[t.y][0] != 'on': continue
        sx, sy = st[t.x][2], st[t.y][2]
        if t.strong and not (sx and sy):
            loser = t.x if sy and not sx else t.y; st[loser] = ('off', [t.n], True)
        elif not t.strong and (sx or sy): loser = t.x if sy and not sx else t.y if not sy else None; (note.__setitem__(t.x, note[t.x] + f' not with {t.y} ({t.n})'), note.__setitem__(t.y, note[t.y] + f' not with {t.x} ({t.n})'))
        else: note[t.x] += f' not with {t.y} ({t.n})'; note[t.y] += f' not with {t.x} ({t.n})'
    return [f'{x} {st[x][0]}' + (f' ({", ".join(map(str, st[x][1]))})' if st[x][1] else '') + note[x] for x in names]


# ---- the year (docs/YEAR.md)
def read_year(d):
    H = {l.split()[0]: int(l.split()[1]) for _, l in lines(d + '/house.txt')}; g = lambda f: [l.strip().split(',') for l in open(f'{d}/{f}').read().strip().split('\n')[1:]]
    hours = [tuple(map(int, r)) for r in g('hours.csv')]; fc = [tuple(map(int, r)) for r in g('forecast.csv')]; jobs = [(r[0], *map(int, r[1:])) for r in g('jobs.csv')]
    return H, hours, fc, jobs


def year_hour(H, st, sun, need, z):
    """-> battery, bought, dark"""
    if sun >= need: return min(H['battery'], st + (sun - need) * 90 // 100), 0, 0
    need -= sun
    if z: return st, need, 0
    t = min(need, max(0, st - H['lowest'])); return st - t, 0, need - t


def due(j, d): return d % j[5] == j[5] - 1


def year(d, way):
    H, hours, fc, jobs = read_year(d); days = len(hours) // 24; st = H['start']; bought = dark = missed = 0; o = []
    hist = [[0, 0] for _ in range(24)]; basehist = [[] for _ in range(24)]; pts = lambda b, k: b / 10 + k; zh = [[1, 2] for _ in range(24)]; sunhist = []
    for x in range(days):
        act = hours[x * 24:x * 24 + 24]; f = fc[x * 24:x * 24 + 24]; start = {}; todo = [j for j in jobs if due(j, x)]
        if way != 'plan':
            for j in todo: start[j[0]] = j[3] if way == 'early' else min(range(j[3], j[4] - j[2] + 2), key=lambda s: (abs(2 * s + j[2] - 25), s))
        else:
            base = [sum(b[-28:]) / len(b[-28:]) if b else 250 for b in basehist]
            fsun = [r[2] for r in f]; fz = [r[3] for r in f]; tom = sum(sunhist[-7:]) / max(1, len(sunhist[-7:])) if sunhist else sum(fsun)
            def cost(plan):
                tot = 0
                for scale in (.75, 1, 1.2):
                    s = st; c = 0
                    for h in range(24):
                        need = base[h] + sum(j[1] for j, a in plan if a is not None and a <= h < a + j[2])
                        s, b, k = year_hour(H, s, int(fsun[h] * scale), int(need), fz[h]); c += pts(b, k)
                        # ZESA lies: in an hour said to be supplied a part is expected to be dark, and the other way round
                    c += sum(3000 for _, a in plan if a is None)
                    c += max(0, (H['battery'] * .75 - s)) * .33           # the night after
                    tot += c
                return tot
            order = sorted(todo, key=lambda j: -j[1] * j[2]); plan = [(j, None) for j in order]
            for _ in range(2):
                for q, j in enumerate(order):
                    plan[q] = (j, min([None, *range(j[3], j[4] - j[2] + 2)], key=lambda a: (cost(plan[:q] + [(j, a)] + plan[q + 1:]), a if a is not None else 99)))
            start = {j[0]: a for j, a in plan}
        for j in todo: a = start[j[0]]; missed += a is None; o.append(f'{x},{j[0]},{a if a is not None else "-"}')
        for h in range(24):
            _, _, sun, b, z = act[h]; need = b + sum(j[1] for j in todo if start[j[0]] is not None and start[j[0]] <= h < start[j[0]] + j[2]); st, p, k = year_hour(H, st, sun, need, z); bought += p; dark += k; basehist[h].append(b)
        sunhist.append(sum(r[2] for r in act))
    return o + [f'points {(bought + 10 * dark + 30000 * missed) // 10}']


# ---- what the panels give (docs/LEARN.md)
def learn(h, p):
    R = [l.strip().split(',') for l in open(p).read().strip().split('\n')[1:]]; R = [(int(a), int(b), int(c), int(d), float(e)) for a, b, c, d, e in R]
    med = lambda v: sorted(v)[len(v) // 2]
    q = [s / l for _, l, s, _, pc in R if l >= 100 and pc < 97]; m = med(q); ok = lambda l, s: l < 20 or .5 * m < s / l < 1.5 * m
    good = [(l, s) for _, l, s, _, pc in R if l >= 100 and pc < 97 and ok(l, s)]; f = sum(s for _, s in good) / sum(l for l, _ in good)
    if WRONG == 'mean': f = sum(q) / len(q)
    stays = next(p for b, p in h.stays if 60 < b) / 100; num = den = 0; est = []
    seg = []; runs = []
    for r in R:
        if seg and r[0] != seg[-1][0] + 1 or not ok(r[1], r[2]) or r[4] >= 89 or r[4] < h.low + 1: runs.append(seg); seg = []
        if ok(r[1], r[2]) and h.low + 1 <= r[4] < 89: seg.append(r)
    runs.append(seg)
    for s in runs:
        for k in range(0, len(s) - 60, 60):
            a, b = s[k], s[k + 60]; e = 0
            for r in s[k:k + 60]: x = r[2] - r[3]; e += x * stays if x > 0 else x
            dp = b[4] - a[4]; num += abs(e / 60) if e * dp > 0 else 0; den += abs(dp) / 100 if e * dp > 0 else 0; est.append((e / 60, dp))
    sxy = sum(e * d for e, d in est); sxx = sum(d * d for _, d in est); c = 100 * sxy / sxx
    return [f'panels give {round(100 * f)}% of what they should', f'battery holds {round(c)} Wh of {h.cap}']


def main(a):
    opt = {}; pos = []; it = iter(a)
    for x in it:
        if x.startswith('--'): opt[x[2:]] = True if x in ('--stats', '--log') else next(it, '')
        else: pos.append(x)
    if not pos: return ['sunhoard day|can|when|tips|control|rules|now|year|learn ...']
    c, *r = pos; need = dict(day=1, can=4, when=4, control=3, tips=6, rules=7, now=7, year=9, learn=10)
    if need.get(c, 99) > ASOF: raise Bad(f'unknown command {c}')
    if c in ('rules', 'now'):
        rs = read_rules(r[0]); return rules(rs) if c == 'rules' else now(rs, clock(opt['at']), int(opt['battery']))
    if c == 'year': return year(r[0], opt['way'])
    h = House(r[0])
    if c == 'control': control(h, sys.stdin, opt.get('stats'), opt.get('keep')); return None
    if c == 'learn': return learn(h, r[1])
    ev = read_day(r[1], h)
    if c == 'day': return day(h, ev, opt.get('log'))
    if c == 'can': return [can(h, ev, r[2], int(r[3]), clock(opt['at']))]
    if c == 'when':
        b = Sim(h, ev)
        return [next((f'from {hm(t)}' for t in range(0, 1441 - int(r[3]), 10) if can(h, ev, r[2], int(r[3]), t, b).startswith('yes')), 'not today')]
    if c == 'tips': return tips(h, ev)


if __name__ == '__main__':
    try:
        o = main(sys.argv[1:])
        if o is not None: sys.stdout.write('\n'.join(o) + '\n')
    except Bad as e: print(e, file=sys.stderr); sys.exit(2)
