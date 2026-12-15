# Reference CLI adapter for chromqc, hand-written 2026-12-12 against the idea file's "Test surface"
# (`chromqc peaks|method add|identify|process|edit|review|approve|report|trend|refset`, every command with --db and
# --today). No build exists yet: a worked example for the check_adapter LLM; every flag and output path is a GUESS.
import os
import shutil

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4"
EXE = ["build/chromqc"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    return ws, os.path.join(ws, "chromqc.db")


def _path(ctx, ws, p):
    if p.startswith("check_inputs:"):
        src = os.path.join(ctx.assets, "check_inputs", p.split(":", 1)[1])
        dst = os.path.join(ws, "_ci", p.split(":", 1)[1])
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copyfile(src, dst)
        return dst
    return os.path.join(ws, p)


def _script(ctx, ws, db, script, blank_sub=False):
    log = []
    for line in ctx.read(script).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split()
        day, step, a = p[0], p[1], p[2:]
        if step == "method":
            argv = ["method", "add", _path(ctx, ws, a[0])]
        elif step == "identify":
            argv = ["identify", _path(ctx, ws, a[0]), "--method", a[1]]
        elif step == "process":
            argv = ["process", _path(ctx, ws, a[0]), "--analyst", a[1]] + (["--blank-subtract"] if blank_sub else [])
        elif step == "edit":
            argv = ["edit", a[0], a[1], a[2], "--start", a[3], "--end", a[4], "--user", a[5], "--reason", " ".join(a[6:])]
        elif step in ("review", "approve"):
            argv = [step, a[0], "--user", a[1]]
        elif step == "trend":
            argv = ["trend", a[0], "--out", os.path.join(ws, "out")]
        r = ctx.run(EXE + argv + ["--db", db, "--today", day, "--out", os.path.join(ws, "out")])
        log.append((r.get("out") or "") + (r.get("err") or ""))
    return "".join(log)


def _show(ctx, ws, db, show, log):
    kind, _, arg = show.partition(":")
    files = {"results": f"{arg}/results.csv", "checks": f"{arg}/checks.csv", "calibration": f"{arg}/calibration.csv",
             "suitability": f"{arg}/suitability.csv", "blanks": f"{arg}/blanks.csv", "trend": f"trend-{arg}.csv",
             "warnings": f"warnings-{arg}.txt"}
    if kind == "output":
        return {"rc": 0, "out": "", "err": "", "result": log}
    if kind in ("audit", "status"):
        r = ctx.run(EXE + [kind, arg, "--db", db])
        r["result"] = r.get("out") or ""
        return r
    p = os.path.join(ws, "out", files[kind])
    return {"rc": 0, "out": "", "err": "", "result": ctx.read(p) if os.path.exists(p) else ""}


def act_peaks(ctx, project, file):
    r = ctx.run(EXE + ["peaks", file if os.path.isabs(file) else os.path.join(project, file)])
    r["result"] = r.get("out") or ""
    return r


def act_run_script(ctx, project, script, show):
    ws, db = _ws(ctx, project)
    return _show(ctx, ws, db, show, _script(ctx, ws, db, script))


def act_run_with_blank_subtraction(ctx, project, script, show):
    ws, db = _ws(ctx, project)
    return _show(ctx, ws, db, show, _script(ctx, ws, db, script, blank_sub=True))


def act_reference_values(ctx, project, dir, method):
    ws, db = _ws(ctx, project)
    ctx.run(EXE + ["method", "add", os.path.join(ws, "methods", "VITB-UV.v1.txt"), "--db", db, "--today", "2026-03-02"])
    d = os.path.join(ctx.assets, dir) if dir.startswith("check_inputs") else os.path.join(ws, dir)
    r = ctx.run(EXE + ["refset", d, "--method", method, "--db", db, "--today", "2026-03-02"])
    r["result"] = r.get("out") or ""
    return r
