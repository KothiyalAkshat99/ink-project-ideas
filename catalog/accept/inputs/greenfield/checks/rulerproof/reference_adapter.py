# Reference adapter for rulerproof, written against the commands the person names in her docs. It was run against the
# reference (gen/refruler.py); a real build may be started in another way.
import os

BUILD = "python3 -m compileall -q ."


def _exe(ctx):
    return os.path.join(ctx.src, "rulerproof")


def _w(ctx, *folders):
    w = os.path.join(ctx.out, "w")
    ctx.run(["mkdir", "-p", w])
    for f in folders:
        ctx.run(["cp", "-r", f + "/.", w])
    return w


def _both(r):
    r["result"] = r["out"] + r["err"]
    return r


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_run(ctx, folder, file):
    return ctx.run([_exe(ctx), "run", file], cwd=_w(ctx, folder))


def act_refused(ctx, folder, words):
    return _both(ctx.run([_exe(ctx)] + words.split(), cwd=_w(ctx, folder)))


def act_look(ctx, folder, tool, words):
    return ctx.run(["python3", tool, _exe(ctx)] + words.split(), cwd=_w(ctx, folder))


def act_move(ctx, folder, file, moves):
    return ctx.run([_exe(ctx), "move", file, "--moves", moves], cwd=_w(ctx, folder))


def act_play(ctx, file, keys):
    dump = os.path.join(_w(ctx), "dump.txt")
    r = ctx.run([_exe(ctx), "play", file, "--keys", keys, "--dump", dump])
    if r["rc"] == 0:
        r["result"] = ctx.read(dump)
    return r


def act_upgrade(ctx, file, then):
    w = _w(ctx)
    ctx.run(["cp", file, os.path.join(w, "lesson.ruler")])
    last = {"show": " && cat lesson.ruler", "run": ' && "$1" run lesson.ruler', "": ""}[then]
    return ctx.run(["sh", "-c", '"$1" upgrade lesson.ruler' + last, "sh", _exe(ctx)], cwd=w)


def act_puzzle(ctx, folder, more, puzzle, answer):
    return _both(ctx.run([_exe(ctx), "puzzle", puzzle, answer], cwd=_w(ctx, folder, more)))


def act_puzzle_look(ctx, folder, more, tool, puzzle, answer):
    return ctx.run(["python3", tool, _exe(ctx), "puzzle", puzzle, answer], cwd=_w(ctx, folder, more))
