# Reference CLI adapter for collateralloc, hand-written 2026-12-12 against the idea file's "Test surface". No build
# exists yet: a worked example for the check_adapter LLM; every subcommand and flag is a GUESS. Each action works in a
# fresh folder under ctx.out (state, saved plans, scenarios).
import os

BUILD = "mvn -o -q -DskipTests package"
JAR = ["java", "-jar", "target/collateralloc.jar"]


def _r(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _cl(ctx, args, **kw):
    return _r(ctx.run(JAR + ["--home", os.path.join(ctx.out, "home")] + args, **kw))


def smoke(ctx):
    return ctx.run(JAR + ["--help"])


def _base(setup):
    a = ["--date", setup["date"], "--inventory", setup["positions"], "--obligations", setup["obligations"]]
    for s in setup["schedules"]:
        a += ["--schedule", s]
    if setup.get("yesterday"):
        a += ["--yesterday", setup["yesterday"]]
    return a


def act_eligibility(ctx, setup, isin=None):
    if isin:
        return _cl(ctx, ["explain", isin] + _base(setup))
    return _cl(ctx, ["feasibility"] + _base(setup))


def _plan_args(allocator=None, sticky=None, no_limits=None, pins=None, settings=None):
    a = []
    if allocator:
        a += ["--allocator", allocator]
    if sticky:
        a.append("--sticky")
    if no_limits:
        a.append("--no-limits")
    for p in pins or []:
        a += ["--pin", p]
    if settings:
        a += ["--settings", settings]
    return a


def act_plan(ctx, setup, **kw):
    return _cl(ctx, ["plan"] + _base(setup) + _plan_args(**kw))


def act_next_day(ctx, setup, positions2, obligations2, date2, sticky=None):
    _cl(ctx, ["plan", "--save"] + _base(setup) + _plan_args(sticky=sticky))
    d2 = dict(setup, positions=positions2, obligations=obligations2, date=date2)
    d2.pop("yesterday", None)
    return _cl(ctx, ["plan", "--from-saved", setup["date"], "--substitutions"] + _base(d2) + _plan_args(sticky=sticky))


def act_limits_report(ctx, setup, allocator):
    return _cl(ctx, ["limits", "report"] + _base(setup) + ["--allocator", allocator])


def act_whatif(ctx, setup, issuer, cqs):
    return _cl(ctx, ["whatif", "downgrade", issuer, "--cqs", str(cqs)] + _base(setup))


def act_scale_solve(ctx, setup, which):
    cold = _cl(ctx, ["plan", "--save"] + _base(setup), timeout=900)
    if which == "cold":
        return cold
    return _cl(ctx, ["plan", "--warm-from", setup["date"]] + _base(setup), timeout=900)   # its own elapsed


def act_run_tests(ctx):
    return _r(ctx.run(["mvn", "-o", "-q", "test"], timeout=900))


def act_grid_dump(ctx, setup, pins=None, select=None):
    keys = os.path.join(ctx.out, "keys.txt")
    with open(keys, "w") as f:
        for p in pins or []:
            f.write("pin %s\n" % p)
        if pins:
            f.write("replan\n")
        if select:
            f.write("select %s\n" % select)
        f.write("quit\n")
    dump = os.path.join(ctx.out, "screen.txt")
    r = _cl(ctx, ["tui", "--keys", keys, "--dump", dump] + _base(setup))
    r["result"] = ctx.read(dump) if os.path.exists(dump) else ""
    return r
