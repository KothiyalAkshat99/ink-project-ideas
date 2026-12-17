#!/usr/bin/env python3
"""Reference model of tallyroom: all ten sessions. REF_ASOF=N: the program as it is after session N. REF_WRONG: one deliberate mistake."""
import csv, hashlib, heapq, os, re, sys
from datetime import date
from fractions import Fraction as F
ASOF = int(os.environ.get('REF_ASOF') or 10); WRONG = os.environ.get('REF_WRONG', '')
OURS = dict(quota='droop', ranks='all', ties='draw', values='exact', surplus='all', empty='stay')


class Stop(Exception): pass


def clean(l):
    l = l.replace('\ufeff', '').split('#')[0].strip()
    if not l or re.match(r'(?i)closed\b', l): return None
    n, _, r = l.partition(' ') if ' ' in l else l.partition('\t'); r = re.sub(r'\s', '', r).upper()
    if ASOF >= 2: r = re.sub('[,/-]', '>', r); n = n.zfill(4)
    return n, r


def lines(p): return [x for x in map(clean, open(p, encoding='utf-8-sig').read().split('\n')) if x]


def shut(p):
    m = re.fullmatch(r'closed (\d\d:\d\d) ([^,]+), ?([^,]+)', ([x.strip() for x in open(p, encoding='utf-8-sig').read().split('\n') if x.strip()] or [''])[-1])
    return None if not m else '' if m[2].strip().lower() == m[3].strip().lower() else f'{m[1]} {m[2].strip()}, {m[3].strip()}'


class Election:
    def __init__(s, d):
        s.d = d; s.h = {}; s.cand = []; cur = None
        for l in open(d + '/election.txt', encoding='utf-8').read().split('\n'):
            if l.startswith(' ') and l.strip(): k, _, v = l.strip().partition(' '); s.cand.append((k, v)); continue
            k, q, v = l.partition(':')
            if q: s.h[k.strip()] = v.strip()
        s.name = dict(s.cand); s.full = lambda c: f'{c} {s.name[c]}'; s.draw = s.h['draw'].split(); s.seats = int(s.h['seats']); s.out0 = s.h.get('withdrawn', '').split() if ASOF >= 3 else []
        s.rules = dict(OURS)
        if 'rules' in s.h and ASOF >= 8: s.read_rules(os.path.join(d, s.h['rules']))
        b = d + '/boxes'; s.box = {}
        for f in (os.listdir(b) if os.path.isdir(b) else []):
            p = f[:-4].split('.'); s.box.setdefault(p[0], {})[p[1] if len(p) > 1 else ''] = f'{b}/{f}'
        s.key = lambda n: (0, int(n), '') if n.isdigit() else (1, 0, n); s.boxes = sorted(s.box, key=s.key)

    def read_rules(s, p):
        seen = set(); ok = dict(quota='droop|hare', ranks=r'all|[1-9]\d*', ties='draw|earlier')
        if ASOF >= 9: ok |= dict(values='exact|cut [0-6]', surplus='all|last', empty='stay|free')
        for i, l in enumerate(open(p, encoding='utf-8').read().split('\n'), 1):
            l = l.split('#')[0].strip()
            if not l: continue
            k, q, v = [x.strip() for x in l.partition(':')]
            if not q or k not in ok or k in seen or not re.fullmatch(ok[k], v): raise Stop(f'{os.path.basename(p)}:{i}: not a rule: {l}')
            seen.add(k); s.rules[k] = v

    def state(s, b):
        """closed text, 'open', ..."""
        if b not in s.box: return 'not here'
        c = [shut(p) for t, p in sorted(s.box[b].items()) if t != 'decided']
        if None in c: return 'open'
        if '' in c: return 'open (two names are needed)'
        return 'closed ' + ' / '.join(dict.fromkeys(c))

    def check_open(s):
        if 'boxes' in s.h and ASOF >= 6:
            o = [b for b in s.h['boxes'].split() if not s.state(b).startswith('closed')]
            if o: raise Stop('not closed yet: box ' + ', '.join(o))

    def decided(s, b): return dict(lines(s.box[b]['decided'])) if 'decided' in s.box[b] else {}

    def diffs(s, b):
        """-> [(number, a text, b text, note)]"""
        f = s.box[b]; dec = s.decided(b); sides = [f[t] for t in ('a', 'b') if t in f] or [f['']]; m = []
        for p in sides:
            q = {}
            for n, r in lines(p): q.setdefault(n, []); r in q[n] or q[n].append(r)
            m.append(q)
        if len(m) == 1: m = m * 2
        lo, hi = map(int, s.h['printed'].split('-')) if 'printed' in s.h else (0, 10**9); o = []
        for n in sorted(set(m[0]) | set(m[1]), key=lambda n: (int(n) if n.isdigit() else 0, n)):
            if n in dec: continue
            bad = not (n.isdigit() and lo <= int(n) <= hi)
            if m[0].get(n) != m[1].get(n) or len(m[0][n]) > 1 or bad: t = [' / '.join(x or '-' for x in q[n]) if n in q else 'no line' for q in m]; o.append((n, *t, '  (not printed)' if bad else ''))
        return o

    def ballots(s):
        """-> [(number, written, box)]"""
        s.check_open(); o = []; bad = [(b, len(s.diffs(b))) for b in s.boxes if ASOF >= 2 and set(s.box[b]) != {''}]
        if any(n for _, n in bad): raise Stop(f'{sum(n for _, n in bad)} differences in box ' + ', '.join(b for b, n in bad if n))
        for b in s.boxes:
            f = s.box[b]; q = dict(lines(f.get('a') or f.get('') or f['b']))
            for n, r in s.decided(b).items(): q[n] = r
            o += [(n, r, b) for n, r in q.items() if r.lower() != 'none']
        return sorted(o, key=lambda x: (int(x[0]), x[0]))

    def names(s, w):
        """what counts of a written ballot"""
        o = []; t = w.split('>')
        if t[-1] == '': t.pop()
        for x in t:
            if x not in s.name or x in o: break
            o.append(x)
        return o if s.rules['ranks'] == 'all' else o[:int(s.rules['ranks'])]

    def prefs(s, bs=None):
        bs = s.ballots() if bs is None else bs; return {n: s.names(w) for n, w, _ in bs if w and s.names(w)}

    def head(s, bs):
        bl = sum(not w for _, w, _ in bs); sp = sum(bool(w) and not s.names(w) for _, w, _ in bs)
        return [f'{s.h["title"]}, {s.h["date"]}', f'{len(bs)} ballot{"s" * (len(bs) != 1)}, {bl} blank' + (f', {sp} spoilt' if sp else '')]

    def show(s, v, short=False):
        v = F(v)
        if s.rules['values'] != 'exact': d = int(s.rules['values'][4:]); n = int(v * 10**d); return f'{n // 10**d}.{n % 10**d:0{d}d}' if d else str(n)
        if v.denominator == 1: return str(v.numerator)
        if short: n = int(v * 100); return f'{n // 100}.{n % 100:02d}'
        w = v.numerator // v.denominator; r = v - w; return (f'{w} ' if w else '') + f'{r.numerator}/{r.denominator}'


class Round: pass


def count(E, prefs):
    """both kinds of election -> rounds, elected"""
    chair = E.seats == 1; names = [c for c, _ in E.cand if c not in E.out0]; valid = len(prefs); exact = E.rules['values'] == 'exact'; cut = None if exact else 10**int(E.rules['values'][4:])
    quota = None if chair else valid // (E.seats + 1) + 1 if E.rules['quota'] == 'droop' else -(-valid // E.seats)
    gone = set(); elected = []; passed = set(); hist = []; at = {}; val = {n: F(1) for n in prefs}; keep = {n: {} for n in prefs}; last = {c: [] for c in names}; lost = F(0); rounds = []
    if WRONG == 'float': val = {n: 1.0 for n in prefs}
    def nxt(n):
        L = prefs[n]; i = L.index(at[n]) + 1 if at.get(n) else 0
        return next((c for c in L[i:] if c not in gone and c not in elected and c not in E.out0), None)
    for n in prefs: at[n] = nxt(n); at[n] and last[at[n]].append(n)
    def ahead(c):      # sort key: best first
        k = [-votes[c]]
        if E.rules['ties'] == 'earlier': k += [-h[c] for h in hist[::-1]]
        return k + [E.draw.index(c)]
    while 1:
        R = Round(); rounds.append(R); votes = {c: 0 for c in names}; nobody = F(0)
        for n in prefs:
            if at[n]: votes[at[n]] += val[n]
            else: nobody += val[n]
            for c, v in keep[n].items(): votes[c] += v
        R.votes = votes; R.nobody = nobody; R.lost = lost; R.before = list(elected); R.gone = set(gone); R.at = dict(at); R.val = dict(val); R.keep = {n: dict(k) for n, k in keep.items()}; R.new = []; R.out = None; R.passed = None; R.what = {}
        hope = [c for c in names if c not in gone and c not in elected]
        if chair:
            if len(hope) <= 1: elected += hope; R.new = hope; break
        else:
            R.new = sorted([c for c in hope if votes[c] >= quota], key=ahead); elected += R.new; hope = [c for c in hope if c not in R.new]
            if len(elected) >= E.seats: break
            if len(hope) <= E.seats - len(elected): R.new = R.new + sorted(hope, key=ahead); elected += sorted(hope, key=ahead); break
            rich = [c for c in elected if c not in passed and votes[c] > quota]
            if rich:
                c = sorted(rich, key=lambda c: ahead(c))[0]; R.passed = c; R.too = too = votes[c] - quota; passed.add(c); mine = [n for n in prefs if at[n] == c]; move = mine if E.rules['surplus'] == 'all' else [n for n in last[c] if at[n] == c]
                if E.rules['empty'] == 'free': move = [n for n in move if nxt(n)]
                base = sum(val[n] for n in move); to = {n: nxt(n) for n in move}
                for x in names: 
                    if any(t == x for t in to.values()): last[x] = []
                for n in mine:
                    v = val[n]
                    if n not in to: keep[n][c] = v; at[n] = None; val[n] = F(0); continue
                    w = min(v, v * too / base if E.rules['surplus'] == 'all' else F(too) / len(move)); keep[n][c] = v - w; x = w
                    if cut: x = F(int(w * cut), cut); lost += w - x
                    if WRONG == 'cents': x = F(int(w * 100), 100)
                    at[n] = to[n]; val[n] = x; R.what[n] = (x, v - w)
                    if to[n]: last[to[n]].append(n)
                hist.append(votes); continue
        o = sorted(hope, key=ahead)[-1]; R.out = o; gone.add(o); mv = [n for n in prefs if at[n] == o]; to = {n: nxt(n) for n in mv}
        for x in set(to.values()) - {None}: last[x] = []
        for n in mv: at[n] = to[n]; to[n] and last[to[n]].append(n)
        hist.append(votes)
    return rounds, elected, quota


def table(E, bs, short):
    P = E.prefs(bs); rs, el, quota = count(E, P); o = E.head(bs); sh = lambda v: E.show(v, short); chair = E.seats == 1; f = E.full
    if not chair: o.append(f'quota: {quota}')
    for i, R in enumerate(rs, 1):
        o += ['', f'round {i}']
        for c, _ in E.cand:
            if c in E.out0: continue
            if c in R.gone: 
                if not chair: o.append(f'{f(c)}: out')
            else: o.append(f'{f(c)}: {sh(R.votes[c])}' + (' elected' if c in R.before else ''))
        if R.nobody: o.append(('nobody left on the ballot: ' if chair else 'nobody: ') + sh(R.nobody))
        if R.lost: o.append(f'lost: {sh(R.lost)}')
        if not chair: o += [f'together: {sh(sum(R.votes.values()) + R.nobody + R.lost) if not WRONG else len(P)}'] + [f'elected: {f(c)}' for c in R.new]
        if R.passed: o.append(f'passed on: {sh(R.too)} of {f(R.passed)}')
        if R.out: o.append(f'out: {f(R.out)}')
    return o + ['', (f'winner: {f(el[0])}' if el else 'winner: nobody') if chair else 'committee: ' + ', '.join(map(f, el))]


def follow(E, n):
    bs = E.ballots(); n = n.zfill(4); w = {x: r for x, r, _ in bs}
    if n not in w: raise Stop(f'no ballot {n}')
    raw = w[n]; nm = E.names(raw)
    if not raw: return [f'ballot {n}: blank']
    if not nm: return [f'ballot {n}: spoilt ({raw})']
    o = [f'ballot {n}: {">".join(nm)}' + (f' (written: {raw})' if '>'.join(nm) != raw.rstrip('>') else '')]; rs, el, _ = count(E, E.prefs(bs)); f = E.full; s = E.show
    for i, R in enumerate(rs, 1):
        c = R.at[n]; t = f'round {i}: with {f(c) if c else "nobody"}, worth {s(R.val[n])}'; x = []
        if R.val[n] == 0 and not c: t = f'round {i}: nothing left to pass on'
        if c and c in R.new: x.append('elected')
        if c and R.passed == c and n in R.what: x.append(f'passes on {s(R.what[n][0])}, keeps {s(R.what[n][1])}')
        if c and R.out == c: x.append('out, goes on')
        o.append(t + ('; ' + ', '.join(x) if x else ''))
    R = rs[-1]; h = dict(R.keep[n]); c = R.at[n]; e = []
    if c in el: h[c] = h.get(c, 0) + R.val[n]
    e = [f'{s(h[c])} helped to elect {f(c)}' for c in el if h.get(c)]
    if R.at[n] not in el and R.val[n]: e.append(f'{s(R.val[n])} lies with {f(R.at[n]) if R.at[n] else "nobody"}')
    return o + ['in the end: ' + ', '.join(e)]


def pile(E, r, c):
    rs, _, _ = count(E, E.prefs())
    if not 1 <= r <= len(rs) or (c != 'nobody' and c not in E.name): raise Stop('no such round or name')
    R = rs[r - 1]; o = []; t = F(0)
    for n in sorted(R.at, key=int):
        v = (R.val[n] if (R.at[n] or 'nobody') == c else 0) + R.keep[n].get(c, 0)
        if v: o.append(f'{n}  {E.show(v)}'); t += v
    return o + [f'together: {E.show(t)}']


LOOK = 0


def close(E, want=None):
    """fewest added ballots so that another one (or just `want`) wins -> number, winner, ballots"""
    global LOOK
    P = [p for p in E.prefs().values()]; names = [c for c, _ in E.cand if c not in E.out0]; P = [[c for c in p if c in names] for p in P]; win = count(E, E.prefs())[1][0]; idx = {c: i for i, c in enumerate(names)}; dr = {c: E.draw.index(c) for c in names}; memo = {}
    def tally(R):
        if R not in memo:
            t = dict.fromkeys(R, 0)
            for p in P:
                for c in p:
                    if c in R: t[c] += 1; break
            memo[R] = t
        return memo[R]
    full = frozenset(names); h = [(0, 0, full, dict.fromkeys(names, 0), 0, ())]; k = 0; seen = {}
    while h:
        n, _, R, x, pool, path = heapq.heappop(h)
        if len(R) == 1:
            w = next(iter(R))
            if w != win and want in (None, w): return n, w, build(names, tally, dr, path)
            continue
        if WRONG != 'all':
            key = tuple(x[c] for c in sorted(R)); dom = False
            for k2, p2 in seen.setdefault(R, []):      # somebody else got here with no more ballots, as much in the pool and nobody holding more
                if p2 >= pool and all(a <= b for a, b in zip(k2, key)): dom = True; break
            if dom: continue
            seen[R].append((key, pool))
        t = tally(R)
        for e in sorted(R, key=idx.get):
            LOOK += 1
            if want and e == want or (want is None and R - {e} == {win}): continue
            y = {}; inc = 0; he = t[e] + x[e]
            for c in R:
                if c != e: y[c] = max(x[c], he - t[c] + (0 if dr[e] > dr[c] else 1)); inc += y[c] - x[c]
            u = min(inc, pool); k += 1; heapq.heappush(h, (n + inc - u, k, R - {e}, y, pool - u + x[e], path + (e,)))
    return None


def build(names, tally, dr, path):
    R = frozenset(names); new = []; hold = {c: [] for c in names}; pool = []
    for e in path:
        t = tally(R); he = t[e] + len(hold[e])
        for c in sorted(R):
            if c == e: continue
            while len(hold[c]) < he - t[c] + (0 if dr[e] > dr[c] else 1):
                if pool: b = pool.pop(); b.append(c)
                else: b = [c]; new.append(b)
                hold[c].append(b)
        pool += hold.pop(e); R -= {e}
    return new


def notice(E):
    bs = E.ballots(); el = count(E, E.prefs(bs))[1]; d = date.fromisoformat(E.h['date']); nm = sorted((E.name[c] for c in el), key=lambda x: (x.split()[-1], x)); m = 'January February March April May June July August September October November December'.split(); n = len(bs)
    return [E.h['title'], f'{"Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()[d.weekday()]} {d.day} {m[d.month - 1]} {d.year}', ''] + ([f'Elected: {nm[0]}'] if E.seats == 1 else ['Elected:'] + nm) + ['', f'{n} member{"s" * (n != 1)} voted. Thank you to everybody who stood.']


def verify(E):
    pub = {}; raw = {}; pe = []
    for r in csv.reader(open(E.d + '/published.csv', encoding='utf-8-sig')):
        if not r or r[0] == 'round': continue
        if r[0] == 'elected': pe.append(r[1])
        else: pub[int(r[0]), r[1]] = sum(map(F, r[2].split())); raw[int(r[0]), r[1]] = r[2]
    rs, el, _ = count(E, E.prefs()); o = []; f = lambda c: c if c == 'nobody' else E.full(c); names = [c for c, _ in E.cand if c not in E.out0] + ['nobody']
    for i in range(1, max([len(rs)] + [k for k, _ in pub]) + 1):
        for c in names:
            p = pub.get((i, c)); v = None
            if i <= len(rs):
                R = rs[i - 1]; v = R.nobody if c == 'nobody' else None if c in R.gone else R.votes[c]
                if p is None and (c in R.before or (c == 'nobody' and not v)): continue
            if p != v: o.append(f'round {i}, {f(c)}: published {"nothing" if p is None else raw[i, c]}, counted {"nothing" if v is None else E.show(v)}')
    if pe != el: o.append(f'elected: published {", ".join(pe)}, counted {", ".join(el)}')
    return [f'old count of {E.h["date"]}: {len(rs)} rounds, the same'] if not o else o + ['not the same']


def rules(E):
    r = E.rules; return ['To be elected you need one vote more than a share of seats plus one.' if r['quota'] == 'droop' else 'To be elected you need a full share of the votes.',
        'Every name on a ballot counts.' if r['ranks'] == 'all' else 'Only the first name on a ballot counts.' if r['ranks'] == '1' else f'The first {r["ranks"]} names on a ballot count.',
        'A tie is decided by the draw made before the vote.' if r['ties'] == 'draw' else 'In a tie the one who was ahead earlier is ahead, and then the draw decides.'] + (
        [f'Values are cut after {r["values"][4:]} decimals.'] if r['values'] != 'exact' else []) + (['Only the ballots that came last are passed on.'] if r['surplus'] == 'last' else []) + (['Ballots without a further name stay where they are.'] if r['empty'] == 'free' else [])


def sample(E, dice, take, read):
    bs = E.ballots(); got = []; i = 0
    while len(got) < min(take, len(bs)):
        i += 1; k = int(hashlib.sha256(f'{dice},{i}'.encode()).hexdigest(), 16) % len(bs)
        if k not in got: got.append(k)
    got = sorted(got)
    if read is None:
        o = [f'{len(got)} of {len(bs)} ballots, dice {dice}']
        for b in E.boxes:
            n = [bs[k][0] for k in got if bs[k][2] == b]
            if n: o.append(f'box {b}: ' + ' '.join(n))
        return o
    rd = dict(lines(read)); o = []; d = 0; nw = list(bs); bad = [n for n in rd if n not in [bs[k][0] for k in got]]
    if bad: raise Stop(f'{bad[0]} was not drawn')
    for k in got:
        n, w, b = bs[k]
        if n not in rd: o.append(f'{n}: not read yet'); continue
        x, y = ('>'.join(E.names(q)) or '-' for q in (w, rd[n]))
        if x != y: d += 1; o.append(f'{n}: typed {x}, read {y}'); nw[k] = (n, rd[n], b)
    o.append(f'{d} of {len(got)} {"is" if d == 1 else "are"} different')
    if d:
        a, z = (count(E, E.prefs(q))[1] for q in (bs, nw)); o.append('with these corrections: ' + ('the same people are elected' if set(a) == set(z) else ', '.join(map(E.full, z))))
    return o


def run(argv):
    o = {}; r = []; it = iter(argv)
    for a in it:
        if a in ('--short', '--by-box', '--each', '--stats'): o[a[2:]] = 1
        elif a.startswith('--') and a != '--help': o[a[2:]] = next(it, '')
        else: r.append(a)
    if not r or r[0] == '--help': return ['usage: tallyroom count|... FOLDER (docs/)'], 0
    c = r[0]; since = dict(count=1, match=2, sofar=4, notice=4, follow=5, pile=5, boxes=6, close=7, rules=8, verify=9, sample=10)
    if ASOF < since.get(c, 99): raise Stop(f'unknown command {c}')
    if c == 'sofar' and ASOF >= 6: raise Stop('sofar is gone (docs/SILENCE.md)')
    E = Election(r[1])
    if c == 'count':
        bs = E.ballots()
        if E.seats > 1 and ASOF < 3: raise Stop('only a chair')
        x = table(E, bs, 'short' in o)
        if 'by-box' in o:
            x += ['', 'first names by box']
            for b in E.boxes: f = [([c for c in E.names(w) if c not in E.out0] or [''])[0] for _, w, q in bs if q == b]; x.append(f'{b}: ' + ', '.join(f'{c} {f.count(c)}' for c, _ in E.cand if c not in E.out0))
        return x, 0
    if c == 'match':
        x = []; t = dec = 0; have = set()
        for b in E.boxes:
            if 'boxes' in E.h and ASOF >= 6 and not E.state(b).startswith('closed'): x.append(f'box {b} is open'); continue
            d = E.diffs(b); dec += len(E.decided(b)); t += len(d); x += [f'box {b}'] + [f'  {n}  a: {p}  b: {q}{z}' for n, p, q, z in d] if d else [f'box {b} is the same in both']
            no = {n for n, v in E.decided(b).items() if v.lower() == 'none'}; have |= {n for f in E.box[b].values() for n, _ in lines(f)} - no
        x.append(f'{t} difference{"s" * (t != 1)}') if t else None
        if dec: x.append(f'decided: {dec}')
        if 'printed' in E.h: lo, hi = map(int, E.h['printed'].split('-')); x.append(f'not here: {sum(f"{n:04d}" not in have for n in range(lo, hi + 1))}')
        return x, int(t > 0)
    if c == 'sofar':
        n = 0; first = {k: 0 for k, _ in E.cand}
        for b in E.boxes:
            f = E.box[b]; q = dict(lines(f.get('a') or f.get('') or f['b'])); n += len(q)
            for w in q.values(): z = [k for k in E.names(w) if k not in E.out0][:1]; z and first.__setitem__(z[0], first[z[0]] + 1)
        if not E.boxes: return ['nothing yet'], 0
        return [f'so far: {n} ballot{"s" * (n != 1)} from {len(E.boxes)} box{"es" * (len(E.boxes) != 1)}'] + [f'{E.full(k)}: {v}' for k, v in sorted(first.items(), key=lambda x: -x[1]) if k not in E.out0], 0
    if c == 'notice': return notice(E), 0
    if c == 'follow': return follow(E, r[2]), 0
    if c == 'pile': return pile(E, int(o['round']), o['of']), 0
    if c == 'boxes': return [f'{b}: {E.state(b)}' for b in (E.h['boxes'].split() if 'boxes' in E.h else E.boxes)], 0
    if c == 'close':
        if E.seats != 1: raise Stop('only for a chair')
        for k in ('ranks', 'ties'):
            if E.rules[k] != OURS[k]: raise Stop(f'close does not know the rule {k}: {E.rules[k]}')
        if 'each' in o:
            w = count(E, E.prefs())[1][0]; x = [f'winner: {E.full(w)}'] + [f'{E.full(k)}: {close(E, k)[0]}' for k, _ in E.cand if k not in E.out0 and k != w]
        else:
            w = count(E, E.prefs())[1][0]; n, v, b = close(E); t = {}
            if WRONG == 'lastround': R = count(E, E.prefs())[0][-2]; s = sorted(R.votes[k] for k in R.votes if k not in R.gone); n = s[1] - s[0] + 1
            for q in b: t['>'.join(q)] = t.get('>'.join(q), 0) + 1
            x = [f'winner: {E.full(w)}', f'{n} more ballot{"s" * (n != 1)}, and {E.full(v)} wins:'] + [f'{m} x {k}' for k, m in sorted(t.items(), key=lambda z: (-z[1], z[0]))]
        if 'stats' in o: print(f'rounds looked at: {LOOK}', file=sys.stderr)
        return x, 0
    if c == 'rules': return rules(E), 0
    if c == 'verify': x = verify(E); return x, int(x[-1] == 'not the same')
    return sample(E, o['dice'], int(o['take']), o.get('read')), 0


if __name__ == '__main__':
    try: x, rc = run(sys.argv[1:]); print(''.join(l + '\n' for l in x), end=''); sys.exit(rc)
    except (Stop, OSError, KeyError, ValueError, IndexError) as e: print('tallyroom:', e or 'usage', file=sys.stderr); sys.exit(1)
