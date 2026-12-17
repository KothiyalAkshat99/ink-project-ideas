#!/usr/bin/env python3
"""Floors, teams and orders, seeded. usage: make_floors.py [OUTDIR]"""
import os, random, sys
from collections import deque
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def put(p, s): p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
NAMES = "ama chidi efe ngozi tunde ifeoma kelechi zainab obi adaeze musa amaka segun halima uche bisi emeka yetunde danjuma chioma ikenna funmi bala nkem tobi sade ebuka aisha dayo onyeka kunle hauwa jide ugo temi sani chika lola femi nneka ahmed ify gozie rita wale binta ezinne tari okoro simi ebele dapo remi kosi yemi nnamdi lara gbenga ada zuby".split()
def hall(cols, rows, w=4, aisle=1, rim=1, gap=1):   # shelves of w x 2 squares, aisles between
    W = 2 + 2 * rim + cols * w + (cols - 1) * aisle; H = 2 + 2 * rim + rows * 2 + (rows - 1) * gap
    g = [["#" if x in (0, W - 1) or y in (0, H - 1) else "." for x in range(W)] for y in range(H)]
    for r in range(rows):
        for c in range(cols):
            for a in range(w):
                for b in range(2): g[1 + rim + r * (2 + gap) + b][1 + rim + c * (w + aisle) + a] = "#"
    return ["".join(x) for x in g]
def noise(W, H, p, r):
    while True:
        g = [["#" if x in (0, W - 1) or y in (0, H - 1) or r.random() < p else "." for x in range(W)] for y in range(H)]; f = [(x, y) for y in range(H) for x in range(W) if g[y][x] == "."]; s = {f[0]}; q = deque(s)
        while q:
            x, y = q.popleft()
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if g[v][u] == "." and (u, v) not in s: s.add((u, v)); q.append((u, v))
        if len(s) == len(f): return ["".join(x) for x in g]
def free(g): return [(x, y) for y, l in enumerate(g) for x, c in enumerate(l) if c == "."]
def team(g, n, r, stops=(1, 1), head=""):
    f = free(g); a = r.sample(f, n); z = r.sample(f, n); L = []
    for i in range(n): k = [r.choice(f) for _ in range(r.randint(*stops) - 1)] + [z[i]]; L.append(f"{NAMES[i]:<8} " + " > ".join(f"{x},{y}" for x, y in [a[i]] + k))
    return head + "\n".join(L) + "\n"
r = random.Random(1960)
small = ["##############", "#............#", "#.##.##.##.#.#", "#............#", "##############"]
put("samples/floors/small.txt", "\n".join(small) + "\n"); put("samples/teams/monday.txt", "# monday, early\nama      1,1 > 12,1\nchidi    12,3 > 4,2 > 1,3\nefe      12,1 > 1,1\nngozi    6,3 > 6,1\n")
H = hall(5, 4); put("samples/floors/hall.txt", "\n".join(H) + "\n"); put("samples/teams/hall-12.txt", team(H, 12, r, (1, 3), "# tuesday, the hall in Emene\n")); put("samples/teams/hall-25.txt", team(H, 25, r, (1, 2), "# black friday\n")); put("check_inputs/teams/hall-30.txt", team(H, 30, r, (1, 2)))
pocket = ["###########", "#.........#", "#####.#####", "###########"]; put("samples/floors/pocket.txt", "\n".join(pocket) + "\n"); put("samples/teams/pocket.txt", "# the corner behind the cold room. both have the key\nama      1,1 > 9,1\nchidi    9,1 > 1,1\n")
put("check_inputs/floors/pockets.txt", "\n".join(["#################", "#...............#", "###.#####.#####.#", "#################"]) + "\n"); put("check_inputs/teams/pockets.txt", "ama      1,1 > 13,1\nchidi    13,1 > 1,1\nefe      7,1 > 15,1 > 6,1\n")
put("check_inputs/teams/pocket-late.txt", "# whoever goes first by the list blocks the other\nama      2,1 > 5,1\nchidi    9,1 > 1,1\n")
put("check_inputs/floors/wall.txt", "######\n#..#.#\n#..#.#\n######\n"); put("check_inputs/teams/wall.txt", "ama      1,1 > 2,2\nchidi    1,2 > 4,1\n")
# closed
put("samples/floors/emene.txt", "\n".join(H) + "\n"); W = len(H[0])
put("samples/floors/emene.closed", "# the cleaning machine, up and down the middle\n" + "8..25 " + " ".join(f"{x},7" for x in range(6, 18)) + "\n# new shelf is delivered, for good\n40.. 1,10\n# one way, only to the right, Kelechi painted arrows\noneway 1,4 > " + f"{W - 2},4\noneway {W - 2},10 > 2,10\n")
def ok_team(n, stops, seed):
    q = random.Random(seed); f = [c for c in free(H) if c != (1, 10)]; a = q.sample(f, n); z = q.sample(f, n); L = []
    for i in range(n): k = [q.choice(f) for _ in range(q.randint(*stops) - 1)] + [z[i]]; L.append(f"{NAMES[i]:<8} " + " > ".join(f"{x},{y}" for x, y in [a[i]] + k))
    return "\n".join(L) + "\n"
put("samples/teams/emene.txt", "# wednesday, with the cleaning machine\n" + ok_team(12, (1, 2), 3)); put("check_inputs/teams/emene-16.txt", ok_team(16, (1, 2), 4))
# rooms: small enough to be solved to the best, dense enough to need thought
def room(w, h, p, n, s): q = random.Random(1000 * n + w + s); g = noise(w, h, p, q); return g, team(g, n, q)
for d, k0, L in (("samples", "room-", ((8, 8, .12, 7, 5), (8, 8, .12, 7, 7), (10, 7, .2, 8, 0), (10, 7, .2, 8, 7), (10, 10, .2, 10, 0), (8, 8, .12, 7, 1))), ("check_inputs", "r", ((8, 8, .12, 7, 2), (10, 7, .2, 8, 5), (12, 12, .22, 12, 2), (9, 9, .22, 7, 6)))):
    for k, a in enumerate(L, 1): g, t = room(*a); put(f"{d}/floors/rooms/{k0}{k}.txt", "\n".join(g) + "\n"); put(f"{d}/teams/rooms/{k0}{k}.txt", t)
# orders
def orders(g, n, r, k0=1, time=None):
    f = free(g); t = 0; L = []; drops = r.sample(f, 4)
    for i in range(n): a = r.choice(f); b = r.choice(drops) if r.random() < .6 else r.choice([c for c in f if c != a]); b = b if b != a else f[0]; L.append((f"{t:<4} " if time else "") + f"o{k0 + i:<3} {a[0]},{a[1]} > {b[0]},{b[1]}"); t += r.choice(time) if time else 0
    return "\n".join(L) + "\n"
put("samples/orders/tuesday.txt", "# tuesday, before nine\n" + orders(H, 14, r, 17)); put("check_inputs/orders/few.txt", orders(H, 7, r, 60)); put("check_inputs/orders/many.txt", orders(H, 33, r, 70))
# first
F = team(H, 14, random.Random(8), (1, 2)).split("\n"); put("samples/teams/first.txt", "# chief wants ama and zainab first\n" + "\n".join(l.replace("ama      ", "ama!     ").replace("zainab   ", "zainab!  ") for l in F))
V = team(H, 20, random.Random(9), (1, 2)).split("\n"); q = random.Random(10); put("samples/teams/november.txt", "# everybody's robot is first by now\n" + "\n".join((l.split()[0] + "!").ljust(9) + l[9:] if l and q.random() < .7 else l for l in V))
g, t = room(9, 9, .22, 7, 6); put("check_inputs/floors/rooms/r5.txt", "\n".join(g) + "\n"); put("check_inputs/floors/rooms/r5.closed", "# paint on the floor\n3..9 3,3 4,3 3,4\n6..14 5,6 6,6\n"); put("check_inputs/teams/rooms/r5.txt", t)
g, t = room(8, 8, .12, 7, 1); put("check_inputs/teams/rooms/marked.txt", "\n".join(l.split()[0] + "!  " + l.split(" ", 1)[1].strip() if i in (1, 3, 4, 6) else l for i, l in enumerate(t.strip().split("\n"))) + "\n")
put("check_inputs/teams/crossing.txt", "# both are first, the first line counts\nama!     6,1 > 6,10\nchidi!   3,4 > 11,4\n")
# big
for p, (c, w, n, seed) in (("samples/{}/big/big-1.txt", (6, 7, 50, 0)), ("samples/{}/big/big-2.txt", (7, 7, 60, 22)), ("check_inputs/{}/big/b3.txt", (7, 6, 55, 23))): g = hall(c, w, 4, 1, 2, 2); put(p.format("floors"), "\n".join(g) + "\n"); put(p.format("teams"), team(g, n, random.Random(seed)))
# shifts
put("samples/orders/shift.txt", "# thursday, the first three hours\n" + orders(H, 60, random.Random(31), 1, (0, 2, 5, 8, 12))); put("check_inputs/orders/shift-b.txt", orders(H, 90, random.Random(32), 1, (0, 1, 3, 6)))
put("samples/teams/shift.txt", team(H, 10, random.Random(33), head="# where they stand in the morning, the second square does not matter\n")); put("check_inputs/teams/shift-b.txt", team(H, 16, random.Random(34)))
put("check_inputs/orders/few-timed.txt", orders(H, 7, random.Random(35), 1, (0, 3, 6)))
