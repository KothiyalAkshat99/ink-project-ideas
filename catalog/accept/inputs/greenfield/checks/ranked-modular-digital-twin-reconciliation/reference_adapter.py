# Reference CLI adapter for linetwin (ranked-modular-digital-twin-reconciliation), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: linetwin path LOG --orders MES --part ID | summary LOG --orders MES | simulate LINE --orders MES
#   [--at HH:MM:SS] [--set ST=SEC] [--fit LOG...] [--seed N] [--revision R] | compare LINE --orders MES --log LOG [--align]
#   | align LOG --orders MES | whatif LINE --orders MES --station ST --cycle S | fit LOG... |
#   predict --fit LOG... --orders MES --actual LOG --line LINE | rev list|show|replay | export LINE --orders MES --log LOG --out DIR
import glob
import os

BUILD = "dotnet build -c Release --nologo"
EXE = ["dotnet", "src/LineTwin.Cli/bin/Release/net8.0/linetwin.dll"]
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": "packages"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_part_path(ctx, log, orders, part):
    return _both(ctx.run(EXE + ["path", log, "--orders", orders, "--part", part], env=ENV))


def act_day_summary(ctx, log, orders):
    return _both(ctx.run(EXE + ["summary", log, "--orders", orders], env=ENV))


def act_simulate(ctx, line, orders, at=None, override=None, fitted_from=None, seed=None, revision=None):
    a = EXE + ["simulate", line, "--orders", orders]
    a += (["--at", at] if at else []) + (["--seed", str(seed)] if seed is not None else [])
    for k, v in (override or {}).items():
        a += ["--set", "%s=%s" % (k, v)]
    for f in fitted_from or []:
        a += ["--fit", f]
    a += (["--revision", revision] if revision else [])
    return _both(ctx.run(a, env=ENV))


def act_compare_day(ctx, line, orders, log, align=False):
    a = EXE + ["compare", line, "--orders", orders, "--log", log, "--csv", os.path.join(ctx.out, "residuals.csv")]
    return _both(ctx.run(a + (["--align"] if align else []), env=ENV))


def act_align_clocks(ctx, log, orders):
    return _both(ctx.run(EXE + ["align", log, "--orders", orders], env=ENV))


def act_what_if(ctx, line, orders, station, cycle_s):
    return _both(ctx.run(EXE + ["whatif", line, "--orders", orders, "--station", station, "--cycle", str(cycle_s)], env=ENV))


def act_fit_stations(ctx, logs):
    return _both(ctx.run(EXE + ["fit"] + list(logs), env=ENV))


def act_predict_day(ctx, fit_logs, orders, actual_log, line):
    a = EXE + ["predict", "--line", line, "--orders", orders, "--actual", actual_log]
    for f in fit_logs:
        a += ["--fit", f]
    return _both(ctx.run(a, env=ENV, timeout=600))


def act_revisions(ctx, line, orders, step, revision=None):
    a = EXE + ["rev", step] + ([revision] if revision else []) + ["--line", line, "--orders", orders]
    return _both(ctx.run(a, env=ENV))


def act_export_pack(ctx, line, orders, log):
    out = os.path.join(ctx.out, "pack")
    r = _both(ctx.run(EXE + ["export", line, "--orders", orders, "--log", log, "--out", out], env=ENV))
    for f in sorted(glob.glob(os.path.join(out, "**", "*"), recursive=True)):
        if f.endswith((".md", ".csv", ".txt")) and os.path.isfile(f):
            r["result"] += "\n" + ctx.read(f)
    r["result"] += "\n" + "\n".join(ctx.files())
    return r


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--nologo"], env=ENV, timeout=900)


UNSUPPORTED = {}
