# Reference CLI adapter for shiptrain (ranked-release-dependency-simulator), written by hand against the PLANNED test
# surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import shutil

BUILD = "npm ci --offline && npm run build"
BIN = ["node", os.path.abspath("dist/cli.js")]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def act_st_task(ctx, task, stage=None, extra_changesets=None, options=None):
    if task == "run_tests":
        return ctx.run(["npx", "vitest", "run"])
    ws = os.path.join(ctx.out, "ws")
    shutil.rmtree(ws, ignore_errors=True)
    for d in stage or []:
        shutil.copytree(d, ws, dirs_exist_ok=True)
    if extra_changesets:
        shutil.copytree(extra_changesets, os.path.join(ws, ".changeset"), dirs_exist_ok=True)
    args = BIN + [task, "--repo", ws]
    if task == "export":
        args += ["--out", os.path.join(ctx.out, "worksheet")]
    r = ctx.run(args + _opts(options))
    if task == "export":
        for d, _, fs in sorted(os.walk(os.path.join(ctx.out, "worksheet"))):
            for f in sorted(fs):
                print(f"== {f}")
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    print(fh.read())
    return r


UNSUPPORTED = {}
