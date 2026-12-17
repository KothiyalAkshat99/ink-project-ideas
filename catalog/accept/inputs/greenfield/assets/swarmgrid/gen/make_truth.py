#!/usr/bin/env python3
"""Plans for samples/ and check_inputs/, and truth/. usage: make_truth.py PROGRAM [OUTDIR]   (PROGRAM: refgrid.cpp compiled; it writes the plans. The pictures and the list of meetings are made here, by a few lines of Python.)"""
import os, shutil, subprocess, sys, tempfile
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
import gridcheck as g
def show(p, t):
    f, _, P = g.plan(p); F = g.Floor(f); s = [list(l) for l in F.g]
    for n, q in P: x, y = g.at(q, t); s[y][x] = "*" if s[y][x] != "." else n[0].upper() if t >= len(q) - 1 else n[0]
    return f"time {t}\n" + "".join("".join(l) + "\n" for l in s)
def meets(p):
    f, _, P = g.plan(p); F = g.Floor(f); L = max(len(q) for _, q in P); o = []
    for t in range(max(L, F.last + 1)):
        for i, (n, q) in enumerate(P):
            for m, r in P[i + 1:]:
                if t >= L: continue
                a, b, c, d = g.at(q, t), g.at(r, t), g.at(q, t + 1), g.at(r, t + 1)
                if a == b: o.append(f"{t} {n} {m} at {g.nm(a)}")
                elif (a, b) == (d, c): o.append(f"{t} {n} {m} between {g.nm(a)} and {g.nm(b)}")
        for n, q in P:
            a = g.at(q, t)
            if F.closed(a, t) and not (t and g.at(q, t - 1) == a and F.closed(a, t - 1)): o.append(f"{t} {n} closed {g.nm(a)}")
            if (a, g.at(q, t + 1)) in F.no: o.append(f"{t} {n} wrong way {g.nm(a)} to {g.nm(g.at(q, t + 1))}")
    return "\n".join(o + [f"{len(o)} meetings"]) + "\n"
def main(exe, out=A):
    w = tempfile.mkdtemp()
    for d in ("samples", "check_inputs"):
        for x in ("floors", "teams", "orders"): shutil.copytree(os.path.join(A, d, x), os.path.join(w, x), dirs_exist_ok=True)
    os.chdir(w); os.makedirs("plans")
    def plan(dst, fl, tm, what="plan", head=None, env="1.2"):
        subprocess.run([exe, what, f"floors/{fl}.txt", f"teams/{tm}.txt", "--out", "x"], check=True, env={**os.environ, "REF_W": env}, stdout=subprocess.DEVNULL); s = open("x").read()
        if head: s = s.replace(f"floor floors/{fl}.txt", f"floor floors/{head}.txt")
        q = os.path.join(out, dst); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "w").write(s); open("plans/" + os.path.basename(q), "w").write(s)
    plan("samples/plans/thursday.txt", "hall", "hall-12"); plan("check_inputs/plans/crowd.txt", "hall", "hall-25", "alone"); plan("check_inputs/plans/emene-old.txt", "hall", "emene-16", "alone", "emene"); plan("check_inputs/plans/pocket.txt", "pocket", "pocket", "alone")
    for k in ("room-5", "room-6", "r2", "r3"): plan(f"check_inputs/plans/{k}.txt", "rooms/" + k, "rooms/" + k)
    def put(n, s): q = os.path.join(out, "truth", n + ".txt"); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "w").write(s)
    put("meets_crowd", meets("plans/crowd.txt")); put("meets_pocket", meets("plans/pocket.txt")); put("meets_emene", meets("plans/emene-old.txt")); put("meets_thursday", meets("plans/thursday.txt")); put("show_crowd", show("plans/crowd.txt", 6)); put("show_pocket", show("plans/pocket.txt", 4)); shutil.rmtree(w)
if __name__ == "__main__": main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else A)
