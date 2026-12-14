# Reference CLI adapter for stationbox, hand-written 2026-12-14 against the idea file's "Test surface"
# (`stationbox run|batch|ledger|quarantine|release|reproduce|report`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS.
import os
import shutil

BUILD = "cargo build --offline --release"
BIN = "target/release/stationbox"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _dirs(ctx):
    return os.path.join(ctx.out, "ledger"), os.path.join(ctx.out, "outputs")


def _batch(ctx, batch, scripts, data, workers=1, env=None, resume=False):
    led, out = _dirs(ctx)
    cmd = [BIN, "batch", batch, "--ledger", led, "--out", out, "--scripts", scripts, "--data", data, "--workers", str(workers)]
    if resume:
        cmd.append("--resume")
    return ctx.run(cmd, env=env, timeout=1800)


def _export(ctx, columns):
    led, _ = _dirs(ctx)
    cmd = [BIN, "ledger", led, "--export"] + (["--columns", columns] if columns else [])
    return ctx.run(cmd)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_run_one(ctx, script, input):
    led, _ = _dirs(ctx)
    return _both(ctx.run([BIN, "run", script, input, "--ledger", led], timeout=600))


def act_batch_ledger(ctx, batch, scripts, data, workers, columns):
    _batch(ctx, batch, scripts, data, workers)
    return _export(ctx, columns)


def act_batch_print(ctx, batch, scripts, data):
    return _both(_batch(ctx, batch, scripts, data))


def act_batch_output(ctx, batch, scripts, data, seq):
    _batch(ctx, batch, scripts, data)
    _, out = _dirs(ctx)
    return ctx.run(f"cat '{out}'/{int(seq)}_*.out")


def act_batch_outputs_digest(ctx, batch, scripts, data, workers):
    _batch(ctx, batch, scripts, data, workers)
    _, out = _dirs(ctx)
    return ctx.run(f"cd '{out}' && sha256sum * | sort -k2")


def _killed(ctx, batch, scripts, data, kill_at):
    _batch(ctx, batch, scripts, data, env={"STATIONBOX_KILL_AT_STEP": str(kill_at)})
    _batch(ctx, batch, scripts, data, resume=True)


def act_batch_killed(ctx, batch, scripts, data, kill_at, columns):
    _killed(ctx, batch, scripts, data, kill_at)
    return _export(ctx, columns)


def act_batch_killed_outputs(ctx, batch, scripts, data, kill_at):
    _killed(ctx, batch, scripts, data, kill_at)
    _, out = _dirs(ctx)
    return ctx.run(f"ls '{out}' | wc -l")


def act_escape_check(ctx, script, input):
    near = os.path.join(os.path.dirname(os.path.abspath(input)), "escaped_cache.txt")
    tmp = "/tmp/stationbox_escaped_cache.txt"
    led, _ = _dirs(ctx)
    return ctx.run(f"rm -f '{tmp}'; {BIN} run '{script}' '{input}' --ledger '{led}' >/dev/null 2>&1; "
                   f"for f in '{near}' '{tmp}'; do [ -e \"$f\" ] && printf 'present ' || printf 'absent '; done; echo")


def act_run_twice(ctx, script, input):
    led, _ = _dirs(ctx)
    return _both(ctx.run(f"{BIN} run '{script}' '{input}' --ledger '{led}'; {BIN} run '{script}' '{input}' --ledger '{led}'; "
                         f"{BIN} quarantine --ledger '{led}'", timeout=600))


def act_reproduce(ctx, batch, scripts, data, seq, file, replacement):
    work = os.path.join(ctx.out, "data")
    shutil.copytree(data, work)
    _batch(ctx, batch, scripts, work)
    if replacement:
        shutil.copyfile(replacement, os.path.join(work, file))
    led, _ = _dirs(ctx)
    return _both(ctx.run(f"rid=$({BIN} ledger '{led}' --export --columns seq,run_id | awk -F, '$1=={int(seq)}{{print $2}}'); "
                         f"{BIN} reproduce '{led}' \"$rid\" --scripts '{scripts}' --data '{work}'", timeout=600))


def act_report(ctx, batch, scripts, data, month, stations):
    _batch(ctx, batch, scripts, data)
    led, out = _dirs(ctx)
    return ctx.run([BIN, "report", led, out, "--month", month, "--stations", stations])


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
