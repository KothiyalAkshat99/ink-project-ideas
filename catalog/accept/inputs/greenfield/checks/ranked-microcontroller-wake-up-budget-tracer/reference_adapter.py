# Reference CLI adapter for wakebudget, hand-written 2026-12-11 against the idea file's "Test surface"
# (`wakebudget parse|integrate|align|attribute|compare|unattributed|timeline|project|export`). No build exists yet: a
# worked example for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import csv
import io
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
EXE = "./build/wakebudget"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_wake_counts(ctx, log):
    return _out(ctx.run([EXE, "parse", log, "--counts", "--csv"]))


def act_no_reason(ctx, log):
    return _out(ctx.run([EXE, "parse", log, "--no-reason", "--csv"]))


def act_integrate(ctx, capture):
    return _out(ctx.run([EXE, "integrate", capture, "--csv"]))


def act_align(ctx, log, capture):
    return _out(ctx.run([EXE, "align", log, capture, "--csv"]))


def act_align_raw(ctx, log, capture):
    r = ctx.run([EXE, "align", log, capture])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_by_reason(ctx, log, capture):
    return _out(ctx.run([EXE, "attribute", log, capture, "--by-reason", "--csv"]))


def act_duty(ctx, log, capture):
    return _out(ctx.run([EXE, "attribute", log, capture, "--duty"]))


def act_compare_fw(ctx, log_a, capture_a, log_b, capture_b):
    return _out(ctx.run([EXE, "compare", log_a, capture_a, log_b, capture_b, "--csv"]))


def act_unattributed(ctx, log, capture):
    return _out(ctx.run([EXE, "unattributed", log, capture, "--csv"]))


def act_sleep_charge(ctx, log, capture):
    return _out(ctx.run([EXE, "attribute", log, capture, "--sleep"]))


def act_timeline(ctx, log):
    return _out(ctx.run([EXE, "timeline", log, "--segments", "--csv"]))


def act_project_life(ctx, windows, notes):
    return _out(ctx.run([EXE, "project", windows, "--cell", notes, "--csv"]))


def act_export_wakes(ctx, log, capture):
    out = os.path.join(ctx.out, "wakes.csv")
    r = ctx.run([EXE, "export", log, capture, "-o", out])
    agg = {}
    if os.path.exists(out):
        for row in csv.DictReader(io.StringIO(ctx.read(out))):
            k = row.get("reason") or "(none)"
            a = agg.setdefault(k, [0, 0.0])
            a[0] += 1
            a[1] += float(row.get("charge_uC") or 0)
    r["result"] = "reason,wakes,charge_uC\n" + "".join(f"{k},{v[0]},{v[1]:.3f}\n" for k, v in sorted(agg.items()))
    return r


def act_run_tests(ctx):
    r = ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
