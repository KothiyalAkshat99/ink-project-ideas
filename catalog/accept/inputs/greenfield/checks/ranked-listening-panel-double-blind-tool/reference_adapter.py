# Reference CLI adapter for blindpanel, hand-written 2026-12-11 against the idea file's "Test surface"
# (`blindpanel catalog|orders|ingest|export|seal|unlock|session|window|loudness|match|analyse|rerun|manifest|verify`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. Each action works in its own
# panel workspace under ctx.out (catalog + key + responses), so runs never share state.
import os

BUILD = ".venv/bin/pip install --no-index --find-links vendor/wheels -e . -q"
PY = [".venv/bin/python", "-m", "blindpanel"]


def smoke(ctx):
    return ctx.run(PY + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _ws(ctx, config, clips):
    ws = os.path.join(ctx.out, "ws")
    ctx.run(PY + ["init", ws, "--config", config])
    ctx.run(PY + ["add", "--panel", ws] + list(clips))
    return ws


def act_catalog(ctx, folder, config):
    out = os.path.join(ctx.out, "catalog.csv")
    r = ctx.run(PY + ["catalog", folder, "--config", config, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_make_orders(ctx, clips, listeners, seed, config):
    ws = _ws(ctx, config, clips)
    r = ctx.run(PY + ["orders", "--panel", ws, "--listeners", str(listeners), "--seed", str(seed), "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_ingest_sheets(ctx, sheets, clips, seed, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["orders", "--panel", ws, "--seed", str(seed), "--from-sheets", sheets])
    r = ctx.run(PY + ["ingest", "--panel", ws, sheets, "--means", "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_export_ratings(ctx, sheets, clips, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["ingest", "--panel", ws, sheets])
    out = os.path.join(ctx.out, "export.csv")
    r = ctx.run(PY + ["export", "--panel", ws, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_key_file(ctx, clips, passphrase, config):
    ws = _ws(ctx, config, clips)
    r = ctx.run(PY + ["seal", "--panel", ws], stdin=passphrase + "\n" + passphrase + "\n")
    key = os.path.join(ws, "key.sealed")
    r["result"] = open(key, "rb").read().decode("latin-1") if os.path.exists(key) else ""
    return r


def act_unlock(ctx, clips, seal_passphrase, passphrase, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["seal", "--panel", ws], stdin=seal_passphrase + "\n" + seal_passphrase + "\n")
    return _both(ctx.run(PY + ["unlock", "--panel", ws, "--show"], stdin=passphrase + "\n"))


def _script(ctx, events):
    p = os.path.join(ctx.out, "events.txt")
    with open(p, "w") as f:
        f.write("\n".join(events) + "\n")
    return p


def act_listener_session(ctx, clips, listener, seed, events, config, resume=False):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["orders", "--panel", ws, "--seed", str(seed)])
    r = ctx.run(PY + ["session", "--panel", ws, "--listener", str(listener), "--script", _script(ctx, events)])
    if resume:
        r = ctx.run(PY + ["session", "--panel", ws, "--listener", str(listener), "--script", "/dev/null"])
    r["result"] = ctx.run(PY + ["session", "--panel", ws, "--listener", str(listener), "--status"]).get("out") or ""
    return r


def act_listener_window(ctx, clips, listener, seed, events, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["orders", "--panel", ws, "--seed", str(seed)])
    dump = os.path.join(ctx.out, "state.txt")
    r = ctx.run(["xvfb-run", "-a"] + PY + ["window", "--panel", ws, "--listener", str(listener), "--script",
                                         _script(ctx, events), "--dump-state", dump], timeout=90)
    r["result"] = ctx.read(dump) if os.path.exists(dump) else ""
    return r


def act_measure_loudness(ctx, clips):
    r = ctx.run(PY + ["loudness"] + list(clips) + ["--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_match_loudness(ctx, clips, config):
    return _both(ctx.run(PY + ["match", "--config", config, "-o", ctx.out, "--csv"] + list(clips)))


def act_analyse_blind(ctx, sheets, clips, seed, screening, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["orders", "--panel", ws, "--seed", str(seed), "--from-sheets", sheets])
    ctx.run(PY + ["ingest", "--panel", ws, sheets])
    r = ctx.run(PY + ["analyse", "--panel", ws, "--blind", "--csv"] + (["--screen"] if screening else ["--no-screen"]))
    r["result"] = r.get("out") or ""
    return r


def _analyse(ctx, sheets, clips, seed, passphrase, config):
    ws = _ws(ctx, config, clips)
    ctx.run(PY + ["orders", "--panel", ws, "--seed", str(seed), "--from-sheets", sheets])
    ctx.run(PY + ["ingest", "--panel", ws, sheets])
    ctx.run(PY + ["seal", "--panel", ws], stdin=passphrase + "\n" + passphrase + "\n")
    out = os.path.join(ctx.out, "summary.csv")
    r = ctx.run(PY + ["analyse", "--panel", ws, "--unlock", "-o", out], stdin=passphrase + "\n")
    return ws, out, r


def act_analyse(ctx, sheets, clips, seed, passphrase, config):
    _, out, r = _analyse(ctx, sheets, clips, seed, passphrase, config)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_rerun_analysis(ctx, sheets, clips, seed, passphrase, config):
    ws, _, _ = _analyse(ctx, sheets, clips, seed, passphrase, config)
    out = os.path.join(ctx.out, "rerun", "summary.csv")
    r = ctx.run(PY + ["rerun", os.path.join(ws, "analysis-record.json"), "-o", out], stdin=passphrase + "\n")
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_verify_clips(ctx, manifest_from, folder):
    man = os.path.join(ctx.out, "manifest.json")
    ctx.run(PY + ["manifest", manifest_from, "-o", man])
    return _both(ctx.run(PY + ["verify", folder, "--manifest", man]))
