#!/usr/bin/env python3
"""Reference driftcart CLI. REF_STAGE=N: the product after session N. REF_BUG: wrong variants."""
import argparse
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "check_inputs", "tools")]
import cart as C
import trackcheck
from cart import U

STAGE = int(os.environ.get("REF_STAGE", "10"))
BUG = C.BUG
NOW = 2 if STAGE >= 9 else 1            # the physics of today
HOUR = 216000


class Loose(C.World):
    """the first weeks: docs/KART.md with ordinary decimals, as somebody would write it who has not read FIXED.md"""

    def drive(w, k, keys, behind=0):
        t = w.t
        L, R, D = "L" in keys, "R" in keys, "D" in keys
        if k.done:
            keys, L, R, D = "", False, False, False
        sp = k.speed / U
        drift = D and sp >= .1
        if L != R and abs(sp) >= .02:
            q = 560 if drift else 400
            k.a = (k.a + (q if R == (sp > 0) else -q)) % 65536
        c, s = math.cos(k.a * math.pi / 32768), math.sin(k.a * math.pi / 32768)
        vx, vy = k.vx / U, k.vy / U
        f, g = vx * c + vy * s, vy * c - vx * s
        here = t.at(int(k.x) >> 16, int(k.y) >> 16)
        if drift:
            k.charge += L != R
        elif k.charge:
            if k.charge >= 40 and BUG != "nokick":
                k.boost = max(k.boost, 60 if k.charge >= 90 else 25)
            k.charge = 0
        if here == "+":
            k.boost = max(k.boost, 45)
        top = .09 if here == "," else .2
        if k.boost:
            k.boost -= 1
            top += .1
            f += .0061
        if "G" in keys and "B" not in keys:
            f += .002 if f < top else 0
        elif "B" in keys:
            f = max(f - .004, -.05)
        else:
            f -= f / 64
        if f > top:
            f -= (f - top) / 16
        g *= .99 if here == "~" else .85 if here == "," else .96 if drift else .75
        vx, vy = f * c - g * s, f * s + g * c
        k.speed = f * U
        wall = lambda x, y: t.wall(int(x), int(y))
        if wall(k.x + vx * U, k.y):
            vx = -vx / 2
        else:
            k.x += vx * U
        if wall(k.x, k.y + vy * U):
            vy = -vy / 2
        else:
            k.y += vy * U
        k.vx, k.vy = vx * U, vy * U


if STAGE < 3:
    C.World = Loose


def die(t, rc=2):
    print(t, file=sys.stderr)
    sys.exit(rc)


def rd(p):
    try:
        return open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        die(f"cannot open {p}")


def track(p):
    s = rd(p)
    if STAGE >= 10:
        L = trackcheck.problems(s, True)
        if L:
            die(f"{p}: {L[0]}")
    try:
        return C.Track(s)
    except C.Bad as e:
        die(f"{p}: {e}")


def world(t, n, **kw):
    for c in "ABCD"[:n]:
        if c not in t.start:
            die(f"no start {c}")
    return C.World(t, n, **kw)


def keysof(p):
    try:
        return C.read_keys(rd(p))
    except C.Bad as e:
        die(f"{p}: {e}")


def clock(n):
    c = n * 100 // 60
    return f"{c // 6000}:{c // 100 % 60:02}.{c % 100:02}"


def screen(w, me=0):
    """docs/SCREEN.md"""
    t, k = w.t, w.k[me]
    cx, cy = int(k.x) >> 16, int(k.y) >> 16
    g = [[t.at(x, y) if t.at(x, y) not in "ABCD" else "." for x in range(cx - 30, cx + 31)] for y in range(cy - 9, cy + 10)]
    for i, q in enumerate(t.boxes):
        if w.box and w.box[i] and abs(q[0] - cx) <= 30 and abs(q[1] - cy) <= 9:
            g[q[1] - cy + 9][q[0] - cx + 30] = "."
    for x, y, _ in w.peels:
        x, y = (x >> 16) - cx + 30, (y >> 16) - cy + 9
        if 0 <= x < 61 and 0 <= y < 19:
            g[y][x] = "%"
    for i, o in reversed(list(enumerate(w.k))):
        x, y = (int(o.x) >> 16) - cx + 30, (int(o.y) >> 16) - cy + 9
        if 0 <= x < 61 and 0 <= y < 19:
            g[y][x] = ">\\v/<\\^/"[(o.a + 4096 >> 13) & 7] if i == me else str(i + 1) if len(w.k) < 10 else "o"
    L = ["".join(r) for r in g]
    L.append(f"lap {min(k.lap + 1, t.laps)}/{t.laps} | gate {k.next if k.next <= t.checks else '='} | {int(k.speed * 600 // U)} km/h | {clock(k.done or w.tick)} | at {k.x / U:.2f},{k.y / U:.2f}")
    return "\n".join(x.rstrip() for x in L) + "\n"


def ghost_text(t, keys, name, ticks, ph):
    return f"ghost\ntrack {t.name}\nname {name}\n" + (f"physics {ph}\n" if STAGE >= 9 else "") + f"ticks {ticks}\nkeys\n" + C.write_keys(keys)


def read_ghost(p):
    s = rd(p).replace("\r", "")
    if not s.startswith("ghost\n") or "\nkeys\n" not in s:
        die(f"{p}: not a ghost")
    h, k = s.split("\nkeys\n", 1)
    d = dict((x.split(" ", 1) + [""])[:2] for x in h.split("\n")[1:])
    try:
        ph = {"1": 1, "2": 2}[d.get("physics", "1")]
        if not re.fullmatch(r"[0-9]{1,9}", d["ticks"]):
            raise ValueError("ticks what")
        return d["track"], d["name"], int(d["ticks"]), ph if BUG != "oneph" else NOW, C.read_keys(k)
    except (KeyError, ValueError, C.Bad) as e:
        die(f"{p}: {e}")


def alone(t, keys, ph, extra=0):
    """(world, [(gate name, lap, tick)])"""
    w = world(t, 1, ph=[ph], boxes=False)
    G = []
    k = w.k[0]
    for i in range(len(keys) + extra):
        a = k.next, k.lap
        w.step([keys[i] if i < len(keys) else ""])
        if (k.next, k.lap) != a:
            G.append((str(a[0]) if a[0] <= t.checks else "=", a[1] + 1, w.tick))
        if k.done:
            break
    return w, G


def cmd_drive(a):
    t, K = track(a.track), keysof(a.keys)
    w = world(t, 1, ph=[a.physics or NOW], boxes=False)
    first = True
    for x in K[:a.at]:
        w.step([x])
        if a.film and w.tick % a.film == 0:
            print(("" if first else "----\n") + screen(w), end="")
            first = False
        if a.record and w.k[0].done:
            break
    if not a.film:
        print(screen(w), end="")
    if a.record:
        open(a.record, "w").write(C.write_keys([C.norm(x) for x in K[:w.tick]]))


def results(w, names):
    for n, i in enumerate(w.places(), 1):
        k = w.k[i]
        yield f"{n}. {names[i]} " + (f"{clock(k.done)} ({k.done})" if k.done else f"not finished, lap {k.lap + 1} gate {k.next if k.next <= w.t.checks else '='}")


def event(w, e, names):
    return f"{e[0]} {names[e[1]]} {e[2]}"


def cmd_race(a):
    t = track(a.track)
    K = [keysof(p) for p in a.keys.split(",")] if a.keys else []
    bots = []
    if a.bots:
        import tracks as T
        bots = [T.Driver(t, ["easy", "medium", "hard"].index(x), len(K) + i) for i, x in enumerate(a.bots.split(","))]
    n = len(K) + len(bots)
    names = (a.name.split(",") if a.name else []) or []
    names += [f"kart {i + 1}" for i in range(len(names), len(K))]
    if a.bots:
        names += a.bots.split(",")
    if a.catchup and STAGE >= 6:
        die("there is no catch-up any more")
    now = a.physics or NOW
    w = world(t, n, seed=a.seed, catch=bool(a.catchup), ph=[now] * n, boxes=n > 1)
    wait = [int(x) for x in a.wait.split(",")] if a.wait else [0] * n
    said = [[] for _ in range(n)]
    G = [read_ghost(p) for p in a.ghosts.split(",")] if a.ghosts else []
    gw = []
    for g in G:
        if g[0] != t.name:
            die(f"{g[1]} drove on {g[0]}")
        gw.append(C.World(t, 1, ph=[g[3]], boxes=False))
    ev, i = 0, 0
    end = max([len(k) for k in K] + [len(g[4]) for g in G] + [0])
    if bots:
        end = max(end, 12000)
    done = [None] * n
    while i < end and not (all(k.done for k in w.k) and all(q.k[0].done for q in gw)):
        inp = [k[i] if i < len(k) else "" for k in K] + [b.keys(w) for b in bots]
        for j, x in enumerate(inp):
            said[j].append(x)
        inp = ["" if i < wait[j] else x for j, x in enumerate(inp)]
        w.step(inp)
        for q, g in zip(gw, G):
            if not q.k[0].done:
                q.step([g[4][i] if i < len(g[4]) else ""])
        i += 1
        if a.watch and i == a.at:
            print(screen(w, a.watch - 1), end="")
            return
        if a.trace and i % a.trace == 0:
            print(w.state(), end="")
        if a.events:
            for e in w.events[ev:]:
                print(event(w, e, names))
            ev = len(w.events)
    if a.state:
        open(a.state, "w").write(w.state())
    if a.log:
        open(a.log, "w").write(f"race {t.name}\nseed {a.seed}\n" + ("catchup yes\n" if a.catchup else "") + (f"wait {' '.join(map(str, wait))}\n" if a.wait else "") + (f"physics {now}\n" if STAGE >= 9 else "") + "".join(f"result {x}\n" for x in results(w, names)) + "".join(f"keys {nm}\n{C.write_keys([C.norm(x) for x in k])}" for nm, k in zip(names, said)))
    if gw:
        L = [(k.done or 1 << 30, 0, nm, k) for k, nm in ((w.k[j], names[j]) for j in w.places())] + [(q.k[0].done or 1 << 30, 1, g[1] + " (ghost)", q.k[0]) for q, g in zip(gw, G)]
        for m, (d, _, nm, k) in enumerate(sorted(L, key=lambda x: x[:2]), 1):
            print(f"{m}. {nm} " + (f"{clock(k.done)} ({k.done})" if k.done else f"not finished, lap {k.lap + 1} gate {k.next if k.next <= t.checks else '='}"))
    else:
        print("\n".join(results(w, names)))


def cmd_trial(a):
    t, K = track(a.track), keysof(a.keys)
    now = a.physics or NOW
    w, G = alone(t, K, now)
    k = w.k[0]
    B = []
    if a.against:
        g = read_ghost(a.against)
        if g[0] != t.name:
            die(f"{g[1]} drove on {g[0]}")
        B = alone(t, g[4], g[3])[1]
    for i, (n, lap, tick) in enumerate(G):
        d = ""
        if a.against and i < len(B):
            x = tick - B[i][2]
            d = f" {'+' if x >= 0 else '-'}{abs(x) * 100 // 60 // 100}.{abs(x) * 100 // 60 % 100:02}"
        print(f"lap {lap} gate {n} {clock(tick)}{d}")
    print(f"finished in {clock(k.done)} ({k.done})" if k.done else "not finished")
    if a.ghost_out:
        if not k.done:
            die("not finished, no ghost", 1)
        open(a.ghost_out, "w", encoding="utf-8").write(ghost_text(t, K[:k.done], a.name or "kart 1", k.done, now))


def cmd_ghost(a):
    t = track(a.track)
    g = read_ghost(a.ghost)
    if g[0] != t.name:
        die(f"{g[1]} drove on {g[0]}")
    w, _ = alone(t, g[4], g[3])
    d = w.k[0].done
    if d == g[2]:
        print(f"{g[1]}: {clock(d)} ({d}), as it says")
    else:
        print(f"{g[1]}: says {g[2]}, " + (f"but it is {d}" if d else "but it does not finish"))
        sys.exit(1)


def cmd_cup(a):
    pts, names = {}, []
    for p in a.logs:
        n = 0
        for x in rd(p).split("\n"):
            m = re.match(r"result (\d+)\. (.*?) (\d+:\d\d\.\d\d|not finished)", x)
            if m:
                q = [10, 7, 5, 3][int(m[1]) - 1] if m[3] != "not finished" else 0
                pts.setdefault(m[2], [[], 0])
                pts[m[2]][0].append(q)
                pts[m[2]][1] += m[1] == "1" and q > 0
    pts = {n: (sum(sorted(q)[-(a.best or len(q)):]), f) for n, (q, f) in pts.items()}
    for i, (n, (q, f)) in enumerate(sorted(pts.items(), key=lambda x: (-x[1][0], -x[1][1], x[0])), 1):
        print(f"{i}. {n} {q} points, {f} won")


def cmd_replay(a):
    s = rd(a.log)
    h = dict((x.split(" ", 1) + [""])[:2] for x in s.split("\n") if x and x.split()[0] in ("race", "seed", "catchup", "physics", "wait"))
    R = [x[7:] for x in s.split("\n") if x.startswith("result ")]
    if h.get("catchup") and STAGE >= 6:
        print("with catch-up, as it was written down\n" + "\n".join(R))
        return
    t = track(a.track)
    N, K = [], []
    for b in re.split(r"^keys ", s, flags=re.M)[1:]:
        n, k = b.split("\n", 1)
        N.append(n)
        try:
            K.append(C.read_keys(k))
        except C.Bad as e:
            die(f"{a.log}: {e}")
    if not s.startswith("race ") or not 1 <= len(K) <= 4 or not re.fullmatch(r"[0-9]{1,9}", h.get("seed", "")) or h.get("physics", "1") not in ("1", "2") or not re.fullmatch(r"(\d{1,6} ?)*", h.get("wait", "")):
        die(f"{a.log}: not a race")
    if h["race"] != t.name:
        die(f"{a.log}: driven on {h['race']}")
    wait = [int(x) for x in h["wait"].split()] if h.get("wait") else [0] * len(K)
    K = [[""] * min(len(k), q) + k[q:] for k, q in zip(K, wait)]
    w = world(t, len(K), seed=int(h["seed"]), catch=bool(h.get("catchup")), ph=[int(h.get("physics", 1)) if BUG != "oneph" else NOW] * len(K), boxes=len(K) > 1)
    for i in range(max(map(len, K))):
        if all(k.done for k in w.k):
            break
        w.step([k[i] if i < len(k) else "" for k in K])
    L = list(results(w, N))
    print("\n".join(L) + "\n" + ("as it was written down" if L == R else "NOT as it was written down"))


# ---- net ----
class Peer:
    def __init__(p, me, t, n, seed, budget):
        p.me, p.n = me, n
        p.known = [[] for _ in range(n)]            # true keys, as far as they are known
        p.now = world(t, n, seed=seed, ph=[NOW] * n, boxes=n > 1)
        p.old = {0: p.now.copy()}                   # states after tick i
        p.used = {}                                 # keys that tick i was played with
        p.sure = p.now.copy()                       # state in which nothing is guessed
        p.budget, p.total, p.most = budget, 0, 0
        p.back, p.lead = None, 0

    def guess(p, q, tick):
        K = p.known[q]
        return K[tick - 1] if tick <= len(K) else K[-1] if K and BUG != "noguess" else ""

    def keys(p, tick):
        return [p.guess(q, tick) for q in range(p.n)]

    def frame(p, f, packs, truth):
        work = 0
        first = None
        for q, upto in packs:
            K = p.known[q]
            for i in range(len(K), upto):
                K.append(truth[q][i] if i < len(truth[q]) else "")
                if i + 1 in p.used and p.used[i + 1][q] != K[i] and (first is None or i + 1 < first):
                    first = i + 1
            if BUG == "always" and packs and upto < f:
                first = min(first or f, max(1, min(len(k) for j, k in enumerate(p.known) if j != p.me)))
        K = p.known[p.me]
        while len(K) < f + p.lead:
            K.append(truth[p.me][len(K)] if len(K) < len(truth[p.me]) else "")
        if BUG == "stale" and first:
            first = min(first + 1, f)
        if first is not None and first < f:
            if p.back is None or p.back.tick >= first:
                p.back = p.old[first - 1].copy()
        # play the past again, as much as a frame has time for
        while p.back is not None and work < p.budget - 1:
            if p.back.tick == f - 1:
                p.now, p.back = p.back, None
                break
            p.one(p.back)
            work += 1
        if p.back is not None and p.back.tick == f - 1:
            p.now, p.back = p.back, None
        if p.back is None:
            p.one(p.now)
        else:
            p.now.step(p.keys(f))                   # shown, but its past is being corrected
        work += 1
        p.total += work
        p.most = max(p.most, work)
        low = min(len(k) for k in p.known)
        for i in [i for i in p.old if i < low - 1]:
            del p.old[i]
            p.used.pop(i + 1, None)

    def one(p, w):
        k = p.keys(w.tick + 1)
        p.used[w.tick + 1] = k
        w.step(k)
        p.old[w.tick] = w.copy()

    def settle(p, f):
        """after the last frame"""
        while p.back is not None and p.back.tick < f:
            p.one(p.back)
        if p.back is not None:
            p.now = p.back


def cmd_net(a):
    t = track(a.track)
    K = [[""] * a.lead + keysof(p) for p in a.keys.split(",")]
    n = len(K)
    N = a.ticks or max(map(len, K))
    packs, ahead = open(a.link), []

    def arrived(f):
        """the packets of frame f; the file is in the order of the frames"""
        out = []
        while True:
            if ahead:
                w = ahead.pop()
            else:
                x = packs.readline()
                if not x:
                    return out
                w = [int(y) for y in x.split("#")[0].split()]
                if not w:
                    continue
            if w[0] > f:
                ahead.append(w)
                return out
            out.append(w[1:])
    P = [Peer(i, t, n, a.seed, 24 if STAGE >= 7 and BUG != "nobudget" else 10 ** 9) for i in range(n)]
    for p in P:
        p.lead = a.lead
    for f in range(1, N + 1):
        got = arrived(f)
        for p in P:
            p.frame(f, [(fr - 1, upto + a.lead) for to, fr, upto in got if to == p.me + 1], K)
        if a.trace and f % a.trace == 0:
            for p in P:
                print(f"frame {f} player {p.me + 1}" + "".join(f" | {k.x} {k.y} {k.a}" for k in p.now.k))
    for p in P:                                     # everything that is still on its way arrives
        p.budget = 10 ** 9
        first = None
        for q in range(n):
            k = p.known[q]
            for i in range(len(k), N):
                k.append(K[q][i] if i < len(K[q]) else "")
                if p.used.get(i + 1) and p.used[i + 1][q] != k[i]:
                    first = min(first or 1 << 30, i + 1)
        if first and (p.back is None or p.back.tick >= first):
            p.back = p.old[first - 1].copy()
        p.settle(N)
    for p in P:
        print(f"player {p.me + 1}\n" + p.now.state(), end="")
    if a.events:
        w = C.World(t, n, a.seed, ph=[NOW] * n, boxes=n > 1)
        for i in range(N):
            w.step([k[i] if i < len(k) else "" for k in K])
        for e in w.events:
            print(event(w, e, [f"kart {i + 1}" for i in range(n)]))
    if a.stats:
        print(f"stats: ticks={sum(p.total for p in P)} most={max(p.most for p in P)}", file=sys.stderr)


def cmd_bot(a):
    import tracks as T
    t = track(a.track)
    w = world(t, 1, ph=[NOW], boxes=False)
    d = T.Driver(t, ["easy", "medium", "hard"].index(a.level))
    K = []
    while not w.k[0].done and len(K) < 20000:
        K.append(d.keys(w))
        w.step([K[-1]])
    print(f"{a.level}: {clock(w.k[0].done)} ({w.k[0].done})")
    open(a.ghost_out, "w").write(ghost_text(t, K, a.level, w.k[0].done, NOW))


def cmd_where(a):
    A, B = ([l.split() for l in rd(p).split("\n") if l.strip()] for p in (a.a, a.b))
    tick = "0"
    for x, y in zip(A, B):
        if x[0] == "tick":
            tick = x[1]
        if x != y:
            j = next(j for j in range(1, min(len(x), len(y))) if x[j] != y[j])
            print(f"tick {tick} " + (f"kart {x[1]} " if x[0] == "kart" else "") + f"{x[j - 1]} {x[j]} / {y[j]}")
            sys.exit(1)
    n = lambda q: [x[1] for x in q if x[0] == "tick"]
    if len(A) != len(B):
        print(f"the {'first' if len(A) < len(B) else 'second'} one ends after tick {(n(min(A, B, key=len)) or ['0'])[-1]}")
        sys.exit(1)
    print(f"all {len(n(A))} the same")


def cmd_badnet(a):
    import links
    open(a.out, "w").write(links.link(a.seed, a.players, a.frames, a.delay, a.jitter, a.loss / 100))


def cmd_check(a):
    L = trackcheck.problems(rd(a.track))
    print("\n".join(L) or "fine")
    sys.exit(bool(L))


def main():
    p = argparse.ArgumentParser(prog="driftcart")
    sp = p.add_subparsers(dest="c", required=True)

    def add(c, *pos, **opt):
        q = sp.add_parser(c)
        for x in pos:
            q.add_argument(x)
        for k, v in opt.items():
            q.add_argument("--" + k.replace("_", "-"), **v)
        return q
    s, i, f = {}, {"type": int}, {"action": "store_true"}
    add("drive", "track", keys=dict(required=True), at=i, film=i, record=s, physics=i)
    add("trial", "track", keys=dict(required=True), ghost_out=s, name=s, against=s, physics=i)
    add("ghost", "track", "ghost")
    add("race", "track", keys=s, bots=s, seed=dict(type=int, default=1), name=s, catchup=f, state=s, trace=i, events=f, log=s, ghosts=s, physics=i, wait=s, watch=i, at=i)
    add("where", "a", "b")
    add("badnet", players=i, frames=i, delay=i, jitter=i, loss=i, seed=i, out=s)
    add("cup", best=i).add_argument("logs", nargs="+")
    add("replay", "track", "log")
    add("net", "track", keys=dict(required=True), link=dict(required=True), seed=dict(type=int, default=1), trace=i, ticks=i, stats=f, events=f, lead=dict(type=int, default=0))
    add("bot", "track", level=dict(required=True), ghost_out=dict(required=True))
    add("check", "track")
    a = p.parse_args()
    try:
        globals()["cmd_" + a.c](a)
    except (ValueError, KeyError, IndexError) as e:
        if STAGE < 10 or os.environ.get("REF_DEBUG"):
            raise
        die(f"that makes no sense: {e!r}")


if __name__ == "__main__":
    main()
