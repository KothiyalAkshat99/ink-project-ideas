# Reference CLI adapter for dxf2assets, hand-written 2026-12-12 against the idea file's "Test surface"
# (`dxf2assets --register DIR convert|summary|assets|topology|dangles|governors|review|detect|crosswalk|reimport`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. The register goes to ctx.out.
import os
import tarfile

BUILD = "dotnet build -c Release && dotnet test -c Release --no-build --list-tests"
EXE = ["dotnet", "src/Dxf2Assets.Cli/bin/Release/net8.0/Dxf2Assets.Cli.dll"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _reg(ctx, name="register"):
    return EXE + ["--register", os.path.join(ctx.out, name)]


def _convert(ctx, drawings, extra=(), name="register"):
    return ctx.run(_reg(ctx, name) + ["convert"] + list(extra) + list(drawings), timeout=900)


def _then(ctx, drawings, cmd, extra=(), name="register"):
    r = _convert(ctx, drawings, extra, name)
    if r["rc"] != 0:
        return _both(r)
    s = ctx.run(_reg(ctx, name) + cmd)
    s["result"] = s.get("out") or ""
    return s


def act_convert_summary(ctx, drawings):
    return _then(ctx, drawings, ["summary", "--csv"])


def act_convert_assets(ctx, drawings):
    return _then(ctx, drawings, ["assets", "--csv"])


def act_convert_report(ctx, drawings):
    return _both(_convert(ctx, drawings))


def act_detect(ctx, drawing):
    return _both(ctx.run(EXE + ["detect", drawing]))


def act_topology(ctx, drawings, close_gaps=None):
    r = _convert(ctx, drawings, ["--close-gaps"] if close_gaps else [])
    if r["rc"] != 0:
        return _both(r)
    s = ctx.run(_reg(ctx) + ["topology", "--csv"])
    s["result"] = (s.get("out") or "") + (r.get("out") or "") + (r.get("err") or "")
    return s


def act_dangles(ctx, drawings):
    return _then(ctx, drawings, ["dangles", "--csv"])


def act_governors(ctx, drawings):
    return _then(ctx, drawings, ["governors", "--csv"])


def act_review_lists(ctx, drawings, status):
    return _then(ctx, drawings, ["review", "--csv"], ["--status", status])


def act_reconvert_locked(ctx, drawings, status, replacement):
    r = _convert(ctx, drawings, ["--status", status])
    if r["rc"] != 0:
        return _both(r)
    r2 = _convert(ctx, [replacement], ["--status", status])
    s = ctx.run(_reg(ctx) + ["summary", "--csv"])
    s["result"] = (s.get("out") or "") + "\n" + (r2.get("out") or "") + (r2.get("err") or "")
    return s


def act_crosswalk(ctx, old_drawings, new_drawings):
    # GUESS: the register keeps the s3 assets of the superseded sheets; the redraw is imported with --supersedes
    r = _convert(ctx, [old_drawings], ["--allow-superseded"])
    r = _convert(ctx, [new_drawings], ["--supersedes", old_drawings])
    if r["rc"] != 0:
        return _both(r)
    s = ctx.run(_reg(ctx) + ["crosswalk", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_bulk_convert(ctx, tar):
    d = os.path.join(ctx.out, "full")
    with tarfile.open(tar) as tf:
        tf.extractall(d, filter="data")
    return _then(ctx, [d], ["totals", "--csv"])


def act_reimport(ctx, drawings, corrected):
    r = _convert(ctx, drawings)
    if r["rc"] != 0:
        return _both(r)
    out = {"rc": 0, "out": "", "err": ""}
    for c in corrected:
        x = ctx.run(_reg(ctx) + ["reimport", c, "--changes", "--csv"])
        out["out"] += x.get("out") or ""
        out["err"] += x.get("err") or ""
        out["rc"] = x["rc"] or out["rc"]
    out["result"] = out["out"]
    return out
