# Reference CLI adapter for shoreshift (ranked-shoreline-position-register), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: shoreshift load DIR | transects DIR --baseline B [--smoothing D] --out CSV | rates DIR --baseline B
#   [--errors E --ttable T] [--smoothing D] --out CSV [--json] [--record R] | rerun R | uncertainty E
#   | significant DIR ... [--out CSV] | export DIR ... --out FOLDER
import glob
import os

EXE = ["python3", "-m", "shoreshift"]
ENV = {"PYTHONPATH": "src"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _work(ctx, shorelines, incoming=None, add=None, name="work"):
    d = os.path.join(ctx.out, name)
    ctx.run(["mkdir", "-p", d])
    ctx.run(["sh", "-c", 'cp -p "$0"/* "$1"/', shorelines, d])
    for stem in [s for s in (add or "").split(",") if s]:
        for f in sorted(glob.glob(os.path.join(incoming, stem + ".*"))):
            ext = os.path.basename(f)[len(stem):]
            target = stem[:-3] if stem.endswith("_v2") else stem
            ctx.run(["cp", "-p", f, os.path.join(d, target + ext)])
    return d


def _opts(errors=None, ttable=None, smoothing=None):
    o = []
    if errors:
        o += ["--errors", errors]
    if ttable:
        o += ["--ttable", ttable]
    if smoothing:
        o += ["--smoothing", str(smoothing)]
    return o


def _pick(ctx, r, csvpick, path, column, **keys):
    p = ctx.run(["python3", "-I", csvpick, path, column] + ["%s=%s" % kv for kv in keys.items()])
    # the cell alone is the result; the tool's stderr stays in err for crash detection
    return {"rc": r.get("rc"), "out": r.get("out"), "err": r.get("err"), "result": (p.get("out") or "").strip()}


def act_load(ctx, shorelines):
    return _both(ctx.run(EXE + ["load", shorelines], env=ENV))


def act_crossing_value(ctx, shorelines, baseline, csvpick, transect, survey, column="distance_m", smoothing=None, incoming=None, add=None):
    d = _work(ctx, shorelines, incoming, add)
    out = os.path.join(ctx.out, "crossings.csv")
    r = ctx.run(EXE + ["transects", d, "--baseline", baseline, "--out", out] + _opts(smoothing=smoothing), env=ENV)
    return _pick(ctx, r, csvpick, out, column, transect_id=transect, survey_date=survey)


def act_crossings_show(ctx, shorelines, baseline, csvpick=None, smoothing=None):
    out = os.path.join(ctx.out, "crossings.csv")
    return _both(ctx.run(EXE + ["transects", shorelines, "--baseline", baseline, "--out", out] + _opts(smoothing=smoothing), env=ENV))


def act_rate_value(ctx, shorelines, baseline, csvpick, transect, column, errors=None, ttable=None, rules=None, smoothing=None,
                   incoming=None, add=None):
    d = _work(ctx, shorelines, incoming, add)
    out = os.path.join(ctx.out, "rates.csv")
    r = ctx.run(EXE + ["rates", d, "--baseline", baseline, "--out", out] + _opts(errors, ttable, smoothing), env=ENV)
    return _pick(ctx, r, csvpick, out, column, transect_id=transect)


def act_rates_show(ctx, shorelines, baseline, csvpick=None, rules=None, errors=None, ttable=None, json=False, smoothing=None,
                   incoming=None, add=None):
    d = _work(ctx, shorelines, incoming, add)
    out = os.path.join(ctx.out, "rates.csv")
    return _both(ctx.run(EXE + ["rates", d, "--baseline", baseline, "--out", out] + _opts(errors, ttable, smoothing)
                         + (["--json"] if json else []), env=ENV))


def act_uncertainty_show(ctx, errors):
    return _both(ctx.run(EXE + ["uncertainty", errors], env=ENV))


def act_significant(ctx, shorelines, baseline, errors, ttable):
    return _both(ctx.run(EXE + ["significant", shorelines, "--baseline", baseline] + _opts(errors, ttable), env=ENV))


def act_significant_csv(ctx, shorelines, baseline, errors, ttable, csvpick=None):
    out = os.path.join(ctx.out, "significant.csv")
    r = ctx.run(EXE + ["significant", shorelines, "--baseline", baseline, "--out", out] + _opts(errors, ttable), env=ENV)
    n = ctx.run(["sh", "-c", 'tail -n +2 "$0" | grep -c .', out])
    return {"rc": r.get("rc"), "out": r.get("out"), "err": r.get("err"), "result": (n.get("out") or "").strip()}


def act_record_rerun(ctx, shorelines, baseline, csvpick, errors, ttable, rules, incoming, stage):
    d = _work(ctx, shorelines)
    rec = os.path.join(ctx.out, "run_record.json")
    r = ctx.run(EXE + ["rates", d, "--baseline", baseline, "--out", os.path.join(ctx.out, "rates.csv"), "--record", rec]
                + _opts(errors, ttable, 200), env=ENV)
    if stage == "record":
        return {"rc": r.get("rc"), "out": r.get("out"), "err": r.get("err"), "result": ctx.read(rec) if os.path.exists(rec) else ""}
    if stage == "swap":
        for f in sorted(glob.glob(os.path.join(incoming, "sl_1961-01-22_v2.*"))):
            ctx.run(["cp", "-p", f, os.path.join(d, "sl_1961-01-22" + os.path.basename(f)[len("sl_1961-01-22_v2"):])])
    return _both(ctx.run(EXE + ["rerun", rec], env=ENV))


def act_export(ctx, shorelines, baseline, csvpick, exportcheck, errors, ttable, rules, incoming, smoothing=None, add=None, show=False):
    d = _work(ctx, shorelines, incoming, add)
    out = os.path.join(ctx.out, "for_planners")
    r = ctx.run(EXE + ["export", d, "--baseline", baseline, "--out", out] + _opts(errors, ttable, smoothing), env=ENV, timeout=300)
    res = (ctx.run(["python3", "-I", exportcheck, out]).get("out") or "")
    csvs = sorted(glob.glob(os.path.join(out, "**", "*.csv"), recursive=True))
    cell = ctx.run(["python3", "-I", csvpick, csvs[0] if csvs else os.path.join(out, "rates.csv"), "LRR", "transect_id=T020"])
    res += "pick T020 LRR %s\n" % (cell.get("out") or "").strip()
    if show:
        notes = sorted(glob.glob(os.path.join(out, "METHOD*")) + glob.glob(os.path.join(out, "README*")) + glob.glob("METHOD*") + glob.glob("README*"))
        res += "== NOTE ==\n" + (ctx.read(notes[0]) if notes else "")
    return {"rc": r.get("rc"), "out": r.get("out"), "err": r.get("err"), "result": res}


def act_run_tests(ctx):
    return ctx.run(["python3", "-m", "pytest", "-q"], env=ENV, timeout=900)
