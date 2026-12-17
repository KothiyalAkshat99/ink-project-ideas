#!/usr/bin/env python3
"""Carries out .ruler files with 400 decimals instead of exact numbers, and checks what the program says against that. Two values count as equal if they agree for 250 places.
  rcheck.py PROGRAM run FILE [--max PRODUCTS]          every answer, exact ones read and worked out
  rcheck.py PROGRAM made FILE MOVES                    how much was worked out again
  rcheck.py PROGRAM prove FILE VERDICTS                VERDICTS: proved, not, neither, joined by +; every step of a proof, every counterexample
  rcheck.py PROGRAM puzzle PUZZLE ANSWER               a `not solved` with places: is it really wrong there
Prints `fine` or the first thing that is wrong."""
import math, os, re, subprocess, sys
from decimal import Decimal as D, getcontext
from fractions import Fraction
sys.dont_write_bytecode = True; getcontext().prec = 400; EPS = D(10) ** -250
class Bad(Exception): pass
class Lost(Exception): pass
def z(x): return abs(x) < EPS
def num(s): f = Fraction(s); return D(f.numerator) / D(f.denominator)
class Geo:
    """places: name -> (text, text) for free points. Objects are dicts: kind, v (value or None), deps, name, by (how a point was made)"""
    def __init__(s, path, places=None, more=None, skip=()):
        s.places = places or {}; s.tools = {}; s.seen = set(); s.env = {}; s.q = []; s.all = []; s.n = {}; s.skip = skip; s.free = {}; s.body(path, True)
        if more: s.body(more, True)
    def body(s, path, top):
        L = [" ".join(l.split("#")[0].split()) for l in open(path, encoding="utf-8").read().split("\n")]; i = 0
        while i < len(L):
            w = L[i].split(); i += 1
            if not w: continue
            if w[0] == "tool":
                b = []
                while L[i] != "end": b.append(L[i]); i += 1
                i += 1; k = w.index("->"); s.tools[w[1]] = (w[2:k], w[k + 1:], [x for x in b if x])
            elif w[0] == "use":
                p = os.path.abspath(os.path.join(os.path.dirname(path), w[1]))
                if p not in s.seen: s.seen.add(p); s.body(p, False)
            elif not top or w[0] in s.skip: continue
            elif w[0] == "solution" and "stop" in s.skip: return
            elif w[0] in ("say", "ask"): s.q.append(L[i - 1])
            else: s.step(L[i - 1], s.env, "")
    def step(s, l, env, pre):
        new, r = l.split(" = "); new = new.split(); op, *a = r.split()
        if op in s.tools:
            p, out, b = s.tools[op]; s.n[op] = s.n.get(op, 0) + 1; inner = dict(zip(p, (env[x] for x in a))); q = f"{pre}{op}{s.n[op]}."
            for x in b: s.step(x, inner, q)
            for x, y in zip(new, out): env[x] = inner[y]
            return
        o = {"op": op, "name": pre + new[0], "deps": [env[x] for x in a if x in env] if op != "point" else [], "arg": a, "kind": "point" if op in ("point", "meet") else op}; env[new[0]] = o; s.all.append(o)
        if op == "point": s.free[new[0]] = o; o["at"] = s.places.get(new[0], tuple(a))
        s.work(o)
    def work(s, o):
        v = [d["v"] for d in o["deps"]]; o["v"] = None
        if None in v: return
        try: o["v"] = s.make(o, v)
        except Lost: pass
    def make(s, o, v):
        op = o["op"]
        if op == "point": return tuple(map(num, o["at"]))
        if op == "line":
            (a, b), (c, d) = v
            if z(a - c) and z(b - d): raise Lost
            return a, b, c - a, d - b
        if op == "circle":
            r = s.d2(v[-2], v[-1])
            if z(r): raise Lost
            return (*v[0], r)
        g, h = v[:2]; k = [d["kind"] for d in o["deps"]]; pick = o["arg"][2] if len(o["arg"]) > 2 else ""
        if k[:2] == ["line", "line"]:
            t = g[2] * h[3] - g[3] * h[2]
            if z(t): raise Lost
            u = ((h[0] - g[0]) * h[3] - (h[1] - g[1]) * h[2]) / t; return g[0] + u * g[2], g[1] + u * g[3]
        if k[0] == "line":
            x, y = g[0] - h[0], g[1] - h[1]; a = g[2] ** 2 + g[3] ** 2; b = x * g[2] + y * g[3]; c = x * x + y * y - h[2]; e = b * b - a * c
            if e < -EPS: raise Lost
            e = max(e, D(0)).sqrt() if not z(e) else D(0); P = [(g[0] + t * g[2], g[1] + t * g[3]) for t in ((-b - e) / a, (-b + e) / a)]
        else:
            x, y = h[0] - g[0], h[1] - g[1]; a = x * x + y * y
            if z(a): raise Lost
            t = (a + g[2] - h[2]) / (2 * a); e = g[2] / a - t * t
            if e < -EPS: raise Lost
            e = e.sqrt() if not z(e) else D(0); P = [(g[0] + t * x - u * y, g[1] + t * y + u * x) for u in (e, -e)]
        if pick == "near": n = v[2]; e = s.d2(P[0], n) - s.d2(P[1], n); return P[1] if e > EPS else P[0]
        return P[("first", "second").index(pick) if pick in ("first", "second") else ("left", "right").index(pick)]
    @staticmethod
    def d2(p, q): return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    def holds(s, k, v):
        if k == "same": return z(s.d2(*v))
        if k == "on": p, g = v; return z((p[0] - g[0]) * g[3] - (p[1] - g[1]) * g[2]) if len(g) == 4 else z(s.d2(p, g) - g[2])
        if k == "equal": return z(s.d2(v[0], v[1]) - s.d2(v[2], v[3]))
        if k == "right": a, b, c = v; return z((a[0] - b[0]) * (c[0] - b[0]) + (a[1] - b[1]) * (c[1] - b[1]))
        g, h = v; return z(g[2] * h[3] - g[3] * h[2])
    def values(s, l):
        w = l.split(); n = w[2:] if w[0] == "ask" or w[1] == "exact" else w[1:]; v = [s.env[x]["v"] for x in n]; return n, v
    def answer(s, l):
        n, v = s.values(l); w = l.split()
        if None in v: return f"{l}: lost"
        if w[0] == "ask": return f"{l}: {'yes' if s.holds(w[1], v) else 'no'}"
        r = list(v[0]) if len(v) == 1 else [s.d2(*v).sqrt()]
        if w[1] == "exact": return f"{' '.join(n)} = " + ", ".join(str(f) if (f := frac(x)) is not None else "?" for x in r)
        return f"{' '.join(n)} " + " ".join(dec(x) for x in r)
def dec(x): t = f"{x.quantize(D('0.000001')):f}"; return t[1:] if t.startswith("-") and not t.strip("-0.") else t
def frac(x):
    f = Fraction(x).limit_denominator(10 ** 60); return f if z(D(f.numerator) / D(f.denominator) - x) else None
def value(t):
    """reads whole numbers, + - * / brackets and sqrt"""
    T = re.findall(r"\d+|sqrt|[-+*/()]|\S", t); i = 0
    if len(t) > 2000: raise Bad(f"longer than 2000 letters: {t[:60]}...")
    def need(c):
        nonlocal i
        if i >= len(T) or T[i] != c: raise Bad(f"cannot read {t[:120]!r}")
        i += 1
    def atom():
        nonlocal i
        if i >= len(T): raise Bad(f"cannot read {t[:120]!r}")
        c = T[i]; i += 1
        if c.isdigit(): return D(c)
        if c == "-": return -atom()
        if c == "(": v = add(); need(")"); return v
        if c == "sqrt":
            need("("); v = add(); need(")")
            if v < -EPS: raise Bad("the root of something below 0")
            return max(v, D(0)).sqrt()
        raise Bad(f"cannot read {c!r} in {t[:120]!r}")
    def mul():
        nonlocal i; v = atom()
        while i < len(T) and T[i] in "*/": c = T[i]; i += 1; w = atom(); v = v * w if c == "*" else v / w
        return v
    def add():
        nonlocal i; v = mul()
        while i < len(T) and T[i] in "+-": c = T[i]; i += 1; w = mul(); v = v + w if c == "+" else v - w
        return v
    v = add()
    if i != len(T): raise Bad(f"cannot read {t[:120]!r}")
    return v
def go(cmd, rcs=(0,)):
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode not in rcs: raise Bad(f"{cmd[1]} ends with {r.returncode}: {(r.stderr or r.stdout).strip()[-200:]}")
    return r.stdout, r.stderr, r.returncode
def exact(t, v, what):
    t = t.strip(); f = frac(v)
    if f is not None and t != str(f): raise Bad(f"{what} is {f} and not {t[:100]}")
    if f is None and not z(value(t) - v): raise Bad(f"{what} is not {t[:100]}")
def run(exe, f, *o):
    out, err, _ = go([exe, "run", f] + (["--stats"] if o else [])); g = Geo(f); L = out.rstrip("\n").split("\n")
    if len(L) != len(g.q): raise Bad(f"{len(L)} answers to {len(g.q)} questions")
    for a, q in zip(L, g.q):
        if q.startswith("say exact "):
            n, v = g.values(q); h, _, t = a.partition(" = "); t = t.split(","); r = list(v[0]) if len(v) == 1 else [g.d2(*v).sqrt()]
            if h != " ".join(n) or len(t) != len(r): raise Bad(f"{a[:100]!r} for `{q}`")
            for x, y in zip(t, r): exact(x, y, q[10:])
        elif a != g.answer(q): raise Bad(f"{a!r}, true is {g.answer(q)!r}")
    if o:
        m = re.search(r"products=(\d+)", err)
        if not m: raise Bad("no stats line")
        if int(m[1]) > int(o[1]): raise Bad(f"products={m[1]}, allowed {o[1]}")
        if int(m[1]) < 10 * len(g.q): raise Bad(f"products={m[1]} cannot be true")
    return "fine"
def moved(f, moves):
    """what `move` has to print, and how many things have to be worked out"""
    g = Geo(f); old = [g.answer(q) for q in g.q]; o = list(old); made = len(g.all)
    for l in open(moves).read().split("\n"):
        w = l.split()
        if not w: continue
        p = g.free[w[0]]; p["at"] = tuple(w[1:]); d = {id(p)}
        for x in g.all:
            if id(x) in d or any(id(y) in d for y in x["deps"]): d.add(id(x)); g.work(x); made += 1
        new = [g.answer(q) for q in g.q]; o += ["move " + " ".join(w)] + [b for a, b in zip(old, new) if a != b]; old = new
    return "\n".join(o) + "\n", made, len(g.all)
def made(exe, f, moves):
    _, err, _ = go([exe, "move", f, "--moves", moves, "--stats"]); m = re.search(r"made=(\d+)", err); t, n, a = moved(f, moves)
    if not m: raise Bad("no stats line")
    every = a * (1 + sum(bool(l.strip()) for l in open(moves))); most = math.isqrt(n * every)   # halfway, as a factor, between what is needed and everything again
    if int(m[1]) > most: raise Bad(f"made={m[1]}, {n} are enough, {most} allowed")
    if int(m[1]) < a // 2: raise Bad(f"made={m[1]}, but the file alone has {a}")
    return "fine"
def canon(k, p):
    if k == "on": return (k, *sorted(p))
    a, b = sorted(p[:2]), sorted(p[2:]); return (k, *sum(sorted([a, b]), []))
def prove(exe, f, want):
    out, _, _ = go([exe, "prove", f]); g = Geo(f); Q = [q for q in g.q if q.split()[:1] == ["ask"] and q.split()[1] in ("equal", "right", "parallel")]; B = [b for b in re.split(r"\n\s*\n", out.strip()) if b.strip()]
    if len(B) != len(Q): raise Bad(f"{len(B)} answers to {len(Q)} claims")
    al = {}   # every name a thing can have -> one name
    for k, o in g.env.items(): al[k] = o["name"]
    for o in g.all: al.setdefault(o["name"], o["name"])
    obj = {o["name"]: o for o in g.all}; nm = lambda x: al[x] if x in al else (_ for _ in ()).throw(Bad(f"a proof speaks of {x}, which is not there"))
    for b, q, w in zip(B, Q, want.split("+")):
        L = [l.strip() for l in b.split("\n")]; kind, *a = q.split()[1:]
        if L[0] != "claim: " + q: raise Bad(f"{L[0]!r} instead of `claim: {q}`")
        end = {"proved": "proved", "not": "not always", "neither": "neither proved nor refuted"}[w]
        if L[-1] != end: raise Bad(f"`{q}`: {L[-1]!r}, true is {end!r}")
        if w == "neither": continue
        if w == "not":
            m = [re.fullmatch(r"(\S+) = (\S+) (\S+)", l) for l in L[1:1 + len(g.free)]]
            if None in m or {x[1] for x in m} != set(g.free) or not all(re.fullmatch(r"-?\d+(/\d+)?", t) for x in m for t in (x[2], x[3])): raise Bad(f"`{q}`: not the places of all free points")
            h = Geo(f, {x[1]: (x[2], x[3]) for x in m}); n, v = h.values(q)
            if None in v: raise Bad(f"`{q}`: the construction cannot be made in this place")
            if h.holds(kind, v): raise Bad(f"`{q}`: it is true in this place")
            if kind == "equal":
                for l, i in zip(L[1 + len(m):-1], (0, 2)):
                    s, _, t = l.partition(" = ")
                    if s.split() != n[i:i + 2]: raise Bad(f"{l!r} for {n[i:i + 2]}")
                    exact(t, h.d2(v[i], v[i + 1]).sqrt(), s)
                if len(L) != len(m) + 4: raise Bad(f"`{q}`: both sides should stand there")
            continue
        facts = {}; used = set()
        for l in L[1:-1]:
            m = re.fullmatch(r"(\d+)\s+(equal|on|right|parallel) (.+?)\s+(circle|line|chain|bisector-point|bisector|along|both-right|thales|carry) (.+)", l)
            if not m: raise Bad(f"cannot read the step {l!r}")
            i, k, p, why, ref = m[1], m[2], [nm(x) for x in m[3].split()], m[4], m[5].split(); F = canon(k, p); bad = lambda: (_ for _ in ()).throw(Bad(f"the step {l!r} does not follow"))
            if len(p) != (3 if k == "on" else 4): bad()
            if why in ("circle", "line"):
                o = obj.get(nm(ref[0])); ok = False
                if not o or o["kind"] != why: bad()
                d = [x["name"] for x in o["deps"]]
                for t in g.all:
                    if t["kind"] != "point" or not (t["op"] == "meet" and any(x is o for x in t["deps"][:2]) or why == "circle" and len(d) == 2 and t is o["deps"][1]): continue
                    ok |= F == (canon("equal", [d[0], t["name"], d[-2], d[-1]]) if why == "circle" else canon("on", [t["name"], *d]))
                if not ok: bad()
            else:
                if any(r not in facts for r in ref): raise Bad(f"the step {l!r} uses a line that is not above it")
                used |= set(ref); R = [facts[r] for r in ref]; ok = False
                def ways(f):   # all ways to read a fact
                    if f[0] == "on": x = f[1:]; return [(x[a], x[b], x[c]) for a, b, c in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))]
                    a, b, c, d = f[1:]; return [y for u in ((a, b), (b, a)) for v in ((c, d), (d, c)) for y in (u + v, v + u)]
                kinds = {"chain": ("equal",) * 2, "bisector": ("equal",) * 2, "bisector-point": ("equal", "equal", "on"), "along": ("right", "on"), "both-right": ("right",) * 2, "thales": ("on", "equal", "equal"), "carry": ("right", "parallel")}[why]
                if tuple(r[0] for r in R) != kinds: bad()
                for x in ways(R[0]):
                    for y in ways(R[1]):
                        if why == "chain": ok |= x[2:] == y[:2] and F == canon("equal", x[:2] + y[2:])
                        elif why in ("bisector", "bisector-point"):
                            if x[0] == x[2] and y[0] == y[2] and x[1] == y[1] and x[3] == y[3] and x[0] != y[0]:
                                if why == "bisector": ok |= F == canon("right", (x[0], y[0], x[1], x[3]))
                                else: ok |= any({u[1], u[2]} == {x[0], y[0]} and F == canon("equal", (u[0], x[1], u[0], x[3])) for u in ways(R[2]))
                        elif why == "along": ok |= x[0] in y and x[1] in y and (r := [t for t in y if t not in x[:2]]) and F == canon("right", (x[0], r[0], *x[2:]))
                        elif why == "both-right": ok |= x[2:] == y[2:] and F == canon("parallel", x[:2] + y[:2])
                        elif why == "carry": ok |= x[2:] == y[:2] and F == canon("right", x[:2] + y[2:])
                        elif why == "thales":
                            m_, a_, b_ = x
                            if y == (m_, a_, m_, b_): ok |= any(u[0] == u[2] == m_ and u[3] == a_ and F == canon("right", (u[1], a_, u[1], b_)) for u in ways(R[2]))
                if not ok: bad()
            facts[i] = F; last = i
        goal = canon("equal", [nm(x) for x in a]) if kind == "equal" else canon("right", [nm(a[0]), nm(a[1]), nm(a[1]), nm(a[2])]) if kind == "right" else canon("parallel", [d["name"] for x in a for d in g.env[x]["deps"]])
        if facts.get(last) != goal: raise Bad(f"`{q}`: the proof ends with something else")
        if set(facts) - used - {last}: raise Bad(f"`{q}`: step {sorted(set(facts) - used - {last})[0]} is used by nobody")
    return "fine"
def puzzle(exe, p, ans):
    out, _, rc = go([exe, "puzzle", p, ans], (1,)); L = out.strip().split("\n")
    if L[0] != "not solved": raise Bad(f"{L[0]!r} instead of `not solved`")
    m = [re.fullmatch(r"\s*(\S+) = (\S+) (\S+)", l) for l in L[1:]]; goal = [l.split()[1:] for l in open(p) if l.startswith("goal")][0]
    skip = ("puzzle", "goal", "best"); a = Geo(p, skip=skip + ("solution",))
    if None in m or {x[1] for x in m} != set(a.free): raise Bad("not the places of all free points")
    w = {x[1]: (x[2], x[3]) for x in m}; a = Geo(p, w, skip=skip + ("solution",)); b = Geo(p, w, ans, skip + ("stop",)); x = [a.env[g]["v"] for g in goal]; y = [b.env[g]["v"] for g in goal]
    if None in x: raise Bad("the puzzle itself cannot be made in this place")
    if None not in y and all(z(a.d2(u, v)) for u, v in zip(x, y)): raise Bad("in this place the student is right")
    return "fine"
if __name__ == "__main__":
    try: print(globals()[sys.argv[2]](os.path.abspath(sys.argv[1]), *sys.argv[3:]))
    except Bad as e: print(e)
    except (KeyError, ValueError, IndexError, OSError, ArithmeticError) as e: print(f"cannot read what it made: {type(e).__name__} {e}")
