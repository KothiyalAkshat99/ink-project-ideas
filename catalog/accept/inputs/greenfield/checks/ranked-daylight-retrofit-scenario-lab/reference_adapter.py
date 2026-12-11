# Reference CLI adapter for lumengrid (ranked-daylight-retrofit-scenario-lab), written by hand against the PLANNED
# test surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import shutil

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j 4"
BIN = [os.path.abspath("build/lumengrid")]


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


def act_lumen_task(ctx, task, room=None, site=None, furniture=None, layout=None, other=None, points=None, loggers=None,
                   proposal=None, desks=None, occupancy=None, scenario=None, stage=None, edit=None, options=None):
    if task == "run_tests":
        return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"])
    if task in ("scenario", "export"):
        proj = os.path.join(ctx.out, "proj")
        shutil.rmtree(proj, ignore_errors=True)
        for d in stage or []:
            shutil.copytree(d, proj, dirs_exist_ok=True)
        if task == "export":
            return ctx.run(BIN + ["export", scenario, "--out", os.path.join(ctx.out, "pack")], cwd=proj)
        ctx.run(BIN + ["scenario", "save", scenario], cwd=proj)
        if edit:
            with open(os.path.join(proj, edit), "a", encoding="utf-8") as f:
                f.write("\n")
        return ctx.run(BIN + ["scenario", "open", scenario] + _opts(options), cwd=proj)
    if layout and layout.endswith(".ies"):        # a bare IES file: wrap it in a one-luminaire layout
        import json
        shutil.copy(layout, os.path.join(ctx.out, "single.ies"))
        layout = os.path.join(ctx.out, "single-layout.json")
        with open(layout, "w", encoding="utf-8") as f:
            json.dump({"name": "single", "maintenance_factor": 0.8, "luminaires": [
                {"id": "X1", "ies": "single.ies", "x": 4.0, "y": 3.0, "z": 2.95, "rotation_deg": 0}]}, f)
    args = BIN + [task]
    for flag, v in (("--room", room), ("--site", site), ("--furniture", furniture), ("--layout", layout),
                    ("--other", other), ("--points", points), ("--loggers", loggers), ("--proposal", proposal),
                    ("--desks", desks), ("--occupancy", occupancy)):
        if v:
            args += [flag, v]
    if task == "render":
        args += ["--png", os.path.join(ctx.out, "grid.png")]
    return ctx.run(args + _opts(options))


UNSUPPORTED = {}
