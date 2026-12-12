# Reference CLI adapter for nettingrun, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS.
import os

BUILD = "dotnet build -c Release --nologo"
EXE = ["dotnet", "NettingRun.Cli/bin/Release/net8.0/NettingRun.Cli.dll"]


def _run(ctx, args, **kw):
    store = os.path.join(ctx.out, "nettingrun.db")
    r = ctx.run(EXE + ["--store", store] + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _with_files(ctx, r, folder):
    if os.path.isdir(folder):
        for f in sorted(ctx.files(folder)):
            r["result"] += "\n" + ctx.read(f)
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_statement_summary(ctx, folder):
    out = os.path.join(ctx.out, "summary")
    return _with_files(ctx, _run(ctx, ["statements", "summary", folder, "--out", out]), out)


def act_account_lines(ctx, folder, account):
    return _run(ctx, ["statements", "lines", folder, "--account", account])


def act_register_view(ctx, register, statements):
    out = os.path.join(ctx.out, "register")
    return _with_files(ctx, _run(ctx, ["register", register, "--statements", statements, "--out", out]), out)


def _cycle_args(month, register, rates, statements=None, new_entities=None):
    a = ["cycle", "run", "--month", month, "--register", register, "--rates", rates]
    a += (["--statements", statements] if statements else []) + (["--entities-extra", new_entities] if new_entities else [])
    return a


def act_run_cycle(ctx, month, register, rates, statements=None, new_entities=None, auto_settle=None):
    out = os.path.join(ctx.out, "cycle")
    a = _cycle_args(month, register, rates, statements, new_entities) + ["--out", out]
    if auto_settle is not None:
        a += ["--auto-settle-disputed" if auto_settle else "--no-auto-settle-disputed"]
    return _with_files(ctx, _run(ctx, a), out)


def act_calendar(ctx, year, holidays):
    return _run(ctx, ["calendar", "--year", str(year), "--holidays", holidays])


def act_lock_then_change(ctx, month, register, changed_register, rates):
    out = os.path.join(ctx.out, "cycle")
    _run(ctx, _cycle_args(month, register, rates) + ["--out", out])
    _run(ctx, ["cycle", "lock", "--month", month])
    first = _with_files(ctx, _run(ctx, _cycle_args(month, register, rates) + ["--out", out]), out)["result"]
    r = _run(ctx, _cycle_args(month, changed_register, rates) + ["--out", out + "2"])
    r["result"] = first + "\n" + r["result"]
    return r


def act_confirm_settlements(ctx, month, register, rates, statements, new_entities=None):
    for s in statements:
        _run(ctx, ["import", s])
    _run(ctx, _cycle_args(month, register, rates, None, new_entities))
    return _run(ctx, ["cycle", "confirm", "--month", month])


def act_import_statements(ctx, paths):
    text = ""
    for p in paths:
        text += _run(ctx, ["import", p])["result"]
    r = _run(ctx, ["statements", "counts"])
    r["result"] = text + r["result"]
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--nologo"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
