#!/usr/bin/env python3
"""Reference model and command line for kinweave (Python, standard library). Produces truth/; never staged.
REF_ASOF=n gives the behaviour as of session n (default 10). REF_WRONG=name switches on one deliberate mistake."""
import sys, os, re, unicodedata, datetime, random
ASOF = int(os.environ.get('REF_ASOF', '10')); WRONG = os.environ.get('REF_WRONG', '')
FACTS = ('born', 'born at', 'died', 'died at', 'father', 'mother', 'spouse', 'work')
BELIEVED = ('born', 'born at', 'died', 'died at', 'father', 'mother')
TOLD = dict(self=3, parent=3, spouse=2, child=2, relative=2, neighbour=1, clerk=1, unknown=1)
ACTS = {'birth act': ('born', 'born at', 'father', 'mother'), 'death act': ('died', 'died at')}


class Stop(Exception):
    pass


# ------------------------------------------------------------------ dates (docs/DATES.md)
MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
REP = 'vendemiaire brumaire frimaire nivose pluviose ventose germinal floreal prairial messidor thermidor fructidor'.split()
HIJ = ['muharram', 'safar', 'rabi i', 'rabi ii', 'jumada i', 'jumada ii', 'rajab', 'shaban', 'ramadan', 'shawwal', 'dhu al-qada', 'dhu al-hijja']
REPSTART = {1: (1792, 22), 2: (1793, 22), 3: (1794, 22), 4: (1795, 23), 5: (1796, 22), 6: (1797, 22), 7: (1798, 22), 8: (1799, 23), 9: (1800, 23),
            10: (1801, 23), 11: (1802, 23), 12: (1803, 24), 13: (1804, 23), 14: (1805, 23), 15: (1806, 23)}
ROM = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12, 'xiii': 13, 'xiv': 14}
LO, HI = datetime.date(1700, 1, 1).toordinal(), datetime.date(2030, 12, 31).toordinal()


def plain(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))


def greg(y, m, d):
    try:
        return datetime.date(y, m, d).toordinal()
    except ValueError:
        raise Stop(f'no such day: {d} {MON[m-1] if 1 <= m <= 12 else m} {y}')


def hij(y, m, d):
    return (11 * y + 3) // 30 + 354 * y + 30 * m - (m - 1) // 2 + d + 1948440 - 385 - 1721425


def span(text):
    t = ' '.join(plain(text).split())
    m = re.fullmatch(r'between (.+) and (.+)', t)
    if m:
        a, b = span(m[1]), span(m[2])
        if a[0] > b[1]: raise Stop(f'the span ends before it begins: {text}')
        return a[0], b[1]
    m = re.fullmatch(r'before (.+)', t)
    if m: return LO, span(m[1])[0] - 1
    m = re.fullmatch(r'after (.+)', t)
    if m: return span(m[1])[1] + 1, HI
    m = re.fullmatch(r'about (\d{4})', t)
    if m: return greg(int(m[1]) - 2, 1, 1), greg(int(m[1]) + 2, 12, 31)
    m = re.fullmatch(r'(?:(\d+) )?(?:([a-z]+) )?an ([ivx]+)', t)
    if m:
        y = ROM.get(m[3])
        if not y: raise Stop(f'not a date: {text}')
        st = lambda k: greg(REPSTART[k][0], 9, REPSTART[k][1])
        s, e = st(y), st(y + 1) - 1
        if not m[2]:
            if m[1]: raise Stop(f'not a date: {text}')
            return s, e
        if m[2] in ('complementaire', 'complementaires'):
            a = s + 360
            if not m[1]: return a, e
            if a + int(m[1]) - 1 > e or int(m[1]) < 1: raise Stop(f'no such day: {text}')
            return a + int(m[1]) - 1, a + int(m[1]) - 1
        if m[2] not in REP: raise Stop(f'not a date: {text}')
        a = s + 30 * REP.index(m[2])
        if not m[1]: return a, a + 29
        if not 1 <= int(m[1]) <= 30: raise Stop(f'no such day: {text}')
        return a + int(m[1]) - 1, a + int(m[1]) - 1
    m = re.fullmatch(r'(?:(\d+) )?(?:([a-z][a-z \-]*) )?(\d{3,4}) ah', t)
    if m:
        y = int(m[3]); s = 0 if WRONG == 'moon' else 1
        if not m[2]:
            if m[1]: raise Stop(f'not a date: {text}')
            return hij(y, 1, 1) - s, hij(y + 1, 1, 1) - 1 + s
        if m[2] not in HIJ: raise Stop(f'not a date: {text}')
        k = HIJ.index(m[2]) + 1; a = hij(y, k, 1); b = (hij(y, k + 1, 1) if k < 12 else hij(y + 1, 1, 1)) - 1
        if not m[1]: return a - s, b + s
        d = int(m[1])
        if not 1 <= d <= b - a + 1: raise Stop(f'no such day: {text}')
        return a + d - 1 - s, a + d - 1 + s
    m = re.fullmatch(r'(?:(\d+) )?(?:([a-z]{3}) )?(\d{4})', t)
    if m and not (m[1] and not m[2]):
        y = int(m[3])
        if not m[2]: return greg(y, 1, 1), greg(y, 12, 31)
        if m[2] not in MON: raise Stop(f'not a date: {text}')
        k = MON.index(m[2]) + 1
        if m[1]: return (greg(y, k, int(m[1])),) * 2
        return greg(y, k, 1), (greg(y, k + 1, 1) if k < 12 else greg(y + 1, 1, 1)) - 1
    raise Stop(f'not a date: {text}')


def day(o):
    d = datetime.date.fromordinal(o)
    return f'{d.day} {MON[d.month-1]} {d.year}'


def spell(a, b):
    """A span in words: one day, a whole month, a whole year, or from..to."""
    if a == b: return day(a)
    if a <= LO: return 'up to ' + day(b)
    if b >= HI: return 'from ' + day(a)
    return f'{day(a)} to {day(b)}'


# ------------------------------------------------------------------ the family folder
class Rec:
    pass


class Family:
    def __init__(s, d):
        s.dir = d; s.rec = {}; s.owner = 'me'; s.names = []
        if not os.path.isdir(d + '/records'): raise Stop(f'no records folder in {d}')
        if os.path.exists(d + '/family.txt'):
            for l in open(d + '/family.txt', encoding='utf-8'):
                if l.startswith('owner:'): s.owner = l.split(':', 1)[1].strip()
        for f in sorted(os.listdir(d + '/records')):
            if f.endswith('.txt'): s.load(f'{d}/records/{f}', f)
        s.dec = []
        p = d + '/decisions.txt'
        if os.path.exists(p):
            for l in open(p, encoding='utf-8'):
                if l.strip(): s.dec.append([x.strip() for x in l.rstrip('\n').split(' | ')])
        if os.path.exists(d + '/names.txt') and ASOF >= 8:
            for l in open(d + '/names.txt', encoding='utf-8'):
                l = l.split('#')[0].strip()
                if l: s.names.append([x.strip() for x in l.split('=')])
        s.build()

    def load(s, path, f):
        r = None
        for n, l in enumerate(open(path, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'): continue
            bad = lambda w: Stop(f'{f} line {n}: {w}')
            m = re.fullmatch(r'record (\S+)', l.strip())
            if m:
                if m[1] in s.rec: raise bad(f'record {m[1]} is already there')
                r = Rec(); r.id = m[1]; r.head = {}; r.who = {}; r.facts = []; s.rec[r.id] = r; continue
            if r is None: raise bad('a line before the first record')
            m = re.fullmatch(r'(\d+): (.+), (man|woman|unknown)', l)
            if m:
                r.who[int(m[1])] = (m[2].strip(), m[3]); continue
            m = re.fullmatch(r'(\d+) ([a-z ]+): (.+)', l)
            if m:
                k = int(m[1])
                if k not in r.who: raise bad(f'person {k} has no name line above')
                if m[2] not in FACTS: raise bad(f'unknown fact: {m[2]}')
                v = m[3].strip()
                r.facts.append((k, m[2], v)); continue
            m = re.fullmatch(r'(what|place|written|told by|seen|copied from|voice): (.*)', l)
            if not m: raise bad(f'not understood: {l}')
            r.head[m[1]] = m[2].strip()
        for r in s.rec.values():
            for k, f2, v in r.facts:
                if f2 in ('father', 'mother', 'spouse') and (not v.isdigit() or int(v) not in r.who):
                    raise Stop(f'{f}: record {r.id}: {f2} {v} is not a person of this record')

    # ---- who is who: decisions replayed (docs/DECISIONS.md, docs/MERGE.md, docs/APART.md)
    def key(s, m):
        a, b = m.rsplit('/', 1)
        return a, int(b)

    def build(s, view=None):
        view = view or s.owner
        s.par = {f'{r.id}/{k}': f'{r.id}/{k}' for r in s.rec.values() for k in r.who}
        s.mem = {m: {m} for m in s.par}
        num = lambda d: int(d[0].rsplit('-', 1)[1])
        who = lambda d: d[0].rsplit('-', 1)[0]
        undone = {d[2] for d in s.dec if d[1] == 'undo'}
        live = [d for d in s.dec if d[1] != 'undo' and d[0] not in undone]
        live.sort(key=lambda d: (who(d) != view, who(d), num(d)))
        s.live = live; s.differ = []; s.quarrels = []; s.notes = {}; s.trust = {}; s.call = {}; s.remark = {}
        if WRONG == 'firstwins': live.sort(key=lambda d: (num(d), who(d)))
        if ASOF >= 9 and WRONG != 'firstwins':                  # within one person's decisions an `apart` counts from the start
            live.sort(key=lambda d: (who(d) != view, who(d), d[1] != 'differ', num(d)))
        for d in live:
            if d[1] == 'same':
                a, b = s.find(d[2]), s.find(d[3])
                if a == b: continue
                why = None if WRONG == 'noclash' else s.clash(a, b)
                if why: s.quarrels.append((d, why)); continue
                s.union(a, b)
            elif d[1] == 'differ':
                if s.find(d[2]) == s.find(d[3]): s.quarrels.append((d, 'the same person in this view')); continue
                s.differ.append((d[2], d[3], d[0]))
            elif d[1] == 'note': s.notes.setdefault(d[2], []).append((d[0], d[3]))
            elif d[1] == 'trust': s.trust[d[2]] = int(d[3])
            elif d[1] == 'remark': s.remark.setdefault(d[2], []).append((d[0], d[3]))
            elif d[1] == 'call': s.call[d[2]] = (d[0], d[3])
        s.first = {}
        for root, ms in s.mem.items():
            if s.par[root] == root: s.first[root] = min(ms, key=s.key)

    def find(s, m):
        if m not in s.par: raise Stop(f'no such mention: {m}')
        while s.par[m] != m: m = s.par[m]
        return m

    def union(s, a, b):
        s.par[b] = a; s.mem[a] = s.mem[a] | s.mem.pop(b)

    def clash(s, a, b):
        ra = {m.rsplit('/', 1)[0]: m for m in sorted(s.mem[a], key=s.key)}
        for m in sorted(s.mem[b], key=s.key):
            if m.rsplit('/', 1)[0] in ra: return f'record {m.rsplit("/", 1)[0]} names them as two people'
        for x, y, d in s.differ:
            if {s.find(x), s.find(y)} == {a, b}: return f'{d} says they are two people'
        return None

    def id(s, m): return s.first[s.find(m)]
    def people(s): return sorted(s.first.values(), key=s.key)
    def mentions(s, m): return sorted(s.mem[s.find(m)], key=s.key)
    def said(s, m):
        a, k = s.key(m)
        return s.rec[a].who[k]

    def name(s, m):
        ms = s.mentions(m)
        if ASOF >= 8:
            c = [s.call[x] for x in ms if x in s.call]
            if c: return max(c, key=lambda x: int(x[0].rsplit('-', 1)[1]))[1]
        cnt = {}
        for x in ms: cnt[s.said(x)[0]] = cnt.get(s.said(x)[0], 0) + 1
        return max(cnt, key=lambda n: cnt[n])      # ties: the first in mention order

    def label(s, m): return f'{s.name(m)} ({s.id(m)})'
    def sex(s, m): return next((s.said(x)[1] for x in s.mentions(m) if s.said(x)[1] != 'unknown'), 'unknown')

    def statements(s, m, fact=None):
        for x in s.mentions(m):
            a, k = s.key(x)
            for kk, f, v in s.rec[a].facts:
                if kk == k and fact in (None, f):
                    yield a, f, (f'{a}/{v}' if f in ('father', 'mother', 'spouse') else v)

    # ---- belief (docs/BELIEF.md, docs/DATES.md)
    def root(s, a):
        seen = {a}
        while 'copied from' in s.rec[a].head:
            b = s.rec[a].head['copied from']
            if b in seen: break
            seen.add(b)
            if b not in s.rec: return b.split('~')[0]
            a = b
        return a.split('~')[0]

    def believe(s, m, fact, skip=None):
        st = [(a, v) for a, f, v in s.statements(m, fact) if a != skip]
        if not st: return None
        rows = []; taken = {}
        for a, v in st: taken.setdefault(s.root(a), []).append(a)
        for a, v in st:
            r = s.rec[a]; grp = taken[s.root(a)]; counts = (s.root(a) if s.root(a) in grp else min(grp))
            what, told = r.head.get('what', ''), r.head.get('told by', 'unknown')
            w = 4 if fact in ACTS.get(what, ()) else TOLD.get(told, 1)
            txt = f'{what}, told by {told}'
            if a != counts and WRONG != 'copies': w = 0; txt = f'{what}, counted at {counts}'
            elif ASOF < 7 and a in s.trust: w = s.trust[a]; txt += ', weight set by hand'
            rows.append([a, v, w, txt])
        link = fact in ('father', 'mother'); date = fact in ('born', 'died') and ASOF >= 4
        if date:
            sp = [span(v) for _, v, _, _ in rows]; pos = [(r[2], x) for r, x in zip(rows, sp) if r[2] > 0] or [(0, x) for x in sp]
            cuts = sorted({a for _, (a, _) in pos} | {b + 1 for _, (_, b) in pos}); best = -1; runs = []
            for c, e in zip(cuts, cuts[1:]):
                if not any(a <= c <= b for _, (a, b) in pos): continue
                t = sum(w for w, (a, b) in pos if a <= c <= b)
                if t > best: best = t; runs = [(c, e - 1)]
                elif t == best: runs.append((c, e - 1))
            cand = [(spell(a, b), [r for r, (x, y) in zip(rows, sp) if x <= b and y >= a]) for a, b in runs]
            val = runs
        else:
            norm = (lambda v: s.id(v)) if link else (lambda v: ' '.join(v.lower().split()))
            g = {}
            for r in rows: g.setdefault(norm(r[1]), []).append(r)
            best = max(sum(r[2] for r in q) for q in g.values())
            cand = [(s.label(q[0][1]) if link else q[0][1], q) for q in g.values() if sum(r[2] for r in q) == best]
            val = [norm(q[0][1]) for _, q in cand]
        allw = sum(r[2] for r in rows)
        fr = cand[0][1]; f_ = sum(r[2] for r in fr); ag = allw - f_
        if len(cand) > 1: word = 'undecided'
        elif not [r for r in rows if r not in fr]: word = 'agreed'
        elif f_ >= 2 * ag: word = 'likely'
        else: word = 'contested'
        return dict(word=word, cand=cand, val=val, rows=rows, f=f_, ag=ag, link=link)

    def why(s, m, fact):
        b = s.believe(m, fact); o = [f'{fact} of {s.label(m)}']
        if b is None: return o + ['no record says']
        lab = lambda v: s.label(v) if b['link'] else v
        line = lambda r: '\n'.join([f'  {r[2]}  {r[0]}: {lab(r[1])} ({r[3]})'] + [f'     {t}  [{d}]' for d, t in s.remark.get(r[0], [])])
        if b['word'] == 'undecided':
            o.append(f'undecided, {b["f"]} each: ' + ' or '.join(c[0] for c in b['cand']))
            o += ['records:'] + [line(r) for r in b['rows']]
            return o
        o.append(f'believed: {b["cand"][0][0]} ({b["word"]}, {b["f"]} for, {b["ag"]} against)')
        fr = b['cand'][0][1]; ag = [r for r in b['rows'] if r not in fr]
        o += ['for:'] + [line(r) for r in fr]
        if ag: o += ['against:'] + [line(r) for r in ag]
        return o

    def parents(s, m, fact):
        """[(person id, mark)] in order: before s3 every named one, afterwards the believed one(s)."""
        if ASOF >= 3:
            b = s.believe(m, fact)
            if b is None: return []
            return [(v, '' if b['word'] in ('agreed', 'likely') else ' ?') for v in b['val']]
        out = []
        for _, _, v in s.statements(m, fact):
            if s.id(v) not in out: out.append(s.id(v))
        return [(x, '') for x in out]

    def children(s):
        ch = {}
        for p in s.people():
            for f in ('father', 'mother'):
                for q, _ in s.parents(p, f):
                    if p not in ch.setdefault(q, []): ch[q].append(p)
        return ch

    def write(s, kind, *a):
        if WRONG == 'canon' and kind in ('note', 'call'): a = (s.id(a[0]),) + a[1:]
        n = 1 + max([int(d[0].rsplit('-', 1)[1]) for d in s.dec if d[0].rsplit('-', 1)[0] == s.owner] or [0])
        d = [f'{s.owner}-{n}', kind, *[x.replace(' | ', ' / ').replace('\n', ' ') for x in a]]
        with open(s.dir + '/decisions.txt', 'a', encoding='utf-8') as f: f.write(' | '.join(d) + '\n')
        s.dec.append(d); s.build()
        return d

    # ---- spellings
    def sound(s, w):
        w = re.sub(r'[^a-z]', '', plain(w))
        w = w.replace('h', ''); return re.sub(r'(.)\1+', r'\1', w)

    def groups(s, w):
        k = {s.sound(w)}
        if ASOF >= 8:
            for g in s.names:
                if any(s.sound(x) == s.sound(w) for x in g): k |= {s.sound(x) for x in g}
        return k


def up(F, m):
    o = []
    def go(m, pre, depth, seen):
        for f in ('father', 'mother'):
            ps = F.parents(m, f)
            if not ps: o.append(f'{pre}{f}: not known'); continue
            for i, (p, mark) in enumerate(ps):
                t = f'{pre}{f}{" or" if i else ""}: {F.label(p)}{mark}'
                if p in seen: o.append(t + ' (above)'); continue
                o.append(t); go(p, pre + '  ', depth + 1, seen | {p})
    m = F.id(m); o.append(F.label(m)); go(m, '  ', 1, {m})
    return o


def down(F, m):
    ch = F.children(); o = []
    def go(m, pre, seen):
        o.append(pre + F.label(m) + (' (above)' if m in seen else ''))
        if m in seen: return
        for c in ch.get(m, []): go(c, pre + '  ', seen | {m})
    go(F.id(m), '', set())
    return o


def ordinal(n): return {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth'}.get(n, f'{n}th')


def kin(F, a, b):
    a, b = F.id(a), F.id(b)
    if a == b: return ['the same person']
    def ups(m):
        d = {m: 0}; q = [m]
        for x in q:
            for f in ('father', 'mother'):
                for p, _ in F.parents(x, f):
                    if p not in d: d[p] = d[x] + 1; q.append(p)
        return d
    A, B = ups(a), ups(b); com = [(A[x] + B[x], A[x], F.key(x), x) for x in A if x in B]
    sp = {F.id(v) for _, _, v in F.statements(a, 'spouse')} | {F.id(x) for x in F.people() if a in {F.id(v) for _, _, v in F.statements(x, 'spouse')}}
    w = F.sex(b); g = lambda m, f, u: m if w == 'man' else f if w == 'woman' else u
    if not com:
        return [f'{F.label(b)} is the {g("husband","wife","spouse")} of {F.label(a)}'] if b in sp else ['no link known']
    _, i, _, x = min(com); j = B[x]; great = lambda n: 'great-' * n
    if j == 0: r = g('father', 'mother', 'parent') if i == 1 else great(i - 2) + g('grandfather', 'grandmother', 'grandparent')
    elif i == 0: r = g('son', 'daughter', 'child') if j == 1 else great(j - 2) + g('grandson', 'granddaughter', 'grandchild')
    elif i == 1 and j == 1: r = g('brother', 'sister', 'sibling')
    elif j == 1: r = great(i - 2) + g('uncle', 'aunt', 'uncle or aunt')
    elif i == 1: r = great(j - 2) + g('nephew', 'niece', 'nephew or niece')
    else:
        n, rem = min(i, j) - 1, abs(i - j)
        r = f'{ordinal(n)} cousin' + ('' if not rem else ' once removed' if rem == 1 else ' twice removed' if rem == 2 else f' {rem} times removed')
    o = [f'{F.label(b)} is the {r} of {F.label(a)}']
    if i and j: o.append(f'through {F.label(x)}')
    return o


def oddities(F):
    """docs/DATES.md, "What cannot be": only what no reading of the dates allows."""
    o = []
    def sp(m, f):
        b = F.believe(m, f)
        return None if b is None or b['word'] == 'undecided' else b['val'][0]
    for p in F.people():
        bo, di = sp(p, 'born'), sp(p, 'died')
        if bo and di and di[1] < bo[0]: o.append(f'{F.label(p)} died before being born')
        for f in ('father', 'mother'):
            for q, _ in F.parents(p, f):
                qb, qd = sp(q, 'born'), sp(q, 'died')
                if qb and bo and bo[1] < qb[0] + 4383: o.append(f'{F.label(p)} was born before the {f}, {F.label(q)}, was twelve')
                if qd and bo and bo[0] > qd[1] + (300 if f == 'father' else 0): o.append(f'{F.label(p)} was born after the {f}, {F.label(q)}, had died')
    return o


# ------------------------------------------------------------------ the book (docs/BOOK.md)
FR = {'born': ('né', 'née', 'né(e)'), 'died': ('mort', 'morte', 'mort(e)')}


def living(F, m, year):
    if any(True for _ in F.statements(m, 'died')): return False
    b = F.believe(m, 'born')
    if b is None: return False
    return datetime.date.fromordinal(max(v[1] for v in b['val'])).year >= year - 100


def book(F, m, year, lang, index=True):
    ch = F.children(); ent = []; seen = {}
    def add(m, num):
        if m in seen: ent.append((num, m, seen[m])); return
        seen[m] = num; ent.append((num, m, None))
        for i, c in enumerate(ch.get(m, []), 1): add(c, f'{num}.{i}')
    add(F.id(m), '1'); ent.sort(key=lambda e: (e[0].count('.'), [int(x) for x in e[0].split('.')]))
    W, H = 56, 40; blocks = []; gen = -1
    T = dict(en=('Generation', 'born', 'died', 'at', 'see', 'with', 'The records do not agree.', 'Names', 'page'),
             fr=('Génération', None, None, 'à', 'voir', 'avec', 'Les actes ne sont pas d\'accord.', 'Noms', 'page'))[lang]
    def wrap(t, ind):
        out = []; cur = ''
        for w in t.split():
            if len(cur) + len(w) + (1 if cur else 0) > W - ind: out.append(' ' * ind + cur); cur = w
            else: cur += (' ' if cur else '') + w
        return out + ([' ' * ind + cur] if cur else [])
    for num, p, dup in ent:
        ls = []
        if num.count('.') != gen:
            gen = num.count('.'); ls += [f'{T[0]} {gen+1}', '']
        ls += wrap(f'{num}. {F.name(p)}', 0)
        if dup: ls += [f'   {T[4]} {dup}']
        else:
            odd = False
            if not living(F, p, year):
                for f in ('born', 'died'):
                    b = F.believe(p, f); w = T[1 if f == 'born' else 2] or FR[f][{'man': 0, 'woman': 1}.get(F.sex(p), 2)]
                    if b and b['word'] != 'undecided':
                        t = frdate(b['cand'][0][0]) if lang == 'fr' else b['cand'][0][0]; pl = F.believe(p, f + ' at')
                        if pl and pl['word'] != 'undecided': t += f' {T[3]} {pl["cand"][0][0]}'
                        ls += wrap(f'{w} {t}' + ('*' if b['word'] == 'contested' else ''), 3); odd |= b['word'] == 'contested'
                    elif b: odd = True; ls += wrap(f'{w} ?*', 3)
                sps = []
                for _, _, v in F.statements(p, 'spouse'):
                    if F.id(v) not in sps: sps.append(F.id(v))
                for q in sps: ls += wrap(f'{T[5]} {F.name(q)}', 3)
            if odd: ls += ['   * ' + T[6]]
        blocks.append((p, num, ls + ['']))
    pages = [[]]; where = {}
    for p, num, ls in blocks:
        if len(pages[-1]) + len(ls) > H - 2: pages.append([])
        where.setdefault(F.name(p), []).append(len(pages)); pages[-1] += ls
    idx = [T[7], '']
    for n in sorted(where, key=lambda n: (plain(n.split()[-1]), plain(n), n)):
        idx += wrap(f'{n}, {", ".join(map(str, sorted(set(where[n]))))}', 0)
    if index:
        while idx: pages.append(idx[:H - 2]); idx = idx[H - 2:]
    return '\f'.join('\n'.join(pg + [''] * (H - 2 - len(pg)) + ['', f'{T[8]} {i}'.center(W).rstrip()]) + '\n' for i, pg in enumerate(pages, 1))


FRM = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()


def frdate(t):
    t = re.sub(r'\b(\d+) (' + '|'.join(MON) + r') (\d{4})', lambda m: f'{"1er" if m[1]=="1" else m[1]} {FRM[MON.index(m[2])]} {m[3]}', t)
    if t.startswith('up to '): return 'jusqu\'au ' + t[6:]
    if t.startswith('from '): return 'à partir du ' + t[5:]
    if ' to ' in t: return 'entre le ' + t.replace(' to ', ' et le ')
    return 'le ' + t


# ------------------------------------------------------------------ merge (docs/MERGE.md)
def merge(a, b, out):
    A, B = Family(a), Family(b)
    if A.owner == B.owner: raise Stop('both families have the same owner')
    if os.path.exists(out): raise Stop(f'{out} is already there')
    txt = lambda F: {r.id: rectext(r) for r in F.rec.values()}
    ta, tb = txt(A), txt(B); lo, hi = sorted([(A.owner, ta), (B.owner, tb)]); recs = {}; ren = {A.owner: {}, B.owner: {}}; rep = []
    for i in sorted(set(ta) | set(tb)):
        if i in ta and i in tb and ta[i] != tb[i]:
            for who, t in (lo, hi):
                recs[f'{i}~{who}'] = t[i].replace(f'record {i}\n', f'record {i}~{who}\n', 1); ren[who][i] = f'{i}~{who}'
            rep.append(f'two readings: {i}')
        else: recs[i] = ta.get(i) or tb[i]
    os.makedirs(out + '/records')
    for i, t in recs.items():
        open(f'{out}/records/{i}.txt', 'w', encoding='utf-8').write(t)
    open(out + '/family.txt', 'w', encoding='utf-8').write(f'owner: {A.owner}\n')
    dec = {}
    for F in (A, B):
        r = ren[F.owner]
        def fix(x):
            if '/' in x and x.rsplit('/', 1)[0] in r: return r[x.rsplit('/', 1)[0]] + '/' + x.rsplit('/', 1)[1]
            return r.get(x, x)
        for d in F.dec:
            d = list(d)
            for k in ((2, 3) if d[1] in ('same', 'differ') else (2,) if d[1] in ('note', 'trust', 'call') else ()): d[k] = fix(d[k])
            if d[0] in dec and dec[d[0]] != d: raise Stop(f'decision {d[0]} is not the same in both families')
            dec[d[0]] = d
    ks = sorted(dec, key=lambda k: (k.rsplit('-', 1)[0], int(k.rsplit('-', 1)[1])))
    open(out + '/decisions.txt', 'w', encoding='utf-8').write(''.join(' | '.join(dec[k]) + '\n' for k in ks))
    nm = []
    for d in (a, b):
        if os.path.exists(d + '/names.txt'): nm += [l for l in open(d + '/names.txt', encoding='utf-8') if l not in nm]
    if nm: open(out + '/names.txt', 'w', encoding='utf-8').write(''.join(sorted(nm)))
    F = Family(out)
    both = len(set(ta) & set(tb)) - len(rep)
    return [f'records: {len(recs)} ({both} in both)'] + rep


def rectext(r):
    o = [f'record {r.id}'] + [f'{k}: {v}' for k, v in r.head.items()]
    for k, (n, x) in r.who.items():
        o.append(f'{k}: {n}, {x}'); o += [f'{k} {f}: {v}' for kk, f, v in r.facts if kk == k]
    return '\n'.join(o) + '\n'


def quarrels(F):
    o = []
    for d, why in F.quarrels:
        t = {'same': 'are the same person', 'differ': 'are two people'}[d[1]]
        o.append(f'{d[0]} says {d[2]} and {d[3]} {t}: {d[4] if len(d) > 4 else ""}'.rstrip(': '))
        o.append(f'  set aside: {why}')
    return o or ['no quarrels']


# ------------------------------------------------------------------ quiz (docs/QUIZ.md)
def quiz(F, seed, n, year, key=False):
    rnd = random.Random(seed); pool = []
    ps = F.people(); places = sorted({v for p in ps for f in ('born at', 'died at') for _, _, v in F.statements(p, f)})
    same = lambda x, y: x.lower() in y.lower() or y.lower() in x.lower() or all(F.groups(u) & F.groups(v) for u, v in zip(x.split(), y.split())) and len(x.split()) == len(y.split())
    for p in ps:
        if living(F, p, year): continue
        for f in BELIEVED:
            b = F.believe(p, f)
            if not b or b['word'] != 'agreed': continue
            if f in ('father', 'mother'):
                sx = 'man' if f == 'father' else 'woman'; ok = F.name(b['val'][0]); alts = sorted({F.name(q) for q in ps if F.sex(q) == sx and not same(F.name(q), ok)})
                pool.append((f'Who was the {f} of {F.name(p)}?', F.name(b['val'][0]), alts))
            elif f in ('born at', 'died at'):
                pool.append((f'Where was {F.name(p)} {"born" if f == "born at" else "when they died"}?', b['cand'][0][0], [x for x in places if not same(x, b['cand'][0][0])]))
            elif b['val'][0][1] - b['val'][0][0] < 366 and datetime.date.fromordinal(b['val'][0][0]).year == datetime.date.fromordinal(b['val'][0][1]).year:
                y = datetime.date.fromordinal(b['val'][0][0]).year
                pool.append((f'In which year was {F.name(p)} born?' if f == 'born' else f'In which year did {F.name(p)} die?', str(y), [str(y + k) for k in (-21, -14, -9, -6, 5, 8, 12, 17)]))
    names = {}
    for p in ps: names.setdefault(F.name(p), []).append(p)
    pool = [q for q in pool if len(q[2]) >= 3 and not any(len(v) > 1 and f' {k}' in q[0] for k, v in names.items())]
    uniq = sorted({q[0]: q for q in pool}.values())
    if key: return uniq
    rnd.shuffle(uniq); o = []; ans = []
    for i, (q, r, alts) in enumerate(uniq[:n], 1):
        c = rnd.sample(alts, 3) + [r]; rnd.shuffle(c); o += [f'{i}. {q}'] + [f'   {"abcd"[j]}) {x}' for j, x in enumerate(c)]; ans.append('abcd'[c.index(r)])
    return o, ans


def opt(a, k, d=None):
    if k in a:
        i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def main(a):
    c = a.pop(0); P = print
    need = {'up': 2, 'down': 2, 'kin': 2, 'why': 3, 'doubts': 3, 'trust': 3, 'when': 4, 'order': 4, 'oddities': 4, 'book': 5, 'merge': 6, 'quarrels': 6, 'differ': 6, 'call': 8,
            'spellings': 8, 'apart': 9, 'remark': 7, 'without': 7, 'undo': 9, 'quiz': 10}
    if ASOF < need.get(c, 1): raise Stop(f'unknown command: {c}')
    if c == 'trust' and ASOF >= 7: raise Stop('trust is gone: every record is weighed the same way now (docs/BELIEF.md)')
    if c == 'when':
        x, y = span(a[0]); P(f'first: {day(x)}' if x > LO else 'first: open'); P(f'last: {day(y)}' if y < HI else 'last: open'); P(f'days: {y-x+1}' if x > LO and y < HI else 'days: open'); return
    if c == 'order':
        (x, y), (u, v) = span(a[0]), span(a[1])
        P('before' if y < u else 'after' if v < x else 'the same day' if x == y == u == v else 'cannot say'); return
    if c == 'merge':
        for l in merge(*a): P(l)
        return
    view = opt(a, '--view'); seed = opt(a, '--seed', '1'); n = opt(a, '--questions', '10'); year = int(opt(a, '--year', '2026')); lang = opt(a, '--lang', 'en'); ansf = opt(a, '--answers')
    F = Family(a[0])
    if view:
        if view != F.owner and view not in {d[0].rsplit('-', 1)[0] for d in F.dec}: raise Stop(f'nobody here is called {view}')
        F.build(view)
    if c == 'people':
        for p in F.people():
            k = len({m.rsplit('/', 1)[0] for m in F.mentions(p)}); P(f'{p}  {F.name(p)}  ({k} record{"s" if k > 1 else ""})')
    elif c == 'person':
        m = F.id(a[1]); P(F.label(m)); sp = []
        for x in F.mentions(m):
            if F.said(x)[0] not in sp and F.said(x)[0] != F.name(m): sp.append(F.said(x)[0])
        if sp: P('also written: ' + '; '.join(sp))
        for r, f, v in F.statements(m): P(f'{f}: {F.label(v) if f in ("father","mother","spouse") else v}  [{r}]')
        for x in F.mentions(m):
            for d, t in F.notes.get(x, []): P(f'note: {t}  [{d}]')
    elif c == 'same':
        x, y = F.find(a[1]), F.find(a[2])
        if x == y: P('already the same person'); return
        w = F.clash(x, y)
        if w: raise Stop(f'cannot join: {w}')
        P(' '.join(F.write('same', a[1], a[2], a[3])[:4]))
    elif c == 'differ' or c == 'apart':
        x, y = F.find(a[1]), F.find(a[2])
        if x == y and c == 'differ': raise Stop('they are joined; use apart' if ASOF >= 9 else 'they are joined')
        if x != y and c == 'apart': raise Stop('they are already two people')
        before = {tuple(d[0]) for d in F.quarrels}; own = [d for d in F.live if d[0].rsplit('-', 1)[0] == F.owner]
        d = F.write('differ', a[1], a[2], a[3]); P(' '.join(d[:4]))
        if c == 'apart':
            off = [q[0] for q in F.quarrels if tuple(q[0]) not in before]
            for q in off: P(f'set aside: {q[0]} same {q[2]} {q[3]}')
            for z in (a[1], a[2]): P(f'{F.label(z)}: ' + ' '.join(F.mentions(z)))
            cut = min(int(q[0].rsplit('-', 1)[1]) for q in off); both = set(F.mentions(a[1])) | set(F.mentions(a[2]))
            for q in own:
                if int(q[0].rsplit('-', 1)[1]) > cut and any(z in both for z in q[2:4]) and q not in off: P('look again: ' + ' '.join([q[0], q[1], q[2]] + ([q[3]] if q[1] in ('same', 'differ') else [])))
    elif c == 'note': F.find(a[1]); P(' '.join(F.write('note', a[1], a[2])[:3]))
    elif c == 'call': F.find(a[1]); P(' '.join(F.write('call', a[1], a[2], a[3])[:3]))
    elif c == 'trust':
        if a[1] not in F.rec: raise Stop(f'no such record: {a[1]}')
        P(' '.join(F.write('trust', a[1], a[2])))
    elif c == 'remark':
        if a[1] not in F.rec: raise Stop(f'no such record: {a[1]}')
        P(' '.join(F.write('remark', a[1], a[2])[:3]))
    elif c == 'without':
        if a[1] not in F.rec: raise Stop(f'no such record: {a[1]}')
        n = 0; show = lambda b: 'nothing' if b is None else ' or '.join(x[0] for x in b['cand']) + f' ({b["word"]})'
        for p in sorted({F.id(f'{a[1]}/{k}') for k in F.rec[a[1]].who}, key=F.key):
            for f in BELIEVED:
                x, y = F.believe(p, f), F.believe(p, f, a[1])
                if x and show(x) != show(y): n += 1; P(f'{F.label(p)}: {f}: {show(x)} -> {show(y)}')
        if not n: P('nothing changes')
    elif c == 'undo':
        gone = {d[2] for d in F.dec if d[1] == 'undo'}; mine = [d for d in F.dec if d[0].rsplit('-', 1)[0] == F.owner and d[1] != 'undo' and d[0] not in gone]
        if not mine: raise Stop('nothing to take back')
        F.write('undo', mine[-1][0]); P('taken back: ' + ' '.join(mine[-1][:3]))
    elif c == 'decisions':
        gone = {d[2] for d in F.dec if d[1] == 'undo'}
        for d in F.dec: P(' | '.join(d) + ('  (no longer counts)' if d[1] == 'trust' and ASOF >= 7 else '  (taken back)' if d[0] in gone else ''))
    elif c == 'find':
        want = [F.groups(w) for w in a[1].split()]
        for p in F.people():
            if any(all(any(k & F.groups(w) for w in F.said(m)[0].split()) for k in want) for m in F.mentions(p)): P(f'{p}  {F.name(p)}')
    elif c == 'up': print('\n'.join(up(F, a[1])))
    elif c == 'down': print('\n'.join(down(F, a[1])))
    elif c == 'kin': print('\n'.join(kin(F, a[1], a[2])))
    elif c == 'why':
        if a[2] not in BELIEVED: raise Stop(f'not a fact to believe: {a[2]}')
        print('\n'.join(F.why(a[1], a[2])))
    elif c == 'doubts':
        k = 0
        for p in F.people():
            for f in BELIEVED:
                b = F.believe(p, f)
                if b and b['word'] in ('contested', 'undecided'): k += 1; P(f'{F.label(p)}: {f}, {b["word"]}: ' + ' or '.join(x[0] for x in b['cand']))
        if not k: P('no doubts')
    elif c == 'oddities': print('\n'.join(oddities(F) or ['nothing impossible']))
    elif c == 'book': open(a[2], 'w', encoding='utf-8').write(book(F, a[1], year, lang))
    elif c == 'quarrels': print('\n'.join(quarrels(F)))
    elif c == 'spellings':
        g = F.groups(a[1]); rows = []
        for r in F.rec.values():
            for k, (n, _) in r.who.items():
                for w in n.split():
                    if F.groups(w) & g:
                        try: y = day(span(r.head['written'])[0])[-4:]
                        except (KeyError, Stop): y = '????'
                        rows.append((y, r.id, k, w))
        for y, r, k, w in sorted(rows): P(f'{y}  {w}  {r}/{k}')
        if not rows: P('nobody by that name')
    elif c == 'quiz':
        q, ans = quiz(F, int(seed), int(n), year)
        if ansf:
            got = open(ansf).read().split(); good = 0
            for i, (x, y) in enumerate(zip(ans, got + ['-'] * len(ans)), 1): good += x == y; P(f'{i}. ' + ('right' if x == y else f'no, {x}'))
            P(f'{good} of {len(ans)}')
        else: print('\n'.join(q))
    else: raise Stop(f'unknown command: {c}')


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Stop as x:
        print(f'kinweave: {x}', file=sys.stderr); sys.exit(1)
    except IndexError:
        print('kinweave: something is missing on the command line', file=sys.stderr); sys.exit(2)
