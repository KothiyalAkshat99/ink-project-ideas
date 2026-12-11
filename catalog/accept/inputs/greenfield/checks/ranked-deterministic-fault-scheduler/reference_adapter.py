# Reference CLI adapter for powercut, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM. The adapter only runs commands and
# glues their output together (sha256sum / grep do the byte work).
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
PC = "./build/powercut"


def smoke(ctx):
    return ctx.run([PC, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _st(store):
    return ["--store", store] if store and store != "current" else []


def _with_image(ctx, argv, img, timeout=120):
    r = ctx.run(argv + ["--image", img], timeout=timeout)
    h = ctx.run(["sh", "-c", 'test -f "$1" && echo "image sha256 $(sha256sum "$1" | cut -d" " -f1)"', "x", img])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (h.get("out") or "")
    return r


def act_run_fixture(ctx, fixture):
    return _with_image(ctx, [PC, "run", fixture], os.path.join(ctx.out, "image.bin"))


def act_store_readback(ctx, workload):
    return _with_image(ctx, [PC, "store", workload], os.path.join(ctx.out, "image.bin"))


def act_run_cut(ctx, schedule):
    return _with_image(ctx, [PC, "cut", schedule], os.path.join(ctx.out, "image.bin"))


def act_capture_cut(ctx, spi, digital, workload):
    return _both(ctx.run([PC, "capture", spi, digital, "--workload", workload]))


def act_sweep(ctx, workload, store="current"):
    return _both(ctx.run([PC, "sweep", workload] + _st(store), timeout=600))


def act_gc_timing(ctx, schedule, mode):
    return _both(ctx.run([PC, "gc", schedule, "--mode", mode]))


def act_shrink(ctx, trace, store="current"):
    out = os.path.join(ctx.out, "shrunk.json")
    r = ctx.run([PC, "shrink", trace, "-o", out] + _st(store), timeout=600)
    c = ctx.run(["sh", "-c", 'echo "events $(grep -o \'"ev"\' "$1" | wc -l)"', "x", out])
    p = ctx.run([PC, "replay", out] + _st(store))
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (c.get("out") or "") + (p.get("out") or "") + \
        (p.get("err") or "") + "replay exit %s\n" % p.get("rc")
    return r


def act_replay_trace(ctx, trace, store="current"):
    return _both(ctx.run([PC, "replay", trace] + _st(store)))


def act_migrate(ctx, dir, name):
    out = os.path.join(ctx.out, "v2")
    r = ctx.run([PC, "migrate", dir, "-o", out])
    c = ctx.run(["cat", os.path.join(out, name)])
    x = _with_image(ctx, [PC, "run", os.path.join(out, name)], os.path.join(ctx.out, "image.bin"))
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + "migrate exit %s\n" % r.get("rc") + \
        (c.get("out") or "") + x["result"]
    return r


def act_replay_pack(ctx, store="current"):
    return _both(ctx.run([PC, "replay", "regression"] + _st(store), timeout=600))


def act_run_tests(ctx):
    return ctx.run(["sh", "-c", BUILD + " && ctest --test-dir build --output-on-failure"], timeout=900)
