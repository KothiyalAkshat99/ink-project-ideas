# Reference adapter for fairshare: a worked example for the check_adapter call, written against Ketevan's docs/ (she fixes the command lines and the outputs there).
# No build exists yet, so where the program starts is a guess.
import os
import shlex
import shutil

BUILD = ""
EXE = ["python3", "fairshare.py"]


def _fs(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x == "fairshare.py" else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _fs(ctx, "--help")


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-r", folder, d])
    ctx.run(["chmod", "-R", "u+w", d])
    return d


def _in(ctx, folder, command):
    return _fs(ctx, *shlex.split(command), cwd=_copy(ctx, folder))


act_turns = act_look = act_wishes = act_level = act_after = act_chores = act_weeks = act_letter = act_why = act_paper = act_refuse = _in


def act_split(ctx, folder, estate, options, tool, mode):
    """split or best; the answer goes to the checking tool"""
    d = _copy(ctx, folder)
    r = _fs(ctx, *shlex.split(options), cwd=d)
    if r["rc"] != 0:
        return r
    if mode == "stats":
        r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
        return r
    p = os.path.join(ctx.out, "answer.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, os.path.join(d, estate), p] + ([mode] if mode else []))


act_best = act_split


def act_read_back(ctx, folder, estate, tool):
    """wishes of an untidy estate written down clean, then split is held against those"""
    d = _copy(ctx, folder)
    r = _fs(ctx, "wishes", estate, cwd=d)
    s = _fs(ctx, "split", estate, cwd=d)
    if r["rc"] or s["rc"]:
        return s if s["rc"] else r
    who = None
    for l in r["out"].splitlines():
        if l.startswith("  "):
            with open(os.path.join(d, estate, "wishes", who + ".txt"), "a", encoding="utf-8") as f:
                f.write(l.strip() + "\n")
        elif l.strip():
            who = l.split(" ")[0].lower()
            open(os.path.join(d, estate, "wishes", who + ".txt"), "w").close()
    p = os.path.join(ctx.out, "answer.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(s["out"])
    return ctx.run(["python3", tool, os.path.join(d, estate), p])


def act_pickup(ctx, folder, estate, start, tool):
    d = _copy(ctx, folder)
    r = _fs(ctx, "pickup", estate, "--start", start, cwd=d)
    if r["rc"] != 0:
        return r
    p = os.path.join(ctx.out, "answer.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, os.path.join(d, estate), p, start])


def act_sealed(ctx, folder, tools, scene):
    """plays a scene at the table: what is sealed, opened, changed"""
    d = _copy(ctx, folder)
    out = []
    with open(os.path.join(d, scene + ".scene"), encoding="utf-8") as f:
        steps = [l.rstrip("\n") for l in f if l.strip()]
    r = None
    for l in steps:
        w, _, rest = l.partition(" ")
        a = rest.split(" ")
        if w in (".", "="):
            r = _fs(ctx, *a, cwd=d)
            if w == "=":
                out.append(f"$ {rest}\n{r['out']}" + (f"(exit {r['rc']})\n" if r["rc"] else ""))
            elif r["rc"]:
                out.append(f"$ {rest}\n(failed, exit {r['rc']}) {r['err'][:200]}\n")
        elif w == "tool":
            r = ctx.run(["python3", os.path.join(tools, "sealcheck.py"), *a], cwd=d)
            out.append(r["out"] + r["err"][-300:])
        elif w == "cp":
            src, dst = (os.path.join(d, x) for x in a)
            shutil.copytree(src, dst) if os.path.isdir(src) else shutil.copyfile(src, dst)
        elif w == "mkdir":
            os.makedirs(os.path.join(d, a[0]))
        elif w == "ls":
            out.append(f"{a[0]}: " + " ".join(sorted(os.listdir(os.path.join(d, a[0])))) + "\n")
        elif w == "differ":
            x, y = (open(os.path.join(d, q), "rb").read() for q in a)
            out.append(f"{a[0]} and {a[1]}: " + ("the same" if x == y else "different") + f", {'equal' if len(x) == len(y) else 'other'} size\n")
        elif w == "put":
            # the points of one thing are written over
            p = os.path.join(d, a[0])
            t = open(p, encoding="utf-8").read().split("\n")
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(f"{a[1]} {a[2]}" if q.startswith(a[1] + " ") else q for q in t))
        elif w == "line":
            # a line in front of `things:`
            p = os.path.join(d, a[0])
            t = open(p, encoding="utf-8").read()
            with open(p, "w", encoding="utf-8") as f:
                f.write(t.replace("things:\n", " ".join(a[1:]) + "\nthings:\n", 1))
    r["rc"], r["result"] = 0, "".join(out)
    return r
