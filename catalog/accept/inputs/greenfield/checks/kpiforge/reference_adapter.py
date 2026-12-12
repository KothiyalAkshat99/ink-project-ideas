# Reference CLI adapter for kpiforge, hand-written 2026-12-12 against the idea file's "Test surface"
# (`kpiforge inventory|value|kpi|check|compare|export-daily|coverage|review|busy-hour|ingest|explain|signoff`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "python3 -m pip install --no-index --find-links wheels -q -e . && python3 -m compileall -q src"
EXE = ".venv/bin/kpiforge"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _extra(extra):
    out = []
    for p in extra or []:
        out += ["--with", p]
    return out


def act_inventory(ctx, source):
    return _both(ctx.run([EXE, "inventory", source]))


def act_counter_value(ctx, source, cell, counter, rop, extra=None):
    return _both(ctx.run([EXE, "value", "--cell", cell, "--counter", counter, "--rop", rop] + _extra(extra)
                         + list(source)))


def act_kpi_values(ctx, source, formulas, kpi, level, period, start, end=None, objects=None, extra=None,
                   options=None):
    a = [EXE, "kpi", "--kpi", kpi, "--level", level, "--period", period, "--from", start]
    a += ["--to", end] if end else []
    for f in formulas:
        a += ["--formulas", f]
    for o in objects or []:
        a += ["--object", o]
    for o in options or []:
        if "legacy" in o:
            a += ["--legacy-pmx"]
        elif "suspect" in o:
            a += ["--include-suspect"]
        elif "published" in o:
            a += ["--as-published", o.split()[-1]]
    return _both(ctx.run(a + _extra(extra) + list(source), timeout=900))


def act_check_formulas(ctx, files, extra=None):
    return _both(ctx.run([EXE, "check"] + _extra(extra) + list(files)))


def act_compare_legacy(ctx, source, formulas, export, kpi=None, extra=None):
    a = [EXE, "compare", "--pmx", export] + sum((["--formulas", f] for f in formulas), [])
    a += ["--kpi", kpi] if kpi else []
    return _both(ctx.run(a + _extra(extra) + list(source)))


def act_export_daily_cells(ctx, source, formulas, day, extra=None):
    out = os.path.join(ctx.out, "daily.csv")
    r = ctx.run([EXE, "export-daily", "--day", day, "-o", out] + sum((["--formulas", f] for f in formulas), [])
                + _extra(extra) + list(source))
    if os.path.exists(out):
        r["result"] = ctx.read(out)
    else:
        _both(r)
    return r


def act_coverage(ctx, source, day, topology=None, cell=None, incomplete_only=False):
    a = [EXE, "coverage", "--day", day] + (["--topology", topology] if topology else [])
    a += (["--cell", cell] if cell else []) + (["--incomplete"] if incomplete_only else [])
    return _both(ctx.run(a + list(source)))


def act_weekly_review(ctx, source, formulas, thresholds, exclusions, topology, week_start, extra=None):
    out = os.path.join(ctx.out, "review")
    r = ctx.run([EXE, "review", "--week", week_start, "--thresholds", thresholds, "--exclusions", exclusions,
                 "--topology", topology, "-o", out] + sum((["--formulas", f] for f in formulas), [])
                + _extra(extra) + list(source), timeout=900)
    text = ""
    for name in sorted(ctx.files(out)) if os.path.isdir(out) else []:
        if name.endswith(".csv"):
            text = ctx.read(os.path.join(out, name)) + text
        elif name.endswith(".md"):
            text += ctx.read(os.path.join(out, name))
    r["result"] = text or (r.get("out") or "") + (r.get("err") or "")
    return r


def act_busy_hour(ctx, source, formulas, cell, day, extra=None):
    return _both(ctx.run([EXE, "busy-hour", "--cell", cell, "--day", day] + sum((["--formulas", f] for f in formulas), [])
                         + _extra(extra) + list(source)))


def act_ingest_store(ctx, source, store, days):
    a = [EXE, "ingest", "--store", store]
    for d in days:
        a += ["--day", d]
    return _both(ctx.run(a + [source], timeout=1800))


def act_store_listing(ctx, store):
    return _both(ctx.run(["find", store, "-type", "f"]))


def act_explain_kpi(ctx, formulas, kpi, day, as_of=None, extra=None):
    a = [EXE, "explain", kpi, "--day", day] + (["--as-published", as_of] if as_of else [])
    return _both(ctx.run(a + sum((["--formulas", f] for f in formulas), []) + _extra(extra)))


def act_signoff_report(ctx, source, formulas, exports, extra=None):
    out = os.path.join(ctx.out, "signoff.md")
    a = [EXE, "signoff", "-o", out] + sum((["--pmx", e] for e in exports), [])
    r = ctx.run(a + sum((["--formulas", f] for f in formulas), []) + _extra(extra) + list(source), timeout=900)
    r["result"] = (ctx.read(out) if os.path.exists(out) else "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    return _both(ctx.run([".venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider"], timeout=900))
