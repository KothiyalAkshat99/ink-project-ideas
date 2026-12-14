# Reference CLI adapter for skylane, hand-written 2026-12-14 against the idea file's "Test surface"
# (`skylane replay|decode|stress|checklin`, `skylaned --stdio`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS.
import os
import shlex

BUILD = "cargo build --offline --release"
CLI = "target/release/skylane"
DAEMON = "target/release/skylaned"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _rules(terrain, zones):
    a = []
    if terrain:
        a += ["--terrain", terrain]
    if zones:
        a += ["--zones", zones]
    return a


def smoke(ctx):
    return ctx.run([CLI, "--help"])


def act_replay(ctx, files, terrain, zones):
    return ctx.run([CLI, "replay", "--csv"] + _rules(terrain, zones) + list(files), timeout=1800)


def act_replay_stats(ctx, files, terrain, zones):
    return _both(ctx.run([CLI, "replay", "--csv", "--stats"] + _rules(terrain, zones) + list(files), timeout=1800))


def act_stdio(ctx, transcript, date, terrain, zones):
    out = os.path.join(ctx.out, "responses.bin")
    cmd = " ".join(shlex.quote(x) for x in [DAEMON, "--stdio", "--date", date] + _rules(terrain, zones))
    ctx.run(f"{cmd} < {shlex.quote(transcript)} > {shlex.quote(out)}")
    return _both(ctx.run([CLI, "decode", out]))


def act_stress(ctx, workload, writers, mode, seed):
    args = [CLI, "stress", "--workload", workload, "--writers", str(writers),
            "--history", os.path.join(ctx.out, "history.jsonl")]
    if mode == "deterministic":
        args += ["--deterministic", "--seed", str(seed)]
    else:
        args += ["--threads"]
    return _both(ctx.run(args, timeout=1800))


def act_checklin(ctx, history):
    return _both(ctx.run([CLI, "checklin", history]))


def act_help(ctx):
    return _both(ctx.run(f"{DAEMON} --help; {CLI} --help"))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
