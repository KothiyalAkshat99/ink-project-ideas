# Reference CLI adapter for seamcheck (ranked-microscope-tile-seam-inspector), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI (build/seamcheck): info DIR | seams DIR [--csv OUT] [--changed] | gains DIR [--flat FF]
#   | view DIR [--seam A:B] --screenshot PNG | solve DIR --out TileConfiguration.txt | stitch DIR --blend B --out TIF
#   | project save DIR --out P | stitch --project P --out TIF | export DIR --out FOLDER
import glob
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = ["build/seamcheck"]
ENV = {"QT_QPA_PLATFORM": "offscreen"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _add(r, more):
    r["result"] += "\n" + ((more.get("out") or "") + (more.get("err") or ""))
    return r


def act_info(ctx, dir):
    return _both(ctx.run(EXE + ["info", dir], env=ENV))


def act_seams(ctx, dir, csv=False, changed_only=False):
    out = os.path.join(ctx.out, "seams.csv")
    r = _both(ctx.run(EXE + ["seams", dir] + (["--csv", out] if csv else []) + (["--changed"] if changed_only else []), env=ENV))
    if csv and os.path.exists(out):
        r["result"] += "\n" + ctx.read(out)
    return r


def act_gains(ctx, dir, flatfield=None):
    return _both(ctx.run(EXE + ["gains", dir] + (["--flat", flatfield] if flatfield else []), env=ENV))


def act_view_screenshot(ctx, dir, pngstat, seam=None):
    png = os.path.join(ctx.out, "view.png")
    r = _both(ctx.run(EXE + ["view", dir, "--screenshot", png] + (["--seam", seam] if seam else []), env=ENV, timeout=120))
    return _add(r, ctx.run(["python3", "-I", pngstat, png]))


def act_solve(ctx, dir, tcparse, ref):
    tc = os.path.join(ctx.out, "TileConfiguration.txt")
    r = _both(ctx.run(EXE + ["solve", dir, "--out", tc], env=ENV))
    return _add(r, ctx.run(["python3", "-I", tcparse, tc, ref]))


def act_stitch(ctx, dir, blend, tiffpx, points):
    tif = os.path.join(ctx.out, "stitched.tif")
    r = _both(ctx.run(EXE + ["stitch", dir, "--blend", blend, "--out", tif], env=ENV))
    _add(r, ctx.run(["python3", "-I", tiffpx, tif] + list(points)))
    return _add(r, ctx.run(["sh", "-c", "sha256sum \"$0\"/*.tif", dir]))


def act_project_roundtrip(ctx, dir, show=False):
    p, a, b = (os.path.join(ctx.out, n) for n in ("scan.seamproj", "direct.tif", "reopened.tif"))
    ctx.run(EXE + ["project", "save", dir, "--out", p], env=ENV)
    ctx.run(EXE + ["stitch", dir, "--out", a], env=ENV)
    ctx.run(EXE + ["stitch", "--project", p, "--out", b], env=ENV)
    r = ctx.run(["sh", "-c", "printf 'direct %s\\nreopened %s\\n' \"$(sha256sum < \"$0\" | cut -c1-64)\" \"$(sha256sum < \"$1\" | cut -c1-64)\"", a, b])
    r = _both(r)
    if show and os.path.exists(p):
        r["result"] += "\n" + ctx.read(p)
    return r


def act_export(ctx, dir, tcparse, ref):
    out = os.path.join(ctx.out, "export")
    r = _both(ctx.run(EXE + ["export", dir, "--out", out], env=ENV))
    tcs = sorted(glob.glob(os.path.join(out, "**", "TileConfiguration*.txt"), recursive=True))
    if tcs:
        _add(r, ctx.run(["python3", "-I", tcparse, tcs[0], ref]))
    for f in sorted(glob.glob(os.path.join(out, "**", "*"), recursive=True)):
        if os.path.isfile(f) and f.endswith((".csv", ".md", ".txt")):
            r["result"] += "\n" + ctx.read(f)
    r["result"] += "\n" + "\n".join(ctx.files())
    return r


def act_run_tests(ctx):
    r = ctx.run(["sh", "-c", BUILD + " && ctest --test-dir build --output-on-failure"], env=ENV, timeout=1800)
    return r
