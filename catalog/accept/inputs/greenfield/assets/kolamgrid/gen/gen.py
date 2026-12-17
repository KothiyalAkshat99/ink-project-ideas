#!/usr/bin/env python3
"""Builds the kolams, puzzles, books, answers and truth of kolamgrid. Seeded, standard library.
  python3 -I gen/gen.py        (from assets/kolamgrid/, about three minutes)"""
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.environ.pop("REF_BUG", None)
os.environ.pop("REF_STAGE", None)
sys.path[:0] = [HERE, os.path.join(ROOT, "check_inputs", "tools")]
import kolam as K
import kolamgrid as G
from kolam import OPEN, BAR, UNKNOWN

os.chdir(ROOT)
for d in ("truth", "samples/kolams", "samples/puzzles", "samples/typed", *(f"check_inputs/s{i}" for i in range(1, 11))):
    shutil.rmtree(d, ignore_errors=True)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(t)


def ref(*a, stage=10, rc=(0,)):
    r = subprocess.run([sys.executable, "-I", "gen/kolamgrid.py", *map(str, a)], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage)})
    assert r.returncode in rc, (a, r.returncode, r.stdout[-300:], r.stderr[-500:])
    return "\n".join(x.rstrip() for x in r.stdout.rstrip().split("\n")) + "\n" + (f"exit {r.returncode}\n" if a[0] == "check" else "")


def made(size, seed, title=None, level=None, stage=10, pulli=False):
    old, G.STAGE = G.STAGE, stage
    p, sol = G.make(G.pulli(size) if pulli else G.box(size), seed, ("pulli" if pulli else "size", size), level)
    G.STAGE = old
    if title:
        p.head = {"title": title, **p.head}
    return p, sol


def full(k, e, **head):
    return K.Kolam(k.dots, None, e, {a: b for a, b in head.items()})


def out(*ks):
    return "---\n".join(G.head(k) + k.text() for k in ks)


def kolam(dots, seed, title, lines=1):
    """a kolam with so many lines"""
    for t in range(10000):
        R = random.Random(f"{seed} {t}")
        k = G.single(dots, R)
        for _ in range(60):
            if K.lines(k) == lines:
                k.head = {"title": title}
                return k
            k.e[R.choice(k.edges)] ^= 1
    raise SystemExit("no kolam")


def cross(R, C, title):
    k = K.Kolam(G.box(f"{R}x{C}"), head={"title": title})
    k.e = {q: OPEN for q in k.edges}
    return k


# ---- s1 ----
B = G.box
put("samples/kolams/notebook.txt", out(kolam(B("3x3"), 1, "Monday"), kolam(B("4x5"), 2, "Tuesday, Amma's", 1), kolam(B("5x5"), 3, "Wednesday, something is wrong here", 3), cross(3, 4, "only crossings, small"), cross(4, 6, "only crossings, larger"),
                                       kolam(B("7x7"), 4, "Margazhi 12"), kolam(B("7x7"), 5, "Margazhi 13, I was tired", 2)))
put("check_inputs/s1/others.txt", out(cross(12, 18, "only crossings"), cross(9, 9, "square"), cross(1, 7, "a row"), kolam(B("8x11"), 6, "one"), kolam(B("8x11"), 7, "four", 4), kolam(B("10x10"), 8, "six", 6), kolam(B("2x9"), 9, "flat", 2)))
put("check_inputs/s1/one.txt", out(kolam(B("7x9"), 10, "for the wall")))
put("check_inputs/s1/three.txt", out(kolam(B("5x6"), 11, "three", 3)))
for n, f in (("notebook", "samples/kolams/notebook.txt"), ("others", "check_inputs/s1/others.txt")):
    put(f"truth/s1_{n}.txt", ref("show", f))

# ---- s2 ----
p, sol = made("3x3", 1)
arjun = K.Kolam(p.dots, p.num, p.e, {"title": "for Arjun"})
assert "1 . 2 x 1" in arjun.text()
put("samples/puzzles/arjun.txt", out(arjun))
put("check_inputs/s2/arjun-right.txt", out(full(p, sol.e)))
w = dict(sol.e)
w[((2, 1), (2, 2))] = BAR
w[((0, 0), (0, 1))] ^= 1
w[((1, 1), (2, 1))] = UNKNOWN
put("check_inputs/s2/arjun-wrong.txt", out(K.Kolam(p.dots, p.num, w)))
six, ssol = made("6x6", 42, "six by six")
six.head = {"title": "six by six"}
R = random.Random("half")
h = {q: (ssol.e[q] if R.random() < .6 else UNKNOWN) if six.e[q] == UNKNOWN else six.e[q] for q in six.edges}
for q in R.sample([q for q in six.edges if h[q] != UNKNOWN and six.e[q] == UNKNOWN], 4):
    h[q] ^= 1
put("check_inputs/s2/six.txt", out(six))
put("check_inputs/s2/six-half.txt", out(K.Kolam(six.dots, six.num, h)))
# few numbers, all right, and two lines: a puzzle nobody finished making
for s in range(1000):
    R = random.Random(f"few {s}")
    two = kolam(B("4x4"), f"few{s}", "x", 2)
    one = K.Kolam(two.dots, {d: sum(two.e[q] for q in two.sides(d)) for d in R.sample(sorted(two.dots), 5)}, head={"title": "half a puzzle"})
    if K.solve(one)[0]:
        break
put("check_inputs/s2/few.txt", out(one))
put("check_inputs/s2/few-lines.txt", out(full(two, two.e)))
for n, a, b in (("arjun-wrong", "samples/puzzles/arjun.txt", "check_inputs/s2/arjun-wrong.txt"), ("six-half", "check_inputs/s2/six.txt", "check_inputs/s2/six-half.txt"), ("few-lines", "check_inputs/s2/few.txt", "check_inputs/s2/few-lines.txt")):
    put(f"truth/s2_{n}.txt", ref("check", a, b, rc=(1,)))


def fill(p, e, only=None):
    """keys that go through the places one by one"""
    k = []
    for q in G.reading(p):
        k.append(("x" if e[q] == OPEN else "b") if e[q] != UNKNOWN else "")
        k.append("n")
    return k


put("check_inputs/s2/keys-arjun.txt", "".join(fill(p, sol.e)[:13]) + "\n" + "".join(fill(p, sol.e)[13:]) + "\n")
R = random.Random("keys")
t = "".join(fill(six, {q: ssol.e[q] if R.random() < .7 else UNKNOWN for q in six.edges}))
t += "\njjkkk xuu bjjj bx.u jjjjjjjjjjjjjj kx ppp buuu pppp x\nnnnnxnnnxnnnbnnnn jj xk"
put("check_inputs/s2/keys-six.txt", t + "\n")
put("check_inputs/s2/keys-few.txt", "".join(fill(one, two.e)) + "ppkj\n")
for n, a in (("arjun", "samples/puzzles/arjun.txt"), ("six", "check_inputs/s2/six.txt"), ("few", "check_inputs/s2/few.txt")):
    put(f"truth/s2_keys-{n}.txt", ref("play", a, "--keys", f"check_inputs/s2/keys-{n}.txt"))

# ---- s3 ----
first = [made(z, s, stage=3)[0] for z, s in (("3x3", 1), ("3x4", 2), ("3x4", 3), ("4x4", 4), ("4x4", 5), ("4x5", 6), ("4x5", 7), ("5x5", 8), ("5x5", 9), ("5x6", 10), ("5x6", 11), ("6x6", 12))]
put("samples/books/first-test.txt", out(*first))
put("check_inputs/s3/thirty.txt", out(*(K.Kolam(q.dots, q.num, q.e) for q in (made(z, 300 + i)[0] for i, z in enumerate(["3x3", "3x5", "4x4", "2x7", "5x5", "6x4"] * 5)))))
put("check_inputs/s3/two.txt", out(K.Kolam(six.dots, {d: n for i, (d, n) in enumerate(sorted(six.num.items())) if i % 2}, six.e)))
assert len(K.solve(K.blocks(open("check_inputs/s3/two.txt").read())[0])[0]) == 2
none = K.Kolam(p.dots, {**p.num, (1, 1): 4}, p.e)
assert not K.solve(none)[0]
put("check_inputs/s3/none.txt", out(none))
put("truth/s3_list.txt", ref("list", "samples/books/first-test.txt", stage=3))

# ---- s4 ----
TITLES = ["Arjun (8), again", "for Kavitha \\ 5a", "", "a hundred dots", "last one (really)"]
T = [made(z, 400 + i, t or None, stage=3)[0] for i, (z, t) in enumerate(zip(("4x4", "5x5", "3x7", "9x9", "8x4"), TITLES))]
put("check_inputs/s4/titles.txt", out(*T))
names = lambda w, n: "".join(f"{w} {i}\n" for i in range(1, n + 1))
L = lambda n: f"form=ok pages={n} a4=yes plain=yes margin=ok footers=ok\n"
put("truth/s4_first-test.txt", L(6) + names("No.", 12))
put("truth/s4_answers.txt", L(8) + names("No.", 12) + names("answer", 12))
put("truth/s4_six.txt", L(2) + names("No.", 12))


# ---- s5: puzzles too large for trying out ----
class Stop(Exception):
    pass


def capped(p, cap):
    s = K.Solver(p)
    go = s.go

    def g():
        if s.guesses > cap:
            raise Stop
        go()
    s.go = g
    try:
        return s.run(), s.guesses
    except Stop:
        return None, cap


def large(n, frac, tries):
    dots = B(f"{n}x{n}")
    R = random.Random(f"street {n}")
    sol = G.single(dots, R)
    p = K.Kolam(dots, {d: sum(sol.e[q] for q in sol.sides(d)) for d in dots}, head={"title": f"the street, {n} rows"})
    for q in p.edges:
        if R.random() < frac:
            p.e[q] = sol.e[q]
    while True:
        f, g = capped(p, 400)
        if f and len(f) == 1:
            break
        dif = [q for q in p.edges if f[0][q] != f[1][q]] if f and len(f) == 2 else [q for q in p.edges if p.e[q] == UNKNOWN]
        for q in R.sample(dif, min(len(dif), 2 if f else 8)):
            p.e[q] = sol.e[q]
    for d in R.sample(sorted(dots), tries):
        t = K.Kolam(dots, {a: b for a, b in p.num.items() if a != d}, p.e, p.head)
        f, g2 = capped(t, 800)
        if f and len(f) == 1:
            p, g = t, g2
    print("street", n, "guesses", g, flush=True)
    return p


for n, f, t in ((16, .07, 60), (20, .09, 60), (24, .11, 40)):
    put(f"samples/puzzles/street-{n}.txt", out(large(n, f, t)))
for n in (16, 24):
    put(f"truth/s5_street-{n}.txt", ref("solve", f"samples/puzzles/street-{n}.txt"))
put("check_inputs/s5/others.txt", out(*(K.Kolam(q.dots, q.num, q.e) for q in (made(z, 500 + i)[0] for i, z in enumerate(("7x7", "3x12", "6x8", "8x8", "2x14", "9x6"))))))

# ---- s6 ----
put("truth/s6_list.txt", ref("list", "samples/books/first-test.txt"))
put("truth/s6_show.txt", ref("show", "samples/books/first-test.txt"))


# ---- s7 ----
def wanted(size, seed, level, steps, **kw):
    for s in range(seed, seed + 3000):
        q, _ = made(size, s, level=None if level == "beyond" else level, **kw)
        lv, o = G.level(q)
        if lv == level and len(o) >= steps:
            return K.Kolam(q.dots, q.num, q.e)
    raise SystemExit(level)


for n, a in (("easy1", ("4x5", 700, "easy", 8)), ("medium1", ("5x5", 710, "medium", 12)), ("hard1", ("4x4", 720, "hard", 8)), ("hard2", ("5x6", 730, "hard", 14)), ("beyond1", ("6x6", 740, "beyond", 6))):
    put(f"check_inputs/s7/{n}.txt", out(wanted(*a)))
put("check_inputs/s7/diamond.txt", out(wanted("1 3 5 3 1", 750, "medium", 8, pulli=True)))

# ---- s8 ----
put("check_inputs/s8/shapes.txt", out(kolam(G.pulli("1 3 5 7 5 3 1"), 80, "1 to 7 and back"), kolam(G.pulli("1 3 3 3"), 81, "Pillaiyar"), kolam(G.pulli("5 5 1 5 5"), 82, "a bow", 2), kolam(G.pulli("2 4 6 6 4 2"), 83, "for the well", 3),
                                      K.Kolam(p.dots - {(1, 1)}, e={q: OPEN for q in K.Kolam(p.dots - {(1, 1)}).edges}, head={"title": "a hole in the middle"})))
put("truth/s8_shapes.txt", ref("show", "check_inputs/s8/shapes.txt"))
put("check_inputs/s8/wedding.txt", out(kolam(G.pulli("1 3 5 7 9 7 5 3 1"), 84, "wedding")))
put("check_inputs/s8/one-puzzle.txt", out(made("1 3 5 7 9 7 5 3 1", 85, pulli=True)[0]))

# ---- s9 ----
put("check_inputs/s9/thousand.plan", "350 of 3x4\n300 of 4x4\n200 of 4x5\n150 of 5x5\n")
put("check_inputs/s9/small.plan", "25 of 3x3\n60 of 3x4\n45 of 2x5\n")
put("check_inputs/s9/too-many.plan", "20 of 3x4\n50 of 3x3\n")
put("check_inputs/s9/mixed.plan", "10 of pulli 1 3 5 3 1\n10 of 4x4 level medium\n15 of 2x5\n10 of pulli 1 3 3 3 level easy\n")

# ---- s10 ----
book, answers = [], []
for i, (z, pu) in enumerate([("3x4", 0)] * 8 + [("4x4", 0)] * 8 + [("1 3 5 3 1", 1)] * 4, 1):
    q, s = made(z, 900 + i, pulli=bool(pu))
    q.head = {"sheet": i, **q.head}
    book.append(q)
    answers.append(s)
put("check_inputs/s10/book.txt", out(*book))
ways = {"": lambda k, d: d, "half": lambda k, d: (k.R - 1 - d[0], k.C - 1 - d[1]), "left": lambda k, d: (k.C - 1 - d[1], d[0]), "right": lambda k, d: (d[1], k.R - 1 - d[0])}
WH = {"x": "xX+*", "|": "|lI", "-": "-_", ".": ".? "}


def typed(R, i, name, e, way="", push=0, gaps=0, drop=False, digits=False, head=0):
    """the picture as somebody types it"""
    k = book[i - 1]
    f = ways[way]
    t = K.Kolam({f(k, d) for d in k.dots}, {f(k, d): n for d, n in k.num.items()} if digits else None, {tuple(sorted((f(k, a), f(k, b)))): v for (a, b), v in e.items()})
    style = {c: R.choice(v) for c, v in WH.items()}
    o = R.choice("oO0")
    L = []
    for x in t.text().rstrip("\n").split("\n"):
        x = "".join(o if c == "o" else (style[c] if R.random() < .8 else R.choice(WH[c])) if c in style else c for c in x).rstrip()
        if drop and not x.strip():
            continue
        L.append(" " * push + x)
        if gaps and R.random() < gaps:
            L.append("")
    H = [f"sheet: {i}", f"name: {name}"], [f"Name : {name}", f"Sheet : {i}"], [f"  SHEET:{i}", f"  Name:{name}  "]
    return "\n".join(H[head] + L) + "\n"


def spoil(R, i, e, kind):
    """a solution with something wrong"""
    k, free = book[i - 1], [q for q in book[i - 1].edges if book[i - 1].e[q] == UNKNOWN]
    e = dict(e)
    if kind.startswith("open"):
        for q in R.sample(free, int(kind[4:])):
            e[q] = UNKNOWN
    elif kind.startswith("flip"):
        for q in R.sample(free, int(kind[4:])):
            e[q] ^= 1
    elif kind == "lines":
        num = [d for d in k.num]
        for _ in range(100000):
            x = {q: R.choice((OPEN, BAR)) for q in k.edges} if len(k.edges) < 18 else dict(e)
            for q in R.sample(free, R.randint(2, 6)):
                x[q] ^= 1
            if all(sum(x[q] for q in k.sides(d)) == k.num[d] for d in num) and all(k.e[q] in (UNKNOWN, x[q]) for q in k.edges) and K.lines(k, x) > 1:
                return x
        raise SystemExit("lines")
    elif kind == "given":
        for q in k.edges:
            if k.e[q] != UNKNOWN:
                for q2 in k.edges:
                    x = {**e, q: e[q] ^ 1, q2: e[q2] ^ (q2 != q)}
                    if q2 != q and all(sum(x[z] for z in k.sides(d)) == n for d, n in k.num.items()) and K.lines(k, x) == 1:
                        return x
        return None
    return e


def canspoil(i, kind):
    try:
        return spoil(random.Random(1), i, answers[i - 1].e, kind) is not None
    except SystemExit:
        return False


NAMES = ["Kavitha", "Arun", "Priya", "Murugan", "Divya", "Karthik", "Lakshmi S.", "Lakshmi R.", "Anbu", "Selvam", "Meena", "Ibrahim", "Fathima", "Joseph", "Revathi", "Senthil"]


def klass(f, seed, rows):
    R = random.Random(seed)
    L = []
    for n, (i, kind, kw) in zip(R.sample(NAMES, len(rows)), rows):
        if i > len(book):
            t = typed(R, 1, n, answers[0].e).replace("sheet: 1\n", f"sheet: {i}\n")
        elif kind == "mess":
            t = f"sheet: {i}\nname: {n}\nthe paper was wet, I cannot see anything\n"
        else:
            t = typed(R, i, n, spoil(R, i, answers[i - 1].e, kind), **kw)
        L.append(t)
    put(f, "---\n".join(L))


lin = [i for i in range(1, 17) if canspoil(i, "lines")]
giv = [i for i in range(1, 21) if canspoil(i, "given")]
print("with several lines:", lin, "with a printed place changed:", giv)
klass("samples/typed/class-5a.txt", 1, [(1, "", {}), (2, "", dict(push=3)), (3, "open2", {}), (4, "flip1", dict(gaps=.5)), (5, "", dict(digits=True, gaps=.4)), (9, "", dict(head=1)), (10, "flip3", {}), (lin[0], "lines", {}), (31, "", {}), (6, "mess", {})])
klass("check_inputs/s10/class-5b.txt", 2, [(7, "", dict(push=9, gaps=.7, head=2)), (8, "open1", dict(push=2)), (11, "", dict(push=1, digits=True, head=1)), (12, "flip1", dict(push=5)), (lin[-1], "lines", dict(gaps=.5)), (17, "", dict(push=4, drop=True)), (18, "open4", dict(drop=True, gaps=.3)),
                                           (giv[0], "given", dict(push=2)), (14, "mess", {}), (2, "open9", dict(push=6)), (40, "", {})])
klass("samples/typed/class-6.txt", 3, [(13, "", dict(way="half")), (1, "", dict(way="left")), (2, "", dict(way="right")), (14, "", {}), (15, "flip2", dict(way="")), (3, "open1", dict(way="left")), (19, "", dict(way="half", drop=True))])
klass("check_inputs/s10/class-7.txt", 4, [(4, "", dict(way="right", push=3, gaps=.4)), (5, "", dict(way="left", digits=True, head=1)), (6, "", dict(way="half", digits=True)), (16, "", dict(way="left", push=7)), (12, "", dict(way="right")), (20, "", dict(way="left", drop=True)), (7, "flip1", dict(way="left")),
                                          (8, "open3", dict(way="right")), (9, "open2", dict(way="left")), (lin[0], "lines", dict(way="half")), (10, "flip2", {})])
for n, f in (("class-5a", "samples/typed"), ("class-5b", "check_inputs/s10"), ("class-6", "samples/typed"), ("class-7", "check_inputs/s10")):
    put(f"truth/s10_{n}.txt", ref("mark", "check_inputs/s10/book.txt", f"{f}/{n}.txt"))
put("samples/books/returned.txt", open("check_inputs/s10/book.txt", encoding="utf-8").read())
print("ok")
