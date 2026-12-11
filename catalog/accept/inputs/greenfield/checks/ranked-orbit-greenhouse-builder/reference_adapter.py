# Reference CLI adapter for ringfarm (ranked-orbit-greenhouse-builder), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI: ringfarm sockets L [--json] | place L --crops C --put S=CROP.. | light L --orbit O [--sheet CSV]
#   [--trace S] | flow L --crops C --layout Y [--closed J] | render L --crops C --layout Y --out PNG
#   | editor L --crops C --layout Y --script F --dump-state J | score L --crops C --orbit O --layout Y
#   | compare L --crops C --orbit O --layout A --layout B | disrupt L ... --model M --runs N --seed S [--cases F]
#   | export L --crops C --orbit O --layout Y --out REPLAY
import glob
import os

EXE = ["target/release/ringfarm"]
ENV = {"CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _add(r, title, more):
    r["result"] += "\n" + title + "\n" + (more.get("out") or "") + (more.get("err") or "")
    return r


def act_sockets(ctx, level, json=False):
    return _both(ctx.run(EXE + ["sockets", level] + (["--json"] if json else []), env=ENV))


def act_place(ctx, level, crops, put):
    args = []
    for p in put:
        args += ["--put", p]
    return _both(ctx.run(EXE + ["place", level, "--crops", crops] + args, env=ENV))


def act_light(ctx, level, orbit, sheet=None, trace=None):
    extra = (["--sheet", sheet] if sheet else []) + (["--trace", str(trace)] if trace is not None else [])
    return _both(ctx.run(EXE + ["light", level, "--orbit", orbit] + extra, env=ENV))


def act_flow(ctx, level, crops, layout, closed=None):
    return _both(ctx.run(EXE + ["flow", level, "--crops", crops, "--layout", layout] + (["--closed", closed] if closed else []), env=ENV))


def act_render(ctx, level, crops, layout, pngstat):
    png = os.path.join(ctx.out, "ring.png")
    r = _both(ctx.run(EXE + ["render", level, "--crops", crops, "--layout", layout, "--out", png], env=ENV, timeout=120))
    return _add(r, "== pngstat ==", ctx.run(["python3", "-I", pngstat, png]))


def act_editor_script(ctx, level, crops, layout, script):
    sf, js = os.path.join(ctx.out, "script.txt"), os.path.join(ctx.out, "state.json")
    ctx.run(["sh", "-c", 'printf "%s\\n" "$@" > "$0"', sf] + list(script))
    r = _both(ctx.run(EXE + ["editor", level, "--crops", crops, "--layout", layout, "--script", sf, "--dump-state", js], env=ENV, timeout=120))
    r["result"] += "\n== state ==\n" + (ctx.read(js) if os.path.exists(js) else "")
    return r


def act_score(ctx, level, crops, orbit, layout):
    return _both(ctx.run(EXE + ["score", level, "--crops", crops, "--orbit", orbit, "--layout", layout], env=ENV))


def act_compare(ctx, level, crops, orbit, a, b):
    return _both(ctx.run(EXE + ["compare", level, "--crops", crops, "--orbit", orbit, "--layout", a, "--layout", b], env=ENV))


def act_disrupt(ctx, level, crops, orbit, layout, model, runs, seed):
    return _both(ctx.run(EXE + ["disrupt", level, "--crops", crops, "--orbit", orbit, "--layout", layout, "--model", model,
                                "--runs", str(runs), "--seed", str(seed)], env=ENV, timeout=300))


def act_disrupt_cases(ctx, level, crops, orbit, layout, model, cases):
    return _both(ctx.run(EXE + ["disrupt", level, "--crops", crops, "--orbit", orbit, "--layout", layout, "--model", model,
                                "--cases", cases], env=ENV, timeout=300))


def act_export_replay(ctx, level, crops, orbit, layout, replaycheck, show=False):
    out = os.path.join(ctx.out, "challenge_l07.ron")
    r = _both(ctx.run(EXE + ["export", level, "--crops", crops, "--orbit", orbit, "--layout", layout, "--out", out], env=ENV))
    _add(r, "== replaycheck ==", ctx.run(["python3", "-I", replaycheck, out, level, crops, orbit]))
    if show:
        readmes = sorted(glob.glob("README*"))
        r["result"] += "\n== README ==\n" + (ctx.read(readmes[0]) if readmes else "")
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline", "--release"], env=ENV, timeout=1800)
