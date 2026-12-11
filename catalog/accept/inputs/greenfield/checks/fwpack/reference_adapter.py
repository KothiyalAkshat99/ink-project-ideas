# Reference CLI adapter for fwpack, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED CLI (per session the
# check_adapter LLM writes the real one from README/--help):
#   fwpack merge IN... [--regions CFG] [--header SPEC --version V] [--fill-to-page N] -o OUT.hex
#   fwpack convert IN [--base A] [--offset ±A] --to ihex|srec|titxt -o OUT ; fwpack bin IN... [--fill 0xFF] -o OUT.bin
#   fwpack export IN --regions CFG --region NAME [--up-to-last-used] -o OUT.bin
#   fwpack info IN ; fwpack cmp A B ; fwpack verify IN ; fwpack crc --list ; fwpack sizes MAP [--modules F] [--top N]
#   fwpack budget MAP BUDGETS ; fwpack diff OLD NEW ; fwpack delta OLD NEW -o P ; fwpack apply OLD P -o OUT
#   fwpack apply --check OLD P ; fwpack patch-info P ; fwpack build --variant NAME [--set k=v] -o OUT ; fwpack check CFG
# Output images are read with her tools/imgsum.py (the `imgsum` input).
import os

BUILD = ["cargo build --offline --release"]
FW = "target/release/fwpack"


def smoke(ctx):
    return ctx.run([FW, "--help"])


def _opts(o):
    o = o or {}
    a = []
    for k, flag in (("regions", "--regions"), ("header_spec", "--header"), ("version", "--version"), ("base", "--base"),
                    ("offset", "--offset"), ("to_format", "--to"), ("fill", "--fill"), ("fill_to_page", "--fill-to-page"),
                    ("region", "--region"), ("set", "--set"), ("variant", "--variant"), ("window", "--window"),
                    ("threads", "--threads")):
        if o.get(k) not in (None, ""):
            a += [flag, str(o[k])]
    if o.get("up_to_last_used"):
        a += ["--up-to-last-used"]
    return a


def act_build_image(ctx, task, inputs, imgsum, only, options=None, flags=None):
    out = os.path.join(ctx.out, "out.hex")
    cmd = {"merge": "merge", "header": "merge", "convert": "convert", "variant": "build"}[task]
    r = ctx.run([FW, cmd] + ([] if task == "variant" else list(inputs)) + _opts(options) + ["-o", out], timeout=600)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    return ctx.run(["python3", imgsum, out] + list(flags or []) + ["--only", only])


def act_export_binary(ctx, inputs, options=None):
    out = os.path.join(ctx.out, "out.bin")
    o = options or {}
    r = ctx.run([FW, "export" if o.get("region") else "bin"] + list(inputs) + _opts(o) + ["-o", out], timeout=600)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    a = ctx.run(["sha256sum", out])
    b = ctx.run(["stat", "-c", "%s", out])
    a["result"] = a["out"] + b["out"]
    return a


def act_run_tool(ctx, task, inputs, options=None):
    sub = {"info": ["info"], "cmp": ["cmp"], "verify": ["verify"], "crc_list": ["crc", "--list"], "merge": ["merge"],
           "header": ["merge"], "budget": ["budget"], "diff": ["diff"], "patch_info": ["patch-info"],
           "apply_check": ["apply", "--check"], "check_variant": ["check"], "legacy_flag": ["build", "--legacy-crc"],
           "export_region": ["export"]}[task]
    extra = ["-o", os.path.join(ctx.out, "out.hex")] if task in ("merge", "header") else []
    r = ctx.run([FW] + sub + list(inputs) + _opts(options) + extra, timeout=600)
    r["result"] = r["out"] + r["err"]
    return r


def act_size_report(ctx, map, modules="", options=None):
    o = options or {}
    c = [FW, "sizes", map] + (["--modules", modules] if modules else [])
    c += ["--format", o["format"]] if o.get("format") else []
    c += ["--top", str(o["top"])] if o.get("top") else []
    c += ["--depth", str(o["depth"])] if o.get("depth") else []
    r = ctx.run(c)
    r["result"] = r["out"] + r["err"]
    return r


def act_delta_roundtrip(ctx, old, new, part, options=None):
    p, out = os.path.join(ctx.out, "p.fwdp"), os.path.join(ctx.out, "applied.bin")
    r = ctx.run([FW, "delta", old, new, "-o", p] + _opts(options), timeout=600)
    if r["rc"] != 0:
        r["result"] = r["out"] + r["err"]
        return r
    if part == "patch_info":
        return ctx.run([FW, "patch-info", p])
    a = ctx.run([FW, "apply", old, p, "-o", out], timeout=600)
    if a["rc"] != 0 or not os.path.exists(out):
        a["result"] = a["out"] + a["err"]
        return a
    return ctx.run(["sha256sum", out])


UNSUPPORTED = {}
