#!/usr/bin/env python3
"""Runs the planner and walks its plans by itself; knows nothing of how they were made.
  gridcheck.py EXE alone FLOOR TEAM                     shortest ways, text and plan file
  gridcheck.py EXE plan FLOOR TEAM [--best] [--within W --known N] [--looked MAX] [--first NAME] [--gone LINE]
  gridcheck.py EXE assign FLOOR TEAM ORDERS
  gridcheck.py EXE repair PLAN NAME@T
  gridcheck.py EXE shift FLOOR TEAM ORDERS
Run it in the folder the paths are meant for. Prints `fine ...` or the first thing that is wrong."""
import os, re, subprocess, sys
from collections import deque
BIG = 10 ** 9
class Bad(Exception): pass
def lines(p): return [l.split("#")[0].split() for l in open(p, encoding="utf-8")]
class Floor:
    def __init__(s, p):
        s.g = [l.rstrip("\r\n") for l in open(p) if l.strip()]; s.shut = {}; s.no = set(); s.last = 0; q = p[:p.rindex(".")] + ".closed"
        for w in lines(q) if os.path.exists(q) else []:
            if not w: continue
            if w[0] == "oneway":
                (a, b), (c, d) = sq(w[1]), sq(w[3]); dx, dy = (c > a) - (c < a), (d > b) - (d < b)
                while (a, b) != (c, d): s.no.add(((a + dx, b + dy), (a, b))); a += dx; b += dy
            else:
                a, b = w[0].split(".."); s.last = max(s.last, int(b or a) + 1)
                for x in w[1:]: s.shut.setdefault(sq(x), []).append((int(a), int(b) if b else BIG))
    def ok(s, c): return 0 <= c[1] < len(s.g) and 0 <= c[0] < len(s.g[c[1]]) and s.g[c[1]][c[0]] == "."
    def closed(s, c, t): return any(a <= t <= b for a, b in s.shut.get(c, ()))
    def nb(s, c): return [d for d in ((c[0], c[1] - 1), (c[0] + 1, c[1]), (c[0], c[1] + 1), (c[0] - 1, c[1])) if s.ok(d) and (c, d) not in s.no]
def sq(w):
    m = re.fullmatch(r"(\d+),(\d+)", w)
    if not m: raise Bad(f"not a square: {w}")
    return int(m[1]), int(m[2])
def nm(c): return f"{c[0]},{c[1]}"
def team(p):
    T = []
    for w in lines(p):
        if w: T.append((w[0].rstrip("!"), sq(w[1]), [sq(x) for x in w[2:] if x != ">"]))
    return T
def alone(F, start, stops, t0=0):   # fewest steps with the floor to itself, closings included
    def adv(c, k):
        while k < len(stops) and stops[k] == c: k += 1
        return k
    goal = stops[-1] if stops else start; free = max([b + 1 for a, b in F.shut.get(goal, ())] or [0]); s = (start, adv(start, 0)); q = {s}; t = t0
    while q:
        if t >= free and (goal, len(stops)) in q: return t
        n = set()
        for c, k in q:
            for d in F.nb(c) + [c]:
                if not F.closed(d, t + 1): n.add((d, adv(d, k)))
        q = n; t += 1
        if t > 4000: return None
def dist(F, a):
    d = {a: 0}; q = deque([a])
    while q:
        c = q.popleft()
        for b in F.nb(c):
            if b not in d: d[b] = d[c] + 1; q.append(b)
    return d
def plan(p):
    L = [l.split() for l in open(p, encoding="utf-8").read().splitlines() if l.strip()]
    if len(L) < 2 or L[0][0] != "floor" or L[1][0] != "team": raise Bad("the first two lines of the plan are not floor and team")
    return L[0][1], L[1][1], [(w[0][:-1], [sq(x) for x in w[1:]]) for w in L[2:]]
def at(p, t): return p[t] if t < len(p) else p[-1]
def walk(F, T, P, stops=True, skip=None, trim=True):
    if [n for n, _ in P] != [t[0] for t in T]: raise Bad("the plan has not one line per robot in the order of the team")
    for (n, p), (_, s, z) in zip(P, T):
        if not p or p[0] != s: raise Bad(f"{n} does not start at {nm(s)}")
        for t, c in enumerate(p):
            if not F.ok(c): raise Bad(f"{n} stands in a shelf at {t}: {nm(c)}")
            if t and c != p[t - 1] and c not in F.nb(p[t - 1]): raise Bad(f"{n} cannot go from {nm(p[t - 1])} to {nm(c)}")
        for t in range(max(len(p), F.last + 1)):
            if F.closed(at(p, t), t): raise Bad(f"{n} stands on {nm(at(p, t))} at {t}, which is closed")
        if stops and n != skip:
            k = 0; done = 0
            for t, c in enumerate(p):
                while k < len(z) and z[k] == c: k += 1; done = t
            if k < len(z): raise Bad(f"{n} never gets to {nm(z[k])}")
            if p[-1] != (z[-1] if z else s): raise Bad(f"{n} does not stay on its last square")
            if trim and len(p) > 1 and len(p) - 1 > done and p[-2] == p[-1]: raise Bad(f"{n} has arrived before its line ends")
    N = max(len(p) for _, p in P)
    for t in range(N):
        w = {}
        for n, p in P:
            c = at(p, t)
            if c in w: raise Bad(f"{w[c][0]} and {n} both on {nm(c)} at {t}")
            w[c] = (n, at(p, t + 1))
        for c, (n, d) in w.items():
            if d != c and d in w and w[d][1] == c: raise Bad(f"{n} and {w[d][0]} change places between {nm(c)} and {nm(d)} at {t}")
    return sum(len(p) - 1 for _, p in P)
def run(cmd, rc=0):
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode != rc: raise Bad(f"{' '.join(cmd[1:3])} ends with {r.returncode}: {(r.stderr or r.stdout).strip()[:200]}")
    return r.stdout, r.stderr
def said(out, word):
    m = re.search(rf"^{word} +(\d+)\s*$", out, re.M)
    if not m: raise Bad(f"no line `{word} N` in {out[:150]!r}")
    return int(m[1])
def main(exe, what, *a):
    opt = {}; pos = []; i = 0
    while i < len(a):
        if a[i] == "--best": opt["best"] = 1
        elif a[i][:2] == "--": i += 1; opt[a[i - 1][2:]] = a[i]
        else: pos.append(a[i])
        i += 1
    out = "made.plan"
    if os.path.exists(out): os.remove(out)
    if what in ("alone", "plan"):
        F = Floor(pos[0]); T = team(pos[1]); ways = [alone(F, s, z) for _, s, z in T]; cmd = [exe, what, *pos, "--out", out]
        if what == "alone":
            o, _ = run(cmd); want = "".join(f"{t[0]} {w}\n" for t, w in zip(T, ways)) + f"steps {sum(ways)}\n"
            if o.split() != want.split(): raise Bad(f"printed {o!r}, true is {want!r}")
            f, t, P = plan(out)
            if (f, t) != tuple(pos): raise Bad("the names in the plan are not the ones typed")
            for (n, p), x, w in zip(P, T, ways):
                if walk(F, [x], [(n, p)]) != w: raise Bad(f"{n} has not a shortest way")
            return "fine, " + o.strip().splitlines()[-1]
        if "best" in opt: cmd.append("--best")
        if "within" in opt: cmd += ["--within", opt["within"]]
        if "looked" in opt: cmd.append("--stats")
        o, e = run(cmd); f, t, P = plan(out)
        if (f, t) != tuple(pos): raise Bad("the names in the plan are not the ones typed")
        n = walk(F, T, P)
        if said(o, "steps") != n: raise Bad(f"it says {said(o, 'steps')} steps, the plan has {n}")
        if "within" in opt:
            lo = said(o, "at least"); known = int(opt["known"])
            if lo > known: raise Bad(f"`at least {lo}` is not true, there is a plan with {known}")
            if n > float(opt["within"]) * lo + 1e-6: raise Bad(f"{n} steps are more than {opt['within']} times {lo}")
        elif said(o, "alone") != sum(ways): raise Bad(f"alone should be {sum(ways)}: {o!r}")
        if "gone" in opt and opt["gone"] not in e: raise Bad(f"stderr has not the line `{opt['gone']}`: {e[:200]!r}")
        if "first" in opt and "first is gone" in e: return "fine, first is gone"
        if "first" in opt:
            k = [x[0] for x in T].index(opt["first"])
            if len(P[k][1]) - 1 != ways[k]: raise Bad(f"{opt['first']} needs {len(P[k][1]) - 1} steps, its shortest way has {ways[k]}")
        if "looked" in opt:
            m = re.search(r"looked_at=(\d+)", e)
            if not m: raise Bad("no stats line")
            if int(m[1]) > int(opt["looked"]): raise Bad(f"looked_at={m[1]}, allowed {opt['looked']}")
            if int(m[1]) < 2 * len(T): raise Bad(f"looked_at={m[1]} cannot be true")
        return f"fine, steps {n}" if "best" in opt else "fine"
    if what == "assign":
        F = Floor(pos[0]); T = team(pos[1]); O = {n: (s, z[0]) for n, s, z in team(pos[2])}; o, _ = run([exe, "assign", *pos, "--out", "made.team"]); L = [l.split() for l in o.strip().splitlines()]; N = team("made.team"); got = []; s = 0
        if [l[0] for l in L[:len(T)]] != [t[0] for t in T] or [t[0] for t in N] != [t[0] for t in T]: raise Bad("not one line per robot in the order of the team")
        for l, (n, st, _), (_, a, z) in zip(L, T, N):
            if a != st: raise Bad(f"{n} starts somewhere else in the new file")
            if l[1:] == ["-"]:
                if z: raise Bad(f"{n} has no order and a way")
                continue
            p, d = O[l[1]]; c = dist(F, st)[p] + dist(F, p)[d]
            if z != [p, d]: raise Bad(f"the way of {n} is not order {l[1]}")
            if int(l[2]) != c: raise Bad(f"{n} with {l[1]} is {c}, not {l[2]}")
            got.append(l[1]); s += c
        if len(set(got)) != len(got) or len(got) != min(len(T), len(O)): raise Bad("orders given twice or not at all")
        left = [x for x in O if x not in got]; tail = ([["left:"] + left] if left else []) + [["sum", str(s)]]
        if L[len(T):] != tail: raise Bad(f"at the end there should be {tail}")
        return f"fine, sum {s}"
    if what == "repair":
        f, t, P = plan(pos[0]); F = Floor(f); T = team(t); b, k = pos[1].split("@"); k = int(k); o, _ = run([exe, "repair", pos[0], "--broken", pos[1], "--out", out]); f2, t2, Q = plan(out); A = dict(P); B = dict(Q)
        if (f2, t2) != (f, t): raise Bad("the new plan names other files")
        n = walk(F, T, Q, skip=b, trim=False); ch = [x for x, _ in P if x != b and A[x] != B[x]]
        for x, p in Q:
            if [at(p, i) for i in range(k + 1)] != [at(A[x], i) for i in range(k + 1)]: raise Bad(f"{x} is changed before {k}")
        if B[b] != A[b][:k + 1]: raise Bad(f"{b} does not stop at {nm(at(A[b], k))} at {k}")
        want = "changed: " + (" ".join(ch) or "nobody")
        if o.split("\n")[0].split() != want.split(): raise Bad(f"printed {o!r}, but `{want}` is true")
        if said(o, "steps") != n: raise Bad(f"it says {o!r}, the plan has {n} steps")
        return f"fine, {len(ch)} changed"
    if what == "shift":
        F = Floor(pos[0]); T = [(n, s, []) for n, s, _ in team(pos[1])]; O = [(int(w[0]), w[1], sq(w[2]), sq(w[4])) for w in lines(pos[2]) if w]; o, _ = run([exe, "shift", *pos, "--out", out, "--log", "made.log"]); _, _, P = plan(out); walk(F, T, P, stops=False); A = dict(P); L = [l.split() for l in open("made.log") if l.strip()]
        if [l[0] for l in L] != [x[1] for x in O]: raise Bad("the log has not one line per order in the order of the file")
        busy = {}; s = i = end = 0
        for (t, n, a, b), l in zip(O, L):
            p, d = int(l[2]), int(l[3])
            if p < t: raise Bad(f"{n} is picked up at {p}, it came at {t}")
            if d < p or at(A[l[1]], p) != a or at(A[l[1]], d) != b: raise Bad(f"{l[1]} is not where it should be for {n}")
            busy.setdefault(l[1], []).append((p, d, n)); s += d - t; end = max(end, d); i += dist(F, a)[b]
        for r, v in busy.items():
            v.sort()
            for x, y in zip(v, v[1:]):
                if y[0] < x[1]: raise Bad(f"{r} has {x[2]} and {y[2]} at the same time")
        if max(len(p) for _, p in P) - 1 > end: raise Bad("the plan goes on after the last order")
        if o.split() != f"done {len(O)} orders at {end}, waiting {s / len(O):.1f}".split(): raise Bad(f"printed {o!r}, true is {end} and {s / len(O):.1f}")
        if s > 5 * i: raise Bad(f"waiting {s / len(O):.1f}, five times the pure way is {5 * i / len(O):.1f}")
        return "fine"
if __name__ == "__main__":
    try: print(main(*sys.argv[1:]))
    except Bad as e: print(e)
    except (KeyError, ValueError, IndexError, OSError) as e: print(f"cannot read what it made: {type(e).__name__} {e}")
