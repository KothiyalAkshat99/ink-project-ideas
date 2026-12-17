# Reference adapter for fablelock against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re

BUILD = "node --version"


def _cmd(ctx):
    return ["node", os.path.join(ctx.src, "src", "fablelock.ts")]


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _tidy(t):
    return "\n".join(x.rstrip() for x in t.rstrip().split("\n")) + "\n"


def smoke(ctx):
    return ctx.run(_cmd(ctx) + ["--help"])


def _play(ctx, story, script, lang="", keep=""):
    cmd = _cmd(ctx) + ["play", story, "--script", script]
    if lang:
        cmd += ["--lang", lang]
    if keep:
        cmd += ["--keep", keep]
    r = ctx.run(cmd)
    r["result"] = _tidy(r["out"])
    return r


def act_play(ctx, story, script, lang):
    return _play(ctx, story, script, lang)


def act_keep(ctx, story, script):
    k = os.path.join(ctx.out, "kept.txt")
    a = _play(ctx, story, script, keep=k)
    if a["rc"] != 0:
        return a
    b = _play(ctx, story, k)
    b["result"] = _tidy(ctx.read(k)) + "again=%s\n" % ("same" if a["result"] == b["result"] else "different")
    return b


def act_check(ctx, story):
    r = ctx.run(_cmd(ctx) + ["check", story])
    out = []
    for x in r["out"].splitlines():
        m = re.match(r"(?:.*/)?([^/:]+:\d+:\d+: [a-z-]+)", x)
        out.append(m.group(1) if m else x.rstrip())
    return {"rc": 0 if r["rc"] in (0, 1) else r["rc"], "out": r["out"], "err": r["err"], "result": "\n".join(out) + "\nexit %d\n" % r["rc"]}


def act_prove(ctx, story):
    r = ctx.run(_cmd(ctx) + ["prove", story])
    r["result"] = _tidy(r["out"])
    return r


def _stats(r):
    return "".join(x + "\n" for x in _all(r).splitlines() if x.startswith("stats:"))


def act_prove_stats(ctx, story):
    r = ctx.run(_cmd(ctx) + ["prove", story, "--stats"])
    r["result"] = _stats(r)
    return r


def act_traps(ctx, story, tool):
    d = os.path.join(ctx.out, "scripts")
    r = ctx.run(_cmd(ctx) + ["prove", story, "--scripts", d])
    if r["rc"] not in (0, 1):
        return r
    rep = os.path.join(ctx.out, "report.txt")
    open(rep, "w").write(r["out"])
    return ctx.run(["python3", tool, "traps", story, rep, d])


def act_history(ctx, book, edits, show):
    w, c = os.path.join(ctx.out, "book"), os.path.join(ctx.out, "cache")
    ctx.run(["cp", "-r", book, w])

    def prove(*more):
        return ctx.run(_cmd(ctx) + ["prove", w] + list(more))
    r = prove("--cache", c, "--stats")
    res = _stats(r)
    if show == "rubbish":
        for d, _, fs in os.walk(c):
            for f in fs:
                open(os.path.join(d, f), "w").write("{\"rubbish\": 1\n")
        b = prove("--cache", c, "--stats")
        return {"rc": 0, "out": _all(b), "err": "", "result": "same=%s\n%s" % ("yes" if r["out"] == b["out"] and r["out"] else "no", _stats(b))}
    out = ""
    for e in sorted(os.listdir(edits)):
        ctx.run(["cp", "-r", os.path.join(edits, e) + "/.", w])
        r = prove("--cache", c, "--stats")
        if r["rc"] not in (0, 1):
            return r
        res += _stats(r)
        out += "== %s\n%s" % (e, _tidy(r["out"]))
    return {"rc": 0, "out": "", "err": "", "result": res if show == "stats" else out}


def act_why(ctx, story, ending):
    r = ctx.run(_cmd(ctx) + ["why", story, ending])
    r["result"] = _tidy(r["out"])
    return r


def act_words(ctx, story, lang):
    r = ctx.run(_cmd(ctx) + ["words", story, "--lang", lang])
    r["result"] = _tidy(r["out"])
    return r
