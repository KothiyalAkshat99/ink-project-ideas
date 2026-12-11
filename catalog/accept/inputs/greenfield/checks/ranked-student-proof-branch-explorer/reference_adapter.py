# Reference CLI adapter for fitchmark, hand-written 2026-12-11 against the idea file's "Test surface"
# (`fitchmark parse|check|explain|deps|diff|mark`). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS. check_proof / line_depends normalise the verdict line from the product's --json output.
import glob
import json
import os
import re

BUILD = "cargo build --release --offline"
EXE = "./target/release/fitchmark"
ENV = {"CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def act_parse_proof(ctx, file):
    r = ctx.run([EXE, "parse", file], env=ENV)
    r["result"] = _both(r)
    return r


def act_check_proof(ctx, file, week=None):
    a = [EXE, "check", file, "--json"] + (["--week", str(week)] if week else [])
    r = ctx.run(a, env=ENV, timeout=60)
    head = "verdict: invalid"
    try:
        j = json.loads(r.get("out") or "{}")
        if j.get("valid"):
            head = "verdict: valid"
        elif j.get("first_bad_line"):
            head = "verdict: invalid line %d" % int(j["first_bad_line"])
    except ValueError:
        pass
    r["result"] = head + "\n" + _both(r)
    return r


def act_explain_proof(ctx, file):
    r = ctx.run([EXE, "explain", file], env=ENV)
    r["result"] = _both(r)
    return r


def act_line_depends(ctx, file, line):
    r = ctx.run([EXE, "deps", file, str(line), "--json"], env=ENV)
    try:
        nums = sorted(int(x) for x in json.loads(r.get("out") or "{}").get("depends_on", []))
    except ValueError:
        nums = []
    r["result"] = "depends: " + ", ".join(str(n) for n in nums) + "\n" + _both(r)
    return r


def act_compare_attempts(ctx, first, second):
    r = ctx.run([EXE, "diff", first, second], env=ENV)
    r["result"] = _both(r)
    return r


def _mark(ctx, zip, worksheet, problems=None, week=None):
    outdir = os.path.join(ctx.out, "marked")
    a = [EXE, "mark", zip, "--worksheet", worksheet, "-o", outdir]
    a += (["--problems", problems] if problems else []) + (["--week", str(week)] if week else [])
    r = ctx.run(a, env=ENV, timeout=300)
    return r, outdir


def act_mark_batch(ctx, zip, worksheet, problems=None, week=None):
    r, outdir = _mark(ctx, zip, worksheet, problems, week)
    ws = os.path.join(outdir, "grades.csv")
    fb = [p for p in glob.glob(os.path.join(outdir, "feedback", "**", "*.txt"), recursive=True)]
    r["result"] = (ctx.read(ws) if os.path.exists(ws) else _both(r)) + "\nfeedback files: %d\n" % len(fb)
    return r


def act_feedback_text(ctx, zip, worksheet, participant, problems=None):
    r, outdir = _mark(ctx, zip, worksheet, problems)
    pid = re.sub(r"\D", "", participant)
    hits = [p for p in glob.glob(os.path.join(outdir, "feedback", "**", "*.txt"), recursive=True) if "_%s_" % pid in p]
    r["result"] = ctx.read(hits[0]) if hits else ""
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], env=ENV, timeout=900)
