# Reference adapter for swarmgrid, written against the commands the person names in his docs. It was run against the
# reference (gen/refgrid.cpp); a real build may be started in another way.
import os

BUILD = "dotnet build -c Release swarmgrid -o bin"


def _exe(ctx):
    return os.path.join(ctx.src, "bin", "swarmgrid")


def _work(ctx, samples, more):
    w = os.path.join(ctx.out, "w")
    ctx.run(["mkdir", "-p", w])
    for top in (samples, more):
        for d in ("floors", "teams", "orders", "plans"):
            ctx.run(["cp", "-r", os.path.join(top, d), w])
    return w


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_walk(ctx, samples, more, tool, what, rest, gone):
    w = _work(ctx, samples, more)
    return ctx.run(["python3", tool, _exe(ctx), what] + rest.split() + (["--gone", gone] if gone else []), cwd=w)


def act_meets(ctx, samples, more, plan):
    return ctx.run([_exe(ctx), "meets", plan], cwd=_work(ctx, samples, more))


def act_show(ctx, samples, more, plan, time):
    return ctx.run([_exe(ctx), "show", plan, "--at", time], cwd=_work(ctx, samples, more))


def act_fails(ctx, samples, more, cmd):
    r = ctx.run([_exe(ctx)] + cmd.split(), cwd=_work(ctx, samples, more))
    r["result"] = r["out"] + r["err"]
    return r
