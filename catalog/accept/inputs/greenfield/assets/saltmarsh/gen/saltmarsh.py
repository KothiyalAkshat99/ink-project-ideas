#!/usr/bin/env python3
"""Reference saltmarsh CLI (all ten sessions). REF_STAGE=N: the product as it was after session N. REF_BUG: wrong variants."""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marsh as M

STAGE = int(os.environ.get("REF_STAGE", "10"))
BUG = os.environ.get("REF_BUG", "")
RULES = 2 if STAGE >= 8 else 1


def die(m, c=2):
    print(m, file=sys.stderr)
    sys.exit(c)


class Disk:
    """counts file operations and dies before the k-th, with half of a write done"""

    def __init__(self):
        self.n = 0
        self.k = int(os.environ.get("SALTMARSH_KILL_AT", "0"))

    def op(self, f, half=None):
        self.n += 1
        if self.n == self.k:
            if half:
                half()
            sys.stdout.flush()
            os._exit(75)
        f()

    def save(self, path, text):
        b = text.encode()
        if BUG == "inplace":
            def w(q):
                with open(path, "wb") as f:
                    f.write(b[:q])
            self.op(lambda: w(len(b)), lambda: w(len(b) // 2))
            return
        t = path + ".new"

        def w(q):
            with open(t, "wb") as f:
                f.write(b[:q])
        self.op(lambda: w(len(b)), lambda: w(len(b) // 2))
        self.op(lambda: os.fsync(os.open(t, os.O_RDONLY)))
        self.op(lambda: os.replace(t, path))


def maps(a):
    def get(name):
        p = os.path.join(a.maps, name + ".map")
        if not os.path.exists(p):
            die(f"no map {name} in {a.maps}")
        return M.Map(open(p, encoding="utf-8").read(), name)
    return get


def setup(w, a):
    w.eat = 3 <= STAGE < 7
    w.daily = STAGE >= 7
    if getattr(a, "rahui", None):
        for x in open(a.rahui, encoding="utf-8"):
            f = x.split("#")[0].split()
            if f:
                w.closed.append(tuple(int(v) for v in (f[1], f[2], f[3], f[4], f[6], f[7])))
    if getattr(a, "tasks", None):
        n = 0
        for x in open(a.tasks, encoding="utf-8"):
            if x.startswith("by turn "):
                h = x.split("|")[0].replace(":", "").split()
                n += 1
                w.tasks.append((n, int(h[2]), int(h[4]), int(h[6]), x))
    return w


def opened(a, path):
    try:
        w = M.load(open(path, encoding="utf-8").read(), maps(a), RULES)
    except FileNotFoundError:
        die(f"no save {path}")
    except (M.BadSave, ValueError, IndexError) as x:
        die(f"{path}: {x}")
    return setup(w, a)


def cmd_play(a):
    disk = Disk()
    if a.load:
        w = opened(a, a.load)
        name = open(a.load, encoding="utf-8").read().split("\n")[1][4:]
        print(f"loaded turn {w.turn}")
    else:
        name = a.map
        w = setup(M.World(maps(a)(a.map), a.seed, RULES), a)
    keys = "".join(x.split("#")[0].strip().replace(" ", "") for x in open(a.keys, encoding="utf-8")) if a.keys else ""
    used = ""
    last = w.turn
    for k in keys:
        if w.over:
            break
        p = w.key(k)
        if p:
            used += k
        while w.news:
            print(w.news.pop(0))
        if p and a.save and a.autosave and w.turn % a.autosave == 0:
            disk.save(a.save, w.save(name))
            print(f"saved turn {w.turn}", flush=True)
            last = w.turn
    if a.save and (last != w.turn or not a.autosave or w.turn == 0):
        disk.save(a.save, w.save(name))
        print(f"saved turn {w.turn}", flush=True)
    if a.record:
        with open(a.record, "w") as f:
            f.write(f"saltmarsh-log 1\nrules {w.rules}\nmap {name}\nseed {w.seed}\n" + "".join(f"keys {used[i:i + 60]}\n" for i in range(0, len(used), 60)) + f"end {len(used)}\n")
    s = w.screen()
    d = []
    if w.moon:
        d.append("night of " + M.NIGHTS[w.night()])
    if w.eat:
        d.append(f"hunger {w.hunger}")
    s += " | ".join(d) + "\n" if d else ""
    if a.screen:
        open(a.screen, "w", encoding="utf-8").write(s)
    else:
        print(s, end="")
    if a.stats:
        print(f"stats: turns={w.turn} looks_max={w.maxlooks} file_ops={disk.n}", file=sys.stderr)


def cmd_census(a):
    print(opened(a, a.save).census(), end="")


def cmd_away(a):
    w = opened(a, a.save)
    was = w.census().split("\n")
    here, w.here = w.here, False
    if w.m.t[w.py][w.px] != "H":
        pass
    t0 = w.turn
    for _ in range(a.turns if a.turns is not None else a.days * 288):
        w.tick()
        if a.diary and w.turn % 288 == 0:
            n = {k: sum(b.k == k for b in w.b.values()) for k in "cTpK"}
            print(f"day {w.turn // 288} " + " ".join(f"{M.NAMES[k]} {v}" for k, v in n.items() if k != "K" or v))
    w.today = 0 if w.turn // 288 != t0 // 288 else w.today
    w.here = here
    name = open(a.save, encoding="utf-8").read().split("\n")[1][4:]
    open(a.out, "w", encoding="utf-8").write(w.save(name))
    now = w.census().split("\n")
    print(f"turn {t0} -> {w.turn}")
    was, now = ({x.split()[0]: x.split()[1] for x in q[1:] if x} for q in (was, now))
    for n in ("pāpaka", "tōrea", "pātiki", "kuaka", "weed", "tuangi"):
        if n in was or n in now:
            print(f"{n} {was.get(n, 0)} -> {now.get(n, 0)}")
    if a.stats:
        print(f"stats: turns={w.turn - t0} looks_max={w.maxlooks}", file=sys.stderr)


def cmd_saves(a):
    for n in sorted(os.listdir(a.dir)):
        if n.endswith(".save"):
            try:
                w = M.load(open(os.path.join(a.dir, n), encoding="utf-8").read(), maps(a), RULES)
                print(f"{n} {w.m.path} turn {w.turn} home {w.home}")
            except (M.BadSave, ValueError, IndexError):
                print(f"{n} broken")


def fnv(b):
    h = 0xcbf29ce484222325
    for c in b:
        h = ((h ^ c) * 0x100000001B3) & M.M64
    return h


def cmd_replay(a):
    L = open(a.log, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    if L[0] != "saltmarsh-log 1":
        die("not a marsh log")
    f = {}
    keys = ""
    for x in L[1:]:
        k, _, v = x.partition(" ")
        if k == "keys":
            keys += v.strip()
        else:
            f[k] = v
    if "end" not in f or int(f["end"]) != len(keys):
        die(f"the log is cut short: {len(keys)} keys of {f.get('end', '?')}")
    r = int(f["rules"])
    if BUG == "newrules":
        r = RULES
    w = M.World(maps(a)(f["map"]), int(f["seed"]), r)
    w.eat = r == 1
    w.daily = r == 2
    out = []
    for i, k in enumerate(keys, 1):
        w.hunger = 0
        w.key(k)
        if a.trace and (i % a.trace == 0 or i == len(keys)):
            print(f"key {i} turn {w.turn} marsh {fnv(canon(w).encode()):016x}")
    print(w.census(), end="")
    if a.screen:
        open(a.screen, "w", encoding="utf-8").write(w.screen())


def canon(w):
    """LOG.md: the lines the fingerprint is taken of"""
    L = [f"turn {w.turn}", f"player {w.px} {w.py} cold {w.cold} basket {w.basket} home {w.home}"]
    for i in sorted(w.b):
        b = w.b[i]
        L.append(f"{b.k} {b.id} {b.x} {b.y} {b.food}")
    return "\n".join(L) + "\n"


def cmd_new(a):
    w, h = map(int, a.size.split("x"))
    for t in range(1000):
        txt = M.make_map(a.name, w, h, a.seed * 1000 + t)
        if good(txt):
            break
    else:
        die("no marsh found")
    open(a.out, "w", encoding="utf-8").write(txt + f"animals pāpaka {w * h // 18} tōrea {max(4, w * h // 230)} pātiki {w * h // 115}\n")


def good(txt):
    sys.path.insert(0, os.path.join(HERE, "..", "check_inputs", "tools"))
    import marshcheck
    return not marshcheck.faults(txt) if BUG != "nogood" else True


def main():
    p = argparse.ArgumentParser(prog="saltmarsh")
    sp = p.add_subparsers(dest="c", required=True)
    q = sp.add_parser("play")
    q.add_argument("map", nargs="?")
    for o in ("keys", "screen", "save", "load", "record", "rahui", "tasks"):
        q.add_argument("--" + o)
    q.add_argument("--seed", type=int, default=1); q.add_argument("--autosave", type=int, default=0); q.add_argument("--stats", action="store_true")
    q2 = sp.add_parser("census"); q2.add_argument("save")
    q3 = sp.add_parser("away"); q3.add_argument("save"); q3.add_argument("--days", type=int, default=1); q3.add_argument("--turns", type=int); q3.add_argument("--out", required=True); q3.add_argument("--diary", action="store_true"); q3.add_argument("--stats", action="store_true")
    q4 = sp.add_parser("replay"); q4.add_argument("log"); q4.add_argument("--trace", type=int, default=0); q4.add_argument("--screen")
    q6 = sp.add_parser("saves"); q6.add_argument("dir")
    for x in (q, q2, q3, q4, q6):
        x.add_argument("--maps", default="maps")
    q5 = sp.add_parser("new"); q5.add_argument("--seed", type=int, default=1); q5.add_argument("--size", default="80x20"); q5.add_argument("--name", default="Hou"); q5.add_argument("--out", required=True)
    a = p.parse_args()
    {"play": cmd_play, "census": cmd_census, "away": cmd_away, "replay": cmd_replay, "new": cmd_new, "saves": cmd_saves}[a.c](a)


if __name__ == "__main__":
    main()
