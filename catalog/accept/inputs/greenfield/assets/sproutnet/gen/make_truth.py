#!/usr/bin/env python3
"""truth/*.txt from the model files and the data, with the independent reader (check_inputs/tools/snn.py), never with a
trainer. usage: python3 -I gen/make_truth.py [OUTDIR]"""
import os, re, subprocess, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else A + "/truth"; os.makedirs(OUT, exist_ok=True)
T = A + "/check_inputs/tools/snn.py"
def tool(*a, stdin=""): return subprocess.run([sys.executable, "-I", T, *a], input=stdin, capture_output=True, text=True).stdout
def put(n, s): open(f"{OUT}/{n}", "w", encoding="utf-8").write(s)
def ev(model, data): return tool("same-eval", model, data).split("the model file gives\n")[1]
def full(model, data):   # every line, not only the first six
    src = open(T).read().replace('"\\n".join(want[:6])', '"\\n".join(want)'); p = OUT + "/.t.py"; open(p, "w").write(src)
    o = subprocess.run([sys.executable, "-I", p, "same-eval", model, data], input="", capture_output=True, text=True).stdout; os.remove(p); return o.split("the model file gives\n")[1]
M = A + "/check_inputs/models/"; S = A + "/samples/"
put("s1_eval_birds.txt", full(M + "birds.snn", A + "/check_inputs/calls-unheard.csv"))
put("s2_eval_wand.txt", full(M + "wand.snn", S + "wand/kandy.csv"))
put("s7_eval_old_home.txt", full(S + "old/wand-2026-03.snn", A + "/check_inputs/waves-from-home.csv"))
put("s7_eval_old_kandy.txt", full(S + "old/wand-2026-03.snn", S + "wand/kandy.csv"))
put("s10_differ.txt", tool("differ", S + "old/wand-2026-03.snn", M + "wand.snn", S + "wand/kandy.csv"))
def info(p, kept=""):
    L = open(p, encoding="utf-8").read().split("\n"); n = int(L[1].split()[1]); labs = L[2:2 + n]; r = [i for i, l in enumerate(L) if l.startswith("recipe ")][0]
    w = sum(len(l.split()) - 1 for l in L[2 + n:r] if " b " in l)
    return "labels: " + " ".join(labs) + f"\nweights: {w}\n" + "".join(re.sub(" ", ": ", l, count=1) + (kept if l.startswith("kept ") else "") + "\n" for l in L[r + 1:-2] if l != "end")
put("s3_info_birds.txt", info(M + "birds.snn")); put("s3_info_old.txt", info(S + "old/wand-2026-03.snn")); put("s7_info_old.txt", info(S + "old/wand-2026-03.snn", " (picked on wand/test.csv)"))
def fits(p, flash, ram):
    L = open(p, encoding="utf-8").read().split("\n"); i = 2 + int(L[1].split()[1]); T, D = int(L[i].split()[1]), int(L[i].split()[3]); k = int(L[i + 1].split()[1]); i += 2; f = 512; out = []
    while k:
        h = L[i].split(); k -= 1; i += 1
        if h[0] == "pool": T //= int(h[1])
        else:
            C = int(h[1]); n = T * D if h[0] == "dense" else int(h[2]) * D; T = 1 if h[0] == "dense" else T - int(h[2]) + 1; D = C; f += C * n + 4 * C; i += C
        out.append(T * D)
    r = max([a + b for a, b in zip(out[:-1], out[1:-1])] or [out[0] if len(out) > 1 else 0])
    return f"flash: {f} of {flash}\nram: {r} of {ram}\n" + ("fits\n" if f <= flash and r <= ram else "does not fit\n")
put("s5_fits_wand.txt", fits(M + "wand.snn", 8192, 1024)); put("s5_fits_birds_mini.txt", fits(M + "birds.snn", 2048, 256)); put("s5_fits_wand_mini.txt", fits(M + "wand.snn", 2048, 256)); put("s5_fits_flat.txt", fits(M + "wand-flat.snn", 2048, 256))
