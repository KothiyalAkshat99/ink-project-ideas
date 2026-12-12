# Reference CLI adapter for playlog (playlog-royalty), hand-written 2026-12-12 against the idea file's "Test surface"
# (`playlog plays|days|check-log|carts|library|match|review|return|totals`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Output files go to ctx.out.
import os

BUILD = "npm ci --offline && npm run build --offline"
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_list_plays(ctx, royalty, station, **kw):
    return _out(ctx.run(EXE + ["plays", "--root", royalty, "--station", station, "--from", kw["from"], "--to", kw["to"], "--csv"]))


def act_day_summary(ctx, royalty, station, **kw):
    return _out(ctx.run(EXE + ["days", "--root", royalty, "--station", station, "--from", kw["from"], "--to", kw["to"], "--csv"]))


def act_check_log_file(ctx, station, file):
    return _both(ctx.run(EXE + ["check-log", file, "--station", station]))


def act_unknown_carts(ctx, royalty, station, **kw):
    return _out(ctx.run(EXE + ["carts", "--unknown", "--root", royalty, "--station", station, "--from", kw["from"], "--to", kw["to"], "--csv"]))


def act_library_plays(ctx, royalty, station, **kw):
    return _out(ctx.run(EXE + ["plays", "--joined", "--music", "--root", royalty, "--station", station,
                               "--from", kw["from"], "--to", kw["to"], "--csv"]))


def act_check_library(ctx, royalty, station):
    return _both(ctx.run(EXE + ["library", "check", "--root", royalty, "--station", station]))


def _import(ctx, royalty, confirmed):
    if confirmed:
        return ctx.run(EXE + ["review", "import", confirmed, "--root", royalty, "--state", os.path.join(ctx.out, "state")])
    return None


def act_match_library(ctx, royalty, station, confirmed=None, config=None):
    imp = _import(ctx, royalty, confirmed)
    if imp is not None and imp["rc"] != 0:
        return _both(imp)
    cmd = EXE + ["match", "--root", royalty, "--station", station, "--state", os.path.join(ctx.out, "state"), "--csv"]
    if config:
        cmd += ["--config", config]
    r = ctx.run(cmd, timeout=120)
    r["result"] = r.get("out") or ""
    return r


def act_review_queue(ctx, royalty, station, confirmed=None):
    imp = _import(ctx, royalty, confirmed)
    if imp is not None and imp["rc"] != 0:
        return _both(imp)
    return _out(ctx.run(EXE + ["review", "list", "--root", royalty, "--station", station, "--state", os.path.join(ctx.out, "state")]))


def act_society_return(ctx, royalty, society, quarter, version=None, stations=None, confirmed=None):
    imp = _import(ctx, royalty, confirmed)
    if imp is not None and imp["rc"] != 0:
        return _both(imp)
    out = os.path.join(ctx.out, "return.txt")
    cmd = EXE + ["return", "--root", royalty, "--society", society, "--quarter", quarter, "-o", out,
                 "--state", os.path.join(ctx.out, "state")]
    if version:
        cmd += ["--version", str(version)]
    if stations:
        cmd += ["--stations", stations]
    r = ctx.run(cmd, timeout=300)
    if r["rc"] != 0 or not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_station_totals(ctx, royalty, **kw):
    return _out(ctx.run(EXE + ["totals", "--root", royalty, "--from", kw["from"], "--to", kw["to"], "--csv"], timeout=400))
