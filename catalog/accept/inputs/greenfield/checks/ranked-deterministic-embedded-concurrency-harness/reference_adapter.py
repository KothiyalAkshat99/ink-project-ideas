# Reference CLI adapter for irqreplay, hand-written 2026-12-11 against the idea file's "Test surface"
# (`irqreplay events|run|races|powercut|compare|shrink|digest`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The harness is a CMake project; firmware variants are built from
# logger-fw/variants/*.list by the harness's own CMake.
import os
import shutil

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "./build/irqreplay"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _fw(firmware):
    return ["--firmware", firmware] if firmware else []


def act_list_events(ctx, scenario):
    return _both(ctx.run([EXE, "events", scenario]))


def act_run_scenario(ctx, scenario, firmware=None, priorities=None, cut_after=None):
    a = [EXE, "run", scenario] + _fw(firmware)
    if priorities:
        a += ["--priorities", priorities]
    if cut_after:
        a += ["--cut-after", str(cut_after)]
    return _both(ctx.run(a, timeout=300))


def act_find_races(ctx, scenario, firmware=None):
    return _both(ctx.run([EXE, "races", scenario] + _fw(firmware), timeout=300))


def act_powercut_sweep(ctx, scenario, firmware=None):
    return _both(ctx.run([EXE, "powercut", scenario, "--sweep"] + _fw(firmware), timeout=600))


def act_compare_priorities(ctx, scenario, old, new):
    return _both(ctx.run([EXE, "compare", scenario, "--old", old, "--new", new], timeout=300))


def act_shrink(ctx, scenario, firmware=None):
    out = os.path.join(ctx.out, "shrunk.json")
    r = ctx.run([EXE, "shrink", scenario, "-o", out] + _fw(firmware), timeout=900)
    if not os.path.exists(out):
        return _both(r)
    rerun = ctx.run([EXE, "run", out] + _fw(firmware), timeout=300)
    rerun["result"] = ctx.read(out) + rerun["out"] + rerun["err"]
    return rerun


def act_digest_set(ctx, dir, changed=None):
    if not changed:
        return _both(ctx.run([EXE, "digest", dir], timeout=600))
    base = os.path.join(ctx.out, "baseline.txt")
    ctx.run([EXE, "digest", dir, "-o", base], timeout=600)
    copy = os.path.join(ctx.out, "set")
    shutil.copytree(dir, copy)
    shutil.copy(changed, os.path.join(copy, os.path.basename(changed)))
    return _both(ctx.run([EXE, "digest", copy, "--check", base], timeout=600))


def act_run_tests(ctx):
    b = ctx.run(["sh", "-c", BUILD], timeout=900)
    if b["rc"] != 0:
        return _both(b)
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=900))
