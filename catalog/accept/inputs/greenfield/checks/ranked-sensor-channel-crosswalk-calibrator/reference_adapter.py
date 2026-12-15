# Reference CLI adapter for chanmap, hand-written 2026-12-11 against the idea file's "Test surface"
# (`chanmap info|stats|map|cal|check`). No build exists yet: a worked example for the check_adapter LLM; every flag
# is a GUESS. The product is a C17 CMake project; the binary is build/chanmap.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "./build/chanmap"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _written(ctx, r):
    text = (r.get("out") or "") + (r.get("err") or "") + "\n--- files written ---\n"
    for name in ctx.files():
        path = os.path.join(ctx.out, name)
        if os.path.isfile(path):
            text += "== " + name + "\n" + ctx.read(path) + "\n"
    r["result"] = text
    return r


def act_capture_info(ctx, capture):
    return _both(ctx.run([EXE, "info", capture]))


def act_window_stats(ctx, capture, stim):
    return _both(ctx.run([EXE, "stats", capture, stim]))


def act_map_channels(ctx, capture, stim, expected=None, valves=None, fixture=None):
    a = [EXE, "map", capture, stim, "-o", os.path.join(ctx.out, "mapping.ini")]
    if expected:
        a += ["--wiring", expected]
    if valves:
        a += ["--valves", valves]
    if fixture:
        a += ["--fixtures", os.path.dirname(fixture)]
    return _written(ctx, ctx.run(a))


def act_calibrate(ctx, capture, points, old_ini):
    return _written(ctx, ctx.run([EXE, "cal", capture, points, "--from", old_ini, "-o",
                                  os.path.join(ctx.out, "cal_new.ini")]))


def act_check_capture(ctx, cal_ini, capture, stim):
    return _both(ctx.run([EXE, "check", cal_ini, capture, stim]))


def act_run_tests(ctx):
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600)
