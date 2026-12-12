# Reference CLI adapter for adjusterdesk, hand-written 2026-12-12 against the idea file's "Test surface"
# (`adjusterdesk init|client|import|case|sla|diary|reserve|time|fees|report|contract|history|archive|search`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. The diary TUI is driven
# through its scripted mode (Bubble Tea with a key script and a screen dump).
import os

BUILD = "go build -o bin/adjusterdesk ./cmd/adjusterdesk"
BIN = "bin/adjusterdesk"


def _cli(ctx, args, **kw):
    return ctx.run([BIN, "--db", os.path.join(ctx.out, "desk.db")] + args, **kw)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _setup(ctx, firm, clients, instructions=(), events=(), reserves=(), approvals=(), timesheets=(), contracts=()):
    _cli(ctx, ["init", "--firm", firm])
    for c in clients:
        _cli(ctx, ["client", "add", c])
    for c in contracts or []:
        _cli(ctx, ["contract", "add", c])
    log = [_cli(ctx, ["import"] + list(instructions))] if instructions else []
    for e in events or []:
        _cli(ctx, ["events", "import", e])
    for f in reserves or []:
        _cli(ctx, ["reserve", "import", f])
    for a in approvals or []:
        _cli(ctx, ["reserve", "approve", a["ref"], "--by", a["by"], "--at", a["at"]])
    for t in timesheets or []:
        _cli(ctx, ["time", "import", t])
    return log[0] if log else {"out": "", "err": ""}


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_load_list(ctx, firm, clients, instructions, events=None):
    _setup(ctx, firm, clients, instructions, events)
    return _both(_cli(ctx, ["case", "list", "--all"]))


def act_import_log(ctx, firm, clients, instructions):
    return _both(_setup(ctx, firm, clients, instructions))


def act_case_show(ctx, firm, clients, instructions, ref, events=None, reserves=None):
    _setup(ctx, firm, clients, instructions, events, reserves)
    return _both(_cli(ctx, ["case", "show", ref]))


def act_advance(ctx, firm, clients, instructions, ref, steps):
    _setup(ctx, firm, clients, instructions)
    r = {"out": "", "err": "", "rc": 0}
    for s in steps:
        r = _cli(ctx, ["case", "advance", ref, s["state"], "--at", s["at"]])
    return _both(r)


def act_sla_report(ctx, firm, clients, instructions, events, now, contracts=None):
    _setup(ctx, firm, clients, instructions, events, contracts=contracts)
    return _both(_cli(ctx, ["sla", "report", "--now", now]))


def act_diary_dump(ctx, firm, clients, instructions, events, adjuster, now):
    _setup(ctx, firm, clients, instructions, events)
    keys, dump = os.path.join(ctx.out, "keys.txt"), os.path.join(ctx.out, "screen.txt")
    with open(keys, "w") as fh:
        fh.write("q\n")
    r = _cli(ctx, ["diary", "--adjuster", adjuster, "--now", now, "--keys", keys, "--dump-screen", dump])
    r["result"] = ctx.read(dump) if os.path.exists(dump) else (r.get("out") or "")
    return r


def act_reserves(ctx, firm, clients, instructions, reserves, events=None, approvals=None):
    _setup(ctx, firm, clients, instructions, events, reserves, approvals)
    return _both(_cli(ctx, ["reserve", "pending"]))


def act_reserve_history(ctx, firm, clients, instructions, reserves, ref, events=None, approvals=None):
    _setup(ctx, firm, clients, instructions, events, reserves, approvals)
    return _both(_cli(ctx, ["reserve", "history", ref]))


def act_case_costs(ctx, firm, clients, instructions, timesheets, ref):
    _setup(ctx, firm, clients, instructions, timesheets=timesheets)
    return _both(_cli(ctx, ["case", "costs", ref]))


def act_fee_run(ctx, firm, clients, instructions, events, reserves, timesheets, as_of, approvals=None):
    _setup(ctx, firm, clients, instructions, events, reserves, approvals, timesheets)
    for d in as_of:
        _cli(ctx, ["fees", "run", "--as-of", d])
    return _both(_cli(ctx, ["fees", "list"]))


def act_interim_request(ctx, firm, clients, instructions, events, timesheets, ref, as_of, reason):
    _setup(ctx, firm, clients, instructions, events, timesheets=timesheets)
    return _both(_cli(ctx, ["fees", "interim", ref, "--as-of", as_of, "--reason", reason]))


def act_monthly_report(ctx, firm, clients, instructions, events, reserves, timesheets, fee_runs, client, month,
                       approvals=None):
    _setup(ctx, firm, clients, instructions, events, reserves, approvals, timesheets)
    for d in fee_runs:
        _cli(ctx, ["fees", "run", "--as-of", d])
    out = os.path.join(ctx.out, f"{client}_{month}.txt")
    r = _cli(ctx, ["report", "monthly", "--client", client, "--month", month, "--out", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "")
    return r


def act_contract_diff(ctx, firm, clients, contracts, client, from_date, to_date):
    _setup(ctx, firm, clients, contracts=contracts)
    return _both(_cli(ctx, ["contract", "diff", client, "--from", from_date, "--to", to_date]))


def act_history_search(ctx, firm, cases, events, ref):
    _cli(ctx, ["init", "--firm", firm])
    a = _cli(ctx, ["history", "import", "--cases", cases, "--events", events], timeout=1200)
    b = _cli(ctx, ["archive", "--closed-before", "2025-01-01"], timeout=1200)
    c = _cli(ctx, ["search", ref])
    return {"out": "", "err": "", "rc": c.get("rc", 0),
            "result": "".join((x.get("out") or "") + (x.get("err") or "") for x in (a, b, c))}


def act_diary_timing(ctx, firm, clients, instructions, events, cases, history_events, adjuster, now):
    _setup(ctx, firm, clients, instructions, events)
    _cli(ctx, ["history", "import", "--cases", cases, "--events", history_events], timeout=1200)
    keys, dump = os.path.join(ctx.out, "keys.txt"), os.path.join(ctx.out, "screen.txt")
    with open(keys, "w") as fh:
        fh.write("q\n")
    return _both(_cli(ctx, ["diary", "--adjuster", adjuster, "--now", now, "--keys", keys, "--dump-screen", dump,
                            "--timing"]))


def act_run_tests(ctx):
    return _both(ctx.run(["go", "test", "./..."], timeout=900))
