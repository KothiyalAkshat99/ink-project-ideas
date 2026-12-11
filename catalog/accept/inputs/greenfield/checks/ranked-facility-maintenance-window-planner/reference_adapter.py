# Reference CLI adapter for shutdownboard, hand-written 2026-12-11 against the idea file's "Test surface"
# (`shutdownboard isolations|hours|earliest|order|board|plan|compare|impact|export`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. The CLI project is asked for CSV on stdout; the board is
# rendered by the Avalonia app through Avalonia.Headless (`board --dump` JSON, `board --render` PNG).
import json
import os
import re
import struct

BUILD = "dotnet build -c Release --nologo -v q"
EXE = ["dotnet", "run", "--no-build", "-c", "Release", "--project", "src/ShutdownBoard.Cli", "--"]
APP = ["dotnet", "run", "--no-build", "-c", "Release", "--project", "src/ShutdownBoard.App", "--"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _plan_args(workorders, production, crews, buffers, lock_job, lock_start, lock_crew):
    a = ["--workorders", workorders, "--production", production, "--crews", crews]
    if buffers:
        a += ["--buffers", buffers]
    if lock_job:
        a += ["--lock", f"{lock_job}@{lock_start}@{lock_crew}"]
    return a


def act_isolation_jobs(ctx, workorders, register):
    return _out(ctx.run(EXE + ["isolations", "--workorders", workorders, "--register", register, "--csv"]))


def act_area_hours(ctx, workorders):
    return _out(ctx.run(EXE + ["hours", "--workorders", workorders, "--csv"]))


def act_earliest(ctx, workorders):
    return _out(ctx.run(EXE + ["earliest", "--workorders", workorders, "--csv"]))


def act_earliest_rundown(ctx, workorders, production):
    return _out(ctx.run(EXE + ["earliest", "--workorders", workorders, "--production", production, "--csv"]))


def act_order_report(ctx, workorders):
    r = ctx.run(EXE + ["order", "--workorders", workorders])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _board(ctx, workorders, production, register):
    out = os.path.join(ctx.out, "board.json")
    r = ctx.run(APP + ["--headless", "--workorders", workorders, "--production", production, "--register", register,
                       "--dump", out])
    data = json.loads(ctx.read(out)) if os.path.exists(out) else {}
    return r, data


def act_board_bars(ctx, workorders, production, register):
    r, d = _board(ctx, workorders, production, register)
    rows = sorted((b.get("area", ""), b.get("job", ""), b.get("start", ""), b.get("finish", "")) for b in d.get("bars", []))
    r["result"] = "area,job,start,finish\n" + "".join(",".join(x) + "\n" for x in rows)
    return r


def act_board_isolations(ctx, workorders, production, register):
    r, d = _board(ctx, workorders, production, register)
    rows = [(s.get("isolation", ""), s.get("from", ""), s.get("to", "")) for s in d.get("isolations", [])]
    r["result"] = "isolation,from,to\n" + "".join(",".join(x) + "\n" for x in rows)
    return r


def act_board_png(ctx, workorders, production, register):
    out = os.path.join(ctx.out, "board.png")
    r = ctx.run(APP + ["--headless", "--workorders", workorders, "--production", production, "--register", register,
                       "--render", out])
    res = "missing"
    if os.path.exists(out):
        with open(out, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            res = "png %dx%d\n" % struct.unpack(">II", head[16:24])
    r["result"] = res
    return r


def act_plan(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew):
    return _out(ctx.run(EXE + ["plan", "--csv"] + _plan_args(workorders, production, crews, buffers, lock_job,
                                                             lock_start, lock_crew)))


def act_unresolved(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew):
    return _out(ctx.run(EXE + ["plan", "--unresolved", "--csv"] + _plan_args(workorders, production, crews, buffers,
                                                                             lock_job, lock_start, lock_crew)))


def act_compare(ctx, workorders, production, crews, buffers):
    return _out(ctx.run(EXE + ["compare", "--csv"] + _plan_args(workorders, production, crews, buffers, "", "", "")))


def _impact(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew, late_job, late_minutes, now,
            what):
    approved = os.path.join(ctx.out, "approved.json")
    ctx.run(EXE + ["plan", "--save", approved] + _plan_args(workorders, production, crews, buffers, lock_job,
                                                            lock_start, lock_crew))
    return _out(ctx.run(EXE + ["impact", "--plan", approved, "--late", f"{late_job}+{late_minutes}", "--now", now,
                               what, "--csv"]))


def act_late_impact(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew, late_job,
                    late_minutes, now):
    return _impact(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew, late_job, late_minutes,
                   now, "--affected")


def act_late_conflicts(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew, late_job,
                       late_minutes, now):
    return _impact(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew, late_job, late_minutes,
                   now, "--conflicts")


def act_export_project(ctx, workorders, production, crews, buffers, lock_job, lock_start, lock_crew):
    out = os.path.join(ctx.out, "plan.xml")
    r = ctx.run(EXE + ["export", "--mspdi", out] + _plan_args(workorders, production, crews, buffers, lock_job,
                                                              lock_start, lock_crew))
    rows = []
    if os.path.exists(out):
        x = re.sub(r"xmlns(:\w+)?=\"[^\"]*\"", "", ctx.read(out))
        for t in re.findall(r"<Task>(.*?)</Task>", x, re.S):
            name = re.search(r"<Name>(.*?)</Name>", t, re.S)
            m = re.search(r"WO-\d+", name.group(1)) if name else None
            st, fi = re.search(r"<Start>(.*?)</Start>", t), re.search(r"<Finish>(.*?)</Finish>", t)
            if m and st and fi:
                rows.append((m.group(0), st.group(1)[:16].replace("T", " "), fi.group(1)[:16].replace("T", " ")))
    r["result"] = "job,start,finish\n" + "".join(",".join(x) + "\n" for x in sorted(rows))
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--nologo"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
