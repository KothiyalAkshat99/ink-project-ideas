# Reference CLI adapter for retainrule, hand-written 2026-12-12 against the idea file's "Test surface"
# (`retainrule schedule check|diff|at`, `classify`, `load`, `propose`, `approve`, `dispose`, `hold add|release|report`,
# `trigger set`, `queue`, `confirm`, `age`, `explain`; every command takes --today and --workspace).
# No build exists yet: a worked example for the check_adapter LLM; every flag and path is a GUESS.
import os
import shutil

BUILD = "dotnet build -c Release --source ./packages"
EXE = ["dotnet", "src/RetainRule.Cli/bin/Release/net8.0/retainrule.dll"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _ws(ctx, project, extra_revision=None):
    ws = os.path.join(ctx.out, "ws")
    if os.path.exists(ws):
        shutil.rmtree(ws)
    shutil.copytree(project, ws)
    if extra_revision:
        shutil.copy(extra_revision, os.path.join(ws, "schedule", os.path.basename(extra_revision)))
    return ws


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_schedule_check(ctx, schedule):
    return _out(ctx.run(EXE + ["schedule", "check", schedule]))


def act_schedule_diff(ctx, old, new):
    return _out(ctx.run(EXE + ["schedule", "diff", old, new]))


def act_schedule_at(ctx, schedule, date):
    return _out(ctx.run(EXE + ["schedule", "at", date, "--schedule", schedule]))


def act_classify(ctx, project, exports, show):
    ws = _ws(ctx, project)
    args = []
    for e in exports:
        system, path = e.split("=", 1)
        args += ["--export", f"{system}={os.path.join(ws, path)}"]
    r = ctx.run(EXE + ["classify", "--workspace", ws, "--out", os.path.join(ws, "out")] + args)
    if r["rc"] != 0:
        return r
    name = "classification.csv" if show == "classification" else "unclassified.txt"
    r["result"] = ctx.read(os.path.join(ws, "out", name))
    return r


STEP = {
    "load": lambda a: ["load", a[0], a[1]],
    "propose": lambda a: ["propose", a[0]],
    "approve": lambda a: ["approve", a[0], "--role", a[1], "--name", " ".join(a[2:])],
    "dispose": lambda a: ["dispose", a[0]],
    "dispose-delete": lambda a: ["dispose", a[0], "--delete"],
    "hold-add": lambda a: ["hold", "add", a[0], f"--{a[1]}", a[2], "--reason", " ".join(a[3:])],
    "hold-release": lambda a: ["hold", "release", a[0], "--reason", " ".join(a[1:])],
    "trigger-set": lambda a: ["trigger", "set", a[0], a[1], a[2], a[3], "--note", " ".join(a[4:])],
    "confirm": lambda a: ["confirm", a[0]],
    "age": lambda a: ["age"],
}


def _script(ctx, ws, script, share_delete):
    log, today = [], None
    for line in ctx.read(script).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        today, verb, rest = parts[0], parts[1], parts[2:]
        argv = STEP[verb](rest)
        if verb == "dispose" and share_delete:
            argv += ["--delete", "--share-root", os.path.join(ws, "share-testcopy")]
        r = ctx.run(EXE + argv + ["--workspace", ws, "--today", today])
        log.append((r.get("out") or "") + (r.get("err") or ""))
    return "".join(log), today


def _show(ctx, ws, show, log, today):
    r = {"rc": 0, "out": "", "err": ""}
    if show.startswith("proposal:"):
        p = os.path.join(ws, "proposals", show[9:] + ".csv")
        r["result"] = ctx.read(p) if os.path.exists(p) else ""
    elif show == "queue":
        r["result"] = ctx.read(os.path.join(ws, "queue", "trigger-needed.csv"))
    elif show.startswith("manifest:"):
        p = os.path.join(ws, "manifests", show[9:] + ".csv")
        r["result"] = ctx.read(p) if os.path.exists(p) else ""
    elif show.startswith("certificate:"):
        p = os.path.join(ws, "certificates", show[12:] + ".txt")
        r["result"] = ctx.read(p) if os.path.exists(p) else ""
    elif show == "ageing":
        r["result"] = ctx.read(os.path.join(ws, "reports", "ageing.txt"))
    elif show.startswith("approvals:"):
        r = _out(ctx.run(EXE + ["approvals", show[10:], "--workspace", ws]))
    elif show == "holds":
        r = _out(ctx.run(EXE + ["hold", "report", "--workspace", ws, "--today", today]))
    elif show.startswith("explain:"):
        system, key = show[8:].split(":", 1)
        r = _out(ctx.run(EXE + ["explain", system, key, "--json", "--workspace", ws, "--today", today]))
    elif show.startswith("explain-sample:"):
        r = _out(ctx.run(EXE + ["explain", "--sample", os.path.join(ws, show[15:]), "--json", "--workspace", ws,
                                "--today", today]))
    elif show == "share":
        root = os.path.join(ws, "share-testcopy")
        keep = []
        for d, _, fs in os.walk(root):
            if fs:
                keep.append(os.path.relpath(d, root))
        r["result"] = "\n".join(sorted(keep)) + "\n"
        r["out"] = log
    elif show == "output":
        r["result"] = log
    else:
        r = {"rc": 2, "out": "", "err": f"unsupported show {show}"}
    return r


def act_run_script(ctx, project, script, show, extra_revision=None):
    ws = _ws(ctx, project, extra_revision)
    log, today = _script(ctx, ws, script, share_delete=False)
    return _show(ctx, ws, show, log, today)


def act_dispose_on_share(ctx, project, script, show):
    ws = _ws(ctx, project)
    log, today = _script(ctx, ws, script, share_delete=True)
    return _show(ctx, ws, show, log, today)
