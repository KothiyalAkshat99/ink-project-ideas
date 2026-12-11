# Reference CLI adapter for hydroperiod, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = None
HP = ["python3", "-m", "hydroperiod"]


def smoke(ctx):
    return ctx.run(HP + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _opt(flag, v):
    return [flag, str(v)] if v else []


def act_wse_at(ctx, loggers, survey, well, when):
    return _both(ctx.run(HP + ["levels", loggers, "--survey", survey, "--well", well, "--at", when]))


def act_check_loggers(ctx, loggers, survey):
    return _both(ctx.run(HP + ["check", loggers, "--survey", survey]))


def act_hydroperiod(ctx, loggers, survey, well, threshold, manual=None, **kw):
    return _both(ctx.run(HP + ["intervals", loggers, "--survey", survey, "--well", well, "--threshold", str(threshold)] +
                         _opt("--from", kw.get("from")) + _opt("--to", kw.get("to")) + _opt("--manual", manual)))


def act_threshold_range(ctx, loggers, survey, thresholds, well):
    return _both(ctx.run(HP + ["range", loggers, "--survey", survey, "--thresholds", thresholds, "--well", well]))


def act_basin(ctx, loggers, survey, wells):
    spec = ",".join("%s=%s" % (k, v) for k, v in sorted(wells.items()))
    return _both(ctx.run(HP + ["basin", loggers, "--survey", survey, "--cells", spec]))


def act_seasons(ctx, loggers_root, survey, seasons, thresholds, manual):
    spec = ",".join("%s=%s" % (k, v) for k, v in sorted(thresholds.items()))
    return _both(ctx.run(HP + ["seasons", loggers_root, "--survey", survey, "--seasons", seasons, "--cells", spec,
                               "--manual", manual], timeout=300))


def act_scenario(ctx, loggers, survey, name, well, threshold, rule, rerun=False):
    r = ctx.run(HP + ["scenario", "save", name, loggers, "--survey", survey, "--well", well, "--threshold",
                      str(threshold), "--gaps", rule])
    if r["rc"] != 0:
        return _both(r)
    return _both(ctx.run(HP + ["scenario", "run", name]))


def act_daily_totals(ctx, archive, rows):
    out = os.path.join(ctx.out, "daily.csv")
    r = ctx.run(HP + ["daily", archive, "-o", out], timeout=600)
    pat = "\n".join(rows)
    g = ctx.run(["sh", "-c", 'head -n 1 "$1"; grep -F -f "$2" "$1"', "x", out, "-"], stdin=pat) if r["rc"] == 0 else {"out": ""}
    r["result"] = (g.get("out") or "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_snapshot(ctx, loggers, survey, well, threshold, manual):
    out = os.path.join(ctx.out, "snap")
    r = ctx.run(HP + ["snapshot", loggers, "--survey", survey, "--well", well, "--threshold", str(threshold),
                      "--manual", manual, "--out", out], timeout=300)
    if r["rc"] != 0:
        return _both(r)
    t = ctx.run(["sh", "-c", 'ls -R "$1"; for f in $(find "$1" -name "*.png"); do file "$f"; done', "x", out])
    g = ctx.run(HP + ["regenerate", out])
    r["result"] = (t.get("out") or "") + (g.get("out") or "") + (g.get("err") or "")
    return r


def act_run_tests(ctx):
    return ctx.run(["python3", "-m", "pytest", "-q"], timeout=600)
