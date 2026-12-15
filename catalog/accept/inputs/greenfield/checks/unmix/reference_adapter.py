# Reference CLI adapter for unmix, hand-written 2026-12-14 against the idea file's "Test surface"
# (`unmix flight|season|line|explain|pixels|reprocess|fms`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Each action uses a fresh season store in ctx.out.
import os

BUILD = "python3 -m venv .venv && .venv/bin/pip install --no-index --find-links vendor/wheels -e ."
BIN = ".venv/bin/unmix"


def _cli(ctx, args, **kw):
    return ctx.run([BIN] + args, **kw)


def _store(ctx):
    return os.path.join(ctx.out, "season.db")


def _pick(csv_text, columns):
    lines = [l for l in csv_text.splitlines() if l.strip()]
    head = [h.strip() for h in lines[0].split(",")]
    idx = [head.index(c) for c in columns]
    rows = [",".join(columns)]
    for l in lines[1:]:
        cells = l.split(",")
        rows.append(",".join(cells[i] for i in idx))
    return "\n".join(rows) + "\n"


def _season(ctx, flights, fields, library, extra=()):
    s = _store(ctx)
    _cli(ctx, ["season", "--store", s, "init", "--fields", fields, "--library", library])
    return _cli(ctx, ["season", "--store", s, "add"] + list(flights) + list(extra), timeout=1800)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_unmix_flight(ctx, flight, fields, library, columns):
    r = _cli(ctx, ["flight", flight, "--fields", fields, "--library", library, "--csv"])
    if r["rc"] == 0:
        r["result"] = _pick(r["out"], columns)
    return r


def act_season(ctx, flights, fields, library):
    _season(ctx, flights, fields, library)
    return _cli(ctx, ["season", "--store", _store(ctx), "table", "--csv"])


def act_season_changes(ctx, flights, fields, library):
    _season(ctx, flights, fields, library)
    return _cli(ctx, ["season", "--store", _store(ctx), "changes", "--csv"])


def act_grower_report(ctx, flights, fields, library):
    _season(ctx, flights, fields, library)
    path = os.path.join(ctx.out, "weekrapport.csv")
    r = _cli(ctx, ["season", "--store", _store(ctx), "report", "-o", path])
    if os.path.exists(path):
        r["result"] = ctx.read(path)
    return r


def act_add_flight_stats(ctx, base, new, fields, library):
    _season(ctx, base, fields, library)
    r = _cli(ctx, ["season", "--store", _store(ctx), "add", "--stats"] + list(new))
    keep = [l for l in (r["out"] + r["err"]).splitlines()
            if l.lower().startswith(("flights unmixed", "pixels unmixed", "field results computed"))]
    r["result"] = "\n".join(keep) + "\n"
    return r


def act_add_flight_table(ctx, base, new, fields, library):
    _season(ctx, base, fields, library)
    _cli(ctx, ["season", "--store", _store(ctx), "add"] + list(new))
    return _cli(ctx, ["season", "--store", _store(ctx), "table", "--csv"])


def act_full_line(ctx, flight, fields, library):
    r = _cli(ctx, ["line", flight, "--fields", fields, "--library", library, "--csv"], timeout=5400)
    if r["rc"] == 0:
        r["result"] = _pick(r["out"], ["perceel_id", "necrotic_pct"])
    return r


def act_explain(ctx, flights, fields, library, field, flight_id):
    _season(ctx, flights, fields, library)
    return _cli(ctx, ["explain", "--store", _store(ctx), field, flight_id])


def act_pixel_export(ctx, flights, fields, library, field, flight_id):
    _season(ctx, flights, fields, library)
    path = os.path.join(ctx.out, "pixels.csv")
    r = _cli(ctx, ["pixels", "--store", _store(ctx), field, flight_id, "-o", path])
    if os.path.exists(path):
        r["result"] = _pick(ctx.read(path), ["line", "sample"])
    return r


def act_reprocess(ctx, flights, fields, library, workers):
    _season(ctx, flights, fields, library)
    path = os.path.join(ctx.out, "archive.csv")
    r = _cli(ctx, ["season", "--store", _store(ctx), "reprocess", "--workers", str(workers), "--archive", path],
             timeout=1800)
    if os.path.exists(path):
        r["result"] = ctx.read(path)
    return r


def act_fms_export(ctx, flights, fields, library, columns):
    r = act_fms_geojson(ctx, flights, fields, library)
    return r   # the adapter LLM turns the GeoJSON properties into the requested CSV columns


def act_fms_geojson(ctx, flights, fields, library):
    _season(ctx, flights, fields, library)
    path = os.path.join(ctx.out, "waarnemingen.geojson")
    r = _cli(ctx, ["fms", "--store", _store(ctx), "-o", path])
    if os.path.exists(path):
        r["result"] = ctx.read(path)
    return r


def act_run_tests(ctx):
    return ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=1800)
