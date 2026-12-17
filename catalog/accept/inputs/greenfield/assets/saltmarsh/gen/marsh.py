"""Reference model of saltmarsh: docs/MARSH.md, CREATURES.md, SAVE.md, MOON.md, ECOLOGY-2.md, LOG.md. Standard library only."""
import os

BUG = os.environ.get("REF_BUG", "")
M64 = (1 << 64) - 1
TIDE = [2, 1, 1, 1, 2, 2, 3, 3, 4, 5, 6, 7, 7, 8, 8, 8, 7, 7, 6, 5, 4, 4, 3, 2]
PERIOD = 149
DIRS = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]     # N NE E SE S SW W NW
KEYS = {"k": 0, "u": 1, "l": 2, "n": 3, "j": 4, "b": 5, "h": 6, "y": 7}
CAP = {".": 6, ",": 12}
WALK = set('.,":=H')
NAMES = {"c": "pāpaka", "T": "tōrea", "p": "pātiki", "K": "kuaka"}
NIGHTS = ["Whiro", "Tirea", "Hoata", "Ōuenuku", "Okoro", "Tamatea-a-ngana", "Tamatea-a-hotu", "Tamatea-a-io", "Tamatea-kai-ariki", "Huna",
          "Ari", "Māwharu", "Maure", "Ohua", "Atua", "Ōturu", "Rākau-nui", "Rākau-matohi", "Takirau", "Oike",
          "Korekore-te-whiwhia", "Korekore-te-rawea", "Korekore-piri-ki-Tangaroa", "Tangaroa-ā-mua", "Tangaroa-ā-roto", "Tangaroa-kiokio", "Ōtāne", "Ōrongonui", "Mauri", "Mutuwhenua"]


def mix(z):
    z = (z + 0x9E3779B97F4A7C15) & M64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)


class Map:
    def __init__(self, text, path=""):
        L = text.replace("\r\n", "\n").split("\n")
        self.path, self.text = path, text
        self.name = L[0].split(": ", 1)[1]
        self.w, self.h = map(int, L[1].split()[1:])
        self.t = [list(x) for x in L[2:2 + self.h]]
        self.z = [[int(c) for c in x] for x in L[3 + self.h:3 + 2 * self.h]]
        self.animals, self.moon, self.first = {}, False, 0
        for x in L[3 + 2 * self.h:]:
            f = x.split()
            if f[:1] == ["animals"]:
                inv = {n: k for k, n in NAMES.items()}
                self.animals = {inv[f[i]]: int(f[i + 1]) for i in range(1, len(f), 2)}
            elif f[:1] == ["moon"]:
                self.moon, self.first = True, int(f[1])
        self.start = next((x, y) for y in range(self.h) for x in range(self.w) if self.t[y][x] == "@")
        self.t[self.start[1]][self.start[0]] = "."


class Beast:
    __slots__ = ("id", "k", "x", "y", "food", "hid", "bx", "by")

    def __init__(self, i, k, x, y, food, hid=0, bx=-1, by=-1):
        self.id, self.k, self.x, self.y, self.food, self.hid, self.bx, self.by = i, k, x, y, food, hid, bx, by


class World:
    def __init__(self, m, seed, rules=1, fresh=True):
        self.m, self.seed, self.rules, self.moon = m, seed, rules, m.moon
        self.turn = 0
        self.px, self.py = m.start
        self.cold = self.basket = self.home = self.hunger = 0
        self.over = ""
        self.beds = {(x, y): 5 for y in range(m.h) for x in range(m.w) if m.t[y][x] == ":"}
        self.weed = {}          # (x, y) -> (amount, turn it was true); a missing square is half its cap at turn 0
        self.b = {}             # id -> Beast, ids only grow
        self.next = 1
        self.here = True        # the player is on the marsh
        self.grid = {}          # (x, y) -> [ids]
        self.birds = {}         # the tōrea and kuaka among them
        self.looks = self.maxlooks = 0
        self.today = 0          # cockles dug since midnight
        self.tasks = []         # (n, by, tuangi, patiki, text)
        self.news = []
        self.closed = []        # rahui: (x1, y1, x2, y2, first night, last night)
        self.level_now = self.level()
        if fresh:
            populate(self, m.animals)

    # --- water ---
    def night(self, t=None):
        return ((self.turn if t is None else t) // 288 + self.m.first) % 30

    def level(self, t=None):
        t = self.turn if t is None else t
        v = TIDE[(t % PERIOD) * 24 // PERIOD]
        if self.moon:
            n = self.night(t)
            d = min(n % 15, 15 - n % 15)         # nights from the nearest spring
            if d >= 5:
                v = min(max(v, 2), 6)            # neap
        return v

    def depth(self, x, y):
        return max(0, self.level_now - self.m.z[y][x]) if self.m.t[y][x] not in "=H" else 0

    def rising(self):
        a = self.level()
        t = self.turn
        while self.level(t) == a:
            t += 1
        return self.level(t) > a

    # --- plants ---
    def weed_at(self, x, y):
        cap = CAP.get(self.m.t[y][x], 0)
        if not cap:
            return 0
        v, t0 = self.weed.get((x, y), (cap // 2, 0))
        if v >= cap:
            return v
        o = x * 7 + y * 13
        return min(cap, v + (self.turn + o) // 30 - (t0 + o) // 30)

    def eat_weed(self, x, y):
        self.weed[(x, y)] = (self.weed_at(x, y) - 1, self.turn)

    # --- animals ---
    def die(self, i, sides):
        return mix((self.seed + self.turn * 0x9E3779B97F4A7C15 + i * 0xC2B2AE3D27D4EB4F) & M64) % sides

    def put(self, k, x, y, food, i=None, hid=0, bx=-1, by=-1):
        if i is None:
            i, self.next = self.next, self.next + 1
        else:
            self.next = max(self.next, i + 1)
        if self.rules == 2 and k == "c" and bx < 0:
            bx, by = x, y
        b = Beast(i, k, x, y, food, hid, bx, by)
        self.b[i] = b
        if k in "TK":
            self.birds[i] = b
        self.grid.setdefault((x, y), []).append(i)
        return b

    def move(self, b, x, y):
        self.grid[(b.x, b.y)].remove(b.id)
        b.x, b.y = x, y
        self.grid.setdefault((x, y), []).append(b.id)

    def kill(self, b):
        self.grid[(b.x, b.y)].remove(b.id)
        del self.b[b.id]
        self.birds.pop(b.id, None)

    def nearest(self, x, y, r, ok):
        """nearest animal within r steps that passes ok; ties to the lowest id"""
        for d in range(r + 1):
            best = None
            for yy in range(y - d, y + d + 1):
                if not 0 <= yy < self.m.h:
                    continue
                edge = abs(yy - y) == d
                for xx in (range(x - d, x + d + 1) if edge else (x - d, x + d)):
                    if not 0 <= xx < self.m.w:
                        continue
                    self.looks += 1
                    for i in self.grid.get((xx, yy), ()):
                        self.looks += 1
                        if (best is None or i < best) and ok(self.b[i]):
                            best = i
            if best is not None:
                return self.b[best]
        return None

    def free(self, x, y):
        return 0 <= x < self.m.w and 0 <= y < self.m.h and self.m.t[y][x] in '.,":' and not any(self.b[i].k == "c" for i in self.grid.get((x, y), ()))

    def crab(self, b):
        if len(self.birds) <= 25:
            self.looks += len(self.birds)
            threat = any(-2 <= o.x - b.x <= 2 and -2 <= o.y - b.y <= 2 for o in self.birds.values())
        else:
            threat = self.nearest(b.x, b.y, 2, lambda o: o.k in "TK") is not None
        danger = threat or self.here and max(abs(self.px - b.x), abs(self.py - b.y)) <= 2
        if self.rules == 2:
            if danger:
                if (b.x, b.y) == (b.bx, b.by):
                    b.hid = 1
                else:
                    b.hid = 0
                    x, y = b.x + sign(b.bx - b.x), b.y + sign(b.by - b.y)
                    if self.free(x, y):
                        self.move(b, x, y)
                return
            b.hid = 0
        else:
            b.hid = int(danger)
            if danger:
                return
        if self.weed_at(b.x, b.y) > 0:
            self.eat_weed(b.x, b.y)
            b.food = min(40, b.food + 1)
        else:
            best, bw = None, 0
            for dx, dy in DIRS:
                x, y = b.x + dx, b.y + dy
                self.looks += 1
                if self.free(x, y) and (self.rules == 1 or max(abs(x - b.bx), abs(y - b.by)) <= 6):
                    w = self.weed_at(x, y)
                    if w > bw:
                        best, bw = (x, y), w
            if best is None:
                dx, dy = DIRS[self.die(b.id, 8)]
                if self.free(b.x + dx, b.y + dy):
                    best = (b.x + dx, b.y + dy)
                    if self.rules == 2:
                        b.bx, b.by = best        # it digs a new burrow
            if best:
                self.move(b, *best)
        if b.food >= 30:
            for dx, dy in DIRS:
                self.looks += 1
                if self.free(b.x + dx, b.y + dy):
                    self.put("c", b.x + dx, b.y + dy, 10)
                    b.food -= 12
                    break

    def bird(self, b):
        r, steps, cap, birth = (6, 2, 40, 30) if b.k == "T" else (5, 2, 40, 99)
        prey = self.nearest(b.x, b.y, r, lambda o: o.k == "c" and not o.hid and self.depth(o.x, o.y) <= 1) if b.food < 24 else None
        if prey:
            x, y = b.x, b.y
            for _ in range(steps):
                x, y = x + sign(prey.x - x), y + sign(prey.y - y)
            self.move(b, x, y)
            if (x, y) == (prey.x, prey.y):
                self.kill(prey)
                b.food = min(cap, b.food + 8)
        elif b.k == "T" and b.food < 24 and self.beds.get((b.x, b.y), 0) > 0 and self.depth(b.x, b.y) == 0:
            self.beds[(b.x, b.y)] -= 1
            b.food = min(cap, b.food + 4)
        else:
            dx, dy = DIRS[self.die(b.id, 8)]
            self.move(b, min(max(b.x + 2 * dx, 0), self.m.w - 1), min(max(b.y + 2 * dy, 0), self.m.h - 1))
        if b.food >= birth and self.turn % 288 == 0 and self.die(b.id, 4) == 0:
            self.put(b.k, b.x, b.y, 15)
            b.food -= 15

    def fish(self, b):
        here = self.depth(b.x, b.y)
        if here <= 2:
            b.food -= here == 0
            best, bd = None, here
            for dx, dy in DIRS:
                x, y = b.x + dx, b.y + dy
                self.looks += 1
                if 0 <= x < self.m.w and 0 <= y < self.m.h and self.m.t[y][x] in '.,":' and self.depth(x, y) > bd:
                    best, bd = (x, y), self.depth(x, y)
            if best:
                self.move(b, *best)
            if best or here == 0:
                return
        prey = self.nearest(b.x, b.y, 4, lambda o: o.k == "c" and not o.hid and self.depth(o.x, o.y) >= 1) if b.food < 20 else None
        if prey:
            x, y = b.x + sign(prey.x - b.x), b.y + sign(prey.y - b.y)
        else:
            q = self.die(b.id, 9)
            x, y = (b.x + DIRS[q][0], b.y + DIRS[q][1]) if q < 8 else (b.x, b.y)
        if 0 <= x < self.m.w and 0 <= y < self.m.h and self.m.t[y][x] in '.,":' and self.depth(x, y) >= 1:
            self.move(b, x, y)
            if prey and (x, y) == (prey.x, prey.y):
                self.kill(prey)
                b.food = min(50, b.food + 8)
        if b.food >= 22 and self.turn % 288 == 0:
            self.put("p", b.x, b.y, 10)
            b.food -= 12

    def arrive(self, k):
        """a newcomer: the square is found with the seed and its id, try after try"""
        tries = 0
        while True:
            r = mix((self.seed * 31 + self.next * 1009 + tries) & M64)
            x, y = r % self.m.w, (r >> 32) % self.m.h
            tries += 1
            if k == "c" and self.free(x, y) or k == "T" or k == "p" and self.m.t[y][x] in '.,":' and self.m.z[y][x] <= 1:
                self.put(k, x, y, {"c": 12, "T": 25, "p": 15}[k])
                return

    def season(self):
        """rules 2: kuaka are here from the spring (day 60 of the year to day 209)"""
        return 60 <= self.turn // 288 % 365 < 210

    def tick(self):
        self.turn += 1
        self.level_now = self.level()
        n0 = self.looks
        if self.rules == 2 and self.turn % 288 == 0:
            day = self.turn // 288 % 365
            if day == 60 and self.m.animals:
                for q in range(len(self.beds) // 10):
                    self.put("K", self.die(900000000 + q, self.m.w), 0, 30)
            if day == 210:
                for i in [i for i, b in self.b.items() if b.k == "K"]:
                    self.kill(self.b[i])
        if self.turn % 288 == 0:
            old = dict(self.beds)
            for (x, y), v in old.items():
                if v < 5 and (v or any(old.get((x + dx, y + dy), 0) for dx, dy in DIRS)):
                    self.beds[(x, y)] = v + 1
        if self.turn % 96 == 0:
            for k, low, q in (("c", 40, 10), ("T", 4, 1), ("p", 6, 1)):
                if k in self.m.animals and sum(b.k == k for b in self.b.values()) < low:
                    for _ in range(q):
                        self.arrive(k)
        ids = sorted(self.b) if BUG != "order" else sorted(self.b, key=lambda i: (self.b[i].k, i))
        for i in ids:
            b = self.b.get(i)
            if b is None:
                continue
            {"c": self.crab, "T": self.bird, "K": self.bird, "p": self.fish}[b.k](b)
            if i in self.b:
                every = {"c": 5, "T": 8, "p": 8, "K": 6}[b.k]
                if (self.turn + i) % every == 0:
                    b.food -= 1
                if b.food <= 0:
                    self.kill(b)
        self.maxlooks = max(self.maxlooks, self.looks - n0)

    level_now = 1

    # --- the player ---
    def key(self, k):
        """one key; False when no turn passes"""
        if self.over:
            return False
        acted = False
        if k in KEYS:
            dx, dy = DIRS[KEYS[k]]
            x, y = self.px + dx, self.py + dy
            if 0 <= x < self.m.w and 0 <= y < self.m.h and self.m.t[y][x] in WALK and self.depth(x, y) < 3:
                self.px, self.py = x, y
                acted = True
        elif k == ".":
            acted = True
        elif k == "d":
            p = (self.px, self.py)
            if self.beds.get(p, 0) > 0 and self.depth(*p) == 0 and self.basket < 50 and not (self.daily and self.today >= 50) and not self.rahui(*p):
                self.beds[p] -= 1
                self.basket += 1
                self.today += 1
                acted = True
        elif k == "s" and self.moon:
            c = [b for x in range(self.px - 1, self.px + 2) for y in range(self.py - 1, self.py + 2) for b in [self.b[i] for i in self.grid.get((x, y), ())] if b.k == "p"]
            c = min(c, key=lambda b: b.id, default=None)
            good = self.night() in (10, 23, 24, 25)
            if c and (good or self.die(0, 100) < 50):
                self.kill(c)
                self.fishes = self.fishes + 1
            acted = True
        elif k == "e" and self.rules == 1 and self.eat:
            if self.basket:
                self.basket -= 1
                self.hunger = max(0, self.hunger - 40)
                acted = True
        if not acted:
            return False
        if self.m.t[self.py][self.px] == "H":
            self.home += self.basket
            self.basket = 0
        if self.m.t[self.py][self.px] == "H":
            for t in list(self.tasks):
                if self.turn <= t[1] and self.home >= t[2] and self.fishes >= t[3]:
                    self.tasks.remove(t)
                    self.home -= t[2]
                    self.fishes -= t[3]
                    self.news.append(f"task {t[0]} done at turn {self.turn}")
        self.tick()
        if self.turn % 288 == 0:
            self.today = 0
        if self.depth(self.px, self.py) >= 3:
            self.over = "swept"
        wet = self.depth(self.px, self.py) > 0
        self.cold = 0 if self.m.t[self.py][self.px] == "H" else self.cold + 1 if wet else max(0, self.cold - 1)
        if not self.over and self.cold >= 60:
            self.over = "cold"
        self.hunger += 1
        if self.eat and self.rules == 1 and not self.over and self.hunger >= 400:
            self.over = "hungry"
        return True

    eat = True          # the hunger of s3, gone in s7
    daily = False       # s7: the fifty are per day
    fishes = 0

    def rahui(self, x, y):
        return any(a <= x <= c and b <= y <= d and f <= self.night() <= g for a, b, c, d, f, g in self.closed)

    # --- what it looks like ---
    def screen(self):
        m = self.m
        ox = min(max(self.px - 40, 0), max(0, m.w - 80))
        oy = min(max(self.py - 10, 0), max(0, m.h - 20))
        rows = []
        for y in range(oy, oy + 20):
            r = ""
            for x in range(ox, ox + 80):
                r += self.glyph(x, y) if x < m.w and y < m.h else " "
            rows.append(r.rstrip())
        st = f"turn {self.turn} | tide {self.level()} {'rising' if self.rising() else 'falling'} | depth {self.depth(self.px, self.py)} | cold {self.cold} | basket {self.basket} | home {self.home}"
        if self.over:
            st += f" | over: {self.over}"
        return "\n".join(rows + [st]) + "\n"

    def glyph(self, x, y):
        if (x, y) == (self.px, self.py):
            return "@"
        ks = {self.b[i].k: self.b[i] for i in sorted(self.grid.get((x, y), ()), reverse=True)}
        for k in "TKp":
            if k in ks:
                return k
        if "c" in ks and not ks["c"].hid:
            return "c"
        d = self.depth(x, y)
        if d:
            return "~" if d < 3 else "≈"
        t = self.m.t[y][x]
        return "." if t == ":" and self.beds[(x, y)] == 0 else t

    def weeds(self):
        return sum(self.weed_at(x, y) for y in range(self.m.h) for x in range(self.m.w))

    def census(self):
        out = [f"turn {self.turn}"]
        for k in "cTpK":
            L = [b for b in self.b.values() if b.k == k]
            if k == "K" and not L:
                continue
            out.append(f"{NAMES[k]} {len(L)} food {sum(b.food for b in L)}" + (f" hidden {sum(b.hid for b in L)}" if k == "c" else ""))
        out.append(f"weed {self.weeds()}")
        out.append(f"tuangi {sum(self.beds.values())}")
        return "\n".join(out) + "\n"

    def body(self):
        L = [f"turn {self.turn}", f"player {self.px} {self.py} cold {self.cold} basket {self.basket} home {self.home}" + ("" if self.here else " away")]
        if self.rules == 1 and self.eat:
            L.append(f"hunger {self.hunger}")
        if self.moon:
            L.append(f"pātiki-caught {self.fishes}")
        if self.daily:
            L.append(f"today {self.today}")
        if self.over:
            L.append(f"over {self.over}")
        L += [f"bed {x} {y} {v}" for (y, x), v in sorted(((p[1], p[0]), v) for p, v in self.beds.items()) if v != 5]
        for y in range(self.m.h):
            for x in range(self.m.w):
                if (x, y) in self.weed:
                    w = self.weed_at(x, y)
                    L.append(f"weed {x} {y} {w}")
        for i in sorted(self.b):
            b = self.b[i]
            L.append(f"{NAMES[b.k]} {b.id} {b.x} {b.y} food {b.food}" + (" hidden" if b.hid else "") + (f" burrow {b.bx} {b.by}" if self.rules == 2 and b.k == "c" else ""))
        L.append(f"next {self.next}")
        return L

    def save(self, mapname):
        L = [f"saltmarsh {self.rules}", f"map {mapname}", f"seed {self.seed}"] + self.body()
        return "\n".join(L + [f"end {len(L)}"]) + "\n"


def sign(v):
    return (v > 0) - (v < 0)


class BadSave(Exception):
    pass


def load(text, getmap, rules=None):
    L = text.split("\n")
    if len(L) < 3 or L[-1] != "" or not L[-2].startswith("end ") or int(L[-2][4:]) != len(L) - 2:
        raise BadSave("the save is cut short")
    v = int(L[0].split()[1])
    if v not in (1, 2):
        raise BadSave(f"save version {v}")
    w = World(getmap(L[1][4:]), int(L[2][5:]), rules or v, False)
    inv = {n: k for k, n in NAMES.items()}
    for x in L[3:-2]:
        f = x.split()
        if f[0] == "turn":
            w.turn = int(f[1])
            w.level_now = w.level()
        elif f[0] == "player":
            w.px, w.py, w.cold, w.basket, w.home = int(f[1]), int(f[2]), int(f[4]), int(f[6]), int(f[8])
            w.here = f[-1] != "away"
        elif f[0] == "hunger":
            w.hunger = int(f[1])
        elif f[0] == "pātiki-caught":
            w.fishes = int(f[1])
        elif f[0] == "today":
            w.today = int(f[1])
        elif f[0] == "over":
            w.over = f[1]
        elif f[0] == "bed":
            w.beds[(int(f[1]), int(f[2]))] = int(f[3])
        elif f[0] == "weed":
            w.weed[(int(f[1]), int(f[2]))] = (int(f[3]), w.turn)
        elif f[0] == "next":
            w.next = int(f[1])
        elif f[0] in inv:
            bx, by = (int(f[f.index("burrow") + 1]), int(f[f.index("burrow") + 2])) if "burrow" in f else (-1, -1)
            w.put(inv[f[0]], int(f[2]), int(f[3]), int(f[5]), int(f[1]), int("hidden" in f), bx, by)
        else:
            raise BadSave(f"cannot read: {x}")
    return w


# ---- maps ----
def noise(seed, x, y, cell):
    """value noise 0..255, integers"""
    gx, gy = x // cell, y // cell
    fx, fy = (x % cell) * 256 // cell, (y % cell) * 256 // cell
    v = [[mix((seed + (gx + i) * 7919 + (gy + j) * 104729) & M64) % 256 for i in (0, 1)] for j in (0, 1)]
    a = v[0][0] * (256 - fx) + v[0][1] * fx
    b = v[1][0] * (256 - fx) + v[1][1] * fx
    return (a * (256 - fy) + b * fy) >> 16


def make_map(name, w, h, seed, channel=True):
    T = [["."] * w for _ in range(h)]
    Z = [[0] * w for _ in range(h)]
    cx = w // 3
    for y in range(h):
        c = cx + noise(seed + 5, 0, y, 7) // 12 - 10
        for x in range(w):
            z = 1 + (h - 1 - y) * 6 // h + noise(seed, x, y, 9) * 4 // 256 - 1
            if channel and abs(x - c) <= 1 + noise(seed + 9, 3, y, 6) // 100:
                z = 0
            z = min(9, max(0, z))
            n = noise(seed + 77, x, y, 6)
            t = "." if n < 110 else "," if n < 170 else '"' if z >= 4 and n < 220 else "."
            if z <= 4 and z >= 1 and noise(seed + 31, x, y, 5) > 168:
                t = ":"
            if z >= 6 and noise(seed + 44, x, y, 4) > 190:
                t = "#"
            T[y][x], Z[y][x] = t, z
    hx = 2 * w // 3
    for x in range(hx - 4, hx + 5):
        T[0][x], Z[0][x] = "=", 9
    T[0][hx] = "H"
    for y in range(1, 4):
        T[y][hx], Z[y][hx] = "=", 9
    T[4][hx], Z[4][hx] = "@", 8
    return f"marsh: {name}\nsize {w} {h}\n" + "\n".join("".join(r) for r in T) + "\nheights\n" + "\n".join("".join(map(str, r)) for r in Z) + "\n"


def populate(w, n):
    """n = {kind: count}"""
    for k in "cTp":
        for _ in range(n.get(k, 0)):
            w.arrive(k)
