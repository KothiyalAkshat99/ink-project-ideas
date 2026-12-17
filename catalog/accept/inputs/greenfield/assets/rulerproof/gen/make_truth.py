#!/usr/bin/env python3
"""truth/, made by the 400-decimal machine of check_inputs/tools/rcheck.py and not by the reference. usage: make_truth.py [OUTDIR]"""
import os, re, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
import rcheck as c
from decimal import Decimal as D, ROUND_FLOOR
from fractions import Fraction as Q
OUT = sys.argv[1] if len(sys.argv) > 1 else A; os.chdir(A)
def put(n, s): p = os.path.join(OUT, "truth", n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
def run(f): g = c.Geo(f); return "".join(g.answer(q) + "\n" for q in g.q)
for n, f in (("first", "samples/first.ruler"), ("flag", "samples/flag.ruler"), ("kite", "check_inputs/run/kite.ruler"), ("order", "check_inputs/run/order.ruler"), ("fractions", "check_inputs/run/fractions.ruler"), ("lesson", "samples/lesson.ruler"), ("inside", "check_inputs/run/inside.ruler"), ("beside", "check_inputs/run/beside.ruler"), ("dorji", "samples/exact/dorji.ruler"), ("nearly", "check_inputs/exact/nearly.ruler"), ("touch", "check_inputs/homework/touch.ruler"), ("near", "samples/near.ruler"), ("both", "check_inputs/near/both.ruler"), ("tool", "check_inputs/near/tool.ruler")): put(f"run_{n}.txt", run(f))
for n, f, m in (("pond", "check_inputs/move/pond.ruler", "check_inputs/move/pond.moves"), ("apart", "check_inputs/move/apart.ruler", "check_inputs/move/apart.moves")): put(f"move_{n}.txt", c.moved(f, m)[0])
def play(f, keys):
    g = c.Geo(f); F = list(g.free.values()); home = {o["name"]: o["at"] for o in F}; cur = 0; o = []; fl = lambda x: int((x + D("0.5") + D(10) ** -200).to_integral_value(ROUND_FLOOR))
    def work(): [g.work(x) for x in g.all]
    def draw():
        s = [["."] * 61 for _ in range(21)]
        for k, v in reversed(g.env.items()):
            if v["kind"] == "point" and v["v"]:
                x, y = fl(v["v"][0] * 2), fl(v["v"][1])
                if abs(x) <= 30 and abs(y) <= 10: s[10 - y][30 + x] = k[0]
        o.extend(["".join(r) for r in s] + [g.answer(q) for q in g.q] + [" ".join([F[cur]["name"], *map(str, map(Q, F[cur]["at"]))]), "---"])
    draw()
    for k in open(keys).read().split("\n"):
        if k == "quit": break
        if not k: continue
        p = F[cur]; m = Q(1, 10) if k[:5] == "fine " else 1; d = {"left": (Q(-1, 2), 0), "right": (Q(1, 2), 0), "up": (0, 1), "down": (0, -1)}.get(k.split()[-1])
        if k == "next": cur = (cur + 1) % len(F)
        elif k == "home": p["at"] = home[p["name"]]; work()
        else: p["at"] = tuple(str(Q(a) + b * m) for a, b in zip(p["at"], d)); work()
        draw()
    return "\n".join(o) + "\n"
for n, f in (("play", "samples/play.ruler"), ("far", "samples/play.ruler"), ("apart", "check_inputs/keys/apart.ruler")): put(f"play_{n}.txt", play(f, f"check_inputs/keys/{n}.txt"))
def upgraded(f):   # only for files where every near is used the same way
    g = c.Geo(f); L = open(f, encoding="utf-8").read().split("\n"); said = []
    for i, l in enumerate(L):
        m = re.match(r"\s*(\S+) = meet\s+(\S+)\s+(\S+)\s+near\s+(\S+)", l)
        if not m: continue
        o = [x for x in g.all if x["name"].split(".")[-1] == m[1] and "near" in x["arg"]][0]; v = [d["v"] for d in o["deps"]]; w = ("first", "second") if o["deps"][0]["kind"] == "line" else ("left", "right")
        t = [k for k in w if (p := g.make({**o, "arg": [*o["arg"][:2], k]}, v)) and c.z(g.d2(p, o["v"]))][0]; L[i] = re.sub(r"near\s+" + re.escape(m[4]), t, l, count=1); said.append(f"line {i + 1}: near {m[4]} -> {t}")
    return "\n".join(said) + "\n", "\n".join(L)
for n, f in (("near", "samples/near.ruler"), ("both", "check_inputs/near/both.ruler"), ("tool", "check_inputs/near/tool.ruler")): a, b = upgraded(f); put(f"upgrade_{n}.txt", a + b)
