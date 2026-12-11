# Reference CLI adapter for connbuf (ranked-transfer-buffer-sensitivity-lab), written by hand against the PLANNED
# test surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import shutil

BUILD = "GOFLAGS=-mod=vendor GOTOOLCHAIN=local go build -o bin/connbuf ./cmd/connbuf"
BIN = ["bin/connbuf"]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def act_connbuf_task(ctx, task, options=None, feed=None, transfers=None, avl=None, rail=None, survey=None,
                     options_files=None, rt=None, scenario=None, stage=None):
    common = []
    for flag, v in (("--feed", feed), ("--transfers", transfers), ("--rail", rail), ("--survey", survey), ("--rt", rt)):
        if v:
            common += [flag, v]
    if avl:
        common += ["--avl-dir" if os.path.isdir(avl) else "--avl", avl]
    if task == "run_tests":
        return ctx.run(["go", "test", "-mod=vendor", "./..."])
    if task == "scenario":
        proj = os.path.join(ctx.out, "proj")
        shutil.rmtree(proj, ignore_errors=True)
        for d in stage or []:
            shutil.copytree(d, proj, dirs_exist_ok=True)
        return ctx.run([os.path.abspath(BIN[0]), "scenario", scenario] + _opts(options), cwd=proj)
    if task == "old_flag":
        return ctx.run(BIN + ["reliability", "--feed", feed, "--avl", avl, "--rail", rail])
    if task == "compare" or task == "export":
        args = BIN + [task] + common + list(options_files or [])
        if task == "export":
            args += ["--out", os.path.join(ctx.out, "note")]
        return ctx.run(args + _opts(options))
    if task == "chart":
        o = dict(options or {})
        o["out"] = os.path.join(ctx.out, o.get("out", "chart.svg"))
        return ctx.run(BIN + ["reliability"] + common + _opts(o))
    return ctx.run(BIN + [task] + common + _opts(options))


UNSUPPORTED = {}
