# Reference CLI adapter for lashmeter, hand-written 2026-12-11 against the idea file's "Test surface"
# (`lashmeter align|reversals|deadband|outliers|loads|predict|validate|calib|plot|report`). No build exists yet: a
# worked example for the check_adapter LLM; every flag is a GUESS. The calibration store is a JSON file the product
# keeps; calib_roundtrip points it at a fresh file in ctx.out so runs never share state.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "./build/lashmeter"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_align_logs(ctx, ctrl, sensor, setup):
    r = ctx.run([EXE, "align", ctrl, sensor, "--setup", setup, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_find_reversals(ctx, ctrl):
    return _both(ctx.run([EXE, "reversals", ctrl]))


def act_deadband(ctx, folder):
    return _both(ctx.run([EXE, "deadband", folder]))


def act_outliers(ctx, folder):
    return _both(ctx.run([EXE, "outliers", folder]))


def act_per_load(ctx, folders):
    return _both(ctx.run([EXE, "loads"] + list(folders)))


def act_predict(ctx, folder, params, candidate_mm=None):
    a = [EXE, "predict", folder, "--params", params]
    if candidate_mm is not None:
        a += ["--backlash-mm", str(candidate_mm)]
    return _both(ctx.run(a))


def act_validate(ctx, folder, validation):
    return _both(ctx.run([EXE, "validate", folder, validation]))


def act_calib_roundtrip(ctx, first, second, validation):
    store = os.path.join(ctx.out, "calibrations.json")
    out = ""
    for f, label in ((first, "march-slow"), (second, "march-fast")):
        r = ctx.run([EXE, "calib", "save", f, "--name", label, "--store", store])
        out += (r.get("out") or "") + (r.get("err") or "")
        if r["rc"] != 0:
            r["result"] = out
            return r
    r = ctx.run([EXE, "calib", "list", "--store", store])
    out += (r.get("out") or "") + (r.get("err") or "")
    r = ctx.run([EXE, "calib", "replay", "march-slow", validation, "--store", store])
    r["result"] = out + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_plot(ctx, folder, validation):
    out = os.path.join(ctx.out, "verification.svg")
    r = ctx.run([EXE, "plot", folder, validation, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_report(ctx, folder, validation):
    out = os.path.join(ctx.out, "report.md")
    r = ctx.run([EXE, "report", folder, validation, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r
