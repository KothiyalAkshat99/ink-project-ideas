# Reference CLI adapter for caseclimate, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = ["python3 -m venv .venv", ".venv/bin/pip install --no-index --find-links wheels -e ."]
CC = ".venv/bin/caseclimate"


def smoke(ctx):
    return ctx.run([CC, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _data(d):
    a = []
    for p in d.get("loggers") or []:
        a += ["--loggers", p]
    for k in ("register", "movements", "terms", "calibration"):
        if d.get(k):
            a += ["--" + k, d[k]]
    return a


def act_logger_summary(ctx, files):
    return _both(ctx.run([CC, "loggers"] + list(files)))


def act_daily_summary(ctx, file, day):
    out = os.path.join(ctx.out, "daily.csv")
    r = ctx.run([CC, "daily", file, "-o", out])
    if r["rc"] != 0:
        return _both(r)
    g = ctx.run(["sh", "-c", 'head -n 1 "$1"; grep -- "$2" "$1"', "x", out, day])
    g["result"] = g.get("out") or ""
    return g


def act_read_broken_export(ctx, file):
    return _both(ctx.run([CC, "loggers", file]))


def act_where_was(ctx, object, at, data):
    return _both(ctx.run([CC, "where", object, "--at", at] + _data(data)))


def act_exposure(ctx, object, data):
    return _both(ctx.run([CC, "exposure", "--object", object] + _data(data), timeout=300))


def act_reading_corrected(ctx, serial, at, data):
    return _both(ctx.run([CC, "reading", serial, "--at", at] + _data(data)))


def act_check_certificates(ctx, data):
    return _both(ctx.run([CC, "certificates"] + _data(data)))


def act_events(ctx, object, merge_gap, data):
    return _both(ctx.run([CC, "events", "--object", object, "--merge-gap", str(merge_gap)] + _data(data)))


def act_whatif(ctx, plan, data):
    return _both(ctx.run([CC, "whatif", "--plan", plan] + _data(data)))


def act_lender_report(ctx, data):
    out = os.path.join(ctx.out, "rapport")
    r = ctx.run([CC, "report"] + _data(data) + ["-o", out], timeout=300)
    if r["rc"] != 0:
        return _both(r)
    t = ctx.run(["sh", "-c", 'cat "$1"/*.md; for f in "$1"/*.png; do file "$f"; done', "x", out])
    t["result"] = t.get("out") or ""
    return t


def act_saved_run_replay(ctx, object, old, new, show):
    s = ctx.run([CC, "exposure", "--object", object, "--save-run", "old"] + _data(old), timeout=300)
    n = ctx.run([CC, "exposure", "--object", object] + _data(new), timeout=300)
    if show == "now":
        return _both(n)
    return _both(ctx.run([CC, "runs", "replay", "old", "--object", object], timeout=300))


def act_run_tests(ctx):
    return ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=600)
