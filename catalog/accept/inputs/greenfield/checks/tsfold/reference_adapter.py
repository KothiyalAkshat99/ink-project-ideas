# Reference CLI adapter for tsfold, hand-written 2026-12-14 against the idea file's "Test surface"
# (`tsfold adopt|ingest|compact|read|gaps|export|segments|availability`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Each action uses a fresh store under ctx.out.
import os

BUILD = "cargo build --release --offline"
BIN = "target/release/tsfold"


def _store(ctx):
    return os.path.join(ctx.out, "store")


def _setup(ctx, adopt=None, ingest=None, compact=False, env=None):
    st = _store(ctx)
    r = None
    if adopt:
        r = ctx.run([BIN, "adopt", "--store", st, adopt], timeout=3600)
    for p in ingest or []:
        r = ctx.run([BIN, "ingest", "--store", st, p], env=env, timeout=3600)
    if compact:
        r = ctx.run([BIN, "compact", "--store", st], timeout=3600)
    return st, r


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_read_summary(ctx, stream, start, end, adopt=None, ingest=None, compact=False):
    st, _ = _setup(ctx, adopt, ingest, compact)
    return _both(ctx.run([BIN, "read", "--store", st, stream, "--start", start, "--end", end, "--summary"]))


def act_gap_list(ctx, adopt=None, ingest=None, compact=False, stream=None):
    st, _ = _setup(ctx, adopt, ingest, compact)
    return _both(ctx.run([BIN, "gaps", "--store", st] + ([stream] if stream else [])))


def act_crash_ingest(ctx, ingest, crash_at, stream, start, end):
    st, _ = _setup(ctx, None, ingest[:-1])
    ctx.run([BIN, "ingest", "--store", st, ingest[-1]], env={"TSFOLD_CRASH_AT": f"ingest:{crash_at}"})
    ctx.run([BIN, "ingest", "--store", st, ingest[-1]])
    return _both(ctx.run([BIN, "read", "--store", st, stream, "--start", start, "--end", end, "--summary"]))


def act_crash_compact(ctx, ingest, crash_at, stream, start, end):
    st, _ = _setup(ctx, None, ingest)
    ctx.run([BIN, "compact", "--store", st], env={"TSFOLD_CRASH_AT": f"compact:{crash_at}"})
    a = ctx.run([BIN, "read", "--store", st, stream, "--start", start, "--end", end, "--summary"])
    ctx.run([BIN, "compact", "--store", st])
    b = ctx.run([BIN, "read", "--store", st, stream, "--start", start, "--end", end, "--summary"])
    b["result"] = (a.get("out") or "") + "\n" + (b.get("out") or "")
    return b


def act_read_local_day(ctx, ingest, stream, day, zone):
    st, _ = _setup(ctx, None, ingest)
    return _both(ctx.run([BIN, "read", "--store", st, stream, "--local-day", day, "--tz", zone, "--summary"]))


def act_export_tspair(ctx, ingest, stream, start, end, fill_short_gaps=False):
    st, _ = _setup(ctx, None, ingest)
    out = os.path.join(ctx.out, "export.txt")
    r = ctx.run([BIN, "export", "--store", st, stream, "--start", start, "--end", end, "--format", "tspair",
                 "--out", out] + (["--fill-short-gaps"] if fill_short_gaps else []))
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (ctx.read(out) if os.path.exists(out) else "")
    return r


def act_segment_info(ctx, adopt, also_adopt=None, compact=False):
    st, _ = _setup(ctx, adopt, None, False)
    if also_adopt:
        ctx.run([BIN, "adopt", "--store", st, also_adopt])
    if compact:
        ctx.run([BIN, "compact", "--store", st])
    return _both(ctx.run([BIN, "segments", "--store", st]))


def act_availability(ctx, ingest, stats=False):
    st, _ = _setup(ctx, None, ingest)
    return _both(ctx.run([BIN, "availability", "--store", st] + (["--stats"] if stats else []), timeout=3600))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200))
