# Reference CLI adapter for plotfern, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: bin/fern
import os, re, glob, sys, shutil

BUILD = ""


def _cmd(ctx):
    w = os.path.join(ctx.src, "bin", "fern")
    return [w] if os.path.exists(w) else ["node", os.path.join(ctx.src, "src", "main.ts")]


def smoke(ctx): return ctx.run(_cmd(ctx) + ["--help"])
def _all(r): return (r.get("out") or "") + (r.get("err") or "")
def _tool(ctx, tool, *a): return ctx.run([sys.executable, "-I", tool] + [str(x) for x in a], timeout=600)["out"]


def _ask(ctx, tool, out, ref, k, height=""):
    h = [height] if height else []
    if k[0] in ("same", "ink"): return _tool(ctx, tool, k[0], out, ref, k[1], *h)
    if k[0] == "travel": return _tool(ctx, tool, "travel", out, k[1], *h)
    if k[0] == "circle": return _tool(ctx, tool, "circle", out, *k[1:5])
    if k[0] == "outside": return _tool(ctx, tool, "out", out, k[1], k[2])
    if k[0] == "lines": return _tool(ctx, tool, "lines", out, 200)
    return _tool(ctx, tool, k[0], out)


def act_draw(ctx, file, opts, ref, tool, show):
    out = os.path.join(ctx.out, "x.svg"); r = ctx.run(_cmd(ctx) + ["draw", file, "--out", out] + opts.split()); k = show.split(":")
    if k[0] == "refused": r["result"] = _all(r) + ("file written" if os.path.exists(out) else "no file"); return r
    if r["rc"] != 0: return r
    if k[0] == "looked":
        m = dict(re.findall(r"(\w+)=([\d.]+)", (r["err"].strip().splitlines() or [""])[-1])); n, l = int(m.get("strokes", 0)), int(m.get("looked", -1))
        r["result"] = "ok" if n and n <= l <= int(k[1]) * n else "strokes=%d looked=%d" % (n, l); return r
    r["result"] = _ask(ctx, tool, out, ref, k); return r


def act_hpgl(ctx, file, opts, ref, height, tool, show):
    out = os.path.join(ctx.out, "x.hpgl"); r = ctx.run(_cmd(ctx) + ["hpgl", file, "--out", out] + opts.split())
    if r["rc"] == 0: r["result"] = _ask(ctx, tool, out, ref, show.split(":"), height if show[:4] in ("same", "ink:", "trav") else "")
    return r


def act_mistakes(ctx, folder):
    rows = ["file,line"]
    for f in sorted(glob.glob(os.path.join(folder, "*.fern"))):
        n = os.path.basename(f)[:-5]; out = os.path.join(ctx.out, n + ".svg"); r = ctx.run(_cmd(ctx) + ["draw", f, "--out", out]); m = re.search(r"\.fern:(\d+):", _all(r))
        rows.append(n + "," + ("accepted" if r["rc"] == 0 or os.path.exists(out) else "crash" if r["rc"] < 0 or "at file://" in r["err"] else m.group(1) if m else "no place"))
    return dict(rc=0, out="", err="", result="\n".join(rows) + "\n", timed_out=False)


def _draw(ctx, file, name, *opts):
    out = os.path.join(ctx.out, name); r = ctx.run(_cmd(ctx) + ["draw", file, "--out", out] + list(opts)); return r, (open(out, "rb").read() if os.path.exists(out) else None)


def act_seeds(ctx, file, own, other):
    r, a = _draw(ctx, file, "a.svg"); _, b = _draw(ctx, file, "b.svg"); _, c = _draw(ctx, file, "c.svg", "--seed", own); _, d = _draw(ctx, file, "d.svg", "--seed", other)
    e = lambda x: "same" if x is not None and x == a else "different"
    r["result"] = "again=%s own=%s other=%s" % (e(b), e(c), e(d)); return r


def act_apart(ctx, file, file2, only):
    r, a = _draw(ctx, file, "a.svg", "--only", only); q, b = _draw(ctx, file2, "b.svg", "--only", only)
    if q["rc"] != 0: return q
    r["result"] = "same" if a == b and a else "different"; return r


def act_parts(ctx, file): return ctx.run(_cmd(ctx) + ["parts", file])


def act_unfit(ctx, file, ref, tool, tol):
    new = os.path.join(ctx.out, "new.fern"); r = ctx.run(_cmd(ctx) + ["unfit", file, "--out", new])
    if r["rc"] != 0: return r
    if re.search(r"(?m)^\s*fit\b", ctx.read(new)): r["result"] = "still has fit"; return r
    r, _ = _draw(ctx, new, "x.svg")
    if r["rc"] == 0: r["result"] = _tool(ctx, tool, "same", os.path.join(ctx.out, "x.svg"), ref, tol)
    return r


def act_job(ctx, file, ref, height, tool, twice, show):
    def go(d, stop=0, *more):
        return ctx.run(_cmd(ctx) + ["plot", file, "--job", os.path.join(d, "job"), "--port", os.path.join(d, "port"), "--stats"] + list(more), env={"FERN_STOP_AT": stop} if stop else None)
    def fresh(n):
        d = os.path.join(ctx.out, n); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); return d
    d = fresh("plain"); r = go(d)
    if r["rc"] != 0: return r
    paper = lambda d: _tool(ctx, tool, "port", os.path.join(d, "port"), ref, height)
    if show == "plain": r["result"] = paper(d); return r
    if show == "finished":
        n = os.path.getsize(os.path.join(d, "port")); r = go(d); r["result"] = "sent=%d" % (os.path.getsize(os.path.join(d, "port")) - n); return r
    if show.startswith("back:"): r = go(d, 0, "--back", show[5:]); r["result"] = paper(d); return r
    n = int((re.findall(r"writes=(\d+)", r["err"]) or ["0"])[-1]); seen, stops = set(), 0
    for k in range(1, min(n, 400) + 1):
        d = fresh("cut"); a = go(d, k); stops += a["rc"] == 75
        if twice == "yes": go(d, 3)
        b = go(d); seen.add(paper(d).strip() if b["rc"] == 0 else "exit code %s: %s" % (b["rc"], b["err"][-200:]))
    r["result"] = "stops=%d/%d" % (stops, n) if show == "stops" else "\n".join(sorted(seen)) or "no writes"
    return r


def act_studio(ctx, file, script, ref, tool, show):
    d = os.path.join(ctx.out, "d"); os.makedirs(d, exist_ok=True); r = ctx.run(_cmd(ctx) + ["studio", file, "--script", script, "--out-dir", d]); k = show.split(":", 1)
    if r["rc"] != 0: return r
    if k[0] == "log": r["result"] = re.sub(r"(?m)refused.*$", "refused", r["out"])
    if k[0] == "same": n, tol = k[1].split(":"); r["result"] = _tool(ctx, tool, "same", os.path.join(d, n + ".svg"), ref, tol)
    if k[0] == "pairs":
        def get(n):
            if n == "draw": return _draw(ctx, file, "draw.svg")[1]
            p = os.path.join(d, n + ".svg"); return open(p, "rb").read() if os.path.exists(p) else None
        o = []
        for x in k[1].split():
            a, op, b = re.match(r"(\w+)([=!])(\w+)", x).groups(); A, B = get(a), get(b)
            o.append(x + (" yes" if A is not None and B is not None and (A == B) == (op == "=") else " no"))
        r["result"] = "\n".join(o)
    return r


def act_edition(ctx, file, count, seed):
    N = int(count); D = [os.path.join(ctx.out, x) for x in ("e1", "e2")]
    for d in D:
        r = ctx.run(_cmd(ctx) + ["edition", file, "--count", count, "--out", d])
        if r["rc"] != 0: return r
    f = [[open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d)) if re.fullmatch(r"\d\d+\.svg", n)] for d in D]
    drawn = [_draw(ctx, file, "n.svg", "--seed", str(int(seed) + k))[1] for k in range(N)]
    r["result"] = "files=%d as_drawn=%d different=%d again=%d" % (len(f[0]), sum(a == b for a, b in zip(f[0], drawn)), len(set(f[0])), sum(a == b for a, b in zip(*f))); return r
