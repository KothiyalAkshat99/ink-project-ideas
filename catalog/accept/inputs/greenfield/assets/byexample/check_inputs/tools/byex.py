#!/usr/bin/env python3
"""Runs byexample and looks at what came out with steps.py, which carries out rules but cannot find them.
  byex.py PROGRAM learn FILE TRUTH COLUMNS INTO WORK [--max TRIES] [--forgive N]    TRUTH without ending: .csv the file as it should be, .txt the last lines
  byex.py PROGRAM apply RULES FILE TRUTH WORK                                       RULES, COLUMNS: joined by +
  byex.py PROGRAM ask FILE TRUTH COLUMNS INTO WORK MOST                              answers every question with what TRUTH says, at most MOST questions
  byex.py PROGRAM edit FILE KEYS COLUMNS INTO TRUTH WORK                             the screens; `~~~` in TRUTH: the examples do not decide this cell
Prints `fine` or the first thing that is wrong."""
import csv, io, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import steps
class Bad(Exception): pass
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL); o, e = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    if r.returncode: raise Bad(f"{cmd[1]} ends with {r.returncode}: {(e or o).strip()[:200]}")
    return o, e
def rd(p): return open(p, "rb").read()
def same(a, b):
    if not os.path.exists(a): raise Bad("the file was not written")
    x, y = rd(a), rd(b)
    if x == y: return
    X, Y = x.split(b"\n"), y.split(b"\n")
    for i, (p, q) in enumerate(zip(X, Y)):
        if p != q: raise Bad(f"line {i + 1} of the file is {p[:120]!r}, true is {q[:120]!r}")
    raise Bad(f"the file has {len(X)} lines, true are {len(Y)}")
def table(p):
    b = rd(p); t = b.decode("utf-8-sig") if not _bad(b) else b.decode("cp1252"); h = t.split("\n")[0]; return list(csv.reader(io.StringIO(t, newline=""), delimiter=";" if h.count(";") > h.count(",") else ","))
def _bad(b):
    try: b.decode("utf-8"); return False
    except UnicodeDecodeError: return True
def cols(c): return [w for x in c.split("+") for w in ("--column", x)]
def learn(exe, f, truth, c, into, work, *o):
    out, rule = os.path.join(work, "out.csv"), os.path.join(work, "x.rule"); o = dict(zip(o[::2], o[1::2])); extra = (["--stats"] if "--max" in o else []) + (["--forgive", o["--forgive"]] if "--forgive" in o else [])
    so, se = run([exe, "learn", f, *cols(c), "--into", into, "--out", out] + extra + (["--save", rule] if "--save" in o else [])); L = so.strip().split("\n"); same(out, truth + ".csv")
    if "--forgive" not in o:
        want = open(truth + ".txt", encoding="utf-8").read().strip().split("\n")
        if [x.strip() for x in L[-len(want):]] != want: raise Bad(f"at the end it prints {L[-len(want):]}, true is {want}")
    T = table(f); hd = T[0]; ci = [hd.index(x) for x in c.split("+")]; io_ = hd.index(into); full = table(truth + ".csv"); st = [l for l in L if re.match(r"\s*\d+\s+(take|write) ", l)]; texts = ["".join(f"column: {x}\n" for x in c.split("+")) + f"into: {into}\n" + "\n".join(st)]
    if "--save" in o: texts.append(open(rule, encoding="utf-8").read())
    for t in texts:
        r = steps.Rule(t)
        if r.cols != c.split("+") or r.into != into: raise Bad("the saved rule has other columns")
        if "--forgive" not in o and r.cost() != int(want[0].split()[1]): raise Bad(f"the steps cost {r.cost()}, it says {want[0]}")
        for i, (x, y) in enumerate(zip(T[1:], full[1:]), 1):
            v = r.run([x[k] for k in ci])
            if (v or "") != y[io_]: raise Bad(f"the steps it prints give {v!r} for row {i}, the file has {y[io_]!r}")
    if "--max" in o:
        m = re.search(r"tries=(\d+)", se)
        if not m: raise Bad("no stats line")
        if int(m[1]) > int(o["--max"]): raise Bad(f"tries={m[1]}, allowed {o['--max']}")
        if int(m[1]) < 100: raise Bad(f"tries={m[1]} cannot be true")
    return "fine"
def apply(exe, rules, f, truth, work):
    out = os.path.join(work, "out.csv"); so, _ = run([exe, "apply", *rules.split("+"), f, "--out", out]); same(out, truth + ".csv")
    if os.path.exists(truth + ".txt"):
        want = open(truth + ".txt", encoding="utf-8").read().strip()
        if want not in so: raise Bad(f"it prints {so.strip()[-150:]!r}, true is {want!r}")
    return "fine"
def ask(exe, f, truth, c, into, work, most):
    w = os.path.join(work, "asked.csv"); shutil.copy(f, w); full = table(truth + ".csv"); n = 0; seen = set()
    while True:
        so, _ = run([exe, "ask", w, *cols(c), "--into", into])
        if so.strip() == "nothing to ask": break
        m = re.match(r"row (\d+): (.*)\n", so)
        if not m: raise Bad(f"not a question: {so[:150]!r}")
        r = int(m[1]); o = [re.sub(r"^\s*\d+\s\s?", "", l) for l in so.split("\n")[1:] if l.strip()]; T = table(w); k = T[0].index(into)
        if r in seen: raise Bad(f"it asks about row {r} again")
        if len(set(o)) < 2 or len(set(o)) != len(o): raise Bad(f"row {r} has no two different answers: {o}")
        seen.add(r); n += 1; T[r][k] = full[r][k]
        if not T[r][k]: raise Bad(f"row {r} has no right answer")
        if n > int(most): raise Bad(f"more than {most} questions")
        csv.writer(open(w, "w", newline="", encoding="utf-8"), lineterminator="\n").writerows(T)
    run([exe, "learn", w, *cols(c), "--into", into, "--out", os.path.join(work, "out.csv")]); R = table(os.path.join(work, "out.csv")); k = R[0].index(into)
    for i, (a, b) in enumerate(zip(R[1:], full[1:]), 1):
        if a[k] != b[k]: raise Bad(f"after {n} questions there is nothing to ask, and row {i} is {a[k]!r}, wanted {b[k]!r}")
    return "fine"
def edit(exe, f, keys, c, into, truth, work):
    w = os.path.join(work, os.path.basename(f)); d = os.path.join(work, "dump.txt"); shutil.copy(f, w); run([exe, "edit", w, *cols(c), "--into", into, "--keys", keys, "--dump", d]); X, Y = (open(p, encoding="utf-8").read().split("---\n") for p in (d, truth + ".txt"))
    for i, (x, y) in enumerate(zip(X, Y)):
        a, b = x.split("\n"), y.split("\n")
        if len(a) != len(b): raise Bad(f"screen {i + 1} has {len(a) - 1} lines, true are {len(b) - 1}")
        for p, q in zip(a, b):
            if q.endswith("~~~"):
                q = q[:-3].rstrip()
                if p[:1] != q[:1] or not p[2:].startswith(q[2:]): raise Bad(f"screen {i + 1}: {p!r}, true is {q!r}")
            elif p.rstrip() != q: raise Bad(f"screen {i + 1}: {p!r}, true is {q!r}")
    if len(X) != len(Y): raise Bad(f"{len(X) - 1} screens, true are {len(Y) - 1}")
    if os.path.exists(truth + ".csv"): same(w, truth + ".csv")
    return "fine"
if __name__ == "__main__":
    try: print(globals()[sys.argv[2]](os.path.abspath(sys.argv[1]), *sys.argv[3:]))
    except (Bad, steps.Bad) as e: print(e)
    except (KeyError, ValueError, IndexError, OSError) as e: print(f"cannot read what it made: {type(e).__name__} {e}")
