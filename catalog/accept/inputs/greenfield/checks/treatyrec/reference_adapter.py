# Reference CLI adapter for treatyrec, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Each action uses a fresh SQLite
# file in ctx.out and runs the shared setup described in actions.yaml.
import os

BUILD = "dotnet build --no-restore"
APP = ["dotnet", "run", "--no-build", "--project", "src/TreatyRec", "--"]


def _run(ctx, args, **kw):
    r = ctx.run(APP + ["--db", os.path.join(ctx.out, "treaty.db")] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(APP + ["--help"])


def _setup(ctx, setup):
    runs = [_run(ctx, ["register", "load", setup["register"], "--premium", setup["premium"]])]
    if setup.get("rates"):
        runs.append(_run(ctx, ["rates", "load", setup["rates"]]))
    for f in setup.get("claims") or []:
        runs.append(_run(ctx, ["claims", "load", f], timeout=1800))
    for f in setup.get("events") or []:
        runs.append(_run(ctx, ["events", "load", f, "--assign", setup.get("assign", "rules")]))
    if setup.get("overrides"):
        runs.append(_run(ctx, ["overrides", "load", setup["overrides"]]))
    return runs


def act_cessions(ctx, setup, claim):
    _setup(ctx, setup)
    return _run(ctx, ["cessions", "--claim", claim])


def act_programme_totals(ctx, setup, programme, year):
    _setup(ctx, setup)
    return _run(ctx, ["totals", "--programme", programme, "--year", str(year)])


def act_cat_report(ctx, setup, year):
    _setup(ctx, setup)
    return _run(ctx, ["cat", "--year", str(year)])


def act_event_claims(ctx, setup, event):
    _setup(ctx, setup)
    return _run(ctx, ["events", "claims", event])


def act_statement(ctx, setup, reinsurer, quarter, factors=None):
    _setup(ctx, setup)
    if factors:
        _run(ctx, ["factors", "load", factors])
    return _run(ctx, ["statement", "build", "--reinsurer", reinsurer, "--quarter", quarter])


def act_reconcile(ctx, setup, statements, commutation=None):
    _setup(ctx, setup)
    text = ""
    for st in statements:
        text += _run(ctx, ["claims", "load", st["claims"]])["result"]
        text += _run(ctx, ["statement", "import", st["file"]])["result"]
    if commutation:
        text += _run(ctx, ["commute", "--year", str(commutation["year"]), "--layers", ",".join(commutation["layers"]),
                           "--date", commutation["date"], "--amount", str(commutation["amount"])])["result"]
    r = _run(ctx, ["queue", "list", "--all", "--plain"])
    r["result"] = text + r["result"]
    return r


def act_internal_report(ctx, setup, quarter, ibnr=None):
    _setup(ctx, setup)
    if ibnr:
        _run(ctx, ["ibnr", "load", ibnr])
    return _run(ctx, ["report", "internal", "--quarter", quarter])


def act_slip_check(ctx, setup, slip, year, build=False):
    _setup(ctx, setup)
    if build:
        r = _run(ctx, ["slip", "build", slip, "--year", str(year)])
        r["result"] += _run(ctx, ["register", "show", "--year", str(year)])["result"]
        return r
    return _run(ctx, ["slip", "check", slip, "--year", str(year)])


def act_stop_loss(ctx, setup, year, attachment_pct, limit_pct):
    _setup(ctx, setup)
    return _run(ctx, ["stoploss", "--programme", "MOTOR", "--year", str(year), "--attachment", str(attachment_pct),
                      "--limit", str(limit_pct)])


def act_commutation(ctx, setup, year, layers, date, amount):
    _setup(ctx, setup)
    return _run(ctx, ["commute", "--year", str(year), "--layers", ",".join(layers), "--date", date, "--amount", str(amount)])


def act_quarter_end(ctx, setup, quarter):
    runs = _setup(ctx, setup)
    r = _run(ctx, ["quarter-end", "--quarter", quarter], timeout=1800)
    r["result"] += _run(ctx, ["stats"])["result"]
    r["elapsed"] = sum(x.get("elapsed") or 0 for x in runs + [r])   # timing covers the loads and the run
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--no-restore"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
