# Reference adapter for longrun: a worked example for the check_adapter call, written against Chebet's docs/ (she fixes the command lines there).
# No build exists yet, so where the program ends up is a guess.
import os
import shlex
import shutil

BUILD = "go build -o longrun ./..."
EXE = ["longrun"]


def _lr(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x == "longrun" else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _lr(ctx, "--help")


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-rp", folder, d])
    ctx.run(["chmod", "-R", "u+w", d])
    return d


def _in(ctx, folder, command):
    return _lr(ctx, *shlex.split(command), cwd=_copy(ctx, folder))


act_show = act_weeks = act_pauses = act_streak = act_form = act_notes = act_rest = act_limits = act_group = act_best = act_message = _in


def act_show_all(ctx, folder):
    """show for every .run file of the folder, by name: "== NAME (exit N)" and what it printed"""
    out = []
    worst = None
    for f in sorted(os.listdir(folder)):
        r = _lr(ctx, "show", f, cwd=folder)
        out.append(f"== {f} (exit {r['rc']})\n{r['out']}")
        if worst is None or (r.get("max_rss_mb") or 0) > (worst.get("max_rss_mb") or 0) or "panic" in r["err"]:
            worst = r
    worst["rc"], worst["result"] = 0, "".join(out)
    return worst


def act_mend(ctx, folder, tool_file):
    """mends every .run file into a new folder and shows the new one"""
    d = os.path.join(ctx.out, "mended")
    os.makedirs(d)
    out = []
    for f in sorted(os.listdir(folder)):
        r = _lr(ctx, "mend", os.path.join(folder, f), os.path.join(d, f))
        if r["rc"] == 0:
            r = _lr(ctx, "show", os.path.join(d, f))
        out.append(f"== {f}\n{r['out']}")
    r["rc"], r["result"] = 0, "".join(out)
    return r


def act_book(ctx, folder, to, change, then, show):
    """form --to TO, then the change, then form --to THEN --stats. change: none | old (NAME gets the bytes of corrected.run, size and time as before) | gone NAME | found | broken"""
    d = _copy(ctx, folder)
    h = os.path.join(d, "h")
    r = _lr(ctx, "form", "h", "--to", to, "--stats", cwd=d)
    w = change.split()
    if w[0] == "old":
        p = os.path.join(h, w[1])
        st = os.stat(p)
        shutil.copyfile(os.path.join(d, "corrected.run"), p)
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    elif w[0] == "gone":
        os.remove(os.path.join(h, w[1]))
    elif w[0] == "found":
        shutil.copyfile(os.path.join(d, w[1]), os.path.join(h, w[1][len("found-"):]))
    elif w[0] == "broken":
        with open(os.path.join(h, "form.book"), "r+b") as f:
            f.seek(os.path.getsize(os.path.join(h, "form.book")) // 2)
            f.write(b"99999,,\x00")
    r = _lr(ctx, "form", "h", "--to", then, "--stats", cwd=d)
    if show == "stats":
        r["result"] = "\n".join(r["err"].strip().splitlines()[-2:])
    return r


def act_plan(ctx, folder, runner, today, race, key, tool, limits):
    d = _copy(ctx, folder)
    r = _lr(ctx, "plan", runner, "--today", today, "--race", race, cwd=d)
    if r["rc"] != 0:
        return r
    p = os.path.join(ctx.out, "plan.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, p, key, today, race] + ([os.path.join(d, runner, "limits.txt")] if limits == "own" else []))


act_group_plan = act_plan


def act_drawer(ctx, tool, seed, first, days, runs, step, command):
    """makes a folder `drawer` of watch files with the tool, then runs the command next to it"""
    ctx.run(["python3", tool, os.path.join(ctx.out, "drawer"), str(seed), first, str(days), str(runs), str(step)])
    r = _lr(ctx, *shlex.split(command), cwd=ctx.out)
    if "--stats" in command:
        r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
    return r
