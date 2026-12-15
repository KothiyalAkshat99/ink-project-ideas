# Reference CLI adapter for ladder, hand-written 2026-12-14 against the idea file's "Test surface"
# (`ladder run|grade|build|explain|scenario upgrade`). No build exists yet: a worked example for the check_adapter
# LLM; every flag is a GUESS. Writing actions work on copies under ctx.out.
import os
import shutil

BUILD = "cargo build --release --offline"
BIN = "target/release/ladder"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_run_timeline(ctx, program, timeline, until_ms, lib=None, config=None, stats=False):
    cmd = [BIN, "run", program, "--timeline", timeline, "--until", f"{until_ms}ms"]
    if lib:
        cmd += ["--lib", lib]
    if config:
        cmd += ["--config", config]
    if stats:
        cmd += ["--stats"]
    return _both(ctx.run(cmd, timeout=1800))


def _grade_cmd(course, batch, exercises, out, kit=None):
    cmd = [BIN, "grade", "--course", course, "--batch", batch, "--exercises", ",".join(exercises), "--out", out]
    if kit:
        cmd += ["--kit", kit]
    return cmd


def act_grade_batch(ctx, course, batch, exercises, kit=None, upgrade_scenarios_first=False):
    if upgrade_scenarios_first:
        cc = os.path.join(ctx.out, "course")
        shutil.copytree(course, cc)
        for ex in sorted(os.listdir(os.path.join(cc, "exercises"))):
            sc = os.path.join(cc, "exercises", ex, "scenario.txt")
            if os.path.exists(sc):
                ctx.run([BIN, "scenario", "upgrade", sc, "--in-place"])
        course = cc
    out = os.path.join(ctx.out, "marksheet.csv")
    r = ctx.run(_grade_cmd(course, batch, exercises, out, kit), timeout=1800)
    r["result"] = (ctx.read(out) if os.path.exists(out) else "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_grade_interrupted(ctx, course, batch, exercises, stop_after, resubmit=None):
    bc = os.path.join(ctx.out, "batch")
    shutil.copytree(batch, bc)
    out = os.path.join(ctx.out, "marksheet.csv")
    ctx.run(_grade_cmd(course, bc, exercises, out), env={"LADDER_STOP_AFTER": str(stop_after)}, timeout=3600)
    if resubmit:
        shutil.copyfile(resubmit["from"], os.path.join(bc, resubmit["to"]))
    r = ctx.run(_grade_cmd(course, bc, exercises, out), timeout=3600)
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_incremental_builds(ctx, project, edits):
    pc = os.path.join(ctx.out, "proj")
    shutil.copytree(project, pc)
    parts = []
    r = ctx.run([BIN, "build", pc, "--stats"])
    parts += ["== start ==", r.get("out") or "", r.get("err") or ""]
    for line in ctx.read(os.path.join(edits, "steps.txt")).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        step, rel = line.split()
        shutil.copyfile(os.path.join(edits, step, rel), os.path.join(pc, rel))
        r = ctx.run([BIN, "build", pc, "--stats"])
        parts += [f"== {step} ==", r.get("out") or "", r.get("err") or ""]
    r = ctx.run([BIN, "build", pc, "--image-hash"])
    parts += ["== final ==", r.get("out") or ""]
    clean = os.path.join(ctx.out, "clean")
    shutil.copytree(pc, clean, ignore=shutil.ignore_patterns(".ladder-cache", "target"))
    r = ctx.run([BIN, "build", clean, "--clean", "--stats", "--image-hash"])
    parts += ["== clean ==", r.get("out") or ""]
    r = ctx.run([BIN, "run", "--project", pc, "--timeline", os.path.join(pc, "test_timeline.txt"), "--until", "45000ms"])
    parts += ["== run ==", r.get("out") or "", r.get("err") or ""]
    r["result"] = "\n".join(parts)
    return r


def act_explain(ctx, program, timeline, address, scan):
    return _both(ctx.run([BIN, "explain", program, "--timeline", timeline, address, "--scan", str(scan)]))


def act_upgrade_scenario(ctx, scenario):
    dst = os.path.join(ctx.out, os.path.basename(scenario))
    shutil.copyfile(scenario, dst)
    r = ctx.run([BIN, "scenario", "upgrade", dst, "--in-place"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + ctx.read(dst)
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200))
