#!/usr/bin/env python3
"""Lives through a year with a printed plan and compares it with the two simple ways. usage: yearcheck.py PLAN YEAR_FOLDER
Prints what is wrong, or "5 percent better". Rules: docs/YEAR.md. Standard library only."""
import sys
plan, d = sys.argv[1:3]; g = lambda f: [l.strip().split(',') for l in open(f'{d}/{f}') if l.strip()][1:]
H = {a: int(b) for a, b in (l.split() for l in open(d + '/house.txt') if l.strip())}; hours = [tuple(map(int, r)) for r in g('hours.csv')]; jobs = [(r[0], *map(int, r[1:])) for r in g('jobs.csv')]; days = len(hours) // 24; bad = []
def live(start):
    st = H['start']; pts = 0
    for x in range(days):
        todo = [j for j in jobs if x % j[5] == j[5] - 1]; pts += 30000 * sum(start[x, j[0]] is None for j in todo)
        for h in range(24):
            _, _, sun, need, z = hours[24 * x + h]; need += sum(j[1] for j in todo if start[x, j[0]] is not None and start[x, j[0]] <= h < start[x, j[0]] + j[2])
            if sun >= need: st = min(H['battery'], st + (sun - need) * 90 // 100)
            elif z: pts += need - sun
            else: t = min(need - sun, max(0, st - H['lowest'])); st -= t; pts += 10 * (need - sun - t)
    return pts // 10
way = lambda f: live({(x, j[0]): f(j) for x in range(days) for j in jobs})
early = way(lambda j: j[3]); noon = way(lambda j: min(range(j[3], j[4] - j[2] + 2), key=lambda s: (abs(2 * s + j[2] - 25), s)))
rows = [l.strip() for l in open(plan) if l.strip()]; last = rows.pop() if rows else ''; start = {}; want = [(x, j) for x in range(days) for j in jobs if x % j[5] == j[5] - 1]
if len(rows) != len(want): print(f'{len(rows)} lines for {len(want)} jobs'); sys.exit()
for l, (x, j) in zip(rows, want):
    p = l.split(',')
    if len(p) != 3 or p[:2] != [str(x), j[0]]: print(f'expected day {x} {j[0]}: {l}'); sys.exit()
    a = None if p[2] == '-' else int(p[2]); start[x, j[0]] = a
    if a is not None and not j[3] <= a <= j[4] - j[2] + 1: bad.append(f'not allowed: {l}')
pts = live(start)
if last != f'points {pts}': bad.append(f'says {last}, it is {pts}')
if pts * 100 > 95 * min(early, noon): bad.append(f'{pts} points, early {early}, noon {noon}')
print('\n'.join(bad[:10]) or '5 percent better')
