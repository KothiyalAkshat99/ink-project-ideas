# Reference adapter for byexample, written against the commands the person names in his docs. It was run against the
# reference (gen/refby.mjs); a real build may be started in another way.
import os

BUILD = "node --version"


def _exe(ctx):
    return os.path.join(ctx.src, "byexample")


def _w(ctx):
    w = os.path.join(ctx.out, "w")
    ctx.run(["mkdir", "-p", w])
    return w


def _tool(ctx, tools, words):
    return ctx.run(["python3", os.path.join(tools, "byex.py"), _exe(ctx)] + words)


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_learn(ctx, file, want, says, tools, columns, into, options):
    return _tool(ctx, tools, ["learn", file, want[:-4], columns, into, _w(ctx)] + options.split())


def act_apply(ctx, rules, names, file, want, says, tools):
    return _tool(ctx, tools, ["apply", "+".join(os.path.join(rules, n) for n in names.split("+")), file, want[:-4], _w(ctx)])


def act_fails(ctx, file, rules, cmd):
    w = _w(ctx)
    words = [x.replace("R/", rules + "/").replace("W/", w + "/") if x != "F" else file for x in cmd.split()]
    r = ctx.run(["sh", "-c", 'w="$1"; shift; "$@"; r=$?; ls "$w"; exit $r', "sh", w, _exe(ctx)] + words)
    r["result"] = r["out"] + r["err"]
    return r


def act_warns(ctx, rules, name, file):
    r = ctx.run([_exe(ctx), "apply", os.path.join(rules, name), file, "--out", os.path.join(_w(ctx), "out.csv")])
    r["result"] = r["err"]
    return r


def act_edit(ctx, file, keys, want, saved, tools):
    return _tool(ctx, tools, ["edit", file, keys, "raw", "clean", want[:-4], _w(ctx)])


def act_question(ctx, file):
    return ctx.run([_exe(ctx), "ask", file, "--column", "raw", "--into", "clean"])


def act_ask(ctx, file, want, tools, most):
    return _tool(ctx, tools, ["ask", file, want[:-4], "raw", "clean", _w(ctx), most])


def act_why(ctx, rules, name, file, row):
    if row:
        return ctx.run([_exe(ctx), "why", os.path.join(rules, name), file, "--row", row])
    out = os.path.join(_w(ctx), "why.csv")
    r = ctx.run([_exe(ctx), "why", os.path.join(rules, name), file, "--out", out])
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r
