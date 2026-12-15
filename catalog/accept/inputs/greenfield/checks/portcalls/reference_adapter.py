# Reference CLI adapter for portcalls, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS.
import time

BUILD = "cargo build --release --offline"
EXE = ["target/release/portcalls"]


def _run(ctx, args, **kw):
    r = ctx.run(EXE + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_track_summary(ctx, ais, **kw):
    return _run(ctx, ["tracks", "--ais", ais, "--from", kw["from"], "--to", kw["to"]])


def act_vessel_events(ctx, ais, zones, mmsi, **kw):
    return _run(ctx, ["events", "--ais", ais, "--zones", zones, "--mmsi", str(mmsi), "--from", kw["from"], "--to", kw["to"]])


def act_register(ctx, ais, zones, **kw):
    return _run(ctx, ["register", "--ais", ais, "--zones", zones, "--from", kw["from"], "--to", kw["to"]])


def act_occupancy(ctx, ais, zones, **kw):
    return _run(ctx, ["occupancy", "--ais", ais, "--zones", zones, "--from", kw["from"], "--to", kw["to"]])


def act_year_summary(ctx, ais, zones):
    return _run(ctx, ["register", "--ais", ais, "--zones", zones, "--summary"], timeout=900)


def act_register_nmea(ctx, logs, zones, **kw):
    return _run(ctx, ["register", "--nmea", logs, "--zones", zones, "--from", kw["from"], "--to", kw["to"]])


def act_rerun_after_edit(ctx, ais, zones_old, zones_new):
    _run(ctx, ["register", "--ais", ais, "--zones", zones_old, "--summary"], timeout=900)
    t0 = time.monotonic()
    r = _run(ctx, ["register", "--ais", ais, "--zones", zones_new, "--summary"], timeout=900)
    r["result"] += f"\nelapsed_seconds={time.monotonic() - t0:.2f}\n"
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
