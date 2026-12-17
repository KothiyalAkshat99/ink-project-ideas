#!/usr/bin/env python3
"""Holds a pickup plan against docs/PAPER.md. usage: pickupcheck.py FOLDER ANSWER START"""
import re, sys
d = sys.argv[1]; P = []; room = {}; own = {}; inside = False
for l in open(d + '/estate.txt', encoding='utf-8').read().split('\n'):
    if l.startswith(' ') and inside and l.strip(): a = [x.strip() for x in l.split('|')]; room[a[0]] = a[1]; continue
    k, _, v = l.partition(':'); inside = k == 'things'
    if k == 'people': P = [x.strip() for x in v.split(',')]; own = {p: set() for p in P}
    elif k == 'will': a, p = v.split(); own.setdefault(p, set()).add(a)
for l in open(d + '/split.txt', encoding='utf-8'):
    p, _, v = l.partition(':'); own[p] |= {x.strip() for x in v.split(',')} - {'nothing', ''}
todo = {(p, room[x]) for p in P for x in own[p]}; need = max([sum(q == p for q, _ in todo) for p in P] + [sum(r == k for _, r in todo) for k in set(room.values())])
h, m = map(int, sys.argv[3].split(':')); t = lambda k: f'{(h * 60 + m + 30 * k) // 60:02d}:{(h * 60 + m + 30 * k) % 60:02d}'; out = open(sys.argv[2], encoding='utf-8').read().rstrip('\n').split('\n'); e = []; did = []
for k, l in enumerate(out[:-1]):
    if not l.startswith(t(k) + ' '): e.append('wrong time: ' + l); break
    x = [q.split(' ', 1) for q in l[6:].split(', ')] if l[6:] else []; did += [tuple(q) for q in x]
    if len({q[0] for q in x}) < len(x): e.append('one person in two rooms: ' + l)
    if len({q[-1] for q in x}) < len(x): e.append('two people in one room: ' + l)
    if [P.index(q[0]) for q in x if q[0] in P] != sorted(P.index(q[0]) for q in x if q[0] in P): e.append('not in the order of people: ' + l)
if sorted(did) != sorted(todo): e.append(f'missing or too much: {sorted(todo ^ set(did)) or "twice"}')
if out[-1] != f'done at {t(len(out) - 1)}': e.append('wrong end: ' + out[-1])
print('\n'.join(e[:6]) or f'nobody meets, {len(out) - 1} half hours' + ('' if len(out) - 1 == need else f', {need} are enough'))
