# Reference CLI adapter for caadjust, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Each action uses a fresh H2
# database file in ctx.out.
import os

BUILD = "mvn -o -q -DskipTests package"
JAR = ["java", "-jar", "target/caadjust.jar"]
APPROVER = "a.nolan"


def _db(ctx):
    return os.path.join(ctx.out, "desk")


def _run(ctx, args, **kw):
    r = ctx.run(JAR + ["--db", _db(ctx)] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(JAR + ["--help"])


def _init(ctx, securities, funds, lots, prices):
    return _run(ctx, ["init", "--securities", securities, "--funds", funds, "--lots", lots, "--prices", prices])


def _setup(ctx, setup, approve=True):
    text = _init(ctx, setup["securities"], setup["funds"], setup["lots"], setup["prices"])["result"]
    if setup.get("elections"):
        text += _run(ctx, ["elections", "import", setup["elections"]])["result"]
    if setup.get("trades"):
        text += _run(ctx, ["trades", "import", setup["trades"]])["result"]
    if setup.get("rules"):
        a = ["rules", "import", "--settlement", setup["rules"]]
        for c in setup.get("calendars") or []:
            a += ["--calendar", c]
        text += _run(ctx, a)["result"]
    if setup.get("rates"):
        text += _run(ctx, ["rates", "import", setup["rates"]])["result"]
    if setup.get("fx_policy"):
        text += _run(ctx, ["funds", "fx-policy", setup["fx_policy"]])["result"]
    for feed in setup.get("feeds") or []:
        text += _run(ctx, ["feed", "import", feed])["result"]
        if approve:
            text += _run(ctx, ["approve", "--all", "--by", APPROVER])["result"]
            text += _run(ctx, ["apply"])["result"]
    return text


def act_open_items(ctx, securities, funds, lots, prices, steps, auto_apply=None):
    text = _init(ctx, securities, funds, lots, prices)["result"]
    if auto_apply:
        r = _run(ctx, ["config", "set", "auto-apply", "on"])
        text += r["result"]
        if r.get("rc"):
            r["result"] = text
            return r
    for step in steps:
        kind, _, val = step.partition(":")
        if kind == "import":
            text += _run(ctx, ["feed", "import", val])["result"]
        else:
            text += _run(ctx, ["approve", val, "--by", APPROVER])["result"]
            text += _run(ctx, ["apply"])["result"]
    r = _run(ctx, ["inbox"])
    r["result"] = text + "\n" + r["result"]
    return r


def act_position(ctx, setup, fund, isin, as_of):
    _setup(ctx, setup)
    return _run(ctx, ["position", "--fund", fund, "--isin", isin, "--as-of", as_of])


def act_fund_cash(ctx, setup, fund, isin):
    _setup(ctx, setup)
    return _run(ctx, ["cash", "--fund", fund, "--isin", isin])


def act_why(ctx, setup, fund, isin, as_of):
    _setup(ctx, setup)
    return _run(ctx, ["why", fund, isin, as_of])


def act_price_history(ctx, setup, isin, **kw):
    _setup(ctx, setup)
    a = ["prices", isin, "--from", kw["from"], "--to", kw["to"]]
    if kw.get("as_published"):
        a.append("--as-published")
    return _run(ctx, a)


def act_holdings_report(ctx, setup, fund, as_of):
    _setup(ctx, setup)
    out = os.path.join(ctx.out, "report_%s_%s.csv" % (fund, as_of))
    r = _run(ctx, ["report", "holdings", "--fund", fund, "--as-of", as_of, "--as-published", "--out", out])
    if os.path.exists(out):
        r["result"] += "\n" + ctx.read(out)
    return r


def act_event_dates(ctx, setup):
    _setup(ctx, setup, approve=False)
    return _run(ctx, ["inbox", "--all", "--dates"])


def act_review_list(ctx, setup):
    _setup(ctx, setup)
    return _run(ctx, ["journal", "review-list"])


def act_base_income(ctx, setup, fund, isin):
    _setup(ctx, setup)
    return _run(ctx, ["income", "--fund", fund, "--isin", isin, "--base"])


def act_bulk_query(ctx, securities, funds, lots, prices, events, query, fund, isin, as_of):
    _init(ctx, securities, funds, lots, prices)
    _run(ctx, ["history", "import", events], timeout=1700)
    if query == "position":
        return _run(ctx, ["position", "--fund", fund, "--isin", isin, "--as-of", as_of])   # its own elapsed
    return _run(ctx, ["why", fund, isin, as_of])


def act_run_tests(ctx):
    r = ctx.run(["mvn", "-o", "-q", "test"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
