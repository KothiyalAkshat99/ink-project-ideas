# Reference CLI adapter for doorflow, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = "go build -mod=vendor -o doorflow ."
DF = "./doorflow"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([DF, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _sv(survey):
    return ["--survey", survey] if survey else []


def act_check_layout(ctx, layout):
    return _both(ctx.run([DF, "check", layout], env=ENV))


def act_run_flow(ctx, layout, input, survey=None):
    return _both(ctx.run([DF, "run", layout, input] + _sv(survey), env=ENV, timeout=300))


def act_room_minutes(ctx, layout, input, room):
    out = os.path.join(ctx.out, "rooms.csv")
    r = ctx.run([DF, "run", layout, input, "--csv", out], env=ENV)
    if r["rc"] != 0:
        return _both(r)
    g = ctx.run(["sh", "-c", 'head -n 1 "$1"; grep -i -- "$2" "$1"', "x", out, room])
    g["result"] = g.get("out") or ""
    return g


def act_person_route(ctx, layout, input, survey, visitor):
    return _both(ctx.run([DF, "run", layout, input, "--survey", survey, "--visitor", str(visitor)], env=ENV))


def act_closing_time(ctx, layout, occupancy, survey=None):
    return _both(ctx.run([DF, "closing", layout, occupancy] + _sv(survey), env=ENV))


def act_dxf_areas(ctx, dxf):
    return _both(ctx.run([DF, "areas", dxf], env=ENV))


def act_fit_flow(ctx, lanes):
    return _both(ctx.run([DF, "fit", lanes], env=ENV))


def act_compare_schedules(ctx, layout, a, b, survey):
    return _both(ctx.run([DF, "compare", layout, a, b, "--survey", survey], env=ENV, timeout=300))


def act_saved_run(ctx, layout, input, survey, change_layout=False):
    lay = os.path.join(ctx.out, "gallery.yaml")
    ctx.run(["cp", layout, lay])
    run = os.path.join(ctx.out, "run.dfr")
    ctx.run([DF, "save", lay, input, "--survey", survey, "-o", run], env=ENV)
    if change_layout:
        ctx.run(["sh", "-c", 'echo "# edited after saving" >> "$1"', "x", lay])
    return _both(ctx.run([DF, "load", run], env=ENV))


def act_write_brief(ctx, approved, rejected, survey, occupancy):
    out = os.path.join(ctx.out, "brief")
    r = ctx.run([DF, "brief", "--approved", approved["layout"], approved["schedule"], "--rejected", rejected["layout"],
                 rejected["schedule"], "--survey", survey, "--closing", occupancy, "-o", out], env=ENV, timeout=300)
    if r["rc"] != 0:
        return _both(r)
    t = ctx.run(["sh", "-c", 'cat "$1"/*.md; for f in "$1"/*.svg; do file "$f"; done', "x", out])
    t["result"] = t.get("out") or ""
    return t


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
