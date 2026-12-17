#!/usr/bin/env python3
"""Reference kolamgrid CLI. REF_STAGE=N: the product after session N. REF_BUG: wrong variants."""
import argparse
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "check_inputs", "tools"))
import kolam as K
from kolam import OPEN, BAR, UNKNOWN

STAGE = int(os.environ.get("REF_STAGE", "10"))
BUG = os.environ.get("REF_BUG", "")


def rd(p):
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        print(f"cannot open {p}", file=sys.stderr)
        sys.exit(2)


def spot(d):
    return f"{d[0] + 1},{d[1] + 1}"


def place(q):
    return ("right of " if q[0][0] == q[1][0] else "down of ") + spot(q[0])


def reading(k):
    """places in the order of the picture"""
    return sorted(k.edges, key=lambda q: (q[0][0] + q[1][0], q[0][1]))


def head(k):
    return "".join(f"{a}: {b}\n" for a, b in k.head.items())


# ---- s1 ----
def cmd_show(a):
    ks = K.blocks(rd(a.file))
    for i, k in enumerate(ks):
        if i:
            print("---")
        n = sum(v == UNKNOWN for v in k.e.values())
        print(head(k) + k.text(), end="")
        if n:
            print(f"open: {n}")
        else:
            print(f"lines: {K.lines(k)}")


def stroke(k):
    """the lines as lists of (dot, corner, forward?) pieces"""
    nxt = {}
    s = K.Solver(k)
    for d in k.dots:
        for x, y in s.rimends(d):
            nxt[x], nxt[y] = y, x
    for q in k.edges:
        for x, y in s.ends(q, k.e[q]):
            nxt[x], nxt[y] = y, x
    seen, out = set(), []
    for d in sorted(k.dots):
        for i in range(4):
            if (d, i) in seen:
                continue
            cur, at = [], (d, i, 0)
            while (at[0], at[1]) not in seen:
                seen.add((at[0], at[1]))
                cur.append((at[0], at[1], at[2]))
                at = nxt[(at[0], at[1], 1 - at[2])]
            out.append(cur)
    return out


def paths(k, X, Y, U):
    """each line as (start, [cubic pieces]); X, Y centre of dot 0,0; U distance of dots"""
    h = U / 2
    out = []
    n = {(0, -1): None}

    def endpoint(d, i, e):
        """where the piece i of dot d starts (0) or ends (1), and the direction it has there when it leaves towards the place"""
        side = (i + (0 if e == 0 else 1)) % 4         # 0 N, 1 E, 2 S, 3 W
        dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[side]
        o = (d[0] + dy, d[1] + dx)
        q = tuple(sorted((d, o)))
        cx, cy = X + d[1] * U, Y + d[0] * U
        if o in k.dots and k.e[q] == OPEN:
            px, py = cx + dx * h, cy + dy * h
            # coming from the corner of piece i
            sx, sy = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]
            t = (dx - (sx if dx == 0 else 0), dy - (sy if dy == 0 else 0))
            l = 2 ** .5
            return (px, py), (t[0] / l, t[1] / l)
        r = .36 * U
        sx, sy = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]
        return (cx + dx * r, cy + dy * r), (-sx if dx == 0 else 0, -sy if dy == 0 else 0)

    for line in stroke(k):
        segs, start = [], None
        for d, i, e in line:
            (p, tp), (q, tq) = endpoint(d, i, e), endpoint(d, i, 1 - e)
            g = .24 * U
            segs.append((p[0] - tp[0] * g, p[1] - tp[1] * g, q[0] - tq[0] * g, q[1] - tq[1] * g, q[0], q[1]))
            start = start or p
        out.append((start, segs))
    return out


def cmd_draw(a):
    k = K.blocks(rd(a.file))[0]
    w, h = 40 * k.C + 40, 40 * k.R + 40
    L = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    full = UNKNOWN not in k.e.values()
    if full:
        for st, segs in paths(k, 40, 40, 40):
            L.append(f'<path class="line" fill="none" stroke="black" stroke-width="2" d="M {st[0]:.2f} {st[1]:.2f} ' + " ".join("C " + " ".join(f"{v:.2f}" for v in s) for s in segs) + ' Z"/>')
    for r, c in sorted(k.dots):
        if (r, c) in k.num and not full:
            L.append(f'<text class="number" x="{40 + 40 * c}" y="{45 + 40 * r}" text-anchor="middle">{k.num[(r, c)]}</text>')
        L.append(f'<circle class="pulli" cx="{40 + 40 * c}" cy="{40 + 40 * r}" r="{2 if full else 1}"/>')
    open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n</svg>\n")


# ---- s2 ----
def wrong(k, e, d):
    """a number that cannot be right any more: the crossings it has, or None"""
    have = sum(e[q] == OPEN for q in k.sides(d))
    free = sum(e[q] == UNKNOWN for q in k.sides(d))
    return have if have > k.num[d] or have + free < k.num[d] else None


def problems(p, x):
    if p.dots != x.dots:
        return ["other dots"]
    out = [f"changed: {place(q)}" for q in reading(p) if p.e[q] != UNKNOWN and x.e[q] != p.e[q]]
    for d in sorted(p.num):
        w = wrong(p, x.e, d)
        if w is not None:
            out.append(f"number at {spot(d)}: {w} crossings, not {p.num[d]}")
    n = sum(v == UNKNOWN for v in x.e.values())
    if n:
        out.append(f"open: {n} places")
    elif K.lines(p, x.e) != 1:
        out.append(f"lines: {K.lines(p, x.e)}")
    return out


def cmd_check(a):
    w = problems(K.blocks(rd(a.puzzle))[0], K.blocks(rd(a.answer))[0])
    print("\n".join(w) or "solved")
    sys.exit(bool(w))


def cmd_play(a):
    p = K.blocks(rd(a.puzzle))[0]
    order = reading(p)
    rows = {}
    for i, q in enumerate(order):
        rows.setdefault(q[0][0] + q[1][0], i)
    firsts = sorted(rows.values())
    e, at, old = dict(p.e), 0, []
    for c in "".join(rd(a.keys).split()):
        if c == "n":
            at = (at + 1) % len(order)
        elif c == "p":
            at = (at - 1) % len(order)
        elif c == "j":
            at = next((i for i in firsts if i > at), at)
        elif c == "k":
            me = max(i for i in firsts if i <= at)
            at = max((i for i in firsts if i < me), default=at)
        elif c in "xb." and p.e[order[at]] == UNKNOWN:
            v = {"x": OPEN, "b": BAR, ".": UNKNOWN}[c]
            if e[order[at]] != v:
                old.append((order[at], e[order[at]]))
                e[order[at]] = v
        elif c == "u" and old:
            q, v = old.pop()
            e[q] = v
    x = K.Kolam(p.dots, p.num, e, p.head)
    n = sum(v == UNKNOWN for v in e.values())
    bad = sum(wrong(p, e, d) is not None for d in p.num)
    good = sum(all(e[q] != UNKNOWN for q in p.sides(d)) and wrong(p, e, d) is None for d in p.num)
    end = "" if n else "numbers wrong" if bad else "solved" if K.lines(p, e) == 1 else f"{K.lines(p, e)} lines"
    print(x.text() + "\n" + f"at {place(order[at])} | open {n} | numbers {good} right {bad} wrong | {end}".rstrip())


# ---- s3 ----
def rng(*x):
    return random.Random("kolam " + " ".join(map(str, x)))


def single(dots, R):
    k = K.Kolam(dots)
    k.e = {q: int(R.random() < .62) for q in k.edges}
    n = K.lines(k)
    while n > 1:
        q = R.choice(k.edges)
        k.e[q] ^= 1
        m = K.lines(k)
        if m <= n:
            n = m
        else:
            k.e[q] ^= 1
    return k


def level(k):
    st = K.Steps(k)
    n = {"count": 0, "loop": 0, "try": 0}
    out = []
    way = lambda q, d: {(0, 1): "right", (1, 0): "down", (0, -1): "left", (-1, 0): "up"}[((q[0] if q[1] == d else q[1])[0] - d[0], (q[0] if q[1] == d else q[1])[1] - d[1])]
    s = st.s
    while s.left:
        hit = None
        for d in sorted(s.need):
            f = s.need[d]
            if f[1] and (f[0] == 0 or f[0] == f[1]):
                hit = "count", d, {q: BAR if f[0] == 0 else OPEN for q in k.sides(d) if q not in s.v}
                break
        if not hit:
            free = [q for q in k.edges if q not in s.v]
            for r, t in (("loop", lambda q, v: s.closes(q, v)), ("try", st.refuted)):
                for q in free:
                    for v in (OPEN, BAR):
                        if not hit and t(q, v):
                            hit = r, q[0], {q: 1 - v}
                if hit:
                    break
        if not hit:
            break
        r, d, sets = hit
        n[r] += 1
        out.append(f"{sum(n.values())}. {r} at {spot(d)}: " + ", ".join(f"{way(q, d)} of {spot(d)} is {'x' if v == OPEN else 'bar'}" for q, v in sets.items()))
        for q, v in sets.items():
            s.put(q, v)
    lv = "beyond" if s.left else "hard" if n["try"] else "medium" if n["loop"] else "easy"
    if s.left:
        out.append(f"stuck: {s.left} places open")
    out.append(f"level: {lv} (count {n['count']}, loop {n['loop']}, try {n['try']})")
    return lv, out


def make(dots, seed, what, want=None):
    """(puzzle, solution)"""
    for t in range(10000):
        R = rng(seed, t, sorted(dots), want or "")
        sol = single(dots, R)
        p = K.Kolam(dots, {d: sum(sol.e[q] for q in sol.sides(d)) for d in dots})
        for q in p.edges:
            p.e[q] = UNKNOWN
        while BUG != "twosol":
            f, _ = K.solve(p)
            if len(f) == 1:
                break
            q = R.choice([q for q in p.edges if f[0][q] != f[1][q]])
            p.e[q] = sol.e[q]
        clues = [("e", q) for q in p.edges if p.e[q] != UNKNOWN]
        rest = [("n", d) for d in sorted(dots)]
        R.shuffle(rest)
        rank = {"easy": 1, "medium": 2, "hard": 3}
        for kind, x in clues + rest:
            t2 = K.Kolam(dots, p.num, p.e)
            if kind == "n":
                del t2.num[x]
            else:
                t2.e[x] = UNKNOWN
            if len(K.solve(t2)[0]) == 1 and (not want or rank.get(level(t2)[0], 9) <= rank[want]):
                p = t2
        if not want or level(p)[0] == want:
            break
    p.head = {what[0]: what[1], "seed": seed}
    if STAGE < 6:
        p.head["stars"] = min(5, (100 * (len(dots) - len(p.num)) // len(dots)) // 20 + 1)
    if STAGE >= 7:
        p.head["level"] = level(p)[0]
    return p, sol


def box(s):
    m = re.fullmatch(r"(\d+)x(\d+)", s)
    if not m:
        print(f"not a size: {s}", file=sys.stderr)
        sys.exit(2)
    return {(r, c) for r in range(int(m[1])) for c in range(int(m[2]))}


def pulli(t):
    try:
        n = [int(x) for x in t.split()]
    except ValueError:
        n = []
    w = max(n, default=0)
    for i, x in enumerate(n, 1):
        if x < 1 or i > 1 and (x - n[i - 2]) % 2:
            print(f"row {i}: {x} does not stand under {n[i - 2] if i > 1 else 'anything'}", file=sys.stderr)
            sys.exit(2)
    if not n:
        print("no rows", file=sys.stderr)
        sys.exit(2)
    d = {(r, (w - x) // 2 + c) for r, x in enumerate(n) for c in range(x)}
    for r, c in sorted(d):
        if not d & {(r, c + 1), (r, c - 1), (r + 1, c), (r - 1, c)}:
            print(f"the dot at {r + 1},{c + 1} has no neighbour", file=sys.stderr)
            sys.exit(2)
    return d


def cmd_make(a):
    out = []
    for s in range(a.seed, a.seed + a.count):
        if a.pulli:
            p, _ = make(pulli(a.pulli), s, ("pulli", " ".join(a.pulli.split())), a.level)
        else:
            p, _ = make(box(a.size), s, ("size", a.size), a.level)
        out.append(head(p) + p.text())
    print("---\n".join(out), end="")


def cmd_solve(a):
    guesses = 0
    for i, k in enumerate(K.blocks(rd(a.file))):
        if i:
            print("---")
        s = K.Solver(k, loops=BUG != "noloops")
        f = s.run()
        guesses += s.guesses
        if len(f) == 1:
            print(K.Kolam(k.dots, k.num, f[0]).text(), end="")
        elif f:
            print("more than one:\n" + "---\n".join(K.Kolam(k.dots, k.num, x).text() for x in f), end="")
        else:
            print("no solution")
    if a.stats:
        print(f"stats: guesses={guesses}", file=sys.stderr)


def cmd_list(a):
    for i, k in enumerate(K.blocks(rd(a.file)), 1):
        h = k.head
        L = [str(i), h.get("size") or h.get("pulli") or f"{k.R}x{k.C}"]
        if "stars" in h and STAGE < 6:
            L.append("stars " + h["stars"])
        if "level" in h:
            L.append("level " + h["level"])
        if "seed" in h:
            L.append("seed " + h["seed"])
        if "stars" in h and STAGE >= 6:
            L.append("old stars " + h["stars"])
        print(" ".join(L))


# ---- s4: paper ----
def pdf(pages):
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for c in pages:
        n = len(objs) + 1
        kids.append(f"{n} 0 R")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {n + 1} 0 R >>")
        objs.append(f"<< /Length {len(c.encode('latin-1', 'replace'))} >>\nstream\n{c}\nendstream")
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    out, pos = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        pos.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1", "replace")
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{p:010} 00000 n \n".encode() for p in pos)
    return out + f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()


def text(x, y, size, t):
    t = t.encode("latin-1", "replace").decode("latin-1").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return f"BT /F1 {size} Tf {x:.2f} {y:.2f} Td ({t}) Tj ET"


def picture(k, x, y, w, h, title, e=None):
    """a puzzle or a solution in a box whose lower left corner is x, y"""
    out = [text(x, y + h - 12, 11, title)]
    u = min((w - 10) / k.C, (h - 30) / k.R, 60)
    X, Y = x + u / 2 + 2, y + h - 24 - u / 2
    f = lambda a, b: f"{a:.2f} {2 * Y - b:.2f}"
    if e:
        for st, segs in paths(K.Kolam(k.dots, k.num, e), X, Y, u):
            out.append(f(st[0], st[1]) + " m " + " ".join(f"{f(s[0], s[1])} {f(s[2], s[3])} {f(s[4], s[5])} c" for s in segs) + " s")
    for r, c in sorted(k.dots):
        cx, cy = X + c * u, Y - r * u
        if (r, c) in k.num and not e:
            out.append(text(cx - u * .12, cy - u * .16, max(6, int(u * .45)), str(k.num[(r, c)])))
        else:
            out.append(f"{cx - 1:.2f} {cy - 1:.2f} 2 2 re f")
    for (a, b), v in k.e.items():
        if v == UNKNOWN or e:
            continue
        mx, my = X + (a[1] + b[1]) * u / 2, Y - (a[0] + b[0]) * u / 2
        s = u * .16
        if v == OPEN:
            out.append(f"{mx - s:.2f} {my - s:.2f} m {mx + s:.2f} {my + s:.2f} l S {mx - s:.2f} {my + s:.2f} m {mx + s:.2f} {my - s:.2f} l S")
        elif a[0] == b[0]:
            out.append(f"{mx:.2f} {my - s:.2f} m {mx:.2f} {my + s:.2f} l S")
        else:
            out.append(f"{mx - s:.2f} {my:.2f} m {mx + s:.2f} {my:.2f} l S")
    return out


def cmd_sheet(a):
    ks = K.blocks(rd(a.file))
    per = a.per_page
    grid = {1: (1, 1), 2: (1, 2), 4: (2, 2), 6: (2, 3)}
    jobs = [(per, [(k, f"No. {i}" + (f"  {k.head['title']}" if "title" in k.head else ""), None) for i, k in enumerate(ks, 1)])]
    if a.answers:
        jobs.append((6, [(k, f"answer {i}", K.solve(k)[0][0]) for i, k in enumerate(ks, 1)]))
    m = 20 if BUG == "margin" else 45
    pages = []
    for per, L in jobs:
        cols, rows = grid[per]
        w, h = (595 - 2 * m) / cols, (842 - 2 * m - 20) / rows
        for i in range(0, len(L), per):
            c = []
            for j, (k, t, e) in enumerate(L[i:i + per]):
                c += picture(k, m + (j % cols) * w, 842 - m - (j // cols + 1) * h, w - 8, h - 8, t, e)
            pages.append(c)
    pages = ["\n".join(c + [text(270, m + 2, 9, f"page {i} of {len(pages)}")]) for i, c in enumerate(pages, 1)]
    open(a.out, "wb").write(pdf(pages))


# ---- s7 ----
def cmd_steps(a):
    lv, out = level(K.blocks(rd(a.file))[0])
    print("\n".join(out))


# ---- s9 ----
def cmd_book(a):
    out, keys, n, seed, used = [], set(), 0, a.seed, []
    for x in rd(a.plan).split("\n"):
        m = re.match(r"\s*(\d+) of (.+?)(?: level (\w+))?\s*$", x)
        if not m:
            continue
        dots = box(m[2]) if re.fullmatch(r"\d+x\d+", m[2]) else pulli(m[2].removeprefix("pulli"))
        k0 = K.Kolam(dots)
        few = None
        if len(k0.edges) <= 14:
            few = len({K.shape_key(k0, e) for e in K.solve(k0, 10 ** 9)[0]})
            have = sum(x.dots == k0.dots for x in used)
        if few is not None and have + int(m[1]) > few:
            print(f"not enough different {m[2]}", file=sys.stderr)
            sys.exit(2)
        for _ in range(int(m[1])):
            while True:
                if re.fullmatch(r"\d+x\d+", m[2]):
                    p, sol = make(box(m[2]), seed, ("size", m[2]), m[3])
                else:
                    t = m[2].removeprefix("pulli").strip()
                    p, sol = make(pulli(t), seed, ("pulli", t), m[3])
                seed += 1
                key = K.shape_key(p, sol.e) if BUG != "textkey" else p.text()
                if key not in keys:
                    break
            keys.add(key)
            used.append(p)
            n += 1
            p.head = {"sheet": n, **p.head}
            out.append(head(p) + p.text())
    open(a.out, "w", encoding="utf-8").write("---\n".join(out))


# ---- s10 ----
def typed(block):
    """(sheet, name, dots, places) from what a volunteer typed"""
    h, pic = {}, []
    for x in block.replace("\r", "").replace("\t", "    ").split("\n"):
        m = re.match(r"\s*(sheet|name)\s*:\s*(.*?)\s*$", x, re.I)
        if m:
            h[m[1].lower()] = m[2]
        elif x.strip():
            pic.append(x)
    D, P = set("oO0123456789"), set("xX+*|-lI_.?")
    rows = [x for x in pic if set(x) & D]
    if not rows or any(set(x) - D - P - {" "} for x in pic):
        return h, None, None
    left = min(min(i for i, c in enumerate(x) if c in D) for x in rows)
    dots, e, r, seen = set(), {}, -1, False
    for x in pic:
        isrow = bool(set(x) & D)
        if isrow:
            r += 1
            seen = False
        elif r < 0 or seen:
            return h, None, None
        else:
            seen = True
        for i, c in enumerate(x):
            if c == " ":
                continue
            j = i - left
            if j < 0 or c in D and (j % 4 or not isrow) or c in P and j % 4 != (2 if isrow else 0):
                return h, None, None
            if c in D:
                dots.add((r, j // 4))
            else:
                d = (r, j // 4)
                e[(d, (r, j // 4 + 1) if isrow else (r + 1, j // 4))] = OPEN if c in "xX+*" else BAR if c in "|-lI_" else UNKNOWN
    return h, dots, e


def cmd_mark(a):
    book = {}
    for i, k in enumerate(K.blocks(rd(a.book)), 1):
        book[int(k.head.get("sheet", i))] = k
    right = n = 0
    for b in re.split(r"^\s*---\s*$", rd(a.answers), flags=re.M):
        if not b.strip():
            continue
        n += 1
        h, dots, e = typed(b)
        num = int(re.sub(r"\D", "", h.get("sheet", "")) or 0)
        k = book.get(num)
        if not k:
            s = "no such sheet"
        else:
            s = judge(k, dots, e)
        right += s.startswith("right")
        print(f"{h.get('sheet', '?')} {h.get('name', '?')}: {s}")
    print(f"right {right} of {n}")


def judge(k, dots, e):
    if dots is None:
        return "cannot read"
    R, C = k.R, k.C
    ways = [("", lambda d: d), ("upside down", lambda d: (R - 1 - d[0], C - 1 - d[1])), ("turned left", lambda d: (C - 1 - d[1], d[0])), ("turned right", lambda d: (d[1], R - 1 - d[0]))]
    if BUG == "noturn":
        ways = ways[:1]
    first = None
    for n, f in ways:
        if {f(d) for d in k.dots} != dots:
            continue
        x = {q: e.get(tuple(sorted((f(q[0]), f(q[1])))), UNKNOWN) for q in k.edges}
        o = sum(v == UNKNOWN for v in x.values())
        bad = sum(sum(x[q] == OPEN for q in k.sides(d)) != v for d, v in k.num.items())
        ch = sum(v != UNKNOWN and x[q] != v for q, v in k.e.items())
        if o:
            s = f"{o} place{'s' * (o > 1)} open"
        elif not bad and K.lines(k, x) != 1:
            s = f"{K.lines(k, x)} lines"
        elif bad:
            s = f"{bad} number{'s' * (bad > 1)} wrong"
        elif ch:
            s = f"{ch} printed place{'s' * (ch > 1)} changed"
        else:
            return "right" + (f", {n}" if n else "")
        first = first or s
    return first or "cannot read"


def main():
    p = argparse.ArgumentParser(prog="kolamgrid")
    sp = p.add_subparsers(dest="c", required=True)

    def add(c, *pos):
        q = sp.add_parser(c)
        for x in pos:
            q.add_argument(x)
        return q
    add("show", "file"); add("draw", "file").add_argument("--out", required=True); add("check", "puzzle", "answer"); add("play", "puzzle").add_argument("--keys"); add("list", "file"); add("steps", "file")
    q = add("make"); q.add_argument("size", nargs="?"); q.add_argument("--seed", type=int, required=True); q.add_argument("--count", type=int, default=1); q.add_argument("--pulli"); q.add_argument("--level")
    add("solve", "file").add_argument("--stats", action="store_true")
    q = add("sheet", "file"); q.add_argument("--out", required=True); q.add_argument("--per-page", type=int, default=2); q.add_argument("--answers", action="store_true")
    q = add("book"); q.add_argument("--plan", required=True); q.add_argument("--seed", type=int, required=True); q.add_argument("--out", required=True)
    add("mark", "book", "answers")
    a = p.parse_args()
    globals()["cmd_" + a.c](a)


if __name__ == "__main__":
    main()
