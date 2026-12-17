# Reference adapter for sproutnet, written against the commands the person names in her docs. It was run against the
# reference trainer (gen/refnet.cpp); a real build may put its program elsewhere.
import os
import re

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx):
    return os.path.join(ctx.src, "build", "sproutnet")


def _path(ctx, where):
    return os.path.join(ctx.out, where, "model.snn")


def _train(ctx, net, data, options, where="a", env=None):
    ctx.run(["mkdir", "-p", os.path.join(ctx.out, where)])
    return ctx.run([_exe(ctx), "train", net, "--data", data] + options.split() + ["--out", _path(ctx, where)], env=env)


def _tool(ctx, tool, words, stdin=None):
    return ctx.run(["python3", tool] + words, stdin=stdin)


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_train_check(ctx, net, data, options, tool, check):
    r = _train(ctx, net, data, options)
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, [_path(ctx, "a") if w == "MODEL" else w for w in check.split()])


def act_train_twice(ctx, net, data, options_a, options_b, tool, verb):
    r = _train(ctx, net, data, options_a, "a")
    if r["rc"] == 0:
        r = _train(ctx, net, data, options_b, "b")
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, [verb, _path(ctx, "a"), _path(ctx, "b")])


def act_train_says(ctx, net, data, options, show, tool=""):
    r = _train(ctx, net, data, options)
    if show == "all":
        r["result"] = r["out"] + r["err"]
    elif show != "out":
        t = _tool(ctx, tool, ["pick", show], stdin=r["out"] + r["err"])
        r["result"] = t["out"]
    return r


def act_train_eval(ctx, net, data, options, test, tool):
    r = _train(ctx, net, data, options)
    if r["rc"] != 0:
        return r
    e = ctx.run([_exe(ctx), "eval", _path(ctx, "a"), "--data", test])
    if e["rc"] != 0:
        return e
    return _tool(ctx, tool, ["same-eval", _path(ctx, "a"), test], stdin=e["out"])


def act_eval(ctx, model, data):
    return ctx.run([_exe(ctx), "eval", model, "--data", data])


def act_info(ctx, model):
    return ctx.run([_exe(ctx), "info", model])


def act_seed_found(ctx, net, data, options, tool):
    r = _train(ctx, net, data, options, "a")
    if r["rc"] != 0:
        return r
    i = ctx.run([_exe(ctx), "info", _path(ctx, "a")])
    m = re.search(r"(?m)^seed: (\d+)", i["out"])
    if not m:
        return i
    r = _train(ctx, net, data, options + " --seed " + m.group(1), "b")
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["equal", _path(ctx, "a"), _path(ctx, "b")])


def act_again(ctx, net, data, options):
    r = _train(ctx, net, data, options)
    if r["rc"] != 0:
        return r
    r = ctx.run([_exe(ctx), "again", _path(ctx, "a")])
    r["result"] = r["out"] + r["err"]
    return r


def act_best_kept(ctx, net, data, options, watch, tool):
    r = _train(ctx, net, data, options)
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["best-kept", _path(ctx, "a"), watch], stdin=r["out"])


def act_cut_sweep(ctx, net, data, options, every, var, cuts, resume_extra, tool, show):
    options = options + " --save-every " + every
    r = _train(ctx, net, data, options, "whole")
    if r["rc"] != 0:
        return r
    codes = []
    for k in cuts.split(","):
        codes.append(_train(ctx, net, data, options, k, env={var: k})["rc"])
        r = _train(ctx, net, data, options + " --resume " + resume_extra, k)
        if r["rc"] != 0:
            return r
    if show == "cuts":
        return _tool(ctx, tool, ["died", "75"] + codes)
    return _tool(ctx, tool, ["equal", _path(ctx, "whole")] + [_path(ctx, k) for k in cuts.split(",")])


def act_go_on(ctx, net, data, options, short, long, tool):
    r = _train(ctx, net, data, options + " --save-every 10 --epochs " + short, "a")
    if r["rc"] == 0:
        r = _train(ctx, net, data, options + " --save-every 10 --resume --epochs " + long, "a")
    if r["rc"] == 0:
        r = _train(ctx, net, data, options + " --epochs " + long, "b")
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["equal", _path(ctx, "a"), _path(ctx, "b")])


def act_shrink(ctx, model, data, tool, show):
    s = os.path.join(ctx.out, "small.snn")
    r = ctx.run([_exe(ctx), "shrink", model, "--out", s])
    if r["rc"] != 0:
        return r
    if show == "small":
        return _tool(ctx, tool, ["small", model, s])
    e = ctx.run([_exe(ctx), "eval", s, "--data", data])
    if e["rc"] != 0:
        return e
    return _tool(ctx, tool, ["same-eval", s, data], stdin=e["out"])


def act_fits(ctx, model, board):
    return ctx.run([_exe(ctx), "fits", model, "--board", board])


def act_least_mem(ctx, net, data, options, small, tool, show):
    r = _train(ctx, net, data, options + " --mem " + small)
    r["result"] = r["out"] + r["err"]
    n = re.findall(r"\d{4,}", r["err"].replace(",", ""))
    if show == "refusal" or not n:
        return r
    q = _train(ctx, net, data, options + " --stats --mem " + n[-1], "b")
    return _tool(ctx, tool, ["under", n[-1], q["rc"]], stdin=q["out"] + q["err"])


def _chip(ctx, model, calib):
    ctx.run(["mkdir", "-p", os.path.join(ctx.out, "chip")])
    return ctx.run([_exe(ctx), "chip", model, "--calib", calib, "--out", os.path.join(ctx.out, "chip")])


def act_chip(ctx, model, calib, data, tool, show):
    r = _chip(ctx, model, calib)
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["chip", os.path.join(ctx.out, "chip"), model, data, show])


def act_core_rows(ctx, model, calib, data, tool):
    e = ctx.run([_exe(ctx), "eval", model, "--core", "chip", "--calib", calib, "--data", data])
    if e["rc"] != 0:
        return e
    r = _chip(ctx, model, calib)
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["chip", os.path.join(ctx.out, "chip"), model, data, "eval"], stdin=e["out"])


def act_differ(ctx, a, b, data):
    return ctx.run([_exe(ctx), "differ", a, b, "--data", data])
