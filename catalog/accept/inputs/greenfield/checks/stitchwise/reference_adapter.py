# Reference CLI adapter for stitchwise, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: bin/sw
import os, re, glob, sys

BUILD = "dotnet build -c Release"


def _cmd(ctx):
    w = os.path.join(ctx.src, "bin", "sw")
    return [w] if os.path.exists(w) else ["dotnet", "run", "--no-build", "-c", "Release", "--project", os.path.join(ctx.src, "src", "Sw"), "--"]


def smoke(ctx): return ctx.run(_cmd(ctx) + ["--help"])
def _sz(s): return ["--size", s.split("|")[0], "--sizes", s.split("|", 1)[1]] if s else []
def _sw(ctx, st, *a): return ctx.run(_cmd(ctx) + [str(x) for x in a] + ["--stitches", st])


def act_knit(ctx, file, st, sized): r = _sw(ctx, st, "knit", file, *_sz(sized)); r["result"] = r["out"]; return r


def act_sizes_knit(ctx, file, st, table):
    rows = [l.split(";")[0].strip() for l in open(table, encoding="utf-8-sig").read().splitlines() if l.strip()][1:]; t = ""
    for n in rows:
        r = _sw(ctx, st, "knit", file, "--size", n, "--sizes", table); t += "== %s\n%s" % (n, r["out"])
        if r["rc"]: return r
    r["result"] = t; return r


def act_ask(ctx, cmd, file, st, opts): r = _sw(ctx, st, cmd, file, *opts.split()); r["result"] = r["out"]; return r


def act_refused(ctx, file, st, sized, show):
    r = _sw(ctx, st, "knit", file, *_sz(sized)); L = r["err"].strip().splitlines() or [""]; m = re.search(r":(\d+):(\d+):", L[0]); p = "%s:%s" % m.groups() if m else "no place"
    if show == "row": m = re.search(r"(?i)\brow (\d+)", r["err"]); p = m[0].lower() if m else "no row"
    r["result"] = (p if show in ("place", "row") else "\n".join([p] + [x.rstrip() for x in L[1:]])) + "\n" + ("knitted anyway" if r["out"].strip() else "nothing knitted"); return r


def act_mistakes(ctx, folder, st):
    t = ["name,line,column,row"]
    for f in sorted(glob.glob(os.path.join(folder, "*.punto"))):
        r = _sw(ctx, st, "knit", f); m = re.search(r"\.punto:(\d+):(\d+):(?: row (\d+):)?", r["err"]); n = os.path.basename(f)[:-6]
        t.append(n + "," + ("accepted,," if r["rc"] == 0 or r["out"].strip() else "crash,," if "Unhandled" in r["err"] or r["rc"] < 0 else "%s,%s,%s" % (m[1], m[2], m[3] or "") if m else "no place,,"))
    return dict(rc=0, out="", err="", result="\n".join(t) + "\n", timed_out=False)


def act_leaflet(ctx, file, st, sized, lang, words, ref, tool, show):
    r = _sw(ctx, st, "write", file, "--lang", lang, *_sz(sized)); p = os.path.join(ctx.out, "leaflet.txt"); open(p, "w", encoding="utf-8").write(r["out"])
    if r["rc"] == 0: r["result"] = ctx.run([sys.executable, "-I", tool, show.split(":")[0].replace("same", "text"), p, words, ref] + (show.split(":")[1:] or [lang]))["out"]
    return r


def act_prove(ctx, file, leaflet, st, sized):
    r = _sw(ctx, st, "prove", file, leaflet, *_sz(sized)); return dict(r, rc=0, result="%s / exit %d" % (r["out"].strip(), r["rc"]))


def act_next(ctx, file, st, sized, lang, steps, last):
    p = os.path.join(ctx.out, "x.pieza"); a = []
    if os.path.exists(p): os.remove(p)
    for i, k in enumerate(steps):
        r = _sw(ctx, st, "next", *([file] + _sz(sized) if i == 0 else []), "--piece", p, "--lang", lang, *(["--undo"] if k == "u" else [])); a.append(r["out"])
        if r["rc"]: return r
    r["result"] = "".join(a[-int(last):] if int(last) else a); return r
