#!/usr/bin/env python3
"""Reference beltworks CLI. REF_STAGE=N: the product after session N. REF_BUG: wrong variants."""
import argparse
import copy
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "check_inputs", "tools")]
import works as W

STAGE = int(os.environ.get("REF_STAGE", "10"))
TIRED = 2 <= STAGE < 5
SAMPLES = os.path.join(HERE, "..", "samples")


def die(t, rc=2):
    print(t, file=sys.stderr)
    sys.exit(rc)


def rd(p):
    try:
        return open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        die(f"{p}: is not there")


def load(p, book=None):
    s = rd(p)
    b = None
    if book:
        b = W.Book(rd(book))
        if b.problems:
            die(f"{book}: {b.problems[0]}")
    try:
        old = re.search(r"^book (\S+)$", s.split("\nmap")[0], re.M)
        if b and b.was and (old[1] if old else "1") != b.n and W.BUG != "noconvert":
            return W.convert(W.Garden(b), b, s)
        return W.Garden(b, TIRED).read(s)
    except W.Bad as e:
        die(f"{p}: {e}")


CH = {"belt": {"right": ">", "left": "<", "up": "^", "down": "v"}, "picker": "P", "box": "B", "sharer": "Y", "house": "H"}


def screen(g, cur):
    """docs/SCREEN.md"""
    L = []
    let = lambda i: g.book.items.get(i, "?") if i else " "
    for y, r in enumerate(g.map):
        s = ""
        for x, c in enumerate(r):
            t = g.things.get((x, y))
            if c == "#":
                s += "##"
            elif t is None:
                f = g.field(x, y)
                s += " ." if not f else f" {c}" if g.rest((x, y)) else " _"
            elif t.kind == "belt":
                s += CH["belt"][t.dir] + let(t.has)
            elif t.kind in W.PLAIN:
                s += CH[t.kind] + (let(t.has) if t.kind in ("box", "sharer") else let(t.hand))
            else:
                s += g.book.make[t.kind][0] + (let(t.hand) if t.hand else "z" if g.tired and t.made >= 200 else ":" if t.work else " ")
        L.append(s.rstrip())
    e = {}
    for t in g.things.values():
        for a, n in t.got.items():
            g.add(e, a, n)
    L.append(f"tick {g.tick} | eaten:" + (",".join(f" {a} {e[a]}" for a in sorted(e)) or " nothing"))
    x, y = cur
    L.append(g.thing_line(cur) if cur in g.things else f"{x} {y} " + ("stone" if g.map[y][x] == "#" else f"{g.field(x, y)} {g.rest(cur)}" if g.field(x, y) else "grass"))
    return "\n".join(L) + "\n"


def stamp_read(g, p):
    S = []
    for l in rd(p).split("\n"):
        w = l.split()
        if len(w) >= 4 and w[0].isdigit():
            k = w[2]
            if k not in W.PLAIN and k not in g.book.make:
                k = next((new for what, old, _, _, new in g.book.was if what == "thing" and old == k and W.BUG != "noconvert"), k)
            S.append((int(w[0]), int(w[1]), k, w[3]))
    return S


def play(g, text, stamps, cur=(0, 0), say=print):
    marks = {}
    for n, l in enumerate(text.replace("\r", "").split("\n"), 1):
        w = l.split("#")[0].split()
        if not w:
            continue
        no = lambda t: say(f"line {n}: no, {t}")
        c, a = w[0], w[1:]
        t = g.things.get(cur)
        num = [int(x) if re.fullmatch(r"[0-9]{1,6}", x) else None for x in a]
        what = lambda: say(f"line {n}: what is {l.split('#')[0].strip()}")
        if c == "go" and len(a) == 2 and None not in num:
            if g.inside(*num):
                cur = tuple(num)
            else:
                no("that is outside")
        elif c == "wait" and len(a) == 1 and num[0] is not None:
            g.run(num[0])
        elif c == "put" and len(a) == 2 and a[1] in W.DIRS and (a[0] in W.PLAIN or a[0] in g.book.make):
            y = g.why_not(cur, a[0])
            if y:
                no(y)
            else:
                g.things[cur] = W.Thing(*a)
                g.did("put", [[cur, "away", ""]])
        elif c in ("take", "turn", "pet") and not a or c == "name" and len(a) == 1:
            if not t:
                no("there is nothing")
            elif c == "take":
                g.did("take", [[cur, "again", g.line(cur)]])
                g.out_of(g.things.pop(cur))
            elif c == "turn":
                g.did("turn", [[cur, "turn", t.dir]])
                t.dir = W.TURN[(W.TURN.index(t.dir) + 1) % 4]
            elif c == "name":
                g.did("name", [[cur, "name", t.name]])
                t.name = a[0]
            elif g.tired:
                t.made = 0
        elif c == "copy" and len(a) == 3 and None not in num[:2] and min(num[:2]) > 0 and STAGE >= 5:
            S = [(x - cur[0], y - cur[1], q.kind, q.dir) for (x, y), q in ((p, g.things[p]) for p in g.order()) if cur[0] <= x < cur[0] + num[0] and cur[1] <= y < cur[1] + num[1]]
            if not S:
                no("there is nothing")
            else:
                open(os.path.join(stamps, a[2] + ".stamp"), "w").write(f"stamp {a[2]} {a[0]} {a[1]}\n" + "".join(f"{x} {y} {k} {d}\n" for x, y, k, d in S))
        elif c == "stamp" and (len(a) == 1 or len(a) == 2 and a[1] == "turned") and STAGE >= 5:
            f = os.path.join(stamps, a[0] + ".stamp")
            if not os.path.isfile(f):
                no("there is no such stamp")
                continue
            S = stamp_read(g, f)
            if len(a) == 2:
                h = int(rd(f).split()[3])
                S = [(h - 1 - y, x, k, W.TURN[(W.TURN.index(d) + 1) % 4]) for x, y, k, d in S]
            S = [((cur[0] + x, cur[1] + y), k, d) for x, y, k, d in S]
            y = next((y for y in (g.why_not(p, k) for p, k, d in S) if y), None)
            if y:
                no(f"it does not fit, {y}")
            else:
                for p, k, d in S:
                    g.things[p] = W.Thing(k, d)
                g.did("stamp", [[p, "away", ""] for p, k, d in S])
        elif c in ("undo", "redo") and not a and STAGE >= 6:
            A, B = (g.hist, g.fut) if c == "undo" else (g.fut, g.hist)
            if not A:
                no(f"there is nothing to {c}")
            else:
                g.back(A, B)
        elif c == "mark" and len(a) == 1 and STAGE >= 6:
            g.did("mark", [[(0, 0), "mark", a[0]]])
        elif c == "back" and len(a) == 1 and STAGE >= 6:
            if not any(e[0] == "mark" and e[1][2] == a[0] for e in g.hist):
                no("there is no such mark")
                continue
            while not (g.hist[-1][0] == "mark" and g.hist[-1][1][2] == a[0]):
                g.back(g.hist, g.fut)
        else:
            what()
    return cur


def cmd_play(a):
    g = load(a.garden, a.book)
    out = []
    cur = play(g, rd(a.do) if a.do else "", a.stamps or ".", say=out.append)
    print("".join(x + "\n" for x in out), end="")
    if a.save:
        open(a.save, "w", encoding="utf-8").write(g.text())
    if a.screen:
        open(a.screen, "w", encoding="utf-8").write(screen(g, cur))
    if a.stats:
        print(f"stats: steps={g.steps}", file=sys.stderr)


def cmd_count(a):
    R = load(a.garden, a.book).count()
    print("\n".join(R))
    sys.exit(R[-1] != "everything is there")


def cmd_away(a):
    g = load(a.garden, a.book)
    n = a.ticks if a.ticks is not None else a.days * 345600
    was = {}
    g0 = g.tick
    g.run(n)
    if a.diary:
        for t, p, x in sorted(g.events, key=lambda e: (e[0], e[1][1], e[1][0])):
            print(f"day {(t - g0 - 1) // 345600 + 1} {(t - g0 - 1) % 345600 // 14400:02}:{(t - g0 - 1) % 14400 // 240:02} {x}")
    if a.out:
        open(a.out, "w", encoding="utf-8").write(g.text())
    if a.stats:
        print(f"stats: steps={g.steps}", file=sys.stderr)


def cmd_book(a):
    b = W.Book(rd(a.file))
    print("\n".join(b.problems) or f"book {b.n}: {len(b.items)} items, {len(b.make)} recipes, fine")
    sys.exit(bool(b.problems))


def cmd_needs(a):
    b = W.Book(rd(a.book)) if a.book else W.Book(W.BOOK1)
    if b.problems:
        die(f"{a.book}: {b.problems[0]}")
    if a.item not in b.items:
        die(f"nobody knows {a.item}")
    by = {}
    for _, ticks, need, (out, _n) in b.make.values():
        by.setdefault(out, (ticks, need))

    def go(i, path):
        if i in path:
            print(f"{a.item} goes round in a circle")
            sys.exit(1)
        if i not in by:
            return {i: 1}, 0
        T, d = by[i][0], {}
        for j, n in by[i][1]:
            e, t = go(j, path + [i])
            T += n * t
            for k, m in e.items():
                d[k] = d.get(k, 0) + n * m
        return d, T
    d, t = go(a.item, [])
    print(f"{a.item}: " + ", ".join(f"{d[i]} {i}" for i in b.items if i in d) + f", {t} ticks")


def at(g, p):
    t = g.things[p]
    return f"the {t.kind} at {p[0]},{p[1]}" + (f" ({t.name})" if t.name else "")


def cmd_why(a):
    g = load(a.garden, a.book)
    if a.item not in g.book.items:
        die(f"nobody knows {a.item}")
    if W.BUG == "busy":                             # the one that works most is blamed
        base = W.hour(g, a.item)
        best = None
        q = copy.deepcopy(g)
        c = {p: 0 for p in W.workers(g)}
        for _ in range(2000):
            q.step()
            for p in c:
                c[p] += q.things[p].work > 0
        p = max(c, key=lambda p: c[p])
        R = [(W.hour(g, a.item, (p,)), p)]
    else:
        base, R = W.why(g, a.item)
    print(f"{a.item}: {base} in an hour")
    if a.two:
        r = W.two(g, a.item)
        print(f"{at(g, r[1])} and {at(g, r[2])}: {r[0]} if both were twice as fast" if r and r[0] > base else "nothing helps")
        return
    for n, p in R if a.all else R[:1]:
        print(f"{at(g, p)}: {n} if it were twice as fast")
    if not R:
        print("nothing alone helps")


def cmd_helper(a):
    import helper
    g = load(a.garden, a.book)
    s = helper.build(g, a.want)
    if s is None:
        die("the helper does not know how", 1)
    open(a.do, "w").write(s)


def main():
    p = argparse.ArgumentParser(prog="beltworks")
    sp = p.add_subparsers(dest="c", required=True)

    def add(c, *pos, **opt):
        q = sp.add_parser(c)
        for x in pos:
            q.add_argument(x)
        for k, v in opt.items():
            q.add_argument("--" + k, **v)
    s, i, f = {}, {"type": int}, {"action": "store_true"}
    add("play", "garden", do=s, save=s, screen=s, book=s, stamps=s, stats=f)
    add("count", "garden", book=s)
    add("away", "garden", ticks=i, days=i, out=s, stats=f, diary=f, book=s)
    add("book", "file")
    add("needs", "item", book=s)
    add("why", "garden", "item", all=f, two=f, book=s)
    add("helper", "garden", want=dict(required=True), do=dict(required=True), book=s)
    a = p.parse_args()
    globals()["cmd_" + a.c](a)


if __name__ == "__main__":
    main()
