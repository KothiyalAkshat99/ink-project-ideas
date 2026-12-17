#!/usr/bin/env python3
"""truth/ for what has to be the same letter for letter, made by check_inputs/tools/bcheck.py and not by the reference. All other checks compute what is right when they run. usage: make_truth.py [OUTDIR]"""
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
import bcheck as b
OUT = sys.argv[1] if len(sys.argv) > 1 else A; os.chdir(A); os.makedirs(os.path.join(OUT, "truth"), exist_ok=True)
def put(n, s): open(os.path.join(OUT, "truth", n), "w").write(s)
for n, f, T, e, r, s in (("gene", "samples/gene.net", 100, 10, 2000, 3), ("pairs", "check_inputs/random/pairs.net", 50, 10, 3000, 8), ("dies", "check_inputs/random/dies.net", 40, 4, 5000, 5)): put(f"random_{n}.txt", b.random(b.Net(f), T, e, r, s))
put("one_pairs.txt", "".join(f"{t:.6f}\t{j + 1}\t" + "\t".join(map(str, x)) + "\n" for t, j, x in b.one(b.Net("check_inputs/random/pairs.net"), 20, 8, 17)))
put("names_old.txt", "named 4\n" + open("check_inputs/names/old.net").read().replace("  A -> B", "  r1: A -> B").replace("\nB <->", "\nr2: B <->").replace("\nC + r5", "\ns5: C + r5").replace("\nD -> A", "\nr6: D -> A")); put("names_named.txt", "named 1\n" + open("samples/named.net").read().replace("\nC + B", "\nr4: C + B"))
