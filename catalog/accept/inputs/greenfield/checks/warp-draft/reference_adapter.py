# Reference CLI adapter for warp-draft, hand-written 2026-12-11 against the CLI the idea file's "Test surface" names
# (`warp show|why|edit|floats|sheet|progress|wif|measure|diff|diff-cells|colours|gui`). No build exists yet: this is a
# worked example for the check_adapter LLM, every flag is a GUESS. The s4 editor runs under xvfb-run (machine_needs).
# Edits are written to a copy of the draft with `warp edit` (one edit per call, "undo" as its own call).
import os
import shutil

BUILD = "python3 -m compileall -q src"
EXE = ["python3", "-m", "warp"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env={"PYTHONPATH": "src"})


def _run(ctx, args, **kw):
    env = dict(kw.pop("env", None) or {})
    env.setdefault("PYTHONPATH", os.path.join(ctx.src, "src"))
    return ctx.run(EXE + args, env=env, **kw)


def _edited(ctx, draft, edits):
    if not edits:
        return draft
    copy = os.path.join(ctx.out, "edited-" + os.path.basename(draft))
    shutil.copyfile(draft, copy)
    for e in edits:
        _run(ctx, ["edit", copy] + (["--undo"] if e == "undo" else ["--set", e]))
    return copy


def act_show_draft(ctx, draft, view="grid", tile=None, edits=None):
    d = _edited(ctx, draft, edits)
    a = ["show", d, "--view", "colour" if view == "colour" else "grid"]
    if tile:
        a += ["--tile", "%dx%d" % tuple(tile)]
    return _run(ctx, a)


def act_explain_cell(ctx, draft, end, pick):
    return _run(ctx, ["why", draft, "--end", str(end), "--pick", str(pick)])


def act_export_picture(ctx, draft, format, view=None, cell_px=None):
    out = os.path.join(ctx.out, "draft." + format)
    a = ["show", draft, "--" + format, out] + (["--view", view] if view else []) + (["--cell", str(cell_px)] if cell_px else [])
    r = _run(ctx, a)
    if r["rc"] != 0:
        return r
    if format == "svg":
        r["result"] = ctx.read(out)
        return r
    return ctx.run(["file", out])


def act_find_floats(ctx, draft, min, edits=None, check_max=None):
    d = _edited(ctx, draft, edits)
    if check_max is not None:
        return _run(ctx, ["floats", d, "--check", "--max", str(check_max)])
    return _run(ctx, ["floats", d, "--min", str(min), "--csv"])


def act_loom_sheet(ctx, draft, done_through=None, empty_home=False):
    env = {}
    if empty_home:
        home = os.path.join(ctx.out, "home")
        os.makedirs(home, exist_ok=True)
        env["HOME"] = home
    d = os.path.join(ctx.out, os.path.basename(draft))
    shutil.copyfile(draft, d)
    if done_through:
        _run(ctx, ["progress", d, "--done", str(done_through)], env=env)
    return _run(ctx, ["sheet", d], env=env)


def act_next_pick(ctx, draft, done_through, reopen_with=None):
    d = os.path.join(ctx.out, os.path.basename(draft))
    shutil.copyfile(draft, d)
    _run(ctx, ["progress", d, "--done", str(done_through)])
    if reopen_with:
        shutil.copyfile(reopen_with, d)
    r = _run(ctx, ["progress", d, "--next"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_editor_replay(ctx, draft, edits, export):
    script = os.path.join(ctx.out, "edits.txt")
    with open(script, "w") as f:
        f.write("\n".join(edits) + "\n")
    state = os.path.join(ctx.out, "state.json")
    png = os.path.join(ctx.out, "canvas.png")
    r = ctx.run(["xvfb-run", "-a"] + EXE + ["gui", draft, "--replay", script, "--dump-state", state, "--export-png", png],
                env={"PYTHONPATH": os.path.join(ctx.src, "src")})
    if r["rc"] != 0:
        return r
    if export == "state":
        r["result"] = ctx.read(state)
        return r
    if export == "png":
        return ctx.run(["file", png])
    return _run(ctx, ["show", state, "--view", "grid"])


def act_diff_cells(ctx, draft_a, draft_b=None, edits=None):
    b = draft_b or _edited(ctx, draft_a, edits)
    return _run(ctx, ["diff-cells", draft_a, b])


def act_wif_import(ctx, wif, show):
    if show == "round_trip":
        mid = os.path.join(ctx.out, "rt.wif")
        _run(ctx, ["wif", "out", wif, "-o", mid])
        g = _run(ctx, ["show", mid, "--view", "grid"])
        i = _run(ctx, ["wif", "info", mid])
        g["result"] = (g.get("out") or "") + "\n" + (i.get("out") or "") + "\n" + ctx.read(mid)
        return g
    if show == "info":
        return _run(ctx, ["wif", "info", wif])
    return _run(ctx, ["show", wif, "--view", "colour" if show == "colour" else "grid"])


def act_measure_plan(ctx, plan, draft=None):
    return _run(ctx, ["measure", plan] + ([draft] if draft else []))


def act_diff_drafts(ctx, draft_a, draft_b):
    return _run(ctx, ["diff", draft_a, draft_b])


def act_colour_counts(ctx, draft):
    return _run(ctx, ["colours", draft])


def act_run_tests(ctx):
    return ctx.run(["python3", "-m", "unittest", "discover", "-s", "tests"])
