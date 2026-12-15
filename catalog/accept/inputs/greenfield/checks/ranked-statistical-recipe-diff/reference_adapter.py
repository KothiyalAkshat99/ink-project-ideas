# Reference CLI adapter for recipediff, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = ["python3 -m venv .venv", ".venv/bin/pip install --no-index --find-links wheels -e ."]
R = ".venv/bin/recipediff"


def smoke(ctx):
    return ctx.run([R, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_recipe(ctx, recipe, root, workers=None):
    a = [R, "run", recipe, "--root", root] + (["--workers", str(workers)] if workers else [])
    return _both(ctx.run(a, timeout=600))


def act_trace_episode(ctx, recipe, root, epikey):
    return _both(ctx.run([R, "trace", recipe, str(epikey), "--root", root]))


def act_diff_recipes(ctx, a, b, root):
    return _both(ctx.run([R, "diff", a, b, "--root", root]))


def act_changed_rows(ctx, a, b, root):
    return _both(ctx.run([R, "diff", a, b, "--root", root, "--rows"]))


def act_validate_recipe(ctx, recipe):
    return _both(ctx.run([R, "validate", recipe]))


def act_run_json(ctx, recipe, root):
    r = ctx.run([R, "run", recipe, "--root", root, "--json"])
    r["result"] = r.get("out") or ""
    return r


def act_write_memo(ctx, recipes, root):
    out = os.path.join(ctx.out, "memo.md")
    r = ctx.run([R, "memo"] + list(recipes) + ["--root", root, "-o", out], timeout=600)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    return ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=600)
