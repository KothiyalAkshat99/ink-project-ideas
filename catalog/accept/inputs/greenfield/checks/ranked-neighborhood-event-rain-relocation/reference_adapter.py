# Reference CLI adapter for wetplan, hand-written 2026-12-11 against the idea file's "Test surface"
# (`wetplan timeline|check|fits|solve|cover|compare|lock|access|diff|sheet`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. State (locks, the confirmed plan) lives in a .wetplan/ folder next to
# the plan the product is pointed at, so actions that need it run in a private copy (ctx.out) of the plan folder.
import os

BUILD = "npm ci --offline --no-audit --no-fund && npx tsc -p ."
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _common(rooms=None, kit=None, carry=None, routes=None, room_nodes=None):
    a = []
    for flag, v in (("--rooms", rooms), ("--kit", kit), ("--carry", carry), ("--routes", routes),
                    ("--room-nodes", room_nodes)):
        if v:
            a += [flag, v]
    return a


def act_show_timeline(ctx, plan):
    return _both(ctx.run(EXE + ["timeline", plan]))


def act_check_plan(ctx, plan):
    return _both(ctx.run(EXE + ["check", plan]))


def act_room_fits(ctx, plan, rooms, activity):
    who = ["--all"] if activity == "ALL" else [activity]
    return _both(ctx.run(EXE + ["fits", plan, "--rooms", rooms] + who))


def _locks(ctx, plan, rooms, profile, locks):
    for lk in locks or []:
        act, room = lk.split("=")
        r = ctx.run(EXE + ["lock", plan, act, room, "--profile", profile, "--rooms", rooms])
        if r["rc"] != 0:
            return r
    return None


def act_rain_plan(ctx, plan, rooms, profile, kit=None, carry=None, routes=None, room_nodes=None, locks=None,
                  baseline=None):
    bad = _locks(ctx, plan, rooms, profile, locks)
    if bad:
        return _both(bad)
    a = EXE + ["solve", plan, "--profile", profile, "--format", "csv"] + _common(rooms, kit, carry, routes, room_nodes)
    if baseline:
        a += ["--baseline", baseline]
    r = ctx.run(a)
    r["result"] = r.get("out") or ""
    return r


def act_coverage(ctx, plan, rooms, rota, profile, team=None):
    a = EXE + ["cover", plan, "--rooms", rooms, "--rota", rota, "--profile", profile] + (["--team", team] if team else [])
    return _both(ctx.run(a))


def act_compare_profiles(ctx, plan, rooms):
    r = ctx.run(EXE + ["compare", plan, "--rooms", rooms, "--format", "csv"])
    r["result"] = r.get("out") or ""
    return r


def act_lock_activity(ctx, plan, rooms, activity, room, profile):
    return _both(ctx.run(EXE + ["lock", plan, activity, room, "--profile", profile, "--rooms", rooms]))


def act_step_free_report(ctx, routes, room_nodes, plan=None):
    a = EXE + ["access", "--routes", routes, "--room-nodes", room_nodes] + (["--plan", plan] if plan else [])
    return _both(ctx.run(a))


def act_changes_against(ctx, plan, rooms, baseline, profile, locks=None):
    bad = _locks(ctx, plan, rooms, profile, locks)
    if bad:
        return _both(bad)
    return _both(ctx.run(EXE + ["diff", plan, "--rooms", rooms, "--baseline", baseline, "--profile", profile]))


def act_run_sheet(ctx, plan, team, profile):
    out = os.path.join(ctx.out, f"sheet-{team}.md")
    who = ["--unresolved"] if team == "UNRESOLVED" else ["--team", team]
    r = ctx.run(EXE + ["sheet", plan, "--profile", profile, "-o", out] + who)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r
