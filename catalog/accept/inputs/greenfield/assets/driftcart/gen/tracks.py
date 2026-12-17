"""Paints tracks from a few points, and drives them: three drivers that only look at the map. Standard library only."""
import heapq
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "check_inputs", "tools"))
import cart as C


def curve(P, n=40):
    out = []
    m = len(P)
    for i in range(m):
        a, b, c, d = (P[(i + k) % m] for k in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out


def paint(name, W, H, P, laps=3, half=2.3, verge=1.2, checks=4, boxes=(), pads=(), oil=(), direction="right"):
    """P[0] is the finish; the road there has to go in `direction`"""
    L = curve(P)
    g = [["#"] * W for _ in range(H)]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            d = min(math.hypot(x + .5 - a, y + .5 - b) for a, b in L)
            g[y][x] = "." if d <= half else "," if d <= half + verge else "#"
    n = len(L)

    def across(i, ch):
        (a, b), (c, d) = L[i % n], L[(i + 2) % n]
        u = math.hypot(c - a, d - b)
        nx, ny = -(d - b) / u, (c - a) / u
        for way in (1, -1):
            for s in range(0, 130):
                x, y = int(a + way * nx * s / 20), int(b + way * ny * s / 20)
                if g[y][x] == "#":
                    break
                if g[y][x] in ".,":
                    g[y][x] = ch
        return a, b, nx, ny
    for k in range(1, checks + 1):
        # thick enough that nobody jumps over it
        i = n * k // (checks + 1)
        for j in range(i, i + 12):
            if math.hypot(L[j % n][0] - L[i][0], L[j % n][1] - L[i][1]) < 1:
                across(j, str(k))
    across(0, "=")
    a, b = L[0]
    dx, dy = {"right": (1, 0), "down": (0, 1), "left": (-1, 0), "up": (0, -1)}[direction]
    for i, ch in enumerate("ABCD"):
        back, side = 2 + 1.5 * i, (-1.1 if i % 2 else 1.1)
        g[int(b - dy * back + dx * side)][int(a - dx * back - dy * side)] = ch
    for f, ch, w in [(f, "?", 30) for f in boxes] + [(f, "+", 8) for f in pads] + [(f, "~", 16) for f in oil]:
        i = int(n * f)
        (a, b), (c, d) = L[i % n], L[(i + 2) % n]
        u = math.hypot(c - a, d - b)
        nx, ny = -(d - b) / u, (c - a) / u
        for s in ((-24, 0, 24) if ch == "?" else range(-w, w + 1, 4)):
            x, y = int(a + nx * s / 20), int(b + ny * s / 20)
            if g[y][x] == ".":
                g[y][x] = ch
    return f"track {name}\nlaps {laps}\nstart {direction}\nmap\n" + "\n".join("".join(r) for r in g) + "\n"


class Driver:
    """keys for one kart; level 0 easy, 1 medium, 2 hard"""

    # look ahead, and per speed; top speed; brake when the road turns by this much, above this speed; dead zone; drift from here on (0 never)
    PAR = [(3, 14, 8500, 8000, 6500, 1200, 0), (3, 14, 11000, 12000, 9000, 900, 0), (3, 12, 99999, 9000, 9500, 1500, 7000)]

    def __init__(d, track, level=2, who=0):
        d.par, d.last = d.PAR[level] if isinstance(level, int) else level, 0
        d.t, d.level, d.who, d.fields = track, level, who, {}
        # distance to the nearest wall or verge
        t = track
        d.clear = {}
        free = [(x, y) for y in range(t.H) for x in range(t.W) if t.at(x, y) != "#"]
        bad = [(x, y) for y in range(-1, t.H + 1) for x in range(-1, t.W + 1) if t.at(x, y) == "#"]
        near = {}
        for x, y in free:
            near[(x, y)] = min((abs(x - a) + abs(y - b) for a in range(x - 4, x + 5) for b in range(y - 4, y + 5) if t.at(a, b) in "#,"), default=5)
        d.clear = near

    def field(d, nxt):
        """cost to the next gate for every tile"""
        if nxt in d.fields:
            return d.fields[nxt]
        t = d.t
        want = str(nxt) if nxt <= t.checks else "="
        Q = [(0, x, y) for (x, y) in d.clear if t.at(x, y) == want]
        D = {(x, y): 0 for _, x, y in Q}
        heapq.heapify(Q)
        while Q:
            c, x, y = heapq.heappop(Q)
            if D[(x, y)] < c:
                continue
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    p = x + a, y + b
                    if (a or b) and p in d.clear and (x + a, y) in d.clear and (x, y + b) in d.clear:
                        h = c + math.hypot(a, b) * (1 + 3 / (1 + d.clear[p]) ** 1.5 + (4 if t.at(*p) == "," else 0))
                        if h < D.get(p, 1e9):
                            D[p] = h
                            heapq.heappush(Q, (h, *p))
        d.fields[nxt] = D
        return D

    def keys(d, w):
        k, t = w.k[d.who], d.t
        x, y, nxt = k.x >> 16, k.y >> 16, k.next
        A = d.par
        look = A[0] + int(k.speed / 65536 * A[1])
        path = []
        for _ in range(look + 4):
            D = d.field(nxt)
            if D.get((x, y), 1e9) == 0:
                nxt = nxt + 1 if nxt <= t.checks else 1
                D = d.field(nxt)
            q = min(((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (x + a, y + b) in D and (x + a, y) in D and (x, y + b) in D), key=lambda p: (D[p], p), default=None)
            if not q:
                break
            x, y = q
            path.append(q)
        if not path:
            return "B"
        ang = lambda p: int(math.atan2((p[1] + .5) * 65536 - k.y, (p[0] + .5) * 65536 - k.x) / 2 / math.pi * 65536)
        diff = (ang(path[min(look, len(path)) - 1]) - k.a + 32768 & 65535) - 32768
        far = (ang(path[-1]) - k.a + 32768 & 65535) - 32768
        s = ""
        v = k.speed
        if v > A[2] or abs(far) > A[3] and v > A[4]:
            s += "B" if v > A[4] and abs(far) > A[3] else ""
        else:
            s += "G"
        if abs(diff) > A[5]:
            s += "R" if diff > 0 else "L"
            if A[6] and (abs(diff) > A[6] or k.charge and diff * d.last > 0 and abs(diff) > 600):
                s += "D"
                d.last = diff
        if k.item and not k.stun and w.tick % 40 == 0:
            s += "I"
        return C.norm(s)


def drive(text, level, limit=20000, ph=1, n=1, who=0, hold=1):
    t = C.Track(text)
    w = C.World(t, n, ph=[ph] * n, boxes=n > 1)
    d = Driver(t, level)
    K = []
    while not w.k[0].done and len(K) < limit:
        if len(K) % hold == 0:
            s = d.keys(w).replace("I", "") + ("I" if n == 1 and len(K) % (hold * 25) == 0 and hold > 1 else "")
        K.append(s)
        w.step([s] * n)
    return K, w


TRACKS = {
    "treino": dict(name="Treino", W=58, H=32, P=[(22, 8), (36, 8), (46, 11), (49, 17), (45, 22), (36, 24), (22, 24), (13, 22), (9, 16), (13, 10)], laps=1, half=4.2, verge=1.5, checks=3),
    "quintal": dict(name="Quintal", W=60, H=34, P=[(24, 9), (38, 9), (48, 13), (50, 19), (45, 24), (36, 26), (22, 25), (13, 22), (10, 16), (14, 11)], laps=1, half=4, verge=1.5, pads=(.22, .55), oil=(.75,), checks=4),
    "vale": dict(name="Vale dos Sinos", W=64, H=26, P=[(26, 5), (48, 5), (58, 9), (55, 18), (42, 20), (36, 13), (27, 14), (22, 21), (9, 20), (6, 11), (12, 5)], boxes=(.2, .62), pads=(.45,), oil=(.83,)),
    "feitoria": dict(name="Feitoria", W=54, H=30, P=[(20, 5), (38, 5), (48, 10), (46, 22), (36, 25), (30, 17), (20, 16), (17, 24), (7, 23), (6, 9), (11, 5)], laps=3, boxes=(.3, .7), pads=(.12,), checks=5),
    "rodoviaria": dict(name="Rodoviária, de noite", W=70, H=34, P=[(30, 28), (50, 28), (64, 24), (62, 12), (50, 6), (40, 13), (30, 6), (14, 6), (6, 14), (14, 19), (8, 27), (18, 28)], laps=2, boxes=(.15, .5, .8), oil=(.35,), pads=(.6,), checks=7),
}
if __name__ == "__main__":
    import sys
    import time
    for n, kw in TRACKS.items():
        T = paint(**kw)
        print(T)
        for lv in (0, 1, 2):
            s = time.time()
            K, w = drive(T, lv)
            k = w.k[0]
            print(n, lv, "done", k.done, "lap", k.lap, "next", k.next, round(time.time() - s, 1))
