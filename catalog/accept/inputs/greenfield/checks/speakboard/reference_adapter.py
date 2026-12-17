# Reference CLI adapter for speakboard (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: bin/speakboard run|show|arrange|week|learn|guess|flat|line|say|forget|paper
import os
import shutil

BUILD = "go build -o bin/speakboard ."
PROG = "bin/speakboard"


def _sb(ctx, *args):
    return ctx.run([PROG] + list(args))


def _refused(r):
    if r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _join(first, second):
    second["result"] = (first.get("out") or "") + (second.get("out") or "")
    return second


def _listing(r, names, texts):
    r["result"] = "".join("== " + n + "\n" + t for n, t in zip(names, texts))
    return r


def smoke(ctx):
    return _sb(ctx, "--help")


def act_run(ctx, board, hits, extra):
    return _refused(_sb(ctx, "run", board, hits, *extra.split()))


def act_show(ctx, board, hits, at):
    return _sb(ctx, "show", board, hits, "--at", at)


def act_log(ctx, board, hits, day, start):
    d = os.path.join(ctx.out, "said")
    r = _sb(ctx, "run", board, hits, "--log", d, "--day", day, "--from", start)
    if r["rc"] != 0:
        return _refused(r)
    names = sorted(os.listdir(d))
    return _listing(r, names, [ctx.read(os.path.join(d, n)) for n in names])


def act_arrange(ctx, talk, judge):
    out = os.path.join(ctx.out, "new.board")
    r = _sb(ctx, "arrange", talk, "--out", out)
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", judge, talk, out])


def act_week(ctx, folder, monday):
    return _refused(_sb(ctx, "week", folder, "--monday", monday))


def act_guess(ctx, learn, new, judge, percent, against):
    model, ask, ans = (os.path.join(ctx.out, n) for n in ("model", "ask.txt", "answers.txt"))
    r = _sb(ctx, "learn", learn, "--model", model)
    if r["rc"] != 0:
        return r
    ctx.run(["python3", judge, "make", new, ask])
    r = _sb(ctx, "guess", model, "--ask", ask)
    if r["rc"] != 0:
        return r
    with open(ans, "w", encoding="utf-8") as f:
        f.write(r.get("out") or "")
    return ctx.run(["python3", judge, "score", learn, new, ans, percent, against or model])


def act_learn_tells(ctx, learn, judge):
    model = os.path.join(ctx.out, "model")
    r = _sb(ctx, "learn", learn, "--model", model)
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", judge, learn, model])


def act_flat(ctx, board):
    return _refused(_sb(ctx, "flat", board))


def act_goes_on(ctx, board, hits, later):
    keep = os.path.join(ctx.out, "keep")
    a = _sb(ctx, "run", board, hits, "--keep", keep)
    if a["rc"] != 0:
        return a
    b = _sb(ctx, "line", keep)
    if b["rc"] != 0:
        return b
    both = _join(a, b)
    c = _sb(ctx, "run", board, later, "--keep", keep)
    if c["rc"] != 0:
        return c
    return _third(both, c)


def _third(both, c):
    c["result"] = both["result"] + (c.get("out") or "")
    return c


def act_kept_line(ctx):
    return _sb(ctx, "line", os.path.join(ctx.out, "nothing"))


def act_plug(ctx, board, hits, lines, said, judge, log):
    return ctx.run(["python3", judge, PROG, board, hits, lines, said, os.path.join(ctx.out, "plug")] + (["log"] if log == "yes" else []))


def act_say(ctx, text, voice, judge):
    out = os.path.join(ctx.out, "say.wav")
    a = _sb(ctx, "say", text, "--voice", voice, "--out", out)
    if a["rc"] != 0:
        return a
    return _join(a, ctx.run(["python3", judge, out]))


def act_forget(ctx, folder, ask, judge, plug):
    return ctx.run(["python3", judge, PROG, folder, "-", ask, os.path.join(ctx.out, "forget")] + (["plug"] if plug == "yes" else []))


def act_forget_tells(ctx, folder, judge):
    d, model = os.path.join(ctx.out, "said"), os.path.join(ctx.out, "model")
    shutil.copytree(folder, d)
    r = _sb(ctx, "forget", d, "--model", model)
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", judge, folder, model])


def act_paper(ctx, board):
    out = os.path.join(ctx.out, "paper.txt")
    r = _sb(ctx, "paper", board, "--out", out)
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r
