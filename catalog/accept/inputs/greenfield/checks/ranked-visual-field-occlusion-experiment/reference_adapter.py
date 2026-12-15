# Reference CLI adapter for fieldmask, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
FM = ["build/fieldmask"]
OFF = {"QT_QPA_PLATFORM": "offscreen"}


def smoke(ctx):
    return ctx.run(FM + ["--help"], env=OFF)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _cfg(hmi):
    return ["--essential", os.path.join(hmi, "essential.json"), "--masks", os.path.join(hmi, "masks.json"),
            "--conditions", os.path.join(hmi, "conditions.csv")]


def act_layout(ctx, ui):
    return _both(ctx.run(FM + ["layout", ui], env=OFF))


def act_check_screen(ctx, ui, hmi, mask, condition):
    return _both(ctx.run(FM + ["check", ui, "--mask", mask, "--condition", condition] + _cfg(hmi), env=OFF))


def act_compare_masks(ctx, ui, hmi, mask_a, mask_b, condition):
    return _both(ctx.run(FM + ["compare", ui, "--mask", mask_a, "--mask", mask_b, "--condition", condition] + _cfg(hmi),
                         env=OFF))


def act_tasks(ctx, hmi, mask, condition):
    return _both(ctx.run(FM + ["tasks", os.path.join(hmi, "tasks.json"), "--ui-dir", os.path.join(hmi, "ui"),
                               "--mask", mask, "--condition", condition] + _cfg(hmi), env=OFF))


def act_access(ctx, ui, hmi, mask, condition):
    return _both(ctx.run(FM + ["access", ui, "--mask", mask, "--condition", condition] + _cfg(hmi), env=OFF))


def act_render(ctx, ui, hmi, mask, condition):
    png = os.path.join(ctx.out, "evidence.png")
    ctx.run(FM + ["render", ui, "--mask", mask, "--condition", condition, "-o", png] + _cfg(hmi), env=OFF)
    r = ctx.run(["file", "-b", png])
    r["result"] = r.get("out") or ""
    return r


def act_batch(ctx, hmi):
    out = os.path.join(ctx.out, "batch.csv")
    r = ctx.run(FM + ["batch", os.path.join(hmi, "ui"), "-o", out] + _cfg(hmi), env=OFF, timeout=300)
    c = ctx.run(["cat", out])
    r["result"] = c.get("out") or ""
    return r


def act_export_pack(ctx, hmi):
    out = os.path.join(ctx.out, "pack")
    r = ctx.run(FM + ["export", os.path.join(hmi, "ui"), "--out", out] + _cfg(hmi), env=OFF, timeout=300)
    c = ctx.run(["sh", "-c", 'cd "$1" && find . -type f | sort && cat $(find . -name "*.csv" | sort)', "x", out])
    r["result"] = (c.get("out") or "") + (r.get("err") or "")
    return r


def act_old_pixel_mask(ctx, ui):
    return _both(ctx.run(FM + ["check", ui, "--radius-px", "200"], env=OFF))


def act_run_tests(ctx):
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], env=OFF, timeout=600)
