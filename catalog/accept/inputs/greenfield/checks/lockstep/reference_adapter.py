# Reference CLI adapter for lockstep, hand-written 2026-12-14 against the idea file's "Test surface"
# (`lockstep run|netsim|replay|verify|convert`). No build exists yet: a worked example for the check_adapter LLM;
# every flag and the sim crate path are GUESSES.
import os

BUILD = "cargo build --offline --release"
BIN = "target/release/lockstep"
SIM_LIB = "crates/sim/src/lib.rs"
PROBE = "\n#[allow(dead_code)]\npub fn __float_probe(x: i32) -> f64 { x as f64 * 0.5 }\n"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_run(ctx, scenario, commands, ticks, every):
    return ctx.run([BIN, "run", scenario, *commands, "--ticks", str(ticks), "--hash-every", str(every)], timeout=1800)


def act_run_dump(ctx, scenario, commands, ticks):
    out = os.path.join(ctx.out, "units.csv")
    ctx.run([BIN, "run", scenario, *commands, "--ticks", str(ticks), "--dump", out])
    return {"result": ctx.read(out)}


def act_run_stats(ctx, scenario, commands, ticks, every):
    return _both(ctx.run([BIN, "run", scenario, *commands, "--ticks", str(ticks), "--hash-every", str(every), "--stats"],
                         timeout=1800))


def act_run_any(ctx, scenario, commands, ticks):
    return _both(ctx.run([BIN, "run", scenario, *commands, "--ticks", str(ticks)]))


def act_lint(ctx):
    return _both(ctx.run("cargo clippy --offline -p sim -- -D clippy::disallowed_types", timeout=1800))


def act_lint_probe(ctx):
    r = _both(ctx.run(f"cp {SIM_LIB} {SIM_LIB}.bak && printf '%s' '{PROBE}' >> {SIM_LIB} && "
                      f"cargo clippy --offline -p sim -- -D clippy::disallowed_types; rc=$?; mv {SIM_LIB}.bak {SIM_LIB}; exit $rc",
                      timeout=1800))
    return r


def act_netsim(ctx, scenario, commands, peers, ticks, delay, loss, latency, seed):
    return _both(ctx.run([BIN, "netsim", scenario, "--peers", str(peers), "--commands", *commands, "--ticks", str(ticks),
                          "--delay", str(delay), "--loss", str(loss), "--latency", str(latency), "--seed", str(seed)],
                         timeout=1800))


def act_replay(ctx, replay, scenarios):
    return _both(ctx.run([BIN, "replay", replay, "--scenarios", scenarios], timeout=1800))


def act_verify(ctx, replay, qalog, scenarios):
    return _both(ctx.run([BIN, "verify", replay, qalog, "--scenarios", scenarios], timeout=1800))


def act_convert_sha(ctx, replay):
    out = os.path.join(ctx.out, "converted.lsr2")
    ctx.run([BIN, "convert", replay, out])
    return ctx.run(["sha256sum", out])


def act_convert_replay(ctx, replay, scenarios):
    out = os.path.join(ctx.out, "converted.lsr2")
    ctx.run([BIN, "convert", replay, out])
    return _both(ctx.run([BIN, "replay", out, "--scenarios", scenarios], timeout=1800))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
