# Reference adapter for rainyday: a worked example for the check_adapter call, written against Flor's docs/ (she fixes the command lines there).
# No build exists yet, so how the program is started is a guess.
import os
import shlex

BUILD = ""
EXE = ["python3", "-m", "rainyday"]


def _rd(ctx, *a, cwd=None):
    return ctx.run([*EXE, *a], env={"PYTHONPATH": ctx.src}, cwd=cwd)


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "home")
    ctx.run(["cp", "-r", folder, d])
    return d


def smoke(ctx):
    return _rd(ctx, "--help")


def _in(ctx, folder, command):
    return _rd(ctx, *shlex.split(command), cwd=_copy(ctx, folder))


act_run = act_ideas = act_calm = act_debt = act_month = act_worlds = act_why = act_letter = act_spare = _in


def act_play(ctx, folder, file, keys):
    d = _copy(ctx, folder)
    k = os.path.join(ctx.out, "keys.txt")
    with open(k, "w") as f:
        f.write(keys)
    return _rd(ctx, "play", file, "--keys", k, cwd=d)


def act_evening(ctx, folder, swap, by, garbage, show):
    d = _copy(ctx, folder)
    before = set(os.listdir(d))
    r = _rd(ctx, "ideas", "v.ideas", "--stats", cwd=d)
    if garbage == "yes":
        for n in set(os.listdir(d)) - before:
            if os.path.isfile(os.path.join(d, n)):
                with open(os.path.join(d, n), "w") as f:
                    f.write('{"half a fi')
    if swap:
        ctx.run(["cp", os.path.join(d, by), os.path.join(d, swap)])
    if swap or garbage == "yes" or by == "again":
        r = _rd(ctx, "ideas", "v.ideas", "--stats", cwd=d)
    if show == "months":
        r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
    return r


def act_storms(ctx, folder, command, key, tool, futures, tolerance):
    r = _in(ctx, folder, command)
    if r["rc"] != 0:
        return r
    p = os.path.join(ctx.out, "printed.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    t = ctx.run(["python3", tool, p, key, futures, tolerance])
    t["err"], t["max_rss_mb"] = r["err"], r["max_rss_mb"] if "max_rss_mb" in r else 0
    return t


def act_storms_twice(ctx, folder, command):
    return _in(ctx, folder, command)
