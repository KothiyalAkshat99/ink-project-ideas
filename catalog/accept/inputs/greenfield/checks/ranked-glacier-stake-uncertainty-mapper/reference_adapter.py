# Reference CLI adapter for stakeflow, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = None
SF = ["python3", "-m", "stakeflow"]


def smoke(ctx):
    return ctx.run(SF + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _opt(flag, v):
    return [flag, v] if v else []


def act_import_visit(ctx, export, benchmarks):
    return _both(ctx.run(SF + ["import", export, "--benchmarks", benchmarks]))


def act_pair_visits(ctx, earlier, later, renames):
    return _both(ctx.run(SF + ["pair", earlier, later, "--renames", renames]))


def act_stake_motion(ctx, earlier, later, benchmarks, stake, renames=None, exclude_later=None, corrections=None):
    return _both(ctx.run(SF + ["displace", earlier, later, "--benchmarks", benchmarks, "--stake", stake] +
                         _opt("--renames", renames) + _opt("--exclude-later", exclude_later) +
                         _opt("--corrections", corrections)))


def act_benchmark_check(ctx, earlier, later, benchmarks):
    return _both(ctx.run(SF + ["bmcheck", earlier, later, "--benchmarks", benchmarks]))


def act_season_rates(ctx, first, second, third, benchmarks, renames, exclude_third):
    return _both(ctx.run(SF + ["rates", first, second, third, "--benchmarks", benchmarks, "--renames", renames,
                               "--exclude", "3:" + exclude_third]))


def act_glacier_mean(ctx, earlier, later, benchmarks, renames, exclude_later, covariance):
    return _both(ctx.run(SF + ["mean", earlier, later, "--benchmarks", benchmarks, "--renames", renames,
                               "--exclude-later", exclude_later, "--covariance", covariance]))


def act_export_map(ctx, earlier, later, benchmarks, renames, exclude_later, corrections, covariance):
    out = os.path.join(ctx.out, "map")
    r = ctx.run(SF + ["export", earlier, later, "--benchmarks", benchmarks, "--renames", renames, "--exclude-later",
                      exclude_later, "--corrections", corrections, "--covariance", covariance, "--out", out], timeout=300)
    if r["rc"] != 0:
        return _both(r)
    t = ctx.run(["sh", "-c", 'cat "$1"/*.geojson; for f in "$1"/*.png; do file "$f"; done', "x", out])
    t["result"] = t.get("out") or ""
    return t


def act_run_tests(ctx):
    return ctx.run(["python3", "-m", "pytest", "-q"], timeout=600)
