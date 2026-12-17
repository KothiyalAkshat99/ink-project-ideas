#!/usr/bin/env python3
"""A second machine for qubitbench, in Python with 60 decimals, which knows nothing of the product. usage: qcheck.py PROGRAM WHAT ...
state FILE | shots FILE SHOTS SEED MAXGATES | simplify FILE RULES MAX [DROP] | refuse FILE RULES | prove A B | check RULES | compare A B [--suspects] | threads FILE TERMS WANT. Prints `fine` or what is wrong."""
import cmath, math, os, re, subprocess, sys
from collections import Counter
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
sys.dont_write_bytecode = True; getcontext().prec = 60
PI = D("3.14159265358979323846264338327950288419716939937510582097494459")
AR = dict(h=1, x=1, y=1, z=1, s=1, sdg=1, t=1, tdg=1, rx=1, ry=1, rz=1, p=1, cx=2, cz=2, swap=2, ccx=3); ANG = ("rx", "ry", "rz", "p"); CL = {"h", "x", "y", "z", "s", "sdg", "cx", "cz", "swap", "measure", "reset"}
class Z:   # complex number with Decimals
    __slots__ = "a", "b"
    def __init__(s, a, b=0): s.a = D(a); s.b = D(b)
    def __mul__(s, o): return Z(s.a * o.a - s.b * o.b, s.a * o.b + s.b * o.a)
    def __add__(s, o): return Z(s.a + o.a, s.b + o.b)
    def n2(s): return s.a * s.a + s.b * s.b
def cs(x):   # cos, sin of a Decimal
    x %= 2 * PI; c = s = D(0); t = D(1); k = 0
    while abs(t) > D(10) ** -58 or k < 8:
        if k % 2: s += t * (1 if k % 4 == 1 else -1)
        else: c += t * (1 if k % 4 == 0 else -1)
        k += 1; t = t * x / k
    return c, s
def ph(x): c, s = cs(x); return Z(c, s)
_m = {}
def matrix(g, a):
    if (g, a) not in _m:
        o, i, r = Z(1), Z(0, 1), Z(D(2).sqrt() / 2); n = Z(0); mi = Z(-1)
        x = (D(a.numerator) / a.denominator * PI) if a is not None else None
        if g in ("rx", "ry"): c, s = cs(x / 2)
        _m[g, a] = {"h": lambda: (r, r, r, Z(-r.a)), "x": lambda: (n, o, o, n), "y": lambda: (n, Z(0, -1), i, n), "z": lambda: (o, n, n, mi), "s": lambda: (o, n, n, i), "sdg": lambda: (o, n, n, Z(0, -1)), "t": lambda: (o, n, n, ph(PI / 4)), "tdg": lambda: (o, n, n, ph(-PI / 4)),
            "p": lambda: (o, n, n, ph(x)), "rz": lambda: (ph(-x / 2), n, n, ph(x / 2)), "rx": lambda: (Z(c), Z(0, -s), Z(0, -s), Z(c)), "ry": lambda: (Z(c), Z(-s), Z(s), Z(c))}[g]()
    return _m[g, a]
class G:
    def __init__(s, g, q, a=None, cond=(), bit=None, line=0, m=None): s.g, s.q, s.a, s.cond, s.bit, s.line, s.m = g, list(q), a, cond, bit, line, m
    def __str__(s): return " ".join([s.g] + ([str(s.a)] if s.a is not None else []) + list(map(str, s.q)))
def single(v, n, q, m, ctl=0):
    b = 1 << (n - 1 - q)
    for i in range(len(v)):
        if not i & b and i & ctl == ctl:
            x, y = v[i], v[i | b]; v[i] = m[0] * x + m[1] * y; v[i | b] = m[2] * x + m[3] * y
def apply(v, n, g, fl=False):
    B = lambda q: 1 << (n - 1 - q); conv = (lambda m: [complex(float(z.a), float(z.b)) for z in m]) if fl else (lambda m: m)
    if g.m: return single(v, n, g.q[-1], g.m, sum(map(B, g.q[:-1])))
    if g.g == "swap":
        for i in range(len(v)):
            if i & B(g.q[0]) and not i & B(g.q[1]): j = i ^ B(g.q[0]) ^ B(g.q[1]); v[i], v[j] = v[j], v[i]
    else: single(v, n, g.q[-1], conv(matrix({"cx": "x", "ccx": "x", "cz": "z"}.get(g.g, g.g), g.a)), sum(map(B, g.q[:-1])))
class Circ: pass
def read(p):
    c = Circ(); c.g, c.marks, c.n, c.bits = [], [], 0, 0
    if p.endswith(".qasm"): return qasm(p, c)
    for k, l in enumerate(open(p, encoding="utf-8"), 1):
        w = l.split("#")[0].split(); cond = []
        if not w: continue
        if w[0] == "qubits": c.n = int(w[1]); continue
        if w[0] == "bits": c.bits = int(w[1]); continue
        if w[0] == "mark": c.marks.append((w[1], len(c.g))); continue
        if w[0] == "if":
            w = w[1:]
            while "=" in w[0]: cond.append(tuple(map(int, w[0].split("=")))); w = w[1:]
        if w[0] == "measure": c.g.append(G("measure", [int(w[1])], cond=cond, bit=int(w[3]), line=k)); continue
        a = Q(w[1]) if w[0] in ANG else None; c.g.append(G(w[0], map(int, w[2 if w[0] in ANG else 1:]), a, cond, line=k))
    c.marks.append(("end", len(c.g))); return c
def qasm(p, c):
    s = re.sub(r"//.*", "", open(p).read()); q, cr, df = {}, {}, {}
    def u(*m): return list(map(complex, m))
    def u3(t, f, l): return u(math.cos(t / 2), -cmath.exp(1j * l) * math.sin(t / 2), cmath.exp(1j * f) * math.sin(t / 2), cmath.exp(1j * (f + l)) * math.cos(t / 2))
    M = {"u3": u3, "U": u3, "u2": lambda f, l: u3(math.pi / 2, f, l), "u1": lambda l: u(1, 0, 0, cmath.exp(1j * l)), "cu1": lambda l: u(1, 0, 0, cmath.exp(1j * l)), "rz": lambda a: u(cmath.exp(-.5j * a), 0, 0, cmath.exp(.5j * a)), "crz": lambda a: u(cmath.exp(-.5j * a), 0, 0, cmath.exp(.5j * a)), "rx": lambda a: u(math.cos(a / 2), -1j * math.sin(a / 2), -1j * math.sin(a / 2), math.cos(a / 2)), "ry": lambda a: u(math.cos(a / 2), -math.sin(a / 2), math.sin(a / 2), math.cos(a / 2))}
    def call(g, v, qs, cond):
        if g in df:
            pa, qa, body = df[g]; e = dict(zip(pa, v)); m = dict(zip(qa, qs))
            for st in filter(None, map(str.strip, body.split(";"))): h, vv, aa = parts(st, e); h == "barrier" or call(h, vv, [m[a] for a in aa], cond)
        elif g in M: c.g.append(G(g, qs, cond=cond, m=M[g](*v)))
        elif g != "id": c.g.append(G(g.lower(), qs, cond=cond))
    def parts(st, e): h = re.match(r"(\w+)\s*(?:\((.*)\))?\s*([^()]*)$", st, re.S); return h[1], [float(eval(x.strip(), {"__builtins__": {}}, {"pi": math.pi, **e})) for x in (h[2] or "").split(",") if x.strip()], [a.strip() for a in h[3].split(",")]
    def reg(a, R): h = re.match(r"(\w+)(?:\[(\d+)\])?$", a); o, k = R[h[1]]; return [o + int(h[2])] if h[2] else [*range(o, o + k)]
    for h in re.finditer(r"gate\s+(\w+)\s*(?:\(([^)]*)\))?\s*([^{]*)\{([^}]*)\}", s): df[h[1]] = ([x.strip() for x in (h[2] or "").split(",") if x.strip()], [x.strip() for x in h[3].split(",")], h[4])
    s = re.sub(r"gate\s[^}]*\}", "", s)
    for st in filter(None, map(str.strip, s.split(";"))):
        if st.startswith(("OPENQASM", "include", "barrier")): continue
        h = re.match(r"([qc])reg\s+(\w+)\[(\d+)\]", st)
        if h:
            if h[1] == "q": q[h[2]] = (c.n, int(h[3])); c.n += int(h[3])
            else: cr[h[2]] = (c.bits, int(h[3])); c.bits += int(h[3])
            continue
        cond = []; h = re.match(r"if\s*\(\s*(\w+)\s*==\s*(\d+)\s*\)\s*(.*)", st, re.S)
        if h: o, k = cr[h[1]]; cond = [(o + i, int(h[2]) >> i & 1) for i in range(k)]; st = h[3]
        if st.startswith("measure"): a, b = st[7:].split("->"); [c.g.append(G("measure", [x], cond=cond, bit=y)) for x, y in zip(reg(a.strip(), q), reg(b.strip(), cr))]; continue
        if st.startswith("reset"): [c.g.append(G("reset", [x], cond=cond)) for x in reg(st[5:].strip(), q)]; continue
        g, v, a = parts(st, {}); a = [reg(x, q) for x in a]; L = max(map(len, a)); [call(g, v, [x[k] if len(x) > 1 else x[0] for x in a], cond) for k in range(L)]
    c.marks.append(("end", len(c.g))); return c
# ---- one engine for what is measured, float state or rows of integers
class Rng:
    def __init__(s, v): s.s = v & (1 << 64) - 1
    def next(s): K = (1 << 64) - 1; s.s = s.s + 0x9E3779B97F4A7C15 & K; z = s.s; z = (z ^ z >> 30) * 0xBF58476D1CE4E5B9 & K; z = (z ^ z >> 27) * 0x94D049BB133111EB & K; z ^= z >> 31; return (z >> 11) / 2 ** 53
class State:
    def __init__(s, n): s.n = n; s.v = [0j] * (1 << n); s.v[0] = 1 + 0j
    def copy(s): t = State(0); t.n = s.n; t.v = s.v[:]; return t
    def gate(s, g): apply(s.v, s.n, g, True)
    def p1(s, q): b = 1 << (s.n - 1 - q); return sum(abs(a) ** 2 for i, a in enumerate(s.v) if i & b)
    def fix(s, q, r, p): b = 1 << (s.n - 1 - q); k = 1 / math.sqrt(p if r else 1 - p); s.v = [a * k if bool(i & b) == bool(r) else 0j for i, a in enumerate(s.v)]
class Rows:   # each row (x, z, sign) with x and z as whole numbers; the sign of a product is counted from i^(x.z)
    def __init__(s, n): s.n = n; s.x = [1 << q for q in range(n)] + [0] * n; s.z = [0] * n + [1 << q for q in range(n)]; s.r = [0] * 2 * n
    def copy(s): t = Rows(0); t.n, t.x, t.z, t.r = s.n, s.x[:], s.z[:], s.r[:]; return t
    def gate(s, g):
        if g.g == "cz": [s.gate(G(*k)) for k in (("h", [g.q[1]]), ("cx", g.q), ("h", [g.q[1]]))]; return
        if g.g == "swap": [s.gate(G("cx", k)) for k in (g.q, g.q[::-1], g.q)]; return
        if g.g == "sdg": [s.gate(G("s", g.q)) for _ in range(3)]; return
        x, z, r = s.x, s.z, s.r; a = g.q[0]
        if g.g == "cx":
            b = g.q[1]
            for i in range(2 * s.n):
                xa, zb = x[i] >> a & 1, z[i] >> b & 1
                if xa & zb and (x[i] >> b & 1) == (z[i] >> a & 1): r[i] ^= 1
                x[i] ^= xa << b; z[i] ^= zb << a
            return
        for i in range(2 * s.n):
            p, q = x[i] >> a & 1, z[i] >> a & 1
            if g.g == "h": r[i] ^= p & q; x[i] ^= (p ^ q) << a; z[i] ^= (p ^ q) << a
            elif g.g == "s": r[i] ^= p & q; z[i] ^= p << a
            else: r[i] ^= {"x": q, "z": p, "y": p ^ q}[g.g]
    def mul(s, x1, z1, r1, x2, z2, r2):   # (x1 z1)(x2 z2): i^(|x1&z1|+|x2&z2|-|x3&z3|) (-1)^|z1&x2|
        x3, z3 = x1 ^ x2, z1 ^ z2; e = (x1 & z1).bit_count() + (x2 & z2).bit_count() - (x3 & z3).bit_count() + 2 * (z1 & x2).bit_count() + 2 * r1 + 2 * r2; return x3, z3, e % 4 // 2
    def p1(s, q):
        if any(s.x[i] >> q & 1 for i in range(s.n, 2 * s.n)): return .5
        t = (0, 0, 0)
        for i in range(s.n):
            if s.x[i] >> q & 1: t = s.mul(*t, s.x[i + s.n], s.z[i + s.n], s.r[i + s.n])
        return float(t[2])
    def fix(s, q, v, p):
        o = [i for i in range(s.n, 2 * s.n) if s.x[i] >> q & 1]
        if not o: return
        o = o[0]; t = s.x[o], s.z[o], s.r[o]
        for i in range(2 * s.n):
            if i != o and s.x[i] >> q & 1: s.x[i], s.z[i], s.r[i] = s.mul(s.x[i], s.z[i], s.r[i], *t)
        s.x[o - s.n], s.z[o - s.n], s.r[o - s.n] = t; s.x[o], s.z[o], s.r[o] = 0, 1 << q, v
def parts(c):
    p = [{q} for q in range(c.n)]
    for g in c.g:
        if len(g.q) > 1: h = [s for s in p if s & set(g.q)]; p = [s for s in p if not s & set(g.q)] + [set().union(*h)]
    return [(sorted(s), all(g.g in CL and not g.m for g in c.g if g.q[0] in s)) for s in sorted(p, key=min)]
def shots(c, k, seed, apart=False):
    P = parts(c) if apart else [(list(range(c.n)), all(g.g in CL and not g.m for g in c.g))]; at = {q: (i, s.index(q)) for i, (s, _) in enumerate(P) for q in s}; E = [Rows(len(s)) if r else State(len(s)) for s, r in P]; f = next((i for i, g in enumerate(c.g) if g.g in ("measure", "reset")), len(c.g)); H = Counter(); gates = f
    loc = [(at[g.q[0]][0], G(g.g, [at[q][1] for q in g.q], g.a, g.cond, g.bit, g.line, g.m)) for g in c.g]
    for p, g in loc[:f]: E[p].gate(g)
    for j in range(k):
        e = [x.copy() for x in E]; b = [0] * c.bits; r = Rng(seed * 1000003 + j)
        for p, g in loc[f:]:
            if any(b[i] != v for i, v in g.cond): continue
            gates += 1
            if g.g in ("measure", "reset"):
                w = e[p].p1(g.q[0]); v = int(r.next() < w); e[p].fix(g.q[0], v, w)
                if g.g == "measure": b[g.bit] = v
                elif v: e[p].gate(G("x", g.q))
            else: e[p].gate(g)
        H["".join(map(str, b))] += 1
    return "".join(f"{h}  {H[h]}\n" for h in sorted(H)), gates
# ---- the same or not
def differs(n, a, b):
    if n > 10:
        x, y = Rows(n), Rows(n); [x.gate(g) for g in a]; [y.gate(g) for g in b]
        for q in range(n):
            for k, w in ((q, "X"), (n + q, "Z")):
                if (x.x[k], x.z[k], x.r[k]) != (y.x[k], y.z[k], y.r[k]): return f"for qubit {q} {w} becomes something else"
        return ""
    eps = D(10) ** -40; bi = lambda i: format(i, f"0{n}b"); late = ""
    for i in range(1 << n):
        x, y = ([Z(int(j == i)) for j in range(1 << n)] for _ in "ab"); [apply(x, n, g) for g in a]; [apply(y, n, g) for g in b]; t = Z(0)
        for p, q in zip(x, y): t = t + Z(p.a, -p.b) * q
        if abs(t.n2() - 1) > eps: return f"for input {bi(i)} the result is another one"
        if i == 0: t0 = t
        elif not late and (t + t0 * Z(-1)).n2() > eps: late = f"the phase between inputs {bi(0)} and {bi(i)} is another one"
    return late
def rules(p, v=None):
    R = []
    for l in open(p, encoding="utf-8"):
        l = l.split("#")[0]
        if ":" not in l: continue
        n, r = l.split(":"); s = [[x.split() for x in k.split(";") if x.strip()] for k in r.split("->")]; R.append((n.strip(), *s))
    return R
def filled(r, v):
    L = sorted({q for s in r[1:] for g in s for q in g[2 if g[0] in ANG else 1:]}); f = lambda e: eval(re.sub(r"(\d+)(/\d+)?", r"Q('\1\2')", e), {"Q": Q, **v})
    return len(L), *[[G(g[0], [L.index(q) for q in g[2 if g[0] in ANG else 1:]], Q(f(g[1])) if g[0] in ANG else None) for g in s] for s in r[1:]]
def judge(p):
    o = []
    for r in rules(p): n, a, b = filled(r, {c: Q(271828 + 31 * ord(c) ** 2, 1000003) for c in "vwu"}); d = differs(n, a, b); o.append((r[0], d))
    return o
def fits(g, r):   # is there a place in g for the left side r?
    def go(k, i, q, v, used):
        if k == len(r): return all(j in used or not set(g[j].q) & set(q.values()) for j in range(used[0], used[-1]))
        for j in range(i, min(len(g), used[0] + 300) if used else len(g)):
            x, w = g[j], r[k]; names = w[2 if w[0] in ANG else 1:]
            if x.g == w[0]:
                q2, v2 = dict(q), dict(v); ok = True
                for n, y in zip(names, x.q):
                    if q2.setdefault(n, y) != y: ok = False
                ok &= len(set(q2.values())) == len(q2)
                if ok and w[0] in ANG:
                    if w[1].isalpha(): ok = v2.setdefault(w[1], x.a) == x.a
                    else: ok = (x.a - Q(w[1])) % 2 == 0
                if ok and go(k + 1, j + 1, q2, v2, used + [j]): return True
            if used and set(x.q) & set(q.values()): return False
        return False
    return go(0, 0, {}, {}, [])
def main(P, what, *a):
    run = lambda *w: subprocess.run([P, *map(str, w)], capture_output=True, text=True)
    if what == "state":
        c = read(a[0]); s = State(c.n); [s.gate(g) for g in c.g if g.g not in ("measure", "reset") and not g.cond]; r = run("run", a[0])
        if r.returncode: return f"run ends with {r.returncode}: {r.stderr[-200:]}"
        got = {}
        for l in r.stdout.splitlines():
            w = l.split("  ")
            if len(w) != 4 or "-0.000000" in w or not all(re.fullmatch(r"-?\d\.\d{6}", x) for x in w[1:]): return f"not a line as on the page: {l}"
            got[w[0]] = complex(float(w[1]), float(w[2])); 
            if abs(float(w[3]) - abs(s.v[int(w[0], 2)]) ** 2) > 2e-6: return f"probability of {w[0]} is {w[3]}"
        if list(got) != sorted(got): return "not in order"
        for i, v in enumerate(s.v):
            k = format(i, f"0{c.n}b"); p = abs(v) ** 2
            if k in got and abs(got[k] - v) > 2e-6: return f"{k}: {got[k]}, true is {v:.6f}"
            if k in got and p < 4e-7 or k not in got and p > 6e-7: return f"{k} with probability {p:.6f}: printed or not?"
    elif what == "gates":
        c = read(a[0]); r = run("run", a[0], "--shots", a[1], "--seed", 1, "--stats"); m = re.search(r"stats: gates=(\d+)", r.stderr); least = int(a[1]) * sum(not g.cond for g in c.g[next(i for i, g in enumerate(c.g) if g.g in ("measure", "reset")):])
        if r.returncode or not m: return f"no stats: {r.returncode} {r.stderr[-200:]}"
        if int(m[1]) < least: return f"gates={m[1]}, {least} are needed"
        if int(m[1]) > int(a[2]): return f"gates={m[1]}, more than {a[2]}"
    elif what == "simplify":
        f, rf, most, *d = a; r = run("simplify", f, "--rules", rf, "--out", "short.qc", *(["--drop", d[0]] if d else [])); L = r.stdout.split("\n")
        if r.returncode: return f"simplify ends with {r.returncode}: {r.stderr[-200:]}"
        A, B, R = read(f), read("short.qc"), rules(rf); m = re.fullmatch(r"gates (\d+) -> (\d+)", L[0])
        if not m or [len(A.g), len(B.g)] != [int(m[1]), int(m[2])]: return f"`{L[0]}`, the files have {len(A.g)} and {len(B.g)}"
        use = [l.rsplit(" ", 1) for l in L[1:1 + len(R)]]; drop = 0
        if [u[0] for u in use] != [x[0] for x in R]: return f"the rules are not listed: {L[1:]}"
        if d: drop = int(re.fullmatch(r"dropped (\d+)", L[1 + len(R)])[1])
        if len(A.g) - len(B.g) != drop + sum(int(u[1]) * (len(x[1]) - len(x[2])) for u, x in zip(use, R)): return "the numbers of the rules do not explain the gates"
        if d and any(g.a is not None and abs(g.a) < Q(d[0]) for g in B.g): return "a small angle is still there"
        for x in R:
            if fits(B.g, x[1]): return f"{x[0]} still fits"
        if len(B.g) > int(most): return f"{len(B.g)} gates, {most} are enough"
        if not d and (w := differs(A.n, A.g, B.g)): return "not the same circuit: " + w
    elif what == "refuse":
        open("short.qc", "w").close(); os.remove("short.qc"); r = run("simplify", a[0], "--rules", a[1], "--out", "short.qc"); w = "".join(f"{n}: refused, {d}\n" for n, d in judge(a[1]) if d)
        if r.returncode != 2 or os.path.exists("short.qc"): return f"exit code {r.returncode}, file written: {os.path.exists('short.qc')}"
        if r.stderr != w: return f"says {r.stderr!r}, true is {w!r}"
    elif what in ("prove", "check", "compare"):
        r = run(what, *a)
        if what == "prove": A, B = read(a[0]), read(a[1]); w = differs(A.n, A.g, B.g); want = (w or "the same") + "\n"; rc = int(bool(w))
        elif what == "check": J = judge(a[0]); want = "".join(f"{n}: {'refused, ' + d if d else 'proved'}\n" for n, d in J); rc = int(any(d for _, d in J))
        else:
            A, B = read(a[0]), read(a[1]); want = ""; rc = last = 0
            for (n, i), (_, j) in zip(A.marks, B.marks):
                w = differs(A.n, A.g[:i], B.g[:j])
                if not w: want += f"same at: {n}\n"; last = j; continue
                want += f"differs at: {n}\n{w}\n"; rc = 1
                if len(a) > 2:
                    hit = []; seg = B.g[:j]
                    for k in range(last, j):
                        g = seg[k]; inv = dict(s="sdg", sdg="s", t="tdg", tdg="t").get(g.g); o = [(f"without {g}", [])]
                        if inv: h = G(inv, g.q); o.append((f"{h} instead of {g}", [h]))
                        elif g.a is not None: h = G(g.g, g.q, -g.a); o.append((f"{h} instead of {g}", [h]))
                        elif g.g == "cx": h = G("cx", g.q[::-1]); o.append((f"{h} instead of {g}", [h]))
                        hit += [f"line {g.line}: {t}\n" for t, h in o if not differs(A.n, A.g[:i], seg[:k] + h + seg[k + 1:])]
                    want += "".join(hit) or "no single gate\n"
                break
        if (r.stdout, r.returncode) != (want, rc): return f"says {r.stdout[-300:]!r} with {r.returncode}, true is {want!r} with {rc}; {r.stderr[-200:]}"
    elif what == "threads":
        o = []
        for t in (1, 2, 3, 8):
            for cmd in (["expect", a[0], a[1], "--threads", t], ["run", a[0], "--threads", t]):
                if t != 1 or cmd[0] == "expect" or 1: r = run(*cmd); o.append((cmd[0], t, r.stdout)); 
                if r.returncode: return f"{cmd[0]} ends with {r.returncode}: {r.stderr[-200:]}"
        for c, t, x in o:
            if x != next(y for d, _, y in o if d == c): return f"{c}: {t} threads give other bytes than 1"
        if a[2] != "-":
            W = [l.rsplit("  ", 1) for l in open(a[2]).read().splitlines()]; H = [l.rsplit("  ", 1) for l in o[0][2].splitlines()]
            if [w[0] for w in W] != [h[0] for h in H]: return "not the same terms"
            for w, h in zip(W, H):
                if abs(float(w[1]) - float(h[1])) > 1e-9 or h[1] != "%.17g" % float(h[1]): return f"{h[0]}: {h[1]}, true is {w[1]}"
    return "fine"
if __name__ == "__main__": print(main(*sys.argv[1:]))
