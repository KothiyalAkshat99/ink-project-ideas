# Reference CLI adapter for objmove, hand-written 2026-12-11 against the idea file's "Test surface"
# (`objmove moves|dims|earliest|check|plan|deadline|excel|route|tui|compare|where|gaps|export`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. The plan state lives in objmove's plan file
# (plan.json next to the tasks file by default; here --state in ctx.out). The Bubble Tea planner (s6) reads keys from
# stdin when stdin is not a terminal and `--dump` prints the view model as text instead of drawing it.
import os

BUILD = "go build -mod=vendor -o objmove ./cmd/objmove"
EXE = "./objmove"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}
INSTALL = "install"   # Elif's folder next to the project (the adapter may point at the copied inputs instead)


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _state(ctx):
    return os.path.join(ctx.out, "plan.json")


def act_list_moves(ctx, export):
    r = ctx.run([EXE, "moves", export, "--csv"], env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_dimension_report(ctx, export, object=None):
    return _both(ctx.run([EXE, "dims", export] + ([object] if object else []), env=ENV))


def act_earliest_starts(ctx, export, tasks):
    r = ctx.run([EXE, "earliest", export, "--tasks", tasks, "--csv"], env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_check_tasks(ctx, tasks):
    return _both(ctx.run([EXE, "check", "--tasks", tasks], env=ENV))


def _plan_args(export, tasks, crews, building=None, order=None, confirmed=None, arrival=None):
    a = ["plan", export, "--tasks", tasks, "--crews", crews]
    a += ["--building", building] if building else []
    a += ["--order", order] if order else []
    a += ["--confirmed", confirmed] if confirmed else []
    a += ["--arrival", "CR-07=" + arrival] if arrival else []
    return a


def act_make_plan(ctx, export, tasks, crews, building=None, order=None, confirmed=None, arrival=None):
    r = ctx.run([EXE] + _plan_args(export, tasks, crews, building, order, confirmed, arrival) +
                ["--state", _state(ctx), "--csv"], env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_deadline_report(ctx, export, tasks, crews):
    return _both(ctx.run([EXE, "deadline", export, "--tasks", tasks, "--crews", crews], env=ENV))


def act_excel_export(ctx, export, tasks, crews):
    out = os.path.join(ctx.out, "plan-excel.csv")
    r = ctx.run([EXE, "excel", export, "--tasks", tasks, "--crews", crews, "-o", out], env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_route_report(ctx, export, building, object=None):
    return _both(ctx.run([EXE, "route", export, "--building", building] + ([object] if object else []), env=ENV))


def _current_plan(ctx):
    # the s5 plan (routes) is the current plan for the planner; s10 uses the s8 replan instead
    base = [os.path.join(INSTALL, f) for f in ("cms-export.csv", "install-tasks.toml", "crews.toml", "building.toml")]
    return ctx.run([EXE] + _plan_args(base[0], base[1], base[2], base[3]) + ["--state", _state(ctx)], env=ENV)


def act_planner_move(ctx, task, day, crew):
    _current_plan(ctx)
    keys = f"/{task}\r" + "g" + day + "\r" + "c" + crew + "\r" + "w" + "q"
    r = ctx.run([EXE, "tui", "--state", _state(ctx)], env=ENV, input=keys)
    exp = ctx.run([EXE, "show", "--state", _state(ctx), "--csv"], env=ENV)
    r["result"] = exp.get("out") or ""
    return r


def act_planner_view(ctx, day):
    _current_plan(ctx)
    return _both(ctx.run([EXE, "tui", "--state", _state(ctx), "--day", day, "--dump"], env=ENV))


def act_compare_orders(ctx, export, tasks, crews, building):
    return _both(ctx.run([EXE, "compare", export, "--tasks", tasks, "--crews", crews, "--building", building,
                          "--orders", "big-first,by-gallery"], env=ENV))


def act_where_was(ctx, object, at, scans):
    return _both(ctx.run([EXE, "where", object, "--at", at, "--scans", scans], env=ENV))


def act_scan_gaps(ctx, scans):
    return _both(ctx.run([EXE, "gaps", "--scans", scans], env=ENV))


def act_export_schedule(ctx, signoffs):
    out = os.path.join(ctx.out, "schedule-for-registrar.csv")
    r = ctx.run([EXE, "export", "--state", _state(ctx), "--signoffs", signoffs, "-o", out], env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r
