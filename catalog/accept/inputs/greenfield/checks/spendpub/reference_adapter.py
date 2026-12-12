# Reference CLI adapter for spendpub, hand-written 2026-12-12 against the idea file's "Test surface"
# (`spendpub register|ledger|card|decide|publish|queue|history|changes|reconcile|idmap|checks|run|resume|stages`,
# every command with --db and --today; profiles in profiles/*.toml). No build exists yet: a worked example for the
# check_adapter LLM; every flag and path is a GUESS.
import os
import shutil

BUILD = "python3 -m pip install --no-index --find-links vendor/wheels -e . -q"
EXE = ["python3", "-m", "spendpub"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    db = os.path.join(ws, "spendpub.db")
    r = ctx.run(EXE + ["init", "--db", db, "--profiles", os.path.join(ws, "profiles")])
    if os.path.exists(os.path.join(ws, "register", "suppliers.csv")):
        ctx.run(EXE + ["register", os.path.join(ws, "register", "suppliers.csv"), "--db", db])
    return ws, db


STEP = {
    "register": lambda a: ["register", a[0]],
    "ledger": lambda a: ["ledger", a[0], a[1]],
    "card": lambda a: ["card", a[0], a[1]],
    "decide": lambda a: ["decide", a[0], a[1], a[2], "--note", " ".join(a[3:])],
    "publish": lambda a: ["publish", a[0], a[1]],
    "idmap": lambda a: ["idmap", a[0]],
    "checks": lambda a: ["checks", a[0], a[1]],
    "run": lambda a: ["run", a[0], a[1]],
    "resume": lambda a: ["resume", a[0], a[1]],
}


def _script(ctx, ws, db, script):
    log = []
    for line in ctx.read(script).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split()
        argv = STEP[p[1]](p[2:])
        argv = [os.path.join(ws, x) if "/" in x and os.path.exists(os.path.join(ws, x)) else x for x in argv]
        r = ctx.run(EXE + argv + ["--db", db, "--today", p[0], "--out", os.path.join(ws, "published")])
        log.append((r.get("out") or "") + (r.get("err") or ""))
    return "".join(log)


def _file(ctx, path):
    return {"rc": 0, "out": "", "err": "", "result": ctx.read(path) if os.path.exists(path) else ""}


def _show(ctx, ws, db, show, log):
    pub = os.path.join(ws, "published")
    kind, _, rest = show.partition(":")
    if kind == "publication":
        council, month = rest.split(":")
        return _file(ctx, os.path.join(pub, f"{council}-spend-{month}.csv"))
    if kind == "version":
        council, month, n = rest.split(":")
        return _file(ctx, os.path.join(pub, "history", f"{council}-spend-{month}.v{n}.csv"))
    if kind == "redactions":
        council, month = rest.split(":")
        return _file(ctx, os.path.join(pub, "logs", f"{council}-redactions-{month}.csv"))
    if kind == "queue":
        r = ctx.run(EXE + ["queue", rest, "--csv", "--db", db])
    elif kind == "changes":
        council, month = rest.split(":")
        r = ctx.run(EXE + ["changes", council, month, "--db", db])
    elif kind == "reconciliation":
        council, month = rest.split(":")
        return _file(ctx, os.path.join(pub, "logs", f"{council}-reconciliation-{month}.txt"))
    elif kind == "checks":
        council, quarter = rest.split(":")
        return _file(ctx, os.path.join(pub, "checks", f"{council}-checks-{quarter}.csv"))
    elif kind == "stages":
        council, month = rest.split(":")
        r = ctx.run(EXE + ["stages", council, month, "--db", db])
    elif kind == "output":
        return {"rc": 0, "out": "", "err": "", "result": log}
    else:
        return {"rc": 2, "out": "", "err": f"unsupported show {show}"}
    r["result"] = r.get("out") or ""
    return r


def act_run_script(ctx, project, script, show):
    ws, db = _ws(ctx, project)
    return _show(ctx, ws, db, show, _script(ctx, ws, db, script))


def act_publish_with_cards(ctx, project, script, show):
    return act_run_script(ctx, project, script, show)
