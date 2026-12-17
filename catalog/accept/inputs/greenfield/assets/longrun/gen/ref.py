#!/usr/bin/env python3
"""longrun reference model (all ten sessions). Judges specs, never ships to a project.
REF_ASOF=n: behaviour as of session n (default 10). REF_WRONG=name: one deliberate mistake."""
import os, re, sys, struct, hashlib, json, unicodedata
from datetime import date, datetime, timedelta
from fractions import Fraction as F
ASOF = int(os.environ.get('REF_ASOF', '10')); WRONG = os.environ.get('REF_WRONG', '')
LEN = {1: 4, 2: 9, 3: 2, 4: 2, 5: 6}; T0 = datetime(2000, 1, 1)


class Stop(Exception): pass


TAB = []
for _b in range(256):
    c_ = _b
    for _ in range(8): c_ = (c_ << 1 ^ 7) & 255 if c_ & 128 else c_ << 1
    TAB.append(c_)


def crc(b):
    c = 0
    for x in b: c = TAB[c ^ x]
    return c


def rec(t, p): b = bytes([t, len(p)]) + p; return b'\xa5' + b + bytes([crc(b)])


def half(n, d): return (2 * n + d) // (2 * d)


def clock(s): return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'


def cut2(dm): return f'{dm // 10000}.{dm % 10000 // 100:02d}'


class Run:
    def __init__(s, path):
        s.path = path; s.pts = []; s.ev = []; s.start = None; s.skipped = s.left = 0; s.end = None; b = open(path, 'rb').read(); i = 0; n = len(b); last = (0, 0); bad = 0; marks = []
        while i < n:
            ok = b[i] == 0xA5 and i + 3 < n and i + 4 + b[i + 2] <= n and crc(b[i + 1:i + 3 + b[i + 2]]) == b[i + 3 + b[i + 2]] and LEN.get(b[i + 1], b[i + 2]) == b[i + 2]
            if not ok:
                if ASOF < 3: raise Stop(f'{os.path.basename(path)}: not a run')
                if WRONG == 'trust' and b[i] == 0xA5 and i + 2 < n: i += 4 + b[i + 2]
                else: i += 1
                s.skipped += 1; continue
            t, p = b[i + 1], b[i + 3:i + 3 + b[i + 2]]; i += 4 + len(p)
            if t == 1:
                if s.start is None: s.start = T0 + timedelta(seconds=struct.unpack('<I', p)[0])
            elif t == 2:
                x = struct.unpack('<HIBh', p)
                if ASOF >= 3 and WRONG != 'nospeed' and ((s.pts and x[0] <= last[0]) or x[1] < last[1] or x[1] - last[1] > 120 * (x[0] - last[0])): s.left += 1; continue
                last = x[:2]; s.pts.append(x[:3] + (x[3],)); marks.append(b[i - 4 - len(p):i])
            elif t in (3, 4):
                q = struct.unpack('<H', p)[0]
                if ASOF >= 3 and q < last[0]: s.left += 1; continue
                s.ev.append((q, t, len(s.pts)))
            elif t == 5:
                e = struct.unpack('<HI', p)
                if ASOF >= 3 and (e[0] < last[0] or e[1] < last[1] or e[1] - last[1] > 120 * (e[0] - last[0])): s.left += 1; continue
                s.end = e
                if ASOF >= 3: s.skipped += 0
        nm = os.path.basename(path)
        if s.start is None:
            m = re.fullmatch(r'(\d{4})-(\d\d)-(\d\d)-(\d\d)(\d\d)\.run', nm)
            if ASOF >= 3 and m:
                try: s.start = datetime(*map(int, m.groups()))
                except ValueError: pass
        if s.end is None and ASOF >= 3 and s.pts: s.end = s.pts[-1][:2]
        if s.end is None or s.start is None: raise Stop(f'{nm}: not a run')
        # pauses
        s.holes = []; a = None
        for q, t, _ in s.ev:
            if t == 3 and a is None: a = q
            if t == 4 and a is not None: s.holes.append((a, q)); a = None
        if a is not None: s.holes.append((a, max(a, s.end[0])))
        s.stop = sum(min(b_, s.end[0]) - min(a_, s.end[0]) for a_, b_ in s.holes); s.day = s.start.date(); s.time = s.run(s.end[0]); s.dist = s.end[1]

    def run(s, t): return t - sum(max(0, min(t, b) - a) for a, b in s.holes if a < t)

    def line(s):
        o = [(0, 0)]; h = 0; w = 0; holes = sorted(s.holes)
        for t, d, _, _ in s.pts:
            while h < len(holes) and holes[h][1] <= t: w += holes[h][1] - holes[h][0]; h += 1
            p = t - w - (max(0, t - holes[h][0]) if h < len(holes) else 0)
            if (p, d) != o[-1]: o.append((p, d))
        if (s.time, s.dist) != o[-1]: o.append((s.time, s.dist))
        return o

    def splits(s):
        """[(seconds, heart or None, dm)] per kilometre line"""
        l = s.line(); cross = []; k = 1
        for (t0, d0), (t1, d1) in zip(l, l[1:]):
            while k * 10000 <= d1 and d1 > d0: cross.append(half((t0 * (d1 - d0) + (k * 10000 - d0) * (t1 - t0)), d1 - d0)); k += 1
        o = []; a = 0; ends = [(c, 10000) for c in cross] + ([(s.time, s.dist % 10000)] if s.dist % 10000 else [])
        hp = [(s.run(t), h) for t, _, h, _ in s.pts if h]; q = 0
        for n, (c, dm) in enumerate(ends):
            hs = []
            while q < len(hp) and (hp[q][0] <= c or n == len(ends) - 1 and dm < 10000): hs.append(hp[q][1]); q += 1
            o.append((c - a, half(sum(hs), len(hs)) if hs else None, dm)); a = c
        return o

    def load(s, z):
        t = 0
        for sec, h, _ in s.splits(): t += sec * (2 if h is None else (1, 2, 3, 5, 8)[sum(h >= x for x in z)])
        return t // 60


def show(r):
    hs = [h for _, _, h, _ in r.pts if h]
    o = [f'{r.start:%Y-%m-%d %H:%M}  {cut2(r.dist)} km in {clock(r.time)}', f'pace {clock(half(r.time * 10000, r.dist)) if r.dist else "-"}  heart {half(sum(hs), len(hs)) if hs else "-"}']
    if r.stop: o.append(f'stopped {clock(r.stop)}')
    for k, (t, h, dm) in enumerate(r.splits(), 1): o.append(f'{k:2d}  {clock(t)}  {h or "-"}' + (f'  ({cut2(dm)} km)' if dm < 10000 else ''))
    if ASOF >= 3 and (r.skipped or r.left): o.append(f'damaged: {r.skipped} bytes skipped, {r.left} points left out')
    return o


def folder(d, strict=False):
    if not os.path.isdir(d): raise Stop(f'no folder {d}')
    o = []
    for f in sorted(os.listdir(d)):
        if f.endswith('.run'):
            try: o.append(Run(f'{d}/{f}'))
            except Stop as e:
                if ASOF < 3: raise
                print(e, file=sys.stderr)
    return sorted(o, key=lambda r: (r.start, r.path))


def weeks(d):
    R = folder(d)
    if not R: return []
    w = {}; mon = lambda x: x - timedelta(x.weekday()); m = mon(R[0].day); o = []
    for r in R: w.setdefault(mon(r.day), []).append(r)
    while m <= mon(R[-1].day):
        l = w.get(m, []); y, k, _ = m.isocalendar(); o.append(f'{y}-W{k:02d}  {len(l)} runs  {cut2(sum(r.dist for r in l))} km  {clock(sum(r.time for r in l))}'); m += timedelta(7)
    return o


def streak(d, today):
    days = {}
    for r in folder(d): days[r.day] = days.get(r.day, 0) + r.dist
    s = {x for x, v in days.items() if any(q.day == x and q.dist >= 10000 for q in folder(d))} if False else {r.day for r in folder(d) if r.dist >= 10000}
    p = d + '/streak.txt'
    if os.path.exists(p): s |= {date.fromisoformat(l.split()[0]) for l in open(p) if l.strip()}
    s = {x for x in s if x <= today}; best = 0
    def back(x):
        n = 0
        while x - timedelta(n) in s: n += 1
        return n
    best = max((back(x) for x in s), default=0); now = back(today) or back(today - timedelta(1)); return [f'{now} days in a row, best {best}']


# ---- limits (docs/LIMITS.md)
def limits(d):
    L = dict(grow=110, longest=35, km=32, rest=1, gap=7, share=60, heart=(130, 145, 160, 172)); p = d + '/limits.txt'
    if ASOF < 8 or not os.path.exists(p): return L
    for n, l in enumerate(open(p, encoding='utf-8'), 1):
        l = l.split('#')[0].strip()
        if not l: continue
        if m := re.fullmatch(r'grow (\d+)', l): L['grow'] = int(m[1])
        elif m := re.fullmatch(r'longest (\d+)', l): L['longest'] = int(m[1])
        elif m := re.fullmatch(r'longest km (\d+)', l): L['km'] = int(m[1])
        elif (m := re.fullmatch(r'rest ([1-6]) in 7', l)): L['rest'] = int(m[1])
        elif m := re.fullmatch(r'after a gap of (\d+)', l): L['gap'] = int(m[1])
        elif m := re.fullmatch(r'gap share (\d+)', l): L['share'] = int(m[1])
        elif (m := re.fullmatch(r'heart (\d+) (\d+) (\d+) (\d+)', l)) and list(map(int, m.groups())) == sorted(set(map(int, m.groups()))): L['heart'] = tuple(map(int, m.groups()))
        else: raise Stop(f'limits.txt:{n}: {l}')
    return L


# ---- form (docs/FITNESS.md, docs/BOOK.md)
def loads(d, L, stats=None):
    """day -> load, through the book"""
    p = d + '/form.book'; old = {}; key = json.dumps(L['heart'])
    try:
        b = json.load(open(p)); c = b.pop('sum')
        if ASOF >= 5 and c == hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest() and b['heart'] == key: old = b
    except (OSError, ValueError, KeyError, AttributeError, TypeError): pass
    if WRONG == 'nobook': old = {}
    if not os.path.isdir(d): raise Stop(f'no folder {d}')
    runs = {}; read = 0
    for f in sorted(os.listdir(d)):
        if not f.endswith('.run'): continue
        st = os.stat(f'{d}/{f}'); h = hashlib.sha256(open(f'{d}/{f}', 'rb').read()).hexdigest() if WRONG != 'mtime' else f'{st.st_size} {int(st.st_mtime)}'
        o = old.get('runs', {}).get(f)
        if o and o[0] == h: runs[f] = o; continue
        read += 1
        try: r = Run(f'{d}/{f}'); runs[f] = [h, str(r.day), r.load(L['heart']), r.dist]
        except Stop as e:
            if ASOF < 3: raise
            runs[f] = [h, None, 0, 0]
    day = {}
    for h, x, l, _ in runs.values():
        if x: day[x] = day.get(x, 0) + l
    return day, runs, old, key, read


def form(d, to, L, stats=False):
    day, runs, old, key, read = loads(d, L)
    if not day: return [], []
    a = date.fromisoformat(min(day)); rows = []; fit = tired = 0; x = a; comp = 0; ob = old.get('days', []); k = 0
    while k < len(ob) and ob[k][0] == str(x) and ob[k][1] == day.get(str(x), 0) and x <= to: rows.append(ob[k]); fit, tired = ob[k][2:]; x += timedelta(1); k += 1
    while x <= to:
        l = day.get(str(x), 0); fit += (l * 1000 - fit) // 42; tired += (l * 1000 - tired) // 7; rows.append([str(x), l, fit, tired]); x += timedelta(1); comp += 1
    if ASOF >= 5 and (read or comp or len(runs) != len(old.get('runs', {}))):
        keep = rows if len(rows) >= k and (comp or len(rows) >= len(ob)) else rows; b = dict(heart=key, runs=runs, days=keep); b['sum'] = hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest(); json.dump(b, open(d + '/form.book.new', 'w')); os.replace(d + '/form.book.new', d + '/form.book')
    if stats: print(f'runs read: {read}\ndays computed: {comp}', file=sys.stderr)
    return rows, runs


def tenth(v): v = v // 100; return f'{"-" if v < 0 else ""}{abs(v) // 10}.{abs(v) % 10}'


# ---- the coach (docs/COACH.md)
def plan(d, today, race, L):
    day, runs, *_ = loads(d, L); dist = {}; one = {}
    for _, x, l, m in runs.values():
        if x and x < str(today) and m >= 10000: x = date.fromisoformat(x); dist[x] = dist.get(x, 0) + m; one[x] = max(one.get(x, 0), m)
    back = lambda n: today - timedelta(n)
    base = max([200000] + [sum(dist.get(back(e + j), 0) for j in range(7)) for e in range(1, 23)]); gap = not any(back(j) in dist for j in range(1, L['gap'] + 1)); N = (race - today).days
    lim = [min(120, base * L['grow'] // 100 // 10000)]
    while len(lim) * 7 < N + 7: lim.append(min(120, lim[-1] * L['grow'] // 100))
    km = {x: v for x, v in dist.items()}; big = {x for x in dist if day.get(str(x), 0) >= 150 or one[x] >= 160000}; out = []
    if WRONG == 'calendar': gap = False; big = set(); km = {}
    for i in range(1, N + 1):
        x = today + timedelta(i - 1); w = (i - 1) // 7; l = lim[w]; left = N - i + 1             # left: days until the race, counted from this one
        if w == 0 and gap: l = l * L['share'] // 100
        if left <= 7: l //= 2
        want = ['rest', 'easy', 'hard', 'easy', 'rest', 'long', 'easy'][(i - 1) % 7]; top = min(l * L['longest'] // 100, L['km']); room = l - -(-sum(km.get(x - timedelta(j), 0) for j in range(1, 7)) // 10000)
        if left == 1: want = 'rest'
        if want in ('hard', 'long') and (left <= 3 or gap and w == 0 or x - timedelta(1) in big): want = 'easy'
        share = dict(long=top, hard=l * 22 // 100, easy=l * 16 // 100 or 1, rest=0)[want]; n = min(share, top, room)
        if want != 'rest' and sum(x - timedelta(j) in km for j in range(1, 7)) > 6 - L['rest']: n = 0
        if want == 'rest' or n < 1: out.append(f'{x}  rest'); continue
        km[x] = n * 10000; out.append(f'{x}  {want} {n}')
        if want in ('hard', 'long'): big.add(x)
    return out + [f'{race}  race']


# ---- best (docs/BEST.md)
NAMES = [(10000, '1 km'), (50000, '5 km'), (100000, '10 km'), (211000, '21.1 km')]


def best_in(r, look):
    l = r.line(); n = len(l); o = {}
    for D, _ in NAMES:
        if r.dist < D: continue
        b = None
        def offer(t, frm):
            nonlocal b
            if b is None or (t, frm) < b: b = (t, frm)
        lo = None
        if WRONG == 'brute':
            for i in range(n):
                for k in range(i + 1, n): look[0] += 1
        k = 0
        for i in range(n):                              # begins at a point
            if i + 1 < n and l[i + 1][1] == l[i][1]: look[0] += 1; continue
            x = l[i][1] + D; look[0] += 1
            while k < n and l[k][1] < x: k += 1; look[0] += 1
            if k == n: break
            (t0, d0), (t1, d1) = l[k - 1], l[k]; a = t0 + (x - d0) * (t1 - t0) / (d1 - d0) - l[i][0]
            if lo is None or a <= lo + 1e-6: lo = a if lo is None else min(a, lo); offer(t0 + F((x - d0) * (t1 - t0), d1 - d0) - l[i][0], F(l[i][1]))
        k = 0
        if WRONG != 'points':
            for j in range(n):                          # ends at a point
                if j and l[j - 1][1] == l[j][1]: look[0] += 1; continue
                x = l[j][1] - D; look[0] += 1
                if x < 0: continue
                while k + 1 < n and l[k + 1][1] <= x: k += 1; look[0] += 1
                (t0, d0), (t1, d1) = l[k], l[k + 1]; a = l[j][0] - t0 - (x - d0) * (t1 - t0) / (d1 - d0)
                if lo is None or a <= lo + 1e-6: lo = a if lo is None else min(a, lo); offer(l[j][0] - t0 - F((x - d0) * (t1 - t0), d1 - d0), F(x))
        if b: o[D] = b
    return o


def best(d, year, each, stats):
    look = [0]; R = folder(d); A = [(r, best_in(r, look)) for r in R if not year or r.day.year == year]; out = []
    for y in (sorted({r.day.year for r, _ in A}) if each else [None]):
        if each: out.append(str(y))
        for D, nm in NAMES:
            c = [(b[D][0], r.start, r.path, b[D][1], r) for r, b in A if D in b and y in (None, r.day.year)]
            if not c: out.append(f'{nm:>7}  -'); continue
            t, _, _, frm, r = min(c, key=lambda q: q[:4]); v = half(10 * t.numerator, t.denominator); out.append(f'{nm:>7}  {clock(v // 10)}.{v % 10}  {r.day}  from {cut2(int(frm))} km')
    if stats: print(f'points looked at: {look[0]}', file=sys.stderr)
    return out


def plain(n):
    n = n[:1].upper() + n[1:]; return re.sub(r'[^A-Za-z0-9 /]', '', ''.join(c for c in unicodedata.normalize('NFD', n)))


def message(d, wk):
    y, w = wk.split('-W'); mon = date.fromisocalendar(int(y), int(w), 1); rows = []
    for f in sorted(x for x in os.listdir(d) if os.path.isdir(f'{d}/{x}')):
        R = [r for r in folder(f'{d}/{f}') if mon <= r.day < mon + timedelta(7)]
        rows.append(f'{plain(f)} ' + (f'{len(R)}x {sum(r.dist for r in R) // 10000}km long {max(r.dist for r in R) // 10000}' if R else 'rested'))
    head = 'W' + w
    if len('\n'.join([head] + rows)) <= 160: return [head] + rows
    k = 2
    while True:
        m = []; 
        for r in rows:
            h = f'{head} {len(m) or 1}/{k}'
            if m and len('\n'.join(m[-1] + [r])) <= 160: m[-1].append(r)
            else: m.append([f'{head} {len(m) + 1}/{k}', r])
        if len(m) <= k: break
        k = len(m)
    return '\n\n'.join('\n'.join(x) for x in m).split('\n')


def main(a):
    opt = {}; pos = []; it = iter(a)
    for x in it:
        if x.startswith('--'): opt[x[2:]] = True if x in ('--stats', '--each') else next(it, '')
        else: pos.append(x)
    if not pos: return ['longrun show|weeks|mend|form|plan|best|group|message ...']
    c, *r = pos; D = lambda k: date.fromisoformat(opt[k]); need = dict(show=1, weeks=2, rest=6, streak=2, mend=3, form=4, plan=7, group=8, best=9, message=10)
    if need.get(c, 99) > ASOF and c != 'streak' or c not in need: raise Stop(f'unknown command {c}')
    if c == 'show': return show(Run(r[0]))
    if c == 'weeks': return weeks(r[0])
    if c == 'streak':
        if ASOF >= 6: raise Stop('streak is gone (docs/REST.md)')
        return streak(r[0], D('today'))
    if c == 'mend':
        if os.path.exists(r[1]): raise Stop(f'{r[1]} is there already')
        q = Run(r[0]); b = rec(1, struct.pack('<I', int((q.start - T0).total_seconds()))); e = list(q.ev); k = 0
        for n, p in enumerate(q.pts + [None]):
            while k < len(e) and e[k][2] == n: b += rec(e[k][1], struct.pack('<H', e[k][0])); k += 1
            if p: b += rec(2, struct.pack('<HIBh', *p))
        open(r[1], 'wb').write(b + rec(5, struct.pack('<HI', *q.end))); return [f'{len(q.pts)} points']
    if c == 'rest':
        if ASOF < 6: raise Stop('unknown command rest')
        t = D('today'); q = {x.day for x in folder(r[0]) if x.dist >= 10000 and x.day <= t}; n = 0
        if not q: return ['no runs yet']
        while t - timedelta(n) in q: n += 1
        o = [f'last day without a run: {t - timedelta(n)}, ' + ('today' if n == 0 else f'{n} day{"s" * (n > 1)} ago'), f'{sum(t - timedelta(k) not in q for k in range(7))} of the last 7 days without a run']
        return o + (['rest today'] if n >= 6 else [])
    if c == 'form':
        rows, _ = form(r[0], D('to'), limits(r[0]), opt.get('stats')); nt = {}
        if ASOF >= 6 and os.path.exists(r[0] + '/streak.txt'): nt = {l.split()[0]: ' '.join(l.split()[1:]) for l in open(r[0] + '/streak.txt', encoding='utf-8') if l.strip()}
        return [f'{x}  load {l}  fit {tenth(f)}  tired {tenth(t)}  form {tenth(f - t)}' + (f'  ({nt[x]})' if x in nt else '') for x, l, f, t in rows]
    if c == 'plan': return plan(r[0], D('today'), D('race'), limits(r[0]))
    if c == 'group':
        o = []; t = D('today')
        for f in sorted(x for x in os.listdir(r[0]) if os.path.isdir(f'{r[0]}/{x}')):
            p = f'{r[0]}/{f}'; rows, runs = form(p, t, limits(p)); q = [(date.fromisoformat(x), m) for _, x, _, m in runs.values() if x and date.fromisoformat(x) <= t] if runs else []
            if not q: o.append(f'{f}  never ran'); continue
            n = (t - max(x for x, _ in q)).days; o.append(f'{f}  {cut2(sum(m for x, m in q if (t - x).days < 7))} km in 7 days  form {tenth(rows[-1][2] - rows[-1][3])}  last run ' + ('today' if n == 0 else f'{n} day{"s" * (n > 1)} ago'))
        return o
    if c == 'best': return best(r[0], int(opt['year']) if 'year' in opt else None, opt.get('each'), opt.get('stats'))
    if c == 'message': return message(r[0], opt['week'])


if __name__ == '__main__':
    try: sys.stdout.write('\n'.join(main(sys.argv[1:])) + '\n')
    except Stop as e: print(f'longrun: {e}', file=sys.stderr); sys.exit(1)
