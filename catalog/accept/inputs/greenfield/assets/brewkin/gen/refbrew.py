#!/usr/bin/env python3
"""Reference for brewkin. Shows that every check can be met, and what it costs: an extrapolated semi-implicit Euler method, Gillespie, whole numbers by elimination. Never shown to anyone who builds the product.
REF_K=1: k1, k2 are names (before s8). BAD (wrong on purpose): explicit, float, firstbal, perthread, sumorder, last, nocatalyst, stiffk."""
import math, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Q
sys.dont_write_bytecode = True; BAD = os.environ.get("BAD", ""); OLDK = os.environ.get("REF_K") == "1"
class Fail(Exception): pass
TIME = {"s": Q(1), "ms": Q(1, 1000), "min": Q(60), "h": Q(3600)}; AMT = {"M": Q(1), "mM": Q(1, 1000), "uM": Q(1, 10 ** 6), "nM": Q(1, 10 ** 9)}; NAME = re.compile(r"[A-Za-z][A-Za-z0-9()+\-*_]*'?$")
class Rx: pass
class Net: pass
def number(t, bad):
    try: return Q(t)
    except (ValueError, ZeroDivisionError): bad("not a number: " + t)
def load(path, seen=()):
    N = Net(); N.names, N.start, N.rx, N.time, N.amount, N.path = [], {}, [], "s", "M", path
    if path in seen: raise Fail(f"{path} uses itself")
    try: L = open(path, encoding="utf-8").read().split("\n")
    except OSError: raise Fail("cannot open " + path)
    def know(n):
        if n not in N.names: N.names.append(n)
        return n
    for ln, l in enumerate(L, 1):
        def bad(m): raise Fail(f"{path}:{ln}: {m}")
        w = l.split("#")[0].split()
        if not w: continue
        if w[0] in ("time", "amount") and len(w) == 2:
            T = TIME if w[0] == "time" else AMT
            if w[1] not in T: bad("no unit " + w[1])
            setattr(N, w[0], w[1]); continue
        if w[0] == "use" and len(w) == 2:
            o = load(os.path.join(os.path.dirname(path), w[1]), (*seen, path))
            for r in o.rx:
                q = Rx(); q.__dict__.update(r.__dict__); q.line = ln; q.k = r.k * (AMT[o.amount] / AMT[N.amount]) ** (1 - sum(r.L.values())) * TIME[N.time] / TIME[o.time]; N.rx.append(q); [know(x) for x in [*r.L, *r.R]]
            continue
        if len(w) == 3 and w[1] == "=":
            if not NAME.match(w[0]): bad("not a name: " + w[0])
            v = number(w[2], bad)
            if v < 0: bad("below 0: " + w[2])
            N.start[know(w[0])] = v; continue
        name = None
        if w[0].endswith(":") and len(w[0]) > 1: name = w[0][:-1]; w = w[1:]
        ar = [i for i, x in enumerate(w) if x in ("->", "<->")]; co = [i for i, x in enumerate(w) if x == ":"]
        if len(ar) != 1: bad("neither an amount nor a reaction")
        if len(co) != 1 or co[0] < ar[0]: bad("the rate constant is missing")
        def side(t):
            if t == ["nothing"]: return {}
            o = {}; i = 0
            while True:
                n = 1
                if i < len(t) and t[i].isdigit(): n = int(t[i]); i += 1
                if i >= len(t) or not NAME.match(t[i]) or n < 1: bad("a substance is missing" if i >= len(t) or t[i] == "+" else "not a name: " + t[i])
                o[know(t[i])] = o.get(t[i], 0) + n; i += 1
                if i == len(t): return o
                if t[i] != "+": bad("a + is missing before " + t[i])
                i += 1
        a, b = side(w[:ar[0]]), side(w[ar[0] + 1:co[0]]); ks = w[co[0] + 1:]; two = w[ar[0]] == "<->"
        if len(ks) != 1 + two: bad(f"{1 + two} rate constant{'s' if two else ''} needed")
        for j, k in enumerate(ks): r = Rx(); r.L, r.R = (b, a) if j else (a, b); r.k = number(k, bad); r.line = ln; r.name = name and name + "'" * j; r.back = j; r.k < 0 and bad("below 0: " + k); N.rx.append(r)
    return N
def label(r): return r.name or f"line {r.line}" + "'" * r.back
class Sys:
    def __init__(s, N):
        ix = {n: i for i, n in enumerate(N.names)}; s.n = len(ix); s.k = [float(r.k) for r in N.rx]; s.y0 = [float(N.start.get(n, 0)) for n in N.names]; s.L = [[(ix[a], m) for a, m in r.L.items()] for r in N.rx]; s.D = [[(ix[a], r.R.get(a, 0) - r.L.get(a, 0)) for a in dict.fromkeys([*r.L, *r.R]) if r.R.get(a, 0) != r.L.get(a, 0)] for r in N.rx]; s.rates = s.steps = 0
    def v(s, y):
        s.rates += 1; o = []
        for k, L in zip(s.k, s.L):
            for i, m in L: k *= y[i] if m == 1 else y[i] ** m
            o.append(k)
        return o
    def f(s, y):
        d = [0.0] * s.n
        for v, D in zip(s.v(y), s.D):
            for i, q in D: d[i] += q * v
        return d
    def J(s, y):
        J = [[0.0] * s.n for _ in y]
        for k, L, D in zip(s.k, s.L, s.D):
            for i, m in L:
                v = k * m * y[i] ** (m - 1)
                for j, q in L:
                    if i != j: v *= y[j] ** q
                for a, d in D: J[a][i] += d * v
        return J
def inverse(M):
    n = len(M); M = [r + [float(i == j) for j in range(n)] for i, r in enumerate(M)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]; d = 1 / M[c][c]; M[c] = [x * d for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]: f = M[r][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [r[n:] for r in M]
def step(s, y, h, J, f0, K):
    T = []
    for j in range(1, K + 1):
        e = h / j; W = inverse([[(a == b) - e * J[a][b] for b in range(s.n)] for a in range(s.n)]); z = y[:]
        for i in range(j):
            g = f0 if i == 0 else s.f(z); z = [u + e * sum(w * x for w, x in zip(r, g)) for u, r in zip(z, W)]
            if max(map(abs, z)) > 1e12 * (1 + max(map(abs, y))): return None, None
        R = [z]
        for k in range(1, j): q = j / (j - k) - 1; R.append([a + (a - b) / q for a, b in zip(R[k - 1], T[-1][k - 1])])
        T.append(R)
    return T[-1][-1], [abs(a - b) for a, b in zip(T[-1][-1], T[-1][-2])]
def rk(s, y, h): f = s.f; k1 = f(y); k2 = f([a + h / 2 * b for a, b in zip(y, k1)]); k3 = f([a + h / 2 * b for a, b in zip(y, k2)]); k4 = f([a + h * b for a, b in zip(y, k3)]); z = [a + h / 6 * (p + 2 * q + 2 * r + w) for a, p, q, r, w in zip(y, k1, k2, k3, k4)]; return z, [abs(a - b - h * c) * .01 for a, b, c in zip(z, y, k2)]
def solve(s, T, tol=1e-7, floor=1e-13, K=6, stops=()):   # (t, y, f, t2, y2, f2) for every step
    t = 0.0; y = s.y0[:]; f = s.f(y); h = min(T, 1e-4 / (max([abs(a) / (abs(b) + 1e-6) for a, b in zip(f, y)] + [1e-4]))); J = None; stops = [x for x in stops if x > 0]
    while t < T:
        end = next((x for x in stops if x > t), T); full = h; cut = t + h >= end * (1 - 1e-14)
        if cut: h = end - t
        J = J or s.J(y); s.steps += 1
        if s.steps > 2000000: raise Fail("too many steps")
        z, e = rk(s, y, h) if BAD == "explicit" else step(s, y, h, J, f, K); err = max(d / (tol * max(abs(a), abs(b)) + floor) for d, a, b in zip(e, z, y)) if z else 1e9
        if err != err or err > 1 or min(z) < -1e-12: h *= .25 if err > 100 or err != err else max(.2, .8 * err ** (-1 / K)); continue
        z = [0.0 if a < 0 else a for a in z]; t2 = end if cut else t + h; g = s.f(z); yield t, y, f, t2, z, g; t, y, f, J = t2, z, g, None; h = max(h * min(5, .8 * (err + 1e-9) ** (-1 / K)), full if cut else 0)
def at_times(s, ts, **o):
    out = {0.0: s.y0}
    for _, _, _, t, y, _ in solve(s, max(ts), stops=sorted(set(ts)), **o):
        if t in ts: out[t] = y
    return [out[t] for t in ts]
def herm(a, i, u):   # value and slope in a step, cubic
    t, y, f, t2, z, g = a; h = t2 - t; p, q, r, w = y[i], h * f[i], z[i], h * g[i]; return (2 * u ** 3 - 3 * u * u + 1) * p + (u ** 3 - 2 * u * u + u) * q + (3 * u * u - 2 * u ** 3) * r + (u ** 3 - u * u) * w, (6 * u * u - 6 * u) * p + (3 * u * u - 4 * u + 1) * q + (6 * u - 6 * u * u) * r + (3 * u * u - 2 * u) * w
def cut(fn):
    lo, hi = 0.0, 1.0; s = fn(0.0) > 0
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if (fn(m) > 0) == s else (lo, m)
    return hi
def e6(v): return "%.6e" % (0.0 if abs(v) < 1e-300 else v)
def setting(N, what, v):
    r = next((r for r in N.rx if r.name == what), None)
    if r and what not in N.names: r.k = v
    elif what in N.names: N.start[what] = v
    elif re.fullmatch(r"k\d+", what):
        j = int(what[1:])
        if not 1 <= j <= len(N.rx): raise Fail("there is no " + what)
        if not OLDK: raise Fail(f"{what} is gone, name the reaction in line {N.rx[j - 1].line}")
        N.rx[j - 1].k = v
    else: raise Fail("there is no " + what)
# ---- balances
def atoms(f):
    tot = {}; ch = 0; m = re.fullmatch(r"(.+)\^(\d*)([+-])", f)
    if m: f = m[1]; ch = int(m[2] or 1) * (1 if m[3] == "+" else -1)
    def group(t, i):
        o = {}
        while i < len(t) and t[i] not in ")]":
            m = re.compile(r"[A-Z][a-z]?").match(t, i)
            if m: g = {m[0]: 1}; i = m.end()
            elif t[i] in "([":
                g, i = group(t, i + 1)
                if i >= len(t): raise ValueError
                i += 1
            else: raise ValueError
            m = re.compile(r"\d+").match(t, i); n = int(m[0]) if m else 1; i = m.end() if m else i
            for a, k in g.items(): o[a] = o.get(a, 0) + k * n
        return o, i
    if f != "e":
        for p in f.split("*"):
            m = re.match(r"\d*", p); n = int(m[0] or 1); g, i = group(p, m.end())
            if i < len(p) or not g: raise ValueError
            for a, k in g.items(): tot[a] = tot.get(a, 0) + n * k
    if ch: tot["charge"] = ch
    return tot
def whole(v): l = math.lcm(*[x.denominator for x in v]); v = [int(x * l) for x in v]; g = math.gcd(*v); return [x // g for x in v]
def rays(M, n):   # the corners of {v >= 0, M v = 0}: double description
    R = [[Q(i == j) for j in range(n)] for i in range(n)]
    for row in M:
        val = [sum(a * b for a, b in zip(row, r)) for r in R]; Z = [r for r, v in zip(R, val) if v == 0]; P = [(r, v) for r, v in zip(R, val) if v > 0]; Ne = [(r, v) for r, v in zip(R, val) if v < 0]
        for p, a in P:
            for q, b in Ne: Z.append(list(map(Q, whole([x * -b + y * a for x, y in zip(p, q)]))))
        sup = [frozenset(i for i, x in enumerate(r) if x) for r in Z]; R = []; seen = set()
        for r, s in zip(Z, sup):
            if s not in seen and not any(t < s for t in sup): R.append(r); seen.add(s)
    return R
def rank(V):
    V = [r[:] for r in V]; k = 0
    for c in range(len(V[0]) if V else 0):
        p = next((i for i in range(k, len(V)) if V[i][c]), None)
        if p is None: continue
        V[k], V[p] = V[p], V[k]; V = V[:k + 1] + [[a - b * r[c] / V[k][c] for a, b in zip(r, V[k])] for r in V[k + 1:]]; k += 1
    return k
def basis(R):
    o = []
    for r in sorted(R, key=lambda r: (sum(x != 0 for x in r), sum(r))):
        if rank(o + [r]) > len(o): o.append(r)
    return o
def balance(path):
    rc = 0
    for ln, l in enumerate(open(path, encoding="utf-8"), 1):
        l = l.split("#")[0].strip()
        if not l: continue
        try:
            if l.count(" = ") != 1: raise ValueError
            L, R = [[x.strip() for x in re.split(r"\s\+\s", s)] for s in l.split(" = ")]; A = [atoms(x) for x in L + R]
        except ValueError: sys.stdout.flush(); print(f"{path}:{ln}: no equation", file=sys.stderr); rc = 1; continue
        S = L + R; el = sorted({a for x in A for a in x}); M = [[x.get(e, 0) * (1 if i < len(L) else -1) for i, x in enumerate(A)] for e in el]; B = [whole(r) for r in basis(rays(M, len(S)))]
        def text(v): return " = ".join(" + ".join((f"{k} " if k > 1 else "") + n for k, n in p if k) for p in (list(zip(v, L)), list(zip(v[len(L):], R))))
        if BAD == "float" and len(B) == 1: m = min(B[0]); v = [x / m for x in B[0]]; k = next((k for k in range(1, 2000) if all(abs(x * k - round(x * k)) < 1e-6 * k for x in v)), 1); B = [[round(x * k) for x in v]]
        if not B or not all(any(v[i] for v in B) for i in range(len(S))): print("cannot be balanced")
        elif len(B) == 1 or BAD == "firstbal": print(text([sum(x) for x in zip(*B)]))
        else: print(f"{len(B)} independent balances:"); [print("  " + text(v)) for v in B]
    return rc
# ---- chance
def run1(s, T, seed, r, g=None):
    st = g or [(seed * 1000003 + r) % 2 ** 64]; x = [int(v) for v in s.y0]; t = 0.0; K = 2 ** 64 - 1; comb = math.comb
    def u(): st[0] = st[0] + 0x9E3779B97F4A7C15 & K; z = st[0]; z = (z ^ z >> 30) * 0xBF58476D1CE4E5B9 & K; z = (z ^ z >> 27) * 0x94D049BB133111EB & K; z ^= z >> 31; return ((z >> 11) + 1) / 9007199254740992
    while True:
        a = 0.0; p = []
        for k, L in zip(s.k, s.L):
            c = 1
            for i, m in L: c *= x[i] if m == 1 else comb(x[i], m)
            a += k * c; p.append(a)
        if not a: return
        t -= math.log(u()) / a
        if t > T: return
        w = u() * a; j = 0
        while p[j] < w: j += 1
        for i, d in s.D[j]: x[i] += d
        yield t, j, x
def random(N, T, every, runs, seed, th):
    s = Sys(N); n = s.n; ts = [i * every for i in range(int(T / every + 1e-9) + 1)]
    def part(b):
        S = [[0] * (2 * n) for _ in ts]; g = [seed * 1000003 + b] if BAD == "perthread" else None
        for r in range(runs * b // th, runs * (b + 1) // th):
            x = [int(v) for v in s.y0]; k = 0; rows = []
            for t, _, y in run1(s, T, seed, r, g):
                while ts[k] < t: rows.append(x); k += 1
                x = y[:]
            for q, x in zip(S, rows + [x] * (len(ts) - len(rows))):
                for i, v in enumerate(x): q[i] += v; q[n + i] += v * v
        return S
    with ThreadPoolExecutor(th) as e: P = list(e.map(part, range(th)))
    S = [[sum(p[k][i] for p in P) for i in range(2 * n)] for k in range(len(ts))]; dec = lambda q: (lambda v: f"{v // 10 ** 6}.{v % 10 ** 6:06d}")((2 * q.numerator * 10 ** 6 + q.denominator) // (2 * q.denominator)); print("\t".join(["t"] + [y for x in N.names for y in (x, x + " var")]))
    for t, q in zip(ts, S): print("\t".join(["%g" % t] + [y for i in range(n) for y in (dec(Q(q[i], runs)), dec(Q(runs * q[n + i] - q[i] ** 2, runs * (runs - 1))))]))
# ---- the screen
def play(path, keys, dump):
    N = load(path); C = [("k", j) for j in range(len(N.rx))] + [("a", n) for n in N.start]; get = lambda c: N.rx[c[1]].k if c[0] == "k" else N.start[c[1]]; home = {c: get(c) for c in C}; T = Q(40); cur = 0; hid = set(); o = []; base = os.path.basename(path)
    def put(c, v):
        if c[0] == "k": N.rx[c[1]].k = v
        else: N.start[c[1]] = v
    def draw():
        s = Sys(N); Y = at_times(s, [float(T) * c / 71 for c in range(72)], tol=1e-6); vis = [i for i in range(s.n) if i not in hid]; top = max([y[i] for y in Y for i in vis] + [0.0]); G = [[" "] * 80 for _ in range(18)]
        for c, y in enumerate(Y):
            for i in reversed(vis): G[17 - (int(17 * y[i] / top + .5) if top else 0)][8 + c] = chr(97 + i)
        for k, ch in enumerate("%8.2e" % top): G[0][k] = ch
        c = C[cur]; n = c[1] if c[0] == "a" else f"k{c[1] + 1}" if OLDK else label(N.rx[c[1]]); o.extend(x.rstrip() + "\n" for x in [f"{base} until {float(T):g}"] + ["".join(g) for g in G] + ["", "  ".join(f"({chr(97 + i)} {n})" if i in hid else f"{chr(97 + i)} {n}" for i, n in enumerate(N.names)), f"{n} = {float(get(c)):g}"]); o.append("---\n")
    draw()
    for k in open(keys).read().split("\n"):
        if k == "quit": break
        if not k: continue
        c = C[cur]; F = {"more": Q(5, 4), "less": Q(4, 5), "ten": 10, "tenth": Q(1, 10)}
        if k in ("next", "back"): cur = (cur + (1 if k == "next" else -1)) % len(C)
        elif k in F: put(c, get(c) * F[k])
        elif k == "home": put(c, home[c])
        elif k in ("longer", "shorter"): T = T * 2 if k == "longer" else T / 2
        elif k[:5] == "hide ": hid.add(ord(k[5]) - 97)
        elif k[:5] == "show ": hid.discard(ord(k[5]) - 97)
        draw()
    open(dump, "w").write("".join(o))
def names(path):
    N = load(path); L = open(path, encoding="utf-8").read().split("\n"); used = set(N.names) | {r.name for r in N.rx}; n = 0
    for j, r in enumerate(N.rx):
        if r.name or r.back or "use " == L[r.line - 1].strip()[:4]: continue
        ch = next(c for c in "rstuvwxyz" if f"{c}{j + 1}" not in used); l = L[r.line - 1]; i = len(l) - len(l.lstrip()); L[r.line - 1] = f"{l[:i]}{ch}{j + 1}: {l[i:]}"; n += 1
    open(path, "w", encoding="utf-8").write("\n".join(L)); print("named", n)
def why(N, T, P, drivers):
    if P not in N.names: raise Fail("there is no " + P)
    s = Sys(N); p = N.names.index(P)
    if drivers:
        o = []; y = at_times(s, [T], tol=1e-10, floor=1e-17)[0][p]
        for j, r in enumerate(N.rx):
            if BAD == "last": o.append((1.0 if any(i == p for i, _ in s.D[j]) else 0.0, j)); continue
            v = []
            for q in (1e-3, -1e-3): s2 = Sys(N); s2.k[j] *= 1 + q; v.append(at_times(s2, [T], tol=1e-10, floor=1e-17)[0][p])
            o.append(((v[0] - v[1]) / 2e-3 / y, j))
        for v, j in sorted(o, key=lambda x: (-round(abs(x[0]), 9), x[1])): w = f"{v:.4f}"; print(f"{label(N.rx[j])}  {'0.0000' if w == '-0.0000' else w}")
        return
    tot = [0.0] * len(N.rx)
    s2 = Sys(N); m = len(tot); n = s.n
    for a in solve(s, T, tol=1e-8, floor=1e-14):   # Gauss with three points, values from the cubic would be too coarse: steps are cut again
        t, y, f, t2, z, g = a; h = t2 - t
        for x, w in ((.5 - math.sqrt(.15), 5 / 18), (.5, 4 / 9), (.5 + math.sqrt(.15), 5 / 18)):
            q, _ = step(s2, y, h * x, s2.J(y), f, 6)
            for j, v in enumerate(s2.v(q)): tot[j] += w * h * v
    for word, sg in (("made", 1), ("used", -1)):
        R = [(sg * d * tot[j], j) for j in range(m) for i, d in s.D[j] if i == p and d * sg > 0 and tot[j] > 0]
        if BAD == "nocatalyst" and sg > 0: R = [(N.rx[j].R[P] * tot[j], j) for j in range(m) if P in N.rx[j].R and tot[j] > 0]
        a = sum(v for v, _ in R); print(f"{word} {a:.6f}")
        for v, j in sorted(R, key=lambda x: (-round(x[0], 9), x[1])): print(f"{label(N.rx[j])}  {v:.6f}  {100 * v / a:.1f}%")
# ---- rest
def eig(M):   # QR would be nicer: characteristic polynomial and Durand-Kerner, small matrices
    n = len(M); big = max(max(map(abs, r)) for r in M) or 1; A = [[Q(x / big) for x in r] for r in M]; c = [Q(1)]; B = [[Q(i == j) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1): AB = [[sum(A[i][l] * B[l][j] for l in range(n)) for j in range(n)] for i in range(n)]; t = -sum(AB[i][i] for i in range(n)) / k; c.append(t); B = [[AB[i][j] + (t if i == j else 0) for j in range(n)] for i in range(n)]
    return c, big
def steady(N):
    s = Sys(N); T = 0; swings = {}; n = s.n; last = None; w = [[] for _ in range(n)]; prev = None; ys = None; amp = [[] for _ in range(n)]
    done = None
    for a in solve(s, 1e6, tol=1e-8):
        t, y, f, t2, z, g = a
        if max(abs(d) / (abs(v) + 1e-12) for d, v in zip(g, z)) < 1e-9 or max(map(abs, g)) == 0: done = z; break
        for i in range(n):
            if f[i] > 0 >= g[i]: w[i].append(t + cut(lambda u: herm(a, i, u)[1]) * (t2 - t)); amp[i].append(max(y[i], z[i]))
        if max(z) > 1e15: break
        i = next((i for i in range(n) if len(w[i]) > 60 and abs(amp[i][-1] / amp[i][-20] - 1) < 1e-3), None)
        if i is not None: print("does not settle"); print(f"period {(w[i][-1] - w[i][-11]) / 10:.2f}"); return
    if done is None: print("does not settle"); return
    for x, v in zip(N.names, done): print(f"{x}  {e6(v)}")
    J = s.J(done); c, big = eig(J); z = n - rank([list(map(Q, r)) for r in [[dict(D).get(i, 0) for i in range(n)] for D in s.D]]); c = [float(x) for x in c[:n - z + 1]]; r = [complex(.4, .9) ** k * 1.1 for k in range(len(c) - 1)]
    for _ in range(800):
        for i in range(len(r)):
            v = 0
            for x in c: v = v * r[i] + x
            d = 1
            for j in range(len(r)):
                if j != i: d *= r[i] - r[j]
            r[i] -= v / d if d else 0
    print("stable" if all(x.real < -1e-13 for x in r) else "not stable")
def kept(N):
    s = Sys(N); M = [[Q(dict(D).get(i, 0)) for i in range(s.n)] for D in s.D]; B = [whole(r) for r in basis(rays(M, s.n))]
    for v in B: print(" + ".join((f"{k} " if k > 1 else "") + n for k, n in zip(v, N.names) if k), "=", "%g" % sum(k * y for k, y in zip(v, s.y0)))
    if not B: print("nothing is kept")
def main(a):
    o, sets, shows, pos = {}, [], [], []; i = 0
    while i < len(a):
        if a[i] in ("--stats", "--drivers", "--help"): o[a[i]] = True
        elif a[i].startswith("--"): (sets if a[i] == "--set" else shows if a[i] == "--show" else [None]).append(a[i + 1]); o[a[i]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    if not pos: print("brewkin run|sweep|balance|try|random|names|why|steady|kept"); return 0
    c, f = pos[0], pos[1]
    if c == "balance": return balance(f)
    if c == "try": play(f, o["--keys"], o["--dump"]); return 0
    if c == "names": names(f); return 0
    N = load(f); T = float(o.get("--until", 0))
    if c == "run":
        s = Sys(N); ts = [float(x) for x in o["--at"].split(",")] if "--at" in o else [i * float(o["--every"]) for i in range(int(T / float(o["--every"]) + 1e-9) + 1)]; ft = fa = 1.0
        if "--in" in o: t, m = o["--in"].split(","); ft = float(TIME[N.time] / TIME[t]); fa = float(AMT[N.amount] / AMT[m])
        Y = at_times(s, ts, tol=1e-5, K=6) if "--stats" in o else at_times(s, ts); print("\t".join(["t"] + N.names)); [print("\t".join([e6(t * ft)] + [e6(v * fa) for v in y])) for t, y in zip(ts, Y)]
        if "--stats" in o: sys.stdout.flush(); print(f"stats: steps={s.steps} rates={s.rates}", file=sys.stderr)
    elif c == "sweep":
        V = []
        for x in sets:
            n, v = x.split("="); m = re.fullmatch(r"(.+)\.\.(.+)/(\d+)(\+?)", v)
            if m: p, q, k = float(m[1]), float(m[2]), int(m[3]); L = [("%g" % w, w) for w in [p + (q - p) * i / (k - 1) if m[4] else p * (q / p) ** (i / (k - 1)) for i in range(k)]]
            else: L = [(w, float(w)) for w in v.split(",")]
            V.append((n, L)); setting(load(f), n, Q(1))
        C = [[]]
        for n, L in V: C = [x + [(n, *w)] for x in C for w in L]
        print("\t".join([n for n, _ in V] + shows))
        for x in C:
            N = load(f); [setting(N, n, Q(v)) for n, _, v in x]; s = Sys(N); A = list(solve(s, T, tol=1e-8)); out = [w for _, w, _ in x]
            for q in shows:
                q = q.split(); i = N.names.index(q[1])
                if q[0] == "end": out.append(e6(A[-1][4][i]))
                elif q[0] == "at":
                    v = float(q[2]); z = next((z for z in A if (z[1][i] - v) * (z[4][i] - v) <= 0), None); out.append(e6(z[0] + cut(lambda u: herm(z, i, u)[0] - v) * (z[3] - z[0])) if z else "-")
                else:
                    best = (s.y0[i], 0.0)
                    for z in A:
                        if z[2][i] > 0 > z[5][i]: u = cut(lambda u: herm(z, i, u)[1]); best = max(best, (herm(z, i, u)[0], z[0] + u * (z[3] - z[0])), key=lambda b: b[0])
                        if z[4][i] > best[0]: best = (z[4][i], z[3])
                    out.append(e6(best[q[0] == "time"]))
            print("\t".join(out))
    elif c == "random":
        if "--one" in o:
            for t, j, x in run1(Sys(N), T, int(o["--seed"]), int(o["--one"])): print("\t".join([f"{t:.6f}", str(j + 1)] + list(map(str, x))))
        else: random(N, T, float(o["--every"]), int(o["--runs"]), int(o["--seed"]), int(o.get("--threads", 1)))
    elif c == "why": why(N, T, o["--product"], "--drivers" in o)
    elif c == "steady": steady(N)
    elif c == "kept": kept(N)
    return 0
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: sys.stdout.flush(); print(e, file=sys.stderr); sys.exit(2)
