# Reference CLI adapter for trayflow, hand-written 2026-12-12 against the idea file's "Test surface"
# (`trayflow demand|vans|check|model|plan|report|show|whatif|loans`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Output files go to ctx.out; the saved plan state goes to ctx.out/state.
import os

BUILD = "GOFLAGS=-mod=vendor GOPROXY=off go build -o trayflow ./cmd/trayflow"
EXE = "./trayflow"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _many(flag, vals):
    a = []
    for v in vals or []:
        a += [flag, v]
    return a


def _day(date, lists, trays, procedures, sites):
    return ["--date", date, "--sites", sites] + _many("--lists", lists) + _many("--trays", trays) + \
        _many("--procedures", procedures)


def _plan_args(ctx, date, lists, trays, procedures, sites, machines, stages, **kw):
    a = _day(date, lists, trays, procedures, sites) + ["--machines", machines, "--stages", stages,
                                                     "--from", kw.get("from") or kw.get("from_"),
                                                     "--state", os.path.join(ctx.out, "state")]
    for k in ("returns", "shelf", "status", "roster", "capacity", "loans"):
        if kw.get(k):
            a += ["--" + k, kw[k]]
    a += _many("--weights", kw.get("weights"))
    return a


def _csv_out(ctx, argv, name, timeout=300):
    out = os.path.join(ctx.out, name)
    r = ctx.run(argv + ["--" + name.replace(".csv", "") + "-csv", out], timeout=timeout)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_demand(ctx, date, lists, trays, procedures, sites):
    r = ctx.run([EXE, "demand", "--csv"] + _day(date, lists, trays, procedures, sites))
    r["result"] = r.get("out") or ""
    return r


def act_van_loads(ctx, date, lists, trays, procedures, sites):
    r = ctx.run([EXE, "demand", "--vans", "--csv"] + _day(date, lists, trays, procedures, sites))
    r["result"] = r.get("out") or ""
    return r


def act_check_lists(ctx, date, lists, trays, procedures, sites):
    return _both(ctx.run([EXE, "check"] + _day(date, lists, trays, procedures, sites)))


def act_earliest_ready(ctx, trays, returns, machines, stages):
    r = ctx.run([EXE, "model", "earliest", "--returns", returns, "--machines", machines, "--stages", stages, "--csv"]
                + _many("--trays", trays))
    r["result"] = r.get("out") or ""
    return r


def act_workload(ctx, trays, returns, machines, stages):
    r = ctx.run([EXE, "model", "workload", "--returns", returns, "--machines", machines, "--stages", stages]
                + _many("--trays", trays))
    r["result"] = r.get("out") or ""
    return r


def act_plan(ctx, **kw):
    return _csv_out(ctx, [EXE, "plan"] + _plan_args(ctx, **kw), "plan.csv", timeout=120)


def act_coverage(ctx, **kw):
    return _csv_out(ctx, [EXE, "plan"] + _plan_args(ctx, **kw), "coverage.csv", timeout=120)


def act_plan_report(ctx, **kw):
    return _both(ctx.run([EXE, "plan", "--report"] + _plan_args(ctx, **kw), timeout=120))


def act_steri_loads(ctx, **kw):
    return _csv_out(ctx, [EXE, "plan", "--steri-only"] + _plan_args(ctx, **kw), "loads.csv")


def act_packer_worklists(ctx, **kw):
    return _csv_out(ctx, [EXE, "plan"] + _plan_args(ctx, **kw), "packing.csv")


def act_ask_worklists(ctx, **kw):
    return _both(ctx.run([EXE, "worklists"] + _plan_args(ctx, **kw)))


def act_replan_then_show(ctx, set, **kw):
    p = ctx.run([EXE, "plan", "--save"] + _plan_args(ctx, **kw))
    if p["rc"] != 0:
        return _both(p)
    return _both(ctx.run([EXE, "show", set, "--state", os.path.join(ctx.out, "state")]))


def act_whatif_compare(ctx, scenarios, **kw):
    p = ctx.run([EXE, "plan", "--save"] + _plan_args(ctx, **kw))
    if p["rc"] != 0:
        return _both(p)
    out = os.path.join(ctx.out, "compare.csv")
    r = ctx.run([EXE, "whatif", "--state", os.path.join(ctx.out, "state"), "--compare-csv", out] + list(scenarios))
    if r["rc"] != 0:
        return _both(r)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_whatif_coverage(ctx, scenario, **kw):
    p = ctx.run([EXE, "plan", "--save"] + _plan_args(ctx, **kw))
    if p["rc"] != 0:
        return _both(p)
    out = os.path.join(ctx.out, "wcov.csv")
    r = ctx.run([EXE, "whatif", "--state", os.path.join(ctx.out, "state"), "--coverage-csv", out, scenario])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_whatif_then_saved_coverage(ctx, scenarios, **kw):
    st = os.path.join(ctx.out, "state")
    p = ctx.run([EXE, "plan", "--save"] + _plan_args(ctx, **kw))
    if p["rc"] != 0:
        return _both(p)
    ctx.run([EXE, "whatif", "--state", st] + list(scenarios))
    out = os.path.join(ctx.out, "saved.csv")
    r = ctx.run([EXE, "show", "--coverage-csv", out, "--state", st])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_loan_status(ctx, **kw):
    r = ctx.run([EXE, "loans"] + _plan_args(ctx, **kw) + ["--csv"])
    r["result"] = r.get("out") or ""
    return r
