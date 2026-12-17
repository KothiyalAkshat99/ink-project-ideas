"""Kolams as letters (docs/KOLAM.md), their lines, and judges. Standard library only.
  kolam.py unique FILE...            every puzzle of the files: how many solutions (0, 1, 2 = more than one)
  kolam.py answers PUZZLES ANSWERS   are these the solutions
  kolam.py made FILE                 and is every clue needed (docs/MAKE.md)
  kolam.py two PUZZLE OUTPUT         the two solutions `solve` shows
  kolam.py svg FILE KOLAM            does the drawing show this kolam
  kolam.py path PUZZLE PATH          does every step of a solving path hold (docs/STEPS.md)
  kolam.py book FILE N               N puzzles, each with one solution, all different under turning and mirroring"""
import re
import sys
import xml.etree.ElementTree as ET

OPEN, BAR, UNKNOWN = 1, 0, -1


class Kolam:
    """dots: set of (row, column); num: {dot: 0..4}; e: {edge: OPEN|BAR|UNKNOWN}; an edge is (dot, dot) left-right or up-down"""

    def __init__(self, dots, num=None, e=None, head=None):
        self.dots, self.num, self.head = frozenset(dots), dict(num or {}), dict(head or {})
        self.edges = sorted(((r, c), (r + a, c + b)) for r, c in self.dots for a, b in ((0, 1), (1, 0)) if (r + a, c + b) in self.dots)
        self.e = {k: UNKNOWN for k in self.edges}
        self.e.update(e or {})
        self.R = max(r for r, c in self.dots) + 1
        self.C = max(c for r, c in self.dots) + 1

    def sides(self, d):
        r, c = d
        for k in ((d, (r, c + 1)), (d, (r + 1, c)), ((r, c - 1), d), ((r - 1, c), d)):
            if k in self.e:
                yield k

    def text(self):
        out = []
        for r in range(self.R):
            a = b = ""
            for c in range(self.C):
                d = (r, c)
                a += (str(self.num[d]) if d in self.num else "o") if d in self.dots else " "
                k = (d, (r, c + 1))
                a += " " + ({OPEN: "x", BAR: "|", UNKNOWN: "."}[self.e[k]] if k in self.e else " ") + " "
                k = (d, (r + 1, c))
                b += ({OPEN: "x", BAR: "-", UNKNOWN: "."}[self.e[k]] if k in self.e else " ") + "   "
            out.append(a.rstrip())
            if r < self.R - 1:
                out.append(b.rstrip())
        return "\n".join(out) + "\n"


def parse(block):
    """one kolam or puzzle: `key: value` lines, then the picture"""
    head, pic = {}, []
    for x in block.split("\n"):
        m = re.match(r"([a-z]+): ?(.*)$", x)
        if m and not pic:
            head[m[1]] = m[2].strip()
        elif x.strip() or pic:
            pic.append(x)
    while pic and not pic[-1].strip():
        pic.pop()
    dots, num, e = set(), {}, {}
    for i, x in enumerate(pic):
        for j, ch in enumerate(x):
            if ch == " ":
                continue
            if i % 2 == 0 and j % 4 == 0:
                d = (i // 2, j // 4)
                dots.add(d)
                if ch.isdigit():
                    num[d] = int(ch)
                elif ch != "o":
                    raise ValueError(f"line {i + 1}: {ch!r} where a dot should be")
            elif i % 2 == 0 and j % 4 == 2:
                d = (i // 2, j // 4)
                e[(d, (d[0], d[1] + 1))] = {"x": OPEN, "|": BAR, ".": UNKNOWN}[ch]
            elif i % 2 == 1 and j % 4 == 0:
                d = (i // 2, j // 4)
                e[(d, (d[0] + 1, d[1]))] = {"x": OPEN, "-": BAR, ".": UNKNOWN}[ch]
            else:
                raise ValueError(f"line {i + 1}: {ch!r} between the places")
    return Kolam(dots, num, e, head)


def blocks(text):
    return [parse(b) for b in re.split(r"^---$", text.replace("\r\n", "\n"), flags=re.M) if b.strip()]


# the line goes round a dot in four pieces, one per corner: 0 NE, 1 SE, 2 SW, 3 NW. At each side two ends meet two others.
def joins(k, v):
    """for an edge and what it is: the pairs of corner pieces that continue into each other"""
    a, b = k
    if a[0] == b[0]:        # left-right: a's NE and SE, b's NW and SW
        return (((a, 0), (b, 2)), ((a, 1), (b, 3))) if v == OPEN else (((a, 0), (a, 1)), ((b, 3), (b, 2)))
    return (((a, 1), (b, 3)), ((a, 2), (b, 0))) if v == OPEN else (((a, 1), (a, 2)), ((b, 0), (b, 3)))       # a above b: a's SE and SW, b's NE and NW


def rim(k, d):
    """sides of a dot where no dot is: the line turns round"""
    r, c = d
    for q, (i, j) in (((r, c + 1), (0, 1)), ((r + 1, c), (1, 2)), ((r, c - 1), (2, 3)), ((r - 1, c), (3, 0))):
        if q not in k.dots:
            yield (d, i), (d, j)


def lines(k, e=None):
    """number of closed lines of a finished kolam"""
    e = k.e if e is None else e
    up = {}

    def f(x):
        while up.setdefault(x, x) != x:
            up[x] = up[up[x]]
            x = up[x]
        return x
    for d in k.dots:
        for i in range(4):
            f((d, i))
        for a, b in rim(k, d):
            up[f(a)] = f(b)
    for q in k.edges:
        for a, b in joins(q, e[q]):
            up[f(a)] = f(b)
    return len({f(x) for x in list(up)})


class Solver:
    """numbers, small loops, trying out; counts the guesses"""

    def __init__(self, k, limit=2, loops=True, numbers=True):
        self.k, self.limit, self.use = k, limit, (numbers, loops)
        self.guesses = 0
        self.near = 1
        self.found = []

    def run(self):
        k = self.k
        # ends of open strands: each corner piece has two ends; we keep for every strand end its other end
        self.end = {}
        self.n_un = 0
        self.v = {}
        for d in k.dots:
            for i in range(4):
                self.end[(d, i, 0)] = (d, i, 1)     # 0: towards the clockwise-earlier side, 1: the later one
                self.end[(d, i, 1)] = (d, i, 0)
        self.need = {d: [n, sum(1 for _ in k.sides(d))] for d, n in k.num.items()}     # still open ones, still unknown sides
        self.trail = []
        self.left = len(k.edges)
        ok = all(self.join(a, b, last=False) for d in k.dots for a, b in self.rimends(d)) if k.edges else False
        todo = [(q, v) for q, v in k.e.items() if v != UNKNOWN]
        for q, v in todo:
            ok = ok and (self.v.get(q) == v or q not in self.v and self.put(q, v))
        if ok:
            self.go()
        return self.found

    # side order round a dot: N between NW(3) and NE(0); E between 0 and 1; S 1 and 2; W 2 and 3. Piece i lies after side i and before side i+1.
    def rimends(self, d):
        r, c = d
        for s, q in enumerate(((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1))):
            if q not in self.k.dots:
                yield (d, (s + 3) % 4, 1), (d, s, 0)

    def ends(self, q, v):
        a, b = q
        if a[0] == b[0]:
            A, A2, B, B2 = (a, 0, 1), (a, 1, 0), (b, 2, 1), (b, 3, 0)       # a's east side, b's west side
        else:
            A, A2, B, B2 = (a, 1, 1), (a, 2, 0), (b, 3, 1), (b, 0, 0)       # a's south, b's north
        return ((A, B), (A2, B2)) if v == OPEN else ((A, A2), (B, B2))

    def join(self, x, y, last):
        """two ends become one line; False when a loop closes too early"""
        ex, ey = self.end[x], self.end[y]
        if ex == y:
            self.trail.append(("loop",))
            return last
        self.trail.append((ex, self.end[ex], ey, self.end[ey]))
        self.end[ex], self.end[ey] = ey, ex
        return True

    def put(self, q, v):
        self.v[q] = v
        self.left -= 1
        self.trail.append(q)
        bad = False
        for d in q:
            if d in self.need:
                n = self.need[d]
                n[0] -= v
                n[1] -= 1
                bad |= n[0] < 0 or n[0] > n[1]
        if bad and (self.use[0] or self.left == 0):
            return False
        (a, b), (c, d) = self.ends(q, v)
        fin = self.left == 0
        if not self.join(a, b, last=False):
            return False if self.use[1] or fin else True
        return self.join(c, d, last=fin) or not (self.use[1] or fin)

    def undo(self, n):
        while len(self.trail) > n:
            t = self.trail.pop()
            if t == ("loop",):
                continue
            if len(t) == 4:
                self.end[t[0]], self.end[t[2]] = t[1], t[3]
                continue
            v = self.v.pop(t)
            self.left += 1
            for d in t:
                if d in self.need:
                    self.need[d][0] += v
                    self.need[d][1] += 1

    def closes(self, q, v):
        if self.left == 1:
            n = len(self.trail)
            ok = self.put(q, v)
            self.undo(n)
            return not ok
        (a, b), (c, d) = self.ends(q, v)
        if self.end[a] == b or self.end[c] == d:
            return True
        return False

    def spread(self):
        """what must be, until nothing more must; False on a contradiction"""
        while True:
            did = False
            if self.use[0]:
                for d, n in self.need.items():
                    if n[1] and (n[0] == 0 or n[0] == n[1]):
                        for q in self.k.sides(d):
                            if q not in self.v:
                                did = True
                                if not self.put(q, BAR if n[0] == 0 else OPEN):
                                    return False
            if self.use[1] and not did:
                for q in self.k.edges:
                    if q not in self.v:
                        a, b = self.closes(q, OPEN), self.closes(q, BAR)
                        if a and b:
                            return False
                        if a or b:
                            did = True
                            if not self.put(q, BAR if a else OPEN):
                                return False
            if not did:
                return True

    def go(self):
        if not self.spread():
            return
        if self.left == 0:
            if self.use[1] or lines(self.k, self.v) == 1:
                self.found.append(dict(self.v))
            return
        # the tightest dot; among equals the one nearest to the first dot that is not finished, so that mistakes show early
        best = None
        for d, n in self.need.items():
            if n[1]:
                w = (n[1] + (d[0] + d[1]) * self.near, d[0] + d[1], d)
                if best is None or w < best:
                    best = w
        free = [q for q in (self.k.sides(best[2]) if best else self.k.edges) if q not in self.v]
        q = free[0]
        for v in (OPEN, BAR):
            self.guesses += 1
            n = len(self.trail)
            if self.put(q, v):
                self.go()
            self.undo(n)
            if len(self.found) >= self.limit:
                return


def solve(k, limit=2):
    s = Solver(k, limit)
    return s.run(), s.guesses


def turns(k):
    """the eight (or fewer) ways to turn and mirror, as maps of dots"""
    R, C = k.R, k.C
    for m in range(8):
        def f(d, m=m):
            r, c = d
            h, w = R, C
            if m & 4:
                c = w - 1 - c
            for _ in range(m & 3):
                r, c, h, w = c, h - 1 - r, w, h
            return r, c
        yield f


def shape_key(k, e):
    """the same for a solved kolam however it is turned or mirrored"""
    out = []
    for f in turns(k):
        out.append((sorted(map(f, k.dots)), sorted(tuple(sorted((f(a), f(b)))) for (a, b), v in e.items() if v == OPEN)))
    return repr(min(out))


# ---- a drawing ----
def flat(path):
    """closed pieces of an SVG path as lists of points; only M L C Z"""
    t = re.findall(r"[A-Za-z]|-?\d+\.?\d*(?:e-?\d+)?", path)
    out, cur, i, cmd = [], [], 0, ""
    closed = True
    while i < len(t):
        if t[i].isalpha():
            cmd = t[i]
            i += 1
            if cmd not in "MLCZ":
                raise ValueError(f"{cmd} in a path")
            if cmd == "Z":
                out.append(cur)
                cur = []
                continue
        n = {"M": 2, "L": 2, "C": 6}[cmd]
        v = list(map(float, t[i:i + n]))
        i += n
        if cmd == "M":
            closed = closed and not cur
            cur = [tuple(v)]
            cmd = "L"
        elif cmd == "L":
            p = cur[-1]
            cur += [(p[0] + (v[0] - p[0]) * s / 12, p[1] + (v[1] - p[1]) * s / 12) for s in range(1, 13)]
        else:
            p = cur[-1]
            for s in range(1, 25):
                u = s / 24
                cur.append(tuple((1 - u) ** 3 * p[j] + 3 * (1 - u) ** 2 * u * v[j] + 3 * (1 - u) * u * u * v[2 + j] + u ** 3 * v[4 + j] for j in (0, 1)))
    if cur:
        closed = False
    return out, closed


def judge_svg(path, k):
    root = ET.parse(path).getroot()
    tag = lambda e: e.tag.split("}")[-1]
    dots = {(round(float(e.get("cx"))), round(float(e.get("cy")))) for e in root.iter() if tag(e) == "circle" and "pulli" in (e.get("class") or "").split()}
    want = {(40 + 40 * c, 40 + 40 * r) for r, c in k.dots}
    ps = [e.get("d") for e in root.iter() if tag(e) == "path" and "line" in (e.get("class") or "").split()]
    n, closed, pts = 0, True, []
    for d in ps:
        a, ok = flat(d)
        n += len(a)
        closed &= ok and all(abs(x[0][0] - x[-1][0]) < 1 and abs(x[0][1] - x[-1][1]) < 1 for x in a)
        pts += a
    bad = 0
    for (a, b), v in k.e.items():
        mx, my = 20 + 20 * (a[1] + b[1]) + 20, 20 + 20 * (a[0] + b[0]) + 20
        through = 0
        close = 99.0
        for p in pts:
            ds = [((x - mx) ** 2 + (y - my) ** 2) ** .5 for x, y in p]
            close = min(close, min(ds))
            inside = [x < 1.5 for x in ds]
            through += sum(1 for i in range(len(inside)) if inside[i] and not inside[i - 1])
        bad += through != 2 if v == OPEN else close < 3
    return f"dots={'ok' if dots == want else 'wrong'} lines={n} closed={'yes' if closed else 'no'} places_wrong={bad}"


# ---- a path of human steps ----
def judge_path(k, path):
    """docs/STEPS.md"""
    sol, _ = solve(k)
    if len(sol) != 1:
        return "puzzle has not one solution"
    sol = sol[0]
    st = Steps(k)
    bad, n, hard = [], 0, 0
    for no, x in enumerate(path, 1):
        m = re.match(r"(\d+)\. (\w+) at (\d+),(\d+): (.+)$", x)
        if not m:
            continue
        n += 1
        rule, sets = m[2], {}
        for w in m[5].split(", "):
            q = re.match(r"(right|down|left|up) of (\d+),(\d+) is (x|bar)$", w.strip())
            if not q:
                bad.append(f"line {no}: cannot read {w}")
                continue
            r, c = int(q[2]) - 1, int(q[3]) - 1
            o = {"right": (r, c + 1), "down": (r + 1, c), "left": (r, c - 1), "up": (r - 1, c)}[q[1]]
            sets[tuple(sorted(((r, c), o)))] = OPEN if q[4] == "x" else BAR
        lv = {"count": 1, "loop": 2, "try": 3}.get(rule)
        if lv is None or not sets:
            bad.append(f"line {no}: no such rule")
            break
        d = (int(m[3]) - 1, int(m[4]) - 1)
        for low in range(1, lv):
            if st.any(low):
                bad.append(f"line {no}: an easier step was there")
                break
        for q, v in sets.items():
            if q not in k.e or q in st.s.v or sol.get(q) != v or not st.holds(lv, d, q, v):
                bad.append(f"line {no}: does not follow")
                break
        if bad:
            break
        for q, v in sets.items():
            if q not in st.s.v:
                st.s.put(q, v)
        hard = max(hard, lv)
    done = st.s.left == 0
    return f"steps={'ok' if not bad else bad[0]} finished={'yes' if done else 'no'} hardest={['none', 'count', 'loop', 'try'][hard]}"


class Steps:
    """the three rules of docs/STEPS.md on a puzzle"""

    def __init__(self, k):
        self.k = k
        self.s = s = Solver(k)
        s.go = lambda: None
        s.run()

    def holds(self, lv, d, q, v):
        s = self.s
        if d not in q:
            return False
        if lv == 1:
            n = s.need.get(d)
            return bool(n) and (n[0] == 0 and v == BAR or n[0] == n[1] and v == OPEN)
        if lv == 2:
            return s.closes(q, 1 - v)
        return self.refuted(q, 1 - v)

    def refuted(self, q, v):
        """v put there, then rules 1 and 2 as long as they go: does it break"""
        s = self.s
        n = len(s.trail)
        ok = s.put(q, v) and s.spread()
        s.undo(n)
        return not ok

    def any(self, lv):
        s = self.s
        if lv == 1:
            return any(n[1] and (n[0] == 0 or n[0] == n[1]) for n in s.need.values())
        free = [q for q in self.k.edges if q not in s.v]
        if lv == 2:
            return any(s.closes(q, v) for q in free for v in (0, 1))
        return any(self.refuted(q, v) for q in free for v in (0, 1))


def minimal(k):
    """every clue is needed"""
    for d in list(k.num):
        n = {x: v for x, v in k.num.items() if x != d}
        if len(solve(Kolam(k.dots, n, k.e))[0]) < 2:
            return False
    for q, v in k.e.items():
        if v != UNKNOWN and len(solve(Kolam(k.dots, k.num, {**k.e, q: UNKNOWN}))[0]) < 2:
            return False
    return True


def main():
    a = sys.argv[1:]
    rd = lambda p: open(p, encoding="utf-8").read()
    if a[0] == "unique":
        for p in a[1:]:
            print(" ".join(str(len(solve(k)[0])) for k in blocks(rd(p))))
    elif a[0] == "made":
        P = blocks(rd(a[1]))
        ok = [len(solve(k)[0]) == 1 for k in P]
        print(f"puzzles={len(P)} one_solution={sum(ok)} no_clue_too_many={sum(o and minimal(k) for o, k in zip(ok, P))} different={len({k.text() for k in P})} sizes={','.join(sorted({f'{k.R}x{k.C}' for k in P}))}")
    elif a[0] == "two":
        # what `solve` says about a puzzle with several solutions: two different ones that both hold
        k = blocks(rd(a[1]))[0]
        t = rd(a[2])
        t = t.split("more than one:", 1)[1] if "more than one:" in t else ""
        X = blocks(t)
        good = sum(x.dots == k.dots and all(v == UNKNOWN or x.e[q] == v for q, v in k.e.items()) and UNKNOWN not in x.e.values() and all(sum(x.e[q] for q in k.sides(d)) == n for d, n in k.num.items()) and lines(k, x.e) == 1 for x in X)
        print(f"shown={len(X)} hold={good} different={len({str(sorted(x.e.items())) for x in X})}")
    elif a[0] == "answers":
        P, A = blocks(rd(a[1])), blocks(rd(a[2]))
        good = 0
        for k, x in zip(P, A):
            s = solve(k)[0]
            good += len(s) == 1 and x.dots == k.dots and x.e == s[0]
        print(f"puzzles={len(P)} answers={len(A)} right={good}")
    elif a[0] == "svg":
        print(judge_svg(a[1], blocks(rd(a[2]))[0]))
    elif a[0] == "path":
        print(judge_path(blocks(rd(a[1]))[0], rd(a[2]).split("\n")))
    elif a[0] == "book":
        P = blocks(rd(a[1]))
        keys, one, marks = set(), 0, 0
        for k in P:
            s = solve(k)[0]
            one += len(s) == 1
            if s:
                keys.add(shape_key(k, s[0]))
        print(f"sheets={len(P)} unique={one} different={len(keys)}")


if __name__ == "__main__":
    main()
