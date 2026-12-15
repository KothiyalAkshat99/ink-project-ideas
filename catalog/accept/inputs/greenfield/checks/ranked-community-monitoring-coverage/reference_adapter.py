# Reference CLI adapter for rivercover, hand-written 2026-12-11 against the idea file's "Test surface"
# (`rivercover plan|assess|coverage|records|flags|compare|monthly|release`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import csv
import io
import json
import os

PY = ".venv/bin/python"
BUILD = "python3 -m venv .venv && .venv/bin/pip install --no-index --find-links vendor/wheels -e ."
EXE = [PY, "-m", "rivercover"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _common(sites, windows, exports=(), calibration=None, plan_changes=None, consent=None, reaches=None):
    a = ["--sites", sites, "--windows", windows]
    for e in exports or ():
        a += ["--export", e]
    if calibration:
        a += ["--calibration", calibration]
    if plan_changes:
        a += ["--plan-changes", plan_changes]
    if consent:
        a += ["--consent", consent]
    if reaches:
        a += ["--reaches", reaches]
    return a


def _j(ctx, args, timeout=120):
    r = ctx.run(EXE + args + ["--json"], timeout=timeout)
    try:
        return r, json.loads(r.get("out") or "null")
    except ValueError:
        return r, None


def _csv(header, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def act_plan(ctx, sites, windows):
    r, j = _j(ctx, ["plan"] + _common(sites, windows))
    rows = sorted((x["reach_id"], x["window"], " ".join(sorted(x["sites"])), len(x["sites"])) for x in (j or []))
    r["result"] = _csv(["reach_id", "window", "sites", "n_sites"], rows)
    return r


def act_assess(ctx, sites, windows, exports, calibration=None, plan_changes=None):
    r, j = _j(ctx, ["assess"] + _common(sites, windows, exports, calibration, plan_changes))
    rows = sorted((x["uuid"], x["status"], x.get("reason") or "") for x in (j or []))
    r["result"] = _csv(["uuid", "status", "reason"], rows)
    return r


def act_coverage(ctx, sites, windows, exports, calibration=None, plan_changes=None):
    r, j = _j(ctx, ["coverage"] + _common(sites, windows, exports, calibration, plan_changes))
    rows = sorted((x["reach_id"], x["window"], x["planned"], x["covered"]) for x in (j or []))
    r["result"] = _csv(["reach_id", "window", "planned", "covered"], rows)
    return r


def act_gaps(ctx, sites, windows, exports):
    r, j = _j(ctx, ["coverage"] + _common(sites, windows, exports))
    r["result"] = "".join("%s,%s\n" % (x["reach_id"], x["window"]) for x in sorted(j or [], key=lambda x: (x["reach_id"], x["window"]))
                          if x["planned"] and not x["covered"])
    return r


def act_records(ctx, sites, windows, exports, consent, calibration=None):
    r, j = _j(ctx, ["records"] + _common(sites, windows, exports, calibration, consent=consent))
    r["result"] = _csv(["uuid", "volunteer"], sorted((x["uuid"], x["volunteer"]) for x in (j or [])))
    return r


def act_flags(ctx, sites, windows, exports, reaches):
    r, j = _j(ctx, ["flags"] + _common(sites, windows, exports, reaches=reaches))
    r["result"] = _csv(["uuid", "flag"], sorted((x["uuid"], f) for x in (j or []) for f in x["flags"]))
    return r


def act_compare_plans(ctx, sites, windows, exports, plan_changes, calibration=None):
    r, j = _j(ctx, ["compare"] + _common(sites, windows, exports, calibration, plan_changes))
    rows = []
    for x in sorted(j or [], key=lambda x: x["reach_id"]):
        p1, c1, p2, c2 = x["planned_v1"], x["covered_v1"], x["planned_v2"], x["covered_v2"]
        rows.append((x["reach_id"], p1, c1, "%.1f" % (100.0 * c1 / p1 if p1 else 0), p2, c2, "%.1f" % (100.0 * c2 / p2 if p2 else 0)))
    r["result"] = _csv(["reach_id", "planned_v1", "covered_v1", "pct_v1", "planned_v2", "covered_v2", "pct_v2"], rows)
    return r


def act_monthly(ctx, sites, windows, exports, calibration):
    out = os.path.join(ctx.out, "monthly.csv")
    r = ctx.run(EXE + ["monthly"] + _common(sites, windows, exports, calibration) + ["-o", out], timeout=120)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_release(ctx, sites, windows, exports, calibration, plan_changes, consent, reaches, template, part):
    d = os.path.join(ctx.out, "release")
    r = ctx.run(EXE + ["release"] + _common(sites, windows, exports, calibration, plan_changes, consent, reaches)
                + ["--template", template, "-o", d], timeout=180)
    names = sorted(os.listdir(d)) if os.path.isdir(d) else []
    pick = {"records": "records", "exclusions": "exclusion", "gaps": "gap"}
    if part == "files":
        r["result"] = "".join(n + "\n" for n in names)
        return r
    f = next((n for n in names if pick[part] in n.lower() and n.endswith(".csv")), None)
    r["result"] = ctx.read(os.path.join(d, f)) if f else ""
    return r


def act_run_tests(ctx):
    return ctx.run([PY, "-m", "pytest", "-q"], timeout=600)
