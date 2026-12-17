"""One way to build something: chooses places, lays belts, tries it, and only then writes it down."""
import random

import plan as P
import works as W


def build(g, want, seed=1):
    B = g.book
    makes = {out[0]: k for k, (_, _, _, out) in B.make.items()}
    H = [p for p, t in g.things.items() if t.kind == "house"]
    if not H:
        return None
    house = sorted(H, key=lambda p: (p[1], p[0]))[0]
    w, h = len(g.map[0]), len(g.map)
    fields = {}
    for y in range(h):
        for x in range(w):
            f = g.field(x, y)
            if f and g.rest((x, y)) >= 200 and (x, y) not in g.things:
                fields.setdefault(f, []).append((x, y))
    R = random.Random(f"helper {seed}")
    grass = [(x, y) for y in range(1, h - 1) for x in range(1, w - 1) if g.map[y][x] == "." and (x, y) not in g.things]
    for _ in range(3000):
        p = P.Plan("", w, h)
        p.m = [list(r) for r in g.map]
        p.t = {q: g.thing_line(q) for q in g.things}
        old = set(p.t)
        p.out, p.keep, p.line, L, ok = set(), set(), {}, [], True

        def need(item, to):
            nonlocal ok
            spots = grass if item in makes else fields.get(item, [])
            if not spots:
                ok = False
                return
            for _ in range(30):
                q = R.choice(spots)
                if q in p.t:
                    continue
                d = R.choice(W.TURN)
                f = q[0] + W.DIRS[d][0], q[1] + W.DIRS[d][1]
                if 0 <= f[0] < w and 0 <= f[1] < h and p.m[f[1]][f[0]] != "#" and f not in p.t and f not in p.keep and q not in p.keep:
                    break
            else:
                ok = False
                return
            p.put(*q, makes.get(item, "picker"), d)
            p.keep.add(f)
            L.append((q, to, item))
            if item in makes:
                for i, _n in B.make[makes[item]][2]:
                    need(i, q)
        need(want, house)
        if not ok:
            continue
        R.shuffle(L)
        if not all(P.wire(p, a, b, i) for a, b, i in L):
            continue
        q = W.Garden(B).read(g.text())
        S = []
        for (x, y), l in sorted(p.t.items(), key=lambda i: (i[0][1], i[0][0])):
            if (x, y) not in old:
                k, d = l.split()[2:4]
                S.append(f"go {x} {y}\nput {k} {d}")
                q.things[(x, y)] = W.Thing(k, d)
        a = W.eaten(q, want)
        q.run(4000)
        if W.eaten(q, want) - a >= 60:
            return "\n".join(S) + "\n"
    return None
