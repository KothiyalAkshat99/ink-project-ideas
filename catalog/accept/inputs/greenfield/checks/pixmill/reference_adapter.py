# Reference CLI adapter for pixmill, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED CLI (per session the
# check_adapter LLM writes the real one from README/--help):
#   pixmill convert IN -o OUT [--size WxH --fit inside --filter F --quality Q --keep-16bit --colour srgb ...]
#   pixmill info|stats FILE... ; pixmill diff A B ; pixmill run RECIPE|--recipe R INDIR OUTDIR ; pixmill status DIR
#   pixmill recipe check FILE ; pixmill autocrop FILE --report ; pixmill tiles IN -o DIR [--layout iiif]
#   pixmill preview TILESDIR ID --level L [--region x,y,w,h] -o view.png ; pixmill catalogue TILESDIR -o OUT
#   pixmill items DIR [--offset N --limit N] ; pixmill item DIR ID ; pixmill tiles diff OLD NEW
# Her checker tools/pxcheck.py (stdlib) measures every PNG.
import os

BUILD = ["dotnet build --no-restore --disable-build-servers -p:UseSharedCompilation=false"]
P = ["dotnet", "run", "--no-build", "--project", "src/pixmill", "--"]
CHECK = ["python3", "-I", "tools/pxcheck.py"]


def smoke(ctx):
    return ctx.run(P + ["--help"])


def _opts(options):
    a = []
    for k, v in (options or {}).items():
        flag = "--" + str(k).replace("_", "-")
        if v is True:
            a.append(flag)
        elif v is False or v is None:
            continue
        else:
            a += [flag, str(v)]
    return a


def _measure(ctx, png, flags, extra_err=""):
    m = ctx.run(CHECK + [png] + list(flags or []))
    m["result"] = m["out"] + m["err"] + extra_err
    return m


def act_convert_check(ctx, input, options=None, check_flags=None):
    options = dict(options or {})
    fmt = str(options.pop("format", "png")).split()[0].lower()
    out = os.path.join(ctx.out, "out." + ("jpg" if fmt in ("jpg", "jpeg") else fmt))
    r = ctx.run(P + ["convert", input, "-o", out] + _opts(options), timeout=900)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    size = ctx.run(["stat", "-c", "bytes=%s", out])
    png = out
    if not out.endswith(".png"):
        png = os.path.join(ctx.out, "back.png")
        ctx.run(P + ["convert", out, "-o", png])
    m = ctx.run(CHECK + [png] + list(check_flags or []))
    m["result"] = m["out"] + size["out"] + r["err"]
    return m


def act_command(ctx, verb, inputs, options=None):
    words = {"recipe_check": ["recipe", "check"], "autocrop_report": ["autocrop", "--report"], "tiles_diff": ["tiles", "diff"]}
    cmd = P + words.get(verb, [verb]) + list(inputs) + _opts(options)
    if verb in ("run", "convert"):
        cmd += ["-o", os.path.join(ctx.out, "run_out")]
    r = ctx.run(cmd, timeout=1800)
    code = ctx.run(["sh", "-c", 'echo "exit=$0"', str(r["rc"])])
    code["result"] = r["out"] + r["err"] + code["out"]
    return code


def act_tiles(ctx, input, layout="dzi"):
    od = os.path.join(ctx.out, "tiles")
    extra = ["--layout", "iiif"] if layout == "iiif" else []
    r = ctx.run(P + ["tiles", input, "-o", od] + extra, timeout=900)
    names = [f for f in ctx.files() if f.startswith("tiles" + os.sep)]
    dzi = [f for f in names if f.endswith(".dzi")]
    tiles = [f for f in names if f.endswith((".jpg", ".png"))]
    levels = {}
    for f in tiles:
        parts = f.split(os.sep)
        if len(parts) >= 3:
            levels.setdefault(parts[-2], []).append(f)
    top = max(levels, key=lambda k: int(k) if k.isdigit() else -1) if levels else ""
    xml = ctx.read(os.path.join(ctx.out, dzi[0])) if dzi else ""
    summary = ctx.run(["sh", "-c", 'printf "levels=%s\\ntiles_top=%s\\nfiles=%s\\n" "$0" "$1" "$2"',
                       str(len(levels)), str(len(levels.get(top, []))), str(len(tiles))])
    summary["result"] = xml + "\n" + summary["out"] + r["err"]
    return summary


def act_preview(ctx, input, level, region="", check_flags=None):
    od = os.path.join(ctx.out, "tiles")
    r = ctx.run(P + ["tiles", input, "-o", od], timeout=900)
    item = os.path.splitext(os.path.basename(input))[0]
    png = os.path.join(ctx.out, "view.png")
    cmd = P + ["preview", od, item, "--level", str(level), "-o", png]
    if region:
        cmd += ["--region", region]
    p = ctx.run(cmd, timeout=900)
    if not os.path.exists(png):
        p["result"] = p["out"] + p["err"] + r["err"]
        return p
    return _measure(ctx, png, check_flags, p["err"])


def act_catalogue(ctx, input, part, options=None):
    td = os.path.join(ctx.out, "tiles")
    cd = os.path.join(ctx.out, "catalogue")
    ctx.run(P + ["tiles", input, "-o", td], timeout=900)
    r = ctx.run(P + ["catalogue", td, "-o", cd] + _opts(options), timeout=900)
    names = [f for f in ctx.files() if f.startswith("catalogue" + os.sep)]
    want = None
    if part == "index":
        want = [f for f in names if f.endswith("index.json")]
    elif part.startswith("item:"):
        want = [f for f in names if f.endswith(os.sep + part[5:] + ".json")]
    elif part.startswith("page:"):
        n = int(part[5:])
        want = [f for f in names if "page" in os.path.basename(f) and os.path.basename(f).rstrip(".json").endswith(str(n))]
    elif part == "sha256":
        want = [f for f in names + [x for x in ctx.files() if x.startswith("tiles" + os.sep)] if f.endswith("tiles.sha256")]
    if want:
        r["result"] = ctx.read(os.path.join(ctx.out, sorted(want)[0])) + r["err"]
    else:
        r["result"] = r["out"] + r["err"]
    return r


UNSUPPORTED = {}
