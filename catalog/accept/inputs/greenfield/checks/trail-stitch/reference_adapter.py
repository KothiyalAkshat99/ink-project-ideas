# Reference CLI adapter for trail-stitch, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED CLI: no build of
# this product exists yet. Per session the check_adapter LLM writes the real adapter from the product's README/help;
# this file shows the intended mapping. Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED).
#
# Assumed CLI (python3 -m trailstitch, stdlib):
#   join FILE... [--prefer NAME] [--gap-min N] [--join-at WHEN] [--shift "NAME +MIN"]   -> timeline CSV + summary
#   at FILE... --time T                       inspect one instant
#   gaps FILE... [--gap-min N]                gap listing + distances
#   edit FILE... --do "EDIT" [--do ...] --show summary|timeline|log|waypoints
#   export FILE... -o OUT.gpx [--prefer NAME] [--do ...]   (writes OUT.gpx and OUT.note.md)
#   read FILE                                 fixes CSV + unknown-field warnings
#   visits FILE... --place NAME
#   view FILE... --view whole|junction|day [--place P] -o OUT.svg   (writes OUT.svg, OUT.json, OUT.png from s9)
#   days FOLDER [--tz +02:00] [--gap-min N]
#   archive FILE... -o DIR [--do ...]
import os

BUILD = "python3 -m compileall -q src"
TS = ["python3", "-m", "trailstitch"]


def smoke(ctx):
    return ctx.run(TS + ["--help"], env={"PYTHONPATH": "src"})


def _run(ctx, args):
    return ctx.run(TS + args, env={"PYTHONPATH": "src"})


def _opt(flag, v):
    return [flag, str(v)] if v not in (None, "") else []


def _dos(edits):
    out = []
    for e in edits or []:
        out += ["--do", e]
    return out


def act_join_walk(ctx, files, prefer="", gap_minutes="", join_at="", shift=""):
    return _run(ctx, ["join"] + list(files) + _opt("--prefer", prefer) + _opt("--gap-min", gap_minutes)
                + _opt("--join-at", join_at) + _opt("--shift", shift))


def act_inspect_instant(ctx, files, time):
    return _run(ctx, ["at"] + list(files) + ["--time", time])


def act_gap_report(ctx, files, gap_minutes=""):
    fl = []
    for f in files:
        fl += sorted(os.path.join(f, n) for n in os.listdir(f)) if os.path.isdir(f) else [f]
    return _run(ctx, ["gaps"] + fl + _opt("--gap-min", gap_minutes))


def act_edit_walk(ctx, files, edits, show="summary"):
    return _run(ctx, ["edit"] + list(files) + _dos(edits) + ["--show", show])


def act_export_gpx(ctx, files, prefer="", edits=None, part="gpx"):
    out = os.path.join(ctx.out, "walk.gpx")
    r = _run(ctx, ["export"] + list(files) + ["-o", out] + _opt("--prefer", prefer) + _dos(edits))
    p = out if part == "gpx" else os.path.join(ctx.out, "walk.note.md")
    if os.path.exists(p):
        r["result"] = ctx.read(p)
    return r


def act_read_any(ctx, file):
    r = _run(ctx, ["read", file])
    r["result"] = r["out"] + r["err"]
    return r


def act_list_visits(ctx, files, place):
    return _run(ctx, ["visits"] + list(files) + ["--place", place])


def act_render_view(ctx, files, view="whole", place="", part="svg"):
    out = os.path.join(ctx.out, "view.svg")
    fl = []
    for f in files:
        fl += sorted(os.path.join(f, n) for n in os.listdir(f)) if os.path.isdir(f) else [f]
    r = _run(ctx, ["view"] + fl + ["--view", view] + _opt("--place", place) + ["-o", out])
    if part == "png":
        png = os.path.join(ctx.out, "view.png")
        if os.path.exists(png):
            r["result"] = ctx.run(["file", png])["out"]
        return r
    p = out if part == "svg" else os.path.join(ctx.out, "view.json")
    if os.path.exists(p):
        r["result"] = ctx.read(p)
    return r


def act_day_summary(ctx, folder, tz="", gap_minutes=""):
    return _run(ctx, ["days", folder] + _opt("--tz", tz) + _opt("--gap-min", gap_minutes))


def act_make_archive(ctx, files, edits=None, part="gpx"):
    d = os.path.join(ctx.out, "archive")
    r = _run(ctx, ["archive"] + list(files) + ["-o", d] + _dos(edits))
    if not os.path.isdir(d):
        return r
    if part == "listing":
        r["result"] = "\n".join(sorted(os.listdir(d)))
        return r
    pick = {"gpx": ".gpx", "manifest": "manifest", "log": "log", "svg": ".svg"}[part]
    names = [n for n in sorted(os.listdir(d)) if pick in n.lower()]
    if names:
        r["result"] = ctx.read(os.path.join(d, names[0]))
    return r


UNSUPPORTED = {}
