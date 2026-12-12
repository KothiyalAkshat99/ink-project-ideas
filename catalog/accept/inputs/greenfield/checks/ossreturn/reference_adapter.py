# Reference CLI adapter for ossreturn, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every flag and output path is a GUESS.
import os
import shutil

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    return ws, os.path.join(ws, "oss.db")


def _p(ctx, ws, x):
    if x.startswith("check_inputs:"):
        return os.path.join(ctx.assets, "check_inputs", x.split(":", 1)[1])
    return os.path.join(ws, x)


def _script(ctx, ws, db, script):
    log = []
    for line in ctx.read(script).splitlines():
        if not line.strip():
            continue
        p = line.split()
        day, step, a = p[0], p[1], p[2:]
        a = [_p(ctx, ws, x) if ("/" in x or x.startswith("check_inputs:")) else x for x in a]
        r = ctx.run(EXE + [step] + a + ["--db", db, "--today", day, "--out", os.path.join(ws, "out")])
        log.append((r.get("out") or "") + (r.get("err") or ""))
    return "".join(log)


def _show(ctx, ws, db, show, log):
    if show == "output":
        return {"rc": 0, "out": "", "err": "", "result": log}
    kind, _, arg = show.partition(":")
    r = ctx.run(EXE + ["show", kind] + arg.split(":") + ["--db", db, "--out", os.path.join(ws, "out")])
    r["result"] = r.get("out") or ""
    return r


def act_run_script(ctx, project, script, show):
    ws, db = _ws(ctx, project)
    return _show(ctx, ws, db, show, _script(ctx, ws, db, script))


def act_threshold_report(ctx, project, script):
    ws, db = _ws(ctx, project)
    return {"rc": 0, "out": "", "err": "", "result": _script(ctx, ws, db, script)}
