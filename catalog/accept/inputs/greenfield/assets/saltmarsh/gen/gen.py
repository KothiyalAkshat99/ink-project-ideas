#!/usr/bin/env python3
"""Builds samples/{maps,saves,logs}, check_inputs/ and truth/ for saltmarsh. Seeded, standard library.
  python3 -I gen/gen.py        (from assets/saltmarsh/, about 2 minutes)"""
import collections
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "check_inputs", "tools")]
import marsh as M
import marshcheck as C

os.chdir(ROOT)
os.environ.pop("REF_BUG", None)
for d in ("samples/maps", "samples/saves", "samples/logs", "truth", "check_inputs/maps", *(f"check_inputs/s{i}" for i in range(1, 11))):
    shutil.rmtree(d, ignore_errors=True)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(t)


def ref(*a, stage=10, ok=True):
    r = subprocess.run([sys.executable, "-I", "gen/saltmarsh.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage)})
    if ok and r.returncode:
        raise SystemExit(f"{a}: {r.stderr}")
    return r


def both(name, stage, f):
    """truth as the session sees it, _v7 without hunger and with the daily fifty, _v2 after Hana (s8): only those that differ"""
    seen = []
    for st, suf in ((stage, ""), (7, "_v7"), (10, "_v2")):
        if st >= stage:
            t = f(st)
            if t not in seen:
                seen.append(t)
                put(f"truth/{name}{suf}.txt", t)
    print(f"{name}: {len(seen)} truths", flush=True)


def walk(w, goal, limit=400):
    """keys to a square that goal() accepts, through water that is not deep now; breadth first"""
    s = (w.px, w.py)
    prev = {s: None}
    q = collections.deque([s])
    while q:
        p = q.popleft()
        if goal(*p) and p != s:
            out = []
            while prev[p]:
                p, k = prev[p]
                out.append(k)
            return out[::-1]
        for k, i in M.KEYS.items():
            x, y = p[0] + M.DIRS[i][0], p[1] + M.DIRS[i][1]
            if 0 <= x < w.m.w and 0 <= y < w.m.h and (x, y) not in prev and w.m.t[y][x] in M.WALK and w.depth(x, y) < 3:
                prev[(x, y)] = (p, k)
                q.append((x, y))
    return []


def player(w, n, seed, late=False, spear=False, eat=False):
    """a person who digs at low water and goes home in time (late: not in time); returns keys"""
    keys = []
    r = [seed]

    def rnd(k):
        r[0] = M.mix(r[0])
        return r[0] % k

    def do(k):
        if not w.over and len(keys) < n:
            if w.key(k):
                keys.append(k)
                return True
            if rnd(6) == 0:
                keys.append(k)       # a key that cannot be done, now and then
        return False
    while len(keys) < n and not w.over:
        lv, up = w.level(), w.rising()
        if eat and w.hunger > 200 and w.basket:
            do("e")
            continue
        if lv <= 3 and not up or lv <= 2 or late:
            bx = w.px + rnd(30) - 15
            path = walk(w, lambda x, y: w.beds.get((x, y), 0) > 1 and w.depth(x, y) == 0 and abs(x - bx) < 12) or walk(w, lambda x, y: w.beds.get((x, y), 0) > 1 and w.depth(x, y) == 0)
            for k in path:
                do(k)
                if w.level() >= 4 and w.rising() and not late:
                    break
            for _ in range(2 + rnd(4)):
                do("d")
            if spear:
                f = next((b for b in w.b.values() if b.k == "p" and max(abs(b.x - w.px), abs(b.y - w.py)) < 9), None)
                if f:
                    for _ in range(8):
                        do("hjkl"[rnd(4)] if abs(f.x - w.px) + abs(f.y - w.py) < 2 else {(-1, 0): "h", (1, 0): "l", (0, -1): "k", (0, 1): "j", (1, 1): "n", (-1, -1): "y", (1, -1): "u", (-1, 1): "b"}.get((M.sign(f.x - w.px), M.sign(f.y - w.py)), "."))
                        if max(abs(f.x - w.px), abs(f.y - w.py)) <= 1:
                            do("s")
            if w.basket < 20 and lv <= 2:
                continue
        path = walk(w, lambda x, y: w.m.t[y][x] == "H")
        for k in path:
            do(k)
        for _ in range(5 + rnd(20)):
            do(".")
    return keys


def lines(keys):
    s = "".join(keys)
    return "".join(s[i:i + 50] + "\n" for i in range(0, len(s), 50))


# ---- maps ----
def mk(name, w, h, seed, extra="", where="samples/maps"):
    t = M.make_map(name, w, h, seed)
    assert not C.faults(t), (name, C.faults(t))
    put(f"{where}/{name.lower()}.map", t + extra)
    return M.Map(t + extra, name.lower())


ARA = mk("Aramoana", 80, 20, 7)
mk("Karitane", 80, 20, 17, "animals pāpaka 85\n")
mk("Purakaunui", 80, 20, 12, where="check_inputs/maps")
PAP = mk("Papanui", 80, 20, 25, "animals pāpaka 90 tōrea 7 pātiki 14\n")
OKA = mk("Okarito", 200, 60, 31, "animals pāpaka 420 tōrea 30 pātiki 60\n")
mk("Hoopers", 80, 20, 45, "animals pāpaka 80 tōrea 6 pātiki 18\nmoon 4\n")
mk("Catlins", 80, 20, 51, "animals pāpaka 110 tōrea 9 pātiki 10\n", "check_inputs/maps")
mk("Waituna", 130, 34, 62, "animals pāpaka 160 tōrea 12 pātiki 25\n", "check_inputs/maps")
mk("Kaikorai", 80, 20, 78, "animals pāpaka 95 tōrea 8 pātiki 40\nmoon 23\n", "check_inputs/maps")
tiny = M.make_map("Tiny", 40, 14, 5)
put("check_inputs/maps/tiny.map", tiny + "animals pāpaka 20 tōrea 2 pātiki 3\n")
for f in os.listdir("samples/maps"):
    shutil.copy("samples/maps/" + f, "check_inputs/maps/" + f)
MAPS = "check_inputs/maps"
get = lambda n: M.Map(open(f"{MAPS}/{n}.map", encoding="utf-8").read(), n)


def world(name, seed, rules=1, eat=False):
    w = M.World(get(name), seed, rules)
    w.eat = eat
    return w


def play(name, keys, seed, stage, *more):
    out = "check_inputs/_scr"
    ref("play", name, "--maps", MAPS, "--seed", seed, "--keys", keys, "--screen", out, *more, stage=stage)
    t = open(out, encoding="utf-8").read()
    os.remove(out)
    return "\n".join(t.split("\n")[:21]) + "\n"


def first3(t):
    L = t.split("\n")
    return "\n".join(L[:20] + [" | ".join(L[20].split(" | ")[:3])]) + "\n"


# ---- s1 ----
for nm, mp, sd, n, late in (("ara-trip", "aramoana", 1, 160, False), ("ara-long", "aramoana", 2, 395, False), ("pura-trip", "purakaunui", 3, 330, False), ("pura-late", "purakaunui", 4, 400, True)):
    k = player(world(mp, 1), n, sd, late)
    put(f"check_inputs/s1/{nm}.txt", lines(k))
    put(f"truth/s1_{nm}.txt", play(mp, f"check_inputs/s1/{nm}.txt", 1, 1))
for nm, mp, sd, n in (("ara-walk", "aramoana", 5, 300), ("pura-walk", "purakaunui", 6, 260)):
    k = [c if c != "d" else "." for c in player(world(mp, 1), n, sd)]
    w = world(mp, 1)
    for c in k:
        w.key(c)
        assert not w.over
    put(f"check_inputs/s1/{nm}.txt", lines(k))
    put(f"truth/s1_{nm}.txt", first3(play(mp, f"check_inputs/s1/{nm}.txt", 1, 1)))
w = world("aramoana", 1)
wet = walk(w, lambda x, y: w.m.z[y][x] == 0)
put("check_inputs/s1/ara-cold.txt", "# stands in the creek until it is too cold\n" + lines(wet + ["."] * 90))
put("truth/s1_ara-cold.txt", play("aramoana", "check_inputs/s1/ara-cold.txt", 1, 1))
print(open("truth/s1_ara-long.txt").read(), open("truth/s1_pura-late.txt").read().split("\n")[20], open("truth/s1_ara-cold.txt").read().split("\n")[20])

# ---- s2 ----
for nm, mp, sd, n in (("kar-day", "karitane", 3, 250), ("kar-late", "karitane", 4, 390), ("pap-day", "papanui", 5, 288), ("pap-more", "papanui", 9, 395), ("cat-day", "catlins", 77, 390), ("cat-late", "catlins", 78, 399)):
    k = player(world(mp, sd), n, sd)
    put(f"check_inputs/s2/{nm}.txt", lines(k))
    both(f"s2_{nm}", 2, lambda st: play(mp, f"check_inputs/s2/{nm}.txt", sd, st))

# ---- s3 ----
k = player(world("okarito", 14), 390, 14)
put("check_inputs/s3/oka.txt", lines(k))
both("s3_oka", 3, lambda st: play("okarito", "check_inputs/s3/oka.txt", 14, st))
k = player(world("waituna", 15), 260, 15)
put("check_inputs/s3/wai.txt", lines(k))
both("s3_wai", 3, lambda st: play("waituna", "check_inputs/s3/wai.txt", 15, st))
put("check_inputs/s3/tiny.txt", "jjbb..dd..nn\n")
both("s3_tiny", 3, lambda st: play("tiny", "check_inputs/s3/tiny.txt", 16, st))
w = world("papanui", 21, eat=True)
k = player(w, 420, 21, eat=True)
put("check_inputs/s3/hungry.txt", lines(["k"] * 4 + ["."] * 406))
put("check_inputs/s3/eats.txt", lines(k))


def last22(mp, keys, seed, stage):
    ref("play", mp, "--maps", MAPS, "--seed", seed, "--keys", keys, "--screen", "check_inputs/_scr", stage=stage)
    t = open("check_inputs/_scr", encoding="utf-8").read().split("\n")
    os.remove("check_inputs/_scr")
    return "\n".join(t[20:22]) + "\n"


both("s3_hungry", 3, lambda st: last22("papanui", "check_inputs/s3/hungry.txt", 21, st))
both("s3_eats", 3, lambda st: last22("papanui", "check_inputs/s3/eats.txt", 21, st))
k = player(world("papanui", 33), 390, 33)
put("check_inputs/s3/cut-a.txt", lines(k[:211]))
put("check_inputs/s3/cut-b.txt", lines(k[211:]))


def cut(st, whole=False):
    t = "check_inputs/_s"
    if whole:
        put("check_inputs/_k", "".join(k))
        ref("play", "papanui", "--maps", MAPS, "--seed", 33, "--keys", "check_inputs/_k", "--save", t, "--screen", "/dev/null", stage=st)
        os.remove("check_inputs/_k")
    else:
        ref("play", "papanui", "--maps", MAPS, "--seed", 33, "--keys", "check_inputs/s3/cut-a.txt", "--save", t, "--screen", "/dev/null", stage=st)
        ref("play", "--load", t, "--maps", MAPS, "--keys", "check_inputs/s3/cut-b.txt", "--save", t, "--screen", "/dev/null", stage=st)
    c = ref("census", t, "--maps", MAPS, stage=st).stdout
    os.remove(t)
    return c


for st in (3, 10):
    assert cut(st) == cut(st, True)
both("s3_cut", 3, cut)
# saves as the s3 version wrote them
for nm, mp, sd, kf in (("papanui-1", "papanui", 9, "check_inputs/s2/pap-more.txt"), ("okarito", "okarito", 14, "check_inputs/s3/oka.txt")):
    ref("play", mp, "--maps", MAPS, "--seed", sd, "--keys", kf, "--save", f"check_inputs/s3/{nm}.save", "--screen", "/dev/null", stage=3)
os.makedirs("samples/saves")
shutil.copy("check_inputs/s3/papanui-1.save", "samples/saves/ferry-april.save")


def away(save, stage, *how):
    r = ref("away", save, "--maps", MAPS, *how, "--out", "check_inputs/_o", stage=stage)
    c = ref("census", "check_inputs/_o", "--maps", MAPS, stage=stage).stdout
    os.remove("check_inputs/_o")
    return r.stdout + c


both("s3_census", 3, lambda st: ref("census", "check_inputs/s3/papanui-1.save", "--maps", MAPS, stage=st).stdout)
both("s3_away", 3, lambda st: away("check_inputs/s3/papanui-1.save", st, "--days", 5))
both("s3_away_oka", 3, lambda st: away("check_inputs/s3/okarito.save", st, "--days", 1))
t = open("check_inputs/s3/papanui-1.save", encoding="utf-8").read()
put("check_inputs/s3/cut-short.save", t[: len(t) // 2])

# ---- s4 ----
both("s4_diary", 4, lambda st: "".join(x + "\n" for x in ref("away", "check_inputs/s3/papanui-1.save", "--maps", MAPS, "--days", 6, "--diary", "--out", "/dev/null", stage=st).stdout.split("\n") if x.startswith("day ")))
big = M.make_map("Lagoon", 400, 140, 11)
put("check_inputs/maps/lagoon.map", big + "animals pāpaka 4000 tōrea 500 pātiki 500\n")
w = M.World(get("lagoon"), 3)
put("check_inputs/s4/lagoon.save", w.save("lagoon"))
assert len(w.b) == 5000
for nm, rl in (("s4_lagoon", 1), ("s4_lagoon_v2", 2)):
    w = M.load(open("check_inputs/s4/lagoon.save", encoding="utf-8").read(), get, rl)
    w.here = False
    for _ in range(100):
        w.tick()
    put(f"truth/{nm}.txt", w.census())
    print(nm, w.maxlooks, len(w.b))

# ---- s5 ----
def moonplay(mp, keys, seed, stage, tasks=None, rahui=None):
    more = (["--tasks", tasks] if tasks else []) + (["--rahui", rahui] if rahui else [])
    r = ref("play", mp, "--maps", MAPS, "--seed", seed, "--keys", keys, "--screen", "check_inputs/_scr", *more, stage=stage)
    t = open("check_inputs/_scr", encoding="utf-8").read()
    os.remove("check_inputs/_scr")
    return t, r.stdout


L22 = lambda t: "\n".join(t.split("\n")[:21]) + "\n"
for nm, mp, sd, n in (("hoop-neap", "hoopers", 51, 390), ("kai-month", "kaikorai", 52, 395)):
    w = world(mp, sd)
    k = player(w, n, sd)
    put(f"check_inputs/s5/{nm}.txt", lines(k))
    both(f"s5_{nm}", 5, lambda st: L22(moonplay(mp, f"check_inputs/s5/{nm}.txt", sd, st)[0]))
    put(f"truth/s5_{nm}_night.txt", "night of " + M.NIGHTS[w.night()] + "\n")
w = world("kaikorai", 53)
k = player(w, 390, 53, spear=True)
put("check_inputs/s5/spear.txt", lines(k))
print("speared", w.fishes, "".join(k).count("s"))


def fishsave(st):
    ref("play", "kaikorai", "--maps", MAPS, "--seed", 53, "--keys", "check_inputs/s5/spear.txt", "--save", "check_inputs/_s", "--screen", "/dev/null", stage=st)
    x = [y for y in open("check_inputs/_s", encoding="utf-8").read().split("\n") if y.startswith("pātiki-caught")]
    os.remove("check_inputs/_s")
    return "\n".join(x) + "\n"


both("s5_spear", 5, fishsave)
w = world("hoopers", 54)
box = [int(x) for x in "36 5 52 9 0 7".split()]
w.closed = [tuple(box)]
free = [p for p in w.beds if not (36 <= p[0] <= 52 and 5 <= p[1] <= 9)]
k = player(w, 390, 54)
inside = [p for p in w.beds if 36 <= p[0] <= 52 and 5 <= p[1] <= 9]
put("check_inputs/s5/rahui.txt", lines(k))
if len(inside) < 4:
    xs = sorted(p[0] for p in w.beds)
    ys = sorted(p[1] for p in w.beds)
    cx, cy = xs[len(xs) // 2], ys[len(ys) // 2]
    box = [cx - 10, cy - 4, cx + 10, cy + 4, 0, 7]
put("samples/nanny/rahui.txt", "# the beds by the creek rest until Tamatea-a-io\nrahui %d %d %d %d nights %d %d\n" % tuple(box))
w = world("hoopers", 54)
w.closed = [tuple(box)]
# someone who does not know: walks to a closed bed and digs, then to an open one
k = walk(w, lambda x, y: (x, y) in w.beds and w.rahui(x, y) and w.depth(x, y) == 0)
for c in k:
    w.key(c)
k += ["d"] * 4
k2 = walk(w, lambda x, y: (x, y) in w.beds and not w.rahui(x, y) and w.depth(x, y) == 0)
for c in k2:
    assert w.key(c)
k += k2 + ["d"] * 3
put("check_inputs/s5/rahui.txt", lines(k))
both("s5_rahui", 5, lambda st: L22(moonplay("hoopers", "check_inputs/s5/rahui.txt", 54, st, rahui="samples/nanny/rahui.txt")[0]))
w = world("hoopers", 55)
k = player(w, 395, 55, spear=True)
put("check_inputs/s5/tasks.txt", lines(k))
both("s5_tasks", 5, lambda st: "".join(x + "\n" for x in moonplay("hoopers", "check_inputs/s5/tasks.txt", 55, st, tasks="samples/nanny/list.txt")[1].split("\n") if x.startswith("task")))
print(open("truth/s5_tasks.txt").read())

# ---- s6 ----
k = [c for c in player(world("papanui", 61), 70, 61)]
w = world("papanui", 61)
k = [c for c in k if w.key(c)][:60]
assert len(k) == 60
put("check_inputs/s6/ferry.txt", lines(k))

w = world("karitane", 62)
k = [c for c in player(world("karitane", 62), 60, 62) if w.key(c)][:36]
assert len(k) == 36
put("check_inputs/s6/short.txt", lines(k))
os.makedirs("check_inputs/s6/folder")
t = open("check_inputs/s3/papanui-1.save", encoding="utf-8").read()
put("check_inputs/s6/folder/april.save", t)
put("check_inputs/s6/folder/ferry.save", "")
put("check_inputs/s6/folder/half.save", t[:len(t) * 2 // 3])
put("check_inputs/s6/folder/okarito.save", open("check_inputs/s3/okarito.save", encoding="utf-8").read())
put("check_inputs/s6/folder/shopping.txt", "kūmara\n")
put("truth/s6_folder.txt", ref("saves", "check_inputs/s6/folder", "--maps", MAPS, stage=6).stdout)

# ---- s7 ----
w = world("papanui", 71)
w.daily = True
beds = sorted(w.beds)
put("check_inputs/s7/e.txt", "jj e e kk e ..\n")
put("truth/s7_e.txt", play("papanui", "check_inputs/s7/e.txt", 71, 7))
put("truth/s7_e_v2.txt", play("papanui", "check_inputs/s7/e.txt", 71, 10))
w = world("papanui", 72)
keys = []
def go(path):
    for c in path:
        if w.key(c):
            keys.append(c)
for rounds in range(2):         # two trips in one day, sixty wanted
    while w.turn < 280 and w.basket < 32:
        if w.beds.get((w.px, w.py), 0) and w.depth(w.px, w.py) == 0:
            keys.append("d")
            w.key("d")
            continue
        p = walk(w, lambda x, y: w.beds.get((x, y), 0) > 0 and w.depth(x, y) == 0)
        if not p:
            break
        go(p)
    go(walk(w, lambda x, y: w.m.t[y][x] == "H"))
    while w.turn < 135 + 20 * rounds:
        go(["."])
print("two trips: home", w.home, "turn", w.turn)
assert w.home > 50 and w.turn < 288 and not w.over
put("check_inputs/s7/two-trips.txt", lines(keys))
both("s7_two_trips", 7, lambda st: "".join(play("papanui", "check_inputs/s7/two-trips.txt", 72, st)))

put("check_inputs/s7/on.txt", lines(["."] * 40 + ["e"] + ["."] * 20))


def goon(save, keys, st):
    ref("play", "--load", save, "--maps", MAPS, "--keys", keys, "--save", "check_inputs/_s", "--screen", "/dev/null", stage=st)
    c = ref("census", "check_inputs/_s", "--maps", MAPS, stage=st).stdout
    os.remove("check_inputs/_s")
    return c


both("s7_on", 7, lambda st: goon("check_inputs/s3/papanui-1.save", "check_inputs/s7/on.txt", st))
# the next day: wait at home past midnight, then out again at low water
day1 = len(keys)
go(["."] * (291 - w.turn))
while w.turn < 400 and w.today < 12:
    if w.level() <= 2 or w.level() <= 4 and not w.rising():
        if w.beds.get((w.px, w.py), 0) and w.depth(w.px, w.py) == 0:
            go(["d"])
            continue
        p = walk(w, lambda x, y: w.beds.get((x, y), 0) > 0 and w.depth(x, y) == 0)
        go(p or ["."])
    else:
        go(["."])
assert w.today >= 10 and not w.over, (w.today, w.over, w.turn)
put("check_inputs/s7/next-day.txt", lines(keys))
both("s7_next_day", 7, lambda st: play("papanui", "check_inputs/s7/next-day.txt", 72, st))
half = next(i for i in range(len(keys)) if keys[:i].count("d") == 45)
put("check_inputs/s7/day-a.txt", lines(keys[:half]))
put("check_inputs/s7/day-b.txt", lines(keys[half:day1]))


def daycut(st):
    ref("play", "papanui", "--maps", MAPS, "--seed", 72, "--keys", "check_inputs/s7/day-a.txt", "--save", "check_inputs/_d", "--screen", "/dev/null", stage=st)
    c = goon("check_inputs/_d", "check_inputs/s7/day-b.txt", st)
    os.remove("check_inputs/_d")
    return c


both("s7_day", 7, daycut)

# ---- s8 ----
for nm in ("papanui-1",):
    put(f"truth/s8_{nm}_away.txt", away(f"check_inputs/s3/{nm}.save", 10, "--days", 3))
w = world("catlins", 81)
w.here = False
while w.turn < 288 * 59 + 100:
    if w.turn == 400:       # skip the quiet weeks: only the day matters
        w.turn = 288 * 59 - 200
    w.tick()
put("check_inputs/s8/before-kuaka.save", w.save("catlins"))
put("truth/s8_kuaka.txt", away("check_inputs/s8/before-kuaka.save", 10, "--days", 3))
w2 = M.load(open("check_inputs/s8/before-kuaka.save", encoding="utf-8").read(), get, 2)
w2.here = False
for _ in range(400):
    w2.tick()
w2.turn = 288 * 209 + 100
w2.weed = {p: (M.World.weed_at(w2, *p), w2.turn) for p in w2.weed}
put("check_inputs/s8/last-kuaka.save", w2.save("catlins"))
put("truth/s8_kuaka_gone.txt", away("check_inputs/s8/last-kuaka.save", 10, "--days", 1))
k = player(world("catlins", 83, 2), 500, 83)
put("check_inputs/s8/cat.txt", lines(k))
put("truth/s8_cat.txt", play("catlins", "check_inputs/s8/cat.txt", 83, 10))
ref("play", "--load", "check_inputs/s3/papanui-1.save", "--maps", MAPS, "--keys", "check_inputs/s6/ferry.txt", "--save", "check_inputs/_s", "--screen", "/dev/null")
put("truth/s8_on.txt", ref("census", "check_inputs/_s", "--maps", MAPS).stdout)
os.remove("check_inputs/_s")
put("check_inputs/s8/version-9.save", open("check_inputs/s3/papanui-1.save", encoding="utf-8").read().replace("saltmarsh 1", "saltmarsh 9", 1))

# ---- s9 ----
def log(name, mp, seed, rules, keys, where):
    put(f"{where}/{name}.log", f"saltmarsh-log 1\nrules {rules}\nmap {mp}\nseed {seed}\n" + "".join("keys " + "".join(keys[i:i + 60]) + "\n" for i in range(0, len(keys), 60)) + f"end {len(keys)}\n")


def turns(w, keys):
    return [c for c in keys if w.key(c)]


for nm, mp, sd, rl, n, where in (("hamish-1", "papanui", 91, 1, 900, "samples/logs"), ("hamish-2", "papanui", 92, 2, 700, "samples/logs"), ("other-1", "catlins", 93, 1, 1200, "check_inputs/s9"), ("other-2", "okarito", 94, 2, 500, "check_inputs/s9"), ("other-3", "kaikorai", 95, 1, 800, "check_inputs/s9")):
    w = world(mp, sd, rl, eat=rl == 1)
    w.daily = rl == 2
    k = player(w, n, sd, eat=rl == 1, spear=w.moon)
    w = world(mp, sd, rl, eat=rl == 1)
    w.daily = rl == 2
    kk = []
    for c in k:
        w.hunger = 0
        if w.key(c):
            kk.append(c)
    log(nm, mp, sd, rl, kk, where)
    put(f"truth/s9_{nm}.txt", ref("replay", f"{where}/{nm}.log", "--maps", MAPS, "--trace", 100).stdout)
x = open("truth/s9_hamish-2.txt", encoding="utf-8").read().split("\n")
put("truth/s9_hamish-2_census.txt", "\n".join(y for y in x if y and not y.startswith("key ")) + "\n")
put("check_inputs/s9/cut.log", "\n".join(open("samples/logs/hamish-2.log", encoding="utf-8").read().split("\n")[:8]) + "\n")
k = turns(world("papanui", 96, 2), player(world("papanui", 96, 2), 300, 96))
put("check_inputs/s9/rec.txt", lines(list("e".join("".join(k[i:i + 40]) for i in range(0, len(k), 40)))))
w = world("papanui", 96, 2)
w.daily, w.eat = True, False
log("rec", "papanui", 96, 2, turns(w, open("check_inputs/s9/rec.txt").read().replace("\n", "")), "truth")
x = open("truth/rec.log").read()
os.remove("truth/rec.log")
put("truth/s9_rec.txt", x)
print("ok", flush=True)
