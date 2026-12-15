# Reference CLI adapter for passplan, hand-written 2026-12-14 against the idea file's "Test surface"
# (`passplan passes|verify|plan new|plan export|plan show|edit|merge`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Plans are written into ctx.out.
import os
import shutil

BUILD = "cargo build --offline --release"
BIN = "target/release/passplan"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _tles(tles):
    out = []
    for t in tles:
        out += ["--tle", t]
    return out


def _new(ctx, name, tles, station, mask, frm, days):
    path = os.path.join(ctx.out, name)
    args = [BIN, "plan", "new", "-o", path, "--station", station, "--from", frm, "--days", str(days),
            "--satellites", "config/satellites.csv", "--calendar", "config/campus_calendar_2025-2026.txt",
            "--operators", "config/operators.txt"] + _tles(tles)
    if mask:
        args += ["--mask", mask]
    ctx.run(args)
    return path


def _export(ctx, plan):
    return _both(ctx.run([BIN, "plan", "export", plan, "--csv"]))


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_passes(ctx, tles, station, mask, days, **kw):
    args = [BIN, "passes", "--station", station, "--from", kw["from"], "--days", str(days)] + _tles(tles)
    if mask:
        args += ["--mask", mask]
    return _both(ctx.run(args))


def act_passes_summary(ctx, tles, stations, masks, days, **kw):
    args = [BIN, "passes", "--summary", "--stats", "--min-el", "10", "--from", kw["from"], "--days", str(days)]
    for s, m in zip(stations, masks):
        args += ["--station", s, "--mask", m]
    return _both(ctx.run(args + _tles(tles), timeout=1800))


def act_verify(ctx, tle_file, sat, tsince):
    return _both(ctx.run([BIN, "verify", tle_file, "--sat", sat, "--tsince", str(tsince), "--stats"]))


def act_plan_export(ctx, tles, station, mask, days, **kw):
    return _export(ctx, _new(ctx, "plan.json", tles, station, mask, kw["from"], days))


def act_doppler(ctx, tles, station, aos):
    return _both(ctx.run([BIN, "doppler", "--station", station, "--aos", aos] + _tles(tles)))


def act_help(ctx):
    return _both(ctx.run([BIN, "--help"]))


def act_plan_show(ctx, tles, station, mask, days, **kw):
    return _both(ctx.run([BIN, "plan", "show", _new(ctx, "plan.json", tles, station, mask, kw["from"], days)]))


def act_edit_script(ctx, tles, station, mask, days, script, **kw):
    plan = _new(ctx, "plan.json", tles, station, mask, kw["from"], days)
    ctx.run([BIN, "edit", plan, "--script", script])
    return _export(ctx, plan)


def act_edit_dump(ctx, tles, station, mask, days, script, **kw):
    plan = _new(ctx, "plan.json", tles, station, mask, kw["from"], days)
    dump = os.path.join(ctx.out, "screen.txt")
    r = ctx.run([BIN, "edit", plan, "--script", script, "--dump", dump])
    if not os.path.exists(dump):
        return _both(r)
    r["result"] = ctx.read(dump)
    return r


def _merge(ctx, tles, station, mask, days, frm, base_script, script_a, script_b, a_first):
    base = _new(ctx, "base.json", tles, station, mask, frm, days)
    ctx.run([BIN, "edit", base, "--script", base_script])
    a, b = os.path.join(ctx.out, "a.json"), os.path.join(ctx.out, "b.json")
    shutil.copyfile(base, a)
    shutil.copyfile(base, b)
    ctx.run([BIN, "edit", a, "--script", script_a])
    ctx.run([BIN, "edit", b, "--script", script_b])
    ours, theirs = (a, b) if str(a_first).lower() == "true" else (b, a)
    merged = os.path.join(ctx.out, "merged.json")
    return merged, ctx.run([BIN, "merge", base, ours, theirs, "-o", merged])


def act_merge_export(ctx, tles, station, mask, days, base_script, script_a, script_b, a_first, **kw):
    merged, _ = _merge(ctx, tles, station, mask, days, kw["from"], base_script, script_a, script_b, a_first)
    return _export(ctx, merged)


def act_merge_conflicts(ctx, tles, station, mask, days, base_script, script_a, script_b, a_first, **kw):
    _, r = _merge(ctx, tles, station, mask, days, kw["from"], base_script, script_a, script_b, a_first)
    return _both(r)


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
