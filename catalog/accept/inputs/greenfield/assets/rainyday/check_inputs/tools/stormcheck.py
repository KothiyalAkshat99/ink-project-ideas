#!/usr/bin/env python3
"""Compares the lines of `storms` with known chances. usage: stormcheck.py PRINTED KEY.json FUTURES TOLERANCE
KEY: [[idea, percent, month or null, idea that must have the same numbers (optional)], ...] in the order of the lines. Prints what is wrong, or "as it should be". Standard library only."""
import json, re, sys
key = json.load(open(sys.argv[2])); N = int(sys.argv[3]); tol = float(sys.argv[4]); out = []
rows = [l.rstrip('\n') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
if len(rows) != len(key): out.append(f'{len(rows)} lines for {len(key)} ideas')
num = lambda t: int(t.replace('.', ''))
seen = {}
for l, (i, p, m, *twin) in zip(rows, key):
    q = re.fullmatch(r'\s*(\S+) \| short in ([\d.]+) of ([\d.]+) \((\d+),(\d)%\)(?: \| half of them by (\d{4}-\d\d))?', l)
    if not q: out.append('not understood: ' + l[:70]); continue
    seen[q[1]] = l.split('|', 1)[1]
    if q[1] != i: out.append(f'{q[1]} where {i} belongs'); continue
    n = num(q[2]); shown = int(q[4]) * 10 + int(q[5])
    if num(q[3]) != N: out.append(f'{i}: {q[3]} futures instead of {N}')
    if (2000 * n + N) // (2 * N) != shown: out.append(f'{i}: {q[2]} is not {q[4]},{q[5]}%')
    if abs(100 * n / N - p) > tol: out.append(f'{i}: short in {100 * n / N:.2f}% of the futures, should be about {p}%')
    if (n == 0) != (q[6] is None): out.append(f'{i}: the month is missing or there for nothing')
    if m and q[6]:
        a, b = (int(x[:4]) * 12 + int(x[5:]) for x in (m, q[6]))
        if abs(a - b) > 1: out.append(f'{i}: half of them by {q[6]}, should be about {m}')
    if twin and seen.get(twin[0]) != seen[i]: out.append(f'{i} and {twin[0]} are the same plan and have different luck')
print('\n'.join(out) or 'as it should be')
