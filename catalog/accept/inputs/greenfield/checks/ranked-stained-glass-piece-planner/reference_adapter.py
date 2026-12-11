# Reference CLI adapter for leadline, hand-written 2026-12-11 against the idea file's "Test surface"
# (`leadline pieces|lint|graph|check|cut|order|colours|export|came|nest|nest-check|diff|pack`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --release --offline"
EXE = "target/release/leadline"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _preset(preset, presets):
    return (["--preset", preset, "--presets", presets] if preset else [])


def act_list_pieces(ctx, svg):
    return _out(ctx.run([EXE, "pieces", svg, "--csv"]))


def act_lint_cartoon(ctx, svg):
    return _both(ctx.run([EXE, "lint", svg]))


def act_lead_summary(ctx, svg):
    return _both(ctx.run([EXE, "graph", svg, "--summary"]))


def act_cut_check(ctx, svg, limits=None):
    return _out(ctx.run([EXE, "check", svg, "--csv"] + (["--limits", limits] if limits else [])))


def act_cut_sizes(ctx, svg, came, preset=None, presets=None):
    return _out(ctx.run([EXE, "cut", svg, "--came", came, "--csv"] + _preset(preset, presets)))


def act_glass_order(ctx, svg, codes, came, preset=None, presets=None):
    return _out(ctx.run([EXE, "order", svg, "--codes", codes, "--came", came, "--csv"] + _preset(preset, presets)))


def act_colour_check(ctx, svg, codes):
    return _both(ctx.run([EXE, "colours", svg, "--codes", codes]))


def act_export_dxf(ctx, svg, came, codes=None):
    out = os.path.join(ctx.out, "pieces.dxf")
    r = ctx.run([EXE, "export", svg, "--came", came, "--dxf", out] + (["--codes", codes] if codes else []))
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_export_pdf(ctx, svg):
    out = os.path.join(ctx.out, "pattern.pdf")
    r = ctx.run([EXE, "export", svg, "--pdf", out])
    r["result"] = open(out, "rb").read().decode("latin-1") if os.path.exists(out) else (r.get("err") or "")
    return r


def act_came_lengths(ctx, svg, came, preset=None, presets=None):
    return _out(ctx.run([EXE, "came", svg, "--came", came, "--csv"] + _preset(preset, presets)))


def act_nest(ctx, svg, codes, came, stock, offcuts):
    out = os.path.join(ctx.out, "nest.svg")
    return _both(ctx.run([EXE, "nest", svg, "--codes", codes, "--came", came, "--stock", stock,
                          "--offcuts", offcuts, "-o", out]))


def act_nest_check(ctx, nest, codes):
    return _both(ctx.run([EXE, "nest-check", nest, "--codes", codes]))


def act_revision_diff(ctx, old, new, codes):
    return _both(ctx.run([EXE, "diff", old, new, "--codes", codes]))


def act_workshop_pack(ctx, svg, codes, came, part):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack", svg, "--codes", codes, "--came", came, "-o", out])
    name = {"glass_order": "glass_order.csv", "came_order": "came_order.csv", "readme": "README.md"}[part]
    p = os.path.join(out, name)
    r["result"] = ctx.read(p) if os.path.exists(p) else (r.get("err") or "")
    return r
