# Reference CLI adapter for stationrun, hand-written 2026-12-12 against the idea file's "Test surface"
# (`stationrun run|screen|history|report|check`). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS. Every station command runs under the line's bench simulator (bench/simbench.py), which
# provides the instrument ptys for exactly as long as the command runs.
import os

BUILD = "cmake -S . -B build && cmake --build build"
BIN = "build/stationrun"
BENCH = "bench/simbench.py"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _bench(ctx, profile, queue, dmm, argv, **kw):
    # the station configs point at bench-links/ (relative to the project root, the bench's default)
    cmd = ["python3", BENCH, "--profile", profile, "--queue", queue, "--dmm", dmm, "--"] + argv
    return ctx.run(cmd, **kw)


def _run_args(station, plan, limits, results, policy=""):
    a = [BIN, "run", "--batch", "--station", station, "--plan", plan, "--limits", limits, "--results", results]
    return a + (["--policy", policy] if policy else [])


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_run_lot(ctx, station, plan, limits, profile, queue, dmm, policy):
    res = os.path.join(ctx.out, "results")
    return _both(_bench(ctx, profile, queue, dmm, _run_args(station, plan, limits, res, policy) + ["--serials", queue],
                        timeout=600))


def act_run_lot_records(ctx, station, plan, limits, profile, queue, dmm, policy):
    r = act_run_lot(ctx, station, plan, limits, profile, queue, dmm, policy)
    for f in sorted(x for x in ctx.files() if x.startswith("results" + os.sep)):
        r["result"] += "\n" + f + "\n" + ctx.read(os.path.join(ctx.out, f))
    return r


def act_unit_history(ctx, runs, serial):
    res = os.path.join(ctx.out, "results")
    for x in runs:
        _bench(ctx, x["profile"], x["queue"], x["dmm"],
               _run_args(x["station"], x["plan"], x["limits"], res) + ["--serials", x["queue"]], timeout=600)
    return _both(ctx.run([BIN, "history", serial, "--results", res]))


def act_screen(ctx, station, plan, limits, profile, queue, keys):
    res = os.path.join(ctx.out, "results")
    argv = [BIN, "screen", "--station", station, "--plan", plan, "--limits", limits, "--results", res]
    cmd = ["python3", BENCH, "--profile", profile, "--queue", queue, "--dmm", "A", "--"] + argv
    return _both(ctx.run(cmd, stdin=keys, timeout=120))


def act_report(ctx, runs):
    res = os.path.join(ctx.out, "results")
    for x in runs:
        _bench(ctx, x["profile"], x["queue"], x["dmm"],
               _run_args(x["station"], x["plan"], x["limits"], res, x.get("policy", "")) + ["--serials", x["queue"]],
               timeout=600)
    return _both(ctx.run([BIN, "report", "--results", res, "--format", "csv"]))


def act_shift_start(ctx, station, plan, limits, golden_limits, profile, queue):
    res = os.path.join(ctx.out, "results")
    argv = _run_args(station, plan, limits, res) + ["--golden-limits", golden_limits, "--serials", queue]
    return _both(_bench(ctx, profile, queue, "A", argv, timeout=600))


def act_plan_check(ctx, plan, limits):
    return _both(ctx.run([BIN, "check", "--plan", plan, "--limits", limits]))


def act_run_tests(ctx):
    b = ctx.run(["cmake", "--build", "build"], timeout=900)
    if b.get("rc"):
        return _both(b)
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=900))
