# Reference CLI adapter for adtrack, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS.
import os
import tempfile

BUILD = "dotnet build -c Release"
EXE = ["dotnet", "run", "--no-build", "-c", "Release", "--project", "src/AdTrack.Cli", "--"]


def _run(ctx, args, **kw):
    r = ctx.run(EXE + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_fleet_totals(ctx, data, as_of):
    return _run(ctx, ["fleet", "--data", data, "--as-of", as_of])


def act_applicable_ads(ctx, data, aircraft, as_of):
    return _run(ctx, ["ads", aircraft, "--data", data, "--as-of", as_of])


def act_ad_status(ctx, data, aircraft, as_of):
    return _run(ctx, ["status", aircraft, "--data", data, "--as-of", as_of])


def act_due_list(ctx, data, as_of, days):
    return _run(ctx, ["due", "--data", data, "--as-of", as_of, "--days", str(days)])


def act_tui_snapshot(ctx, data, as_of):
    return _run(ctx, ["tui", "--data", data, "--as-of", as_of, "--once"])


def act_review_list(ctx, data):
    return _run(ctx, ["review", "--data", data])


def act_migrate_history(ctx, data, sheet, cards):
    return _run(ctx, ["migrate", "--data", data, "--sheet", sheet, "--cards", cards])


def act_audit_export(ctx, data, as_of):
    out = tempfile.mkdtemp(prefix="adtrack-audit-")
    r = _run(ctx, ["audit", "--data", data, "--as-of", as_of, "--out", out])
    parts = [r["result"]]
    for root, _, files in os.walk(out):
        for f in sorted(files):
            p = os.path.join(root, f)
            parts.append(f"== {os.path.relpath(p, out)}\n" + open(p, encoding="utf-8", errors="replace").read())
    r["result"] = "\n".join(parts)
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
