# Reference CLI adapter for glossline (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: node src/main.ts -n NOTEBOOK show|word|set|sentence|uses|ask|clip|lesson|split|merge|undo|redo|booklet|join|cleanup|respell|upgrade|sense|course
import os
import shutil

BUILD = "node --check src/main.ts"


def _gl(ctx, nb, *args):
    return ctx.run(["node", "src/main.ts", "-n", nb] + list(args))


def _copy(ctx, notebook):
    nb = os.path.join(ctx.out, "nb")
    shutil.copytree(notebook, nb)
    return nb


def _refused(r):
    if r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _play(ctx, nb, commands):
    """runs the commands of a file, one per line, arguments separated by tabs; all they print becomes the result"""
    said = []
    r = {"rc": 0, "out": "", "err": ""}
    for line in ctx.read(commands).splitlines():
        r = _gl(ctx, nb, *line.split("\t"))
        if r["rc"] != 0:
            return _refused(r)
        said.append((r.get("out") or "").rstrip("\n") + "\n")
    r["result"] = "".join(said)
    return r


def _behind(first, r):
    r["result"] = first["result"] + (r.get("out") or "")
    return r


def smoke(ctx):
    return _gl(ctx, ctx.out, "--help")


def act_look(ctx, notebook, words):
    return _gl(ctx, _copy(ctx, notebook), *words.split("|"))


def act_work(ctx, notebook, commands, show, cat):
    nb = _copy(ctx, notebook)
    r = _play(ctx, nb, commands)
    if r["rc"] != 0 or show == "said":
        return r
    return ctx.run(["python3", cat, nb])


def act_then_look(ctx, notebook, commands, words):
    nb = _copy(ctx, notebook)
    r = _play(ctx, nb, commands)
    if r["rc"] != 0:
        return r
    return _behind(r, _gl(ctx, nb, *words.split("|")))


def act_sound(ctx, notebook, words, judge):
    out = os.path.join(ctx.out, "sound.wav")
    r = _gl(ctx, _copy(ctx, notebook), *(words.split("|") + ["--out", out]))
    if r["rc"] != 0:
        return _refused(r)
    return ctx.run(["python3", judge, out])


def act_booklet(ctx, notebook, title, bislama):
    out = os.path.join(ctx.out, "booklet.txt")
    r = _gl(ctx, _copy(ctx, notebook), "booklet", "--title", title, "--out", out, *(["--bislama"] if bislama == "yes" else []))
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_join(ctx, mine, base, other, show, cat):
    new = os.path.join(ctx.out, "new")
    r = _gl(ctx, mine, "join", "--base", base, "--other", other, "--out", new)
    if r["rc"] != 0 or show == "said":
        return r
    return ctx.run(["python3", cat, new])


def act_course(ctx, notebook, known, judge):
    out = os.path.join(ctx.out, "course.tsv")
    r = _gl(ctx, _copy(ctx, notebook), "course", "--known", known)
    if r["rc"] != 0:
        return r
    with open(out, "w", encoding="utf-8") as f:
        f.write(r.get("out") or "")
    return ctx.run(["python3", judge, notebook, known, out])
