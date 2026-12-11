# Reference CLI adapter for settletrace (ranked-settlement-duration-waterfall), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: settletrace timeline DIR --id ID | waterfall DIR --id ID [--policy P] | waterfall DIR --all --csv OUT
#   | list DIR [--held] | reconcile DIR --ledger CSV | routes DIR --a R --b R | open DIR --as-of "yyyy-mm-dd HH:MM"
#   | policy DIR --policy P | cohort DIR | bridge DIR --policy P --out DIR
import glob
import os

EXE = ["dotnet", "src/SettleTrace.Cli/bin/Release/net8.0/settletrace.dll"]
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": "packages"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_timeline(ctx, folder, id):
    return _both(ctx.run(EXE + ["timeline", folder, "--id", id], env=ENV))


def act_waterfall(ctx, folder, id, policy=None):
    return _both(ctx.run(EXE + ["waterfall", folder, "--id", id] + (["--policy", policy] if policy else []), env=ENV))


def act_waterfall_all(ctx, folder):
    out = os.path.join(ctx.out, "waterfall.csv")
    r = _both(ctx.run(EXE + ["waterfall", folder, "--all", "--csv", out], env=ENV))
    if os.path.exists(out):
        r["result"] += "\n" + ctx.read(out)
    return r


def act_list_payments(ctx, folder, held_only=False):
    return _both(ctx.run(EXE + ["list", folder] + (["--held"] if held_only else []), env=ENV))


def act_reconcile(ctx, folder, ledger):
    return _both(ctx.run(EXE + ["reconcile", folder, "--ledger", ledger], env=ENV))


def act_compare_routes(ctx, folder, a, b):
    return _both(ctx.run(EXE + ["routes", folder, "--a", a, "--b", b], env=ENV))


def act_open_items(ctx, folder, as_of):
    return _both(ctx.run(EXE + ["open", folder, "--as-of", as_of], env=ENV))


def act_policy_report(ctx, folder, policy):
    return _both(ctx.run(EXE + ["policy", folder, "--policy", policy], env=ENV))


def act_cohorts(ctx, folder):
    return _both(ctx.run(EXE + ["cohort", folder], env=ENV, timeout=600))


def act_bridge(ctx, folder, policy):
    out = os.path.join(ctx.out, "bridge")
    r = _both(ctx.run(EXE + ["bridge", folder, "--policy", policy, "--out", out], env=ENV))
    for f in sorted(glob.glob(os.path.join(out, "**", "*"), recursive=True)):
        if os.path.isfile(f) and f.endswith((".md", ".csv", ".txt", ".json", ".yaml")):
            r["result"] += "\n" + ctx.read(f)
    r["result"] += "\n" + "\n".join(ctx.files())
    return r


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--nologo"], env=ENV, timeout=900)
