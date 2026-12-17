# Reference CLI adapter for stepwise (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: node src/main.ts run|steps|tour|zeros|why|sheet|translate
import os

BUILD = "node --check src/main.ts"
PROG = "node src/main.ts"


def _step(ctx, *args):
    return ctx.run(PROG.split() + list(args))


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _opt(name, value):
    return [name, value] if value else []


def smoke(ctx):
    return _step(ctx, "--help")


def act_run(ctx, file, answers, extra):
    return _step(ctx, "run", file, *(_opt("--input", answers) + extra.split()))


def act_run_wrong(ctx, file, extra):
    return _both(_step(ctx, "run", file, *extra.split()))


def act_steps(ctx, file, answers):
    return _step(ctx, "steps", file, *_opt("--input", answers))


def act_mistakes(ctx, folder, table, judge):
    return ctx.run(["python3", judge, PROG, folder, table])


def act_tour(ctx, file, go, answers, extra):
    return _step(ctx, "tour", file, "--go", go, *(_opt("--input", answers) + extra.split()))


def act_why(ctx, file, what, answers, extra):
    return _step(ctx, "why", file, *(what.split() + _opt("--input", answers) + extra.split()))


def act_zeros(ctx, file):
    out = os.path.join(ctx.out, "new.step")
    r = _step(ctx, "zeros", file, "--out", out)
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_zeros_run(ctx, file):
    out = os.path.join(ctx.out, "new.step")
    r = _step(ctx, "zeros", file, "--out", out)
    if r["rc"] != 0:
        return r
    return _step(ctx, "run", out)


def act_sheet(ctx, file, answers, extra):
    out = os.path.join(ctx.out, "sheet.txt")
    r = _step(ctx, "sheet", file, "--out", out, *(_opt("--input", answers) + extra.split()))
    if r["rc"] != 0:
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_translate(ctx, file, words, then):
    out = os.path.join(ctx.out, "other.step")
    r = _step(ctx, "translate", file, "--words", words, "--out", out)
    if r["rc"] != 0:
        return _both(r)
    if then:
        return _step(ctx, then, out)
    r["result"] = ctx.read(out)
    return r
