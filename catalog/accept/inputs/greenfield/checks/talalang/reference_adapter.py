# Reference CLI adapter for talalang, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: target/release/tala
import os, re, glob, sys, hashlib

BUILD = "cargo build --release --offline"


def _exe(ctx): return os.path.join(ctx.src, "target", "release", "tala")
def _opt(name, v): return [name, v] if v != "" else []
def _all(r): return (r.get("out") or "") + (r.get("err") or "")
def smoke(ctx): return ctx.run([_exe(ctx), "--help"])


def act_strokes(ctx, file, cycles, from_cycle, only, mute):
    return ctx.run([_exe(ctx), "strokes", file, "--cycles", cycles] + _opt("--from-cycle", from_cycle) + _opt("--only", only) + _opt("--mute", mute))


def act_refuse(ctx, folder):
    rows = ["file,line,column"]; last = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.tala"))):
        n = os.path.basename(f)[:-5]; r = last = ctx.run([_exe(ctx), "strokes", f, "--cycles", "1"], timeout=60); m = re.search(r"\.tala:(\d+):(\d+):", _all(r))
        if r["rc"] == 0: rows.append(n + ",accepted,")
        elif r["rc"] < 0 or r["rc"] in (101, 134, 139) or r["timed_out"]: rows.append(n + ",crash,")
        else: rows.append(n + "," + (m.group(1) + "," + m.group(2) if m else "no place,"))
    return dict(rc=0, out="", err=last.get("err", ""), result="\n".join(rows) + "\n", timed_out=False)


def _tool(ctx, tool, *a): return ctx.run([sys.executable, "-I", tool] + [str(x) for x in a])


def _render(ctx, file, name, cycles="", frm="", to="", only="", extra=()):
    out = os.path.join(ctx.out, name)
    return ctx.run([_exe(ctx), "render", file, "--out", out] + _opt("--cycles", cycles) + _opt("--from", frm) + _opt("--to", to) + _opt("--only", only) + list(extra)), out


def act_render(ctx, file, cycles, frm, to, only, tool, show, truth):
    r, out = _render(ctx, file, "o.wav", cycles, frm, to, only)
    if r["rc"] != 0: return r
    k = show.split(":")
    if k[0] == "err": r["result"] = r["err"]
    elif k[0] == "hash": r["result"] = hashlib.sha256(open(out, "rb").read()).hexdigest()
    elif k[0] == "info": r["result"] = _tool(ctx, tool, "info", out)["out"]
    elif k[0] == "heard": r["result"] = _tool(ctx, tool, "strokes", out, truth, k[1], 96, 600)["out"]
    elif k[0] == "level": r["result"] = _tool(ctx, tool, "level", out, k[1], k[2])["out"]
    return r


def act_cut(ctx, file, frm, to, offset, tool):
    a, long = _render(ctx, file, "long.wav", frm="0:00", to=to); b, part = _render(ctx, file, "part.wav", frm=frm, to=to)
    for r in (a, b):
        if r["rc"] != 0: return r
    b["result"] = _tool(ctx, tool, "same", part, long, offset, 2)["out"]; return b


def act_big_render(ctx, file, frm, to, ringing, blocks):
    r, out = _render(ctx, file, "big.wav", frm=frm or "0:00", to=to, extra=["--stats"])
    if os.path.exists(out): os.remove(out)
    if r["rc"] != 0: return r
    s = dict(re.findall(r"(\w+)=(\d+)", (r["err"].strip().splitlines() or [""])[-1])); n, look = int(s.get("strokes", -1)), int(s.get("looked", -1))
    ok = n <= look <= 8 * int(ringing) + 2000
    r["result"] = "blocks=ok looked=ok strokes=%d" % n if ok and s.get("blocks") == str(blocks) else r["err"].strip().splitlines()[-1]
    return r


def act_where(ctx, file, times):
    o = ""
    for t in times.split():
        r = ctx.run([_exe(ctx), "where", file, t]); o += r["out"]
        if r["rc"] != 0: return r
    r["result"] = o; return r


def act_sheet(ctx, file, layer, cycles, names):
    return ctx.run([_exe(ctx), "sheet", file, "--cycles", cycles] + _opt("--layer", layer) + _opt("--names", names))


def act_lean(ctx, taps): return ctx.run([_exe(ctx), "lean", taps])


def act_live(ctx, folder, to, only, show, tool):
    S, L, W = (os.path.join(ctx.out, x) for x in ("s.csv", "l.log", "w.wav")); start = os.path.join(folder, "start.tala")
    cmd = [_exe(ctx), "live", start, "--script", os.path.join(folder, "edits.txt"), "--to", to] + _opt("--only", only); k = show.split(":", 1)
    r = ctx.run(cmd + {"strokes": ["--strokes", S], "log": ["--log", L], "same": ["--out", W], "built": ["--strokes", S, "--stats"]}[k[0]])
    if r["rc"] != 0: return r
    if k[0] == "strokes": r["result"] = ctx.read(S)
    if k[0] == "log": r["result"] = ctx.read(L)
    if k[0] == "built": r["result"] = (re.findall(r"layers_built=(\d+)", r["err"]) or ["?"])[-1]
    if k[0] == "same":
        b, out = _render(ctx, start, "b.wav", frm="0:00", to=to, only=only)
        if b["rc"] != 0: return b
        r["result"] = _tool(ctx, tool, "same", W, out, 0, 2)["out"]
    return r


def act_tihai(ctx, file, phrase): return ctx.run([_exe(ctx), "tihai", file, "--phrase", phrase])


def act_stems(ctx, file, cycles, layers, tool):
    d = os.path.join(ctx.out, "stems"); a = ctx.run([_exe(ctx), "stems", file, "--cycles", cycles, "--out", d]); b, out = _render(ctx, file, "mix.wav", cycles)
    for r in (a, b):
        if r["rc"] != 0: return r
    n = layers.split(","); b["result"] = _tool(ctx, tool, "sum", out, len(n), *[os.path.join(d, x + ".wav") for x in n])["out"]; return b
