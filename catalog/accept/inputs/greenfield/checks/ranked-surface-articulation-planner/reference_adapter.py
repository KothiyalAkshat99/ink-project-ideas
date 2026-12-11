# Reference CLI adapter for flatpanel (ranked-surface-articulation-planner), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: flatpanel panels OBJ | check OBJ | flatten OBJ --panel P|all --out DIR [--seams CSV] [--fix-flips] |
#   seams OBJ [--ease] [--threshold MM] [--csv OUT] | strain OBJ --panel P --svg OUT | compare-old OBJ --panel P OLD.dxf |
#   layouts A.obj B.obj --rolls CSV --fabric "NAME COLOUR" | verify DXF --pattern PATTERN.json
import glob
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "build/flatpanel"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_list_panels(ctx, model):
    return _both(ctx.run([EXE, "panels", model]))


def act_check_model(ctx, model):
    return _both(ctx.run([EXE, "check", model]))


def act_flatten(ctx, model, panel, measurer, seam_table=None, fix_flips=False):
    out = os.path.join(ctx.out, "dxf")
    a = [EXE, "flatten", model, "--panel", panel, "--out", out]
    a += (["--seams", seam_table] if seam_table else []) + (["--fix-flips"] if fix_flips else [])
    r = _both(ctx.run(a, timeout=400))
    dxfs = sorted(glob.glob(os.path.join(out, "*.dxf")))
    if dxfs:
        r["result"] += _both(ctx.run(["python3", measurer] + dxfs))["result"]
    return r


def act_seam_report(ctx, model, ease=False, threshold_mm=None):
    a = [EXE, "seams", model, "--csv", os.path.join(ctx.out, "seams.csv")]
    a += (["--ease"] if ease else []) + (["--threshold", str(threshold_mm)] if threshold_mm is not None else [])
    return _both(ctx.run(a))


def act_strain_report(ctx, model, panel):
    return _both(ctx.run([EXE, "strain", model, "--panel", panel, "--svg", os.path.join(ctx.out, "strain.svg")]))


def act_compare_old(ctx, model, panel, old_dxf):
    return _both(ctx.run([EXE, "compare-old", model, "--panel", panel, old_dxf]))


def act_compare_layouts(ctx, model_a, model_b, rolls, fabric, seam_table=None):
    a = [EXE, "layouts", model_a, model_b, "--rolls", rolls, "--fabric", fabric]
    return _both(ctx.run(a + (["--seams", seam_table] if seam_table else [])))


def act_verify_roundtrip(ctx, model, panel, tamper=None):
    out = os.path.join(ctx.out, "dxf")
    ctx.run([EXE, "flatten", model, "--panel", panel, "--out", out, "--save-pattern"])
    dxf = os.path.join(out, panel + ".dxf")
    if tamper:
        edited = os.path.join(ctx.out, panel + "-edited.dxf")
        ctx.run(["python3", tamper, dxf, edited])
        dxf = edited
    return _both(ctx.run([EXE, "verify", dxf, "--pattern", os.path.join(out, panel + ".pattern.json")]))


def act_run_tests(ctx):
    ctx.run(["cmake", "--build", "build", "-j"], timeout=900)
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=900)


UNSUPPORTED = {}
