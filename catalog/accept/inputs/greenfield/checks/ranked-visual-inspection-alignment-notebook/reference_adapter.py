# Reference CLI adapter for spanwise, hand-written 2026-12-11 against the idea file's "Test surface"
# (`spanwise register|align|warp|snapshot|detect|area|merge|exposure|reproject|export`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import os
import struct

BUILD = "dotnet build -c Release --nologo -v q"
EXE = ["dotnet", "run", "--no-build", "-c", "Release", "--project", "src/Spanwise.Cli", "--"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _png(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return "missing"
        w, h = struct.unpack(">II", head[16:24])
        return f"png {w}x{h}\n"
    except OSError:
        return "missing"


def act_register(ctx, visits, elements):
    return _out(ctx.run(EXE + ["register", "--elements", elements, "--csv"] + list(visits)))


def act_align_corners(ctx, old, new, points):
    return _out(ctx.run(EXE + ["align", old, new, "--points", points, "--corners", "--csv"]))


def act_align_residuals(ctx, old, new, points):
    return _out(ctx.run(EXE + ["align", old, new, "--points", points, "--residuals", "--csv"]))


def act_warp(ctx, old, new, points):
    out = os.path.join(ctx.out, "warped.png")
    r = ctx.run(EXE + ["warp", old, new, "--points", points, "-o", out])
    r["result"] = _png(out)
    return r


def act_align_check(ctx, old, new, points):
    r = ctx.run(EXE + ["align", old, new, "--points", points, "-o", os.path.join(ctx.out, "pair.spw")])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_gui_snapshot(ctx, old, new, points, blend):
    out = os.path.join(ctx.out, "window.png")
    r = ctx.run(EXE + ["snapshot", old, new, "--points", points, "--blend", str(blend), "-o", out])
    r["result"] = _png(out)
    return r


def act_detect(ctx, photo, layout):
    return _out(ctx.run(EXE + ["detect", photo, "--layout", layout, "--csv"]))


def act_region_areas(ctx, regions, photo, layout):
    return _out(ctx.run(EXE + ["area", regions, "--photo", photo, "--layout", layout, "--csv"]))


def act_merge_journals(ctx, journals):
    return _out(ctx.run(EXE + ["merge", "--csv"] + list(journals)))


def act_merge_conflicts(ctx, journals):
    return _out(ctx.run(EXE + ["merge", "--conflicts", "--csv"] + list(journals)))


def act_exposure(ctx, old, new, points, regions):
    return _out(ctx.run(EXE + ["exposure", old, new, "--points", points, "--regions", regions, "--csv"]))


def act_regions_on_photo(ctx, regions, photo_drawn, layout, photo):
    return _out(ctx.run(EXE + ["reproject", regions, "--drawn-on", photo_drawn, "--layout", layout, "--onto", photo,
                               "--csv"]))


def _export(ctx, element, old, new, points, regions, layout, journals, fields):
    out = os.path.join(ctx.out, "package")
    r = ctx.run(EXE + ["export", element, "--old", old, "--new", new, "--points", points, "--regions", regions,
                       "--layout", layout, "--fields", fields, "-o", out] + [a for j in journals for a in ("--journal", j)])
    return r, out


def act_export_element(ctx, element, old, new, points, regions, layout, journals, fields):
    r, out = _export(ctx, element, old, new, points, regions, layout, journals, fields)
    p = os.path.join(out, f"{element}_regions.csv")
    r["result"] = ctx.read(p) if os.path.exists(p) else ""
    return r


def act_export_files(ctx, element, old, new, points, regions, layout, journals, fields):
    r, out = _export(ctx, element, old, new, points, regions, layout, journals, fields)
    names = []
    for root, _, files in os.walk(out):
        names += [os.path.relpath(os.path.join(root, f), out) for f in files]
    r["result"] = "\n".join(sorted(names)) + "\n"
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--nologo", "-v", "q"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
