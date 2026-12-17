#!/usr/bin/env python3
"""Helper for the checks of magpie. EXE is the program. Prints one line.
  sweep EXE OLD NEW WORK             index OLD, then stop `index NEW` before its 1st, 2nd, ... change, look with `find`, finish it, look again
  forget-sweep EXE NOTES NAME WORK   the same for `forget`
  traces STORE NOTES NAME            is anything in STORE that stands only in the notes of this source
  fresh EXE NOTES STORE WORK         is STORE at most a tenth bigger than a fresh one
  reads EXE STORE QUERY MAX          bytes read by one `find --stats`, from outside and from the program"""
import os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True
def call(a, stop=None):
    e = dict(os.environ); e.pop("MAGPIE_STOP_AT", None)
    if stop: e["MAGPIE_STOP_AT"] = str(stop)
    r = subprocess.run(a, capture_output=True, env=e); return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
ASK = ["Երևան", "հաց", "хлеб", "komitas", "1..1", "0000..2100", "Metsamor", "note", "Սևան"]
def look(exe, st):
    out = {}
    for q in ASK:
        rc, o, e = call([exe, "find", "--store", st, q, "--limit", "1000"])
        if rc: raise SystemExit(f"find \"{q}\" ends with {rc}: {e.strip()[:200]}")
        L = [l.split("  ", 3) for l in o.split("\n") if l.strip()]
        out[q] = {}
        for l in L[:-1]:
            if l[2] in out[q]: raise SystemExit(f"find \"{q}\" shows {l[2]} twice")
            out[q][l[2]] = l
        if not L or L[-1][0].split()[0] != str(len(L) - 1): raise SystemExit(f"find \"{q}\": the last line does not fit the {len(L) - 1} notes above it")
    return out
def size(st): return sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(st) for f in fs)
def points(hi=400):
    k = 1
    while k < hi: yield k; k += 1 if k < 25 else max(1, k // 6)
def sweep(exe, old, new, work, cmd=None):
    base = work + "/base"; final = work + "/final"; st = work + "/st"; cmd = cmd or (lambda s: [exe, "index", new, "--store", s])
    for d in (base, final): shutil.rmtree(d, ignore_errors=True)
    if call([exe, "index", old, "--store", base])[0]: return "index fails"
    A = look(exe, base); shutil.copytree(base, final)
    if call(cmd(final))[0]: return "the second run fails"
    B = look(exe, final)
    if A == B: return "the second run changed nothing"
    n = 0
    for k in points():
        shutil.rmtree(st, ignore_errors=True); shutil.copytree(base, st); rc, _, e = call(cmd(st), k)
        if rc not in (0, 75): return f"stopped at {k}: exit code {rc}"
        n += rc == 75; N = look(exe, st)
        for q in ASK:
            for p in set(A[q]) | set(B[q]) | set(N[q]):
                if N[q].get(p) not in (A[q].get(p), B[q].get(p)): return f"stopped at {k}: find \"{q}\" shows {p} as it never was: {N[q].get(p)}"
            if rc == 0 and N[q] != B[q]: return f"not stopped at {k}, and find \"{q}\" is not up to date"
        if call(cmd(st))[0]: return f"stopped at {k}: the next run fails"
        if look(exe, st) != B: return f"stopped at {k}: the next run does not finish the work"
        if size(st) > 1.1 * size(final) + 200: return f"stopped at {k}: {size(st)} bytes in the store afterwards instead of {size(final)}"
        if rc == 0: break
    return f"all fine" if n >= 4 else f"only {n} changes were counted, the stop does not work"
def texts(notes, name):
    his, rest = [], []
    for a, _, fs in os.walk(notes):
        for f in fs:
            if not f.endswith(".txt"): continue
            p = os.path.join(a, f); t = open(p, encoding="utf-8").read(); s = re.search(r"(?m)^source:(.*)$", t.split("\n\n")[0]); (his if s and s[1].strip() == name else rest).append((os.path.relpath(p, notes), t))
    return his, rest
def traces(st, notes, name):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import letters
    his, rest = texts(notes, name); R = "\n".join(p + "\n" + t for p, t in rest); other = R.lower(); RK = " ".join(letters.key(w) for w in letters.words(R)); W = {name, name.split()[0]}
    for p, t in his:
        W |= {p, os.path.basename(p)} | {m[1].strip() for m in re.finditer(r"(?m)^(?:title|date):(.*)$", t.split("\n\n")[0])}
        W |= {w for w in re.findall(r"[^\W_]{4,}", t)} | {l for l in re.split(r"[.։\n]", t) if len(l) > 12}
    W = {w for w in W if w.lower() not in other}; K = {k for k in (letters.key(w) for p, t in his for w in letters.words(t)) if len(k) >= 6 and k not in RK}; bad = set()
    for a, _, fs in os.walk(st):
        for f in fs:
            b = open(os.path.join(a, f), "rb").read(); lo = b.decode("utf-8", "ignore").lower(); u16 = b.decode("utf-16-le", "ignore").lower()
            for w in W | K:
                if w.lower() in lo or w.lower() in u16 or w.lower() in f.lower(): bad.add((w, f))
    return f"nothing left" if not bad else f"{len(bad)} traces, for example \"{sorted(bad)[0][0]}\" in {sorted(bad)[0][1]}"
def forget_sweep(exe, notes, name, work):
    r = sweep(exe, notes, notes, work, lambda s: [exe, "forget", "--store", s, "--source", name])
    return r if r != "all fine" else {"nothing left": "all fine"}.get(traces(work + "/st", notes, name), "stopped once and finished: " + traces(work + "/st", notes, name))
def rchar(): return int(re.search(r"rchar: (\d+)", open("/proc/self/io").read())[1])
def outside(cmd):   # plain reads of a program and what it starts, its output not counted
    out = open(os.devnull, "wb"); a = rchar(); b = rchar(); p = subprocess.Popen(cmd, stdout=out, stderr=subprocess.PIPE); e = p.stderr.read().decode("utf-8", "replace"); p.wait(); return rchar() - b - (b - a) - len(e.encode()), p.returncode, e
def reads(exe, st, q, mx):
    start = min(outside([exe, "--help"])[0] for _ in range(2)); n, rc, e = outside([exe, "find", "--store", st, q, "--stats"]); n -= start; m = re.search(r"read=(\d+)", e)
    if rc or not m: return f"no stats line, exit code {rc}: {e[:200]}"
    if int(m[1]) > mx: return f"read={m[1]}, allowed {mx}"
    if n > mx + 20000: return f"it says {m[1]}, from outside it is {n}"
    if n + 4000 < int(m[1]): return f"it says {m[1]}, but plain reads are only {n}"
    return "few enough"
def main(a):
    if a[0] == "sweep": return sweep(*a[1:5])
    if a[0] == "forget-sweep": return forget_sweep(*a[1:5])
    if a[0] == "traces": return traces(*a[1:4])
    if a[0] == "fresh":
        call([a[1], "index", a[2], "--store", a[4]]); x, y = size(a[3]), size(a[4]); return "not bigger" if x <= 1.1 * y + 200 else f"{x} bytes, fresh {y}"
    if a[0] == "reads": return reads(a[1], a[2], a[3], int(a[4]))
try: print(main(sys.argv[1:]))
except SystemExit as e: print(e)
except (OSError, ValueError, IndexError) as e: print(f"cannot do it: {type(e).__name__} {e}")
