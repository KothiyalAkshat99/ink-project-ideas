#!/usr/bin/env python3
"""Makes every data file of the card. usage: python3 -I gen/make.py [OUTDIR]   (default: the asset folder).
Seeded, standard library only, integers in the files. The old model in samples/old comes from gen/make_old.sh."""
import math, os, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def put(path, head, rows):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(",".join(head) + "\n")
        for r in rows: f.write(",".join(map(str, r)) + "\n")

def byte(v): return max(0, min(255, int(round(v))))

# ---------------------------------------------------------------- the balcony: 32 loudness bands, 0..255
# every caller has two ways of calling; the second way of one sits near the first way of another, so a plain
# "nearest average" does badly and a small net does well
PEAKS = {"koha": [(6, 10), (19, 23)], "polkichcha": [(19, 10), (27, 14)], "demalichcha": [(10, 23), (14, 27)],
         "kottoruwa": [(6, 14), (3, 23)], "trishaw": [(3, 14), (10, 19)]}
def call(rng, who):
    way = rng.choice(PEAKS[who]); shift = rng.gauss(0, .55); loud = rng.uniform(.65, 1.15); rain = rng.random() < .25
    v = []
    for b in range(32):
        x = 22 + sum(190 * h * loud * math.exp(-((b - p - shift) / 1.5) ** 2) for p, h in zip(way, (1, rng.uniform(.7, 1))))
        if rain: x += 45 * math.exp(-(b / 18))
        v.append(byte(x + rng.gauss(0, 13)))
    return v
def calls(seed, per, order):
    rng = random.Random(seed); rows = [[who] + call(rng, who) for who in PEAKS for _ in range(per)]
    if order: rng.shuffle(rows)
    return rows
bands = ["label"] + [f"b{i:02d}" for i in range(32)]
put("samples/calls/train.csv", bands, calls(2101, 110, False))     # one caller after the other, as she recorded them
put("samples/calls/test.csv", bands, calls(2102, 40, True))
put("check_inputs/calls-unheard.csv", bands, calls(2103, 50, True))

# ---------------------------------------------------------------- the wand: 40 steps of x, y, z, 0..255, 128 = still
STROKES = {"ක": lambda u: (math.sin(2 * math.pi * u), math.sin(4 * math.pi * u), .3),
           "ග": lambda u: (math.sin(2 * math.pi * u), -math.sin(4 * math.pi * u), .3),
           "ම": lambda u: (math.sin(4 * math.pi * u), math.cos(2 * math.pi * u), 0),
           "ය": lambda u: (2 * u - 1, math.sin(6 * math.pi * u), -.3),
           "ර": lambda u: (1 - 2 * u, math.sin(6 * math.pi * u), -.3),
           "ස": lambda u: (math.sin(6 * math.pi * u), 1 - 2 * u, .3),
           "හ": lambda u: (math.cos(4 * math.pi * u), math.sin(2 * math.pi * u), -.2)}
def wave(rng, letter, tilt=0.0, tempo=(16, 21), noise=7):
    n = rng.uniform(*tempo); start = rng.uniform(1, 39 - n); amp = rng.uniform(70, 110); v = []
    for t in range(40):
        u = (t - start) / n; p = STROKES[letter](u) if 0 <= u <= 1 else (0, 0, 0)
        x, y = p[0] * math.cos(tilt) - p[1] * math.sin(tilt), p[0] * math.sin(tilt) + p[1] * math.cos(tilt)
        v += [byte(128 + amp * c + rng.gauss(0, noise)) for c in (x, y, p[2])]
    return v
axes = ["label"] + [f"{a}{t:02d}" for t in range(40) for a in "xyz"]
def waves(seed, letters, per, order, **kw):
    rng = random.Random(seed); rows = []
    for l in letters:
        for _ in range(per):
            k = {a: (b(rng) if callable(b) else b) for a, b in kw.items()}; rows.append([l] + wave(rng, l, **k))
    if order: rng.shuffle(rows)
    return rows
SIX = "කගමයරස"
put("samples/wand/train.csv", axes, waves(2201, SIX, 45, False))
put("samples/wand/test.csv", axes, waves(2202, SIX, 25, True))
put("check_inputs/wand-unseen.csv", axes, waves(2203, SIX, 30, True))
# the Kandy workshop: other people's arms (tilted, slower, shakier)
put("samples/wand/kandy.csv", axes, waves(2204, SIX, 20, True, tilt=lambda r: r.gauss(.35, .25), tempo=(13, 25), noise=12))
# Galle: one letter more, twelve examples of each
put("samples/galle/train.csv", axes, waves(2205, SIX + "හ", 12, False))
put("samples/galle/test.csv", axes, waves(2206, SIX + "හ", 15, True))

# ---------------------------------------------------------------- dawn: one long loudness trace a row, 16384 steps
def dawn(seed, rows):
    rng = random.Random(seed); out = []
    for i in range(rows):
        k = ["koha", "quiet"][i % 2]; v = [30 + rng.gauss(0, 6) for _ in range(16384)]
        for _ in range(9 if k == "koha" else 3):
            s = rng.randrange(0, 15500); f = .05 if k == "koha" else .011
            for t in range(700): v[s + t] += 90 * math.sin(math.pi * t / 700) * (1 + math.sin(2 * math.pi * f * t)) / 2
        out.append([k] + [byte(x) for x in v])
    return out
put("samples/dawn/dawn.csv", ["label"] + [f"t{i}" for i in range(16384)], dawn(2301, 8))
