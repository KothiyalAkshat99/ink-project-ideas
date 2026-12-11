# Reference CLI adapter for wardshift, hand-written 2026-12-11 against the idea file's "Test surface"
# (`wardshift load|switch|totals|slivers|compare|notes|conflicts|topology|pack`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import csv
import glob
import io
import json
import os

BUILD = "dotnet build -c Release --no-restore"
EXE = "./bin/wardshift"
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _base(parcels, current, points, electors):
    return ["--parcels", parcels, "--current", current, "--points", points, "--electors", electors]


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


def act_load(ctx, parcels, current, draft, points):
    r, j = _j(ctx, ["load", parcels, current, draft, points])
    names = ["parcels", "lea_current", "draft_A", "address_points"]
    r["result"] = _csv(["layer", "features", "crs", "missing_ids"],
                       [(n, x["features"], x.get("crs") or "unknown", x.get("missingIds", 0)) for n, x in zip(names, j or [])])
    return r


def _switch(ctx, parcels, current, points, electors, draft, extra=()):
    return _j(ctx, ["switch", draft] + _base(parcels, current, points, electors) + list(extra))


def act_moves(ctx, parcels, current, points, electors, draft):
    r, j = _switch(ctx, parcels, current, points, electors, draft)
    r["result"] = _csv(["parcel_id", "old_ward", "new_ward", "electors"],
                       [(x["parcelId"], x["old"], x["new"], x["electors"]) for x in (j or []) if x["old"] != x["new"]])
    return r


def act_switch(ctx, parcels, current, points, electors, draft):
    r, j = _switch(ctx, parcels, current, points, electors, draft)
    r["result"] = _csv(["parcel_id", "old_ward", "new_ward", "electors", "split"],
                       [(x["parcelId"], x["old"], x["new"], x["electors"], "yes" if x.get("split") else "no") for x in (j or [])])
    return r


def act_totals(ctx, parcels, current, points, electors, draft):
    r, j = _j(ctx, ["totals", draft] + _base(parcels, current, points, electors))
    r["result"] = _csv(["ward", "area_ha", "electors", "deviation_pct", "outside_10pct"],
                       [(x["ward"], x["areaHa"], x["electors"], x["deviationPct"], "yes" if x.get("outside") else "no")
                        for x in (j or [])])
    return r


def act_slivers(ctx, parcels, current, points, electors, draft):
    r, j = _j(ctx, ["slivers", draft] + _base(parcels, current, points, electors))
    r["result"] = _csv(["parcel_id", "ward", "area_m2", "width_m"],
                       [(x["parcelId"], x["ward"], x["areaM2"], x["widthM"]) for x in (j or [])])
    return r


def act_compare(ctx, parcels, current, points, electors, a, b):
    r, j = _j(ctx, ["compare", a, b] + _base(parcels, current, points, electors))
    r["result"] = _csv(["parcel_id", "current", "A", "B"], [(x["parcelId"], x["current"], x["a"], x["b"]) for x in (j or [])])
    return r


def act_note(ctx, parcels, current, points, electors, draft, edited, wards, text):
    ctx.run([EXE, "notes", "add", draft, "--between", ",".join(wards), "--text", text], env=ENV)
    r = ctx.run([EXE, "notes", "list", edited, "--from", draft], env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_conflicts(ctx, parcels, current, points, electors, b, b2, b3):
    r, j = _j(ctx, ["conflicts", b, b2, b3] + _base(parcels, current, points, electors))
    r["result"] = _csv(["parcel_id", "B", "B2", "B3"], [(x["parcelId"], x["b"], x["b2"], x["b3"]) for x in (j or [])])
    return r


def act_topology(ctx, draft, current):
    r, j = _j(ctx, ["topology", draft, "--district", current])
    r["result"] = _csv(["kind", "wards", "area_m2", "x", "y"],
                       [(x["kind"], ";".join(sorted(x.get("wards") or [])), x["areaM2"], x["x"], x["y"]) for x in (j or [])])
    return r


def act_switch_corrected(ctx, parcels, corrected, current, points, electors, draft):
    r, j = _switch(ctx, parcels, current, points, electors, draft, ["--corrections", corrected])
    r["result"] = _csv(["parcel_id", "old_ward", "new_ward", "electors", "split"],
                       [(x["parcelId"], x["old"], x["new"], x["electors"], "yes" if x.get("split") else "no") for x in (j or [])])
    return r


def act_rerun_stats(ctx, parcels, corrected, current, points, electors, draft):
    ctx.run([EXE, "switch", draft] + _base(parcels, current, points, electors), env=ENV)
    r, j = _j(ctx, ["switch", draft, "--corrections", corrected, "--stats"] + _base(parcels, current, points, electors))
    r["result"] = str((j or {}).get("recomputed", "")) if isinstance(j, dict) else ""
    return r


def act_export(ctx, parcels, current, points, electors, draft):
    return ctx.run([EXE, "pack", draft, "--out", ctx.out] + _base(parcels, current, points, electors), env=ENV)


def _ring_area(r):
    return abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1)) / 2)


def act_export_reimport(ctx, parcels, current, points, electors, draft):
    r = act_export(ctx, parcels, current, points, electors, draft)
    g = sorted(glob.glob(os.path.join(ctx.out, "*.geojson")))
    rows = []
    if g:
        fc = json.load(open(g[0]))
        feats = []
        for f in fc["features"]:
            geom = f["geometry"]
            polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
            ha = sum(_ring_area(p[0]) - sum(_ring_area(h) for h in p[1:]) for p in polys) / 10000
            pr = f["properties"]
            feats.append((pr.get("ward") or pr.get("WARD_CODE"), ha, int(pr.get("electors", 0))))
        quota = sum(e for _, _, e in feats) / len(feats)
        for wcode, ha, e in sorted(feats):
            dev = (e - quota) / quota * 100
            rows.append((wcode, round(ha, 2), e, round(dev, 1), "yes" if abs(dev) > 10 else "no"))
    r["result"] = _csv(["ward", "area_ha", "electors", "deviation_pct", "outside_10pct"], rows)
    return r


def act_export_csv_only(ctx, parcels, current, points, electors, draft):
    return ctx.run([EXE, "export-csv", draft, "--out", ctx.out] + _base(parcels, current, points, electors), env=ENV)


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--no-restore"], env=ENV, timeout=900)
