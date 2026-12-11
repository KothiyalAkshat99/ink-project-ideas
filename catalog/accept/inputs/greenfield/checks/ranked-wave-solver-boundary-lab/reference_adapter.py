# Reference CLI adapter for wavelab, hand-written 2026-12-11 against the idea file's "Test surface"
# (`wavelab run FILE --out DIR [--force]`, `wavelab compare A B ...`, `wavelab converge FILE`, `wavelab pack FILES --out DIR`).
# No build exists yet: a worked example for the check_adapter LLM; every flag and output file name is a GUESS.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build"
EXE = "./build/wavelab"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _run(ctx, scenario, options=None, tag="run"):
    out = os.path.join(ctx.out, tag)
    a = [EXE, "run", scenario, "--out", out]
    for o in options or []:
        a.append("--" + str(o))
    return ctx.run(a, timeout=600), out


def act_run_scenario(ctx, scenario, options=None):
    r, out = _run(ctx, scenario, options)
    _both(r)
    names = sorted(os.listdir(out)) if os.path.isdir(out) else []
    r["result"] += "files:\n" + "".join(n + "\n" for n in names)
    return r


def _pick(out, prefix, key):
    if not os.path.isdir(out):
        return None
    for n in sorted(os.listdir(out)):
        if n.startswith(prefix) and key in n and n.endswith(".csv"):
            return os.path.join(out, n)
    return None


def act_snapshot(ctx, scenario, time):
    r, out = _run(ctx, scenario, tag="snap")
    p = _pick(out, "u_t", "%.4f" % float(time))
    if p:
        r["result"] = ctx.read(p)
        return r
    return _both(r)


def act_sensor_trace(ctx, scenario, x):
    r, out = _run(ctx, scenario, tag="trace")
    key = "_".join("%.4f" % float(v) for v in str(x).split())
    p = _pick(out, "sensor_x", key)
    if p:
        r["result"] = ctx.read(p)
        return r
    return _both(r)


def act_spacetime_png(ctx, scenario):
    r, out = _run(ctx, scenario, tag="png")
    png = os.path.join(out, "spacetime.png")
    if os.path.exists(png):
        return _both(ctx.run(["file", png]))
    return _both(r)


def act_compare_runs(ctx, scenarios):
    return _both(ctx.run([EXE, "compare"] + list(scenarios), timeout=600))


def act_converge(ctx, scenario):
    return _both(ctx.run([EXE, "converge", scenario], timeout=600))


def act_teaching_pack(ctx, scenarios):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack"] + list(scenarios) + ["--out", out], timeout=600)
    _both(r)
    names = sorted(os.listdir(out)) if os.path.isdir(out) else []
    r["result"] += "files:\n" + "".join(n + "\n" for n in names)
    for n in names:
        if n.endswith((".csv", ".tex", ".md", ".txt")):
            r["result"] += "== " + n + "\n" + ctx.read(os.path.join(out, n))
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600))
