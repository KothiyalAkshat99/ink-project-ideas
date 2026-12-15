# Reference CLI adapter for msqueue, hand-written 2026-12-12 against the idea file's "Test surface"
# (`msqueue check|plan|export|whatif|intake|update|status|qc-audit|migrate-bookings|history`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. Output files and the queue folder go to ctx.out.
import os
import shutil

BUILD = ".venv/bin/python -m pytest -q -x --co"
EXE = [".venv/bin/python", "-m", "msqueue"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _facility(ctx, instruments, methods, changeover=None, groups=None, extra_instruments=None, notify=None):
    """msqueue reads a facility folder; build one from the files the check hands over."""
    fac = os.path.join(ctx.out, "facility")
    os.makedirs(os.path.join(fac, "instruments.d"), exist_ok=True)
    shutil.copy(instruments, os.path.join(fac, "instruments.toml"))
    shutil.copy(methods, os.path.join(fac, "methods.csv"))
    for src, name in ((changeover, "changeover.toml"), (groups, "groups.toml"), (notify, "notify.toml")):
        if src:
            shutil.copy(src, os.path.join(fac, name))
    if extra_instruments:
        shutil.copy(extra_instruments, os.path.join(fac, "instruments.d", os.path.basename(extra_instruments)))
    return ["--facility", fac]


def _plan_args(intakes, instrument, start, strategy=None, improve=None):
    a = ["plan", instrument, "--start", start, "--csv"]
    for f in intakes:
        a += ["--intake", f]
    if strategy == "fifo":
        a += ["--strategy", "fifo"]
    elif strategy:
        a += ["--strategy", strategy]
    if improve:
        a += ["--improve"]
    return a


def act_check_intake(ctx, intake, instruments, methods):
    return _both(ctx.run(EXE + _facility(ctx, instruments, methods) + ["check", intake]))


def act_plan_runs(ctx, intakes, instrument, start, instruments, methods, changeover=None, groups=None,
                  extra_instruments=None, strategy=None, improve=None):
    fac = _facility(ctx, instruments, methods, changeover, groups, extra_instruments)
    r = ctx.run(EXE + fac + _plan_args(intakes, instrument, start, strategy, improve), timeout=120)
    if r["rc"] != 0:
        return _both(r)
    r["result"] = r.get("out") or ""
    return r


def act_plan_with_bookings(ctx, intakes, instrument, start, instruments, methods, changeover, bookings):
    fac = _facility(ctx, instruments, methods, changeover)
    r = ctx.run(EXE + fac + _plan_args(intakes, instrument, start) + ["--bookings", bookings])
    if r["rc"] != 0:
        return _both(r)
    r["result"] = r.get("out") or ""
    return r


def act_plan_metric(ctx, intakes, instrument, start, instruments, methods, metric, changeover=None, groups=None,
                    improve=None):
    fac = _facility(ctx, instruments, methods, changeover, groups)
    args = [a for a in _plan_args(intakes, instrument, start, None, improve) if a != "--csv"] + ["--summary"]
    r = ctx.run(EXE + fac + args, timeout=120)
    # summary lines look like "changeover_min: 140" (guess); keep only the asked metric's line
    lines = [ln for ln in (r.get("out") or "").splitlines() if ln.strip().lower().startswith(metric)]
    r["result"] = lines[0].split(":", 1)[1].strip() if lines else (r.get("out") or "")
    return r


def act_export_sequence(ctx, intakes, instrument, start, instruments, methods, changeover=None, groups=None,
                        extra_instruments=None, strategy=None):
    fac = _facility(ctx, instruments, methods, changeover, groups, extra_instruments)
    out = os.path.join(ctx.out, "sequence.csv")
    args = ["export"] + _plan_args(intakes, instrument, start, strategy)[1:]
    r = ctx.run(EXE + fac + [a for a in args if a != "--csv"] + ["-o", out])
    if r["rc"] != 0 or not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_whatif(ctx, intakes, extra, instrument, start, instruments, methods, changeover, groups):
    fac = _facility(ctx, instruments, methods, changeover, groups)
    args = ["whatif", instrument, "--start", start, "--add", extra, "--csv"]
    for f in intakes:
        args += ["--intake", f]
    r = ctx.run(EXE + fac + args)
    r["result"] = r.get("out") or ""
    return r


def _replay(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups=None, notify=None,
            repeat_last_update=None):
    fac = _facility(ctx, instruments, methods, changeover, groups, None, notify)
    state = ["--state", os.path.join(ctx.out, "queue")]
    base = EXE + fac + state
    for f in intakes:
        r = ctx.run(base + ["intake", "add", f])
        if r["rc"] != 0:
            return base, r
    r = None
    for c in cycles:
        r = ctx.run(base + ["plan", instrument, "--start", c["start"], "--commit"])
        if r["rc"] != 0:
            return base, r
        upd = ["update", c["log"]] + (["--qc", c["qc"]] if c.get("qc") else [])
        r = ctx.run(base + upd)
        if r["rc"] != 0:
            return base, r
    if repeat_last_update and cycles:
        c = cycles[-1]
        r = ctx.run(base + ["update", c["log"]] + (["--qc", c["qc"]] if c.get("qc") else []))
    return base, r


def act_queue_status(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups=None,
                     repeat_last_update=None):
    base, r = _replay(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups,
                      repeat_last_update=repeat_last_update)
    if r is not None and r["rc"] != 0:
        return _both(r)
    s = ctx.run(base + ["status", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_queue_plan(ctx, intakes, instrument, cycles, next_start, instruments, methods, changeover, groups=None):
    base, r = _replay(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups)
    if r is not None and r["rc"] != 0:
        return _both(r)
    p = ctx.run(base + ["plan", instrument, "--start", next_start, "--csv"])
    p["result"] = p.get("out") or ""
    return p


def act_queue_messages(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups=None,
                       notify=None, repeat_last_update=None):
    base, r = _replay(ctx, intakes, instrument, cycles, instruments, methods, changeover, groups, notify,
                      repeat_last_update)
    parts = []
    outbox = os.path.join(ctx.out, "queue", "outbox")
    if os.path.isdir(outbox):
        for name in sorted(os.listdir(outbox)):
            parts.append("== " + name + "\n" + ctx.read(os.path.join(outbox, name)))
    status = os.path.join(ctx.out, "queue", "status", "msqueue_status.csv")
    if os.path.exists(status):
        parts.append("== status file\n" + ctx.read(status))
    out = (r or {}).get("out") or ""
    err = (r or {}).get("err") or ""
    r = r or {"rc": 0, "out": "", "err": ""}
    r["result"] = "\n".join(parts) + "\n" + out + err
    return r


def act_qc_audit(ctx, log, qc, instruments, methods):
    fac = _facility(ctx, instruments, methods)
    r = ctx.run(EXE + fac + ["qc-audit", log, "--qc", qc, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_migrate_then_plan(ctx, intakes, bookings, as_of, instrument, start, instruments, methods, changeover,
                          groups, twice=None):
    fac = _facility(ctx, instruments, methods, changeover, groups)
    base = EXE + fac + ["--state", os.path.join(ctx.out, "queue")]
    for f in intakes:
        ctx.run(base + ["intake", "add", f])
    for _ in range(2 if twice else 1):
        m = ctx.run(base + ["migrate-bookings", bookings, "--as-of", as_of])
        if m["rc"] != 0:
            return _both(m)
    p = ctx.run(base + ["plan", instrument, "--start", start, "--csv"])
    p["result"] = p.get("out") or ""
    return p


def act_migrate_report(ctx, bookings, as_of, instruments, methods):
    fac = _facility(ctx, instruments, methods)
    base = EXE + fac + ["--state", os.path.join(ctx.out, "queue")]
    m = ctx.run(base + ["migrate-bookings", bookings, "--as-of", as_of])
    h = ctx.run(base + ["history"])
    m["result"] = (m.get("out") or "") + (m.get("err") or "") + (h.get("out") or "") + (h.get("err") or "")
    return m
