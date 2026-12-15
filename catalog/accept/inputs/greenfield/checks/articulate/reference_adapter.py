# Reference CLI adapter for articulate, hand-written 2026-12-12 against the idea file's "Test surface"
# (`articulate load|evaluate|explain|legacy|suggest|queue|decide|requirements`, with --db). No build exists yet: a worked
# example for the check_adapter LLM; every flag and output path is a GUESS.
import os
import shutil

BUILD = "cargo build --release --offline"
EXE = ["target/release/articulate"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    return ws, os.path.join(ws, "articulate.db")


def _p(ws, x):
    return x if os.path.isabs(x) else os.path.join(ws, x)


def _read(ctx, p):
    return ctx.read(p) if os.path.exists(p) else ""


def _eval(ctx, ws, db, agreements, transcripts):
    ctx.run(EXE + ["load", _p(ws, agreements), "--db", db])
    return ctx.run(EXE + ["evaluate", _p(ws, transcripts), "--db", db, "--out", os.path.join(ws, "out")])


def act_evaluate(ctx, project, agreements, transcripts, show):
    ws, db = _ws(ctx, project)
    r = _eval(ctx, ws, db, agreements, transcripts)
    r["result"] = _read(ctx, os.path.join(ws, "out", f"{show}.csv"))
    return r


def act_legacy_import(ctx, project, export, institution, transcripts, show):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["legacy", _p(ws, export), "--db", db, "--out", os.path.join(ws, "legacy-out")])
    if show == "output":
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    if show == "report":
        r["result"] = _read(ctx, os.path.join(ws, "legacy-out", "report.csv"))
        return r
    r = ctx.run(EXE + ["evaluate", _p(ws, transcripts), "--db", db, "--out", os.path.join(ws, "out")])
    r["result"] = _read(ctx, os.path.join(ws, "out", "evaluation.csv"))
    return r


def act_suggest(ctx, project, agreements, transcripts, feed):
    ws, db = _ws(ctx, project)
    _eval(ctx, ws, db, agreements, transcripts)
    r = ctx.run(EXE + ["suggest", "--feed", _p(ws, feed), "--db", db, "--out", os.path.join(ws, "out")])
    if r.get("rc") not in (0, None) and "unrecognized subcommand" in (r.get("err") or ""):
        return {"rc": 2, "out": "", "err": "unsupported: suggestions removed", "unsupported": True}
    r["result"] = _read(ctx, os.path.join(ws, "out", "suggestions.csv"))
    return r


def act_faculty(ctx, project, agreements, transcripts, decisions, show):
    ws, db = _ws(ctx, project)
    _eval(ctx, ws, db, agreements, transcripts)
    r = ctx.run(EXE + ["queue", "--db", db, "--out", os.path.join(ws, "out")])
    if decisions:
        ctx.run(EXE + ["decide", _p(ws, decisions), "--db", db])
        r = ctx.run(EXE + ["evaluate", _p(ws, transcripts), "--db", db, "--out", os.path.join(ws, "out")])
    r["result"] = _read(ctx, os.path.join(ws, "out", "queue.csv" if show == "queue" else "evaluation.csv"))
    return r


def act_requirements(ctx, project, agreements, transcripts, programs, students):
    ws, db = _ws(ctx, project)
    _eval(ctx, ws, db, agreements, transcripts)
    r = ctx.run(EXE + ["requirements", _p(ws, programs), _p(ws, students), "--db", db, "--out", os.path.join(ws, "out")])
    r["result"] = _read(ctx, os.path.join(ws, "out", "requirements.csv"))
    return r
