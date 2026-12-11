# Reference CLI adapter for payitem (ranked-civic-works-project-evidence-register), written by hand against the
# PLANNED test surface in the idea file (no build exists in the green-field fork). A worked example for the
# check_adapter LLM; every command spelling after s1 is a GUESS (marked).
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import json
import os
import struct
import zlib

BUILD = "dotnet build Payitem.sln -c Release --source vendor/nuget"
CLI = ["dotnet", "Payitem.Cli/bin/Release/net8.0/payitem.dll"]
APP = ["dotnet", "Payitem.App/bin/Release/net8.0/payitem-app.dll"]                      # GUESS (s4)
CMD = {"bid": ["bid"], "import": ["import"], "installed": ["installed"], "estimate": ["estimate"],
       "compare_estimate": ["compare-estimate"], "contract": ["contract"], "flags": ["flags"], "credit": ["credit"],
       "statement": ["statement"], "conflicts": ["conflicts"], "decisions": ["decisions"], "audit": ["audit"],
       "overrun": ["overrun"], "old_import": ["import-file"]}                           # GUESS after s1


def smoke(ctx):
    return ctx.run(CLI + ["--help"])


def _flags(options):
    out = []
    for k, v in (options or {}).items():
        if k == "number":
            continue
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def _setup(ctx, db, bid, steps):
    base = CLI + ["--db", db]                                                           # GUESS: --db from s5
    ctx.run(base + ["bid", bid, "--load"])
    for st in steps or []:
        if "import" in st:
            ctx.run(base + ["import", st["import"]])
        elif "paid_from_workbook" in st:
            ctx.run(base + ["estimate", "record-paid", st["paid_from_workbook"]])
        elif "apply_cos" in st:
            ctx.run(base + ["co", "apply", st["apply_cos"]])
        elif "pay_estimate" in st:
            ctx.run(base + ["estimate", str(st["pay_estimate"]), "--mark-paid"])
        elif "subcontractors" in st:
            ctx.run(base + ["subs", "load", st["subcontractors"]])
        elif "resolve" in st:
            r = st["resolve"]
            ctx.run(base + ["resolve", "--keep", r["keep"], "--drop", r["drop"], "--reason", r["reason"]])
    return base


def act_pay_task(ctx, task, bid, options=None, files=None, setup=None):
    db = os.path.join(ctx.out, "contract.db")
    if os.path.exists(db):
        os.remove(db)
    if task == "run_tests":
        return ctx.run(["dotnet", "test", "Payitem.sln", "--no-restore"])
    base = _setup(ctx, db, bid, setup)
    if task == "bid":
        return ctx.run(CLI + ["bid", bid] + _flags(options))
    num = [str(options["number"])] if options and "number" in options else []
    if task == "audit":
        out = os.path.join(ctx.out, "audit")
        run = ctx.run(base + ["audit", out])
        text = []
        for root, _, names in os.walk(out):
            for n in sorted(names):
                p = os.path.join(root, n)
                text.append(f"== {os.path.relpath(p, out)}\n" + open(p, encoding="utf-8", errors="replace").read())
        run["result"] = "\n".join(text)
        return run
    return ctx.run(base + CMD[task] + num + list(files or []) + _flags(options))


def _png_info(path):
    with open(path, "rb") as f:
        data = f.read()
    w, h = struct.unpack(">II", data[16:24])
    idat = b"".join(data[i + 8:i + 8 + struct.unpack(">I", data[i:i + 4])[0]]
                    for i in range(8, len(data)) if data[i + 4:i + 8] == b"IDAT")
    raw = zlib.decompress(idat)
    return w, h, len(set(raw[1:4096 * 4:4]))      # rough distinct-value count from the first rows


def act_gui_view(ctx, bid, search=None, item=None, import_dir=None, setup=None):
    db = os.path.join(ctx.out, "contract.db")
    _setup(ctx, db, bid, setup)
    state, png = os.path.join(ctx.out, "state.json"), os.path.join(ctx.out, "window.png")
    args = APP + ["--db", db, "--headless", "--dump-state", state, "--screenshot", png]
    if search:
        args += ["--search", search]
    if item:
        args += ["--item", item]
    if import_dir:
        args += ["--import", import_dir]
    run = ctx.run(args)
    body = open(state, encoding="utf-8").read() if os.path.exists(state) else ""
    if os.path.exists(png):
        w, h, n = _png_info(png)
        body += f"\npng {w}x{h} colours {n}"
    run["result"] = body
    return run


UNSUPPORTED = {}
