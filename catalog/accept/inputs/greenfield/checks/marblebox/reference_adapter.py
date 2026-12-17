# Reference CLI adapter for marblebox (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: marblebox problem|paper|problems|trace|uses|reprint|play
import os

BUILD = "dotnet build src/marblebox -c Release --nologo"
PROG = "dotnet src/marblebox/bin/Release/net8.0/marblebox.dll"


def _box(ctx, *args):
    return ctx.run(PROG.split() + list(args))


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _two(r, a, b):
    r["result"] = a + "=====\n" + b
    return r


def _paper(ctx, paper, kinds):
    p, a = os.path.join(ctx.out, "p.txt"), os.path.join(ctx.out, "a.txt")
    return p, a, _box(ctx, "paper", paper, "--kinds", kinds, "--out", p, "--answers", a)


def smoke(ctx):
    return _box(ctx, "--help")


def act_many(ctx, table, dirs, judge):
    return ctx.run(["python3", judge, PROG, table, *dirs.split()])


def act_wrong_files(ctx, folder, shared, judge):
    return ctx.run(["python3", judge, PROG, folder, *shared.split()])


def act_seeds(ctx, kind, lang, how, judge):
    return ctx.run(["python3", judge, PROG, kind, lang, *how.split()])


def act_problems(ctx, kind, count, lang, extra):
    r = _box(ctx, "problems", kind, "--count", count, "--seed", "4", "--lang", lang, "--answer", *extra.split())
    if r["rc"] != 0:
        return _both(r)
    return r


def act_problem(ctx, kind, extra):
    return _both(_box(ctx, "problem", kind, "--seed", "3", *extra.split()))


def act_paper(ctx, paper, kinds):
    p, a, r = _paper(ctx, paper, kinds)
    if r["rc"] != 0:
        return r
    return _two(r, ctx.read(p), ctx.read(a))


def act_paper_judged(ctx, paper, kinds, judge):
    p, a, r = _paper(ctx, paper, kinds)
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", judge, "paper", paper, kinds, p, a])


def act_names(ctx, paper, kinds, names, judge):
    return ctx.run(["python3", judge, PROG, paper, kinds, names, os.path.join(ctx.out, "w")])


def act_uses(ctx, kinds, shared):
    return _box(ctx, "uses", "--kinds", kinds, "--shared", shared)


def act_box(ctx, before, after, gone, judge):
    return ctx.run(["python3", judge, PROG, before, after, os.path.join(ctx.out, "w"), *gone.split()])


def act_play(ctx, box, kinds, shared, seed, plan, judge):
    return ctx.run(["python3", judge, PROG, box, kinds, shared, seed, os.path.join(ctx.out, "w"), plan])
