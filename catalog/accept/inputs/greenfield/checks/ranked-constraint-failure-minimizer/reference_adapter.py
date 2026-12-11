# Reference CLI adapter for sketchmin (ranked-constraint-failure-minimizer), hand-written 2026-12-11 against the idea
# file's "Test surface" (`sketchmin info|solve|conflicts|minimize|repair|dof|verify|export`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. Build is CMake (Ninja when present).
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j 4"
EXE = "./build/sketchmin"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_sketch_info(ctx, file):
    return _both(ctx.run([EXE, "info", file]))


def act_solve_sketch(ctx, file):
    return _both(ctx.run([EXE, "solve", file]))


def act_diagnose(ctx, file, tolerance=None):
    a = [EXE, "conflicts", file] + (["--tol", str(tolerance)] if tolerance else [])
    return _both(ctx.run(a))


def act_minimize(ctx, file):
    return _both(ctx.run([EXE, "minimize", file], timeout=120))


def act_suggest_repair(ctx, file, pinned=None):
    a = [EXE, "repair", file] + (["--pinned", pinned] if pinned else [])
    return _both(ctx.run(a, timeout=120))


def act_free_dof(ctx, file):
    return _both(ctx.run([EXE, "dof", file]))


def act_verify_repair(ctx, file, remove):
    a = [EXE, "verify", file]
    for name in remove:
        a += ["--remove", name]
    return _both(ctx.run(a, timeout=120))


def act_export_reproducer(ctx, file):
    out = os.path.join(ctx.out, "witness.FCStd")
    r = _both(ctx.run([EXE, "export", file, "-o", out], timeout=120))
    if os.path.exists(out):
        r["result"] += _both(ctx.run([EXE, "info", out]))["result"]
        r["result"] += _both(ctx.run([EXE, "conflicts", out]))["result"]
    return r


def act_run_tests(ctx):
    r = ctx.run(["sh", "-c", BUILD + " && ctest --test-dir build --output-on-failure"], timeout=600)
    return _both(r)
