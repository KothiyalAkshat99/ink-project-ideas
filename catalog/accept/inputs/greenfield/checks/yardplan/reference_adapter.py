# Reference CLI adapter for yardplan, hand-written 2026-12-12 against the idea file's "Test surface"
# (`yardplan rebuild|check|where|plan|view|moves|move|preadvice|whatif|occupancy|night|history|migrate`). No build
# exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. The bay view is FTXUI; its
# `view --print` mode renders one screen to stdout without a terminal. Counting lines (placed/digs/moves) only
# reshapes the product's own plan file.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = "./build/yardplan"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _base(start, events, layout, at=None, power=None, policy=None):
    a = ["--start", start, "--layout", layout]
    for e in events or []:
        a += ["--events", e]
    if at:
        a += ["--at", at]
    if power:
        a += ["--power", power]
    if policy:
        a += ["--policy", policy]
    return a


def _files(flag, paths):
    a = []
    for p in paths or []:
        a += [flag, p]
    return a


def _two_cols(text):
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    out = ["slot,container"]
    for ln in lines[1:]:
        cells = ln.split(";")
        out.append(cells[0] + "," + cells[1])
    return "\n".join(out) + "\n"


def act_yard_state(ctx, start, events, layout, at=None, power=None):
    snap = os.path.join(ctx.out, "yard_snapshot.csv")
    r = ctx.run([EXE, "rebuild"] + _base(start, events, layout, at, power) + ["--save", snap], timeout=300)
    r["result"] = _two_cols(ctx.read(snap)) if os.path.exists(snap) else (r.get("err") or "")
    return r


def act_rule_check(ctx, start, events, layout, at=None, power=None, policy=None, static=False):
    out = os.path.join(ctx.out, "violations.csv")
    a = [EXE, "check"] + _base(start, events, layout, at, power, policy) + ["--csv", out]
    if static:
        a += ["--static"]
    r = ctx.run(a, timeout=300)
    if os.path.exists(out):
        rows = [ln.split(";") for ln in ctx.read(out).splitlines() if ln.strip()]
        r["result"] = "container,slot,rule\n" + "".join(f"{x[1]},{x[2]},{x[3]}\n" for x in rows[1:])
    else:
        _both(r)
    return r


def act_import_report(ctx, start, events, layout):
    return _both(ctx.run([EXE, "rebuild"] + _base(start, events, layout) + ["--report"]))


def act_where_is(ctx, start, events, layout, container, at=None, preadvice=None, wagonlists=None):
    a = [EXE, "where", container] + _base(start, events, layout, at)
    a += _files("--preadvice", preadvice) + _files("--wagonlist", wagonlists)
    return _both(ctx.run(a))


def act_snapshot_roundtrip(ctx, start, events, layout, container):
    snap = os.path.join(ctx.out, "yard_2027-01-31_2359.csv")
    ctx.run([EXE, "rebuild"] + _base(start, events, layout) + ["--save", snap])
    r = ctx.run([EXE, "where", container, "--start", snap, "--layout", layout])
    r["result"] = (ctx.read(snap) if os.path.exists(snap) else "") + "\n---\n" + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_plan_replay(ctx, start, events, layout, **kw):
    plan = os.path.join(ctx.out, "plan.csv")
    a = [EXE, "plan"] + _base(start, events, layout, None, kw.get("power"), kw.get("policy"))
    a += ["--from", kw["from"], "--to", kw["to"], "-o", plan]
    a += _files("--preadvice", kw.get("preadvice")) + _files("--wagonlist", kw.get("wagonlists"))
    if kw.get("first_free"):
        a += ["--first-free"]
    r = ctx.run(a, timeout=600)
    if kw.get("report") == "violations":
        out = os.path.join(ctx.out, "plan_violations.csv")
        c = ctx.run([EXE, "check", "--plan", plan, "--csv", out] + _base(start, events, layout, kw["from"],
                                                                          kw.get("power"), kw.get("policy")))
        rows = [ln.split(";") for ln in ctx.read(out).splitlines() if ln.strip()] if os.path.exists(out) else []
        c["result"] = "container,slot,rule\n" + "".join(f"{x[1]},{x[2]},{x[3]}\n" for x in rows[1:])
        return c
    rows = [ln.split(";") for ln in ctx.read(plan).splitlines()[1:]] if os.path.exists(plan) else []
    placed = sum(1 for x in rows if len(x) > 1 and x[1] in ("GATE_IN", "RAIL_IN", "PLACE"))
    digs = sum(1 for x in rows if len(x) > 1 and x[1] == "MOVE")
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + f"placed: {placed}\ndigs: {digs}\n"
    return r


def act_bay_view(ctx, start, events, layout, at, bay):
    return _both(ctx.run([EXE, "view", "--print", "--bay", bay] + _base(start, events, layout, at)))


def act_next_moves(ctx, start, events, layout, at, joblist):
    r = ctx.run([EXE, "moves", joblist] + _base(start, events, layout, at))
    digs = sum(1 for ln in (r.get("out") or "").splitlines() if ";DIG;" in ln)
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + f"digs: {digs}\n"
    return r


def act_manual_move(ctx, start, events, layout, at, container, to, user=None):
    snap = os.path.join(ctx.out, "yard.csv")
    ctx.run([EXE, "rebuild"] + _base(start, events, layout, at) + ["--save", snap])
    a = [EXE, "move", container, to, "--state", snap, "--layout", layout] + (["--user", user] if user else [])
    m = ctx.run(a)
    w = ctx.run([EXE, "where", container, "--start", snap, "--layout", layout])
    m["result"] = (m.get("out") or "") + (m.get("err") or "") + (w.get("out") or "")
    return m


def act_preadvice_report(ctx, start, events, layout, at, preadvice, wagonlists):
    a = [EXE, "preadvice"] + _base(start, events, layout, at) + _files("--preadvice", preadvice)
    return _both(ctx.run(a + _files("--wagonlist", wagonlists)))


def act_whatif(ctx, start, events, layout, scenario, **kw):
    a = [EXE, "whatif", scenario] + _base(start, events, layout) + ["--from", kw["from"], "--to", kw["to"]]
    a += _files("--preadvice", kw.get("preadvice")) + _files("--wagonlist", kw.get("wagonlists"))
    return _both(ctx.run(a, timeout=600))


def act_occupancy_report(ctx, start, events, layout, **kw):
    r = ctx.run([EXE, "occupancy", "--csv"] + _base(start, events, layout) + ["--from", kw["from"], "--to", kw["to"]],
                timeout=300)
    r["result"] = r.get("out") or ""
    return r


def act_night_plan(ctx, start, layout, at, preadvice, events=None, wagonlists=None, budget=None):
    a = [EXE, "night"] + _base(start, events, layout, at) + _files("--preadvice", preadvice)
    a += _files("--wagonlist", wagonlists) + (["--max-moves", str(budget)] if budget else [])
    r = ctx.run(a, timeout=600)
    out = r.get("out") or ""
    moves = sum(1 for ln in out.splitlines() if ln.startswith("MOVE "))
    before = after = ""
    for ln in out.splitlines():
        if ln.lower().startswith("digs tomorrow before"):
            before = ln.split(":")[-1].strip()
        if ln.lower().startswith("digs tomorrow after"):
            after = ln.split(":")[-1].strip()
    r["result"] = out + (r.get("err") or "") + f"moves: {moves}\nbefore: {before}\nafter: {after}\n"
    return r


def act_state_history(ctx, start, events, layout, steps, container):
    st = os.path.join(ctx.out, "yardstate")
    ctx.run([EXE, "rebuild"] + _base(start, events, layout) + ["--state-dir", st])
    for s in steps:
        if "move" in s:
            c, slot, user = s["move"]
            ctx.run([EXE, "move", c, slot, "--state-dir", st, "--user", user, "--layout", layout])
        elif s.get("undo"):
            ctx.run([EXE, "undo", "--state-dir", st, "--layout", layout])
        elif "cut_tail_bytes" in s:
            log = os.path.join(st, "yard.log")
            ctx.run(["truncate", "-s", f"-{int(s['cut_tail_bytes'])}", log])
    o = ctx.run([EXE, "open", "--state-dir", st, "--layout", layout])
    w = ctx.run([EXE, "history", container, "--state-dir", st, "--layout", layout])
    w["result"] = (o.get("out") or "") + (o.get("err") or "") + (w.get("out") or "") + (w.get("err") or "")
    return w


def act_migrate_saves(ctx, dir, layout, at):
    st = os.path.join(ctx.out, "yardstate")
    ctx.run([EXE, "migrate", dir, "--state-dir", st, "--layout", layout], timeout=300)
    snap = os.path.join(ctx.out, "at.csv")
    r = ctx.run([EXE, "rebuild", "--state-dir", st, "--layout", layout, "--at", at, "--save", snap])
    r["result"] = _two_cols(ctx.read(snap)) if os.path.exists(snap) else (r.get("err") or "")
    return r


def act_run_tests(ctx):
    b = ctx.run(["sh", "-c", BUILD], timeout=900)
    if b["rc"] != 0:
        return _both(b)
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=900))
