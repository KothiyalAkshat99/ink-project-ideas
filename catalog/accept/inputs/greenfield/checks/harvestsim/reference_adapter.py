# Reference CLI adapter for harvestsim, hand-written 2026-12-12 against the idea file's "Test surface"
# (`harvestsim run|compare|watch|calibrate|plan|season|validate|weather|summary|practice`). No build exists yet: a
# worked example for the check_adapter LLM; every flag is a GUESS. Output files go to ctx.out.
import os

BUILD = "dotnet build -c Release --disable-build-servers -p:UseSharedCompilation=false"
EXE = ["dotnet", "src/Harvestsim.Cli/bin/Release/net8.0/harvestsim.dll"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_run_kpi(ctx, scenario, seed=None):
    return _out(ctx.run(EXE + ["run", scenario, "--kpi-csv"] + (["--seed", str(seed)] if seed is not None else [])))


def act_run_report(ctx, scenario):
    return _both(ctx.run(EXE + ["run", scenario]))


def act_run_trace(ctx, scenario, entity, seed):
    return _out(ctx.run(EXE + ["run", scenario, "--trace", "--entity", entity, "--seed", str(seed)]))


def act_check_invariants(ctx, scenario):
    return _both(ctx.run(EXE + ["run", scenario, "--check"]))


def act_compare(ctx, scenarios, reps, seed):
    return _out(ctx.run(EXE + ["compare"] + list(scenarios) + ["--reps", str(reps), "--seed", str(seed), "--csv"],
                        timeout=600))


def act_watch_frame(ctx, scenario, at_min):
    return _both(ctx.run(EXE + ["watch", scenario, "--at", str(at_min), "--once"]))


def act_try_watch(ctx, scenario):
    return _both(ctx.run(EXE + ["watch", scenario]))


def act_calibrate_machines(ctx, exports, crews):
    out = os.path.join(ctx.out, "machines.csv")
    r = ctx.run(EXE + ["calibrate", exports, "--crews", crews, "--machines-csv", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_calibrate_elevators(ctx, exports, crews):
    out = os.path.join(ctx.out, "elevators.csv")
    r = ctx.run(EXE + ["calibrate", exports, "--crews", crews, "--elevators-csv", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_calibrate_report(ctx, exports, crews):
    return _both(ctx.run(EXE + ["calibrate", exports, "--crews", crews]))


def act_plan_day(ctx, ops, date, progress, crews_state):
    return _out(ctx.run(EXE + ["plan", "--ops", ops, "--date", date, "--progress", progress,
                               "--crews-state", crews_state, "--csv"]))


def act_plan_day_twice_saved(ctx, ops, date, progress, crews_state):
    saved = os.path.join(ctx.out, "plan.json")
    r = ctx.run(EXE + ["plan", "--ops", ops, "--date", date, "--progress", progress, "--crews-state", crews_state,
                       "--save", saved])
    if r["rc"] != 0:
        return _both(r)
    return _out(ctx.run(EXE + ["plan", "show", saved, "--csv"]))


def act_season_finish(ctx, scenario, weather=None):
    return _out(ctx.run(EXE + ["season", scenario, "--finish-csv"] + (["--weather", weather] if weather else []),
                        timeout=300))


def act_season_reps(ctx, scenario, reps, seed, threads=None):
    return _out(ctx.run(EXE + ["season", scenario, "--reps", str(reps), "--seed", str(seed)]
                        + (["--threads", str(threads)] if threads else []), timeout=400))


def act_validate_log(ctx, scenario, log):
    return _both(ctx.run(EXE + ["validate", scenario, "--log", log]))


def act_weather_hours(ctx, weather, **kw):
    return _out(ctx.run(EXE + ["weather", weather, "--from", kw["from"], "--to", kw["to"], "--csv"]))


def act_weather_report(ctx, weather, **kw):
    return _both(ctx.run(EXE + ["weather", weather, "--from", kw["from"], "--to", kw["to"]]))


def act_summary(ctx, scenario):
    out = os.path.join(ctx.out, "summary.md")
    r = ctx.run(EXE + ["summary", scenario, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "")
    return r


def act_practice_moves(ctx, day, moves):
    return _both(ctx.run(EXE + ["practice", day, "--moves", moves]))


def act_practice_heuristic(ctx, day):
    mv = os.path.join(ctx.out, "heuristic.moves")
    e = ctx.run(EXE + ["practice", day, "--export-heuristic", mv])
    if e["rc"] != 0 or not os.path.exists(mv):
        return _both(e)
    r = ctx.run(EXE + ["practice", day, "--moves", mv])
    r["result"] = ctx.read(mv) + "\n" + (r.get("out") or "") + (r.get("err") or "")
    return r
