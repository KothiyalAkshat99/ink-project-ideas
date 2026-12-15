# Reference CLI adapter for gripbench, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = ["cmake -S . -B build -DCMAKE_BUILD_TYPE=Release", "cmake --build build -j4"]
GB = "build/gripbench"


def smoke(ctx):
    return ctx.run([GB, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_scene_poses(ctx, scene):
    return _both(ctx.run([GB, "pose", scene]))


def act_run_scene(ctx, scene, pad=None):
    ev = os.path.join(ctx.out, "events.jsonl")
    r = _both(ctx.run([GB, "run", scene, "--events", ev] + (["--pad", pad] if pad else [])))
    if os.path.exists(ev):
        r["result"] += ctx.read(ev)
    return r


def act_snapshot(ctx, scene):
    png = os.path.join(ctx.out, "snap.png")
    r = _both(ctx.run([GB, "run", scene, "--png", png]))
    if os.path.exists(png):
        r["result"] += _both(ctx.run(["file", png]))["result"]
    return r


def act_mesh_info(ctx, stl):
    return _both(ctx.run([GB, "mesh", stl]))


def act_replay_row(ctx, log, row):
    return _both(ctx.run([GB, "replay", log, "--row", str(row)]))


def act_replay_all(ctx, log):
    return _both(ctx.run([GB, "replay", log]))


def act_noise_trials(ctx, config, threads):
    return _both(ctx.run([GB, "trials", config, "--threads", str(threads)], timeout=300))


def act_build_planner_example(ctx, source, scene):
    exe = os.path.join(ctx.out, "planner_example")
    b = ctx.run(["sh", "-c", 'g++ -std=c++20 -O2 -Iinclude -Ithird_party/eigen -Ithird_party/yaml-cpp/include "$1" '
                 'build/libgripbench_core.a build/third_party/yaml-cpp/libyaml-cpp.a -o "$2"', "x", source, exe], timeout=600)
    if b["rc"] != 0:
        return _both(b)
    return _both(ctx.run([exe, scene]))


def act_pack_verify(ctx, cases, tamper=False):
    pack = os.path.join(ctx.out, "pack")
    e = ctx.run([GB, "pack", cases, "-o", pack])
    ls = ctx.run(["sh", "-c", 'ls -R "$1"', "x", pack])
    if tamper:
        ctx.run(["sh", "-c", 'f=$(grep -rl "t_left" "$1" | head -n 1); sed -i "0,/\\(t_left[^0-9]*\\)[0-9.]*/s//\\10.123/" "$f"', "x", pack])
    v = ctx.run([GB, "verify", pack])
    v["result"] = (e.get("out") or "") + (e.get("err") or "") + (ls.get("out") or "") + (v.get("out") or "") + (v.get("err") or "")
    return v


def act_load_bad_scene(ctx, scene):
    return _both(ctx.run([GB, "pose", scene]))


def act_run_tests(ctx):
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600)
