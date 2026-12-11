# Reference CLI adapter for qpcr, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED CLI (per session the
# check_adapter LLM writes the real one from README/--help):
#   qpcr cq RUN... --layout MAP [-o OUT.csv] ; qpcr curves RUN --layout MAP -o OUT.csv ; qpcr replicates RUN --layout MAP
#   qpcr rel RUN... --layout MAP... --design DESIGN ; qpcr stdcurve RUN --layout MAP ; qpcr melt MELT --layout MAP --tm TM
#   qpcr study DIR --study STUDY ; qpcr genorm|pfaffl|stats DIR --study STUDY [--efficiency F] ; qpcr figure bars|curves
#   qpcr deposit DIR --study STUDY -o OUTDIR  (writes <study>.rdml, miqe_report.md, MANIFEST.sha256)
import os

BUILD = ["python3 -m venv .venv", ".venv/bin/pip install --no-index --find-links vendor/wheels -e ."]
Q = ".venv/bin/qpcr"


def smoke(ctx):
    return ctx.run([Q, "--help"])


def _args(task, inputs, options):
    a = [task]
    for p in inputs:
        low = p.lower()
        if low.endswith("map.csv") or os.path.basename(low).startswith("map") or low.endswith("_map.csv"):
            a += ["--layout", p]
        elif low.endswith("design.txt") or "design" in os.path.basename(low):
            a += ["--design", p]
        elif low.endswith("study.txt"):
            a += ["--study", p]
        elif low.endswith("exclude.csv"):
            a += ["--exclude", p]
        elif low.endswith("efficiencies.csv"):
            a += ["--efficiency", p]
        elif low.endswith("assays_tm.csv"):
            a += ["--tm", p]
        else:
            a += [p]
    for k, v in (options or {}).items():
        a += ["--" + str(k).replace("_", "-"), str(v)]
    return a


def act_analysis(ctx, task, inputs, select, options=None):
    out = os.path.join(ctx.out, "result.csv")
    r = ctx.run([Q] + _args(task, inputs, options) + ["-o", out], timeout=900)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    if not select:
        t = ctx.run(["cat", out])
        t["result"] = t["out"] + r["err"]
        return t
    head = ctx.run(["head", "-n", "1", out])
    cmd = ["grep", "-F"]
    for s in select:
        cmd += ["-e", s]
    rows = ctx.run(cmd + [out])
    rows["result"] = head["out"] + rows["out"] + r["err"]
    return rows


def act_row_count(ctx, task, inputs):
    out = os.path.join(ctx.out, "rows.csv")
    r = ctx.run([Q] + _args(task, inputs, None) + ["-o", out], timeout=900)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    return ctx.run(["wc", "-l", out])


def act_figure(ctx, task, inputs, options=None):
    out = os.path.join(ctx.out, "fig.svg")
    r = ctx.run([Q, "figure"] + _args(task, inputs, options)[0:] + ["-o", out])
    if os.path.exists(out):
        r["result"] = ctx.read(out)
    return r


def act_deposit(ctx, inputs, part):
    od = os.path.join(ctx.out, "deposit")
    r = ctx.run([Q] + _args("deposit", inputs, None) + ["-o", od], timeout=900)
    names = [f for f in ctx.files() if f.startswith("deposit" + os.sep)]
    if part == "rdml_xml":
        z = [f for f in names if f.endswith(".rdml")]
        if z:
            return ctx.run(["unzip", "-p", os.path.join(ctx.out, z[0]), "rdml_data.xml"])
    want = {"report": ".md", "manifest": "MANIFEST"}.get(part, "")
    hits = [f for f in names if (f.endswith(want) if part == "report" else want in f)]
    if hits:
        r["result"] = ctx.read(os.path.join(ctx.out, hits[0]))
    return r


UNSUPPORTED = {}
