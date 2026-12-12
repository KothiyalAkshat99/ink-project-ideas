# Reference CLI adapter for bdxintake, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Each action uses a fresh SQLite
# file in ctx.out.
import os

BUILD = "dotnet build --no-restore"
APP = ["dotnet", "run", "--no-build", "--project", "src/BdxIntake", "--"]


def _run(ctx, args, **kw):
    r = ctx.run(APP + ["--db", os.path.join(ctx.out, "bdx.db")] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(APP + ["--help"])


def _v(coverholder, file, date_order=None):
    a = ["validate", "--coverholder", coverholder, file]
    return a + (["--date-order", date_order] if date_order else [])


def act_validate(ctx, coverholder, file, date_order=None):
    return _run(ctx, _v(coverholder, file, date_order))


def act_load_rows(ctx, coverholder, file, date_order=None):
    r = _run(ctx, _v(coverholder, file, date_order))
    r["result"] += _run(ctx, ["rows", "--coverholder", coverholder, "--file", os.path.basename(file)])["result"]
    return r


def act_corrections_log(ctx, files):
    text = ""
    for f in files:
        text += _run(ctx, _v(f["coverholder"], f["file"]))["result"]
    r = _run(ctx, ["corrections", "log"])
    r["result"] = text + r["result"]
    return r


def act_status(ctx, partners, received, month, as_of):
    _run(ctx, ["partners", "load", partners])
    _run(ctx, ["receipts", "load", received])
    return _run(ctx, ["status", "--month", month, "--as-of", as_of, "--plain"])


def act_open_rejections(ctx, coverholder, file, pack_date, response, as_of):
    _run(ctx, _v(coverholder, file))
    _run(ctx, ["rejections", "pack", "--coverholder", coverholder, "--date", pack_date, "--out", ctx.out])
    _run(ctx, ["responses", "load", response])
    return _run(ctx, ["rejections", "open", "--as-of", as_of])


def act_claims_summary(ctx, coverholder, risks, claims, month):
    for f in risks:
        _run(ctx, _v(coverholder, f))
    for f in claims:
        _run(ctx, ["claims", "load", "--coverholder", coverholder, f])
    return _run(ctx, ["claims", "summary", "--coverholder", coverholder, "--month", month])


def act_history_query(ctx, history, coverholder, min_gross, reload=False, **rng):
    runs = [_run(ctx, ["history", "load", history], timeout=1800)]
    if reload:
        runs.append(_run(ctx, ["history", "load", history], timeout=1800))
    r = _run(ctx, ["query", "--coverholder", coverholder, "--from", rng["from"], "--to", rng["to"],
                   "--min-gross", str(min_gross)])
    r["result"] = "".join(x["result"] for x in runs) + r["result"]
    r["elapsed"] = sum(x.get("elapsed") or 0 for x in runs + [r])   # timing covers the loads and the query
    return r


def act_convert(ctx, coverholder, file):
    out = os.path.join(ctx.out, "v2.csv")
    r = _run(ctx, ["convert", "--to", "v2", "--coverholder", coverholder, file, "--out", out])
    if os.path.exists(out):
        r["result"] += ctx.read(out)
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--no-restore"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
