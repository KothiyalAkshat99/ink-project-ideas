# Reference CLI adapter for viewshed, hand-written 2026-12-14 against the idea file's "Test surface"
# (`viewshed visibility|diff|zvi|score|turbines|cumulative ...`, docs/cli.txt and later docs).
# No build exists yet: a worked example for the check_adapter LLM; flags beyond the docs are GUESSES.
BUILD = "cargo build --release --offline"
BIN = "target/release/viewshed"


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _vis(dem, layout, receptors, target=None, threads=None):
    cmd = [BIN, "visibility", "--dem", dem, "--layout", layout, "--receptors", receptors]
    if target:
        cmd += ["--target", target]
    if threads:
        cmd += ["--threads", str(threads)]
    return cmd


def act_visibility(ctx, dem, layout, receptors, target=None, threads=None):
    out = ctx.out + "/visibility.csv"
    r = ctx.run(_vis(dem, layout, receptors, target, threads) + ["--out", out], timeout=3600)
    r["result"] = ctx.read(out)
    return r


def act_visibility_log(ctx, dem, layout, receptors, stats=False):
    out = ctx.out + "/visibility.csv"
    cmd = _vis(dem, layout, receptors) + ["--out", out]
    if stats:
        cmd.append("--stats")
    return _both(ctx.run(cmd, timeout=3600))


def act_diff(ctx, dem, receptors, old, new):
    r = ctx.run([BIN, "diff", "--dem", dem, "--receptors", receptors, "--old", old, "--new", new], timeout=1800)
    r["result"] = r.get("out") or ""
    return r


def _zvi(dem, layout, spacing, out):
    return [BIN, "zvi", "--dem", dem, "--layout", layout, "--spacing", str(spacing), "--out", out]


def act_zvi(ctx, dem, layout, spacing, threads=None):
    out = ctx.out + "/zvi.asc"
    cmd = _zvi(dem, layout, spacing, out)
    if threads:
        cmd += ["--threads", str(threads)]
    r = ctx.run(cmd, timeout=3600)
    r["result"] = ctx.read(out)
    return r


def _rerun(ctx, dem, first, second, spacing):
    cache = ctx.out + "/cache"
    ctx.run(_zvi(dem, first, spacing, ctx.out + "/first.asc") + ["--cache", cache], timeout=3600)
    return ctx.run(_zvi(dem, second, spacing, ctx.out + "/second.asc") + ["--cache", cache, "--stats"], timeout=3600)


def act_zvi_rerun(ctx, dem, first, second, spacing):
    r = _rerun(ctx, dem, first, second, spacing)
    r["result"] = ctx.read(ctx.out + "/second.asc")
    return r


def act_zvi_rerun_log(ctx, dem, first, second, spacing):
    return _both(_rerun(ctx, dem, first, second, spacing))


def act_score(ctx, dem, layout, receptors, weights):
    r = ctx.run([BIN, "score", "--dem", dem, "--layout", layout, "--receptors", receptors, "--weights", weights],
                timeout=1800)
    r["result"] = r.get("out") or ""
    return r


def act_turbines(ctx, dem, layout, receptors):
    r = ctx.run([BIN, "turbines", "--dem", dem, "--layout", layout, "--receptors", receptors], timeout=1800)
    r["result"] = r.get("out") or ""
    return r


def act_cumulative(ctx, dem, receptors, existing, proposed):
    cmd = [BIN, "cumulative", "--dem", dem, "--receptors", receptors]
    for e in existing:
        cmd += ["--existing", e]
    r = ctx.run(cmd + ["--proposed", proposed], timeout=1800)
    r["result"] = r.get("out") or ""
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline", "-q"], timeout=1800))
