# Reference CLI adapter for popcheck, hand-written 2026-12-11 against the idea file's "Test surface"
# (`popcheck info|pose|pops|blame|validate|path|render|episode|diff|review`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Output reshaping keeps to text: the product is asked for CSV.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "./build/popcheck"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_rig_info(ctx, rig):
    return _both(ctx.run([EXE, "info", rig]))


def act_pose(ctx, rig, shot, frame, options=None):
    r = ctx.run([EXE, "pose", rig, shot, "--frame", str(frame), "--csv"] + list(options or []))
    r["result"] = r.get("out") or ""
    return r


def act_pops(ctx, rig, shot, factor, floor_m, shotlist=None):
    a = [EXE, "pops", rig, shot, "--factor", str(factor), "--floor", str(floor_m), "--csv"]
    a += ["--shotlist", shotlist] if shotlist else []
    r = ctx.run(a)
    r["result"] = r.get("out") or ""
    return r


def act_blame(ctx, rig, shot):
    r = ctx.run([EXE, "blame", rig, shot, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_validate(ctx, rig):
    return _both(ctx.run([EXE, "validate", rig], timeout=60))


def act_joint_path(ctx, rig, shot, bone, first, last, mute=None, shotlist=None):
    a = [EXE, "path", rig, shot, "--bone", bone, "--from", str(first), "--to", str(last), "--csv"]
    a += (["--mute", mute] if mute else []) + (["--shotlist", shotlist] if shotlist else [])
    r = ctx.run(a)
    r["result"] = r.get("out") or ""
    return r


def act_path_svg(ctx, rig, shot, bone, first, last, mute):
    out = os.path.join(ctx.out, "path.svg")
    r = ctx.run([EXE, "render", rig, shot, "--bone", bone, "--from", str(first), "--to", str(last),
                 "--mute", mute, "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_episode(ctx, rig, folder, shotlist, jobs=None):
    out = os.path.join(ctx.out, "ep_summary.csv")
    a = [EXE, "episode", folder, "--rig", rig, "--shotlist", shotlist, "-o", out]
    a += ["--jobs", str(jobs)] if jobs else []
    r = ctx.run(a, timeout=600)
    warn = "".join("# " + l + "\n" for l in ((r.get("out") or "") + (r.get("err") or "")).splitlines() if l.strip())
    r["result"] = (ctx.read(out) if os.path.exists(out) else "") + warn
    return r


def act_rig_diff(ctx, old, new):
    r = ctx.run([EXE, "diff", old, new, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_revision_review(ctx, old, new, list):
    r = ctx.run([EXE, "review", list, "--old", old, "--new", new, "--csv"], timeout=600)
    r["result"] = r.get("out") or ""
    return r


def act_cli(ctx, argv):
    return _both(ctx.run([EXE] + list(argv)))


def act_run_tests(ctx):
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600))
