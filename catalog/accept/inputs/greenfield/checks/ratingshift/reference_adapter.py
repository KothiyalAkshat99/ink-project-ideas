# Reference CLI adapter for ratingshift, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every subcommand and flag is a GUESS. Output files go to ctx.out.
# Results are reshaped with plain string handling only (no csv module in adapters).
import os
import shutil

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "build/ratingshift"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _cols(text, names):
    """keep the named columns of a CSV text (simple comma split; the product's CSVs have no quoted commas)"""
    lines = [ln for ln in (text or "").splitlines() if ln.strip()]
    if not lines:
        return ""
    head = [h.strip() for h in lines[0].split(",")]
    idx = [head.index(n) for n in names if n in head]
    out = [",".join(names)]
    for ln in lines[1:]:
        cells = ln.split(",")
        out.append(",".join(cells[i] if i < len(cells) else "" for i in idx))
    return "\n".join(out) + "\n"


def _station_copy(ctx, station):
    dst = os.path.join(ctx.out, "CG-07")
    if not os.path.exists(dst):
        shutil.copytree(station, dst)
    return dst


def act_rated_discharge(ctx, rating, stages, publish=False):
    r = ctx.run([EXE, "q", "--rating", rating, "--csv"] + (["--publish"] if publish else []) + [str(s) for s in stages])
    r["result"] = r.get("out") or ""
    return r


def act_expand_rating(ctx, rating, step):
    r = ctx.run([EXE, "expand", "--rating", rating, "--step", str(step)])
    r["result"] = r.get("out") or ""
    return r


def act_check_rating(ctx, rating):
    return _both(ctx.run([EXE, "check", "--rating", rating]))


def _compute_args(rating, stage, shifts=None, publish=False):
    a = ["compute", "--rating", rating]
    for s in stage:
        a += ["--stage", s]
    if shifts:
        a += ["--shifts", shifts]
    if publish:
        a += ["--publish"]
    return a


def act_compute_series(ctx, rating, stage, shifts=None, publish=False):
    out = os.path.join(ctx.out, "series.csv")
    r = ctx.run([EXE] + _compute_args(rating, stage, shifts, publish) + ["-o", out], timeout=120)
    r["result"] = _cols(ctx.read(out), ["time_utc", "stage_ft", "discharge_cfs"]) if os.path.exists(out) else ""
    return r


def act_compare_published(ctx, rating, stage, published, shifts=None, publish=False, since=None):
    a = _compute_args(rating, stage, shifts, publish) + ["-o", os.path.join(ctx.out, "series.csv")]
    for p in published:
        a += ["--compare-with", p]
    if since:
        a += ["--since", since]
    return _both(ctx.run([EXE] + a, timeout=120))


def act_measurement_table(ctx, rating, measurements):
    r = ctx.run([EXE, "meas", "--rating", rating, "--meas", measurements, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_auto_shift(ctx, rating, measurements, shifts):
    copy = os.path.join(ctx.out, "shifts.txt")
    shutil.copy(shifts, copy)
    before = set(ctx.read(copy).splitlines())
    r = ctx.run([EXE, "meas", "--rating", rating, "--meas", measurements, "--auto-shift", "--shifts", copy])
    added = [ln for ln in ctx.read(copy).splitlines() if ln not in before]
    r["result"] = "\n".join(added) + "\n" + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_station_series(ctx, station, **kw):
    st = _station_copy(ctx, station)
    if kw.get("extra_shifts"):
        ctx.run([EXE, "station", st, "shift", "add", "--file", kw["extra_shifts"]])
    out = os.path.join(ctx.out, "series.csv")
    a = [EXE, "station", st, "compute", "--from", kw["from"], "--to", kw["to"], "-o", out]
    if kw.get("logger"):
        a += ["--logger"]
    r = ctx.run(a, timeout=120)
    r["result"] = _cols(ctx.read(out), ["time_utc", "stage_ft", "discharge_cfs"]) if os.path.exists(out) else ""
    return r


def act_station_measurements(ctx, station, log):
    st = _station_copy(ctx, station)
    r = ctx.run([EXE, "station", st, "meas", "--log", log, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_gh_correction(ctx, station, times):
    st = _station_copy(ctx, station)
    r = ctx.run([EXE, "station", st, "correction", "--csv"] + list(times))
    r["result"] = r.get("out") or ""
    return r


def act_approve_then_edit(ctx, station, approve_from, approve_to, by, shift_line, reopen_reason=None):
    st = _station_copy(ctx, station)
    ctx.run([EXE, "station", st, "approve", "--from", approve_from, "--to", approve_to, "--by", by])
    pre = ""
    if reopen_reason:
        o = ctx.run([EXE, "station", st, "reopen", "--from", approve_from, "--to", approve_to, "--by", by,
                     "--reason", reopen_reason])
        pre = (o.get("out") or "") + (o.get("err") or "")
    r = ctx.run([EXE, "station", st, "shift", "add", "--file", shift_line])
    log = ctx.run([EXE, "station", st, "approvals"])
    r["result"] = pre + (r.get("out") or "") + (r.get("err") or "") + (log.get("out") or "")
    return r


def act_export_exchange(ctx, station, **kw):
    st = _station_copy(ctx, station)
    if kw.get("extra_shifts"):
        ctx.run([EXE, "station", st, "shift", "add", "--file", kw["extra_shifts"]])
    ctx.run([EXE, "station", st, "approve", "--from", "2026-10-01", "--to", "2026-10-31", "--by", "RH"])
    out = os.path.join(ctx.out, "exchange.csv")
    r = ctx.run([EXE, "station", st, "exchange", "--from", kw["from"], "--to", kw["to"], "--logger", "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def _workspace(ctx, station, revise=False):
    st = _station_copy(ctx, station)
    ws = os.path.join(ctx.out, "ws")
    ctx.run([EXE, "ws", "init", ws])
    ctx.run([EXE, "ws", "import", ws, st, "--logger", "--shifts", os.path.join(st, "shifts_fall.txt")])
    ctx.run([EXE, "ws", "approve", ws, "CG-07", "--from", "2026-10-01", "--to", "2026-10-31", "--by", "RH"])
    if revise:
        ctx.run([EXE, "ws", "shift", "revise", ws, "CG-07", "--effective", "2026-10-28T10:40-07:00",
                 "--points", "0.70:0.02", "2.00:0.00", "--by", "RH", "--reason", "re-checked 28 Oct notes"])
    return ws


def act_workspace_series(ctx, station, revise=False, **kw):
    ws = _workspace(ctx, station, revise)
    out = os.path.join(ctx.out, "series.csv")
    r = ctx.run([EXE, "ws", "compute", ws, "CG-07", "--from", kw["from"], "--to", kw["to"], "-o", out], timeout=120)
    r["result"] = _cols(ctx.read(out), ["time_utc", "stage_ft", "discharge_cfs"]) if os.path.exists(out) else ""
    return r


def act_workspace_history(ctx, station):
    ws = _workspace(ctx, station, revise=True)
    return _both(ctx.run([EXE, "ws", "history", ws, "CG-07"]))


def act_workspace_locked_edit(ctx, station):
    ws = _workspace(ctx, station)
    return _both(ctx.run([EXE, "ws", "shift", "revise", ws, "CG-07", "--effective", "2026-10-06T11:00-07:00",
                          "--points", "0.70:0.04", "--by", "RH", "--reason", "test"]))


def act_sign_and_compute(ctx, rating, stage, shifts, sign=None):
    ws = os.path.join(ctx.out, "ws")
    ctx.run([EXE, "ws", "init", ws])
    ctx.run([EXE, "ws", "import-shifts", ws, shifts])
    if sign:
        ctx.run([EXE, "ws", "shift", "sign", ws, "--effective", sign, "--by", "RH", "--reason", "reviewed"])
    out = os.path.join(ctx.out, "series.csv")
    a = [EXE, "ws", "compute-ref", ws, "--rating", rating, "--publish", "-o", out]
    for s in stage:
        a += ["--stage", s]
    r = ctx.run(a, timeout=120)
    r["result"] = _cols(ctx.read(out), ["time_utc", "stage_ft", "discharge_cfs"]) if os.path.exists(out) else ""
    return r


def act_network_summary(ctx, network, edit=None):
    ws = os.path.join(ctx.out, "ws")
    ctx.run([EXE, "ws", "init", ws])
    r = ctx.run([EXE, "ws", "import-network", ws, network], timeout=380)
    s = ctx.run([EXE, "ws", "network", ws, "--summary", "--csv"], timeout=380)
    if edit:
        ctx.run([EXE, "ws", "shift", "add", ws, "--file", edit, "--by", "RH", "--reason", "Aug meas"], timeout=380)
        s = ctx.run([EXE, "ws", "network", ws, "--summary", "--csv"], timeout=380)
    s["result"] = s.get("out") or ""
    return s


def act_network_edit_report(ctx, network, edit):
    ws = os.path.join(ctx.out, "ws")
    ctx.run([EXE, "ws", "init", ws])
    ctx.run([EXE, "ws", "import-network", ws, network], timeout=380)
    ctx.run([EXE, "ws", "network", ws, "--summary", "--csv"], timeout=380)
    return _both(ctx.run([EXE, "ws", "shift", "add", ws, "--file", edit, "--by", "RH", "--reason", "Aug meas",
                          "--report"], timeout=380))


def act_review_snapshot(ctx, station, add_draft_from=None):
    ws = _workspace(ctx, station)
    a = [EXE, "review", "--workspace", ws, "CG-07", "--snapshot", "--size", "100x30"]
    if add_draft_from:
        a += ["--keys", f"m/{add_draft_from}\nd"]   # select the measurement, add draft (guess)
    return _both(ctx.run(a))
