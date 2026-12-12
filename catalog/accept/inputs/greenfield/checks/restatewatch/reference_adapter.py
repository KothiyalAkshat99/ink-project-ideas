# Reference CLI adapter for restatewatch, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Each action uses a fresh DuckDB
# file in ctx.out and runs with cwd=ctx.out.
import glob
import os
import shutil

PY = [os.path.abspath(".venv/bin/python"), "-m", "restatewatch"]


def _run(ctx, args, **kw):
    kw.setdefault("cwd", ctx.out)
    kw.setdefault("env", {"PYTHONPATH": os.path.abspath(".")})
    r = ctx.run(PY + ["--db", os.path.join(ctx.out, "rw.duckdb")] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _load(ctx, zips, extra=()):
    text = ""
    for z in zips:
        text += _run(ctx, ["load", z] + list(extra), timeout=1800)["result"]
    return text


def smoke(ctx):
    return ctx.run(PY + ["--help"])


def act_value(ctx, zips, cik, tag, period, qtrs):
    _load(ctx, zips)
    return _run(ctx, ["value", str(cik), tag, period, "--qtrs", str(qtrs)])


def act_stats(ctx, zips):
    _load(ctx, zips)
    return _run(ctx, ["stats"])


def act_reload_stats(ctx, zips, again):
    _load(ctx, zips + [again])
    return _run(ctx, ["stats"])


def act_dump_count(ctx, zips, config=None):
    text = _load(ctx, zips, ["--config", config] if config else [])
    n = len([p for p in glob.glob(os.path.join(ctx.out, "**", "*.csv"), recursive=True)])
    return {"rc": 0, "out": text + "\ndump files: %d\n" % n, "err": "", "result": text + "\ndump files: %d\n" % n}


def act_load_bad(ctx, zip):
    return _run(ctx, ["load", zip])


def act_history(ctx, zips, cik, tag, period):
    _load(ctx, zips)
    return _run(ctx, ["history", str(cik), tag, period])


def act_restatements(ctx, zips, cik=None):
    _load(ctx, zips)
    return _run(ctx, ["restatements"] + (["--cik", str(cik)] if cik else []))


def act_restatement_summary(ctx, zips):
    _load(ctx, zips)
    return _run(ctx, ["restatements", "--summary"], timeout=1800)


def act_watch_check(ctx, zips, models):
    _load(ctx, zips)
    alerts = os.path.join(ctx.out, "alerts")
    r = _run(ctx, ["watch", "check", models, "--alerts-dir", alerts])
    for p in sorted(glob.glob(os.path.join(alerts, "**", "*"), recursive=True)):
        if os.path.isfile(p):
            r["result"] += "\n== %s\n%s" % (os.path.basename(p), ctx.read(p))
    return r


def act_export(ctx, zips, cik, format):
    _load(ctx, zips)
    out = os.path.join(ctx.out, "export." + format)
    r = _run(ctx, ["export", "--cik", str(cik), "--format", format, "--out", out])
    if format == "csv":
        r["result"] += "\n" + (ctx.read(out) if os.path.exists(out) else "")
    else:
        ok = os.path.exists(out) and open(out, "rb").read(4) == b"PAR1"
        r["result"] += "\nparquet: %s\n" % ("ok" if ok else "missing")
    return r


def act_saved_query(ctx, zips, name, params):
    _load(ctx, zips)
    args = ["query", "run", name]
    for k, v in params.items():
        args += ["--param", "%s=%s" % (k, v)]
    r = _run(ctx, args)
    r["result"] += _run(ctx, ["query", "history"])["result"]
    return r


def act_incremental(ctx, first, new):
    folder = os.path.join(ctx.out, "fsds")
    os.makedirs(folder)
    for z in first:
        shutil.copy(z, folder)
    _run(ctx, ["load", folder], timeout=3600)
    shutil.copy(new, folder)
    r = _run(ctx, ["load", folder], timeout=1800)
    r["result"] += _run(ctx, ["stats"])["result"]
    return r


def act_run_tests(ctx):
    r = ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
