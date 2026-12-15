# Reference CLI adapter for asrun, hand-written 2026-12-12 against the idea file's "Test surface"
# (`asrun import|reconcile|breaks|makegoods|view|value|group|affidavit`, every command with --db). No build exists
# yet: a worked example for the check_adapter LLM; every flag and output path is a GUESS.
import glob
import os
import re
import shutil

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    db = os.path.join(ws, "asrun.db")
    ctx.run(EXE + ["import", os.path.join(ws, "traffic"), os.path.join(ws, "asrun"), "--db", db])
    return ws, db


def _newest(ws, pattern):
    fs = sorted(glob.glob(os.path.join(ws, pattern)), key=os.path.getmtime)
    return fs[-1] if fs else None


def _res(ctx, r, path):
    r["result"] = ctx.read(path) if path and os.path.exists(path) else ""
    return r


def act_reconcile(ctx, project, channel, day, kind, show):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["reconcile", channel, day, "--type", kind, "--db", db, "--out", os.path.join(ws, "recon")])
    ymd = day.replace("-", "")
    name = f"{channel}_{ymd}_{kind}.csv" if show == "result" else f"{channel}_{ymd}_unscheduled.txt"
    return _res(ctx, r, os.path.join(ws, "recon", name))


def act_breaks(ctx, project, channel, day, show):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["breaks", channel, day, "--db", db, "--out", os.path.join(ws, "breaks")])
    return _res(ctx, r, os.path.join(ws, "breaks", f"{channel}_{day.replace('-', '')}_{show}.csv"))


def act_makegoods(ctx, project, channel, start, end, show):
    ws, db = _ws(ctx, project)
    before = set(glob.glob(os.path.join(ws, "traffic-import", "*")))
    r = ctx.run(EXE + ["makegoods", channel, start, end, "--db", db, "--out", os.path.join(ws, "makegoods")])
    if show == "import_files":
        after = set(glob.glob(os.path.join(ws, "traffic-import", "*")))
        r["result"] = "\n".join(sorted(os.path.basename(p) for p in after - before))
        return r
    return _res(ctx, r, _newest(ws, "makegoods/*.csv"))


def act_book_makegoods(ctx, project, channel, start, end, accept, by):
    ws, db = _ws(ctx, project)
    ctx.run(EXE + ["makegoods", channel, start, end, "--db", db, "--out", os.path.join(ws, "makegoods")])
    r = ctx.run(EXE + ["makegoods", "book", accept, "--by", by, "--db", db, "--import-dir", os.path.join(ws, "traffic-import")])
    if r.get("rc") != 0 and re.search(r"unknown|removed|no longer", (r.get("err") or "") + (r.get("out") or ""), re.I):
        return {"rc": 2, "out": "", "err": "unsupported: booking removed", "unsupported": True}
    return _res(ctx, r, _newest(ws, "traffic-import/makegoods_*.txt"))


def act_day_view(ctx, project, channel, day):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["view", channel, day, "--snapshot", "--db", db])
    r["result"] = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r.get("out") or "")
    return r


def act_value(ctx, project, week, show):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["value", week, "--db", db, "--sales", os.path.join(ws, "sales"), "--out", os.path.join(ws, "reports")])
    name = f"money-at-risk-{week}.csv" if show == "risk" else f"discrepancy-values-{week}.csv"
    return _res(ctx, r, os.path.join(ws, "reports", name))


def act_group(ctx, project, week):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["group", week, "--db", db, "--sales", os.path.join(ws, "sales"), "--out", os.path.join(ws, "reports")])
    return _res(ctx, r, os.path.join(ws, "reports", f"group-{week}.csv"))


def act_affidavit(ctx, project, advertiser, week, format):
    ws, db = _ws(ctx, project)
    r = ctx.run(EXE + ["affidavit", advertiser, week, "--format", str(format), "--db", db, "--out", os.path.join(ws, "affidavits")])
    return _res(ctx, r, _newest(ws, "affidavits/*"))
