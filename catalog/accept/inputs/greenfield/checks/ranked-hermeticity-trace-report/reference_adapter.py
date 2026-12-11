# Reference CLI adapter for leakcheck, hand-written 2026-12-11 against the idea file's "Test surface"
# (`leakcheck opens|reads|undeclared|diff|coverage|index|query|chain`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Results are normalised from the product's --json output.
import csv
import glob
import io
import json
import os

BUILD = "go build -o leakcheck ."
EXE = "./leakcheck"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _build_args(build):
    a = []
    for pat, flag in (("*.build.ninja", "--ninja"), ("*.ninja_commands.txt", "--commands"), ("*.ninja_log", "--ninja-log")):
        f = glob.glob(os.path.join(build, pat))
        if f:
            a += [flag, f[0]]
    d = glob.glob(os.path.join(build, "*.depfiles"))
    if d:
        a += ["--depfiles", d[0]]
    return a


def _j(ctx, args, timeout=300):
    r = ctx.run([EXE] + args + ["--json"], env=ENV, timeout=timeout)
    try:
        return r, json.loads(r.get("out") or "null")
    except ValueError:
        return r, None


def _csv(header, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def act_opens(ctx, trace):
    r, j = _j(ctx, ["opens", trace])
    rows = sorted((o["pid"], o["syscall"], o["path"], o["flags"], o["result"]) for o in (j or []))
    r["result"] = _csv(["pid", "syscall", "path", "flags", "result"], rows)
    return r


def act_reads(ctx, trace, build):
    r, j = _j(ctx, ["reads", trace] + _build_args(build))
    r["result"] = _csv(["target", "path"], sorted({(x["target"], x["path"]) for x in (j or []) if x.get("target")}))
    return r


def act_undeclared(ctx, trace, build, symlinks=None):
    r, j = _j(ctx, ["undeclared", trace] + _build_args(build) + (["--symlinks", symlinks] if symlinks else []))
    r["result"] = _csv(["target", "path"], sorted({(x["target"], x["path"]) for x in (j or [])}))
    return r


def act_cache_reads(ctx, trace, build):
    r, j = _j(ctx, ["reads", trace, "--classify"] + _build_args(build))
    n = {}
    for x in j or []:
        if x.get("class") == "cache" and x.get("target"):
            n[x["target"]] = n.get(x["target"], 0) + 1
    r["result"] = _csv(["target", "cache_reads"], sorted(n.items()))
    return r


def act_diff(ctx, ta, ba, tb, bb):
    r, j = _j(ctx, ["diff", ta, tb, "--a-build", ba, "--b-build", bb])
    r["result"] = _csv(["target", "path", "only_in"], sorted((x["target"], x["path"], x["only_in"]) for x in (j or [])))
    return r


def act_coverage(ctx, trace, build, which):
    r, j = _j(ctx, ["coverage", trace] + _build_args(build))
    r["result"] = "".join("%s: %s\n" % (which, t["target"]) for t in (j or []) if t.get("state") == which)
    return r


def act_index(ctx, trace, commands):
    return ctx.run([EXE, "index", trace, "--commands", commands, "-o", os.path.join(ctx.out, "big.idx")], env=ENV, timeout=300)


def act_query(ctx, trace, commands, targets, mode):
    idx = os.path.join(ctx.out, "big.idx")
    if mode == "index" and not os.path.exists(idx):
        ctx.run([EXE, "index", trace, "--commands", commands, "-o", idx], env=ENV, timeout=300)
    rows = set()
    r = None
    for t in targets:
        args = ["reads", "--target", t] + (["--index", idx] if mode == "index" else [trace, "--commands", commands])
        r, j = _j(ctx, args)
        rows |= {(x["target"], x["path"]) for x in (j or [])}
    r["result"] = _csv(["target", "path"], sorted(rows))
    return r


def act_chain(ctx, trace, build, path, target):
    r = ctx.run([EXE, "chain", trace, "--path", path, "--target", target] + _build_args(build), env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_chain_json(ctx, trace, build, path, target):
    r = ctx.run([EXE, "chain", trace, "--path", path, "--target", target, "--json"] + _build_args(build), env=ENV)
    r["result"] = r.get("out") or ""
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
