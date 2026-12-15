# Reference CLI adapter for gcodels, hand-written 2026-12-14 against the idea file's "Test surface"
# (`gcodels --replay F --root D [--dump-diagnostics] [--stats]`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS.
BUILD = "cargo build --release --offline"
BIN = "target/release/gcodels"


def smoke(ctx):
    return ctx.run([BIN, "--version"])


def act_replay(ctx, transcript, root, dump_diagnostics=False, stats=False):
    cmd = [BIN, "--replay", transcript, "--root", root]
    if dump_diagnostics:
        cmd.append("--dump-diagnostics")
    if stats:
        cmd.append("--stats")
    r = ctx.run(cmd, timeout=1800)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
