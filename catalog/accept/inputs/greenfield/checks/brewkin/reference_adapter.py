# Reference adapter for brewkin, written against the commands the person names in her docs. It was run against the
# reference (gen/refbrew.py); a real build may be started in another way.
import os

BUILD = "cargo build --release --offline"


def _exe(ctx):
    for p in ("target/release/brewkin", "brewkin"):
        if os.path.isfile(os.path.join(ctx.src, p)):
            return os.path.join(ctx.src, p)
    return os.path.join(ctx.src, "target/release/brewkin")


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
    if r["rc"] != 0:
        r["result"] = r["out"] + r["err"]
    return r


def act_names(ctx, file):
    w = _w(ctx)
    ctx.run(["cp", file, os.path.join(w, "mine.net")])
    return ctx.run(["sh", "-c", '"$1" names mine.net && cat mine.net', "sh", _exe(ctx)], cwd=w)
