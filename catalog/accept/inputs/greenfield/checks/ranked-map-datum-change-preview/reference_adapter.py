# Reference CLI adapter for datumshift, hand-written 2026-12-11 against the idea file's "Test surface"
# (`datumshift info|mark|fwd|inv|point|shifts|areas|batch|compare|trial|note|notes|diff|run|decide|exceptions`) and the
# public header the ETL team asked for in s10. No build exists yet: a worked example for the check_adapter LLM; every
# flag is a GUESS. Notes and decisions live in a sidecar next to the layer the product is pointed at.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "build/datumshift"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_layer_info(ctx, layer):
    return _both(ctx.run([EXE, "info", layer]))


def act_mark_transform(ctx, marks, mark):
    return _both(ctx.run([EXE, "mark", marks, mark]))


def act_to_mga(ctx, lat, lon, zone):
    return _both(ctx.run([EXE, "fwd", "--zone", str(zone), str(lat), str(lon)]))


def act_from_mga(ctx, e, n, zone):
    return _both(ctx.run([EXE, "inv", "--zone", str(zone), str(e), str(n)]))


def act_mga_point(ctx, e, n, method, grid=None):
    a = [EXE, "point", "--method", method, str(e), str(n)] + (["--grid", grid] if grid else [])
    return _both(ctx.run(a))


def act_shift_report(ctx, layer, method, grid=None):
    out = os.path.join(ctx.out, "shifts.csv")
    a = [EXE, "shifts", layer, "--method", method, "-o", out] + (["--grid", grid] if grid else [])
    r = ctx.run(a)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_polygon_areas(ctx, layer):
    r = ctx.run([EXE, "areas", layer, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_batch_run(ctx, folder):
    return _both(ctx.run([EXE, "batch", folder, "-o", os.path.join(ctx.out, "gda2020")]))


def act_compare_methods(ctx, layer, grid):
    return _both(ctx.run([EXE, "compare", layer, "--grid", grid, "--csv"]))


def act_compare_trial(ctx, layer, trial, grid):
    return _both(ctx.run([EXE, "trial", layer, trial, "--grid", grid]))


def act_review_note(ctx, layer, asset_id, text):
    r = ctx.run([EXE, "note", layer, asset_id, text])
    ctx.run([EXE, "shifts", layer, "--method", "helmert", "-o", os.path.join(ctx.out, "rerun.csv")])
    listing = ctx.run([EXE, "notes", layer])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (listing.get("out") or "")
    return r


def act_diff_exports(ctx, old, new, grid):
    return _both(ctx.run([EXE, "diff", old, new, "--grid", grid]))


def act_bulk_transform(ctx, layer, grid):
    return _both(ctx.run([EXE, "run", layer, "--grid", grid, "-o", os.path.join(ctx.out, "bulk_gda2020.geojson")],
                         timeout=600))


def act_export_exceptions(ctx, layer, approve, reject, grid):
    ctx.run([EXE, "decide", layer, approve, "approve"])
    ctx.run([EXE, "decide", layer, reject, "reject"])
    out = os.path.join(ctx.out, "exceptions.csv")
    r = ctx.run([EXE, "exceptions", layer, "--grid", grid, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_etl_probe(ctx, probe, grid):
    exe = os.path.join(ctx.out, "probe")
    c = ctx.run(["cc", "-std=c11", "-O2", "-Iinclude", probe, "-Lbuild", "-ldatumshift", "-lm", "-o", exe])
    if c["rc"] != 0:
        return _both(c)
    return _both(ctx.run([exe, grid]))
