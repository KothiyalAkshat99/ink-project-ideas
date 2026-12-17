#!/usr/bin/env python3
"""A tiny second opinion for tilewright: reads puzzles and certificates on its own and believes nothing. usage: tcheck.py PROGRAM WHAT ...
solve FILE yes/no [WORDS..] | prove FILE yes/no MAXSTEPS [WORDS..] | list FILE | alone TILECHECK.C | stop FILE ALL DIFFERENT EVERY [WORKERS,..] | same FILE WORKERS,.. | play FILE KEYS [old] | convert FILE KEYS | nearest FILE K [--hole R,C ..] | holes FILE. Prints `fine` or what is wrong."""
import os, re, subprocess, sys
from functools import cmp_to_key
sys.dont_write_bytecode = True; sys.setrecursionlimit(100000)
class Puzzle:
    def __init__(s, path):
        s.grid, s.tiles, s.path, shape, cur = "square", [], path, [], None   # tile: [name, count, noflip, cells]
        for l in open(path, encoding="utf-8").read().split("\n"):
            w = l.split()
            if w and w[0][0] == ";": continue
            if not w: cur = None
            elif w[0] == "grid": s.grid = w[1]
            elif w[0] == "tile": cur = []; s.tiles.append([w[1], next((10 ** 9 if x == "any" else int(x) for x in w[2:] if x != "noflip"), 1), "noflip" in w, cur]); row = 0
            elif w[0] == "shape": cur = shape; row = 0
            else: cur += [(row, c) for c, x in enumerate(l) if x == "#"]; row += 1
        s.shape = shape; s.rows = 1 + max(r for r, _ in shape); s.cols = 1 + max(c for _, c in shape); s.cells = {x: i for i, x in enumerate(sorted(shape))}; s.n = len(shape); s.over = not any(t[2] for t in s.tiles); k = 0; s.places = []
        for t, (_, _, nf, cells) in enumerate(s.tiles): s.places.append(sorted({p for g in s.moves(cells, not nf) for p in [tuple(sorted(s.cells[x] for x in g))]}))
        s.sym = sorted({tuple(s.cells[y] for y in g) for g in s.moves(sorted(shape), s.over, True)}); s.name = {t[0]: i for i, t in enumerate(s.tiles)}; s.at = sorted(shape)
    def xy(s, r, c):   # middle of a cell in the plane, as whole numbers of two independent lengths
        if s.grid == "square": return 2 * r, 2 * c
        if s.grid == "hex": return 3 * r, c
        return 3 * r + (1 if (r + c) % 2 else 2), c   # a triangle's middle, in thirds of its height
    def moves(s, cells, over, order=False):   # every turned copy that lies in the shape
        back = {s.xy(*x): x for x in s.shape}; P = [s.xy(*x) for x in cells]; out = []
        if s.grid == "square": T = [((0, 1), (-1, 0))]; F = ((1, 0), (0, -1)); one = 4
        else: one = 6   # height h in units of 1/sqrt 3 of the width: 60 degrees: (h, w) -> ((h + 3w)/2 ..) with the scale of the grid
        def turn(p):
            if s.grid == "square": return p[1], -p[0]
            h, w = p; return (h + 3 * w) / 2, (w - h) / 2
        def hexscale(p): return p
        for f in range(2 if over else 1):
            Q = [(h, -w) if f else (h, w) for h, w in P]
            for _ in range(one):
                for b in back:
                    d = b[0] - Q[0][0], b[1] - Q[0][1]; g = [back.get((h + d[0], w + d[1])) for h, w in Q]
                    if None not in g: out.append(tuple(g))
                Q = [turn(q) for q in Q]
        return out
def cellno(Z, t):
    m = re.fullmatch(r"([1-9]\d*),([1-9]\d*)", t); return Z.cells.get((int(m[1]) - 1, int(m[2]) - 1)) if m else None
def covering(Z, L, holes=()):   # lines `F 1,2 1,3`; "" if all is right
    left = [t[1] for t in Z.tiles]; full = set(holes)
    for l in L:
        w = l.split(" "); t = Z.name.get(w[0]); c = [cellno(Z, x) for x in w[1:]]
        if t is None or None in c or tuple(c) not in Z.places[t]: return f"`{l}` is no placement of a tile"
        if left[t] < 1 or full & set(c): return f"`{l}`: no such tile is left, or a cell is covered twice"
        left[t] -= 1; full |= set(c)
    return "" if len(full) == Z.n else f"{Z.n - len(full)} cells are not covered"
def picture(Z, L, empty="_"):
    d = [["."] * Z.cols for _ in range(Z.rows)]
    for r, c in Z.shape: d[r][c] = empty
    for l in L:
        for x in l.split(" ")[1:]: r, c = Z.at[cellno(Z, x)]; d[r][c] = l[0]
    return ["".join(r) for r in d]
def judge(Z, text):   # (True/False/None, steps, what is wrong)
    L = text.split("\n"); L = L[:-1] if L[-1] == "" else L
    if L[:1] == ["yes"]: w = covering(Z, L[1:]); return (None if w else True), 0, w
    if L[:1] != ["no"]: return None, 0, "line 1"
    i = 1; col = {}
    while i < len(L) and L[i].startswith("colouring "):
        _, n, m = L[i].split(" "); D = L[i + 1:i + 1 + Z.rows]; w = [0] * Z.n; k = 0
        for r, l in enumerate(D):
            for c, x in enumerate(l):
                if x not in ". ":
                    if (r, c) not in Z.cells: return None, 0, f"line {i + 2 + r}"
                    w[Z.cells[r, c]] = int(x, 36); k += 1
        if k != Z.n or not 1 <= int(m) <= 1000: return None, 0, f"line {i + 1}"
        col[n] = int(m), w; i += 1 + Z.rows
    P = [(t, p, sum(1 << c for c in p)) for t, q in enumerate(Z.places) for p in q]; on = [[] for _ in range(Z.n)]; [on[c].append((t, m)) for t, p, m in P for c in p]; FULL = (1 << Z.n) - 1; done = []; first = i
    pt = [[(sum(1 << c for c in p), p) for p in q] for q in Z.places]; size = [len(t[3]) for t in Z.tiles]
    def colour(m, w, full, left):
        e = [c for c in range(Z.n) if not full >> c & 1]; n = len(e); want = sum(w[c] for c in e) % m; M = (1 << m) - 1; can = [0] * (n + 1); can[0] = 1
        for t, q in enumerate(pt):
            if left[t] < 1: continue
            v = {sum(w[c] for c in p) % m for b, p in q if not b & full}; k = size[t]
            if not v: continue
            for _ in range(min(left[t], n // k)):
                old = can[:]
                for a in range(n - k, -1, -1):
                    x = old[a]
                    if x:
                        for d in v: can[a + k] |= (x << d | x >> (m - d)) & M
                if can == old: break
        return not can[n] >> want & 1
    todo = [(0, tuple(t[1] for t in Z.tiles), None)]   # a stack: situations, and markers for finished steps
    while todo:
        full, left, end = todo.pop()
        if end is not None: done[end] = (full, left); continue
        if full == FULL: return None, 0, f"line {i}: this way covers everything"
        if i >= len(L): return None, 0, f"line {i + 1}: there has to be more"
        w = L[i].split(" "); i += 1; me = len(done); done.append(None); bad = (None, 0, f"line {i}: `{L[i - 1][:60]}`")
        if w[0] == "cell" and len(w) == 2:
            c = cellno(Z, w[1])
            if c is None or full >> c & 1: return bad
            todo.append((full, left, me)); ways = [(full | m, left[:t] + (left[t] - 1,) + left[t + 1:], None) for t, m in on[c] if left[t] > 0 and not m & full]; todo += ways[::-1]; continue
        if w[0] == "colour" and len(w) == 2 and w[1] in col and colour(*col[w[1]], full, left): done[me] = (full, left); continue
        if w[0] == "seen" and len(w) == 2 and w[1].isdigit() and 1 <= int(w[1]) <= me and done[int(w[1]) - 1]:
            f2, l2 = done[int(w[1]) - 1]
            if l2 == left and any(all((f2 >> g[c] & 1) == (full >> c & 1) for c in range(Z.n)) for g in Z.sym): done[me] = (full, left); continue
        return bad
    if i != len(L): return None, 0, f"line {i + 1}: nothing should be here"
    return False, len(L) - first, ""
def run(P, *w, env=None): return subprocess.run([P, *map(str, w)], capture_output=True, text=True, env=dict(os.environ, **(env or {})))
def solve(P, f, yes, *w):
    r = run(P, "solve", f, *w); L = r.stdout.split("\n")[:-1]; Z = Puzzle(f)
    if yes == "no": return "fine" if (L, r.returncode) == (["cannot be covered"], 1) else f"says {L[:3]} with {r.returncode}; {r.stderr[-200:]}"
    if L[:1] != ["covered"] or r.returncode: return f"says {L[:3]} with {r.returncode}; {r.stderr[-200:]}"
    T = L[1 + Z.rows:]; return covering(Z, T) or ("fine" if L[1:1 + Z.rows] == picture(Z, T) else "the drawing is not what the lines say")
def prove(P, f, yes, most, *w):
    if os.path.exists("my.cert"): os.remove("my.cert")
    r = run(P, "prove", f, "--out", "my.cert", *w); Z = Puzzle(f)
    if r.returncode or r.stdout != ("covered\n" if yes == "yes" else "cannot be covered\n"): return f"says {r.stdout!r} with {r.returncode}; {r.stderr[-200:]}"
    a, n, e = judge(Z, open("my.cert").read())
    if a is None or a != (yes == "yes"): return "the certificate is wrong: " + e
    return "fine" if n <= int(most) else f"{n} steps, more than {most}"
def list_(P, f):
    r = run(P, "count", f, "--list"); Z = Puzzle(f); H, *B = r.stdout.rstrip("\n").split("\n\n"); H = H.split("\n"); seen = set(); tot = 0
    if len(H) != 2 or H[1] != f"{len(B)} different": return f"says {H}, {len(B)} are listed"
    for b in B:
        L = b.split("\n"); e = covering(Z, L)
        if e: return e
        fam = {tuple(sorted((l[0], tuple(sorted(g[cellno(Z, x)] for x in l.split(" ")[1:]))) for l in L)) for g in Z.sym}
        if fam & seen: return "two that are listed are not different"
        seen |= fam
    return "fine" if H[0] == f"{len(seen)} covering" + "s" * (len(seen) != 1) else f"says {H[0]}, the families have {len(seen)}"
def alone(P, f):
    s = open(f, encoding="utf-8").read(); n = s.count("\n")
    if n > 600: return f"{n} lines"
    if re.search(r'#\s*include\s*"', s) or max(map(len, s.split("\n"))) > 2000: return "it takes something from the rest"
    r = subprocess.run(["cc", "-O2", "-o", "only-this", f, "-lm"], capture_output=True, text=True); return "fine" if r.returncode == 0 else r.stderr[-300:]
def stop(P, f, a, d, every, *workers):
    W = workers[0].split(",") if workers else [""]; st = "my.state"; base = run(P, "count", f, "--stats"); n0 = int(re.search(r"nodes=(\d+)", base.stderr)[1]); want = f"{a} coverings\n{d} different\n"; now = kills = 0; e = {"TILEWRIGHT_EVERY": every}; here = set(os.listdir("."))
    if base.stdout != want: return f"without interruption: {base.stdout!r}"
    while True:   # killed at the first, second, ... seventh moment, again and again
        w = W[kills % len(W)]; r = run(P, "count", f, "--state", st, "--stats", *(["--workers", w] if w else []), env={**e, "TILEWRIGHT_STOP": str(1 + kills % 7)})
        if r.returncode == 0: break
        if "stats" in r.stderr or r.stdout: return f"killed, and it says {r.stdout!r} {r.stderr[-200:]!r}"
        if r.returncode not in (137, -9): return f"after {kills} kills: exit code {r.returncode}, {r.stderr[-200:]!r}"
        kills += 1
        if kills > 400: return "after 400 kills it is not finished"
    m = re.search(r"stats: nodes=(\d+) now=(\d+)", r.stderr)
    if r.stdout != want: return f"after {kills} kills: {r.stdout!r}, true is {want!r}"
    if kills < 5: return f"only {kills} kills, it does not save"
    if not m or int(m[1]) != n0: return f"nodes={m and m[1]}, without interruption {n0}"
    if int(m[2]) > n0 / 2: return f"the last run has done {m[2]} of {n0} nodes again"
    r = run(P, "count", f, "--state", st, "--stats"); m = re.search(r"now=(\d+)", r.stderr)
    if r.stdout != want or int(m[1]) > n0 / 50: return f"finished, and the same command again: {r.stdout!r}, now={m[1]}"
    x = set(os.listdir(".")) - here - {st}; return f"left lying around: {sorted(x)}" if x else "fine"
def broken(P, f, other):
    r = run(P, "count", f, "--state", "my.state"); s = open("my.state", "rb").read()
    for what, t, g in (("another puzzle", s, other), ("cut off", s[:len(s) * 2 // 3], f), ("a changed digit", (lambda i: s[:i] + (b"3" if s[i:i + 1] != b"3" else b"4") + s[i + 1:])(next(i for i in range(len(s) // 2, len(s)) if s[i:i + 1].isdigit() or i == len(s) - 1)), f)):
        open("bad.state", "wb").write(t); q = run(P, "count", g, "--state", "bad.state")
        if q.returncode != 2 or q.stdout or not q.stderr.startswith("bad.state"): return f"{what}: exit code {q.returncode}, {q.stdout!r} {q.stderr[-200:]!r}"
        if open("bad.state", "rb").read() != t: return f"{what}: the file was changed"
    return "fine" if run(P, "count", f, "--state", "my.state").stdout == r.stdout else "the good one does not work any more"
def same(P, f, W):
    o = []
    for w in W.split(","):
        c = run(P, "count", f, "--stats", "--workers", w); s = run(P, "solve", f, "--workers", w); p = run(P, "prove", f, "--out", "w.cert", "--workers", w); n = re.search(r"nodes=(\d+)", c.stderr)
        if c.returncode or s.returncode > 1 or p.returncode or not n: return f"{w} workers: {c.returncode} {s.returncode} {p.returncode} {(c.stderr + s.stderr + p.stderr)[-200:]!r}"
        o.append((c.stdout, n[1], s.stdout, open("w.cert").read()))
        for x, y, what in zip(o[0], o[-1], ("count", "nodes", "covering", "certificate")):
            if x != y: return f"{w} workers: another {what} than with {W.split(',')[0]}: {y[:80]!r}"
    a, _, e = judge(Puzzle(f), o[0][3]); return "fine" if a is not None else "the certificate is wrong: " + e
# ---- can it be finished
def can(Z, full, left, memo=None, good=None):
    memo = {} if memo is None else memo; P = [[sum(1 << c for c in p) for p in q] for q in Z.places]; on = [[(t, m) for t, q in enumerate(P) for m in q if m >> c & 1] for c in range(Z.n)]; FULL = (1 << Z.n) - 1
    def go(full, left):
        if full == FULL: return True
        k = full, left
        if k in memo: return False
        best = None
        for c in range(Z.n):
            if not full >> c & 1:
                w = [(t, m) for t, m in on[c] if left[t] > 0 and not m & full]
                if best is None or len(w) < len(best):
                    best = w
                    if not w: break
        for t, m in best:
            if go(full | m, left[:t] + (left[t] - 1,) + left[t + 1:]): return True
        memo[k] = 1; return False
    return go(full, left)
def game(Z, K, old):   # screens, and the keys without hint
    laid = []; left = [t[1] for t in Z.tiles]; held = None; memo = {}; out = []; nk = []; bits = lambda p: sum(1 << c for c in p); full = lambda: sum(bits(p) for _, p in laid)
    def box(h): return min(r for r, _ in h), min(c for _, c in h), max(r for r, _ in h), max(c for _, c in h)
    def put(h, r, c): a, b, d, e = box(h); r -= max(0, r + d - a - Z.rows + 1); c -= max(0, c + e - b - Z.cols + 1); r, c = max(r, 0), max(c, 0); return [(x - a + r, y - b + c) for x, y in h]
    def draw():
        d = [[" "] * Z.cols for _ in range(Z.rows)]
        for r, c in Z.shape: d[r][c] = "_"
        for t, p in laid:
            for i in p: r, c = Z.at[i]; d[r][c] = Z.tiles[t][0]
        for r, c in (held or (0, []))[1]: d[r][c] = "*"
        f = full(); s = "finished" if f == (1 << Z.n) - 1 else "can be finished" if can(Z, f, tuple(left), memo) else "cannot be finished"; l = [n[0] + ("*" if k > 10 ** 8 else str(k) if k > 1 else "") for n, k in zip(Z.tiles, left) if k > 0]
        out.extend([*("".join(r).rstrip() for r in d), "holding " + (Z.tiles[held[0]][0] if held else "nothing"), " ".join(["left:"] + l), s, "---"])
    def lay(t, p): laid.append((t, p)); left[t] -= 1
    draw()
    for k in K:
        w = k.split(); nk.append(k)
        if not w: continue
        if w[0] == "quit": nk += K[len(nk):]; break
        if w[0] == "take":
            t = Z.name.get(w[1])
            if t is not None and left[t] > 0: held = t, put(Z.tiles[t][3], 0, 0)
        elif w[0] in ("left", "right", "up", "down") and held:
            h = [(r + (w[0] == "down") - (w[0] == "up"), c + (w[0] == "right") - (w[0] == "left")) for r, c in held[1]]; b = box(h)
            if b[0] >= 0 and b[1] >= 0 and b[2] < Z.rows and b[3] < Z.cols: held = held[0], h
        elif w[0] in ("turn", "flip") and held: b = box(held[1]); held = held[0], put([(c, -r) if w[0] == "turn" else (r, -c) for r, c in held[1]], b[0], b[1])
        elif w[0] == "put" and held:
            p = tuple(sorted(Z.cells.get(x, -1) for x in held[1]))
            if p[0] >= 0 and not bits(p) & full() and p in Z.places[held[0]]: lay(held[0], p); held = None
        elif w[0] == "drop": held = None
        elif w[0] == "back" and laid: t, _ = laid.pop(); left[t] += 1
        elif w[0] == "lay":
            held = None; t = Z.name.get(w[1]); p = tuple(sorted(-1 if (c := cellno(Z, x)) is None else c for x in w[2:]))
            if t is not None and left[t] > 0 and p in Z.places[t] and not bits(p) & full(): lay(t, p)
        elif w[0] == "hint":
            held = None; nk[-1] = "drop"; f = full(); c = next((c for c in range(Z.n) if not f >> c & 1), None)
            if c is not None:
                for t, q in enumerate(Z.places):
                    for p in q:
                        if c in p and left[t] > 0 and not bits(p) & f and nk[-1] == "drop":
                            left[t] -= 1; ok = can(Z, f | bits(p), tuple(left), memo); left[t] += 1
                            if ok: lay(t, p); nk[-1] = " ".join(["lay", Z.tiles[t][0]] + [f"{Z.at[i][0] + 1},{Z.at[i][1] + 1}" for i in p])
        draw()
    return "\n".join(out) + "\n", nk
def play(P, f, keys, *old):
    Z = Puzzle(f); K = open(keys).read().split("\n"); w, _ = game(Z, K, bool(old)); r = run(P, "play", f, "--keys", keys, "--dump", "d.txt")
    if r.returncode == 2 and "hint is gone" in r.stderr and "hint" in K: return "hint is gone"
    if r.returncode: return f"play ends with {r.returncode}: {r.stderr[-200:]}"
    a, b = open("d.txt").read().split("---\n"), w.split("---\n")
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y: return f"screen {i + 1} (after `{(['start'] + [k for k in K if k.strip()] + ['end'])[i]}`) is\n{x}and should be\n{y}"
    return "fine" if len(a) == len(b) else f"{len(a) - 1} screens, {len(b) - 1} are right"
def convert(P, f, keys):
    Z = Puzzle(f); K = open(keys).read().split("\n"); w, nk = game(Z, K, True); q = run(P, "play", f, "--keys", keys, "--dump", "none.txt")
    if q.returncode != 2 or os.path.exists("none.txt") or not q.stderr.startswith(f"{keys}:{K.index('hint') + 1}: hint is gone"): return f"a game with hint: {q.returncode} {q.stderr[-200:]!r}"
    r = run(P, "convert", f, keys); n = K.count("hint")
    if r.returncode or r.stdout != f"{n} hints\n": return f"convert: {r.returncode} {r.stdout!r} {r.stderr[-200:]!r}"
    g = open(keys).read().split("\n")
    if [x for x, k in zip(g, K) if k != "hint"] != [k for k in K if k != "hint"] or len([x for x in g if x]) != len([x for x in K if x]): return "other lines were changed"
    run(P, "play", f, "--keys", keys, "--dump", "d.txt"); return "fine" if os.path.exists("d.txt") and open("d.txt").read() == w else "the screens are not the same as before"
def nearest(P, f, k, *w):
    k = int(k); Z = Puzzle(f); r = run(P, "nearest", f, *w); L = r.stdout.split("\n")[:-1]; hole = {cellno(Z, x) for x in w if "," in x}; head = "covered" if not k else f"{k} cell{' stays' if k == 1 else 's stay'} empty"
    if r.returncode or L[:1] != [head]: return f"says {L[:1]} with {r.returncode}, true is {head}; {r.stderr[-200:]}"
    T = L[1 + Z.rows:]; full = {cellno(Z, x) for l in T for x in l.split(" ")[1:]}; empty = set(range(Z.n)) - full
    if len(empty) != k + len(hole) or not hole <= empty: return f"{len(empty)} cells are empty"
    return covering(Z, T, empty) or ("fine" if L[1:1 + Z.rows] == picture(Z, T) else "the drawing is not what the lines say")
def holes(P, f):
    Z = Puzzle(f); left = tuple(t[1] for t in Z.tiles); m = {}; o = "".join("o" if can(Z, 1 << c, left, m) else "x" for c in range(Z.n)); d = [["."] * Z.cols for _ in range(Z.rows)]
    for (r, c), x in zip(Z.at, o): d[r][c] = x
    w = "\n".join(map("".join, d)) + "\n"; r = run(P, "nearest", f, "--holes"); return "fine" if r.stdout == w and r.returncode == 0 else f"says\n{r.stdout}{r.stderr[-200:]}true is\n{w}"
if __name__ == "__main__": P, w, *a = sys.argv[1:]; print(globals()[{"list": "list_"}.get(w, w)](P, *a))
