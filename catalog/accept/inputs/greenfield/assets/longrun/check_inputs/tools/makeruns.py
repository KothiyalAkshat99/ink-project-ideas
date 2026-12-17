#!/usr/bin/env python3
"""Writes watch files (docs/WATCH.md). usage: makeruns.py OUT SEED FIRST_DAY DAYS RUNS STEP   (STEP: seconds between points)
The same arguments give the same bytes. Whole numbers only. Standard library only."""
import os, random, struct, sys
from datetime import datetime, timedelta
T0 = datetime(2000, 1, 1); TAB = []
for b in range(256):
    c = b
    for _ in range(8): c = (c << 1 ^ 7) & 255 if c & 128 else c << 1
    TAB.append(c)
def rec(t, *p, f=''):
    b = struct.pack('<' + f, *p); b = bytes([t, len(b)]) + b; c = 0
    for x in b: c = TAB[c ^ x]
    return b'\xa5' + b + bytes([c])
def run(start, dm, pace, step, seed, pauses=True, heart=True, extra=True):
    """dm: length in decimetres, pace: seconds per km"""
    R = random.Random(seed); o = [rec(1, int((start - T0).total_seconds()), f='I')]; t = d = 0; v = 10000 * step // pace; h = 105; hill = 0; w = 100
    if extra: o.append(rec(9, 87, 3, f='BB'))
    while d < dm and t < 60000:
        if pauses and R.randrange(5000 // step + 1) == 0 and t: o.append(rec(3, t, f='H')); t += 20 + R.randrange(200); o.append(rec(4, t, f='H'))
        if R.randrange(60) == 0: w = 70 + R.randrange(62)
        hill += R.randrange(7) - 3; t += step if R.randrange(40) else 2 * step; d += max(0, v * w // 100 + R.randrange(2 * step + 1) - step); goal = 118 + (330 - min(330, pace)) // 3 + (w - 100) // 2 + t // 500; h += (goal - h) // 8 + R.randrange(5) - 2
        if d >= dm: break
        o.append(rec(2, t, d, (0 if not heart or R.randrange(90) == 0 else max(60, min(205, h))), 2100 + hill, f='HIBh'))
        if extra and R.randrange(200) == 0: o.append(rec(9, 80, 3, f='BB'))
    return b''.join(o) + rec(5, t, max(d, 0) if d < dm else dm, f='HI')
def name(x): return f'{x:%Y-%m-%d-%H%M}.run'
def history(out, seed, first, days, runs, step, scale=100):
    R = random.Random(seed); os.makedirs(out, exist_ok=True); day = datetime.fromisoformat(first)
    for k in sorted(R.sample(range(days), runs)):
        x = day + timedelta(k, 3600 * R.choice([6, 6, 6, 17]) + 60 * R.randrange(50) + R.randrange(60)); kind = R.randrange(10); km = [5, 6, 7, 8, 8, 10, 10, 12, 16, 21][kind] * scale + R.randrange(100); pace = [290, 330, 320, 310, 345, 255, 300, 280, 325, 300][kind] + R.randrange(-12, 13)
        open(f'{out}/{name(x)}', 'wb').write(run(x, km * 100, pace, step, R.randrange(10**9)))
if __name__ == '__main__': history(sys.argv[1], int(sys.argv[2]), sys.argv[3], *map(int, sys.argv[4:7]))
