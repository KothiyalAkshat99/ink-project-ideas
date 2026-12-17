"""Gardens made of fields, things and belts along a line. Standard library only."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "check_inputs", "tools"))
import works as W

BOOK = W.Book(W.BOOK1)


class Plan:
    def __init__(p, name, w, h, **fields):
        p.name, p.w, p.h, p.fields = name, w, h, fields
        p.m = [["."] * w for _ in range(h)]
        p.t = {}

    def field(p, item, x, y, w, h):
        for b in range(y, y + h):
            for a in range(x, x + w):
                p.m[b][a] = BOOK.items[item]
        return p

    def stone(p, *xy):
        for x, y in xy:
            p.m[y][x] = "#"
        return p

    def put(p, x, y, kind, d, more=""):
        assert (x, y) not in p.t and p.m[y][x] != "#", (x, y, kind)
        p.t[(x, y)] = f"{x} {y} {kind} {d}{' ' + more if more else ''}"
        return p

    def belt(p, *pts):
        """belts along the corners, the last point is where they lead to and stays free"""
        for (a, b), (c, d) in zip(pts, pts[1:]):
            dx, dy = (c > a) - (c < a), (d > b) - (d < b)
            way = next(k for k, v in W.DIRS.items() if v == (dx, dy))
            while (a, b) != (c, d):
                p.put(a, b, "belt", way)
                a, b = a + dx, b + dy
        return p

    def text(p):
        return f"garden {p.name}\nfields" + "".join(f" {k}={v}" for k, v in p.fields.items()) + "\nmap\n" + "\n".join("".join(r) for r in p.m) + "\nthings\n" + "".join(p.t[k] + "\n" for k in sorted(p.t, key=lambda q: (q[1], q[0])))


def wire(p, a, b, item=None):
    """belts from the thing at a to the thing at b; False if there is no way"""
    ka, da = p.t[a].split()[2:4]
    kb, db = p.t[b].split()[2:4]
    ds = W.TURN if ka != "sharer" else [W.TURN[(W.TURN.index(da) + k) % 4] for k in (3, 1)]
    outs = [da] if ka != "sharer" else ds
    busy = set(p.t) | p.keep
    for o in outs:
        s = a[0] + W.DIRS[o][0], a[1] + W.DIRS[o][1]
        if s in p.out or s in p.t and s != b:
            continue
        if s == b:
            p.out.add(s)
            return True
        prev, Q = {s: None}, [s]
        goal, last = None, b
        front = (b[0] + W.DIRS[db][0], b[1] + W.DIRS[db][1])
        for q in Q:
            if abs(q[0] - b[0]) + abs(q[1] - b[1]) == 1 and (q != front or kb == "house"):
                goal = q
                break
            # or into a belt that brings the same there, not from its front
            for d in W.TURN:
                r = q[0] + W.DIRS[d][0], q[1] + W.DIRS[d][1]
                if r in p.line.get((b, item), ()) and d != W.TURN[(W.TURN.index(p.t[r].split()[3]) + 2) % 4]:
                    goal, last = q, r
                    break
            if goal:
                break
            for d in ("right", "down", "up", "left"):
                r = q[0] + W.DIRS[d][0], q[1] + W.DIRS[d][1]
                if 0 <= r[0] < p.w and 0 <= r[1] < p.h and r not in prev and r not in busy and p.m[r[1]][r[0]] != "#":
                    prev[r] = q
                    Q.append(r)
        if goal is None or s in p.t:
            continue
        path, q = [last], goal
        while q:
            path.append(q)
            q = prev[q]
        path.reverse()
        for q, r in zip(path, path[1:]):
            p.put(*q, "belt", next(k for k, v in W.DIRS.items() if v == (r[0] - q[0], r[1] - q[1])))
        p.out.add(s)
        p.line.setdefault((b, item), []).extend(path[:-1])
        return True
    return False


def lay(make, seed=0):
    """make(plan-maker) gives (plan, [(a, b)...]); tries orders until everything is connected"""
    import random
    R = random.Random(f"lay {seed}")
    for _ in range(400):
        p, L = make()
        p.out = set()
        p.keep, p.line = set(), {}

        def item(a):
            k = p.t[a].split()[2]
            if k == "picker":
                return next(n for n, c in BOOK.items.items() if c == p.m[a[1]][a[0]])
            return item(next(x for x, y in L if y == a)) if k in ("sharer", "box") else BOOK.make[k][3][0]
        for a, _b in L:
            k, d = p.t[a].split()[2:4]
            for o in ([d] if k != "sharer" else [W.TURN[(W.TURN.index(d) + q) % 4] for q in (3, 1)]):
                p.keep.add((a[0] + W.DIRS[o][0], a[1] + W.DIRS[o][1]))
        R.shuffle(L)
        if all(wire(p, a, b, item(a)) for a, b in L):
            return p
    raise SystemExit("no way")


def small():
    """rice, a mill, the rabbit"""
    p = Plan("Seo-ah's garden", 18, 8, rice=300, strawberry=200)
    p.field("rice", 1, 1, 3, 3).field("strawberry", 13, 5, 3, 2).stone((8, 0), (9, 0), (17, 7))
    p.put(3, 2, "picker", "right").belt((4, 2), (9, 2)).put(9, 2, "mill", "right").belt((10, 2), (14, 2)).put(14, 2, "house", "left")
    return p


def kitchen(rice=20000, sugar=20000, name="The rice cake kitchen"):
    """two steamers behind a sharer, each with its own sugar"""
    def make():
        p = Plan(name, 32, 15, rice=rice, sugar=sugar)
        p.field("rice", 1, 4, 4, 6).field("sugar", 12, 0, 4, 2).field("sugar", 12, 13, 4, 2).stone((9, 1), (10, 1), (28, 1), (5, 12))
        for x in ((4, 4, "picker", "right"), (4, 6, "picker", "right"), (4, 8, "picker", "right"), (9, 5, "mill", "right"), (9, 8, "mill", "right"), (15, 1, "picker", "right"), (15, 13, "picker", "right"),
                  (13, 7, "sharer", "right"), (20, 4, "steamer", "right"), (20, 10, "steamer", "right"), (25, 7, "box", "right"), (29, 7, "house", "left")):
            p.put(*x)
        return p, [((4, 4), (9, 5)), ((4, 6), (9, 5)), ((4, 8), (9, 8)), ((9, 5), (13, 7)), ((9, 8), (13, 7)), ((15, 1), (20, 4)), ((15, 13), (20, 10)), ((13, 7), (20, 4)), ((13, 7), (20, 10)), ((20, 4), (25, 7)), ((20, 10), (25, 7)), ((25, 7), (29, 7))]
    return lay(make)


def party(rice=30000, beans=30000, sugar=30000, strawberry=9000, name="Everything for the party", box=True):
    """strawberry rice cakes, with all four machines"""
    def make():
        p = Plan(name, 40, 22, rice=rice, beans=beans, sugar=sugar, strawberry=strawberry)
        p.field("rice", 1, 1, 4, 6).field("sugar", 10, 0, 5, 1).field("sugar", 10, 10, 4, 2).field("beans", 1, 12, 4, 6).field("strawberry", 18, 19, 5, 2).stone((18, 10), (19, 10), (20, 11), (38, 2))
        for x in ((4, 1, "picker", "right"), (4, 3, "picker", "right"), (4, 5, "picker", "right"), (9, 3, "mill", "right"), (9, 6, "mill", "right"), (14, 0, "picker", "right"), (13, 11, "picker", "right"),
                  (4, 12, "picker", "right"), (4, 14, "picker", "right"), (4, 16, "picker", "right"), (17, 4, "steamer", "right"), (17, 14, "pot", "right"), (22, 19, "picker", "up"), (26, 9, "table", "right"), (31, 9, "box", "right"), (36, 9, "house", "left")):
            if x[2] != "box" or box:
                p.put(*x)
        return p, [((4, 1), (9, 3)), ((4, 3), (9, 3)), ((4, 5), (9, 6)), ((9, 3), (17, 4)), ((9, 6), (17, 4)), ((14, 0), (17, 4)), ((13, 11), (17, 14)), ((4, 12), (17, 14)), ((4, 14), (17, 14)), ((17, 4), (26, 9)), ((17, 14), (26, 9)),
                   ((22, 19), (26, 9)), *([((26, 9), (31, 9)), ((31, 9), (36, 9))] if box else [((26, 9), (36, 9))])]
    return lay(make)


def halves(name="Half for the mill"):
    """rice for the rabbit, but the mill gets every second one"""
    def make():
        p = Plan(name, 24, 11, rice=20000)
        p.field("rice", 1, 2, 3, 7).stone((16, 5))
        for x in ((3, 2, "picker", "right"), (3, 5, "picker", "right"), (3, 8, "picker", "right"), (8, 5, "sharer", "right"), (13, 2, "box", "right"), (13, 8, "mill", "right"), (20, 5, "house", "left")):
            p.put(*x)
        return p, [((3, 2), (8, 5)), ((3, 5), (8, 5)), ((3, 8), (8, 5)), ((8, 5), (13, 2)), ((8, 5), (13, 8)), ((13, 2), (20, 5)), ((13, 8), (20, 5))]
    return lay(make)


def picture(p):
    g = [r[:] for r in p.m]
    for (x, y), t in p.t.items():
        k, d = t.split()[2:4]
        g[y][x] = {"up": "^", "down": "v", "left": "<", "right": ">"}[d] if k == "belt" else k[0].upper()
    return "\n".join(map("".join, g))


def corner(name="The corner"):
    """three belts meet, two machines look at each other, a train in a ring"""
    p = Plan(name, 24, 12, strawberry=400, rice=90, beans=60)
    p.field("strawberry", 1, 1, 3, 7).field("rice", 14, 1, 3, 2).field("beans", 14, 9, 4, 2).stone((12, 5), (23, 11))
    p.put(3, 1, "picker", "right").put(3, 4, "picker", "right").put(3, 7, "picker", "right")
    p.belt((4, 4), (10, 4)).belt((4, 1), (7, 1), (7, 4)).belt((4, 7), (7, 7), (7, 4)).put(10, 4, "house", "left")
    for x, y, d, i in ((18, 5, "right", "rice"), (19, 5, "right", "beans"), (20, 5, "down", "rice"), (20, 6, "down", "flour"), (20, 7, "left", "rice"), (19, 7, "left", "sugar"), (18, 7, "up", "rice"), (18, 6, "up", "paste")):
        p.put(x, y, "belt", d, f"has={i}")
    p.put(16, 1, "picker", "left").put(15, 1, "mill", "down").put(15, 2, "mill", "up").put(16, 2, "picker", "left")
    p.put(14, 9, "picker", "right").put(15, 9, "belt", "right").put(16, 9, "belt", "left").put(17, 9, "picker", "left").put(14, 4, "belt", "up", "has=tteok").put(0, 0, "belt", "left", "has=jam".replace("jam", "paste"))
    return p


def twins(rice=700, name="Two mills"):
    """a box in the middle, a sharer that has to wait"""
    def make():
        p = Plan(name, 26, 12, rice=rice, sugar=150)
        p.field("rice", 1, 1, 3, 9).field("sugar", 12, 10, 3, 1).stone((20, 0), (21, 0))
        for x in ((3, 2, "picker", "right"), (3, 5, "picker", "right"), (3, 8, "picker", "right"), (8, 5, "box", "right"), (11, 5, "sharer", "right"), (14, 2, "mill", "right"), (14, 8, "mill", "right"), (14, 10, "picker", "right"), (19, 5, "steamer", "right"), (23, 5, "house", "left")):
            p.put(*x)
        return p, [((3, 2), (8, 5)), ((3, 5), (8, 5)), ((3, 8), (8, 5)), ((8, 5), (11, 5)), ((11, 5), (14, 2)), ((11, 5), (14, 8)), ((14, 2), (19, 5)), ((14, 8), (19, 5)), ((14, 10), (19, 5)), ((19, 5), (23, 5))]
    return lay(make)


def bakery(text):
    """another kitchen with another book"""
    global BOOK
    keep, BOOK = BOOK, W.Book(text)

    def make():
        p = Plan("Bakery on the hill", 44, 24, wheat=9000, milk=9000, egg=4000)
        p.field("wheat", 1, 1, 4, 5).field("milk", 1, 14, 4, 6).field("egg", 20, 20, 8, 2).stone((20, 2), (21, 2), (40, 20))
        for x in ((4, 1, "picker", "right"), (4, 3, "picker", "right"), (4, 5, "picker", "right"), (4, 14, "picker", "right"), (4, 16, "picker", "right"), (4, 18, "picker", "right"), (10, 3, "mill", "right"), (10, 16, "churn", "right"), (15, 12, "sharer", "right"),
                  (20, 7, "bowl", "right"), (21, 20, "picker", "up"), (26, 20, "picker", "up"), (27, 7, "oven", "right"), (33, 11, "table", "right"), (40, 11, "house", "left")):
            p.put(*x)
        return p, [((4, 1), (10, 3)), ((4, 3), (10, 3)), ((4, 5), (10, 3)), ((4, 14), (10, 16)), ((4, 16), (10, 16)), ((4, 18), (10, 16)), ((10, 3), (20, 7)), ((10, 16), (15, 12)), ((15, 12), (20, 7)), ((15, 12), (33, 11)),
                   ((21, 20), (20, 7)), ((26, 20), (33, 11)), ((20, 7), (27, 7)), ((27, 7), (33, 11)), ((33, 11), (40, 11))]
    try:
        return lay(make)
    finally:
        BOOK = keep
