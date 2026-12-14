# Reference CLI adapter for bayrelay, hand-written 2026-12-14 against the idea file's "Test surface"
# (`bayrelay serve|send|fleet|import|status|gaps|drain|decode|replay-transcript`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. The relay runs in the background inside one shell
# command per action (sh -c), on a free localhost port, with the fixed bench clock; it is stopped with SIGTERM.
import os
import socket

BUILD = "cargo build --release --offline"
BIN = "target/release/bayrelay"
CLOCK = "2025-08-04T06:00:00+03:00"


def _port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def _feed_cmds(feeds, addr, q, connections):
    cmds = []
    for f in feeds:
        if f["kind"] == "capture":
            cmds.append(f"{BIN} send --to {addr} '{f['path']}'")
        elif f["kind"] == "devscript":
            cmds.append(f"{BIN} fleet --to {addr} --connections {connections or 1} '{f['path']}'")
        else:
            cmds.append(f"{BIN} import --queue {q} '{f['path']}'")
    return cmds


def _session(ctx, feeds, connections=None, config=None, after="", env_serve="", extra_serve="", stats=False):
    q = os.path.join(ctx.out, "queue")
    port = _port()
    addr = f"127.0.0.1:{port}"
    serve = (f"{env_serve} {BIN} serve --queue {q} --listen {addr} --clock {CLOCK}"
             + (f" --config '{config}'" if config else "") + (" --stats" if stats else "") + f" {extra_serve}")
    script = ["ulimit -n 4096 2>/dev/null || true", f"{serve} & RELAY=$!", f"{BIN} wait-ready --to {addr} --timeout 30"]
    script += _feed_cmds(feeds, addr, q, connections)
    script += ["kill -TERM $RELAY; wait $RELAY"]
    if after:
        script.append(after.replace("{q}", q))
    return ctx.run(["sh", "-c", "\n".join(script)], timeout=2400)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_decode_capture(ctx, capture):
    return _both(ctx.run([BIN, "decode", capture]))


def act_replay_status(ctx, feeds, connections=None, config=None, machine=None):
    after = f"{BIN} status --queue {{q}}" + (f" --machine {machine} --tickets" if machine else "")
    r = _session(ctx, feeds, connections, config, after=f"echo '#--'; {after}")
    r["result"] = (r.get("out") or "").split("#--\n", 1)[-1]
    return r


def act_replay_log(ctx, feeds, connections=None, config=None):
    spool = os.path.join(ctx.out, "spool")
    r = _session(ctx, feeds, connections, config, stats=True, extra_serve=f"--sms-spool {spool}")
    text = (r.get("out") or "") + (r.get("err") or "")
    if os.path.isdir(spool):
        for f in sorted(ctx.files(spool)):
            text += "\n" + ctx.read(f)
    r["result"] = text
    return r


def act_gap_report(ctx, feeds, connections=None):
    r = _session(ctx, feeds, connections, after=f"echo '#--'; {BIN} gaps --queue {{q}}")
    r["result"] = (r.get("out") or "").split("#--\n", 1)[-1]
    return r


def act_machine_status(ctx, feeds, connections=None, config=None):
    r = _session(ctx, feeds, connections, config, after=f"echo '#--'; {BIN} status --queue {{q}} --machines")
    r["result"] = (r.get("out") or "").split("#--\n", 1)[-1]
    return r


def act_crash_restart(ctx, devscript, crash_at, connections=None, machine=None):
    q = os.path.join(ctx.out, "queue")
    port = _port()
    addr = f"127.0.0.1:{port}"
    script = [
        "ulimit -n 4096 2>/dev/null || true",
        f"BAYRELAY_CRASH_AT=ack-write:{crash_at} {BIN} serve --queue {q} --listen {addr} --clock {CLOCK} & RELAY=$!",
        f"{BIN} wait-ready --to {addr} --timeout 30",
        f"{BIN} fleet --to {addr} --connections {connections or 1} --give-up-after 5 '{devscript}' || true",
        "wait $RELAY || true",
        f"{BIN} serve --queue {q} --listen {addr} --clock {CLOCK} & RELAY=$!",
        f"{BIN} wait-ready --to {addr} --timeout 30",
        f"{BIN} fleet --to {addr} --connections {connections or 1} '{devscript}'",
        "kill -TERM $RELAY; wait $RELAY",
        "echo '#--'",
        f"{BIN} status --queue {q}" + (f" --machine {machine} --tickets" if machine else ""),
    ]
    r = ctx.run(["sh", "-c", "\n".join(script)], timeout=600)
    r["result"] = (r.get("out") or "").split("#--\n", 1)[-1]
    return r


def act_drain(ctx, feeds, connections=None, config=None, stats=False, show=None, twice=False):
    outbox = os.path.join(ctx.out, "outbox")
    one = f"{BIN} drain --queue {{q}} --outbox {outbox}" + (" --stats" if stats else "")
    after = (f"{one} > /dev/null; echo '#--'; {one}" if twice else f"echo '#--'; {one}")
    r = _session(ctx, feeds, connections, config, after=after)
    text = (r.get("out") or "").split("#--\n", 1)[-1] + (r.get("err") or "")
    if os.path.isdir(outbox):
        names = sorted(ctx.files(outbox))
        text += "\n" + "\n".join(os.path.basename(n) for n in names) + "\n"
        for n in names:
            if show and show in os.path.basename(n) and n.endswith(".csv"):
                text += ctx.read(n)
    r["result"] = text
    return r


def act_transcript_replay(ctx, transcript):
    got = os.path.join(ctx.out, "replies.transcript")
    port = _port()
    addr = f"127.0.0.1:{port}"
    q = os.path.join(ctx.out, "queue")
    script = [f"{BIN} serve --queue {q} --listen {addr} --clock {CLOCK} & RELAY=$!",
              f"{BIN} wait-ready --to {addr} --timeout 30",
              f"{BIN} replay-transcript --to {addr} '{transcript}' --out {got}",
              "kill -TERM $RELAY; wait $RELAY"]
    r = ctx.run(["sh", "-c", "\n".join(script)])
    r["result"] = ctx.read(got) if os.path.exists(got) else (r.get("out") or "")
    return r


def act_record_session(ctx, capture):
    rec = os.path.join(ctx.out, "rec")
    r = _session(ctx, [{"kind": "capture", "path": capture}], extra_serve=f"--record {ctx.out}")
    r["result"] = "\n".join(sorted(ctx.files(ctx.out)))
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200))
