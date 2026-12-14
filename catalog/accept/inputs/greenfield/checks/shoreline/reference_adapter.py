# Reference CLI adapter for shoreline, hand-written 2026-12-14 against the idea file's "Test surface"
# (`shoreline sim|outbox|replay`). No build exists yet: a worked example for the check_adapter LLM; every flag is
# a GUESS. Hashes are computed here (sha256sum), never taken from the product's own output.
import os
import re

BUILD = "cargo build --offline --release"
BIN = "target/release/shoreline"


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _dirs(ctx, tag):
    base = os.path.join(ctx.out, tag)
    d = {k: os.path.join(base, k) for k in ("ship", "shore", "recv")}
    for p in d.values():
        os.makedirs(p, exist_ok=True)
    return d


def _sim(ctx, d, link, trace, extra, env=None):
    cmd = [BIN, "sim", "--link", link, "--ship-state", d["ship"], "--shore-state", d["shore"], "--recv-dir", d["recv"]]
    if trace:
        cmd += ["--trace", trace]
    return ctx.run(cmd + extra, env=env, timeout=900)


def _hashes(ctx, root):
    r = ctx.run(["sh", "-c", "cd '%s' && find . -type f -print0 | sort -z | xargs -0 -r sha256sum" % root])
    return r.get("out") or ""


def _field(text, key):
    m = re.findall(r"\b%s=([0-9.]+)" % re.escape(key), text)
    return m[-1] if m else ""


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_sim_send(ctx, file, link, trace, field):
    d = _dirs(ctx, "send")
    r = _sim(ctx, d, link, trace, ["--send", file])
    text = _both(r)
    found = [ln.split()[0] for ln in _hashes(ctx, d["recv"]).splitlines() if ln.endswith("/" + os.path.basename(file))]
    digest = found[0] if found else ""
    if field == "sha256":
        r["result"] = digest
    elif field:
        r["result"] = _field(text, field)
    else:
        r["result"] = text + "\nsha256=" + digest
    return r


def act_sim_crash_resume(ctx, file, link, trace, crashes):
    d = _dirs(ctx, "crash")
    lines = []
    for i, point in enumerate(crashes, 1):
        r = _sim(ctx, d, link, trace, ["--send", file], env={"SHORELINE_CRASH": point})
        lines.append("crash_%d_exit=%s" % (i, r.get("rc")))
    r = _sim(ctx, d, link, trace, ["--send", file])
    found = [ln.split()[0] for ln in _hashes(ctx, d["recv"]).splitlines() if ln.endswith("/" + os.path.basename(file))]
    r["result"] = "\n".join(["final_data_bytes_sent=" + _field(_both(r), "data_bytes_sent")] + lines
                            + ["sha256=" + (found[0] if found else "")])
    return r


def act_queue_report(ctx, queue):
    d = _dirs(ctx, "queue")
    ctx.run([BIN, "outbox", "load", queue, "--ship-state", d["ship"]])
    r = ctx.run([BIN, "outbox", "report", "--ship-state", d["ship"]])
    r["result"] = _both(r)
    return r


def act_sim_outbox(ctx, queue, link, trace):
    d = _dirs(ctx, "outbox")
    ctx.run([BIN, "outbox", "load", queue, "--ship-state", d["ship"]])
    r = _sim(ctx, d, link, trace, ["--outbox"])
    order = re.findall(r"(?m)^.*\bcompleted\b.*?([\w.\-]+\.\w+)\s*$", _both(r))
    r["result"] = _both(r) + "\n" + "\n".join(order)
    return r


def act_sim_delta(ctx, old, new, link, trace):
    d = _dirs(ctx, "delta")
    _sim(ctx, d, link, trace, ["--send", old])
    r = _sim(ctx, d, link, trace, ["--send", new])
    found = [ln.split()[0] for ln in _hashes(ctx, d["recv"]).splitlines() if ln.endswith("/" + os.path.basename(new))]
    r["result"] = "data_bytes_sent=%s\nsha256=%s" % (_field(_both(r), "data_bytes_sent"), found[0] if found else "")
    return r


def act_replay_capture(ctx, capture):
    d = _dirs(ctx, "replay")
    r = ctx.run([BIN, "replay", capture, "--recv-dir", d["recv"], "--shore-state", d["shore"]])
    meta = ctx.run(["sh", "-c", "cd '%s' && find . -type f -printf '%%p mtime=%%T@\\n'" % d["recv"]]).get("out") or ""
    meta = re.sub(r"mtime=(\d+)\.\d+", r"mtime=\1", meta)
    out = ctx.run(["sh", "-c", "cd '%s' && find .. -name 'fuera_de_la_carpeta.txt'" % d["recv"]]).get("out") or ""
    r["result"] = _both(r) + "\n" + _hashes(ctx, d["recv"]) + meta + out + "exit=%s" % r.get("rc")
    return r


def act_sim_multi(ctx, files, link, trace, flow):
    d = _dirs(ctx, "multi")
    extra = []
    for cls, f in files:
        extra += ["--send", "%s:%s" % (cls, f)]
    r = _sim(ctx, d, link, trace, extra)
    text = _both(r)
    if flow:
        m = re.findall(r"flow=%s\s.*?done_s=([0-9.]+)" % re.escape(flow), text)
        r["result"] = m[-1] if m else ""
    else:
        r["result"] = text + "\n" + _hashes(ctx, d["recv"])
    return r


def act_sim_two_ships(ctx, file_a, file_b, link, trace):
    d = _dirs(ctx, "ships")
    r = ctx.run([BIN, "sim", "--link", link] + (["--trace", trace] if trace else []) +
                ["--shore-state", d["shore"], "--recv-dir", d["recv"],
                 "--ship", "cormoran=" + file_a, "--ship", "petrel=" + file_b], timeout=900)
    r["result"] = _hashes(ctx, d["recv"])
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=1200)
    r["result"] = _both(r)
    return r
