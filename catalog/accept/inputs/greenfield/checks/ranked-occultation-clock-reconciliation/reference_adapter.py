# Reference CLI adapter for occtime, hand-written 2026-12-11 against the idea file's "Test surface"
# (`occtime info|markers|clock|event|combine|models|report`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import csv
import io
import json
import os

PY = ".venv/bin/python"
EXE = [PY, "-m", "occtime"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _sec(v):
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).split("T")[-1]
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def _j(ctx, args, timeout=180):
    r = ctx.run(EXE + args + ["--json"], timeout=timeout)
    try:
        return r, json.loads(r.get("out") or "null") or {}
    except ValueError:
        return r, {}


def _num(r, v):
    r["result"] = "" if v is None else ("%.6f" % v if isinstance(v, float) else str(v))
    return r


def act_info(ctx, recording, field, mid=False):
    r, j = _j(ctx, ["info", recording] + (["--mid"] if mid else []))
    v = j.get(field.replace("_utc_s", ""))
    return _num(r, _sec(v) if field.endswith("_utc_s") and v is not None else v)


def act_markers(ctx, recording):
    r, j = _j(ctx, ["markers", recording])
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["frame", "utc_second"])
    for m in sorted(j.get("markers", []), key=lambda m: m["frame"]):
        w.writerow([m["frame"], int(round(_sec(m["utc_second"])))])
    r["result"] = b.getvalue()
    return r


def act_clock(ctx, recording, model, field, log=None):
    r, j = _j(ctx, ["clock", recording, "--model", model] + (["--log", log] if log else []))
    return _num(r, j.get(field))


def act_flagged_markers(ctx, recording, log=None):
    r, j = _j(ctx, ["clock", recording, "--model", "framecount"] + (["--log", log] if log else []))
    r["result"] = "".join("%d\n" % f for f in sorted(j.get("flagged", [])))
    return r


def act_duplicates(ctx, recording):
    r = ctx.run(EXE + ["info", recording, "--check-frames"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_event(ctx, recording, field):
    r, j = _j(ctx, ["event", recording])
    v = j.get(field.replace("_utc_s", ""))
    return _num(r, _sec(v) if field.endswith("_utc_s") and v is not None else v)


def _stations_csv(rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["station", "D_utc_s", "R_utc_s", "status"])
    for s in sorted(rows, key=lambda s: s["station"]):
        w.writerow([s["station"], "%.4f" % _sec(s["D_utc"]), "%.4f" % _sec(s["R_utc"]), s["status"]])
    return b.getvalue()


def act_combine(ctx, stations, part):
    r, j = _j(ctx, ["combine", stations], timeout=300)
    if part == "dt":
        return _num(r, j.get("dt_vs_prediction_s"))
    r["result"] = _stations_csv(j.get("stations", []))
    return r


def act_models(ctx, recording, field):
    r, j = _j(ctx, ["clock", recording, "--compare-models"])
    return _num(r, j.get(field))


def act_diagnose(ctx, recording):
    r, j = _j(ctx, ["clock", recording, "--diagnose"])
    r["result"] = "diagnosis: %s\n" % j.get("diagnosis", "")
    return r


def act_report(ctx, stations, part):
    out = os.path.join(ctx.out, "timing_report.json")
    r = ctx.run(EXE + ["report", stations, "-o", out], timeout=300)
    raw = ctx.read(out) if os.path.exists(out) else ""
    if part == "raw":
        r["result"] = raw
        return r
    try:
        j = json.loads(raw)
    except ValueError:
        r["result"] = ""
        return r
    r["result"] = _stations_csv(j.get("stations", []))
    return r


def act_run_tests(ctx):
    return ctx.run([PY, "-m", "pytest", "-q"], timeout=600)
