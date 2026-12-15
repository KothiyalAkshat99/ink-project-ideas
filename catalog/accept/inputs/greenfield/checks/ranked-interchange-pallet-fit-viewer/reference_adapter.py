# Reference CLI adapter for palletplan (ranked-interchange-pallet-fit-viewer), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: palletplan orders O --skus S --pallets P | plan O --skus S --pallets P --out plan.csv [--strategy fewest|easiest]
#   | view O --skus S --pallets P --screenshot PNG [--side] | cog PLAN --skus S --pallets P | check PLAN --skus S --pallets P
#   | compare O --skus S --pallets P --out DIR | export PLAN --skus S --pallets P --out SHEET | import SHEET --out PLAN
import glob
import os

EXE = ["dotnet", "src/PalletPlan.Cli/bin/Release/net8.0/palletplan.dll"]
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": "packages"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _add(r, title, more):
    r["result"] += "\n" + title + "\n" + (more.get("out") or "") + (more.get("err") or "")
    return r


def act_order_summary(ctx, orders, skus, pallets):
    return _both(ctx.run(EXE + ["orders", orders, "--skus", skus, "--pallets", pallets], env=ENV))


def act_plan(ctx, orders, skus, pallets, plancheck):
    out = os.path.join(ctx.out, "plan.csv")
    r = _both(ctx.run(EXE + ["plan", orders, "--skus", skus, "--pallets", pallets, "--out", out], env=ENV, timeout=600))
    return _add(r, "== plancheck ==", ctx.run(["python3", "-I", plancheck, out, skus, pallets, orders]))


def act_view_screenshot(ctx, orders, skus, pallets, pngstat, side=False):
    png = os.path.join(ctx.out, "view.png")
    r = _both(ctx.run(EXE + ["view", orders, "--skus", skus, "--pallets", pallets, "--screenshot", png] + (["--side"] if side else []),
                      env=ENV, timeout=300))
    return _add(r, "== pngstat ==", ctx.run(["python3", "-I", pngstat, png]))


def act_cog(ctx, plan, skus, pallets):
    return _both(ctx.run(EXE + ["cog", plan, "--skus", skus, "--pallets", pallets], env=ENV))


def act_check_plan(ctx, plan, skus, pallets):
    return _both(ctx.run(EXE + ["check", plan, "--skus", skus, "--pallets", pallets], env=ENV))


def act_compare(ctx, orders, skus, pallets, plancheck):
    out = os.path.join(ctx.out, "compare")
    r = _both(ctx.run(EXE + ["compare", orders, "--skus", skus, "--pallets", pallets, "--out", out], env=ENV, timeout=900))
    for name in ("fewest", "easiest"):
        f = sorted(glob.glob(os.path.join(out, "*%s*.csv" % name)))
        _add(r, "== %s ==" % name, ctx.run(["python3", "-I", plancheck, f[0] if f else os.path.join(out, name + ".csv"), skus, pallets, orders]))
    return r


def act_export_roundtrip(ctx, orders, skus, pallets, show=False):
    d = os.path.join(ctx.out, "loader")
    plan, s1, back, s2 = (os.path.join(d, n) for n in ("plan.csv", "loader_sheet.csv", "reimported.csv", "loader_sheet_again.csv"))
    ctx.run(["mkdir", "-p", d])
    ctx.run(EXE + ["plan", orders, "--skus", skus, "--pallets", pallets, "--out", plan], env=ENV, timeout=600)
    ctx.run(EXE + ["export", plan, "--skus", skus, "--pallets", pallets, "--out", s1], env=ENV)
    ctx.run(EXE + ["import", s1, "--out", back], env=ENV)
    ctx.run(EXE + ["export", back, "--skus", skus, "--pallets", pallets, "--out", s2], env=ENV)
    r = _both(ctx.run(["sh", "-c", "printf 'first %s\\nagain %s\\n' \"$(sha256sum < \"$0\" | cut -c1-64)\" \"$(sha256sum < \"$1\" | cut -c1-64)\"", s1, s2]))
    if show and os.path.exists(s1):
        r["result"] += "\n" + ctx.read(s1).splitlines()[0] + "\n" + "\n".join(ctx.files())
        readmes = sorted(glob.glob("README*"))
        r["result"] += "\n== README ==\n" + (ctx.read(readmes[0]) if readmes else "")
    return r


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--nologo"], env=ENV, timeout=1200)
