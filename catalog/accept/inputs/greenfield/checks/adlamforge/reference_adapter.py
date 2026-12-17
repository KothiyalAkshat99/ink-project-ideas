# Reference CLI adapter for adlamforge, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: bin/forge
import os, re, sys, shutil, filecmp

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _cmd(ctx):
    w = os.path.join(ctx.src, "bin", "forge")
    return [w] if os.path.exists(w) else [os.path.join(ctx.src, "build", "forge")]


def smoke(ctx): return ctx.run(_cmd(ctx) + ["--help"])
def _all(r): return (r.get("out") or "") + (r.get("err") or "")
def _tool(ctx, tool, *a): return ctx.run([sys.executable, "-I", tool] + [str(x) for x in a], timeout=600)["out"]
def _forge(ctx, *a): return ctx.run(_cmd(ctx) + [str(x) for x in a], timeout=600)


def act_outline(ctx, drawings, name, form, opts, points, tool, how):
    out = os.path.join(ctx.out, "x.svg"); r = _forge(ctx, "outline", drawings, name, "--out", out, *(["--form", form] if form != "isol" else []), *opts.split())
    if r["rc"] == 0: r["result"] = _tool(ctx, tool, "svg", out, points, how)
    return r


def act_mistakes(ctx, drawings):
    rows = ["name,line"]; d = os.path.join(drawings, "letters")
    for f in sorted(os.listdir(d)):
        n = f[:-4]; out = os.path.join(ctx.out, n + ".svg"); r = _forge(ctx, "outline", drawings, n, "--out", out); m = re.search(re.escape(f) + r":(\d+):", r["err"])
        rows.append(n + "," + ("accepted" if r["rc"] == 0 or os.path.exists(out) else "crash" if r["rc"] < 0 else m.group(1) if m else "no place"))
    return dict(rc=0, out="", err="", result="\n".join(rows) + "\n", timed_out=False)


def act_outline_all(ctx, drawings):
    d = os.path.join(ctx.out, "all"); r = _forge(ctx, "outline", drawings, "--all", "--out-dir", d); r["result"] = " ".join(sorted(x[:-4] for x in os.listdir(d) if x.endswith(".svg"))) if os.path.isdir(d) else "nothing"; return r


def act_font(ctx, drawings, opts, tool, show, points=""):
    out = os.path.join(ctx.out, "x.ttf"); r = _forge(ctx, "build", drawings, "--out", out, *opts.split())
    if show == "refused": r["result"] = _all(r) + ("font written" if os.path.exists(out) else "no font"); return r
    if not os.path.exists(out): r["result"] = "no font; " + r["err"][:200]; return r
    k = show.split(":"); rc = "" if r["rc"] == 0 else "exit %d; " % r["rc"]
    if k[0] == "twice": b = os.path.join(ctx.out, "y.ttf"); _forge(ctx, "build", drawings, "--out", b, *opts.split()); r["result"] = "same" if filecmp.cmp(out, b, False) else "different"; return r
    r["result"] = rc + _tool(ctx, tool, "font", out, k[0], *([points] if k[0] == "words" else []), *k[1:]); r["rc"] = 0; return r


def act_broken(ctx, drawings):
    out = os.path.join(ctx.out, "x.ttf"); r = _forge(ctx, "build", drawings, "--out", out); L = set()
    for l in r["err"].splitlines():
        m = re.match(r"(.+?\.pen):(\d+):", l)
        if m: L.add((os.path.relpath(os.path.join(drawings, m[1]), drawings).replace(os.sep, "/"), m[2]))
    r["result"] = "file,line\n" + "".join("%s,%s\n" % x for x in sorted(L)); return r


def act_text(ctx, cmd, args): r = _forge(ctx, cmd, *args.split("|")); r["result"] = r["out"]; return r


def act_untype(ctx, file, keys, drawings):
    out = os.path.join(ctx.out, "new.txt"); r = _forge(ctx, "untype", file, "--keys", keys, "--drawings", drawings, "--out", out); r["result"] = open(out, encoding="utf-8").read() if os.path.exists(out) else "no file"; return r


def act_sheet(ctx, drawings, text, size, opts, points, tool):
    out = os.path.join(ctx.out, "s.svg"); r = _forge(ctx, "sheet", drawings, text, "--size", size, "--out", out, *opts.split())
    r["result"] = _tool(ctx, tool, "sheet", out, points) if points and os.path.exists(out) else ("sheet written" if os.path.exists(out) else "no sheet"); return r


def act_again(ctx, drawings, change, damage, show):
    """a build, a change in a copy of the drawings, a build with the same cache, and one without"""
    d, c = os.path.join(ctx.out, "d"), os.path.join(ctx.out, "cache"); shutil.copytree(drawings, d); o = lambda n: os.path.join(ctx.out, n)
    r = _forge(ctx, "build", d, "--out", o("a.ttf"), "--cache", c)
    if r["rc"]: return r
    if change.startswith("-"): os.remove(os.path.join(d, change[1:]))
    elif change: shutil.copytree(change, d, dirs_exist_ok=True)
    if damage == "yes":
        for p, _, fs in os.walk(c):
            for f in fs: q = os.path.join(p, f); b = open(q, "rb").read(); open(q, "wb").write(b[:len(b) // 2])
    r = _forge(ctx, "build", d, "--out", o("b.ttf"), "--cache", c); _forge(ctx, "build", d, "--out", o("c.ttf"))
    L = [l for l in r["out"].splitlines() if l.startswith("outlined:")]; r["result"] = (L[-1].split(":", 1)[1].strip() or "nothing") if show == "names" and L else "same" if show == "same" and os.path.exists(o("b.ttf")) and filecmp.cmp(o("b.ttf"), o("c.ttf"), False) else "different or no line"; return r


def act_family(ctx, drawings, styles, tool, show, points=""):
    d = os.path.join(ctx.out, "fam"); r = _forge(ctx, "family", drawings, "--styles", styles, "--out-dir", d)
    if r["rc"] == 0: r["result"] = "\n".join("%s: %s" % (f, _tool(ctx, tool, "font", os.path.join(d, f), show).strip()) for f in sorted(os.listdir(d)))
    return r
