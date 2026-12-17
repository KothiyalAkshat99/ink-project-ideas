#!/usr/bin/env python3
"""The meter under the stairs: one reading per second, "seconds volts watts". usage: meter.py SEED SECONDS [FROM]   (same seed, same readings; FROM: only later ones)
With sleeps, a day that comes and goes, clouds, a pump that pulls the volts down. Whole numbers only. Standard library only."""
import sys
x = int(sys.argv[1]) * 2654435761 % 2**32 or 1; n = int(sys.argv[2]); first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
def r(k):
    global x
    x ^= x << 13 & 0xffffffff; x ^= x >> 17; x ^= x << 5 & 0xffffffff; return x % k
charge = 3000; cloud = 100; pull = 0; left = 0; t = 0; out = []
DAY = 14400
while t < n:
    t += 1
    if r(40000) == 0: t += 1 + r(5400)
    elif r(300) == 0: t += 1 + r(4)
    d = (t + 3000) % DAY; light = max(0, d * (DAY // 2 - d) * 1200 // (DAY // 4) ** 2) if d < DAY // 2 else 0
    if r(700) == 0: cloud = 10 + r(91)
    if left: left -= 1
    elif r(2500) == 0: left = 60 + r(1500); pull = 40 + r(160)
    sun = max(0, light * cloud // 100 + r(21) - 10); p = pull if left else 12
    if r(8) == 0: charge = min(9000, max(0, charge + (sun - 330 - 4 * p) // 90))
    v = 4690 + charge * 480 // 9000 + sun // 12 - p + r(9) - 4
    if t > n: break
    if t > first: out.append(f'{t} {v // 100}.{v % 100:02d} {sun}')
sys.stdout.write('\n'.join(out) + '\n')
