"""The garden of docs/GARDEN.md, tick by tick and in jumps. Standard library only."""
import copy
import json
import os
import re

BUG = os.environ.get("REF_BUG", "")
DIRS = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "left": (-1, 0)}
TURN = ["up", "right", "down", "left"]
BOOK1 = """book 1
item rice r
item beans b
item sugar s
item strawberry e
item flour f
item paste p
item tteok t
item strawberry-tteok *
make mill M 6: 1 rice -> 1 flour
make pot O 10: 2 beans + 1 sugar -> 1 paste
make steamer S 12: 2 flour + 1 sugar -> 1 tteok
make table T 8: 1 tteok + 1 paste + 1 strawberry -> 1 strawberry-tteok
"""
PLAIN = {"belt", "picker", "sharer", "box", "house"}


class Bad(Exception):
    pass


class Book:
    """docs/BOOK.md"""

    def __init__(b, text):
        b.n, b.items, b.make, b.was, b.text = "1", {}, {}, [], text
        probs = []
        for i, l in enumerate(text.replace("\r", "").split("\n"), 1):
            w = l.split("#")[0].split()
            if not w:
                continue

            def bad(t):
                probs.append(f"line {i}: {t}")
            if w[0] == "book" and len(w) == 2:
                b.n = w[1]
            elif w[0] == "item" and len(w) == 3:
                if w[1] in b.items:
                    bad(f"{w[1]} is there already")
                elif len(w[2]) != 1 or w[2] in b.items.values():
                    bad(f"the letter {w[2]} is taken" if len(w[2]) == 1 else "one letter please")
                else:
                    b.items[w[1]] = w[2]
            elif w[0] == "make":
                m = re.fullmatch(r"make (\S+) (\S) (\d+): (.+) -> (.+)", " ".join(w))
                R = []
                if m:
                    for side in (m[4], m[5]):
                        P = [re.fullmatch(r"(\d+) (\S+)", x) for x in side.split(" + ")]
                        R.append(None if None in P or any(int(p[1]) < 1 for p in P) else [(p[2], int(p[1])) for p in P])
                if not m or None in R or len(R[1]) != 1 or R[1][0][1] != 1 or not 1 <= int(m[3]) <= 9999:
                    bad("that is no recipe")
                    continue
                u = next((n for n, _ in R[0] + R[1] if n not in b.items), None)
                if u:
                    bad(f"nobody knows {u}")
                elif m[1] in b.make or m[1] in PLAIN:
                    bad(f"{m[1]} is there already")
                elif m[2] in [x[0] for x in b.make.values()] or m[2] in "PBYH>v<^":
                    bad(f"the letter {m[2]} is taken")
                elif len({n for n, _ in R[0]}) != len(R[0]):
                    bad("twice the same in one recipe")
                else:
                    b.make[m[1]] = (m[2], int(m[3]), R[0], R[1][0])
            elif w[0] == "was":
                m = re.fullmatch(r"was (item|thing) (?:(\d+) )?(\S+) -> (?:(\d+) )?(\S+)", " ".join(w))
                if not m:
                    bad("was what")
                else:
                    b.was.append((m[1], m[3], int(m[2] or 1), int(m[4] or 1), m[5]))
            else:
                bad(f"unknown word {w[0]}")
        b.problems = probs


class Thing:
    __slots__ = ("kind", "dir", "has", "next", "work", "hand", "in_", "made", "n", "got", "name")

    def __init__(t, kind, d):
        t.kind, t.dir = kind, d
        t.has, t.next, t.work, t.hand, t.in_, t.made, t.n, t.got, t.name = None, "left", 0, None, {}, 0, 0, {}, ""

    def empty(t):
        return not (t.has or t.hand or t.work or t.in_ or t.n or t.got)

    def copy(t):
        q = copy.copy(t)
        q.in_, q.got = dict(t.in_), dict(t.got)
        return q


class Garden:
    def __init__(g, book=None, tired=False):
        g.book = book or Book(BOOK1)
        g.name, g.tick, g.fields, g.map, g.things, g.left = "?", 0, {}, [], {}, {}
        g.bag, g.sums, g.hist, g.fut, g.tired = {}, {}, [], [], tired
        g.steps, g.events, g.fast, g.full = 0, [], {}, set()

    # ---- text ----
    def read(g, text):
        L = text.replace("\r", "").split("\n")
        part, i = "", 0
        size = None
        try:
            for i, l in enumerate(L, 1):
                w = l.split()
                if part == "map" and l.strip() not in ("things",):
                    if l.strip():
                        if set(l.rstrip()) - set(".#") - set(g.book.items.values()):
                            raise ValueError
                        g.map.append(l.rstrip())
                    continue
                if not w or w[0].startswith("#"):
                    continue
                if part == "things" and w[0].isdigit():
                    x, y, k, d = int(w[0]), int(w[1]), w[2], w[3]
                    if k not in PLAIN and k not in g.book.make or d not in DIRS:
                        raise Bad(f"line {i}: no such thing")
                    if not g.inside(x, y) or g.map[y][x] == "#":
                        raise Bad(f"line {i}: not possible there")
                    if (x, y) in g.things:
                        raise Bad(f"line {i}: there is something already")
                    g.things[(x, y)] = g.parse(w[2:])
                elif w[0] == "garden":
                    g.name = " ".join(w[1:])
                elif w[0] == "book":
                    pass
                elif w[0] == "tick":
                    g.tick = int(w[1])
                elif w[0] == "fields":
                    g.fields = {a: int(b) for a, b in (x.split("=") for x in w[1:])}
                    for a in g.fields:
                        g.known(a)
                elif w[0] in ("map", "things"):
                    part = w[0]
                    if part == "things":
                        W = max(map(len, g.map))
                        g.map = [x.ljust(W, "#") for x in g.map]
                elif w[0] == "left":
                    g.left[(int(w[1]), int(w[2]))] = int(w[3])
                elif w[0] == "bag":
                    g.bag = {a: int(b) for a, b in (x.split("=") for x in w[1:])}
                elif w[0] == "sum":
                    g.sums[w[1]] = {a: int(b) for a, b in (x.split("=") for x in w[2:])}
                elif w[0] in ("undo", "redo"):
                    (g.hist if w[0] == "undo" else g.fut).append(json.loads(l.split(" ", 1)[1]))
                else:
                    raise Bad(f"line {i}: unknown word {w[0]}")
        except (ValueError, IndexError, KeyError):
            raise Bad(f"line {i}: {L[i - 1].strip()}")
        if not g.map:
            raise Bad("no map")
        if not g.sums:                              # a garden in which nobody counted yet
            for a, n in g.there().items():
                g.sum("brought", a, n)
        if not g.things:
            W = max(map(len, g.map))
            g.map = [x.ljust(W, "#") for x in g.map]
        return g

    def parse(g, w):
        """`belt right has=rice` -> Thing"""
        t = Thing(w[0], w[1])
        for s in w[2:]:
            a, v = s.split("=", 1)
            if a in ("has", "hand"):
                g.known(v)
                setattr(t, a, v)
            elif a in ("work", "made"):
                setattr(t, a, int(v))
            elif a == "next" and v in ("left", "right") or a == "name":
                setattr(t, a, v)
            elif a in ("in", "got"):
                q = {p.split(":")[0]: int(p.split(":")[1]) for p in v.split(",")}
                if a == "in":
                    for x in q:
                        g.known(x)
                setattr(t, "in_" if a == "in" else a, q)
            elif a == "of":
                t.has, t.n = v.split(":")[0], int(v.split(":")[1])
                g.known(t.has)
            else:
                raise ValueError
        return t

    def known(g, v):
        if v not in g.book.items:
            raise ValueError

    def inside(g, x, y):
        return 0 <= y < len(g.map) and 0 <= x < len(g.map[0])

    def field(g, x, y):
        """what grows here"""
        c = g.map[y][x]
        return next((n for n, l in g.book.items.items() if l == c and c not in ".#"), None)

    def rest(g, p):
        f = g.field(*p)
        return g.left.get(p, g.fields.get(f, 0)) if f else 0

    def order(g):
        return sorted(g.things, key=lambda p: (p[1], p[0]))

    def thing_line(g, p):
        return f"{p[0]} {p[1]} {g.say(g.things[p])}"

    def say(g, t):
        q = lambda d: ",".join(f"{a}:{n}" for a, n in sorted(d.items()) if n)
        s = f"{t.kind} {t.dir}"
        if t.kind == "box":
            s += f" of={t.has}:{t.n}" if t.n else ""
        elif t.has:
            s += f" has={t.has}"
        if t.kind == "sharer" and t.next != "left":
            s += " next=right"
        if t.work:
            s += f" work={t.work}"
        if q(t.in_):
            s += " in=" + q(t.in_)
        if t.hand:
            s += f" hand={t.hand}"
        if q(t.got):
            s += " got=" + q(t.got)
        if t.made and g.tired:
            s += f" made={t.made}"
        if t.name:
            s += f" name={t.name}"
        return s

    def text(g):
        q = lambda d: "".join(f" {a}={n}" for a, n in sorted(d.items()) if n)
        L = [f"garden {g.name}"] + ([f"book {g.book.n}"] if g.book.n != "1" else []) + [f"tick {g.tick}", "fields" + q(g.fields), "map"] + g.map + ["things"] + [g.thing_line(p) for p in g.order()]
        L += [f"left {x} {y} {n}" for (x, y), n in sorted(g.left.items(), key=lambda i: (i[0][1], i[0][0])) if n != g.fields.get(g.field(x, y), 0)]
        if q(g.bag):
            L.append("bag" + q(g.bag))
        L += [f"sum {k}{q(g.sums[k])}" for k in ("picked", "made", "used", "brought") if q(g.sums.get(k, {}))]
        L += [f"{k} {json.dumps(h)}" for k, q in (("undo", g.hist), ("redo", g.fut)) for h in q]
        return "\n".join(L) + "\n"

    def inside_of(g, t):
        """what is in a thing; the fruit of a work that has begun comes back too"""
        d = {}
        for a in (t.has if t.kind != "box" else None, t.hand):
            if a:
                g.add(d, a, 1)
        for q in (t.in_, t.got, {t.has: t.n} if t.n else {}, dict(g.book.make[t.kind][2]) if t.work and t.kind in g.book.make else {}):
            for a, n in q.items():
                g.add(d, a, n)
        return d

    def there(g):
        d = dict(g.bag)
        for t in g.things.values():
            for a, n in g.inside_of(t).items():
                g.add(d, a, n)
            if t.work and t.kind in g.book.make:
                for a, n in g.book.make[t.kind][2]:
                    g.add(d, a, -n)
        return d

    def count(g):
        """docs/COUNT.md"""
        R, lost = [], []
        z = lambda k, a: g.sums.get(k, {}).get(a, 0)
        for a in list(g.book.items) + sorted({x for t in g.things.values() for x in t.got if x not in g.book.items}):
            came, used = z("picked", a) + z("made", a) + z("brought", a), z("used", a)
            way = sum((t.has == a and t.kind != "box") + (t.hand == a) + t.in_.get(a, 0) for t in g.things.values())
            box = sum(t.n for t in g.things.values() if t.kind == "box" and t.has == a)
            house = sum(t.got.get(a, 0) for t in g.things.values())
            bag = g.bag.get(a, 0)
            if came or used or way or box or house or bag:
                R.append(f"{a}: {came} came, {used} used, {way} on the way, {box} in boxes, {house} in houses, {bag} in the bag")
                if came - used - way - box - house - bag:
                    lost.append(f"{a} {came - used - way - box - house - bag}")
        return R + ["lost: " + ", ".join(lost) if lost else "everything is there"]

    # ---- building ----
    def out_of(g, t):
        """everything in it goes into the bag"""
        for a, n in g.inside_of(t).items():
            g.add(g.bag, a, n)
        if t.work and t.kind in g.book.make:
            for a, n in g.book.make[t.kind][2]:
                g.sum("used", a, -n)

    def place(g, p, line):
        """puts a thing as it was, if the bag still has what was in it, else empty"""
        t = g.parse(line.split())
        need = g.inside_of(t)
        if BUG == "dupe":
            g.things[p] = t
            return
        if all(g.bag.get(a, 0) >= n for a, n in need.items()):
            for a, n in need.items():
                g.add(g.bag, a, -n)
            if t.work and t.kind in g.book.make:
                for a, n in g.book.make[t.kind][2]:
                    g.sum("used", a, n)
        else:
            name = t.name
            t = Thing(t.kind, t.dir)
            t.name = name
        g.things[p] = t

    def line(g, p):
        return g.say(g.things[p])

    def why_not(g, p, kind):
        if not g.inside(*p):
            return "that is outside"
        if g.map[p[1]][p[0]] == "#":
            return "there is a stone"
        if p in g.things:
            return "there is something"
        if kind == "picker" and not g.field(*p):
            return "nothing grows there"

    def did(g, what, parts):
        g.hist.append([what] + parts)
        g.fut.clear()

    def back(g, A, B):
        """the last of A, the other way round, to B"""
        e = A.pop()
        new = [e[0]]
        for p, how, line in e[1:]:
            p = tuple(p)
            if how != "again" and how != "mark" and p not in g.things:
                continue                            # gone with an old book
            if how == "away":                       # it has to go
                new.append([p, "again", g.line(p)])
                g.out_of(g.things.pop(p))
            elif how == "mark":
                new.append([p, how, line])
            elif how == "again":
                g.place(p, line)
                new.append([p, "away", ""])
            else:                                   # turn, name: only that
                t = g.things[p]
                new.append([p, how, t.dir if how == "turn" else t.name])
                setattr(t, "dir" if how == "turn" else "name", line)
        B.append(new)
        return e[0]

    # ---- one tick ----
    def add(g, d, k, n):
        d[k] = d.get(k, 0) + n
        if not d[k]:
            del d[k]

    def sum(g, what, item, n):
        g.add(g.sums.setdefault(what, {}), item, n)

    def ahead(g, p, t):
        d = t.dir
        if t.kind == "sharer":
            d = TURN[(TURN.index(d) + (3 if t.next == "left" else 1)) % 4]
        return p[0] + DIRS[d][0], p[1] + DIRS[d][1]

    def offers(g, t):
        return t.has if t.kind in ("belt", "sharer") else t.has if t.kind == "box" and t.n else t.hand

    def takes(g, t, item):
        """as it is at the beginning of the tick; belts and sharers: see move"""
        if t.kind == "house":
            return True
        if t.kind == "box":
            return t.n == 0 or t.has == item and t.n < 500
        if t.kind in ("belt", "sharer"):
            return True
        if t.kind == "picker":
            return False
        need = dict(g.book.make[t.kind][2]).get(item, 0)
        return t.in_.get(item, 0) < 2 * need

    def move(g):
        T = g.things
        want = {}
        for p, t in T.items():
            item = g.offers(t)
            if item is None:
                continue
            q = g.ahead(p, t)
            r = T.get(q)
            if r is None or not g.takes(r, item):
                continue
            # from where, seen by the one who takes: behind, left, right, front
            dx, dy = p[0] - q[0], p[1] - q[1]
            fx, fy = DIRS[r.dir]
            side = 0 if (dx, dy) == (-fx, -fy) else 3 if (dx, dy) == (fx, fy) else 1 if (dx, dy) == (fy, -fx) else 2
            if side == 3 and r.kind != "house":
                continue
            if q not in want or side < want[q][0]:
                want[q] = (side, p, item)
        # a belt or sharer takes if it is empty or gives away what it has in this very tick
        gives = {v[1]: q for q, v in want.items()}
        state = {}

        def can(q):
            """does the one at q take now"""
            path = []
            while True:
                t = T[q]
                if q in state:
                    r = state[q]
                    break
                if t.kind not in ("belt", "sharer") or t.has is None:
                    r = True
                    break
                if q in path:
                    r = True                        # a ring: all move
                    break
                path.append(q)
                if q not in gives:
                    r = False
                    break
                q = gives[q]
            for x in path:
                state[x] = r
            return r
        go = [(p, q, item) for q, (_, p, item) in want.items() if can(q)]
        for p, q, item in go:
            t = T[p]
            if t.kind == "box":
                t.n -= 1
                if not t.n:
                    t.has = None
            elif t.kind in ("belt", "sharer"):
                t.has = None
                if t.kind == "sharer":
                    t.next = "right" if t.next == "left" else "left"
            else:
                t.hand = None
        for p, q, item in go:
            t = T[q]
            if t.kind == "box":
                t.has = item
                t.n += 1
                if t.n == 500 and q not in g.full:
                    g.full.add(q)
                    g.events.append((g.tick, q, f"the box at {q[0]},{q[1]} is full"))
            elif t.kind in ("belt", "sharer"):
                t.has = item
            elif t.kind == "house":
                g.add(t.got, item, 1)
            else:
                g.add(t.in_, item, 1)

    def step(g):
        g.tick += 1
        g.steps += len(g.things)
        g.move()
        for p, t in g.things.items():
            if t.kind == "picker":
                if t.hand is None and g.rest(p) > 0:
                    t.work += 1
                    if t.work >= (2 if g.fast.get(p) == 1 else 4):
                        if p in g.fast:
                            g.fast[p] = 1
                        f = g.field(*p)
                        t.work, t.hand = 0, f
                        g.left[p] = g.rest(p) - 1
                        g.sum("picked", f, 1)
                        if not g.left[p]:
                            g.events.append((g.tick, p, f"the {f} at {p[0]},{p[1]} is gone"))
            elif t.kind not in PLAIN:
                _, ticks, need, (out, n) = g.book.make[t.kind]
                if not t.work and t.hand is None and all(t.in_.get(a, 0) >= k for a, k in need):
                    for a, k in need:
                        g.add(t.in_, a, -k)
                        g.sum("used", a, k)
                    t.work = ticks if p not in g.fast else (ticks + 1) // 2
                    if g.tired and t.made >= 200:
                        t.work *= 2
                if t.work:
                    t.work -= 1
                    if not t.work:
                        t.hand = out
                        g.sum("made", out, n)
                        t.made += 1
                        if g.tired and t.made == 200:
                            g.events.append((g.tick, p, f"the {t.kind} at {p[0]},{p[1]} is tired"))

    # ---- many ticks ----
    def shape(g):
        """everything that decides what happens next, without the numbers that only count"""
        return tuple((t.has, t.next, t.work, t.hand, tuple(sorted(t.in_.items())), t.made >= 200 if g.tired else 0, min(t.n, 1) + (t.n >= 500), t.kind == "picker" and g.rest(p) > 0, g.fast.get(p)) for p, t in g.things.items())

    def counters(g):
        c = {}
        for p, t in g.things.items():
            if t.kind == "picker":
                c["left", p] = g.rest(p)
            elif t.kind == "box":
                c["n", p] = t.n
            elif t.kind == "house":
                c.update({("got", p, i): n for i, n in t.got.items()})
            elif t.kind not in PLAIN:
                c["made", p] = t.made
        for k, d in g.sums.items():
            c.update({("sum", k, i): n for i, n in d.items()})
        return c

    def run(g, n):
        """n ticks; plays only what is new and jumps over what repeats"""
        end = g.tick + n
        seen = {}
        while g.tick < end:
            h = g.shape()
            if BUG != "naive" and h in seen and end - g.tick >= 2 * (g.tick - seen[h]):
                p = g.tick - seen[h]
                a, e = g.counters(), len(g.events)
                for _ in range(p):
                    g.step()
                b = g.counters()
                k = (end - g.tick) // p
                if len(g.events) == e and g.shape() == h and BUG != "blind":
                    for q, v in b.items():
                        d = v - a.get(q, 0)
                        if d and q[0] == "left":
                            k = min(k, (v - 1) // -d)
                        elif d and q[0] == "made" and g.tired and v < 200:
                            k = min(k, (199 - v) // d)
                        elif d and q[0] == "n":
                            k = min(k, (499 - p - v) // d if d > 0 else (v - p - 1) // -d) if v > p else 0
                elif BUG != "blind":
                    k = 0
                if k > 0:
                    for q, v in b.items():
                        d = (v - a.get(q, 0)) * k
                        if not d:
                            continue
                        if q[0] == "left":
                            g.left[q[1]] = v + d
                        elif q[0] == "n":
                            g.things[q[1]].n += d
                        elif q[0] == "made":
                            g.things[q[1]].made += d
                        elif q[0] == "got":
                            g.add(g.things[q[1]].got, q[2], d)
                        else:
                            g.sum(q[1], q[2], d)
                    g.tick += p * k
                seen = {}
                continue
            seen[h] = g.tick
            g.step()


def convert(g, book, text):
    """an older garden under a newer book: docs/BOOK-2.md"""
    I = {old: (a, b, new) for what, old, a, b, new in book.was if what == "item"}
    K = {old: new for what, old, a, b, new in book.was if what == "thing"}
    up = lambda n, a, b: -(-n * b // a)
    many = lambda n, i: (i, n) if i not in I else (I[i][2], up(n, *I[i][:2]))

    def some(d):
        q = {}
        for i, n in d.items():
            i, n = many(n, i)
            if i not in book.items:
                raise Bad(f"nobody knows {i}")
            g.add(q, i, n)
        return q

    def line(l, bag):
        """the state of a thing, as text, under the new book; what does not fit any more goes into bag"""
        w = l.split()
        t = old.parse(w)
        q = Thing(K.get(t.kind, t.kind), t.dir)
        q.next, q.name, q.got = t.next, t.name, dict(t.got)
        if q.kind not in PLAIN and q.kind not in book.make:
            for i, n in some(old.inside_of(t)).items():
                g.add(bag, i, n)
            return None
        if t.kind == "box" and t.n:
            q.has, q.n = many(t.n, t.has)
            some({q.has: 1})
            if q.n > 500:
                g.add(bag, q.has, q.n - 500)
                q.n = 500
        elif t.has:
            q.has = next(iter(some({t.has: 1})))
        if t.hand:
            q.hand = next(iter(some({t.hand: 1})))
        if t.kind == "picker":
            q.work = t.work
        elif q.kind in book.make:
            need = dict(book.make[q.kind][2])
            for i, n in some(t.in_).items():
                if i in need:
                    q.in_[i] = n
                else:
                    g.add(bag, i, n)
            q.work = min(t.work, book.make[q.kind][1])
        return q

    old = Garden(Book(BOOK1)).read(text)
    g.name, g.tick = old.name, old.tick
    L = {v: k for k, v in old.book.items.items()}
    g.fields = some(old.fields)
    g.map = ["".join(c if c not in L else book.items[many(1, L[c])[0]] for c in r) for r in old.map]
    g.left = {p: many(n, old.field(*p))[1] for p, n in old.left.items()}
    g.bag = some(old.bag)
    for p, t in old.things.items():
        q = line(old.line(p), g.bag)
        if q:
            g.things[p] = q
    for A, B in ((old.hist, g.hist), (old.fut, g.fut)):
        for e in A:
            new = [e[0]]
            for p, how, l in e[1:]:
                if how == "again":
                    q = line(l, {})
                    if not q:
                        continue
                    l = g.say(q)
                new.append([p, how, l])
            if len(new) > 1:
                B.append(new)
    g.sums = {}
    for a, n in g.there().items():
        g.sum("brought", a, n)
    return g


# ---- why ----
def eaten(g, item):
    return sum(t.got.get(item, 0) for t in g.things.values())


def hour(g, item, fast=(), n=14400):
    q = copy.deepcopy(g)
    q.fast = {p: 1 if q.things[p].kind != "picker" or not q.things[p].work else 0 for p in fast}
    q.run(n)
    return eaten(q, item) - eaten(g, item)


def workers(g):
    return [p for p in g.order() if g.things[p].kind == "picker" or g.things[p].kind not in PLAIN]


def why(g, item):
    """(in an hour, [(with it twice as fast, where)] best first)"""
    base = hour(g, item)
    R = [(hour(g, item, (p,)), p) for p in workers(g)]
    return base, sorted([(n, p) for n, p in R if n > base], key=lambda r: (-r[0], r[1][1], r[1][0]))


def two(g, item):
    P = workers(g)
    R = [(hour(g, item, (p, q)), p, q) for i, p in enumerate(P) for q in P[i + 1:]]
    R.sort(key=lambda r: (-r[0], r[1][1], r[1][0], r[2][1], r[2][0]))
    return R[0] if R else None
