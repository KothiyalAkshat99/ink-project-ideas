# Reference CLI adapter for aislesim, hand-written 2026-12-11 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every flag below is a GUESS. Adapter format: gf/checks/adapter.py
# (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
#
# Planned CLI (argparse, console script `aislesim`):
#   aislesim plan PLAN.dxf | route PLAN --points TOML --via a,b,c [--mover shopper|cage] [--cages CSV]
#   | blocked PLAN --cages CSV | render PLAN [--cages CSV] -o OUT.png
#   | queue --arrivals CSV --tills TOML [--events CSV] [--rates TOML]
#   | compare --plan-a --plan-b --departments-a --departments-b --points --baskets --arrivals --tills-a --tills-b
#   | clearance PLAN --routes TOML --points TOML --rules MD --route NAME
#   | scenario save NAME --plan --tills --arrivals [--events] | scenario run NAME
#   | calibrate --pos CSV --counts CSV --arrivals CSV --tills TOML --events CSV [-o rates.toml]
#   | pack --out DIR (+ the compare inputs, --routes, --rules)
import os
import shutil

BUILD = ("python3 -m venv .venv && .venv/bin/pip install --no-index --find-links vendor/wheels -r requirements.txt "
         "&& .venv/bin/pip install --no-index --no-deps -e .")
EXE = ".venv/bin/aislesim"
ENV = {"MPLBACKEND": "Agg"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_plan_summary(ctx, plan):
    return _both(ctx.run([EXE, "plan", plan], env=ENV))


def act_walk_route(ctx, plan, waypoints, via, mover=None, cages=None):
    a = [EXE, "route", plan, "--points", waypoints, "--via", ",".join(via)]
    a += (["--mover", mover] if mover else []) + (["--cages", cages] if cages else [])
    return _both(ctx.run(a, env=ENV))


def act_blocked_sections(ctx, plan, cages):
    return _both(ctx.run([EXE, "blocked", plan, "--cages", cages], env=ENV))


def act_render_plan(ctx, plan, cages=None):
    out = os.path.join(ctx.out, "plan.png")
    r = _both(ctx.run([EXE, "render", plan, "-o", out] + (["--cages", cages] if cages else []), env=ENV))
    if os.path.exists(out):
        r["result"] += _both(ctx.run(["file", out]))["result"]
    return r


def act_simulate_queues(ctx, arrivals, tills, events=None, rates=None, pos=None, counts=None):
    a = [EXE, "queue", "--arrivals", arrivals, "--tills", tills] + (["--events", events] if events else [])
    if rates:
        rf = os.path.join(ctx.out, "rates.toml")
        cal = [EXE, "calibrate", "--pos", pos, "--counts", counts, "--arrivals", arrivals, "--tills", tills, "-o", rf]
        ctx.run(cal + (["--events", events] if events else []), env=ENV)
        a += ["--rates", rf]
    return _both(ctx.run(a, env=ENV, timeout=300))


def act_compare_layouts(ctx, plan_a, plan_b, departments_a, departments_b, waypoints, baskets, arrivals, tills_a,
                        tills_b):
    return _both(ctx.run([EXE, "compare", "--plan-a", plan_a, "--plan-b", plan_b, "--departments-a", departments_a,
                          "--departments-b", departments_b, "--points", waypoints, "--baskets", baskets,
                          "--arrivals", arrivals, "--tills-a", tills_a, "--tills-b", tills_b], env=ENV, timeout=600))


def act_check_clearance(ctx, plan, routes, waypoints, rules, route):
    return _both(ctx.run([EXE, "clearance", plan, "--routes", routes, "--points", waypoints, "--rules", rules,
                          "--route", route], env=ENV))


def act_scenario_rerun(ctx, plan, tills, arrivals, events=None, replace_plan_with=None):
    work = os.path.join(ctx.out, "scenario_plan.dxf")
    shutil.copyfile(plan, work)
    save = [EXE, "scenario", "save", "approved", "--plan", work, "--tills", tills, "--arrivals", arrivals]
    ctx.run(save + (["--events", events] if events else []), env=ENV)
    if replace_plan_with:
        shutil.copyfile(replace_plan_with, work)
    return _both(ctx.run([EXE, "scenario", "run", "approved"], env=ENV, timeout=300))


def act_calibrate(ctx, pos, counts, arrivals, tills, events):
    return _both(ctx.run([EXE, "calibrate", "--pos", pos, "--counts", counts, "--arrivals", arrivals,
                          "--tills", tills, "--events", events], env=ENV, timeout=300))


def act_decision_pack(ctx, plan_a, plan_b, departments_a, departments_b, waypoints, baskets, arrivals, tills_a,
                      tills_b, routes, rules):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack", "--out", out, "--plan-a", plan_a, "--plan-b", plan_b, "--departments-a",
                 departments_a, "--departments-b", departments_b, "--points", waypoints, "--baskets", baskets,
                 "--arrivals", arrivals, "--tills-a", tills_a, "--tills-b", tills_b, "--routes", routes,
                 "--rules", rules], env=ENV, timeout=600)
    look = ctx.run(["sh", "-c", 'cat "$1"/*.csv; file "$1"/*.png', "sh", out])
    r["result"] = look["out"]
    return r


def act_run_tests(ctx):
    return _both(ctx.run([".venv/bin/pytest", "-q", "-p", "no:cacheprovider"], timeout=600))
