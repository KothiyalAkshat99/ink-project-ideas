# Reference CLI adapter for relayd, hand-written 2026-12-12 against the idea file's "Test surface"
# (`relayd --config-dir DIR --spool DIR [--port N]`, `relayctl ...`, `relayd sim ...`, `relayctl replay`). No build
# exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. Spool and state go to ctx.out.
import os
import shlex
import shutil

BUILD = "MIX_ENV=prod mix compile && MIX_ENV=prod mix escript.build && mix test --exclude slow"
RELAYD = ["./relayd"]
RELAYCTL = ["./relayctl"]


def smoke(ctx):
    return ctx.run(RELAYD + ["--help"])


def _both(r):
    r["result"] = r["out"] + r["err"]
    return r


def _confdir(ctx, defaults, site_conf, tags=None):
    d = os.path.join(ctx.out, "sites")
    os.makedirs(d, exist_ok=True)
    shutil.copy(defaults, os.path.join(d, "defaults.conf"))
    shutil.copy(site_conf, os.path.join(d, os.path.basename(site_conf)))
    if tags:
        shutil.copy(tags, os.path.join(d, os.path.basename(tags)))
    return d


def act_replay_counts(ctx, capture, defaults, site_conf, tags, restart=None):
    d = _confdir(ctx, defaults, site_conf, tags)
    spool = os.path.join(ctx.out, "spool")
    sock = os.path.join(ctx.out, "relay.sock")
    start = f"{RELAYD[0]} --config-dir {shlex.quote(d)} --spool {shlex.quote(spool)} --socket {shlex.quote(sock)} --port 0 --port-file {shlex.quote(ctx.out)}/port"
    q = shlex.quote
    script = (f"{start} & P=$!; sleep 2; {RELAYCTL[0]} --socket {q(sock)} replay {q(capture)} --to-port-file {q(ctx.out)}/port; "
              + (f"kill -9 $P; sleep 1; {start} & P=$!; sleep 2; " if restart else "")
              + f"{RELAYCTL[0]} --socket {q(sock)} spool --csv; kill $P")
    r = ctx.run(["sh", "-c", script], timeout=600)
    r["result"] = r["out"]
    return r


def act_simulate(ctx, captures, link, defaults, site_conf, tags, report, until=None, burst=None, policy=None, backfill=None):
    d = _confdir(ctx, defaults, site_conf, tags)
    a = RELAYD + ["sim", "--config-dir", d, "--site", os.path.splitext(os.path.basename(site_conf))[0], "--link", link,
                  "--report", report, "--csv"]
    for c in captures:
        a += ["--capture", c]
    if until:
        a += ["--until", until]
    if burst:
        a += ["--burst-catch-up"]
    if policy:
        a += ["--downsample"]
    if backfill:
        a += ["--backfill", backfill]
    r = ctx.run(a, timeout=900)
    r["result"] = r["out"]
    return r


def act_config_show(ctx, defaults, site_conf, reload_with=None):
    d = _confdir(ctx, defaults, site_conf)
    site = os.path.splitext(os.path.basename(site_conf))[0]
    if not reload_with:
        return _both(ctx.run(RELAYCTL + ["config", "show", site, "--config-dir", d]))
    sock = os.path.join(ctx.out, "relay.sock")
    q = shlex.quote
    script = (f"{RELAYD[0]} --config-dir {q(d)} --spool {q(ctx.out)}/spool --socket {q(sock)} --port 0 & P=$!; sleep 2; "
              f"cp {q(reload_with)} {q(os.path.join(d, os.path.basename(site_conf)))}; {RELAYCTL[0]} --socket {q(sock)} reload; "
              f"{RELAYCTL[0]} --socket {q(sock)} config show {q(site)}; kill $P")
    r = ctx.run(["sh", "-c", script], timeout=120)
    r["result"] = r["out"]
    return r


def act_fleet(ctx, tar, defaults):
    d = os.path.join(ctx.out, "fleet")
    x = ctx.run(["tar", "-xf", tar, "-C", ctx.out])
    if x["rc"]:
        return _both(x)
    shutil.copy(defaults, os.path.join(d, "defaults.conf"))
    r = ctx.run(RELAYD + ["sim", "--fleet", d, "--report", "classes", "--csv"], timeout=1200)
    r["result"] = r["out"]
    return r
