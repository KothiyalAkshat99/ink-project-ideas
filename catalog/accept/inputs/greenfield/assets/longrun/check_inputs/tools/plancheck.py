#!/usr/bin/env python3
"""Reads a printed plan and holds it against docs/COACH.md and docs/LIMITS.md. usage: plancheck.py PLAN HISTORY.json TODAY RACE [LIMITS.txt]
HISTORY: {"2026-09-01": [metres of all runs of at least 1 km, metres of the longest, load of the day], ...}. Prints every broken limit, or "keeps every limit". Standard library only."""
import json, re, sys
from datetime import date, timedelta as T
out = open(sys.argv[1], encoding='utf-8').read().split('\n'); H = {date.fromisoformat(k): v for k, v in json.load(open(sys.argv[2])).items()}; today, race = map(date.fromisoformat, sys.argv[3:5]); bad = []
L = {'grow': 110, 'longest': 35, 'longest km': 32, 'rest': 1, 'after a gap of': 7, 'gap share': 60}
for l in (open(sys.argv[5]) if len(sys.argv) > 5 else []):
    m = re.match(r'([a-z ]+?) (\d+)', l.split('#')[0])
    if m and m[1] in L: L[m[1]] = int(m[2])
N = (race - today).days; rows = [l for l in out if l.strip()]
if len(rows) != N + 1 or rows[-1] != f'{race}  race': print(f'{len(rows)} lines for {N} days and the race, last one: {rows[-1] if rows else ""}'); sys.exit()
P = []
for i, l in enumerate(rows[:-1]):
    m = re.fullmatch(r'(\S+)  (?:(rest)|(easy|hard|long) ([1-9]\d*))', l)
    if not m or m[1] != str(today + T(i)): print(f'not a line of a plan for {today + T(i)}: {l}'); sys.exit()
    P.append((m[2] or m[3], int(m[4] or 0)))
done = {d: v for d, v in H.items() if d < today and v[0] > 0}; get = lambda d: done[d][0] if d in done else P[(d - today).days][1] * 1000 if today <= d < race else 0
base = max([20000] + [sum(done.get(today - T(e + j), [0])[0] for j in range(7)) for e in range(1, 23)]); gap = not any(today - T(j) in done for j in range(1, L['after a gap of'] + 1))
lim = [min(120, base * L['grow'] // 100 // 1000)]
for _ in range(N // 7 + 1): lim.append(min(120, lim[-1] * L['grow'] // 100))
heavy = lambda d: (done[d][2] >= 150 or done[d][1] >= 16000) if d in done else d >= today and P[(d - today).days][0] in ('hard', 'long')
for i, (k, km) in enumerate(P):
    d = today + T(i); w = i // 7; l = lim[w] * L['gap share'] // 100 if gap and w == 0 else lim[w]; left = N - i
    if left <= 7: l //= 2
    if k == 'rest': continue
    week = sum(get(d - T(j)) for j in range(7)); rests = sum(get(d - T(j)) == 0 for j in range(7))
    if rests < L['rest']: bad.append(f'{d}: seven days with {rests} without a run')
    if week > l * 1000: bad.append(f'{d}: {week / 1000} km in seven days, limit {l}')
    if k != 'easy' and heavy(d - T(1)): bad.append(f'{d}: {k} right after a heavy day')
    if km > min(l * L['longest'] // 100, L['longest km']): bad.append(f'{d}: {km} km in one run, limit of the week {l}')
    if gap and w == 0 and k != 'easy': bad.append(f'{d}: {k} after a gap')
    if left <= 3 and k != 'easy': bad.append(f'{d}: {k} {left} days before the race')
    if left == 1: bad.append(f'{d}: a run on the day before the race')
if N > 1 and not any(km for _, km in P[:7]): bad.append('no run at all in the first seven days')
for w in range(1, N // 7 + 1):
    days = P[7 * w:7 * w + 7]
    if len(days) < 7 or 7 * w + 7 > N - 7: continue
    s = sum(km for _, km in days)
    if s * 100 < 80 * lim[w]: bad.append(f'week {w + 1}: only {s} km of {lim[w]}')
    if not any(k == 'long' for k, _ in days): bad.append(f'week {w + 1}: no long day')
print('\n'.join(bad[:12]) or 'keeps every limit')
