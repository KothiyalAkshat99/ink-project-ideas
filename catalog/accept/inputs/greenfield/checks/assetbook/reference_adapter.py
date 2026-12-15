# Reference CLI adapter for assetbook, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Each action uses a fresh SQLite
# register in ctx.out and runs the shared setup described in actions.yaml.
import os

BUILD = ".venv/bin/python -m pytest -q --co"
PY = [".venv/bin/python", "-m", "assetbook"]


def _db(ctx):
    return os.path.join(ctx.out, "register.db")


def _run(ctx, args, **kw):
    r = ctx.run(PY + ["--db", _db(ctx)] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(PY + ["--help"])


def _months(through):
    y, m = int(through[:4]), int(through[5:7])
    return ["%04d-%02d" % (y, k) for k in range(1, m + 1)] if y == 2025 else []


def _setup(ctx, setup, close=True):
    text = _run(ctx, ["categories", "load", setup["categories"], "--cost-centres", setup["cost_centres"]])["result"]
    if setup.get("legacy"):
        a = ["migrate", setup["legacy"], "--tb", setup["legacy_tb"]]
        if setup.get("legacy_notes"):
            a += ["--notes", setup["legacy_notes"]]
        text += _run(ctx, a)["result"]
    if setup.get("additions"):
        text += _run(ctx, ["add", setup["additions"]])["result"]
    for f in setup.get("movements") or []:
        text += _run(ctx, ["movements", "load", f])["result"]
    if setup.get("units"):
        text += _run(ctx, ["units-of-use", setup["units"]])["result"]
        text += _run(ctx, ["readings", "load", setup["readings"]])["result"]
    if close and setup.get("close_through"):
        for mth in _months(setup["close_through"]):
            text += _run(ctx, ["close", mth])["result"]
    return text


def act_show_asset(ctx, setup, tag):
    _setup(ctx, setup)
    return _run(ctx, ["show", tag])


def act_add_file(ctx, categories, cost_centres, file):
    _run(ctx, ["categories", "load", categories, "--cost-centres", cost_centres])
    return _run(ctx, ["add", file])


def act_close_months(ctx, setup, months):
    text = _setup(ctx, setup, close=False)
    r = None
    for mth in months:
        r = _run(ctx, ["close", mth])
        text += r["result"]
        if r.get("rc"):
            r["result"] = text
            return r
    j = _run(ctx, ["journal", months[-1]])
    j["result"] = text + "\n" + j["result"]
    return j


def act_month_journal(ctx, setup, month):
    _setup(ctx, setup)
    return _run(ctx, ["journal", month, "--by", "cost-centre,category"])


def act_xero_export(ctx, setup, month):
    _setup(ctx, setup)
    out = os.path.join(ctx.out, "xero_%s.csv" % month)
    r = _run(ctx, ["journal", month, "--xero", out])
    if os.path.exists(out):
        r["result"] = ctx.read(out)
    return r


def act_reclose(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["close", setup["close_through"]])


def act_opening_report(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["opening-report"])


def act_disposals_report(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["disposals"])


def act_estimates_report(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["readings", "estimates"])


def act_periods(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["periods"])


def act_stocktake(ctx, setup, scans, date, resolutions=None):
    _setup(ctx, setup)
    text = _run(ctx, ["stocktake", "load"] + list(scans) + ["--date", date])["result"]
    if resolutions:
        text += _run(ctx, ["stocktake", "resolve", resolutions])["result"]
    r = _run(ctx, ["stocktake", "report", "--date", date])
    r["result"] = text + "\n" + r["result"]
    return r


def act_yearend(ctx, setup, tb, year):
    _setup(ctx, setup)
    return _run(ctx, ["yearend", str(year), "--tb", tb])


def act_second_book(ctx, setup, rules, year):
    _setup(ctx, setup)
    return _run(ctx, ["second-book", "--rules", rules, "--year", str(year)])


def act_run_tests(ctx):
    r = ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
