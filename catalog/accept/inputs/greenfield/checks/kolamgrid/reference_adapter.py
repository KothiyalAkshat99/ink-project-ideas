# Reference adapter for kolamgrid against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re

BUILD = "python3 --version"


def _cmd(ctx):
    return ["python3", os.path.join(ctx.src, "kolamgrid.py")]


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _tidy(t):
    return "\n".join(x.rstrip() for x in t.rstrip().split("\n")) + "\n"


def smoke(ctx):
    return ctx.run(_cmd(ctx) + ["--help"])


def _plain(ctx, *args):
    r = ctx.run(_cmd(ctx) + list(args))
    r["result"] = _tidy(r["out"])
    return r


def act_show(ctx, file):
    return _plain(ctx, "show", file)


def act_list(ctx, file):
    return _plain(ctx, "list", file)


def act_mark(ctx, book, answers):
    return _plain(ctx, "mark", book, answers)


def act_play(ctx, puzzle, keys):
    return _plain(ctx, "play", puzzle, "--keys", keys)


def act_check(ctx, puzzle, answer):
    r = ctx.run(_cmd(ctx) + ["check", puzzle, answer])
    return {"rc": 0 if r["rc"] in (0, 1) else r["rc"], "out": r["out"], "err": r["err"], "result": _tidy(r["out"]) + "exit %d\n" % r["rc"]}


def _save(ctx, name, text):
    p = os.path.join(ctx.out, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


def act_solve(ctx, file, tool):
    r = ctx.run(_cmd(ctx) + ["solve", file])
    return r if r["rc"] != 0 else ctx.run(["python3", tool, "answers", file, _save(ctx, "a.txt", r["out"])])


def act_solve_two(ctx, file, tool):
    r = ctx.run(_cmd(ctx) + ["solve", file])
    if r["rc"] not in (0, 1):
        return r
    return ctx.run(["python3", tool, "two", file, _save(ctx, "a.txt", r["out"])])


def act_solve_raw(ctx, file, show):
    r = ctx.run(_cmd(ctx) + ["solve", file, "--stats"])
    r["result"] = _tidy(r["out"]) if show == "out" else "".join(x + "\n" for x in _all(r).splitlines() if x.startswith("stats:"))
    return r


def act_make(ctx, size, pulli, level, seed, count, tool, show):
    cmd = _cmd(ctx) + ["make"] + ([size] if size else ["--pulli", pulli]) + ["--seed", seed, "--count", count]
    if level:
        cmd += ["--level", level]
    r = ctx.run(cmd)
    if r["rc"] != 0:
        return r
    f = _save(ctx, "p.txt", r["out"])
    if show != "levels":
        return ctx.run(["python3", tool, show, f])
    res = ""
    for i, b in enumerate(re.split(r"^---$", r["out"], flags=re.M)):
        one = _save(ctx, "one%d.txt" % i, b.lstrip("\n"))
        s = ctx.run(_cmd(ctx) + ["steps", one])
        j = ctx.run(["python3", tool, "path", one, _save(ctx, "s%d.txt" % i, s["out"])])
        m = re.search(r"^level: (\w+)", b, re.M)
        res += "%s: %s\n" % (m.group(1) if m else "?", j["out"].strip())
    return {"rc": 0, "out": r["out"], "err": "", "result": res}


def act_make_twice(ctx, size, seed):
    a, b = (ctx.run(_cmd(ctx) + ["make", size, "--seed", seed], env={"PYTHONHASHSEED": h}) for h in "12")
    a["result"] = "same=%s\n" % ("yes" if a["out"] == b["out"] and a["out"].strip() else "no") + "".join(x + "\n" for x in a["out"].splitlines() if re.match(r"[a-z]+: ", x))
    return a


def act_draw(ctx, file, tool):
    f = os.path.join(ctx.out, "d.svg")
    r = ctx.run(_cmd(ctx) + ["draw", file, "--out", f])
    return r if r["rc"] != 0 else ctx.run(["python3", tool, "svg", f, file])


def act_sheet(ctx, file, per, answers, tool):
    f = os.path.join(ctx.out, "s.pdf")
    r = ctx.run(_cmd(ctx) + ["sheet", file, "--out", f, "--per-page", per] + (["--answers"] if answers == "yes" else []))
    return r if r["rc"] != 0 else ctx.run(["python3", tool, f])


def act_steps(ctx, file, tool):
    r = ctx.run(_cmd(ctx) + ["steps", file])
    if r["rc"] != 0:
        return r
    j = ctx.run(["python3", tool, "path", file, _save(ctx, "s.txt", r["out"])])
    last = [x for x in r["out"].splitlines() if x.startswith("level:")]
    j["result"] = j["out"] + (last[-1].split(" (")[0] if last else "no level") + "\n"
    return j


def act_book(ctx, plan, seed, tool, show):
    f, g = os.path.join(ctx.out, "b.txt"), os.path.join(ctx.out, "b2.txt")
    cmd = _cmd(ctx) + ["book", "--plan", plan, "--seed", seed, "--out"]
    r = ctx.run(cmd + [f], env={"PYTHONHASHSEED": "1"})
    if r["rc"] != 0:
        return r
    t = ctx.read(f)
    if show == "judge":
        return ctx.run(["python3", tool, "book", f])
    if show == "twice":
        ctx.run(cmd + [g], env={"PYTHONHASHSEED": "2"})
        r["result"] = "same=%s\n" % ("yes" if t.strip() and t == ctx.read(g) else "no")
        return r
    B = re.split(r"^---$", t, flags=re.M)
    if show == "heads":
        ok = all(re.search(r"^sheet: %d$" % i, b, re.M) and re.search(r"^seed: \d+$", b, re.M) and re.search(r"^level: \w+$", b, re.M) for i, b in enumerate(B, 1))
        n = {}
        for b in B:
            m = re.search(r"^(?:size|pulli): (.*)$", b, re.M)
            n[m.group(1) if m else "?"] = n.get(m.group(1) if m else "?", 0) + 1
        r["result"] = "heads=%s\n" % ("ok" if ok else "wrong") + "".join("%s: %d\n" % x for x in n.items())
        return r
    good = 0
    pic = lambda b: "\n".join(x for x in b.strip("\n").split("\n") if not re.match(r"[a-z]+: ", x))
    for i in (0, len(B) // 2, len(B) // 3):
        s, z = (re.search(r"^%s: (.*)$" % k, B[i], re.M).group(1) for k in ("seed", "size"))
        good += pic(ctx.run(_cmd(ctx) + ["make", z, "--seed", s])["out"]) == pic(B[i])
    r["result"] = "again=%d/3\n" % good
    return r
