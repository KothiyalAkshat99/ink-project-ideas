# Reference CLI adapter for dotwise (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: python3 -m dotwise braille|emboss|read|library|draw
import os

BUILD = "python3 -m compileall -q dotwise"


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _dot(ctx, *args):
    return ctx.run(["python3", "-m", "dotwise"] + list(args))


def _tables(table, table2):
    return (["--table", table] if table else []) + (["--table", table2] if table2 else [])


def _refused(r):
    if r["rc"] != 0:
        r["result"] = _all(r)
    return r


def _said(r, path):
    r["result"] = "".join(ln.replace(path, "FILE") + "\n" for ln in (r.get("err") or "").splitlines() if ": no sign for" in ln)
    return r


def _stats(r):
    r["result"] = "".join(ln + "\n" for ln in _all(r).splitlines() if ln.startswith("stats:"))
    return r


def smoke(ctx):
    return _dot(ctx, "--help")


def act_braille(ctx, file, contracted, dots, table, table2):
    cmd = ["braille", file] + (["--contracted"] if contracted == "yes" else []) + (["--dots"] if dots == "yes" else [])
    return _dot(ctx, *(cmd + _tables(table, table2)))


def act_emboss(ctx, file, options, show, lint):
    out = os.path.join(ctx.out, "pages.brf")
    r = _dot(ctx, "emboss", file, "--out", out, *options.split())
    if r["rc"] != 0:
        return r
    if show == "reports":
        return _said(r, file)
    if show == "lint":
        return ctx.run(["python3", lint, out])
    r["result"] = ctx.read(out)
    return r


def act_read(ctx, file, code):
    return _refused(_dot(ctx, "read", file, *(["--code", code] if code else [])))


def act_again(ctx, before, after, options, show):
    out, work = os.path.join(ctx.out, "pages.brf"), os.path.join(ctx.out, "work")
    base = ["--out", out, "--work", work, "--stats"] + options.split()
    if before:
        r = _dot(ctx, "emboss", before, *base)
        if r["rc"] != 0:
            return r
    r = _dot(ctx, "emboss", after, *base)
    if r["rc"] != 0 or show == "said":
        return r
    if show == "blocks":
        return _stats(r)
    return ctx.run("sha256sum < " + out + " | cut -c1-64")


def act_library(ctx, folder, show):
    out, rep = os.path.join(ctx.out, "new"), os.path.join(ctx.out, "report.txt")
    r = _dot(ctx, "library", folder, "--out", out, "--report", rep)
    if r["rc"] == 0:
        r["result"] = ctx.read(rep if show == "report" else os.path.join(out, show))
    return r


def act_draw(ctx, file, judge):
    out = os.path.join(ctx.out, "picture.brf")
    r = _dot(ctx, "draw", file, "--out", out)
    if r["rc"] != 0:
        return r
    return ctx.run(["python3", judge, file, out])
