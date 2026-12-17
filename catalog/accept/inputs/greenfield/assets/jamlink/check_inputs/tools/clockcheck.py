#!/usr/bin/env python3
"""Two sound cards for three hours. usage: clockcheck.py make OUT SEED MILLIONTHS WANDER SECONDS   writes a .times file
clockcheck.py check SEED MILLIONTHS WANDER SECONDS RATES   what `jam clock` printed, against the card that only this tool knows"""
import math, random, sys


def card(ppm, wander, s):
    """blocks x 5000 us that her card has made after s seconds of our clock, minus s: in us"""
    w = 2 * math.pi / 5400; return ppm * s + wander * (1 - math.cos(w * s)) / w


def make(out, seed, ppm, wander, secs):
    r = random.Random(seed); n0 = r.randrange(65536); o = []; k = 0
    while True:
        s = k * 5e-3 / (1 + ppm * 1e-6)
        for _ in range(3): s = k * 5e-3 - card(ppm, wander, s) * 1e-6
        if s >= secs: break
        o.append((round(s * 1e6 + 18000 + min(r.expovariate(1 / 8000), 40000)), (n0 + k) % 65536)); k += 20
    o.sort(); t0 = 1000000; open(out, 'w').write(''.join(f'{t + t0} {n}\n' for t, n in o)); return o[0][0] / 1e6


def check(ppm, wander, secs, rates, first):
    L = open(rates).read().split('\n')[:-1]; c = 0.0; D = None; worst = 0; before = 0.0
    if not secs - 2 <= len(L) <= secs + 1: return print(f'{len(L)} lines for {secs} seconds')
    for s, l in enumerate(L):
        a = l.split(); r = float(a[1])
        if int(a[0]) != s or a[1][0] not in '+-' or len(a[1].split('.')[1]) != 3: return print(f'line {s + 1}: `{l}`')
        if abs(r - before) > 20.0005: return print(f'second {s}: the rate jumps from {before} to {r}')
        if abs(r) > 500: return print(f'second {s}: {r}')
        d = card(ppm, wander, s + first) - c
        if s == 600: D = d
        if D is not None: worst = max(worst, abs(d - D))
        if D is not None and abs(d - D) > 2000: return print(f'second {s}: {abs(d - D) / 1000:.1f} ms away from where we were at minute 10')
        c += r; before = r
    print(f'{len(L) // 60} minutes, never more than 2 ms'); '-v' in sys.argv and print(f'worst {worst:.0f} us')


a = sys.argv
if a[1] == 'make': make(a[2], int(a[3]), float(a[4]), float(a[5]), int(a[6]))
else:
    import os, tempfile
    with tempfile.TemporaryDirectory() as t: first = make(os.path.join(t, 'x'), int(a[2]), float(a[3]), float(a[4]), min(int(a[5]), 60))
    check(float(a[3]), float(a[4]), int(a[5]), a[6], first)
