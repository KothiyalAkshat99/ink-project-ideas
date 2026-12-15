# Reference CLI adapter for blueroom, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every flag and output path is a GUESS.
import hashlib
import os

BUILD = "cargo build --release --offline"
EXE = ["target/release/blueroom"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _gen(ctx, project, seed, days, scale, pack, extra=()):
    out = os.path.join(ctx.out, "world")
    args = EXE + ["generate", "--seed", str(seed), "--days", str(days), "--scale", str(scale), "--out", out]
    if pack:
        args += ["--pack", os.path.join(project, pack)]
    r = ctx.run(list(args) + list(extra))
    return out, r


def _files(out):
    for d, _, fs in sorted(os.walk(out)):
        for f in sorted(fs):
            yield os.path.join(d, f)


def act_generate(ctx, project, seed, days, scale, pack, show):
    out, r = _gen(ctx, project, seed, days, scale, pack)
    if show == "hash":
        h = hashlib.sha256()
        for p in _files(out):
            h.update(os.path.relpath(p, out).encode())
            h.update(open(p, "rb").read())
        r["result"] = h.hexdigest()
    elif show == "files":
        r["result"] = "\n".join(os.path.relpath(p, out) for p in _files(out))
    else:
        s = ctx.run(EXE + ["inspect", out, "--show", show])
        r["result"] = s.get("out") or ""
    return r


def act_generate_with_alerts(ctx, project, seed, days, scale, pack, show):
    out, r = _gen(ctx, project, seed, days, scale, pack)
    p = os.path.join(out, "alerts.csv")
    r["result"] = open(p).read() if os.path.exists(p) else ""
    return r


def act_regen_scenario(ctx, project, seed, days, scale, pack, scenario):
    out, _ = _gen(ctx, project, seed, days, scale, pack)
    r = ctx.run(EXE + ["regen", out, "--scenario", scenario, "--pack", os.path.join(project, pack)])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_score(ctx, project, rules, world, show):
    args = EXE + ["score", "--rules", os.path.join(project, rules), world, "--show", show]
    if show.startswith("regression"):
        args += ["--baseline", os.path.join(project, "rules/v12")]
    r = ctx.run(args)
    r["result"] = r.get("out") or ""
    return r


def act_query(ctx, project, world, query):
    r = ctx.run(EXE + ["query", world, "--file", query])
    r["result"] = r.get("out") or ""
    return r


def act_pack_diff(ctx, project, rules, world_v1, world_v2):
    r = ctx.run(EXE + ["pack-diff", "--rules", os.path.join(project, rules), world_v1, world_v2])
    r["result"] = r.get("out") or ""
    return r


def act_view_dump(ctx, project, world, next_labelled=0):
    keys = os.path.join(ctx.out, "keys.txt")
    with open(keys, "w") as f:
        f.write("n\n" * int(next_labelled) + "q\n")
    dump = os.path.join(ctx.out, "screen.txt")
    r = ctx.run(EXE + ["view", world, "--keys", keys, "--dump", dump])
    r["result"] = ctx.read(dump) if os.path.exists(dump) else ""
    return r
