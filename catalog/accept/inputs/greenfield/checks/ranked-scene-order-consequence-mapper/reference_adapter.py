# Reference CLI adapter for loreledger (ranked-scene-order-consequence-mapper), written by hand against the PLANNED
# test surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import glob
import os
import shutil

BUILD = "dotnet build LoreLedger.sln -c Release --source vendor/nuget"
BIN = ["dotnet", "src/LoreLedger.Cli/bin/Release/net8.0/LoreLedger.Cli.dll"]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def act_lore_task(ctx, task, dialogue=None, facts=None, plan=None, other=None, route=None, edit=None, options=None):
    if task == "run_tests":
        return ctx.run(["dotnet", "test", "LoreLedger.sln", "--no-restore"])
    work = os.path.join(ctx.out, "dialogue")
    shutil.rmtree(work, ignore_errors=True)
    for d in dialogue or []:
        shutil.copytree(d, work, dirs_exist_ok=True)
    base = BIN + [task if task not in ("gui_dump", "gui_png", "lock_reload") else "plan", "--dialogue", work]
    if facts:
        base += ["--facts", facts]
    if plan:
        base += ["--plan", plan]
    if route:
        base += ["--route", route]
    if task in ("reorder", "diff"):
        return ctx.run(BIN + [task, "--dialogue", work, plan, other] + _opts(options))
    if task == "gui_dump":
        return ctx.run(BIN + ["window", "--dialogue", work, "--plan", plan, "--headless", "--dump-grid", "-"])
    if task == "gui_png":
        return ctx.run(BIN + ["window", "--dialogue", work, "--plan", plan, "--headless", "--png",
                              os.path.join(ctx.out, "grid.png")])
    if task == "report":
        out = os.path.join(ctx.out, "report")
        run = ctx.run(BIN + ["report", "--dialogue", work, "--plan", plan, "--out", out])
        files = sorted(glob.glob(os.path.join(out, "*")))
        run["result"] = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in files if os.path.isfile(f))
        return run
    if task == "lock_reload":
        lock = os.path.join(ctx.out, "plan.lock")
        ctx.run(BIN + ["lock", "--dialogue", work, "--plan", plan, "--out", lock])
        if edit:
            with open(os.path.join(work, edit), "a", encoding="utf-8") as f:
                f.write("\n")
            p = os.path.join(work, edit)
            txt = open(p, encoding="utf-8").read().replace("Look at the splinters.", "Look at these splinters.")
            open(p, "w", encoding="utf-8").write(txt)
        return ctx.run(BIN + ["reload", "--dialogue", work, lock])
    return ctx.run(base + _opts(options))


UNSUPPORTED = {}
