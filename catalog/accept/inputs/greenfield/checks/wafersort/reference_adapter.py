# Reference CLI adapter for wafersort, hand-written 2026-12-12 against the idea file's "Test surface"
# (`wafersort summary|stats|die|atdf|map|retest|history|patterns|excursions`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --release --offline"
BIN = "target/release/wafersort"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _hist(ctx, d, **kw):
    db = os.path.join(ctx.out, "history.db")
    ctx.run([BIN, "--db", db, "history", "ingest", d], timeout=900)
    return db


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_summary(ctx, files):
    return _both(ctx.run([BIN, "summary"] + list(files)))


def act_test_stats(ctx, file):
    return _both(ctx.run([BIN, "stats", file]))


def act_die_results(ctx, file, x, y):
    return _both(ctx.run([BIN, "die", file, "--x", str(x), "--y", str(y)]))


def act_atdf(ctx, file):
    return _both(ctx.run([BIN, "atdf", file]))


def act_wafer_map(ctx, files, wafer):
    return _both(ctx.run([BIN, "map", "--wafer", wafer, "--format", "csv"] + list(files)))


def act_retest_yield(ctx, files, wafer, policy):
    args = [BIN, "retest", "--wafer", wafer] + (["--policy", policy] if policy else []) + list(files)
    return _both(ctx.run(args))


def act_history_lots(ctx, dir):
    db = _hist(ctx, dir)
    return _both(ctx.run([BIN, "--db", db, "lot", "list"]))


def act_history_trend(ctx, dir, test, map):
    db = _hist(ctx, dir)
    args = [BIN, "--db", db, "trend", test] + (["--map", map] if map else [])
    return _both(ctx.run(args))


def act_patterns(ctx, files):
    return _both(ctx.run([BIN, "patterns"] + list(files)))


def act_excursions(ctx, dir):
    db = _hist(ctx, dir)
    return _both(ctx.run([BIN, "--db", db, "excursions", "list"]))


def act_bulk_summary(ctx, dir):
    return _both(ctx.run([BIN, "summary", dir], timeout=1200))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1200))
