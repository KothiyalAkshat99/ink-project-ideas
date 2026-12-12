# Reference CLI adapter for gpreflight, hand-written 2026-12-12 against the idea file's "Test surface"
# (`gpreflight extents|lint|check|time|preview|dialects|batch`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The build is CMake (Release) into build/, the binary build/gpreflight.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "./build/gpreflight"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_extents(ctx, program, machine=None):
    return _both(ctx.run([EXE, "extents", program] + (["--machine", machine] if machine else []), timeout=600))


def act_lint(ctx, program, machine=None):
    return _both(ctx.run([EXE, "lint", program] + (["--machine", machine] if machine else [])))


def act_check(ctx, program, machine, setup, tools=None, rules=None, night_shift=False):
    a = [EXE, "check", program, "--machine", machine, "--setup", setup]
    a += (["--tools", tools] if tools else []) + (["--rules", rules] if rules else [])
    a += ["--night-shift"] if night_shift else []
    return _both(ctx.run(a, timeout=600))


def act_estimate_time(ctx, program, machine, setup=None, tools=None):
    a = [EXE, "time", program, "--machine", machine]
    a += (["--setup", setup] if setup else []) + (["--tools", tools] if tools else [])
    return _both(ctx.run(a, timeout=600))


def act_preview(ctx, program, machine, setup, tools, cell):
    out = os.path.join(ctx.out, "preview.pgm")
    r = _both(ctx.run([EXE, "preview", program, "--machine", machine, "--setup", setup, "--tools", tools,
                       "--cell", str(cell), "-o", out]))
    if os.path.exists(out):
        r["result"] += _both(ctx.run(["file", out]))["result"]
    return r


def act_list_dialects(ctx):
    return _both(ctx.run([EXE, "dialects"]))


def act_batch_check(ctx, folder, machines, tools, rules, output):
    out = os.path.join(ctx.out, os.path.basename(output))
    r = ctx.run([EXE, "batch", folder, "--machines", machines, "--tools", tools, "--rules", rules, "-o", out],
                timeout=600)
    text = ctx.read(out) if os.path.exists(out) else ""
    r["result"] = text + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600)
