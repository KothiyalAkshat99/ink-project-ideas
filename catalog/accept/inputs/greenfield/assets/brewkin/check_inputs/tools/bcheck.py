#!/usr/bin/env python3
"""A second laboratory for brewkin: its own reader, an implicit method of order five (Radau), Gillespie, whole-number balances. It knows nothing of the product. usage: bcheck.py PROGRAM WHAT ...
table REL ABS FILE WORDS.. | stats STEPS RATES FILE WORDS.. | sweep FILE UNTIL SET,.. SHOW,.. (in both `_` is a space, `;` stands between) | balance FILE | screen FILE KEYS [names] | why FILE UNTIL PRODUCT | drivers FILE UNTIL PRODUCT | steady FILE stable/unstable/swings/no | kept FILE. Prints `fine` or what is wrong."""
import math, re, subprocess, sys
from fractions import Fraction as Q
from math import gcd, sqrt
sys.dont_write_bytecode = True
TU = {"s": 1, "ms": Q(1, 1000), "min": 60, "h": 3600}; AU = {"M": 1, "mM": Q(1, 10 ** 3), "uM": Q(1, 10 ** 6), "nM": Q(1, 10 ** 9)}
class Net:
    def __init__(s, path, inner=False):
        s.names, s.c0, s.rx, s.t, s.a, s.path, s.sets = [], {}, [], "s", "M", path, []; note = lambda n: n in s.names or s.names.append(n)
        for ln, l in enumerate(open(path, encoding="utf-8"), 1):
            w = l.split("#")[0].split()
            if not w: continue
            if w[0] == "time": s.t = w[1]; continue
            if w[0] == "amount": s.a = w[1]; continue
            if w[0] == "use":
                o = Net(path[:path.rfind("/") + 1] + w[1], True); f = AU[o.a] / Q(AU[s.a])
                for L, R, k, _, n in o.rx: s.rx.append((L, R, float(Q(k) * f ** (1 - sum(L.values())) * TU[s.t] / TU[o.t]), ln, n)); [note(x) for x in [*L, *R]]
                continue
            if len(w) == 3 and w[1] == "=": note(w[0]); s.c0[w[0]] = float(w[2]); s.sets.append(w[0]); continue
            name = w.pop(0)[:-1] if w[0].endswith(":") and w[0] != ":" else None; i = w.index(":"); ks = list(map(float, w[i + 1:])); ar = "<->" if "<->" in w else "->"; j = w.index(ar)
            def side(t):
                o = {}; n = 1
                for x in t:
                    if x == "+" or x == "nothing": continue
                    if x.isdigit(): n = int(x); continue
                    o[x] = o.get(x, 0) + n; n = 1; note(x)
                return o
            L, R = side(w[:j]), side(w[j + 1:i]); s.rx.append((L, R, ks[0], ln, name))
            if ar == "<->": s.rx.append((R, L, ks[1], ln, name and name + "'"))
        s.n = len(s.names); s.prep()
    def prep(s):
        ix = {n: i for i, n in enumerate(s.names)}; s.r = [(k, [(ix[a], m) for a, m in L.items()], [(ix[a], d) for a in dict.fromkeys([*L, *R]) if (d := R.get(a, 0) - L.get(a, 0))]) for L, R, k, _, _ in s.rx]; s.y0 = [s.c0.get(a, 0.0) for a in s.names]
    def label(s, i): ln = s.rx[i][3]; return s.rx[i][4] or f"line {ln}" + ("'" if i and s.rx[i - 1][3] == ln and s.rx[i - 1][0] == s.rx[i][1] and s.rx[i - 1][1] == s.rx[i][0] else "")
    def rates(s, y):
        o = []
        for k, L, _ in s.r:
            for i, m in L: k *= y[i] ** m
            o.append(k)
        return o
    def f(s, y):
        d = [0.0] * len(y)
        for v, (_, _, D) in zip(s.rates(y), s.r):
            for i, m in D: d[i] += m * v
        return d
    def jac(s, y):
        n = s.n; J = [[0.0] * n for _ in range(n)]
        for k, L, D in s.r:
            for i, m in L:
                v = k * m * y[i] ** (m - 1)
                for j, q in L:
                    if j != i: v *= y[j] ** q
                for a, d in D: J[a][i] += d * v
        return J
W6 = sqrt(6); RA = [[(88 - 7 * W6) / 360, (296 - 169 * W6) / 1800, (-2 + 3 * W6) / 225], [(296 + 169 * W6) / 1800, (88 + 7 * W6) / 360, (-2 - 3 * W6) / 225], [(16 - W6) / 36, (16 + W6) / 36, 1 / 9]]
def lu(M):
    n = len(M); p = list(range(n))
    for c in range(n):
        b = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[b] = M[b], M[c]; p[c], p[b] = p[b], p[c]; rc = M[c]; d = 1 / rc[c]; nz = [j for j in range(c + 1, n) if rc[j]]
        for r in range(c + 1, n):
            if M[r][c]:
                f = M[r][c] = M[r][c] * d; rr = M[r]
                for j in nz: rr[j] -= f * rc[j]
    return M, p
def solve(F, b):
    M, p = F; n = len(M); x = [b[i] for i in p]
    for i in range(n): r = M[i]; x[i] -= sum(r[j] * x[j] for j in range(i) if r[j])
    for i in range(n - 1, -1, -1): r = M[i]; x[i] = (x[i] - sum(r[j] * x[j] for j in range(i + 1, n) if r[j])) / r[i]
    return x
def radau(sy, y, h, tol):   # one step or None
    n = len(y); J = sy.jac(y); F = lu([[(a == b and i == j) - h * RA[a][b] * J[i][j] for b in range(3) for j in range(n)] for a in range(3) for i in range(n)]); z = [0.0] * 3 * n; last = None
    for it in range(12):
        fs = [sy.f([u + v for u, v in zip(y, z[a * n:a * n + n])]) for a in range(3)]; d = solve(F, [h * sum(RA[a][b] * fs[b][i] for b in range(3)) - z[a * n + i] for a in range(3) for i in range(n)]); z = [u + v for u, v in zip(z, d)]; e = max(abs(v) / (tol * (abs(y[i % n]) + abs(z[i])) * .01 + 1e-18) for i, v in enumerate(d))
        if e < 1 or last is not None and last < 30 and e > last * .3: return [u + v for u, v in zip(y, z[2 * n:])]
        if last is not None and e > last * 2 or e != e: return None
        last = e
    return None
def steps(sy, y, T, tol=1e-8, floor=1e-13):   # yields (t, y, h, ynew)
    t = 0.0; h = min(T, 1e-3 / (1e-9 + max([abs(a) / (abs(b) + 1e-6) for a, b in zip(sy.f(y), y)] + [0])))
    while t < T:
        if t + h > T * (1 - 1e-14): h = T - t
        a = radau(sy, y, h, tol); b = a and radau(sy, y, h / 2, tol); b = b and radau(sy, b, h / 2, tol)
        if not b: h /= 4; continue
        e = max(abs(u - v) / 31 / (tol * max(abs(u), abs(w)) + floor) for u, v, w in zip(a, b, y))
        if e <= 1: yield t, y, h, b; t = T if t + h >= T * (1 - 1e-14) else t + h; y = b
        h *= min(6, max(.2, .9 * (e + 1e-12) ** (-1 / 6)))
def at(sy, y, ts, tol=1e-8):
    o = []; t = 0.0
    for T in ts:
        if T > t:
            for _, _, _, y in steps(sy, y, T - t, tol): pass
            t = T
        o.append(y)
    return o
def inside(sy, y, h, g, tol):   # bisection: the part of h after which g changes its sign
    s = g(y) > 0; lo, hi = 0.0, h
    for _ in range(45):
        m = (lo + hi) / 2
        if (g(radau(sy, y, m, tol)) > 0) == s: lo = m
        else: hi = m
    return hi, radau(sy, y, hi, tol)
def events(sy, T, shows):
    best = {}; cross = {}; y = sy.y0; first = {i: (0.0, y[i]) for i in range(sy.n)}
    for t, a, h, b in steps(sy, y, T, 1e-8):
        fa, fb = sy.f(a), sy.f(b)
        for w in shows:
            i = sy.names.index(w[1])
            if w[0] in ("max", "time"):
                c = [(t + h, b[i])]
                if fa[i] > 0 > fb[i]: d, z = inside(sy, a, h, lambda v: sy.f(v)[i], 1e-8); c.append((t + d, z[i]))
                for x in c:
                    if x[1] > first[i][1] * (1 + 1e-12): first[i] = x
            if w[0] == "at" and tuple(w) not in cross and (a[i] - float(w[2])) * (b[i] - float(w[2])) <= 0: cross[tuple(w)] = t + inside(sy, a, h, lambda v: v[i] - float(w[2]), 1e-8)[0]
        y = b
    return [first[sy.names.index(w[1])][w[0] == "max"] if w[0] in ("max", "time") else cross.get(tuple(w)) if w[0] == "at" else y[sy.names.index(w[1])] for w in shows]
class Rng:
    def __init__(s, v): s.s = v % 2 ** 64
    def u(s): K = 2 ** 64 - 1; s.s = s.s + 0x9E3779B97F4A7C15 & K; z = s.s; z = (z ^ z >> 30) * 0xBF58476D1CE4E5B9 & K; z = (z ^ z >> 27) * 0x94D049BB133111EB & K; z ^= z >> 31; return ((z >> 11) + 1) / 2 ** 53
def one(net, T, seed, r):
    g = Rng(seed * 1000003 + r); x = [int(v) for v in net.y0]; t = 0.0
    while True:
        p = []; a = 0.0
        for k, L, _ in net.r:
            c = 1
            for i, m in L: c *= math.comb(x[i], m)
            a += k * c; p.append(a)
        if a == 0: return
        t += -math.log(g.u()) / a
        if t > T: return
        v = g.u() * a; j = next(j for j, q in enumerate(p) if q >= v)
        for i, d in net.r[j][2]: x[i] += d
        yield t, j, x
def random(net, T, every, runs, seed):
    ts = [i * every for i in range(int(T / every + 1e-9) + 1)]; S = [[0] * net.n for _ in ts]; V = [[0] * net.n for _ in ts]
    for r in range(runs):
        k = 0; x = [int(v) for v in net.y0]
        def put(k, x):
            for i, v in enumerate(x): S[k][i] += v; V[k][i] += v * v
        for t, _, y in one(net, T, seed, r):
            while ts[k] < t: put(k, x); k += 1
            x = y[:]
        while k < len(ts): put(k, x); k += 1
    six = lambda q: f"{int(q * 10 ** 6 + Q(1, 2)) // 10 ** 6}.{int(q * 10 ** 6 + Q(1, 2)) % 10 ** 6:06d}"
    return "\t".join(["t"] + [x for n in net.names for x in (n, n + " var")]) + "\n" + "".join("\t".join(["%g" % t] + [x for i in range(net.n) for x in (six(Q(a[i], runs)), six((b[i] - Q(a[i] ** 2, runs)) / (runs - 1)))]) + "\n" for t, a, b in zip(ts, S, V))
# ---- balances
def atoms(f):
    ch = 0
    if "^" in f: f, c = f.split("^"); ch = (int(c[:-1]) if c[:-1] else 1) * (1 if c[-1] == "+" else -1)
    tot = {"charge": ch} if ch else {}
    if f == "e": return tot
    for part in f.split("*"):
        m = re.match(r"\d+", part); k = int(m[0]) if m else 1; st = [{}]
        for x, y, z, w in re.findall(r"([A-Z][a-z]?)(\d*)|([(\[])|[)\]](\d*)", part[len(m[0]) if m else 0:]):
            if x: st[-1][x] = st[-1].get(x, 0) + int(y or 1)
            elif z: st.append({})
            else:
                d = st.pop()
                for a, n in d.items(): st[-1][a] = st[-1].get(a, 0) + n * int(w or 1)
        for a, n in st[0].items(): tot[a] = tot.get(a, 0) + k * n
    return tot
def rank(M):
    M = [list(map(Q, r)) for r in M]; r = 0
    for c in range(len(M[0]) if M else 0):
        p = next((i for i in range(r, len(M)) if M[i][c]), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        for i in range(r + 1, len(M)):
            if M[i][c]: f = M[i][c] / M[r][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r
def sides(l): return [[x.strip() for x in re.split(r"\s\+\s", s)] for s in l.split(" = ")]
def equation(P, f):
    r = subprocess.run([P, "balance", f], capture_output=True, text=True); out = r.stdout.splitlines(); k = 0; bad = 0
    for ln, l in enumerate(open(f, encoding="utf-8"), 1):
        l, _, want = l.partition("#"); l = l.strip(); want = want.strip()
        if not l: continue
        if want == "?":
            bad = 1
            if f"{f}:{ln}: " not in r.stderr: return f"line {ln} is no equation, and nothing is said: {r.stderr[-200:]}"
            continue
        L, R = sides(l); S = L + R; at = [atoms(x) for x in S]; el = sorted({a for x in at for a in x}); M = [[x.get(e, 0) * (1 if i < len(L) else -1) for i, x in enumerate(at)] for e in el]; free = len(S) - rank(M)
        def check(t):
            a, b = sides(t); v = [0] * len(S)
            for k2, (s, names) in enumerate(((a, L), (b, R))):
                for x in s:
                    m = re.fullmatch(r"(?:([1-9]\d*) )?(\S+)", x)
                    if not m or m[2] not in names or m[1] == "1": return None, f"`{x}` in `{t}`"
                    v[names.index(m[2]) + (len(L) if k2 else 0)] = int(m[1] or 1)
            if any(sum(c * x for c, x in zip(row, v)) for row in M): return None, f"`{t}` does not balance"
            if gcd(*v) != 1: return None, f"`{t}` has a common divisor"
            return v, ""
        if k >= len(out): return f"nothing for `{l}`; {r.stderr[-300:]}"
        o = out[k]; k += 1
        if want.startswith("no"):
            if o != "cannot be balanced": return f"`{l}`: {o}"
            continue
        if free == 1:
            v, e = check(o) if " = " in o else (None, o)
            if not v or min(v) < 1: return f"`{l}`: {e or o}"
            continue
        if o != f"{free} independent balances:": return f"`{l}`: `{o}`, there are {free} independent balances"
        V = []
        for t in out[k:k + free]:
            v, e = check(t[2:]) if t.startswith("  ") and " = " in t else (None, t)
            if not v: return f"`{l}`: {e}"
            V.append(v)
        k += free
        if rank(V) != free: return f"`{l}`: the {free} balances are not independent"
    if k != len(out): return f"too many lines: {out[k:]}"
    if r.returncode != bad: return f"exit code {r.returncode}"
    return "fine"
def run(P, *w): return subprocess.run([P, *map(str, w)], capture_output=True, text=True)
E6 = r"-?\d\.\d{6}e[+-]\d\d"
def near(a, b, rel, ab): return abs(a - b) <= max(rel * abs(b), ab)
def table(P, rel, ab, f, *w):
    r = run(P, "run", f, *w); rel, ab = float(rel), float(ab)
    if r.returncode: return f"run ends with {r.returncode}: {r.stderr[-200:]}"
    net = Net(f); o = dict(zip(w[::2], w[1::2])); T = float(o["--until"]); ts = [float(x) for x in o["--at"].split(",")] if "--at" in o else [i * float(o["--every"]) for i in range(int(T / float(o["--every"]) + 1e-9) + 1)]; L = [l.split("\t") for l in r.stdout.splitlines()]; Y = at(net, net.y0, ts); ft = fa = 1.0
    if "--in" in o: a, b = o["--in"].split(","); ft = float(TU[net.t] / Q(TU[a])); fa = float(AU[net.a] / Q(AU[b]))
    if not L or L[0] != ["t"] + net.names: return f"first line {L[:1]}"
    if len(L) != len(ts) + 1: return f"{len(L) - 1} lines, {len(ts)} times"
    for l, t, y in zip(L[1:], ts, Y):
        if len(l) != net.n + 1 or not all(re.fullmatch(E6, x) for x in l) or not near(float(l[0]), t * ft, 1e-6, 1e-12): return f"line {l}"
        for x, v, n in zip(l[1:], y, net.names):
            if not near(float(x), v * fa, rel, ab * fa): return f"{n} at {t}: {x}, true is {v * fa:.6e}"
            if v > -1e-12 and x.startswith("-"): return f"{n} at {t} is below 0: {x}"
    return "fine"
def stats(P, S, R, f, *w):
    r = run(P, "run", f, *w, "--stats"); m = re.search(r"stats: steps=(\d+) rates=(\d+)", r.stderr)
    if r.returncode or not m: return f"no stats: {r.returncode} {r.stderr[-200:]}"
    s, a = int(m[1]), int(m[2]); return "fine" if 10 <= s <= int(S) and s <= a <= int(R) else f"steps={s} rates={a}"
def sweep(P, f, T, sets, shows):
    sets = [x.replace("_", " ") for x in sets.split(";")]; shows = [x.replace("_", " ") for x in shows.split(";")]; r = run(P, "sweep", f, "--until", T, *[x for s in sets for x in ("--set", s)], *[x for s in shows for x in ("--show", s)])
    if r.returncode == 2 and " is gone, name the reaction" in r.stderr: return "k is gone"
    if r.returncode: return f"sweep ends with {r.returncode}: {r.stderr[-200:]}"
    L = [l.split("\t") for l in r.stdout.splitlines()]; net = Net(f); V = []
    for s in sets:
        n, v = s.split("=")
        if "/" in v: a, b, k = re.fullmatch(r"(.*)\.\.(.*)/(\d+\+?)", v).groups(); a, b = float(a), float(b); q = k.endswith("+"); k = int(k.strip("+")); V.append((n, [a + (b - a) * i / (k - 1) if q else a * (b / a) ** (i / (k - 1)) for i in range(k)]))
        else: V.append((n, list(map(float, v.split(",")))))
    if not L or L[0] != [n for n, _ in V] + shows: return f"first line {L[:1]}"
    C = [[]]
    for _, v in V: C = [c + [x] for c in C for x in v]
    if len(L) != len(C) + 1: return f"{len(L) - 1} lines, {len(C)} are right"
    for l, c in zip(L[1:], C):
        net = Net(f)
        for (n, _), x in zip(V, c):
            j = int(n[1:]) - 1 if re.fullmatch(r"k\d+", n) else next((j for j in range(len(net.rx)) if net.rx[j][4] == n), None)
            if j is not None and n not in net.names: net.rx[j] = (*net.rx[j][:2], x, *net.rx[j][3:])
            else: net.c0[n] = x
        net.prep(); w = events(net, float(T), [s.split() for s in shows])
        for x, y in zip(l, c):
            if not near(float(x), y, 1e-4, 0): return f"{l}: {y} should stand there"
        for s, x, y in zip(shows, l[len(c):], w):
            if (x == "-") != (y is None) or x != "-" and not near(float(x), y, 1e-3 if s[:4] != "time" else 3e-3, 1e-9): return f"{c}: {s} is {x}, true is {y}"
    return "fine"
def screen(P, f, keys, names=""):
    r = run(P, "try", f, "--keys", keys, "--dump", "dump.txt")
    if r.returncode: return f"try ends with {r.returncode}: {r.stderr[-200:]}"
    D = open("dump.txt").read(); K = [k for k in open(keys).read().split("\n") if k]; K = K[:K.index("quit")] if "quit" in K else K; D = D.split("---\n"); net = Net(f); T = 40.0; pick = 0; hid = set(); home = [k for k in (x[2] for x in net.rx)] + [net.c0[n] for n in net.sets]; now = home[:]; m = len(net.rx)
    if len(D) != len(K) + 2 or D[-1]: return f"{len(D) - 1} screens, {len(K) + 1} are right"
    for k, d in zip(["start"] + K, D):
        if k in ("next", "back"): pick = (pick + (1 if k == "next" else -1)) % len(now)
        elif k in ("more", "less", "ten", "tenth"): now[pick] *= {"more": 1.25, "less": 1 / 1.25, "ten": 10, "tenth": .1}[k]
        elif k == "home": now[pick] = home[pick]
        elif k in ("longer", "shorter"): T *= 2 if k == "longer" else .5
        elif k[:5] in ("hide ", "show "): (hid.add if k[0] == "h" else hid.discard)(ord(k[5]) - 97)
        net.rx = [(*x[:2], v, *x[3:]) for x, v in zip(net.rx, now)]; net.c0.update(zip(net.sets, now[m:])); net.prep(); L = d.split("\n"); L = L[:-1]
        if len(L) not in (22, 24) or any(l != l.rstrip() for l in L) or any(L[22:]): return f"after {k}: {len(L)} lines, or spaces at the end"
        Y = at(net, net.y0, [T * c / 71 for c in range(72)], 1e-7); vis = [i for i in range(net.n) if i not in hid]; top = max([y[i] for y in Y for i in vis] + [0])
        lab = {f"k{pick + 1}"} if pick < m else {net.sets[pick - m]}
        if pick < m: lab = {net.label(pick)} if names else lab | {net.label(pick)}
        if L[0] != f"{f.split('/')[-1]} until {T:g}" or L[21] not in {f"{x} = {now[pick]:g}" for x in lab}: return f"after {k}: `{L[0]}`, `{L[21]}`; {lab} = {now[pick]:g}, until {T:g}"
        if L[20] != "  ".join(f"({chr(97 + i)} {n})" if i in hid else f"{chr(97 + i)} {n}" for i, n in enumerate(net.names)) or L[19]: return f"after {k}: `{L[20]}`"
        head = L[1][:8]
        try:
            if abs(float(head) - top) > .0051 * 10 ** math.floor(math.log10(top)): return f"after {k}: the greatest is {head}, true is {top}"
        except ValueError: return f"after {k}: `{head}`"
        G = [l[8:].ljust(72) for l in L[1:19]]
        if any(l[:8].strip() for l in L[2:19]): return f"after {k}: something in columns 1 to 8"
        for c, y in enumerate(Y):
            col = {17 - r: G[r][c] for r in range(18) if G[r][c] != " "}; sure = {}; may = {}
            for i in vis:
                h = 17 * y[i] / top; lo, hi = math.floor(h - .01 + .5), math.floor(h + .01 + .5)
                for q in {lo, hi}: may.setdefault(min(17, max(0, q)), []).append(chr(97 + i))
                if lo == hi: sure.setdefault(min(17, max(0, lo)), chr(97 + i))
            for q, ch in col.items():
                if ch not in may.get(q, []) or q in sure and ch > sure[q]: return f"after {k}: `{ch}` in column {c}, height {q}"
            for q in sure:
                if q not in col: return f"after {k}: `{sure[q]}` is missing in column {c}, height {q}"
    return "fine"
class Plus:   # the network with more things to add up: the made amounts, or the derivatives by every constant
    def __init__(s, net, p, drive): s.net, s.p, s.drive, s.m = net, p, drive, len(net.r); s.n = net.n + (s.m * net.n if drive else s.m); s.y0 = net.y0 + [0.0] * (s.n - net.n)
    def f(s, y):
        N = s.net; n = N.n; b = y[:n]; v = N.rates(b); o = N.f(b)
        if not s.drive: return o + v
        J = N.jac(b)
        for j in range(s.m):
            z = y[n + j * n:n + j * n + n]; d = [sum(J[a][c] * z[c] for c in range(n) if J[a][c]) for a in range(n)]
            for i, q in N.r[j][2]: d[i] += q * v[j]
            o += d
        return o
def made(net, T, p):
    y = net.y0 + [0.0] * len(net.r); s = Plus(net, p, False); n = net.n; t = 0.0; tot = [0.0] * len(net.r)
    for t, a, h, b in steps(net, net.y0, T, 1e-8):   # integral over each step with Gauss-Lobatto, inner points by smaller steps
        pts = [(0, 1 / 12), (.5 - sqrt(5) / 10, 5 / 12), (.5 + sqrt(5) / 10, 5 / 12), (1, 1 / 12)]; sub = 2
        for q in range(sub):
            a2 = radau(net, a, h / sub, 1e-8) if q < sub - 1 else b
            for c, w in pts:
                z = a if c == 0 else a2 if c == 1 else radau(net, a, h / sub * c, 1e-8)
                for j, v in enumerate(net.rates(z)): tot[j] += w * h / sub * v
            a = a2
    return tot
def drive(net, T, p):   # linear equations for the derivatives, solved with the same steps
    n, m = net.n, len(net.r); Z = [[0.0] * n for _ in range(m)]
    def g(y, Z): v = net.rates(y); return [[sum(q * v[j] for i2, q in net.r[j][2] if i2 == i) for i in range(n)] for j in range(m)]
    for t, a, h, b in steps(net, net.y0, T, 1e-7):
        for q in range(2):
            a2 = radau(net, a, h / 2, 1e-7) if q == 0 else b; hh = h / 2; c = [(4 - W6) / 10, (4 + W6) / 10, 1]; P = [radau(net, a, hh * c[0], 1e-7), radau(net, a, hh * c[1], 1e-7), a2]; Js = [net.jac(x) for x in P]; G = [g(x, None) for x in P]
            F = lu([[(r == s and i == j) - hh * RA[r][s] * Js[s][i][j] for s in range(3) for j in range(n)] for r in range(3) for i in range(n)])
            for j in range(m):
                z = Z[j]; k = [[sum(Js[s][i][l] * z[l] for l in range(n)) + G[s][j][i] for i in range(n)] for s in range(3)]; x = solve(F, [hh * sum(RA[r][s] * k[s][i] for s in range(3)) for r in range(3) for i in range(n)]); Z[j] = [u + w for u, w in zip(z, x[2 * n:])]
            a = a2
        y = b
    return [Z[j][p] / y[p] for j in range(m)]
def ordered(G, W, tol):   # G: (label, value) as printed, W the true ones
    if [g[0] for g in G] != [w[0] for w in W] and sorted(g[0] for g in G) != sorted(w[0] for w in W): return f"{[g[0] for g in G]}, true are {[w[0] for w in W]}"
    d = dict(W)
    for a, b in zip(G, G[1:]):
        if abs(d[a[0]]) < abs(d[b[0]]) - 2 * tol(d[b[0]]): return f"{a[0]} before {b[0]}"
    for n, v in G:
        if abs(v - d[n]) > tol(d[n]): return f"{n} {v}, true is {d[n]:.6f}"
def why(P, f, T, p):
    r = run(P, "why", f, "--until", T, "--product", p); net = Net(f); i = net.names.index(p); tot = made(net, float(T), i); L = r.stdout.splitlines(); k = 0
    if r.returncode: return f"why ends with {r.returncode}: {r.stderr[-200:]}"
    for word, s in (("made", 1), ("used", -1)):
        W = [(net.label(j), s * d * tot[j]) for j in range(len(tot)) for a, d in net.r[j][2] if a == i and d * s > 0 and tot[j] > 0]; a = sum(w[1] for w in W); m = re.fullmatch(word + r" (\d+\.\d{6})", L[k] if k < len(L) else ""); k += 1
        if not m or not near(float(m[1]), a, 1e-3, 2e-6): return f"`{L[k - 1:k]}`, true is {word} {a:.6f}"
        G = []
        for l in L[k:k + len(W)]:
            q = re.fullmatch(r"(.+?)  (\d+\.\d{6})  (\d+\.\d)%", l)
            if not q or abs(float(q[3]) - 100 * float(q[2]) / a) > .16: return f"`{l}`"
            G.append((q[1], float(q[2])))
        k += len(W); e = ordered(G, W, lambda v: max(1e-3 * abs(v), 2e-6))
        if e: return f"{word}: {e}"
    return "fine" if k == len(L) else f"too many lines: {L[k:]}"
def drivers(P, f, T, p):
    r = run(P, "why", f, "--until", T, "--product", p, "--drivers"); net = Net(f); W = [(net.label(j), v) for j, v in enumerate(drive(net, float(T), net.names.index(p)))]
    if r.returncode: return f"why ends with {r.returncode}: {r.stderr[-200:]}"
    G = [];
    for l in r.stdout.splitlines():
        q = re.fullmatch(r"(.+?)  (-?\d+\.\d{4})", l)
        if not q or q[2] == "-0.0000": return f"`{l}`"
        G.append((q[1], float(q[2])))
    return ordered(G, W, lambda v: .0011) or "fine"
def steady(P, f, kind):
    r = run(P, "steady", f); L = r.stdout.splitlines(); net = Net(f)
    if r.returncode: return f"steady ends with {r.returncode}: {r.stderr[-200:]}"
    if kind in ("stable", "unstable"):
        y = at(net, net.y0, [1e6])[0]
        if len(L) != net.n + 1 or L[-1] != {"stable": "stable", "unstable": "not stable"}[kind]: return f"says {L}, it is {kind}"
        for l, n, v in zip(L, net.names, y):
            if not re.fullmatch(re.escape(n) + "  " + E6, l) or not near(float(l.split("  ")[1]), v, 1e-3, 1e-9): return f"`{l}`, true is {v:.6e}"
        return "fine"
    if not L or L[0] != "does not settle": return f"says {L}, it does not settle"
    if kind == "no": return "fine" if len(L) == 1 else f"says {L}"
    c = []; mid = None; T0 = 0
    ys = list(steps(net, net.y0, 400, 1e-8)); i = 0; hi = max(b[i] for t, _, _, b in ys if t > 200); lo = min(b[i] for t, _, _, b in ys if t > 200); mid = (hi + lo) / 2
    for t, a, h, b in ys:
        if t > 100 and a[i] < mid <= b[i]: c.append(t + inside(net, a, h, lambda v: v[i] - mid, 1e-8)[0])
    per = (c[-1] - c[0]) / (len(c) - 1); m = re.fullmatch(r"period (\d+\.\d\d)", L[1] if len(L) > 1 else "")
    return "fine" if m and abs(float(m[1]) - per) <= .01 * per else f"says {L}, the period is {per:.4f}"
def kept(P, f):
    r = run(P, "kept", f); L = r.stdout.splitlines(); net = Net(f); M = [[dict(D).get(i, 0) for i in range(net.n)] for _, _, D in net.r]; free = net.n - rank(M); V = []
    if not free: return "fine" if L == ["nothing is kept"] else f"says {L}"
    for l in L:
        a, b = l.rsplit(" = ", 1); v = [0] * net.n
        for x in re.split(r" \+ ", a):
            m = re.fullmatch(r"(?:([1-9]\d*) )?(\S+)", x)
            if not m or m[2] not in net.names: return f"`{l}`"
            v[net.names.index(m[2])] = int(m[1] or 1)
        if any(sum(p * q for p, q in zip(v, row)) for row in M) or gcd(*v) != 1: return f"`{l}` is not kept, or has a divisor"
        if not near(float(b), sum(p * q for p, q in zip(v, net.y0)), 1e-5, 0): return f"`{l}`: the number"
        V.append(v)
    return "fine" if len(V) == free == rank(V) else f"{len(V)} sums, {free} independent ones are kept"
if __name__ == "__main__": P, w, *a = sys.argv[1:]; print(equation(P, *a) if w == "balance" else globals()[w](P, *a))
