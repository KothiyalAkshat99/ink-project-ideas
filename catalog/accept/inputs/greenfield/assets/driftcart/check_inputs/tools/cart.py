"""Karts in whole numbers: docs/FIXED.md (physics 1) and docs/FIXED-2.md (physics 2), boxes, rollback. Standard library only."""
import os
import re

BUG = os.environ.get("REF_BUG", "")
U = 65536
HALF = 19660                    # half a kart
SIN = None
KEYS = "GBLRDI"


def sine():
    """the table of tables/sine.txt: 256 directions, one turn, times 16384"""
    global SIN
    if SIN is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sine.txt")
        SIN = [int(x) for l in open(p) for x in l.split("#")[0].split()]
        assert len(SIN) == 256
    return SIN


class Bad(Exception):
    pass


class Track:
    def __init__(t, text):
        t.name, t.laps, t.dir, t.map = "?", 3, 0, []
        L = text.replace("\r", "").split("\n")
        i = 0
        while i < len(L) and L[i].strip() != "map":
            w = L[i].split("#")[0].split()
            if w[:1] == ["track"]:
                t.name = " ".join(w[1:])
            elif w[:1] == ["laps"]:
                t.laps = int(w[1])
            elif w[:1] == ["start"]:
                t.dir = {"right": 0, "down": 16384, "left": 32768, "up": 49152}[w[1]]
            elif w:
                raise Bad(f"line {i + 1}: {L[i]}")
            i += 1
        t.map = [x.rstrip() for x in L[i + 1:] if x.strip()]
        t.W, t.H = max(map(len, t.map)), len(t.map)
        t.map = [x.ljust(t.W, "#") for x in t.map]
        t.start, t.checks = {}, 0
        t.boxes = []
        for y, r in enumerate(t.map):
            for x, c in enumerate(r):
                if c in "ABCD":
                    t.start[c] = (x, y)
                elif c in "123456789":
                    t.checks = max(t.checks, int(c))
                elif c == "?":
                    t.boxes.append((x, y))

    def at(t, x, y):
        return t.map[y][x] if 0 <= y < t.H and 0 <= x < t.W else "#"

    def wall(t, x, y):
        """does a kart with its middle here touch a wall"""
        for a in ((x - HALF) >> 16, (x + HALF) >> 16):
            for b in ((y - HALF) >> 16, (y + HALF) >> 16):
                if t.at(a, b) == "#":
                    return True
        return False


F = ("x", "y", "a", "vx", "vy", "speed", "charge", "boost", "stun", "next", "lap", "done", "item", "ph")


class Kart:
    __slots__ = F

    def __init__(k, x, y, a, ph=1):
        k.x, k.y, k.a = x, y, a
        k.vx = k.vy = k.speed = k.charge = k.boost = k.stun = k.lap = k.done = k.item = 0
        k.next, k.ph = 1, ph

    def copy(k):
        q = Kart.__new__(Kart)
        for f in F:
            setattr(q, f, getattr(k, f))
        return q


def sh(v, n):
    """shift with rounding down; the wrong variant cuts towards zero"""
    return v >> n if BUG != "trunc" or v >= 0 else -((-v) >> n)


# physics: top road, top grass, steer, steer while drifting, side kept on road and while drifting, charge small and big, boost small and big
PH = {1: dict(top=13107, grass=5898, gas=131, steer=400, dsteer=560, keep=192, dkeep=245, c1=40, c2=90, b1=25, b2=60, wall=1),
      2: dict(top=13107, grass=5898, gas=118, steer=380, dsteer=600, keep=184, dkeep=248, c1=30, c2=75, b1=30, b2=80, wall=2)}


class World:
    """everything that moves. catch: the catch-up rule of docs/BOXES.md"""

    def __init__(w, track, n, seed=1, catch=False, ph=None, boxes=True):
        w.t, w.tick, w.rng, w.catch = track, 0, seed or 1, catch
        w.k = []
        for i in range(n):
            x, y = track.start["ABCD"[i]]
            w.k.append(Kart(x * U + U // 2, y * U + U // 2, track.dir, (ph or [1] * n)[i]))
        w.box = [0] * len(track.boxes) if boxes else None      # ticks until it is there again
        w.peels = []                                           # (x, y, kart that may not slip on it yet)
        w.events = []

    def copy(w):
        q = World.__new__(World)
        q.t, q.tick, q.rng, q.catch, q.k = w.t, w.tick, w.rng, w.catch, [k.copy() for k in w.k]
        q.box, q.peels, q.events = w.box and w.box[:], w.peels[:], []
        return q

    def rand(w):
        r = w.rng
        r ^= r << 13 & 0xFFFFFFFF
        r ^= r >> 17
        r ^= r << 5 & 0xFFFFFFFF
        w.rng = r
        return r

    def places(w):
        """karts from the first to the last"""
        return sorted(range(len(w.k)), key=lambda i: (w.k[i].done or 1 << 30, -w.k[i].lap, -w.k[i].next, i))

    def drive(w, k, keys, behind=0):
        S = sine()
        t, P = w.t, PH[k.ph]
        if k.stun:
            k.stun -= 1
            k.a = k.a + 1500 & 65535
            keys = ""
        if k.done:
            keys = ""
        L, R, D = "L" in keys, "R" in keys, "D" in keys
        sp = k.speed
        fast = sp >= 6554
        drift = D and fast
        if L != R and not -1311 < sp < 1311:
            q = P["dsteer"] if drift else P["steer"]
            k.a = k.a + (q if R == (sp > 0) else -q) & 65535
        c, s = S[(k.a >> 8) + 64 & 255], S[k.a >> 8]
        f, g = sh(k.vx * c + k.vy * s, 14), sh(k.vy * c - k.vx * s, 14)
        here = t.at(k.x >> 16, k.y >> 16)
        grass = here == ","
        if drift:
            k.charge += L != R
        elif k.charge:
            if k.charge >= P["c1"]:
                k.boost = max(k.boost, P["b2"] if k.charge >= P["c2"] else P["b1"])
            k.charge = 0
        if here == "+":
            k.boost = max(k.boost, 45)
        top = P["grass"] if grass else P["top"]
        top += behind * 820
        if k.boost:
            k.boost -= 1
            top += 6553
            f += 400
        if "G" in keys and "B" not in keys:
            if f < top:
                f += P["gas"]
        elif "B" in keys:
            f = max(f - 262, -3277)
        else:
            f -= sh(f, 6)
        if f > top:
            f -= sh(f - top, 4) + 1
        g = sh(g * (253 if here == "~" else 218 if grass else P["dkeep"] if drift else P["keep"]), 8)
        k.vx, k.vy, k.speed = sh(f * c - g * s, 14), sh(f * s + g * c, 14), f
        if t.wall(k.x + k.vx, k.y):
            k.vx = -sh(k.vx, P["wall"])
        else:
            k.x += k.vx
        if t.wall(k.x, k.y + k.vy):
            k.vy = -sh(k.vy, P["wall"])
        else:
            k.y += k.vy

    def step(w, inputs):
        """one tick; inputs: a string of keys per kart"""
        t, K = w.t, w.k
        w.tick += 1
        ev = w.events
        behind = [0] * len(K)
        if w.catch:
            for n, i in enumerate(w.places()):
                behind[i] = n
        for i, k in enumerate(K):
            w.drive(k, inputs[i], behind[i])
        for i in range(len(K)):
            for j in range(i + 1, len(K)):
                a, b = K[i], K[j]
                dx, dy = b.x - a.x, b.y - a.y
                px, py = 2 * HALF - abs(dx), 2 * HALF - abs(dy)
                if px <= 0 or py <= 0:
                    continue
                if px <= py:
                    m = (px >> 1) + 1
                    m = m if dx >= 0 else -m
                    a.vx, b.vx = b.vx, a.vx
                    if not t.wall(a.x - m, a.y):
                        a.x -= m
                    if not t.wall(b.x + m, b.y):
                        b.x += m
                else:
                    m = (py >> 1) + 1
                    m = m if dy >= 0 else -m
                    a.vy, b.vy = b.vy, a.vy
                    if not t.wall(a.x, a.y - m):
                        a.y -= m
                    if not t.wall(b.x, b.y + m):
                        b.y += m
        if w.box is not None:
            for i in range(len(w.box)):
                if w.box[i]:
                    w.box[i] -= 1
            for i, k in enumerate(K):
                if k.done:
                    continue
                p = (k.x >> 16, k.y >> 16)
                if "I" in inputs[i] and k.item and not k.stun:
                    if k.item == 1:
                        k.boost = max(k.boost, 60)
                        ev.append((w.tick, i, "drinks guarana"))
                    elif k.item == 2:
                        w.peels.append((k.x, k.y, i))
                        ev.append((w.tick, i, "drops a peel"))
                    else:
                        ev.append((w.tick, i, "honks"))
                        for j, o in enumerate(K):
                            if j != i and abs(o.x - k.x) < 3 * U and abs(o.y - k.y) < 3 * U and not o.stun and not o.done:
                                o.stun = 30
                                ev.append((w.tick, j, "spins"))
                    k.item = 0
                for b, q in enumerate(t.boxes):
                    if q == p and not w.box[b] and not k.item:
                        w.box[b] = 300
                        k.item = w.rand() % 3 + 1
                        ev.append((w.tick, i, "takes " + ("guarana", "a peel", "a horn")[k.item - 1]))
                for q in w.peels[:]:
                    near = abs(q[0] - k.x) < 2 * HALF and abs(q[1] - k.y) < 2 * HALF
                    if q[2] == i:
                        if not near:
                            w.peels[w.peels.index(q)] = (q[0], q[1], -1)
                    elif near and not k.stun:
                        w.peels.remove(q)
                        k.stun = 45
                        ev.append((w.tick, i, "slips"))
        for i, k in enumerate(K):
            if k.done:
                continue
            c = t.at(int(k.x) >> 16, int(k.y) >> 16)
            if c in "123456789" and int(c) == k.next:
                k.next += 1
            elif c == "=" and k.next > t.checks:
                k.lap, k.next = k.lap + 1, 1
                if k.lap == t.laps:
                    k.done = w.tick
                    ev.append((w.tick, i, "finishes"))
                else:
                    ev.append((w.tick, i, f"lap {k.lap}"))

    def state(w):
        """docs/FIXED.md, the state in text"""
        L = [f"tick {w.tick} dice {w.rng}"]
        for i, k in enumerate(w.k, 1):
            L.append(f"kart {i} x {k.x} y {k.y} a {k.a} vx {k.vx} vy {k.vy} speed {k.speed} charge {k.charge} boost {k.boost} spin {k.stun} next {k.next} lap {k.lap} done {k.done} item {k.item}")
        return "\n".join(L) + "\n"


# ---- keys ----
def read_keys(text):
    """runs `120 GL` -> a list of strings, one per tick"""
    out = []
    for n, l in enumerate(text.split("\n"), 1):
        w = l.split("#")[0].split()
        if not w:
            continue
        if len(w) != 2 or not re.fullmatch("[0-9]+", w[0]) or not (w[1] == "-" or set(w[1]) <= set(KEYS)):
            raise Bad(f"line {n}: {l.strip()}")
        if len(w[0]) > 6 or len(out) + int(w[0]) > 216000:
            raise Bad("longer than an hour")
        out += ["" if w[1] == "-" else w[1]] * int(w[0])
    return out


def write_keys(K):
    out, i = [], 0
    while i < len(K):
        j = i
        while j < len(K) and K[j] == K[i]:
            j += 1
        out.append(f"{j - i} {K[i] or '-'}")
        i = j
    return "\n".join(out) + "\n"


def norm(k):
    return "".join(c for c in KEYS if c in k)
