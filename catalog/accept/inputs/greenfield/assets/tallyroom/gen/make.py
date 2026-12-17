#!/usr/bin/env python3
"""tallyroom data. `python3 -I gen/make.py [ROOT]` rewrites samples/ (not docs, notes) and check_inputs/ (not tools/). Seeded, standard library only."""
import os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import ref
NAMES = 'Mpho Lehasa|Palesa Moloi|Johan Pretorius|Dineo Sebolai|Tshepo Mokhethi|Anna van Rooyen|Katleho Nthako|Refiloe Ntsane|Thandi Khumalo|Pieter Motsoeneng|Lerato Mofokeng|Sello Tau'.split('|'); CO = 'Phahameng Housing Co-operative'


def put(p, t): p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)


def vote(R, names, n, taste, blank=.02, short=.5, bad=0.):
    """n ballots; taste: list of (weight, order of favourites) for groups of people"""
    o = []
    for _ in range(n):
        if R.random() < blank: o.append(''); continue
        g = R.choices(taste, [t[0] for t in taste])[0][1]; p = sorted(names, key=lambda c: (g.index(c) if c in g else len(g)) + R.gauss(0, 2.4)); k = len(names) if R.random() > short else R.randrange(1, len(names)); p = p[:k]
        if R.random() < bad: p = R.choice([p[:2] + p[:1] + p[2:], p[:1] + ['X'] + p[1:], p[:1] + [''] + p[1:], ['Z'] + p, p[:2] and [p[0]] + [''.join(p[1:3]) or 'AB'] + p[3:], [p[0], p[0]]])
        o.append('>'.join(p))
    return o


def tastes(R, names, k): return [(R.random() + .25, R.sample(names, R.randrange(2, len(names) + 1))) for _ in range(k)]


def election(p, seed, k, n, seats, boxes=2, title=None, date='2026-11-07', extra='', two=False, groups=4, start=1, end='', names=None, **kw):
    R = random.Random(seed); L = 'ABCDEFGHIJKL'[:k]; nm = names or R.sample(NAMES, k); L = list(L); v = vote(R, L, n, tastes(R, L, groups), **kw); num = sorted(R.sample(range(start, start + n + n // 8), n))
    put(p + '/election.txt', f'title: {title or ("Chair of " if seats == 1 else "Committee of ") + CO}\ndate: {date}\nseats: {seats}\ncandidates:\n' + ''.join(f'  {c} {x}\n' for c, x in zip(L, nm)) + f'draw: {" ".join(R.sample(L, k))}\n{extra}')
    cut = sorted(R.sample(range(1, n), boxes - 1)) if boxes > 1 else []; at = [0, *cut, n]
    for b in range(boxes):
        t = ''.join(f'{num[i]:04d} {v[i]}'.rstrip() + '\n' for i in range(at[b], at[b + 1]))
        if two:
            for s in 'ab': put(f'{p}/boxes/{b + 1}.{s}.txt', t + end)
        else: put(f'{p}/boxes/{b + 1}.txt', t + end)


def tired(p, seed, errs, end=''):
    """makes the two typed files of a folder look typed: the same thing written in other ways, and some real differences"""
    R = random.Random(seed); d = os.path.join(ROOT, p, 'boxes')
    for f in sorted(os.listdir(d)):
        if f.split('.')[1] not in 'ab': continue
        l = [x for x in open(f'{d}/{f}').read().split('\n') if x and not x.startswith('closed')]; o = []; style = R.choice(['>', ',', ' > ', '-', ' / '])
        for x in l:
            n, _, r = x.partition(' ')
            if R.random() < .5: r = r.replace('>', style)
            if R.random() < .2: r = r.lower()
            if R.random() < .2: n = n.lstrip('0')
            x = f'{n} {" " * R.randrange(3)}{r}' + (' # hard to read' if R.random() < .02 else ''); o.append(x)
            if R.random() < .03: o.append(R.choice(['', '   ', '# tea', x]))
        for _ in range(errs):
            i = R.randrange(len(o)); c = R.randrange(5); x = o[i].split('#')[0].split()
            if not x or not x[0].isdigit(): continue
            if c == 0: del o[i]
            elif c == 1: o[i] = x[0]
            elif c == 2: o[i] = x[0] + ' ' + R.choice('ABCV')
            elif c == 3: o.insert(i + 1, x[0] + ' ' + R.choice('ABC') + '>' + R.choice('DE'))
            else: o[i] = str(int(x[0]) + 900) + ' ' + ''.join(x[1:])
        open(f'{d}/{f}', 'w', newline='', encoding='utf-8').write(('﻿' if R.random() < .5 else '') + ('\r\n' if R.random() < .5 else '\n').join(o + ([end] if end else [])) + '\n')


def publish(p, change=None):
    ref.ASOF = 10; E = ref.Election(os.path.join(ROOT, p)); rs, el, _ = ref.count(E, E.prefs()); o = ['round,name,votes']
    for i, R in enumerate(rs, 1):
        for c, _ in E.cand:
            if c in R.gone or c in R.before: continue
            o.append(f'{i},{c},{E.show(R.votes[c])}')
        if R.nobody: o.append(f'{i},nobody,{E.show(R.nobody)}')
    o += [f'elected,{c},' for c in el]
    if change: o = change(o)
    put(p + '/published.csv', '\n'.join(o) + '\n')


def main():
    for d in ['samples/' + x for x in 'chair typed committee queue batho old rules'.split()] + ['check_inputs/' + x for x in 's1 s2 s3 s4 s5 s6 s7 s8 s9 s10'.split()]: shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    C = 'check_inputs/'
    election('samples/chair', 60, 5, 214, 1, 2, date='2025-11-08', names=['Johan Pretorius', 'Mpho Lehasa', 'Tshepo Mokhethi', 'Lerato Mofokeng', 'Dineo Sebolai']); election(C + 's1/few', 12, 4, 23, 1, 1); election(C + 's1/many', 13, 9, 640, 1, 4, groups=7); election(C + 's1/wrong', 14, 5, 120, 1, 3, bad=.2)
    put(C + 's1/ties/election.txt', 'title: Chair of the garden group\ndate: 2026-03-01\nseats: 1\ncandidates:\n  A Mpho Lehasa\n  B Palesa Moloi\n  C Sello Tau\n  D Anna van Rooyen\ndraw: C A D B\n'); put(C + 's1/ties/boxes/1.txt', ''.join(f'{i + 1:04d} {x}\n' for i, x in enumerate('A>B,A,B>C,B,C,C>D,D>A,D>A,'.split(','))))
    election('samples/typed', 21, 5, 90, 1, 2, two=True, extra='printed: 0001-0110\n'); tired('samples/typed', 22, 3); election(C + 's2/day', 23, 5, 120, 1, 3, two=True); tired(C + 's2/day', 24, 4); election(C + 's2/clean', 25, 5, 140, 1, 2, two=True); tired(C + 's2/clean', 26, 0)
    for q in ('decided', 'printed'): election(C + f's2/{q}', 27, 5, 100, 1, 11 if q == 'decided' else 2, two=True, extra='printed: 0001-0130\n' if q == 'printed' else ''); tired(C + f's2/{q}', 28, 1 if q == 'decided' else 4)
    ref.ASOF = 2
    for q in ('decided',):
        E = ref.Election(os.path.join(ROOT, C + 's2/' + q)); R = random.Random(29)
        for b in E.boxes:
            D = E.diffs(b)
            if D: put(C + f's2/{q}/boxes/{b}.decided.txt', ''.join(f'{n} {"none" if R.random() < .4 else a.split(" / ")[0].replace("no line", "B").replace("-", "")}\n' for n, a, *_ in D))
    election('samples/committee', 31, 8, 210, 3, 2); election(C + 's3/five', 32, 10, 431, 5, 3, groups=6); election(C + 's3/three', 33, 7, 97, 3, 2); election(C + 's3/hall', 34, 12, 1290, 7, 4, groups=8, short=.3); election(C + 's3/back', 35, 8, 180, 3, 2, extra='withdrawn: B E\n'); election(C + 's3/backchair', 36, 5, 61, 1, 1, extra='withdrawn: A\n')
    put(C + 's3/ties/election.txt', 'title: Committee of the garden group\ndate: 2026-03-01\nseats: 3\ncandidates:\n  A Mpho Lehasa\n  B Palesa Moloi\n  C Sello Tau\n  D Anna van Rooyen\n  E Thandi Khumalo\ndraw: E C A D B\n'); put(C + 's3/ties/boxes/1.txt', ''.join(f'{i + 1:04d} {x}\n' for i, x in enumerate(['A>D'] * 5 + ['A>E'] * 2 + ['C>B'] * 4 + ['C>D'] * 3 + ['D'] + ['E'] + ['B'])))
    election('samples/queue', 41, 5, 96, 1, 2); put(C + 's4/empty/election.txt', open(os.path.join(ROOT, 'samples/queue/election.txt')).read()); election(C + 's4/one', 42, 4, 5, 1, 1); election(C + 's4/two', 43, 5, 77, 1, 3, two=True); tired(C + 's4/two', 44, 0); election(C + 's4/committee', 45, 9, 160, 4, 2, bad=.05, date='2026-02-08')
    election(C + 's5/big', 51, 9, 388, 4, 2, bad=.04, groups=6); election(C + 's5/chair', 52, 5, 90, 1, 2, bad=.04)
    cl = lambda a, b: f'closed {a} {b}\n'
    election(C + 's6/closed', 61, 5, 88, 1, 3, extra='boxes: 1 2 3\n', end=cl('17:05', 'Palesa, Thabo')); election(C + 's6/open', 62, 5, 88, 1, 3, extra='boxes: 1 2 3 4\n', end=cl('17:05', 'Palesa, Thabo')); p = os.path.join(ROOT, C + 's6/open/boxes/2.txt'); t = open(p).read(); open(p, 'w').write(t.replace(cl('17:05', 'Palesa, Thabo'), ''))
    election(C + 's6/mixed', 63, 5, 100, 1, 5, two=True, extra='boxes: 1 2 3 4 5 6\n', end=cl('17:05', 'Palesa, Thabo')); d = os.path.join(ROOT, C + 's6/mixed/boxes/')
    for f, a, b in (('1.b.txt', '17:05 Palesa, Thabo', '17:06 Palesa, Anna'), ('2.a.txt', 'closed 17:05 Palesa, Thabo\n', ''), ('3.a.txt', 'Palesa, Thabo', 'Palesa'), ('3.b.txt', 'Palesa, Thabo', 'Palesa, palesa'), ('4.b.txt', '0', '9')): t = open(d + f).read(); open(d + f, 'w').write(t.replace(a, b) if f[0] != '4' else t.replace(t.split('\n')[0], t.split('\n')[0] + '>A>B', 1))
    for q, (k, n, g) in enumerate(((5, 214, 4), (6, 150, 5), (4, 60, 3), (7, 333, 6)), 1): election(C + f's7/c{q}', 70 + q, k, n, 1, 2, groups=g)
    election(C + 's7/ten', 80, 10, 420, 1, 3, groups=9, short=.4); election(C + 's7/ten2', 81, 10, 290, 1, 3, groups=10, short=.7); shutil.copytree(os.path.join(ROOT, C + 's1/ties'), os.path.join(ROOT, C + 's7/ties'))
    put('samples/rules/batho.txt', '# rules of Batho Pele, 2024\nquota: hare\nranks: 3\nties: earlier\n'); election('samples/batho', 91, 8, 130, 3, 2, title='Committee of Batho Pele Housing', extra='rules: ../rules/batho.txt\n')
    for q, (r, k, n, s) in enumerate((('quota: hare\n', 8, 151, 4), ('ranks: 2\n', 7, 140, 3), ('ties: earlier\n', 9, 46, 3), ('quota: hare\nranks: 3\nties: earlier\n', 9, 64, 4), ('# ours, with a comment\n\nties: earlier # this one\n', 7, 24, 1)), 1): election(C + f's8/r{q}', 92 + q, k, n, s, 2, extra=f'rules: r.txt\n', groups=6); put(C + f's8/r{q}/r.txt', r)
    for q, r in enumerate(('quota: droop\nranks: 0\n', 'quota: droop\n# x\nquota: hare\n', 'ties: by age\n'), 1): election(C + f's8/bad{q}', 99, 4, 12, 1, 1, extra='rules: r.txt\n'); put(C + f's8/bad{q}/r.txt', r)
    Y19 = '# annex 2 of 2019\nvalues: cut 2\nempty: free\nquota: droop\n'; Y16 = '# 2016, from the minutes of the minutes\nquota: hare\nranks: 5\nties: earlier\nvalues: cut 1\nsurplus: last\n'; put('samples/rules/2019.txt', Y19); put('samples/rules/2016.txt', Y16)
    def clerk(o): o = o[:]; i = [k for k, l in enumerate(o) if l.startswith('4,')][1]; a, b, c = o[i].split(','); o[i] = f'{a},{b},{c[:-2]}{c[-1]}{c[-2]}' if c[-1] != c[-2] else f'{a},{b},{float(c) + 1:.2f}'; return o
    for p in ('samples/old/', C + 's9/'):
        z = 0 if p[0] == 's' else 10
        election(p + '2019', 111 if z else 129, 9, 187, 4, 2, date='2019-06-15', extra=f'rules: {"../../rules/2019.txt" if not z else "../2019.txt"}\n', groups=6); election(p + '2016', 102 + z, 8, 143, 3, 1, date='2016-07-02', extra=f'rules: {"../../rules/2016.txt" if not z else "../2016.txt"}\n', groups=6); election(p + '2022', 103 + z, 6, 160, 1, 2, date='2022-06-18')
        if z: put(p + '2019.txt', Y19); put(p + '2016.txt', Y16)
        publish(p + '2019', clerk if z == 0 else None); publish(p + '2016'); publish(p + '2022', (lambda o: o[:3] + o[4:-1] + ['elected,A,'] if z else o))
    for q, r in enumerate(('values: cut 4\nsurplus: all\nempty: stay\n', 'surplus: last\n', 'empty: free\n', 'surplus: last\nempty: free\nvalues: cut 0\n', 'values: cut 3\nsurplus: last\nempty: free\nquota: hare\nties: earlier\n'), 1): election(C + f's9/y{q}', 120 + q, 9, 203, 4, 2, extra='rules: r.txt\n', groups=5, short=.7); put(C + f's9/y{q}/r.txt', r)
    def wrong(o): return o[:8] + [o[8] + '5'] + o[9:-2] + [o[-1], o[-2]] + ['20,A,3']
    publish(C + 's9/y2'); publish(C + 's9/y1', wrong)
    election(C + 's10/hall', 131, 8, 214, 3, 3, bad=.05); election(C + 's10/tiny', 132, 4, 12, 1, 2); ref.ASOF = 10
    for p, dice, take, ch in (('hall', '40718', 30, 3), ('tiny', '00913', 8, 5)):
        x = [n for l in ref.run(['sample', os.path.join(ROOT, C + 's10/' + p), '--dice', dice, '--take', str(take)])[0][1:] for n in l.split(': ')[1].split()]; E = ref.Election(os.path.join(ROOT, C + 's10/' + p)); w = {n: r for n, r, _ in E.ballots()}; R = random.Random(int(dice)); o = []
        for k, n in enumerate(x): o.append(f'{n} {w[n]}')
        put(C + f's10/{p}-same.txt', '\n'.join(o).replace('>', ' , ') + '\n')
        for k in R.sample(range(len(x)), ch): o[k] = x[k] + ' ' + '>'.join(R.sample('ABCD', 3))
        put(C + f's10/{p}-read.txt', '\n'.join(o[:-2] if p == 'hall' else o) + '\n')
    put(C + 's10/stranger.txt', '0001 A\n0002 B\n0003 C\n0004 A\n0005 A\n0006 A\n')


main()
