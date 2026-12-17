# Reference adapter for guesswork, written against the commands the person names in her docs. It was run against the
# reference (gen/refgw.py); a real build may put its program elsewhere.
import os

BUILD = "cargo build --release --offline"


def _exe(ctx):
    return os.path.join(ctx.src, "target", "release", "guesswork")


def _tool(ctx, tool, words, stdin=None):
    return ctx.run(["python3", tool] + words, stdin=stdin)


def _into(ctx, name, args):
    # the program's stdout into a file, untouched
    return ctx.run(["sh", "-c", 'out="$1"; shift; exec "$@" > "$out"', "sh", os.path.join(ctx.out, name), _exe(ctx)] + args)


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_run(ctx, model, options):
    return ctx.run([_exe(ctx), "run", model] + options.split())


def act_run_data(ctx, model, data, options):
    for d in ("models", "data"):
        ctx.run(["mkdir", "-p", os.path.join(ctx.out, d)])
    m = os.path.join(ctx.out, "models", os.path.basename(model))
    ctx.run(["cp", model, m])
    ctx.run(["cp", data, os.path.join(ctx.out, "data", os.path.basename(data))])
    return ctx.run([_exe(ctx), "run", m] + options.split())


def act_mistakes(ctx, model, tool):
    r = ctx.run([_exe(ctx), "run", model])
    return _tool(ctx, tool, ["errors", model], stdin=r["err"])


def act_said(ctx, model, words, tool):
    r = ctx.run([_exe(ctx), "run", model])
    return _tool(ctx, tool, ["said"] + words.split(), stdin=r["err"])


def act_refused(ctx, model):
    r = ctx.run([_exe(ctx), "run", model])
    r["result"] = r["out"] + r["err"]
    return r


def act_stat(ctx, model, key, tool):
    r = ctx.run([_exe(ctx), "run", model, "--stats"])
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["stat", key], stdin=r["err"])


def act_fill(ctx, model, show, tool):
    if show == "check":
        r = ctx.run([_exe(ctx), "fill", model])
        if r["rc"] != 0:
            return r
        return _tool(ctx, tool, ["filled", model], stdin=r["out"])
    r = _into(ctx, "filled.gw", ["fill", model])
    if r["rc"] != 0:
        return r
    return ctx.run([_exe(ctx), "run", os.path.join(ctx.out, "filled.gw")])


def act_sample(ctx, model, runs, seed, tool):
    r = _into(ctx, "run.txt", ["run", model])
    if r["rc"] == 0:
        r = _into(ctx, "sample.txt", ["sample", model, "--runs", runs, "--seed", seed])
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["close", os.path.join(ctx.out, "run.txt"), os.path.join(ctx.out, "sample.txt")])


def act_sample_twice(ctx, model, runs, seed_a, seed_b):
    r = _into(ctx, "a.txt", ["sample", model, "--runs", runs, "--seed", seed_a])
    if r["rc"] == 0:
        r = _into(ctx, "b.txt", ["sample", model, "--runs", runs, "--seed", seed_b])
    if r["rc"] != 0:
        return r
    return ctx.run(["sh", "-c", 'if cmp -s "$1" "$2"; then echo the same; else echo different; fi', "sh", os.path.join(ctx.out, "a.txt"), os.path.join(ctx.out, "b.txt")])


def act_next(ctx, model, names, options):
    return ctx.run([_exe(ctx), "next", model] + names.split() + options.split())


def act_why(ctx, model):
    return ctx.run([_exe(ctx), "why", model])


def act_talk(ctx, model, script, tool):
    r = ctx.run([_exe(ctx), "talk", model, "--script", script])
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["voices"], stdin=r["out"])
