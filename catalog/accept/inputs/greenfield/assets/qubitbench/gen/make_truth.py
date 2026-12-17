#!/usr/bin/env python3
"""truth/ and check_inputs/want/, made by check_inputs/tools/qcheck.py and not by the reference. usage: make_truth.py [OUTDIR]; about two minutes"""
import os, sys
from fractions import Fraction as Q
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
import qcheck as q
OUT = sys.argv[1] if len(sys.argv) > 1 else A; os.chdir(A); S, K = "samples/", "check_inputs/"
def put(n, s): p = os.path.join(OUT, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s)
put("truth/bell.txt", "00  0.707107  0.000000  0.500000\n11  0.707107  0.000000  0.500000\n")
for n, f, k, s in (("teleport", S + "teleport.qc", 1000, 7), ("grover", S + "others/grover.qasm", 500, 3), ("adder", S + "others/adder.qasm", 20, 1), ("again", K + "measure/again.qc", 2000, 12), ("iff", K + "measure/iff.qasm", 1500, 5), ("repetition", S + "codes/repetition.qc", 20, 4), ("wide", S + "codes/wide.qc", 400, 1), ("mixed", K + "codes/mixed.qc", 500, 9), ("thousand", K + "codes/thousand.qc", 5, 2), ("two", S + "parts/two.qc", 400, 2), ("small", K + "parts/small.qc", 300, 6)): put(f"truth/shots_{n}.txt", q.shots(q.read(f), k, s)[0])
put("truth/shots_three.txt", q.shots(q.read(S + "parts/three.qc"), 30, 8, True)[0])
for n, f in (("two", S + "parts/two.qc"), ("three", S + "parts/three.qc"), ("forty", K + "parts/forty.qc")): put(f"truth/parts_{n}.txt", "".join(f"{len(s)} qubits, {'rows' if r else 'state'}: {' '.join(map(str, s))}\n" for s, r in q.parts(q.read(f))))
for n, f, lim in (("angles", K + "small/angles.qc", Q(1, 1000)), ("chain", S + "chain.qc", Q(1, 1000))): g = [x for x in q.read(f).g if x.a is not None and abs(x.a) < lim]; put(f"truth/small_{n}.txt", "".join(f"line {x.line}: {x}\n" for x in g) + f"{len(g)} rotations, together {sum(abs(x.a) for x in g)}\n")
def want(n, f, t):
    c = q.read(f); s = q.State(c.n); [s.gate(g) for g in c.g]; o = []
    for l in open(t).read().splitlines():
        v = s.v[:]; [q.apply(v, c.n, q.G(w[0].lower(), [int(w[1:])]), True) for w in l.split()]; o.append(f"{l}  {sum((a.conjugate() * b).real for a, b in zip(s.v, v)):.14f}\n")
    put(f"check_inputs/want/{n}.txt", "".join(o))
want("spins", S + "spins.qc", S + "terms.txt"); want("mixed", K + "expect/mixed.qc", K + "expect/mixed.txt")
