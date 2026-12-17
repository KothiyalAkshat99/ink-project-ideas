#!/usr/bin/env python3
"""Holds the answer of `close` against a count of its own (docs/COUNT.md). usage: closecheck.py FOLDER ANSWER
Adds the ballots of the answer to the boxes and counts again. Prints `winner: X`, `N more`, and then `the winner changes` or what is wrong. Only clean boxes, one file each. Standard library only."""
import os, re, sys
d = sys.argv[1]; names = []; draw = []; wd = []
for l in open(d + '/election.txt', encoding='utf-8'):
    if l.startswith(' '): names.append(l.split()[0])
    elif l.startswith('draw:'): draw = l[5:].split()
    elif l.startswith('withdrawn:'): wd = l[10:].split()
P = []
for f in sorted(os.listdir(d + '/boxes')):
    for l in open(f'{d}/boxes/{f}', encoding='utf-8'):
        t = l.split(); o = []
        for c in (t[1].split('>') if len(t) > 1 else []):
            if c not in names or c in o: break
            o.append(c)
        P.append(o)
def winner(P):
    R = [c for c in names if c not in wd]
    while len(R) > 1:
        t = {c: 0 for c in R}
        for p in P:
            for c in p:
                if c in t: t[c] += 1; break
        R.remove(min(R, key=lambda c: (t[c], -draw.index(c))))
    return R[0]
A = [l.strip() for l in open(sys.argv[2], encoding='utf-8') if l.strip()]; w = winner(P)
m = re.fullmatch(r'(\d+) more ballots?, and (\S+) .+ wins:', A[1]) if len(A) > 1 else None
if not m or not A[0].startswith(f'winner: {w} '): print('not an answer:', *A[:2]); sys.exit()
new = []
for l in A[2:]:
    x = re.fullmatch(r'(\d+) x (\S+)', l); b = x[2].split('>') if x else ['?']
    if any(c not in names for c in b) or len(set(b)) < len(b): print('not a ballot:', l); sys.exit()
    new += [b] * int(x[1])
print(f'winner: {w}\n{m[1]} more'); print('the winner changes' if len(new) == int(m[1]) and winner(P + new) == m[2] != w else f'with these {len(new)} ballots the winner is {winner(P + new)}')
