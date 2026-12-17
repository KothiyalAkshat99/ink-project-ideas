#!/usr/bin/env python3
"""Holds a printed split against docs/PROMISE.md, BEST.md, CHORES.md. usage: splitcheck.py FOLDER ANSWER [one]
`one`: only the first promise is asked for, and the last line says how much the least (chores: the most) is. The folder's wishes must be clean: short name, whole points, sum 1000. Standard library only."""
import os, re, sys
d = sys.argv[1]; P = []; T = []; will = set(); tog = []; bad = False; inside = False
for l in open(d + '/estate.txt', encoding='utf-8').read().split('\n'):
    if l.startswith(' ') and inside and l.strip(): T.append(l.split('|')[0].strip()); continue
    k, _, v = l.partition(':'); inside = k == 'things'
    if k == 'people': P = [x.strip() for x in v.split(',')]
    elif k == 'will': will.add(v.split()[0])
    elif k == 'together': tog.append([x.strip() for x in v.split(',')])
    elif k == 'kind': bad = v.strip() == 'chores'
G = []; seen = set(will)
for t in T:
    if t in seen: continue
    g = [x for x in T if x not in will and (x == t or any(t in q and x in q for q in tog))]; seen |= set(g); G.append(g)
names = ['+'.join(g) for g in G]; V = []
for p in P:
    f = f'{d}/wishes/{p.lower()}.txt'; w = dict(l.split() for l in open(f, encoding='utf-8') if l.strip()) if os.path.exists(f) else None
    if not w: k, r = divmod(1000, len(T)); w = {t: k + (i < r) for i, t in enumerate(T)}
    V.append([sum(int(w.get(x, 0)) for x in g) for g in G])
out = [l.rstrip() for l in open(sys.argv[2], encoding='utf-8').read().rstrip('\n').split('\n')]; n = len(P); sh = []; e = []
def end(*a): print('\n'.join(a)); sys.exit()
if len(out) != 2 * n + 3 or out[n] or out[2 * n + 1]: end(f'not {n} shares, {n} lines of proof and a last line')
for p, l in zip(P, out):
    m = re.fullmatch(r'(.+?): (.+) \((\d+) of 1000\)', l); s = [] if m and m[2] == 'nothing' else m[2].split(', ') if m else None
    if not m or m[1] != p or any(x not in names for x in s): end('cannot read: ' + l)
    sh.append([names.index(x) for x in s]); sh[-1] == sorted(sh[-1]) or e.append(f'{p}: not in the order of the list')
al = sorted(x for s in sh for x in s)
if al != list(range(len(G))): end('not everything is given once')
A = [[sum(v[g] for g in s) for s in sh] for v in V]
for i, p in enumerate(P):
    v = V[i]; a = A[i]; top = lambda s: max(s, key=lambda g: (v[g], -g)); t = f'{p}: own {a[i]}'
    if bad and min(a) < a[i]: t += f', without {names[top(sh[i])]} {a[i] - v[top(sh[i])]}'
    for j, q in enumerate(P):
        if j != i: t += f'; {q} {a[j]}' + (f', without {names[top(sh[j])]} {a[j] - v[top(sh[j])]}' if not bad and a[j] > a[i] else '')
        if j != i and ((a[i] - max([v[g] for g in sh[i]] or [0]) > a[j]) if bad else (a[j] - max([v[g] for g in sh[j]] or [0]) > a[i])): e.append(f'first promise broken: {p} would rather have what {q} has')
    if out[n + 1 + i] != t: e.append(f'wrong line of proof: {out[n + 1 + i]} and not {t}')
    if not out[i].endswith(f'({a[i]} of 1000)'): e.append('wrong points: ' + out[i])
if 'one' not in sys.argv and not bad:
    for i in range(n):
        for j in range(n):
            for g in sh[i] if i != j else []:
                for h in [None] + sh[j]:
                    x = (V[i][h] if h is not None else 0) - V[i][g]; y = V[j][g] - (V[j][h] if h is not None else 0)
                    if x >= 0 and y >= 0 and x + y: e.append(f'second promise broken: {P[i]} gives {P[j]} {names[g]}' + (f' for {names[h]}' if h is not None else ''))
end(*(e[:8] or [f'{len(G)} things, each once', 'the proof is right', out[-1]]))
