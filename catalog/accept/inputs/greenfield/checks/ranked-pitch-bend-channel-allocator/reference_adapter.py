# Reference CLI adapter for bendroute, hand-written 2026-12-11 against the idea file's "Test surface"
# (`bendroute notes|route|dump|report|pack|replay`). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS. Output files go to ctx.out.
import os

BUILD = "cargo build --release --offline --frozen"
EXE = "target/release/bendroute"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _opts(zone=None, patches=None, patch=None, pins=None, block=None, share=None):
    a = []
    for flag, v in (("--zone", zone), ("--patches", patches), ("--patch", patch), ("--pins", pins)):
        if v:
            a += [flag, v]
    if block:
        a += ["--block", str(block), "--sample-rate", "48000"]
    if share is False:
        a += ["--no-share"]
    return a


def act_dump_notes(ctx, take, bends):
    r = ctx.run([EXE, "notes", take, "--bends", bends, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_read_take(ctx, take, bends=None):
    return _both(ctx.run([EXE, "notes", take] + (["--bends", bends] if bends else [])))


def act_route(ctx, take, bends, zone=None, patches=None, patch=None, pins=None, block=None, share=None):
    out = os.path.join(ctx.out, "assign.csv")
    r = ctx.run([EXE, "route", take, "--bends", bends, "--assign-csv", out, "-o", os.path.join(ctx.out, "out.mid")]
                + _opts(zone, patches, patch, pins, block, share), timeout=120)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_route_events(ctx, take, bends, zone=None, patches=None, block=None):
    mid = os.path.join(ctx.out, "out.mid")
    r = ctx.run([EXE, "route", take, "--bends", bends, "-o", mid] + _opts(zone, patches, None, None, block))
    if r["rc"] != 0 or not os.path.exists(mid):
        return _both(r)
    d = ctx.run([EXE, "dump", mid, "--csv"])
    d["result"] = d.get("out") or ""
    return d


def act_route_report(ctx, take, bends, zone=None, patches=None, pins=None):
    return _both(ctx.run([EXE, "route", take, "--bends", bends, "-o", os.path.join(ctx.out, "out.mid"), "--report"]
                         + _opts(zone, patches, None, pins), timeout=120))


def act_export_pack(ctx, tickets):
    pack = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack", "export", "--tickets", tickets, "-o", pack])
    files = sorted(os.path.relpath(os.path.join(d, f), pack) for d, _, fs in os.walk(pack) for f in fs)
    r["result"] = "\n".join(files) + "\n" + (r.get("out") or "")
    return r


def act_replay_pack(ctx, tickets):
    pack = os.path.join(ctx.out, "pack")
    e = ctx.run([EXE, "pack", "export", "--tickets", tickets, "-o", pack])
    if e["rc"] != 0:
        return _both(e)
    return _both(ctx.run([EXE, "replay", pack]))
