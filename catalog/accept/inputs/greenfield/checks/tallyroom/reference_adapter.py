# Reference adapter for tallyroom: a worked example for the check_adapter call, written against Thabiso's docs/ (he fixes the command lines and the outputs there).
# No build exists yet, so where the program ends up is a guess.
import os
import shlex

BUILD = "dotnet build -c Release -o out --nologo -v q"
EXE = ["dotnet", "out/tallyroom.dll"]


def _tr(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x == "out/tallyroom.dll" else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _tr(ctx, "--help")


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-r", folder, d])
    ctx.run(["chmod", "-R", "u+w", d])
    return d


def _in(ctx, folder, command):
    return _tr(ctx, *shlex.split(command), cwd=_copy(ctx, folder))


act_count = act_mistakes = act_by_box = act_match = act_decided = act_committee = act_short = act_back = act_sofar = act_notice = act_follow = act_pile = act_boxes = act_rules = act_words = act_verify = act_sample = act_read = act_close_each = _in


def act_follow_many(ctx, folder, election, numbers):
    d = _copy(ctx, folder)
    out = []
    for n in numbers.split():
        r = _tr(ctx, "follow", election, n, cwd=d)
        out.append(r["out"] if r["rc"] == 0 else f"(exit {r['rc']} for {n})\n")
    r["rc"], r["result"] = 0, "".join(out)
    return r


def act_close(ctx, folder, election, tool, show):
    d = _copy(ctx, folder)
    r = _tr(ctx, "close", election, *(["--stats"] if show == "stats" else []), cwd=d)
    if r["rc"] != 0:
        return r
    if show == "stats":
        r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
        return r
    p = os.path.join(ctx.out, "answer.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, os.path.join(d, election), p])


def act_each_stats(ctx, folder, command):
    r = _in(ctx, folder, command)
    r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
    return r
