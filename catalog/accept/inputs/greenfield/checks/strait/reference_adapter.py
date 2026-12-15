# Reference CLI adapter for strait, hand-written 2026-12-14 against the idea file's "Test surface"
# (`strait run|daylight|compare|gen|reps`). No build exists yet: a worked example for the check_adapter LLM; every
# flag is a GUESS. The kill hook is the environment variable Elif asks for in s5 (STRAIT_KILL_AFTER_EVENTS).
import os, re

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
BIN = "build/strait"


def _cli(ctx, args, **kw):
    return ctx.run([BIN] + args, **kw)


def _file(ctx, r, path):
    if os.path.exists(path):
        r["result"] = ctx.read(path)
    return r


def _run(ctx, scenario, arrivals, closures, out, extra=(), **kw):
    args = ["run", "--scenario", scenario, "--arrivals", arrivals, "--ships", out]
    if closures:
        args += ["--closures", closures]
    return _cli(ctx, args + list(extra), **kw)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_run_ships(ctx, scenario, arrivals, closures):
    out = os.path.join(ctx.out, "ships.csv")
    return _file(ctx, _run(ctx, scenario, arrivals, closures, out, timeout=1800), out)


def act_run_summary(ctx, scenario, arrivals, closures):
    out = os.path.join(ctx.out, "ships.csv")
    return _run(ctx, scenario, arrivals, closures, out, ["--summary-csv"], timeout=3600)


def act_daylight_windows(ctx, dates):
    return _cli(ctx, ["daylight", "--csv"] + list(dates))


def act_year_end(ctx, scenario, arrivals):
    out = os.path.join(ctx.out, "ships.csv")
    return _run(ctx, scenario, arrivals, None, out, ["--year-end-csv"])


def act_compare(ctx, scenario_a, scenario_b, arrivals):
    out = os.path.join(ctx.out, "compare.md")
    return _file(ctx, _cli(ctx, ["compare", scenario_a, scenario_b, "--arrivals", arrivals, "-o", out], timeout=1800), out)


def act_generate_count(ctx, seed, **kw):
    out = os.path.join(ctx.out, "gen.csv")
    r = _cli(ctx, ["gen", "--seed", str(seed), "--from", kw["from"], "--to", kw["to"], "-o", out])
    if os.path.exists(out):
        r["result"] = str(max(0, len([l for l in ctx.read(out).splitlines() if l.strip()]) - 1))
    return r


def _gen_args(scenario, seed, frm, to, checkpoint_every, out, ck):
    a = ["run", "--scenario", scenario, "--generate", f"{frm}..{to}", "--seed", str(seed), "--ships", out]
    if checkpoint_every:
        a += ["--checkpoint-every", str(checkpoint_every), "--checkpoint-dir", ck]
    return a


def act_run_generated(ctx, scenario, seed, checkpoint_every, **kw):
    out, ck = os.path.join(ctx.out, "ships.csv"), os.path.join(ctx.out, "ck")
    return _file(ctx, _cli(ctx, _gen_args(scenario, seed, kw["from"], kw["to"], checkpoint_every, out, ck), timeout=1800), out)


def act_run_killed_resumed(ctx, scenario, seed, checkpoint_every, kill_after, **kw):
    out, ck = os.path.join(ctx.out, "ships.csv"), os.path.join(ctx.out, "ck")
    args = _gen_args(scenario, seed, kw["from"], kw["to"], checkpoint_every, out, ck)
    _cli(ctx, args, env={"STRAIT_KILL_AFTER_EVENTS": str(kill_after)}, timeout=1800)
    return _file(ctx, _cli(ctx, args + ["--resume"], timeout=1800), out)


def act_run_killed_resumed_file(ctx, scenario, arrivals, checkpoint_every, kill_after):
    out, ck = os.path.join(ctx.out, "ships.csv"), os.path.join(ctx.out, "ck")
    args = ["run", "--scenario", scenario, "--arrivals", arrivals, "--ships", out, "--checkpoint-every",
            str(checkpoint_every), "--checkpoint-dir", ck, "--summary-csv"]
    _cli(ctx, args, env={"STRAIT_KILL_AFTER_EVENTS": str(kill_after)}, timeout=1800)
    return _cli(ctx, args + ["--resume"], timeout=1800)


def act_replications(ctx, scenario, seed, reps, threads, **kw):
    out = os.path.join(ctx.out, "reps.csv")
    r = _cli(ctx, ["reps", "--scenario", scenario, "--generate", f"{kw['from']}..{kw['to']}", "--seed", str(seed),
                   "--reps", str(reps), "--threads", str(threads), "-o", out], timeout=3600)
    return _file(ctx, r, out)


def act_replications_distinct(ctx, **kw):
    r = act_replications(ctx, **kw)
    rows = [l.split(",") for l in r.get("result", "").splitlines()[1:] if l[:1].isdigit()]
    r["result"] = str(len({row[2] for row in rows if len(row) > 2}))   # column 3 = mean wait (GUESS)
    return r


def act_year_queue_ops(ctx, scenario, arrivals):
    out = os.path.join(ctx.out, "ships.csv")
    r = _run(ctx, scenario, arrivals, None, out, ["--stats"], timeout=3600)
    m = re.search(r"(?im)comparisons\D*([\d,]+)", r["out"] + r["err"])
    r["result"] = m.group(1).replace(",", "") if m else ""
    return r


def act_help_text(ctx):
    r = ctx.run([BIN, "run", "--help"])
    r["result"] = r["out"] + r["err"]
    return r


def act_run_tests(ctx):
    ctx.run(["sh", "-c", BUILD], timeout=1800)
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=1800)
