# Reference CLI adapter for grainsettle, hand-written 2026-12-12 against the idea file's "Test surface"
# (`grainsettle tickets|receipts|worksheet|corrections|settle|statement|price|accrual|gl|pay|reconcile`). No build exists
# yet: a worked example for the check_adapter LLM; every flag is a GUESS. Each action uses its own data folder under
# ctx.out (the product keeps issued statements there from s6), so runs never share state.
import os

BUILD = "mvn -o -q -DskipTests package"
JAR = "target/grainsettle.jar"


def _cli(*a):
    return ["java", "-jar", JAR, *a]


def smoke(ctx):
    return ctx.run(_cli("--help"))


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _many(flag, paths):
    a = []
    for p in paths or []:
        a += [flag, p]
    return a


def _data(ctx):
    return ["--data", os.path.join(ctx.out, "data")]


def _ws(tickets, schedules, corrections):
    return _many("--tickets", tickets) + _many("--schedule", schedules) + _many("--corrections", corrections)


def _settle(farms, contracts, bids, basis_pricing, **kw):
    a = ["--farms", farms, "--contracts", contracts, "--basis", basis_pricing] + _many("--bids", bids)
    a += ["--from", kw["from"], "--to", kw["to"]]
    if kw.get("apply"):
        a += ["--apply", kw["apply"]]
    if kw.get("instructions"):
        a += ["--instructions", kw["instructions"]]
    if kw.get("member"):
        a += ["--member", kw["member"]]
    return a


def act_ticket_register(ctx, tickets):
    return _out(ctx.run(_cli("tickets", "register", "--csv", *_many("--tickets", tickets))))


def act_load_tickets(ctx, tickets):
    return _both(ctx.run(_cli("tickets", "check", *_many("--tickets", tickets))))


def act_day_receipts(ctx, tickets):
    return _out(ctx.run(_cli("receipts", "--csv", *_many("--tickets", tickets))))


def act_worksheet(ctx, tickets, schedules, corrections=None):
    return _out(ctx.run(_cli("worksheet", "--csv", *_ws(tickets, schedules, corrections))))


def act_worksheet_report(ctx, tickets, schedules, corrections=None):
    return _both(ctx.run(_cli("worksheet", *_ws(tickets, schedules, corrections))))


def act_corrected_tickets(ctx, tickets, schedules, corrections):
    return _out(ctx.run(_cli("corrections", "list", "--csv", *_ws(tickets, schedules, corrections))))


def act_settle(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, corrections=None, **kw):
    return _out(ctx.run(_cli("settle", "--csv", *_data(ctx), *_ws(tickets, schedules, corrections),
                             *_settle(farms, contracts, bids, basis_pricing, **kw))))


def act_settle_report(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, corrections=None, **kw):
    return _both(ctx.run(_cli("settle", *_data(ctx), *_ws(tickets, schedules, corrections),
                              *_settle(farms, contracts, bids, basis_pricing, **kw))))


def act_statement(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, member, corrections=None, **kw):
    r = ctx.run(_cli("settle", *_data(ctx), *_ws(tickets, schedules, corrections),
                     *_settle(farms, contracts, bids, basis_pricing, **kw)))
    if r["rc"] != 0:
        return _both(r)
    return _out(ctx.run(_cli("statement", *_data(ctx), "--member", member, "--last")))


def act_statement_reprint(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, member, corrections=None, **kw):
    r = ctx.run(_cli("settle", *_data(ctx), *_ws(tickets, schedules, corrections),
                     *_settle(farms, contracts, bids, basis_pricing, **kw)))
    if r["rc"] != 0:
        return _both(r)
    ctx.run(_cli("statement", *_data(ctx), "--member", member, "--last"))
    return _out(ctx.run(_cli("statement", *_data(ctx), "--member", member, "--last", "--reprint")))


def _stored(tickets, schedules, corrections, farms, bids, requests, conversions=None, kind=None):
    a = _ws(tickets, schedules, corrections) + ["--farms", farms] + _many("--bids", bids) + _many("--requests", requests)
    a += _many("--conversion", conversions)
    if kind:
        a += ["--kind", kind]
    return a


def act_price_stored(ctx, tickets, schedules, farms, bids, requests, corrections=None, conversions=None, kind=None):
    return _out(ctx.run(_cli("price", "--csv", *_data(ctx),
                             *_stored(tickets, schedules, corrections, farms, bids, requests, conversions, kind))))


def act_price_stored_report(ctx, tickets, schedules, farms, bids, requests, corrections=None, conversions=None, kind=None):
    return _both(ctx.run(_cli("price", *_data(ctx),
                              *_stored(tickets, schedules, corrections, farms, bids, requests, conversions, kind))))


def act_storage_accrual(ctx, tickets, schedules, farms, bids, requests, as_of, corrections=None, conversions=None,
                        kind=None):
    r = ctx.run(_cli("accrual", "--csv", "--as-of", as_of, *_data(ctx),
                     *_stored(tickets, schedules, corrections, farms, bids, requests, conversions, kind)))
    return _out(r) if r["rc"] == 0 else _both(r)


def act_gl_export(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, gl_map, corrections=None, **kw):
    out = os.path.join(ctx.out, "gl.csv")
    r = ctx.run(_cli("settle", *_data(ctx), *_ws(tickets, schedules, corrections),
                     *_settle(farms, contracts, bids, basis_pricing, **kw)))
    if r["rc"] != 0:
        return _both(r)
    g = ctx.run(_cli("gl", "export", *_data(ctx), "--map", gl_map, "-o", out))
    g["result"] = ctx.read(out) if os.path.exists(out) else ""
    return g


def _pay(ctx, tickets, schedules, farms, contracts, bids, basis_pricing, deductions, liens, banks, ach_setup,
         pay_date, corrections=None, **kw):
    r = ctx.run(_cli("settle", *_data(ctx), *_ws(tickets, schedules, corrections),
                     *_settle(farms, contracts, bids, basis_pricing, **kw)))
    if r["rc"] != 0:
        return r, None
    d = os.path.join(ctx.out, "pay")
    p = ctx.run(_cli("pay", *_data(ctx), "--deductions", deductions, "--liens", liens, "--banks", banks,
                     "--ach-setup", ach_setup, "--date", pay_date, "-o", d))
    return p, d


def act_payment_run(ctx, **kw):
    r, d = _pay(ctx, **kw)
    if d is None or r["rc"] != 0:
        return _both(r)
    f = os.path.join(d, "ach.txt")
    r["result"] = ctx.read(f) if os.path.exists(f) else ""
    return r


def act_payment_summary(ctx, **kw):
    r, d = _pay(ctx, **kw)
    if d is None or r["rc"] != 0:
        return _both(r)
    f = os.path.join(d, "payments.csv")
    r["result"] = ctx.read(f) if os.path.exists(f) else ""
    return r


def act_check_register(ctx, **kw):
    r, d = _pay(ctx, **kw)
    if d is None or r["rc"] != 0:
        return _both(r)
    f = os.path.join(d, "checks.csv")
    r["result"] = ctx.read(f) if os.path.exists(f) else ""
    return r


def act_payment_report(ctx, **kw):
    r, _ = _pay(ctx, **kw)
    return _both(r)


def act_reconcile_legacy(ctx, legacy, tickets, schedules, corrections):
    out = os.path.join(ctx.out, "exceptions.csv")
    r = ctx.run(_cli("reconcile", "--legacy", legacy, *_ws(tickets, schedules, corrections), "--exceptions", out),
                timeout=200)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_reconcile_report(ctx, legacy, tickets, schedules, corrections):
    return _both(ctx.run(_cli("reconcile", "--legacy", legacy, *_ws(tickets, schedules, corrections)), timeout=200))
