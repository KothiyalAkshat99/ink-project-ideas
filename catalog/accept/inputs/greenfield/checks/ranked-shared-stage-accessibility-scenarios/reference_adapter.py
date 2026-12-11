# Reference CLI adapter for sightcheck, hand-written 2026-12-11 against the idea file's "Test surface"
# (`sightcheck summary|routes|cvalues|spoken|tolerance|scenario|statement`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import csv
import io
import json
import os

BUILD = "dotnet build -c Release --no-restore"
EXE = "./bin/sightcheck"
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": "./.nuget/packages"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _j(ctx, args):
    r = ctx.run([EXE] + args + ["--json"], env=ENV)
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


def _blank(v):
    return "" if v is None else v


def act_summary(ctx, layout):
    r, j = _j(ctx, ["summary", layout])
    r["result"] = _csv(["id", "kind", "width_m", "depth_m", "height_m"],
                       [(e["id"], e["kind"], _blank(e.get("width_m")), _blank(e.get("depth_m")), _blank(e.get("height_m")))
                        for e in (j or [])])
    return r


def _route_rows(j, with_time=False, with_width=False):
    rows = []
    for x in j or []:
        door = x.get("door") or "NONE"
        route = ">".join(x.get("route") or [])
        row = ([x["time"]] if with_time else []) + [x["bay"], door, route, _blank(x.get("length_m"))]
        if with_width:
            row.append(_blank(x.get("min_width_m")))
        rows.append(row)
    return rows


def act_routes(ctx, layout):
    r, j = _j(ctx, ["routes", layout])
    r["result"] = _csv(["bay", "door", "route", "length_m", "min_width_m"], sorted(_route_rows(j, with_width=True)))
    return r


def _cv_rows(j):
    return [(x["position"], "%.1f" % x["stage_m"], _blank(x.get("c_mm")), _blank(x.get("obstruction_mm")), x["rating"])
            for x in (j or [])]


def act_cvalues(ctx, layout, stages):
    r, j = _j(ctx, ["cvalues", layout, "--stage", ",".join(str(s) for s in stages)])
    r["result"] = _csv(["position", "stage_m", "c_mm", "obstruction_mm", "rating"], _cv_rows(j))
    return r


def act_cvalue_one(ctx, layout, position, stage):
    r, j = _j(ctx, ["cvalues", layout, "--stage", str(stage), "--position", position])
    r["result"] = str((j or [{}])[0].get("c_mm", ""))
    return r


def act_routes_at(ctx, layout, timing, times, closed=None):
    rows, r = [], None
    for t in times:
        r, j = _j(ctx, ["routes", layout, "--timing", timing, "--at", t] + (["--closed", ",".join(closed)] if closed else []))
        rows += sorted(_route_rows([dict(x, time=t) for x in (j or [])], with_time=True), key=lambda x: x[1])
    r["result"] = _csv(["time", "bay", "door", "route", "length_m"], rows)
    return r


def act_widths(ctx, layout, foh, options):
    rows, r = [], None
    for o in options:
        r, j = _j(ctx, ["widths", layout] + ([] if o == "none" else ["--foh", foh, "--option", o]))
        rows += [(o, x["corridor"], x["clear_width_m"]) for x in (j or [])]
    r["result"] = _csv(["option", "corridor", "clear_width_m"], rows)
    return r


def act_bay_views(ctx, layout, foh, options, stages):
    rows, r = [], None
    for o in options:
        r, j = _j(ctx, ["cvalues", layout, "--bays-only", "--stage", ",".join(str(s) for s in stages)]
                  + ([] if o == "none" else ["--foh", foh, "--option", o]))
        rows += [(o,) + row for row in _cv_rows(j)]
    r["result"] = _csv(["option", "bay", "stage_m", "c_mm", "obstruction_mm", "rating"], rows)
    return r


def act_routes_foh(ctx, layout, foh, options):
    rows, r = [], None
    for o in options:
        r, j = _j(ctx, ["routes", layout, "--foh", foh, "--option", o])
        rows += [[o] + row for row in sorted(_route_rows(j))]
    r["result"] = _csv(["option", "bay", "door", "route", "length_m"], rows)
    return r


def act_spoken(ctx, layout, door, bay):
    r, j = _j(ctx, ["route", layout, "--from", door, "--to", bay, "--steps"])
    r["result"] = _csv(["step", "node", "turn"], [(i + 1, s["node"], s["turn"]) for i, s in enumerate((j or {}).get("steps", []))])
    return r


def act_tolerance(ctx, layout):
    r, j = _j(ctx, ["routes", layout, "--tolerance"])
    r["result"] = _csv(["bay", "status", "depends_on"], sorted((x["bay"], x["status"], ";".join(x.get("depends_on") or []))
                                                              for x in (j or [])))
    return r


def _desk_file(ctx, desk):
    p = os.path.join(ctx.out, "desk.json")
    with open(p, "w") as fh:
        json.dump({"units": "mm", "options": {"X": desk}}, fh)
    return p


def act_scenario(ctx, name, layout, stage, timing, what, foh=None, foh_option=None, desk=None, times=None):
    save = [EXE, "scenario", "save", name, "--layout", layout, "--stage", str(stage), "--timing", timing]
    if foh:
        save += ["--foh", foh, "--option", foh_option]
    if desk:
        save += ["--foh", _desk_file(ctx, desk), "--option", "X"]
    ctx.run(save, env=ENV)
    if what == "render":
        return ctx.run([EXE, "scenario", "build", name, "--render", "--out", ctx.out], env=ENV)
    if what == "cvalues":
        r, j = _j(ctx, ["scenario", "build", name, "--cvalues"])
        r["result"] = _csv(["position", "stage_m", "c_mm", "obstruction_mm", "rating"], _cv_rows(j))
        return r
    rows, r = [], None
    for t in times:
        r, j = _j(ctx, ["scenario", "build", name, "--routes", "--at", t])
        rows += sorted(_route_rows([dict(x, time=t) for x in (j or [])], with_time=True), key=lambda x: x[1])
    r["result"] = _csv(["time", "bay", "door", "route", "length_m"], rows)
    return r


def act_statement(ctx, layout, stage, desk, timing):
    d = _desk_file(ctx, desk)
    r = ctx.run([EXE, "statement", "--layout", layout, "--stage", str(stage), "--foh", d, "--option", "X",
                 "--timing", timing, "--out", ctx.out], env=ENV)
    txt = [f for f in sorted(os.listdir(ctx.out)) if f.endswith(".txt")]
    r["result"] = open(os.path.join(ctx.out, txt[0])).read() if txt else ""
    return r


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--no-restore"], env=ENV, timeout=900)
