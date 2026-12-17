# Reference adapter for kinweave: a worked example for the check_adapter call, written against Mireille's docs/ (the command lines
# there are fixed by her). No build exists yet, so the binary path is a guess.
import os
import shlex

BUILD = "cargo build --release --offline"
EXE = ["target/release/kinweave"]


def _kw(ctx, *a):
    return ctx.run([*[os.path.join(ctx.src, x) if i == 0 and "/" in x else x for i, x in enumerate(EXE)], *a])


def _copy(ctx, family, name="family"):
    dst = os.path.join(ctx.out, name)
    ctx.run(["cp", "-r", family, dst])
    return dst


def _steps(ctx, family, steps):
    d = _copy(ctx, family)
    r = None
    for line in steps.splitlines():
        if line.strip():
            r = _kw(ctx, *[d if w == "FAMILY" else w for w in shlex.split(line)])
    r["result"] = r["out"] if r["rc"] == 0 else r["out"] + r["err"]
    return r


def smoke(ctx):
    return _kw(ctx, "when", "1866")


def _one(ctx, family, command):
    return _steps(ctx, family, command)


act_people = act_person = act_find = act_tree = act_kin = act_why = act_doubts = act_oddities = act_quarrels = _one
act_without = act_spellings = _one
act_decide = act_season = _steps


def _each(ctx, command, lines):
    out = []
    r = {"rc": 0, "out": "", "err": ""}
    for line in ctx.read(lines).splitlines():
        if line.strip():
            r = _kw(ctx, command, *line.split("\t"))
            out.append(" | ".join(r["out"].splitlines()) if r["rc"] == 0 else "refused")
    r["rc"], r["result"] = 0, "\n".join(out)
    return r


def act_when(ctx, dates):
    return _each(ctx, "when", dates)


def act_when_one(ctx, text):
    r = _kw(ctx, "when", text)
    return r


def act_order(ctx, pairs):
    return _each(ctx, "order", pairs)


def act_merge(ctx, ours, theirs, show):
    a, b, out = _copy(ctx, ours, "a"), _copy(ctx, theirs, "b"), os.path.join(ctx.out, "both")
    r = _kw(ctx, "merge", a, b, out)
    if show == "report" or r["rc"] != 0:
        return r
    return _kw(ctx, *[out if w == "FAMILY" else w for w in shlex.split(show)])


def act_book(ctx, family, person, options, tool, show):
    d, book = _copy(ctx, family), os.path.join(ctx.out, "book.txt")
    r = _kw(ctx, "book", d, person, book, *shlex.split(options))
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", tool, book, show])


def act_quiz(ctx, family, seed, questions, key, tool):
    d, paper = _copy(ctx, family), os.path.join(ctx.out, "paper.txt")
    r = _kw(ctx, "quiz", d, "--seed", seed, "--questions", questions)
    if r["rc"] != 0:
        return r
    with open(paper, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, paper, key, questions])


def act_quiz_paper(ctx, family, seed, questions):
    return _kw(ctx, "quiz", _copy(ctx, family), "--seed", seed, "--questions", questions)


def act_quiz_score(ctx, family, seed, questions, answers):
    return _kw(ctx, "quiz", _copy(ctx, family), "--seed", seed, "--questions", questions, "--answers", answers)
