# Reference adapter for beltworks against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re

BUILD = "dotnet build -c Release --nologo -v q -o build src/Beltworks"


def _cmd(ctx):
    return [os.path.join(ctx.src, "build", "beltworks")]


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _run(ctx, *a, **k):
    """what is printed; with another exit code also what it says on stderr"""
    r = ctx.run(_cmd(ctx) + [str(x) for x in a], **k)
    r["result"] = r["out"] if r["rc"] == 0 else _all(r)
    return r


def _line(text):
    return {"rc": 0, "out": text, "err": "", "result": text.rstrip("\n") + "\n"}


def _clean(s):
    """a save without `made=` and without the product's own lines below the things"""
    L, part = [], 0
    for x in s.rstrip("\n").split("\n"):
        if x == "things":
            part = 1
        if part and x != "things" and not (x[:1].isdigit() or x.startswith(("left ", "bag "))):
            continue
        L.append(" ".join(w for w in x.split(" ") if not w.startswith("made=")) if part else x)
    return "\n".join(L) + "\n"


def _book(book):
    return ["--book", book] if book else []


def smoke(ctx):
    return ctx.run(_cmd(ctx) + ["--help"])


def _play(ctx, garden, do, book="", stamps="", save="a.save"):
    """(result of the run, path of the save, path of the screen, folder of stamps)"""
    o, s, d = os.path.join(ctx.out, save), os.path.join(ctx.out, "a.screen"), os.path.join(ctx.out, "stamps")
    os.makedirs(d, exist_ok=True)
    if stamps:
        for f in sorted(os.listdir(stamps)):
            ctx.run(["cp", os.path.join(stamps, f), os.path.join(d, f)])
    more = ["--stamps", d] if stamps else []
    return _run(ctx, "play", garden, "--do", do, "--save", o, "--screen", s, *_book(book), *more), o, s, d


def act_play(ctx, garden, do, show, book="", stamps=""):
    r, o, s, d = _play(ctx, garden, do, book, stamps)
    if r["rc"]:
        return r
    if show == "screen":
        r["result"] = ctx.read(s)
    elif show == "save":
        r["result"] = _clean(ctx.read(o))
    elif show.startswith("stamp "):
        r["result"] = ctx.read(os.path.join(d, show[6:] + ".stamp"))
    return r


def act_halves(ctx, garden, a, b):
    r, o, s, _ = _play(ctx, garden, a, save="half.save")
    if r["rc"]:
        return r
    r, o, s, _ = _play(ctx, o, b)
    if r["rc"] == 0:
        r["result"] = _clean(ctx.read(o))
    return r


def act_count(ctx, garden, do="", book="", both="no"):
    o = garden
    if do:
        r, o, _, _ = _play(ctx, garden, do, book)
        if r["rc"]:
            return r
    r = _run(ctx, "count", o, *_book(book))
    if both == "yes" and r["rc"] == 0:
        r["result"] = _clean(ctx.read(o)) + r["result"]
    return r


def act_away(ctx, garden, ticks, times="1", book=""):
    o = garden
    for i in range(int(times)):
        n = os.path.join(ctx.out, "n%d.save" % i)
        r = _run(ctx, "away", o, "--ticks", ticks, "--out", n, *_book(book))
        if r["rc"]:
            return r
        o = n
    r["result"] = _clean(ctx.read(o))
    return r


def _steps(r):
    if r["rc"] == 0:
        m = re.search(r"steps=(\d+)", (r["err"].strip().split("\n") or [""])[-1])
        r["result"] = (m.group(1) if m else "no stats") + "\n"
    return r


def act_steps(ctx, garden, days):
    return _steps(_run(ctx, "away", garden, "--days", days, "--out", os.path.join(ctx.out, "n.save"), "--stats"))


def act_steps_play(ctx, garden, do):
    return _steps(_run(ctx, "play", garden, "--do", do, "--stats"))


def act_diary(ctx, garden, days):
    return _run(ctx, "away", garden, "--days", days, "--diary")


def act_refused(ctx, garden, command, do="", book=""):
    """one line on stderr, exit 2"""
    a = [command, garden] if garden else [command]
    if do:
        a += ["--do", do]
    r = ctx.run(_cmd(ctx) + a + _book(book))
    E = [x for x in r["err"].split("\n") if x.strip()]
    r["result"] = "rc=%d lines=%d\n%s\n" % (r["rc"], len(E), "\n".join(E))
    if r["rc"] == 2:
        r["rc"] = 0
    return r


def act_tomorrow(ctx, garden, a, b, stamps=""):
    """a, saved, and the rest the next day"""
    r, o, _, _ = _play(ctx, garden, a, save="half.save")
    if r["rc"]:
        return r
    r, o, _, _ = _play(ctx, o, b)
    if r["rc"]:
        return r
    c = _run(ctx, "count", o)
    c["result"] = _clean(ctx.read(o)) + c["result"]
    return c


def act_check_book(ctx, book):
    return _run(ctx, "book", book)


def act_needs(ctx, item, book=""):
    return _run(ctx, "needs", item, *_book(book))


def act_why(ctx, garden, item, how="", book=""):
    return _run(ctx, "why", garden, item, *([how] if how else []), *_book(book))


def act_why_leaves(ctx, garden, item):
    before = ctx.read(garden)
    g = os.path.join(ctx.out, "g.garden")
    ctx.run(["cp", garden, g])
    r = _run(ctx, "why", g, item)
    return r if r["rc"] else _line("same=%s" % ("yes" if ctx.read(g) == before else "no"))


def act_helper(ctx, garden, want, tools, book=""):
    f = [os.path.join(ctx.out, x) for x in ("a.do", "b.do")]
    for x in f:
        r = _run(ctx, "helper", garden, "--want", want, "--do", x, *_book(book))
        if r["rc"]:
            return r
    r, o, _, _ = _play(ctx, garden, f[0], book)
    if r["rc"]:
        return r
    said = len([x for x in r["out"].split("\n") if x.strip()])
    j = ctx.run(["python3", os.path.join(tools, "judge.py"), garden, f[0], want] + ([book] if book else []))
    j["result"] = j["out"].strip() + " said=%d again=%s\n" % (said, "same" if ctx.read(f[0]) == ctx.read(f[1]) else "other")
    return j


def act_helper_gives_up(ctx, garden, want):
    f = os.path.join(ctx.out, "a.do")
    r = _run(ctx, "helper", garden, "--want", want, "--do", f)
    return _line("rc=%d file=%s %s" % (r["rc"], "yes" if os.path.exists(f) else "no", r["err"].strip()))


def act_helper_undone(ctx, garden, want):
    """everything that the helper built, undone again"""
    f = os.path.join(ctx.out, "a.do")
    r = _run(ctx, "helper", garden, "--want", want, "--do", f)
    if r["rc"]:
        return r
    built = len([x for x in ctx.read(f).split("\n") if x.split()[:1] and x.split()[0] in ("put", "turn", "take", "stamp")])
    open(os.path.join(ctx.out, "b.do"), "w").write(ctx.read(f).rstrip("\n") + "\n" + "undo\n" * built)
    open(os.path.join(ctx.out, "c.do"), "w").write("")
    r, o, _, _ = _play(ctx, garden, os.path.join(ctx.out, "b.do"), save="b.save")
    if r["rc"]:
        return r
    q, p, _, _ = _play(ctx, garden, os.path.join(ctx.out, "c.do"), save="c.save")
    return _line("built=%s same=%s" % ("yes" if built > 3 else "no", "yes" if _clean(ctx.read(o)) == _clean(ctx.read(p)) else "no"))
