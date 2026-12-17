#!/usr/bin/env python3
"""truth/ from the reference in exact fractions. usage: make_truth.py [OUTDIR]"""
import io, os, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); OUT = (sys.argv[1] if len(sys.argv) > 1 else A) + "/truth"; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.environ["REF_FRACTIONS"] = "1"; import refgw as R, subprocess
os.makedirs(OUT, exist_ok=True); os.chdir(A)
def put(n, s): open(f"{OUT}/{n}", "w", encoding="utf-8").write(s)
def run(*a):
    b = io.StringIO(); R.NEAR[0] = 1
    with contextlib.redirect_stdout(b): R.main(list(a))
    if R.NEAR[0] < 1e-5: print("CLOSE TO A TIE", a, R.NEAR[0])
    return b.getvalue()
m, c = "samples/models/", "check_inputs/models/"
for s, n, p in ((1, "monday", m), (1, "ns1", m), (1, "severity", m), (1, "zika", c), (1, "numbers", c), (1, "nothing", c), (1, "brackets", c), (2, "household", m), (2, "neighbours", m), (2, "school", c), (2, "table", c), (2, "coin", c), (2, "thesis", m),
    (4, "old-clinic", c), (5, "big/weeks", m), (5, "big/ward", m), (5, "big/contacts", m), (5, "big/houses", m), (5, "big/weeks-b", c), (5, "big/ward-b", c), (5, "big/contacts-b", c), (5, "big/houses-b", c), (6, "share", m), (6, "quality", c)):
    put(f"s{s}_{n.replace('big/', '')}.txt", run("run", p + n + ".gw"))
for n, p in (("order-a", c), ("numbers", c), ("household", m), ("big/ward", m), ("big/weeks-b", c), ("share", m)): put(f"s7_exact_{n.replace('big/', '')}.txt", run("run", p + n + ".gw", "--exact"))
for f, d in (("samuel", "samples/students/"), ("luisa", "samples/students/"), *((x, "check_inputs/broken/") for x in "typos echo kinds order accents table".split())):
    e = subprocess.run([sys.executable, "gen/refgw.py", "run", d + f + ".gw"], capture_output=True, text=True).stderr; put(f"s3_{f}.txt", subprocess.run([sys.executable, "check_inputs/tools/gwcheck.py", "errors", d + f + ".gw"], input=e, capture_output=True, text=True).stdout)
put("s8_first.txt", run("next", m + "first-test.gw", "dengue", "platelets", "ns1", "tourniquet")); put("s8_triage.txt", run("next", c + "triage.gw", "disease", "tourniquet", "platelets", "film", "headache", "ns1")); put("s8_triage_cost.txt", run("next", c + "triage.gw", "disease", "tourniquet", "platelets", "film", "headache", "ns1", "--per-cost"))
put("s8_household.txt", run("next", m + "household.gw", "sick[4]", "fever[3]", "bitten[4]"))
for n, p in (("monday", m), ("twins", c), ("rounds", c), ("household", m), ("triage", c), ("contacts", m + "big/")): put(f"s9_{n}.txt", run("why", p + n + ".gw"))
for s, n in (("radio", "radio"), ("blame", "blame")): put(f"s10_{n}.txt", subprocess.run([sys.executable, "check_inputs/tools/gwcheck.py", "voices"], input=run("talk", m + "radio.gw", "--script", f"check_inputs/scripts/{s}.txt"), capture_output=True, text=True).stdout)
put("s10_monday.txt", subprocess.run([sys.executable, "check_inputs/tools/gwcheck.py", "voices"], input=run("talk", m + "monday.gw", "--script", "check_inputs/scripts/monday.txt"), capture_output=True, text=True).stdout)
put("s7_order-a.txt", run("run", c + "order-a.gw"))
os.environ["REF_S4"] = "1"; e = subprocess.run([sys.executable, "gen/refgw.py", "run", m + "thesis.gw"], capture_output=True, text=True).stderr; put("s4_thesis_where.txt", subprocess.run([sys.executable, "check_inputs/tools/gwcheck.py", "errors", m + "thesis.gw"], input=e, capture_output=True, text=True).stdout)
