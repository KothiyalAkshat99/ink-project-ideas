# Reference CLI adapter for glasshouse (ranked-sunroom-geometry-puzzle), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
# The s4 editor is driven headless: `glasshouse edit FILE --script STEPS -o OUT` replays the same commands the window
# runs; the PNG comes from `glasshouse render` (Avalonia headless + Skia, no display).
import os

BUILD = "dotnet build -c Release --nologo"
EXE = ["dotnet", "run", "--no-build", "-c", "Release", "--project", "src/Glasshouse.Cli", "--"]
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": ".nuget/packages"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _panels(panels):
    a = []
    for p in panels or []:
        a += ["--panel", p]
    return a


def act_show_level(ctx, file):
    return _both(ctx.run(EXE + ["show", file], env=ENV))


def act_validate_levels(ctx, path):
    return _both(ctx.run(EXE + ["validate", path], env=ENV))


def act_convert_level(ctx, file):
    out = os.path.join(ctx.out, "converted.json")
    r = _both(ctx.run(EXE + ["convert", file, "-o", out], env=ENV))
    if os.path.exists(out):
        r["result"] = ctx.read(out)
    return r


def act_shadow(ctx, file, az, el, panels=None):
    return _both(ctx.run(EXE + ["shadow", file, "--az", str(az), "--el", str(el)] + _panels(panels), env=ENV))


def act_sun_table(ctx, date, latitude):
    return _both(ctx.run(EXE + ["sun", "--date", date, "--lat", str(latitude)], env=ENV))


def act_day_report(ctx, file, panels=None, explain=False):
    return _both(ctx.run(EXE + ["day", file] + _panels(panels) + (["--explain"] if explain else []), env=ENV))


def act_edit_level(ctx, file, edits):
    script = os.path.join(ctx.out, "edits.txt")
    with open(script, "w") as f:
        f.write("\n".join(edits) + "\n")
    out = os.path.join(ctx.out, "edited.json")
    r = _both(ctx.run(EXE + ["edit", file, "--script", script, "-o", out], env=ENV))
    if os.path.exists(out):
        shown = ctx.run(EXE + ["show", out], env=ENV)
        r["result"] = ctx.read(out) + shown["out"]
    return r


def act_render_view(ctx, file, time):
    out = os.path.join(ctx.out, "view.png")
    r = _both(ctx.run(EXE + ["render", file, "--time", time, "-o", out], env=ENV))
    if os.path.exists(out):
        r["result"] += _both(ctx.run(["file", out]))["result"]
    return r


def act_solve(ctx, path):
    return _both(ctx.run(EXE + ["solve", path], env=ENV, timeout=600))


def act_export_pack(ctx, levels):
    out = os.path.join(ctx.out, "pack")
    r = _both(ctx.run(EXE + ["pack", levels, "-o", out], env=ENV, timeout=600))
    pj = os.path.join(out, "pack.json")
    if os.path.exists(pj):
        r["result"] += ctx.read(pj) + "\n" + "\n".join(f for f in ctx.files() if f.startswith("pack"))
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["dotnet", "test", "--nologo"], env=ENV, timeout=900))
