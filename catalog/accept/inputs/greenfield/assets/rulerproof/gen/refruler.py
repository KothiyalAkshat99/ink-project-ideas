#!/usr/bin/env python3
"""Reference for rulerproof: exact numbers in a tower of square roots. Shows that every check can be met and measures the counted bounds. Never shown to anyone who builds the product.
BAD=<name> switches on one deliberate mistake. REF_NEAR=1: `near` exists (s4 to s7)."""
import os, random, re, sys
from fractions import Fraction as Q
from math import isqrt, gcd
BAD = os.environ.get("BAD", ""); NEAR = os.environ.get("REF_NEAR") == "1"; MAX = int(os.environ.get("REF_MAX", "30000000"))
class Fail(Exception):
    def __init__(s, rc, m): super().__init__(m); s.rc = rc
class Lost(Exception): pass
products = 0
def cnt(n=1):
    global products; products += n
    if products > MAX: raise Fail(4, "gave up, too many products")
# ---- numbers: {mask: fraction}; bit i is root i, whose square D[i] is a number in lower roots
D = []; ENC = {}; RES = []; SQ = {}
PRIMES = [p for p in range(10007, 400000, 2) if all(p % q for q in range(3, isqrt(p) + 1, 2))] if 0 else None
def primes():
    p = 1000003
    while True:
        if all(p % q for q in range(3, 1101, 2)) and pow(2, p - 1, p) == 1: yield p
        p += 2
class N:
    __slots__ = ("c",)
    def __init__(s, c): s.c = c
    def __add__(a, b): r = dict(a.c); [r.__setitem__(m, r.get(m, 0) + v) for m, v in b.c.items()]; return N({m: v for m, v in r.items() if v})
    def __neg__(a): return N({m: -v for m, v in a.c.items()})
    def __sub__(a, b): return a + -b
    def __mul__(a, b):
        r = {}; over = {}; cnt(len(a.c) * len(b.c))
        for m, v in a.c.items():
            for n, w in b.c.items():
                x = v * w; o = m & n
                if o: t = over.setdefault(o, {}); t[m ^ n] = t.get(m ^ n, 0) + x
                else: r[m ^ n] = r.get(m ^ n, 0) + x
        R = N({m: v for m, v in r.items() if v})
        for o, t in over.items(): R = R + N({m: v for m, v in t.items() if v}) * dprod(o)
        return R
    def scale(a, q): cnt(len(a.c)); return N({m: v * q for m, v in a.c.items()}) if q else N({})
    def zero(a): return not a.c
    def top(a): return max((m.bit_length() for m in a.c), default=0)
    def split(a, k): b = 1 << (k - 1); return N({m: v for m, v in a.c.items() if not m & b}), N({m ^ b: v for m, v in a.c.items() if m & b})
    def inv(a):
        k = a.top()
        if k == 0: cnt(); return N({0: 1 / a.c[0]})
        x, y = a.split(k); n = x * x - y * y * D[k - 1]; return (x - y * N({1 << (k - 1): Q(1)})) * n.inv()
    def __truediv__(a, b): return a * b.inv() if b.top() else a.scale(1 / b.c[0])
    def sign(a):
        if not a.c: return 0
        p = 64
        while True:
            v, e = enc(a, p)
            if abs(v) > e: return 1 if v > 0 else -1
            p *= 2
            if p > 1 << 20: raise Fail(4, "no sign")
    def rat(a): return a.c.get(0, Q(0)) if not a.top() else None
def dprod(o):
    if o not in SQ:
        k = o.bit_length(); r = o ^ (1 << (k - 1)); SQ[o] = D[k - 1] * dprod(r) if r else D[k - 1]
    return SQ[o]
def enc(a, p):   # value * 2^p and how wrong it can be
    v = e = 0
    for m, c in a.c.items():
        x, xe = mono(m, p + 32); t = c.numerator * x // c.denominator; v += t; e += abs(c.numerator) * xe // c.denominator + 2
    return v >> 32, (e >> 32) + 2
def mono(m, p):
    if not m: return 1 << p, 0
    if (m, p) in ENC: return ENC[m, p]
    k = m.bit_length(); r = m ^ (1 << (k - 1))
    if r: a, ae = mono(r, p); b, be = mono(1 << (k - 1), p); R = (a * b >> p, (a * be + b * ae + ae * be >> p) + 2)
    else:
        x, xe = enc(D[k - 1], 2 * p + 40); s = isqrt(max(x, 0) << 0) if 0 else isqrt(x << 40) if x > 0 else 0; s >>= 40; R = (s, (xe >> (p + 20)) + (xe // max(s, 1) >> 20) + 4) if x > xe else (s, 1 << p)
    ENC[m, p] = R; return R
def rq(x): return N({0: Q(x)} if x else {})
def modval(a, p, rs):
    v = 0
    for m, c in a.c.items():
        if c.denominator % p == 0: return None
        t = c.numerator * pow(c.denominator, -1, p) % p; i = 0
        while m:
            if m & 1: t = t * rs[i] % p
            m >>= 1; i += 1
        v = (v + t) % p
    return v
def sqrtmod(a, p):   # p = 3 mod 4
    r = pow(a, (p + 1) // 4, p); return r if r * r % p == a else None
def addroot(d):
    D.append(d); k = len(D) - 1; keep = []
    for p, rs in RES:
        v = modval(d, p, rs); r = None if v is None else sqrtmod(v, p)
        if r is not None: keep.append((p, rs + [r]))
    RES[:] = keep; g = gen[0]
    while len(RES) < 12 and len(D) < 12:
        p = next(g)
        if p % 4 != 3: continue
        rs = []
        for e in D:
            v = modval(e, p, rs); r = None if v is None else sqrtmod(v, p)
            if r is None: break
            rs.append(r)
        else: RES.append((p, rs))
    return k
gen = [primes()]
def square(x, k):   # s in the field of the first k roots with s*s = x, or None
    if not x.c: return x
    if k == 0:
        q = x.c[0]
        if q < 0: return None
        a, b = isqrt(q.numerator), isqrt(q.denominator); return N({0: Q(a, b)}) if a * a == q.numerator and b * b == q.denominator else None
    for p, rs in RES:
        v = modval(x, p, rs)
        if v and pow(v, (p - 1) // 2, p) != 1: return None
    a, b = x.split(k)
    if b.zero():
        s = square(a, k - 1)
        if s is not None: return s
        s = square(a / D[k - 1], k - 1); return None if s is None else s * N({1 << (k - 1): Q(1)})
    n = square(a * a - b * b * D[k - 1], k - 1)
    if n is None: return None
    for t in ((a + n).scale(Q(1, 2)), (a - n).scale(Q(1, 2))):
        s = square(t, k - 1)
        if s is not None and s.c: return s + (b / s).scale(Q(1, 2)) * N({1 << (k - 1): Q(1)})
    return None
def root(x):
    if not x.c: return x
    s = square(x, len(D)) if BAD != "norecog" else square(x, 0) if not x.top() else None
    if s is None: return N({1 << addroot(x): Q(1)})
    return s if s.sign() > 0 else -s
# ---- writing
def txt(a, depth=0):
    if not a.c: return "0"
    o = []
    for m in sorted(a.c, key=lambda m: (m.bit_count(), m)):
        c = a.c[m]; n, d = abs(c.numerator), c.denominator; r = "*".join(f"sqrt({txt(D[i])})" for i in range(m.bit_length()) if m >> i & 1); t = (f"{n}*{r}" if n != 1 else r) if r else str(n); o.append(("-" if c < 0 else "+") + t + (f"/{d}" if d != 1 else ""))
    return "".join(o).lstrip("+")
def dec(a, digits=6):
    s = a.sign()
    if not s: return "0." + "0" * digits
    p = 128; T = 10 ** digits
    while True:
        v, e = enc(a, p); lo, hi = ((abs(v) - e) * T * 2 + (1 << p)) >> (p + 1), ((abs(v) + e) * T * 2 + (1 << p)) >> (p + 1)
        if lo == hi or p > 2000: break
        p *= 2
    return ("-" if s < 0 and lo else "") + f"{lo // T}.{lo % T:0{digits}d}"
# ---- geometry: ("point", x, y), ("line", x, y, dx, dy), ("circle", x, y, r2)
def d2(p, q): x, y = p[1] - q[1], p[2] - q[2]; return x * x + y * y
def same(p, q): return (p[1] - q[1]).zero() and (p[2] - q[2]).zero()
def make(op, a, pick=None, near=None):
    if op == "line":
        if same(a[0], a[1]): raise Lost("same")
        return "line", a[0][1], a[0][2], a[1][1] - a[0][1], a[1][2] - a[0][2]
    if op == "circle":
        i, j = (0, 1) if len(a) == 2 else (1, 2)
        if same(a[i], a[j]): raise Lost("same", i, j)
        return "circle", a[0][1], a[0][2], d2(a[i], a[j])
    g, h = a
    if g[0] == h[0] == "line":
        det = g[3] * h[4] - g[4] * h[3]
        if det.zero(): raise Lost("parallel")
        t = ((h[1] - g[1]) * h[4] - (h[2] - g[2]) * h[3]) / det; return "point", g[1] + t * g[3], g[2] + t * g[4]
    if g[0] == "line":
        x, y = g[1] - h[1], g[2] - h[2]; A = g[3] * g[3] + g[4] * g[4]; B = x * g[3] + y * g[4]; C = x * x + y * y - h[3]; disc = B * B - A * C
        if disc.sign() < 0: raise Lost("apart")
        r = root(disc); P = [("point", g[1] + t * g[3], g[2] + t * g[4]) for t in ((-B - r) / A, (r - B) / A)]; names = ("first", "second")
    else:
        vx, vy = h[1] - g[1], h[2] - g[2]; dd = vx * vx + vy * vy
        if dd.zero(): raise Lost("apart")
        s = (dd + g[3] - h[3]) / dd.scale(Q(2)); hh = g[3] / dd - s * s
        if hh.sign() < 0: raise Lost("apart")
        r = root(hh); P = [("point", g[1] + s * vx - k * vy, g[2] + s * vy + k * vx) for k in (r, -r)]; names = ("left", "right")
    if near is not None: i = 1 if (d2(P[0], near) - d2(P[1], near)).sign() > 0 else 0; return P[i], names[i]
    return P[names.index(pick)]
KW = {"point", "line", "circle", "meet", "tool", "end", "use", "say", "ask", "exact"}; NAME = r"[A-Za-z][A-Za-z0-9']*"
class File:
    """reads and carries out; nodes = everything made, also in tools"""
    def __init__(s, path, places=None, student=None, stop=None):
        s.path = path; s.tools = {}; s.seen = set(); s.nodes = []; s.env = {}; s.out = []; s.free = []; s.uses = {}; s.made = 0; s.near = []; s.lax = places is not None; s.places = places or {}; s.steps = 0; s.user = student; s.circ = []
        s.lines = s.text(path); s.body(path, s.lines, stop)
        if student: s.body(student, s.text(student), None, True)
    def text(s, p):
        try: return open(p, encoding="utf-8").read().split("\n")
        except OSError: raise Fail(2, f"cannot open {p}")
    def err(s, at, m, where=()): raise Fail(2, f"{at[0]}:{at[1]}: {m}" + "".join(f" (in {t}, line {n})" for t, n in where))
    def readtools(s, p):
        if os.path.abspath(p) in s.seen: return
        s.seen.add(os.path.abspath(p)); L = s.text(p); i = 0
        while i < len(L):
            w = L[i].split("#")[0].split()
            if w[:1] == ["tool"]: i = s.tool(p, L, i)
            elif w[:1] == ["use"] and len(w) == 2: s.readtools(os.path.join(os.path.dirname(p), w[1]))
            i += 1
    def tool(s, p, L, i):
        m = re.fullmatch(rf"\s*tool ({NAME})((?: {NAME})+) -> ({NAME}(?: {NAME})*)\s*", " ".join(L[i].split("#")[0].split()))
        if not m or m[1] in KW: s.err((p, i + 1), "not a step")
        b = []; j = i + 1
        while j < len(L) and L[j].split("#")[0].split() != ["end"]: b.append((j + 1, L[j])); j += 1
        s.tools[m[1]] = (p, m[2].split(), m[3].split(), b); return j
    def body(s, p, L, stop, student=False):
        i = 0
        while i < len(L):
            l = " ".join(L[i].split("#")[0].split()); at = (p, i + 1); w = l.split(); i += 1
            if not w: continue
            if stop and w[0] in stop: s.rest = (i, l); return
            if student and (w[0] in ("tool", "use", "say", "ask", "goal", "best") or (len(w) > 2 and (w[2] not in ("line", "circle", "meet") or (w[2] == "circle" and len(w) > 5)))): s.err(at, f"{w[0] if w[0] in KW else w[2]} is not allowed here")
            if w[0] == "tool": i = s.tool(p, L, i - 1) + 1; continue
            if w[0] == "use" and len(w) == 2: s.readtools(os.path.join(os.path.dirname(p), w[1])); continue
            if w[0] in ("say", "ask"): s.out.append((at, l, s.question(at, w))); continue
            s.step(at, l, s.env, "", (), student)
    def node(s, deps, fn, info, at, where):
        n = {"deps": deps, "fn": fn, "info": info, "at": at, "where": where, "i": len(s.nodes), "val": None}; s.nodes.append(n); s.work(n, not s.lax); return n
    def work(s, n, strict=False):
        s.made += 1; a = [d["val"] for d in n["deps"]]; n["val"] = None
        if None in a: return
        try: n["val"] = n["fn"](a)
        except Lost as e:
            if not strict: return
            q = n["info"]["names"]; k = e.args; s.err(n["at"], {"same": lambda: "{} and {} are the same point".format(*(q[j] for j in (k[1:] or (0, 1)))), "parallel": lambda: f"{q[0]} and {q[1]} are parallel", "apart": lambda: f"{q[0]} and {q[1]} do not meet"}[k[0]](), n["where"])
    def kind(s, n): return n["info"]["kind"]
    def get(s, at, env, names, kinds, where, new=()):
        for x in names:
            if x not in env: s.err(at, f"{x} is not known", where)
        for x in new:
            if x in env: s.err(at, f"{x} is there already", where)
        for x, k in zip(names, kinds):
            if k and s.kind(env[x]) not in k.split("|"): s.err(at, f"{x} is a {s.kind(env[x])}, not a {k.split('|')[0]}", where)
        return [env[x] for x in names]
    def step(s, at, l, env, pre, where, student=False):
        m = re.fullmatch(rf"({NAME}(?: {NAME})*) = ({NAME})((?: \S+)*)", l)
        if not m: s.err(at, "not a step", where)
        new, op, a = m[1].split(), m[2], m[3].split(); bad = lambda: s.err(at, "not a step", where)
        if op in KW and len(new) != 1: bad()
        if op == "point":
            if where or len(a) != 2 or not all(re.fullmatch(r"-?\d+(/[1-9]\d*)?", x) for x in a): bad()
            s.get(at, env, [], [], where, new); pos = s.places.get(new[0], tuple(Q(x) for x in a)); n = s.node([], None, {"kind": "point", "names": a, "free": new[0], "op": "point", "name": new[0]}, at, where) if 0 else None
            info = {"kind": "point", "names": a, "free": new[0], "op": "point", "name": new[0], "pos": pos, "home": pos}; n = {"deps": [], "info": info, "at": at, "where": where, "i": len(s.nodes), "val": None}; n["fn"] = lambda _, n=info: ("point", rq(n["pos"][0]), rq(n["pos"][1])); s.nodes.append(n); s.work(n); s.free.append(n); env[new[0]] = n; return
        if op in ("line", "circle"):
            if not all(re.fullmatch(NAME, x) for x in a) or len(a) not in ((2,) if op == "line" else (2, 3)): bad()
            d = s.get(at, env, a, ["point"] * 3, where, new); s.steps += student; env[new[0]] = s.node(d, lambda v, op=op: make(op, v), {"kind": op, "names": a, "op": op, "name": pre + new[0]}, at, where); return
        if op == "meet":
            near = len(a) == 4 and a[2] == "near"
            if near and not NEAR and BAD != "oldnear":
                k = env.get(a[0]); s.err(at, f"near is gone, use {'first or second' if k and s.kind(k) == 'line' else 'left or right'} (rulerproof upgrade {s.path})" if not s.near == "upgrade" else "", where)
            if len(a) not in (2, 3) and not near or len(a) == 3 and a[2] not in ("first", "second", "left", "right"): bad()
            q = a[:2] + a[3:] if near else a[:2]; d = s.get(at, env, q, ["line|circle", "line|circle", "point"], where, new); k = tuple(s.kind(x) for x in d[:2]); pick = a[2] if len(a) == 3 else None
            if k == ("line", "line") and len(a) != 2 or k == ("line", "circle") and not (near or pick in ("first", "second")) or k == ("circle", "circle") and not (near or pick in ("left", "right")) or k == ("circle", "line"): bad()
            info = {"kind": "point", "names": a[:2], "op": "meet", "name": pre + new[0]}
            def fn(v, pick=pick, near=near, info=info):
                if near: p, info["pick"] = make("meet", v[:2], near=v[2]); return p
                return make("meet", v, pick)
            env[new[0]] = s.node(d, fn, info, at, where); info["near"] = a[3] if near else None; return
        if op not in s.tools or len(a) != len(s.tools[op][1]) or len(new) != len(s.tools[op][2]): bad()
        path, par, res, body = s.tools[op]; d = s.get(at, env, a, [None] * len(a), where, new); s.uses[op] = s.uses.get(op, 0) + 1; inner = dict(zip(par, d)); pr = f"{pre}{op}{s.uses[op]}."
        for n, t in body:
            t = " ".join(t.split("#")[0].split())
            if t: s.step((path, n), t, inner, pr, ((op, at[1]),) + where)
        for x, y in zip(new, res):
            if y not in inner: s.err((path, body[0][0] - 1), f"{y} is not known", ((op, at[1]),) + where)
            env[x] = inner[y]
    def question(s, at, w):
        g = lambda names, kinds: s.get(at, s.env, names, kinds, ()); a = w[1:]
        if w[0] == "say":
            ex = a[:1] == ["exact"]; a = a[ex:]
            if len(a) not in (1, 2): s.err(at, "not a step")
            n = g(a, ["point"] * 2); return ("exact" if ex else "say", n, a)
        k = {"same": ["point"] * 2, "on": ["point", "line|circle"], "equal": ["point"] * 4, "right": ["point"] * 3, "parallel": ["line"] * 2}.get(a[0] if a else "")
        if not k or len(a) != len(k) + 1: s.err(at, "not a step")
        return (a[0], g(a[1:], k), a[1:])
    def answer(s, o):
        at, l, (k, n, a) = o; v = [x["val"] for x in n]
        if None in v: return f"{l}: lost"
        if k in ("say", "exact"):
            r = [v[0][1], v[0][2]] if len(v) == 1 else [root(d2(*v))]; return f"{' '.join(a)} = {', '.join(map(txt, r))}" if k == "exact" else f"{' '.join(a)} {' '.join(map(dec, r))}"
        return f"{l}: {'yes' if truth(k, v) else 'no'}"
def truth(k, v):
    z = (lambda x: abs(enc(x, 64)[0]) < (1 << 24)) if BAD == "eps" else N.zero
    if k == "same": return z(v[0][1] - v[1][1]) and z(v[0][2] - v[1][2])
    if k == "on": p, g = v; return z((p[1] - g[1]) * g[4] - (p[2] - g[2]) * g[3]) if g[0] == "line" else z(d2(p, g) - g[3])
    if k == "equal": return z(d2(v[0], v[1]) - d2(v[2], v[3]))
    if k == "right": a, b, c = v; return z((a[1] - b[1]) * (c[1] - b[1]) + (a[2] - b[2]) * (c[2] - b[2]))
    g, h = v; return z(g[3] * h[4] - g[4] * h[3])
def place(q): return str(q)
# ---- moving
def dirty(F, ids):
    if BAD == "all": ids = set(range(len(F.nodes)))
    for n in F.nodes:
        if n["i"] in ids or any(d["i"] in ids for d in n["deps"]): ids.add(n["i"]); F.work(n)
def setfree(F, name, x, y):
    for n in F.free:
        if n["info"]["free"] == name: n["info"]["pos"] = (Q(x), Q(y)); dirty(F, {n["i"]}); return
    raise Fail(2, f"{name} cannot be moved")
def move(path, moves, stats):
    F = File(path); old = [F.answer(o) for o in F.out]; print("\n".join(old))
    for l in open(moves).read().split("\n"):
        w = l.split()
        if not w: continue
        setfree(F, *w); new = [F.answer(o) for o in F.out]; print("move " + " ".join(w))
        for a, b in zip(old, new):
            if a != b: print(b)
        old = new
    if stats: print(f"stats: made={F.made}", file=sys.stderr)
def play(path, keys, dump):
    F = File(path); cur = 0; out = []
    def near_int(x):   # floor(x + 1/2)
        x = x + rq(Q(1, 2)); v, _ = enc(x, 64); k = v >> 64
        for t in (k + 1, k, k - 1):
            if (x - rq(t)).sign() >= 0: return t
    def draw():
        g = [["."] * 61 for _ in range(21)]
        for n, name in reversed([(v, k) for k, v in F.env.items() if F.kind(v) == "point"]):
            if n["val"]: x, y = near_int(n["val"][1].scale(Q(2))), near_int(n["val"][2]); (abs(x) <= 30 and abs(y) <= 10) and g[10 - y].__setitem__(30 + x, name[0])
        n = F.free[cur]["info"]; out.extend(["".join(r) for r in g] + [F.answer(o) for o in F.out] + [f"{n['free']} {n['pos'][0]} {n['pos'][1]}", "---"])
    draw()
    for k in open(keys).read().split("\n"):
        if not k: continue
        if k == "quit": break
        n = F.free[cur]["info"]; f = Q(1, 10) if k.startswith("fine ") else 1; d = {"left": (Q(-1, 2), 0), "right": (Q(1, 2), 0), "up": (0, 1), "down": (0, -1)}.get(k.split()[-1])
        if k == "next": cur = (cur + 1) % len(F.free)
        elif k == "home": setfree(F, n["free"], *n["home"])
        elif d: setfree(F, n["free"], n["pos"][0] + d[0] * f, n["pos"][1] + d[1] * f)
        draw()
    open(dump, "w").write("\n".join(out) + "\n")
# ---- proofs
def canon(f):
    k, *p = f
    if k == "on": return (k, *sorted(p))
    a, b = sorted(p[:2]), sorted(p[2:]); return (k, *sum(sorted([a, b]), []))
def derive(F, goals):
    facts = {}; order = []
    def add(f, why, refs):
        f = canon(f)
        if f[0] == "on" and len(set(f[1:])) < 3 or f[0] != "on" and (f[1] == f[2] or f[3] == f[4]) or f[0] != "on" and f[1:3] == f[3:5]: return
        if f not in facts: facts[f] = (why, refs); order.append(f)
    nm = lambda n: n["info"].get("alias") or n["info"]["name"]
    for k, n in F.env.items(): n["info"].setdefault("alias", k)
    for n in F.nodes:
        i = n["info"]
        if i["op"] == "circle": O, *r = n["deps"]; r = (O, r[0]) if len(r) == 1 else r; on = [n["deps"][1]] if len(n["deps"]) == 2 else []; i["fact"] = lambda P, O=O, r=r: ("equal", nm(O), nm(P), nm(r[0]), nm(r[1]))
        if i["op"] == "line": i["fact"] = lambda P, d=n["deps"]: ("on", nm(P), nm(d[0]), nm(d[1]))
        if i["op"] == "meet":
            for g in n["deps"][:2]: add(g["info"]["fact"](n), f"{g['info']['op']} {nm(g)}", ())
    done = 0; pts = sorted({nm(n) for n in F.nodes if n["info"]["kind"] == "point"}); limit = 60000
    while done < len(order) and not all(g in facts for g in goals):
        new = order[done:]; done = len(order); E = [f for f in order if f[0] == "equal"]; O = [f for f in order if f[0] == "on"]; R = [f for f in order if f[0] == "right"]; P = [f for f in order if f[0] == "parallel"]; nw = set(new)
        if len(order) > limit: break
        seg = {}; [seg.setdefault(x, []).append((f, y)) for f in E for x, y in ((f[1:3], f[3:5]), (f[3:5], f[1:3]))]
        for s, L in list(seg.items()):
            for f, a in L:
                for g, b in L:
                    if a < b and (f in nw or g in nw): add(("equal", *a, *b), "chain", (f, g))
        eqd = {}   # (A,B) -> points equally far
        for f in E:
            for x, y in ((f[1:3], f[3:5]),):
                for p in set(x) & set(y):
                    a = x[0] if x[1] == p else x[1]; b = y[0] if y[1] == p else y[1]
                    if a != b: eqd.setdefault(tuple(sorted((a, b))), []).append((p, f))
        for (a, b), L in eqd.items():
            for i, (p, f) in enumerate(L):
                for q, g in L[:i]:
                    if BAD != "nobis": add(("right", p, q, a, b), "bisector", (f, g))
                    for o in O:
                        if p in o[1:] and q in o[1:]: r = [z for z in o[1:] if z not in (p, q)][0]; add(("equal", r, a, r, b), "bisector-point", (f, g, o))
            for o in O:
                if a in o[1:] and b in o[1:]:
                    m = [z for z in o[1:] if z not in (a, b)][0]; e = [f for p, f in L if p == m]
                    if e:
                        for c in pts:
                            for t in (a, b):
                                k = canon(("equal", m, c, m, t))
                                if c not in (a, b, m) and k in facts and BAD != "nothales": add(("right", c, a, c, b), "thales", (o, e[0], k))
        for r in R:
            for x, y in ((r[1:3], r[3:5]), (r[3:5], r[1:3])):
                for o in O:
                    if x[0] in o[1:] and x[1] in o[1:]: z = [t for t in o[1:] if t not in x][0]; [add(("right", p, z, *y), "along", (r, o)) for p in x]
                for q in R:
                    for u, v in ((q[1:3], q[3:5]), (q[3:5], q[1:3])):
                        if y == v and x != u: add(("parallel", *x, *u), "both-right", (r, q))
                for q in P:
                    for u, v in ((q[1:3], q[3:5]), (q[3:5], q[1:3])):
                        if y == u: add(("right", *x, *v), "carry", (r, q))
    return facts
def prove(path):
    F = File(path); C = [o for o in F.out if o[2][0] in ("equal", "right", "parallel")]
    def goal(o): k, n, a = o[2]; nm = lambda x: x["info"].get("alias") or x["info"]["name"]; return (k, *a) if k == "equal" else (k, a[0], a[1], a[1], a[2]) if k == "right" else (k, *(nm(d) for g in n for d in g["deps"]))
    for k, n in F.env.items(): n["info"].setdefault("alias", k)
    G = [canon(goal(o)) for o in C]; facts = derive(F, G); first = True
    for o, g in zip(C, G):
        if not first: print()
        first = False; print("claim: " + o[1])
        if g in facts:
            num = {}
            def show(f):
                if f in num: return num[f]
                why, refs = facts[f]; r = [show(x) for x in refs]; num[f] = len(num) + 1; print(f"  {num[f]}  {' '.join(f)}  {' '.join([why] + [str(x) for x in r])}"); return num[f]
            show(g); print("proved"); continue
        rnd = random.Random(5); hit = False
        for t in range(60):
            pl = {} if t == 0 and BAD != "never" else {n["info"]["free"]: (Q(rnd.randint(-9, 9), rnd.choice((1, 1, 2))), Q(rnd.randint(-9, 9))) for n in F.free}
            try: H = File(path, pl)
            except Fail: continue
            q = [x for x in H.out if x[0] == o[0]][0]; v = [x["val"] for x in q[2][1]]
            if None in v or q[2][0] != "parallel" and len({id(x) for x in v}) < 2: continue
            if not truth(q[2][0], v):
                for n in H.free: print(f"  {n['info']['free']} = {n['info']['pos'][0]} {n['info']['pos'][1]}")
                if q[2][0] == "equal": a = q[2][2]; [print(f"  {a[i]} {a[i + 1]} = {txt(root(d2(v[i], v[i + 1])))}") for i in (0, 2)]
                print("not always"); hit = True; break
            if BAD == "onlyhere": break
        if not hit: print("neither proved nor refuted")
# ---- upgrade, puzzles
def upgrade(path):
    global NEAR; NEAR = True; F = File(path); L = open(path, encoding="utf-8").read().split("\n"); tl = {}; rc = 0; said = False; cur = None
    for i, l in enumerate(L):
        w = l.split("#")[0].split()
        if "near" not in w or "meet" not in w: continue
        u = {n["info"].get("pick") for n in F.nodes if n["at"] == (path, i + 1) and n["info"].get("near")}; who = w[w.index("near") + 1]; said = True
        if len(u) == 1 and None not in u: x = u.pop(); L[i] = re.sub(r"near(\s+)" + re.escape(who) + r"(?=\s|#|$)", x, l, count=1); print(f"line {i + 1}: near {who} -> {x}")
        else: print(f"line {i + 1}: near {who} depends on the use"); rc = 1
    if not said: print("nothing to do")
    open(path, "w", encoding="utf-8").write("\n".join(L)); return rc
def puzzle(pz, ans):
    L = open(pz, encoding="utf-8").read().split("\n"); meta = {w[0]: w[1:] for w in (l.split("#")[0].split() for l in L) if w and w[0] in ("goal", "best")}; rnd = random.Random(7)
    class Given(File):
        def text(s, p): return [l for l in File.text(s, p) if l.split()[:1] != ["puzzle"]] if p == pz else File.text(s, p)
    def both(places):
        full = Given(pz, places, None, None) if 0 else None
        class A(Given):
            def text(s, p):
                t = File.text(s, p); return ["" if l.split()[:1] in (["puzzle"], ["solution"], ["goal"], ["best"]) else l for l in t] if p == pz else t
        class B(Given):
            def text(s, p):
                t = File.text(s, p)
                if p != pz: return t
                k = [i for i, l in enumerate(t) if l.split()[:1] == ["solution"]][0]; return ["" if l.split()[:1] == ["puzzle"] else l for l in t[:k]]
        return A(pz, places), B(pz, places, ans)
    X, Y = both(None); lost = None
    for g in meta["goal"]:
        if g not in Y.env: print(f"{g} is missing"); return 1
    t = 0; n = 0
    while n < (1 if BAD == "oneplace" else 11):
        pl = None if n == 0 else {f["info"]["free"]: (Q(rnd.randint(-8, 8)), Q(rnd.randint(-8, 8), rnd.choice((1, 2)))) for f in X.free}; t += 1
        if t > 400: break
        if pl is not None and len(set(pl.values())) < len(pl): continue
        try: X, Y = both(pl)
        except Fail as e:
            if n == 0: raise
            continue
        gx = [X.env[g]["val"] for g in meta["goal"]]
        if None in gx: continue
        n += 1; gy = [Y.env[g]["val"] for g in meta["goal"]]
        if None in gy or not all(b[0] == "point" and same(a, b) for a, b in zip(gx, gy)): print("not solved"); [print(f"{f['info']['free']} = {f['info']['pos'][0]} {f['info']['pos'][1]}") for f in X.free]; return 1
    b = int(meta["best"][0]); s = Y.steps; print(f"solved in {s} steps, " + ("as good as the best" if s == b else f"the best is {b}" if s > b else "better than the best")); return 0
def main(a):
    o = {a[i]: a[i + 1] for i in range(len(a) - 1) if a[i] in ("--moves", "--keys", "--dump")}; st = "--stats" in a; a = [x for i, x in enumerate(a) if not x.startswith("--") and not (i and a[i - 1] in o)]
    if not a: print("rulerproof run|move|play|prove|upgrade|puzzle"); return 0
    if a[0] == "run":
        F = File(a[1]); print("\n".join([F.answer(x) for x in F.out])) if F.out else None; st and print(f"stats: products={products}", file=sys.stderr)
    elif a[0] == "move": move(a[1], o["--moves"], st)
    elif a[0] == "play": play(a[1], o["--keys"], o["--dump"])
    elif a[0] == "prove": prove(a[1])
    elif a[0] == "upgrade": return upgrade(a[1])
    elif a[0] == "puzzle": return puzzle(a[1], a[2])
    return 0
if __name__ == "__main__":
    sys.setrecursionlimit(20000)
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(e, file=sys.stderr); sys.exit(e.rc)
