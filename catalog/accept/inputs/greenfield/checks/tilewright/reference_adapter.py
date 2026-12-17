# Reference adapter for tilewright, written against the commands the person names in his docs. It was run against the
# reference (gen/refwright.cpp and gen/tilecheck.c); a real build may be started in another way.
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx, name="tilewright"):
    return os.path.join(ctx.src, "build", name)


def _w(ctx, *folders):
    w = os.path.join(ctx.out, "w")
    ctx.run(["mkdir", "-p", w])
    for f in folders:
        ctx.run(["cp", "-r", f + "/.", w])
    return w


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_look(ctx, folder, more, tool, words):
    return ctx.run(["python3", tool, _exe(ctx)] + words.split(), cwd=_w(ctx, folder, more))


def act_words(ctx, folder, more, words):
    r = ctx.run([_exe(ctx)] + words.split(), cwd=_w(ctx, folder, more))
    if r["rc"] not in (0, 1):
        r["result"] = r["out"] + r["err"]
    return r


def act_checker(ctx, file, cert):
    return ctx.run([_exe(ctx, "tilecheck"), file, cert])


def act_alone(ctx, tool):
    return ctx.run(["python3", tool, _exe(ctx), "alone", os.path.join(ctx.src, "tilecheck.c")], cwd=_w(ctx))
