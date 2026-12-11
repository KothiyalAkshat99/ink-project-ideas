# Reference CLI adapter for transectkit, hand-written 2026-12-11 against the idea file's "Test surface"
# (`transectkit offsets|drift|coverage|quadrats|review|years|season|guide`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import glob
import json
import os
import re

BUILD = "go build -mod=vendor -o transectkit ."
EXE = "./transectkit"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _json(ctx, args, timeout=120):
    r = ctx.run([EXE] + args + ["--json"], env=ENV, timeout=timeout)
    try:
        return r, json.loads(r.get("out") or "null")
    except ValueError:
        return r, None


def act_offsets(ctx, transects, transect, track):
    r, j = _json(ctx, ["offsets", "--transects", transects, transect, track])
    if not j:
        r["result"] = _both(r)
        return r
    rows = ["fix,along_m,offset_m"] + ["%d,%.2f,%.2f" % (i + 1, f["along_m"], f["offset_m"]) for i, f in enumerate(j["fixes"])]
    r["result"] = "\n".join(rows) + "\n"
    return r


def act_drift(ctx, transects, transect, track):
    r, j = _json(ctx, ["drift", "--transects", transects, transect, track])
    j = j or {}
    segs = j.get("segments", [])
    out = ["segments: %d" % len(segs)]
    out += ["segment: %.1f %.1f %s %.1f" % (s["from_m"], s["to_m"], s["side"], s["max_offset_m"]) for s in segs]
    if "uncertain" in j:
        out.append("uncertain: %d" % j["uncertain"])
    if "direction" in j:
        out.append("direction: %s" % j["direction"])
    r["result"] = "\n".join(out) + "\n"
    return r


def act_coverage(ctx, transects, transect, track):
    r, j = _json(ctx, ["coverage", "--transects", transects, transect, track])
    j = j or {}
    out = ["coverage: %.2f" % j.get("coverage_pct", -1), "gaps: %d" % len(j.get("gaps", []))]
    out += ["gap: %.1f %.1f %d" % (g["from_m"], g["to_m"], g["seconds"]) for g in j.get("gaps", [])]
    r["result"] = "\n".join(out) + "\n"
    return r


def act_quadrats(ctx, transects, transect, waypoints, datasheet):
    r, j = _json(ctx, ["quadrats", "--transects", transects, transect, waypoints, "--sheet", datasheet])
    rows = ["waypoint,planned_m,along_m,ok"]
    for q in (j or {}).get("quadrats", []):
        rows.append("%s,%d,%.1f,%s" % (q["waypoint"], q["planned_m"], q["along_m"], "yes" if q["ok"] else "no"))
    r["result"] = "\n".join(rows) + "\n"
    return r


def act_review_screen(ctx, transects, folder, keys):
    # the product's review command has a --script mode: keys on stdin, one per line, prints the last View()
    r = ctx.run([EXE, "review", "--transects", transects, folder, "--script", "-"], stdin="\n".join(keys) + "\n",
                env=ENV, timeout=60)
    r["result"] = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", _both(r))
    return r


def act_compare_years(ctx, transects, transect, tracks, what):
    r, j = _json(ctx, ["years", "--transects", transects, transect] + list(tracks))
    j = j or {}
    if what == "quadrats":
        r["result"] = "comparable: " + ", ".join(sorted(j.get("comparable_quadrats", []))) + "\n"
        return r
    years = j.get("years", [])
    rows = ["bin_from_m," + ",".join("mean_offset_%s" % y for y in years)]
    for b in j.get("bins", []):
        rows.append("%d," % b["from_m"] + ",".join("" if v is None else "%.1f" % v for v in b["mean_offset_m"]))
    r["result"] = "\n".join(rows) + "\n"
    return r


def act_season(ctx, transects, folder):
    out = os.path.join(ctx.out, "season.csv")
    r = ctx.run([EXE, "season", "--transects", transects, folder, "-o", out], env=ENV, timeout=300)
    r["result"] = ctx.read(out) if os.path.exists(out) else _both(r)
    return r


def act_guide(ctx, transects, folder, transect):
    outdir = os.path.join(ctx.out, "guides")
    r = ctx.run([EXE, "guide", "--transects", transects, folder, "-o", outdir], env=ENV, timeout=300)
    files = sorted(glob.glob(os.path.join(outdir, "*")))
    mine = [f for f in files if os.path.basename(f).startswith(transect)]
    r["result"] = "guides: %d\n" % len([f for f in files if re.match(r"T\d\d", os.path.basename(f))]) + (ctx.read(mine[0]) if mine else "")
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
