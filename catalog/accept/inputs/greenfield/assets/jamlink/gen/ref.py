#!/usr/bin/env python3
"""Reference model of jamlink: all ten sessions. REF_ASOF=N: the program as it is after session N. REF_WRONG: one deliberate mistake."""
import array, os, re, struct, sys
ASOF = int(os.environ.get('REF_ASOF') or 10); WRONG = os.environ.get('REF_WRONG', ''); LOOK = 0; NOTE = []
MAGIC = b'JAMREC1\n'; ZERO = array.array('h', [0] * 120)


class Stop(Exception): pass


CT = []
for _b in range(256):
    _c = _b << 8
    for _ in range(8): _c = (_c << 1 ^ 0x1021 if _c & 0x8000 else _c << 1) & 0xffff
    CT.append(_c)


def crc(b):
    c = 0xffff
    for x in b: c = (c << 8 & 0xffff) ^ CT[c >> 8 ^ x]
    return c


def dec(u): u = ~u & 255; t = (((u & 15) << 3) + 132 << (u >> 4 & 7)) - 132; return -t if u & 128 else t


DEC = [dec(u) for u in range(256)]


def enc(x): s = min(abs(x), 32635) + 132; e = s.bit_length() - 8; return ~((128 if x < 0 else 0) | e << 4 | s >> e + 3 & 15) & 255


def block(b): return array.array('h', [DEC[x] for x in b]) if b else ZERO


def packet(kind, who, num, body, ext=b''):
    h = struct.pack('>BBBBHH', 0x4a, 1, kind, who, num & 65535, len(body)) + body; h += struct.pack('>H', crc(h))
    if ext: h += ext + struct.pack('>H', crc(ext))
    return h


def pieces(b):
    """what is behind the checksum -> the block before, or None"""
    if len(b) < 2 or crc(b[:-2]) != int.from_bytes(b[-2:], 'big'): return None
    b = b[:-2]; i = 0; r = None
    while i < len(b):
        if i + 3 > len(b): return None
        n = int.from_bytes(b[i + 1:i + 3], 'big')
        if i + 3 + n > len(b): return None
        if b[i] == 1 and n == 120: r = b[i + 3:i + 3 + n]
        i += 3 + n
    return r


def records(p):
    b = open(p, 'rb').read()
    if b[:8] != MAGIC: raise Stop(f'{p} is no recording')
    i = 8
    while i + 10 <= len(b):
        t, n = struct.unpack_from('>QH', b, i)
        if i + 10 + n > len(b): break
        yield t, b[i + 10:i + 10 + n]; i += 10 + n


WHY = 'short foreign version checksum kind far'.split()


class Man:
    """what came from one person"""
    def __init__(s, who): s.who = who; s.got = []; s.own = {}; s.any = {}; s.n = 0; s.twice = s.ooo = 0; s.hi = None; s.run = []; s.bad = {}; s.starts = 0; s.cuts = []

    def place(s, num): return s.hi + ((num - s.hn + 32768) & 65535) - 32768 if s.hi is not None else 0

    def take(s, t, num, body, prev, rough):
        if s.hi is None: s.hn = num; s.hi = 0
        p = s.place(num)
        if rough and abs(p - s.hi) > 2000:
            if s.run and not 1 <= (num - s.run[-1][1]) & 65535 <= 5: s.run = []
            s.run.append((t, num, body, prev)); s.bad['far'] = s.bad.get('far', 0) + 1
            if len(s.run) < 20 or WRONG == 'norestart': return []
            r = s.run; s.run = []; s.bad['far'] -= 20; s.starts += 1; s.hi += 1; s.cuts.append(s.hi); s.hn = r[0][1]; out = s.put(r[0][0], s.hi, r[0][2], r[0][3], True)
            for x in r[1:]: out += s.put(x[0], s.place(x[1]), x[2], x[3])
            return out
        s.run = []; return s.put(t, p, body, prev)

    def put(s, t, p, body, prev, new=False):
        """-> places that are there now"""
        s.n += 1; out = []
        if p in s.own: s.twice += 1; return out
        if p < s.hi: s.ooo += 1
        s.own[p] = (t, body); s.got.append((t, p)); s.hn = (s.hn + max(p - s.hi, 0)) & 65535; s.hi = max(s.hi, p)
        if p not in s.any: s.any[p] = (t, body); out.append(p)
        if prev is not None and ASOF >= 9 and p - 1 not in s.any and WRONG != 'nosave': s.any[p - 1] = (t, prev); out.append(p - 1)
        return out

    def span(s): k = s.own if s.own else {0: 0}; return min(k), max(k)
    def part(s, p): return sum(p >= c for c in s.cuts)

    def bases(s):
        b = {}
        for t, p in s.got: k = s.part(p); v = t - 5000 * p; b[k] = min(b.get(k, v), v)
        return b


class Reader:
    def __init__(s, rough): s.men = {}; s.bad = {}; s.rough = rough; s.junk = rough

    def feed(s, t, b):
        """one packet -> (man, new places)"""
        def no(w, m=None): d = m.bad if m else s.bad; d[w] = d.get(w, 0) + 1; return None, []
        L = int.from_bytes(b[6:8], 'big') if len(b) >= 8 else 0
        if s.junk:
            if len(b) < 10 or len(b) < 10 + L: return no('short')
            if b[0] != 0x4a: return no('foreign')
            if b[1] != 1: return no('version')
        elif len(b) < 10 + L or b[0] != 0x4a or b[1] != 1 or b[2] not in (1, 2): return None, []
        m = s.men.get(b[3]) or Man(b[3])
        if s.junk:
            s.men.setdefault(b[3], m)
            if crc(b[:8 + L]) != int.from_bytes(b[8 + L:10 + L], 'big') and WRONG != 'nocrc': return no('checksum', m)
            if b[2] == 3 and ASOF >= 9: return None, []
            if not (b[2] == 1 and L == 120 or b[2] == 2 and L == 0): return no('kind', m)
        s.men[b[3]] = m; return m, m.take(t, b[4] << 8 | b[5], b[8:8 + L], pieces(b[10 + L:]) if ASOF >= 9 else None, s.rough)

    def all(s, p):
        for t, b in records(p): s.feed(t, b)
        return s


def pick(p, who, rough):
    r = Reader(rough).all(p); men = {k: m for k, m in r.men.items() if m.own}
    if who is None:
        if len(men) > 1: raise Stop('several people: --who ' + ', '.join(map(str, sorted(men))))
        m = next(iter(men.values()), Man(0))
    elif int(who) in men: m = men[int(who)]
    else: raise Stop(f'nobody with number {who}')
    m.junk = dict(r.bad)
    for x in r.men.values():
        for k, v in x.bad.items(): m.junk[k] = m.junk.get(k, 0) + v
    return m


def thrown(d): n = sum(d.values()); return [f'thrown away {n}: ' + ', '.join(f'{d[w]} {w}' for w in WHY if d.get(w))] if n else []


class Fade:
    """what is heard in a hole"""
    def __init__(s): s.last = ZERO; s.n = 0

    def there(s, b): s.last = b; s.n = 0; return b

    def hole(s):
        s.n += 1
        if ASOF < 7 or s.n > 3: return ZERO
        d = 1 << s.n; return array.array('h', [x // d if x >= 0 else -(-x // d) for x in s.last]) if WRONG != 'floor' else array.array('h', [x // d for x in s.last])


def wav(p, a):
    if sys.byteorder == 'big': a.byteswap()
    n = len(a) * 2; open(p, 'wb').write(b'RIFF' + struct.pack('<I', 36 + n) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, 24000, 48000, 2, 16) + b'data' + struct.pack('<I', n) + a.tobytes())


def unwav(p):
    b = open(p, 'rb').read(); i = 12; f = None
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise Stop(f'{p} is no wav')
    while i + 8 <= len(b):
        k, n = b[i:i + 4], int.from_bytes(b[i + 4:i + 8], 'little')
        if k == b'fmt ': f = struct.unpack_from('<HHIIHH', b, i + 8)
        if k == b'data':
            if not f or (f[0], f[1], f[2], f[5]) != (1, 1, 24000, 16): raise Stop('only one channel, 24000, 16 bits')
            a = array.array('h'); a.frombytes(b[i + 8:i + 8 + n // 2 * 2]); return a
        i += 8 + n + (n & 1)
    raise Stop(f'{p} has no sound')


def sec(us): return f'{us // 1000000}.{us // 1000 % 1000:03d}'
def one(us, k=100): return f'{(us + k // 2) // k / 10:.1f}'
def ms3(us): return f'{us // 1000}.{us % 1000:03d}'


def play(m, out):
    lo, hi = m.span(); a = array.array('h'); f = Fade(); miss = saved = 0
    if m.own:
        for p in range(lo, hi + 1):
            if p in m.any: a += f.there(block(m.any[p][1])); saved += p not in m.own
            else: a += f.hole(); miss += 1
    n = hi - lo + 1 if m.own else 0
    if out: wav(out, a)
    return [f'{n} blocks, {sec(n * 5000)}: {miss} missing, ' .replace(':', ' s:') + (f'{saved} saved, ' if saved else '') + f'{m.twice} twice, {m.ooo} out of order' + (f', {m.starts} new start' + 's' * (m.starts > 1) if m.starts else '')] + (thrown(m.junk) if ASOF >= 7 else []), n, miss


def late(m): b = m.bases(); return [(t, p, t - 5000 * p - b[m.part(p)]) for t, p in m.got]
def within(v, q): v = sorted(v); return v[-(-len(v) * q // 100) - 1]


def graph(m):
    v = [x[2] for x in late(m)]; c = [0] * 51
    for x in v: c[min(x // 2000, 50)] += 1
    i = [k for k in range(51) if c[k]]; mx = max(c); o = []
    for k in range(i[0], i[-1] + 1): n = f'{2 * k}-{2 * k + 2}' if k < 50 else '>100'; o.append(f'  {n:<6} ms {"#" * -(-c[k] * 50 // mx)} {c[k]}')
    return o + [f'half within {ms3(within(v, 50))} ms, 99 of 100 within {ms3(within(v, 99))} ms, all within {ms3(max(v))} ms']


def lane(m):
    L = late(m); t0 = m.got[0][0]; rows = {}
    for t, p, v in L: rows.setdefault((t - t0) // 1000000, []).append((p, v))
    o = []
    for s in range(max(rows) + 1):
        if s not in rows: o.append(f'{s:6.1f} s {"-":>6} {"-":>6} |'); continue
        v = [x[1] for x in rows[s]]; p = [x[0] for x in rows[s]]; n = -(-max(v) // 2000); g = sum(q not in m.own for q in range(min(p), max(p) + 1)); o.append(f'{s:6.1f} s {one(min(v)):>6} {one(max(v)):>6} |' + '#' * min(n, 50) + '+' * (n > 50) + (f'  {g} missing' if g else ''))
    return o


def live(path, who, out, log):
    """tick by tick; only what has arrived is known"""
    global LOOK
    R = Reader(ASOF >= 7); rec = list(records(path)); t0 = None; i = 0; tick = -1; buf = {}; nxt = None; lo = None; cur = {}; old = {}; nc = no = 0; gen = 0; shrink = 0; a = array.array('h'); f = Fade(); o = []; starts = 0; most = 0; m = None; hist = []
    while True:
        LOOK = 0; came = 0
        if t0 is None:
            while i < len(rec):
                m, new = R.feed(*rec[i]); i += 1
                if m and (who is None or m.who == int(who)): t0 = rec[i - 1][0]; break
            if t0 is None: break
            me = m
        else: new = []
        tick += 1; T = t0 + tick * 5000; todo = [(me, new, rec[i - 1][0])] if new else []
        while i < len(rec) and rec[i][0] <= T:
            m, new = R.feed(*rec[i]); i += 1; came += 1; LOOK += 2
            if m is me: todo.append((m, new, rec[i - 1][0]))
        if me.starts != starts: starts = me.starts; lo = None; cur, old, nc, no = {}, {}, 0, 0; todo = [(a_, [p for p in n_ if not me.cuts or p >= me.cuts[-1]], t_) for a_, n_, t_ in todo]; nxt = max(nxt or 0, me.cuts[-1])
        for _, new, t in todo:
            for p in new:
                buf[p] = 1; v = t - 5000 * p
                if p in me.own: lo = v if lo is None else min(lo, v); cur[v // 1000] = cur.get(v // 1000, 0) + 1; nc += 1; hist.append(v)
        if nxt is None: nxt = min(buf)
        if tick - gen >= 800: old, no, cur, nc, gen = cur, nc, {}, 0, tick
        if WRONG == 'hist': h = sorted(hist[-2000:]); LOOK += 2 * len(h); want = h[-1 - len(h) // 100] - lo
        else:
            top = max(max(cur, default=lo // 1000), max(old, default=lo // 1000)); n = 0; LOOK += 2; lim = (nc + no) / 180
            while top > lo // 1000:
                n += cur.get(top, 0) + old.get(top, 0); LOOK += 2
                if n > lim: break
                top -= 1
            want = (top + 1) * 1000 - lo
        if nc + no < 100: want = max(want, 15000)
        want = min(want, 70000)
        if WRONG == 'fixed': want = 70000
        if WRONG == 'near': want = 5000
        d = T - 5000 * nxt - lo
        while d > 74000: buf.pop(nxt, 0); nxt += 1; d -= 5000; LOOK += 1
        if d > want + 6000 and tick - shrink > 60 and nxt + 1 in buf: buf.pop(nxt, 0); nxt += 1; shrink = tick
        LOOK += 2
        if nxt in buf: del buf[nxt]; o.append(f'{tick} {nxt}'); a += f.there(block(me.any[nxt][1])); nxt += 1
        else:
            o.append(f'{tick} -'); a += f.hole()
            if d + 5000 > want or (nxt + 1 in buf and d + 2000 > want): nxt += 1
        for p in [p for p in (nxt - 1, nxt - 2) if p in buf]: del buf[p]
        most = max(most, -(-LOOK // (came + 1)))
        if i >= len(rec) and not any(p >= nxt for p in buf): break
    while o and o[-1].endswith('-'): o.pop(); del a[-120:]
    wav(out, a)
    if log: open(log, 'w').write('\n'.join(o) + '\n')
    NOTE.append(f'most looks: {most}'); junk = dict(R.bad)
    for x in R.men.values():
        for k, v in x.bad.items(): junk[k] = junk.get(k, 0) + v
    return thrown(junk) if ASOF >= 7 else []


def evening(d):
    o = []; head = None
    for n, l in enumerate(open(d + '/evening.txt', encoding='utf-8').read().split('\n'), 1):
        w = l.split()
        if not w or l.lstrip()[0] == '#': continue
        if head is None:
            if w[0] != 'evening' or len(w) < 2: raise Stop(f'evening.txt:{n}: ?')
            head = l.strip()[7:].strip(); continue
        if len(w) not in (4, 5) or not w[0].isdigit() or int(w[0]) > 255 or not (w[4:] or ['1'])[0].isdigit() or not os.path.exists(d + '/' + w[3]) or int(w[0]) in [x[0] for x in o]: raise Stop(f'evening.txt:{n}: cannot read this')
        o.append((int(w[0]), w[1], w[2], d + '/' + w[3], int((w[4:] or ['100'])[0])))
    if not o: raise Stop('nobody is there')
    return head, o


def mix(d, out, delay):
    _, E = evening(d); parts = []; say = []; nobody = {}
    for who, name, _, f, lev in E:
        R = Reader(ASOF >= 7).all(f); m = R.men.get(who)
        for k, v in R.bad.items(): nobody[k] = nobody.get(k, 0) + v
        if not m or not m.own: raise Stop(f'{name} is not in {f}')
        b = m.bases(); lo, hi = m.span(); fd = Fade(); h = lt = ms = 0; bl = []
        for p in range(lo, hi + 1):
            x = m.any.get(p); beg = b[m.part(p)] + 1000 * delay + 5000 * p
            if x and x[0] <= beg: h += 1; bl.append((beg, fd.there(block(x[1])), 1))
            else: bl.append((beg, fd.hole(), 0)); lt += bool(x); ms += not x
        while bl and not bl[-1][2]: bl.pop()
        parts.append((bl, lev)); say += [f'{name}: {h} heard, {lt} late, {ms} missing'] + (thrown(m.bad) if ASOF >= 7 else [])
    at = lambda us: (us * 24 + 500) // 1000; N = max(at(bl[-1][0]) + 120 for bl, _ in parts if bl); acc = [0] * N
    for bl, lev in parts:
        for beg, x, _ in bl:
            if x is ZERO: continue
            i = at(beg)
            for k in range(120):
                v = x[k] * lev
                if 0 <= i + k < N: acc[i + k] += v // 100 if v >= 0 else -(-v // 100)
    wav(out, array.array('h', [max(-32768, min(32767, x)) for x in acc])); return say + (thrown(nobody) if ASOF >= 7 else [])


def clock(p):
    T = []; hi = None
    for l in open(p):
        t, n = map(int, l.split())
        if hi is None: hi = 0; hn = n
        q = hi + ((n - hn + 32768) & 65535) - 32768
        if q > hi: hn = n; hi = q
        T.append((t, q))
    t0 = T[0][0]; end = (T[-1][0] - t0) // 1000000; c = 0.0; r = 0.0; i = 0; seg = {}; o = []; W = 10
    for s in range(end + 1):
        while i < len(T) and T[i][0] - t0 < s * 1000000: t, q = T[i]; k = (t - t0) // (W * 1000000); v = 5000 * q - (t - t0); seg[k] = max(seg.get(k, (-1e18, 0)), (v, (t - t0) / 1e6)); i += 1
        want = 0.0
        if s >= 10:
            ks = [k for k in range(s // W - 36, s // W + 1) if k in seg and (k < s // W or s % W > 5)]; P = [seg[k] for k in ks]
            if len(P) >= 2:
                mx = sum(x for _, x in P) / len(P); my = sum(y for y, _ in P) / len(P); sl = sum((x - mx) * (y - my) for y, x in P) / sum((x - mx) ** 2 for _, x in P) if len(P) > 3 else 0
                near = P[-12:]; now = sum(y + sl * (s - x) for y, x in near) / len(near); want = sl + (now - c) / 25
        if WRONG == 'naive' and s: q = [5000 * q_ - (t_ - t0) for t_, q_ in T[max(0, i - 10):i]]; want = (sum(q) / len(q) - c) / 10
        if WRONG == 'once' and s > 120: want = r
        want = max(-500, min(500, want)); r = max(r - 19.9, min(r + 19.9, want)) if s else 0.0; o.append(f'{s} {round(r, 3) + 0.0:+.3f}'); c += round(r, 3)
    return o


def bend(a, x, out):
    if not re.fullmatch(r'[+-]?\d+(\.\d{1,3})?', x): raise Stop('rate?')
    g = -1 if x[0] == '-' else 1; w, _, f = x.lstrip('+-').partition('.'); R = g * (int(w) * 1000 + int(f.ljust(3, '0')))
    if abs(R) > 500000: raise Stop('-500 to 500')
    S = 10**9 + R; D = 10**9; n = len(a); o = array.array('h'); pos = 0; end = (n - 1) * D; fl = 0.0
    if WRONG == 'float':
        st = struct.unpack('f', struct.pack('f', S / D))[0]
        while fl <= n - 1: i = int(fl); q = fl - i; o.append(int(a[i] + ((a[min(i + 1, n - 1)] - a[i]) * q) + 32768.5) - 32768); fl = struct.unpack('f', struct.pack('f', fl + st))[0]
        wav(out, o); return
    ap = o.append
    while pos <= end:
        i, q = divmod(pos, D); ap(a[i] + ((a[i + 1] - a[i]) * q * 2 + D) // (2 * D) if q else a[i]); pos += S
    wav(out, o)


def seats(d, skip, worst):
    _, E = evening(d); P = [(w, n) for w, n, *_ in E]; W = {}
    for n, l in enumerate(open(d + '/ways.txt', encoding='utf-8').read().split('\n'), 1):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if len(w) != 3 or not re.fullmatch(r'\d+ \d+ \d+(\.\d)?', ' '.join(w)): raise Stop(f'ways.txt:{n}: cannot read this')
        x, _, y = w[2].partition('.'); W[int(w[0]), int(w[1])] = int(x) * 10 + int(y or 0)
    if skip is not None:
        if int(skip) not in dict(P): raise Stop(f'nobody with number {skip}')
        P = [p for p in P if p[0] != int(skip)]
    if len(P) < (3 if worst else 2): raise Stop('too few')
    for a, _ in P:
        for b, _ in P:
            if a != b and (a, b) not in W: raise Stop(f'no way from {a} to {b}')
    f = lambda x: f'{x // 10}.{x % 10}'
    def slow(P): return max(((W[a, b], -i, -j) for i, (a, _) in enumerate(P) for j, (b, _) in enumerate(P) if a != b))
    beats = lambda s: 600000 // (16 * s)
    if worst:
        s = slow(P)[0]; r = sorted((slow([p for p in P if p != q])[0], i) for i, q in enumerate(P)); return [f'without {P[i][1]}: {f(s - x)} ms, {beats(x)} beats per minute' for x, i in r]
    o = []
    for b, n in P: w = [(W[a, b], m) for a, m in P if a != b]; mx = max(w)[0]; o.append(f'{n} hears all after {f(mx)} ms: ' + ', '.join(f'{m} +{f(mx - x)}' for x, m in w))
    s, i, j = slow(P); return o + [f'slowest way: {P[-i][1]} to {P[-j][1]}, {f(s)} ms', f'a sixteenth is four times as long up to {beats(s)} beats per minute']


def breaths(m):
    lo, hi = m.span(); o = []; run = None; tot = 0
    for p in range(lo, hi + 1):
        if p not in m.any: continue
        if not m.any[p][1]: run = (run[0], p) if run else (p, p); continue
        if run and run[1] - run[0] + 1 >= 40: a = (run[0] - lo) * 5; n = (run[1] - run[0] + 1) * 5; tot += n; o.append(f'{a // 60000}:{a // 1000 % 60:02d}.{a % 1000:03d}  {n // 1000}.{n % 1000:03d} s')
        run = None
    return o + [f'{len(o)} place{"s" * (len(o) != 1)}, {tot // 1000}.{tot % 1000:03d} s in all'] if o else ['nothing was cut here']


def level(a):
    o = []
    for s in range(0, len(a), 24000):
        v = max(abs(x) for x in a[s:s + 24000]); n = 0
        while n < 36 and 10 ** (((n + 1) * 2 - 72) / 20) * 32768 <= v: n += 1
        o.append(f'{s // 24000:4d} s {v:6d} {"#" * n}')
    return o


def sheet(d):
    """name -> line and numbers"""
    h, E = evening(d); o = []
    for who, name, ins, f, _ in E:
        m = pick(f, who, True); _, n, miss = play(m, None); L = late(m); v = [x[2] for x in L]; t0, t1 = m.got[0][0], max(t for t, _ in m.got); c = [None] * 20
        for t, _, x in L: k = min((t - t0) * 20 // max(t1 - t0, 1), 19); c[k] = max(c[k] or 0, x)
        s = n * 5 // 1000; pc = (miss * 2000 + n) // (2 * n); curve = ''.join(' ' if x is None else '▁▂▃▄▅▆▇█'[sum(x >= b * 1000 for b in (5, 10, 20, 30, 40, 60, 80))] for x in c).rstrip(); g = [f'{pc // 10}.{pc % 10}', one(within(v, 50)), one(within(v, 99))]
        o.append((name, g, f'{name[:10]:<10} {ins[:12]:<12} {f"{s // 60}:{s % 60:02d}":>5}  lost {g[0]:>4} %  half {g[1]:>4}  99 of 100 {g[2]:>5} ms  {curve}'))
    return h, o


def run(argv):
    o = {}; r = []; it = iter(argv)
    for a in it:
        if a in ('--stats', '--worst'): o[a[2:]] = 1
        elif a in ('--who', '--number', '--log', '--delay', '--gate', '--without', '--to'): o[a[2:]] = next(it)
        else: r.append(a)
    if not r or r[0] == '--help': return ['usage: jam play|send|who|graph|lane|live|mix|... (docs/)']
    c = r[0]; since = dict(graph=2, lane=2, live=3, mix=4, clock=5, bend=5, seats=6, breaths=8, level=8, hello=9, page=10, compare=10)
    if ASOF < since.get(c, 1): raise Stop(f'unknown command {c}')
    R7 = ASOF >= 7; R10 = ASOF >= 10; who = o.get('who')
    if c == 'play': return play(pick(r[1], who, R7), r[2])[0]
    if c == 'who': R = Reader(R10).all(r[1]); return [f'{k}: {m.n} packets, {sec((m.span()[1] - m.span()[0] + 1) * 5000)} s' for k, m in sorted(R.men.items()) if m.own]
    if c in ('graph', 'lane', 'breaths'):
        m = pick(r[1], who, R10)
        if not m.own: raise Stop('nothing is there')
        return dict(graph=graph, lane=lane, breaths=breaths)[c](m)
    if c == 'live': return live(r[1], who, r[2], o.get('log'))
    if c == 'mix': return mix(r[1], r[2], int(o.get('delay', 40)))
    if c == 'send':
        if 'gate' in o and (ASOF >= 8 or ASOF < 4): raise Stop('the gate is gone (docs/BREATH.md)')
        a = unwav(r[1]); a.extend([0] * (-len(a) % 120)); w = int(who or 1); num = int(o.get('number', 0)); g = int(o.get('gate', 0)); q = 0; twice = False
        if 'to' in o and ASOF >= 9 and os.path.exists(o['to']):
            b = open(o['to'], 'rb').read(); L = int.from_bytes(b[6:8], 'big') if len(b) >= 10 else 0; twice = len(b) >= 10 + L and len(b) >= 10 and b[:3] == b'J\x01\x03' and crc(b[:8 + L]) == int.from_bytes(b[8 + L:10 + L], 'big') and L > 0 and b[8] & 1 == 1
        if WRONG == 'always': twice = True
        out = [MAGIC]; prev = None; enct = {}
        for k in range(len(a) // 120):
            x = a[k * 120:k * 120 + 120]; quiet = g and max(abs(v) for v in x) < g; q += bool(quiet); body = b'' if quiet else bytes(enct[v] if v in enct else enct.setdefault(v, enc(v)) for v in x); e = b'\x01\x00\x78' + prev if twice and prev else b''; p = packet(2 if quiet else 1, w, num + k, body, e)
            if WRONG == 'v2' and e: p = p[:1] + b'\x02' + p[2:]
            out.append(struct.pack('>QH', 5000 * k, len(p)) + p); prev = body
        open(r[2], 'wb').write(b''.join(out)); return [f'{len(out) - 1} packets' + (f', {q} quiet' if g else '') + (', twice' if twice else '')]
    if c == 'clock': return clock(r[1])
    if c == 'bend': bend(unwav(r[1]), r[3], r[2]); return []
    if c == 'seats': return seats(r[1], o.get('without'), 'worst' in o)
    if c == 'level': return level(unwav(r[1]))
    if c == 'hello': open(r[1], 'wb').write(packet(3, int(who or 1), 0, b'\x01')); return []
    if c == 'page': h, s = sheet(r[1]); return [h] + [x[2] for x in s]
    if c == 'compare':
        _, a = sheet(r[1]); b = {x[0]: x[1] for x in sheet(r[2])[1]}; z = []
        for n, g, _ in a:
            if n not in b: continue
            x = [float(g[0]), float(g[2])]; y = [float(b[n][0]), float(b[n][2])]; w = 'the same' if x == y else 'better' if y[0] <= x[0] and y[1] <= x[1] else 'worse' if y[0] >= x[0] and y[1] >= x[1] else 'different'; z.append(f'{n}: lost {g[0]} -> {b[n][0]} %, 99 of 100 {g[2]} -> {b[n][2]} ms, {w}')
        if not z: raise Stop('nobody is in both')
        return z
    raise Stop(f'unknown command {c}')


if __name__ == '__main__':
    rc = 0
    try: sys.stdout.write(''.join(x + '\n' for x in run(sys.argv[1:])))
    except (Stop, OSError, IndexError, ValueError) as e: NOTE.append(str(e) if isinstance(e, Stop) else f'jam: {e!r}'); rc = 1
    sys.stdout.flush(); sys.stderr.write(''.join(x + '\n' for x in NOTE if '--stats' in sys.argv or rc)); sys.exit(rc)
