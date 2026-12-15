# Reference CLI adapter for strobekit, hand-written 2026-12-11 against the idea file's "Test surface"
# (`strobekit render|times|check|analyse|blur|measure|log|landmarks|hashes|suggest|loop|pack|rerun`). No build exists
# yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "build/strobekit"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _pngs(d):
    return sorted(f for f in os.listdir(d) if f.endswith(".png")) if os.path.isdir(d) else []


def act_render(ctx, timeline, delivery, shutter=None, threads=None):
    out = os.path.join(ctx.out, "frames")
    a = [EXE, "render", timeline, "--rate", str(delivery), "--out", out]
    a += (["--shutter", str(shutter)] if shutter is not None else []) + (["--threads", str(threads)] if threads else [])
    r = _both(ctx.run(a, timeout=900))
    files = _pngs(out)
    head = f"frames={len(files)}\n"
    if files:
        head += _both(ctx.run(["file", os.path.join(out, files[0]), os.path.join(out, files[-1])]))["result"]
    r["result"] = head + r["result"]
    return r


def act_frame_table(ctx, timeline, delivery):
    r = ctx.run([EXE, "times", timeline, "--rate", str(delivery), "--csv"], timeout=600)
    r["result"] = r.get("out") or ""
    return r


def act_check_timeline(ctx, timeline):
    return _both(ctx.run([EXE, "check", timeline]))


def act_analyse(ctx, timeline, deliveries):
    r = ctx.run([EXE, "analyse", timeline, "--deliveries", deliveries, "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_blur_report(ctx, timeline, delivery, shutter):
    return _both(ctx.run([EXE, "blur", timeline, "--rate", str(delivery), "--shutter", str(shutter)]))


def act_measure_smear(ctx, png, timeline):
    return _both(ctx.run([EXE, "measure", png, "--timeline", timeline]))


def act_render_and_measure(ctx, timeline, delivery, shutter, frame):
    out = os.path.join(ctx.out, "one")
    r = ctx.run([EXE, "render", timeline, "--rate", str(delivery), "--shutter", str(shutter), "--frames",
                 f"{frame}-{frame}", "--out", out])
    files = _pngs(out)
    if r["rc"] != 0 or not files:
        return _both(r)
    return _both(ctx.run([EXE, "measure", os.path.join(out, files[0]), "--timeline", timeline]))


def act_playback_report(ctx, log, timeline):
    return _both(ctx.run([EXE, "log", log, "--timeline", timeline]))


def act_landmarks(ctx, timeline, landmarks, delivery):
    r = ctx.run([EXE, "landmarks", timeline, landmarks, "--rate", str(delivery), "--csv"])
    r["result"] = r.get("out") or ""
    return r


def act_render_hashes(ctx, timeline, delivery, seconds, threads):
    r = ctx.run([EXE, "hashes", timeline, "--rate", str(delivery), "--seconds", str(seconds), "--threads",
                 str(threads)], timeout=900)
    r["result"] = r.get("out") or ""
    return r


def act_suggest(ctx, spec, deliveries):
    return _both(ctx.run([EXE, "suggest", "--wall", spec, "--deliveries", deliveries]))


def act_loop_settings(ctx, timeline, deliveries):
    return _both(ctx.run([EXE, "loop", timeline, "--deliveries", deliveries]))


def act_pack(ctx, timeline, deliveries):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack", timeline, "--deliveries", deliveries, "--out", out])
    man = os.path.join(out, "MANIFEST.sha256")
    r["result"] = ctx.read(man) if os.path.exists(man) else (r.get("err") or "")
    return r


def act_rerun_pack(ctx, timeline, deliveries):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run([EXE, "pack", timeline, "--deliveries", deliveries, "--out", out])
    if r["rc"] != 0:
        return _both(r)
    rep = os.path.join(ctx.out, "rerun-report.txt")
    r2 = ctx.run([EXE, "rerun", out, "-o", rep])
    r2["result"] = ctx.read(rep) if os.path.exists(rep) else (r2.get("err") or "")
    return r2
