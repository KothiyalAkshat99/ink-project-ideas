# Reference CLI adapter for audio-dsp-language-and-compiler, hand-written 2026-12-11 (enrichment batch 3) for an
# ASSUMED CLI (no build exists yet; per session the check_adapter LLM writes the real one from README/help):
#   build/patchc render PATCH [--in WAV] [--events EV] [--seconds S] [--engine evaluator|compiled] [--block N] -o OUT
#   build/patchc spectrum WAV --size N --window hann|rect
#   build/patchc live PATCH --headless --events EV --reload-at N PATCH ... --frames N --record W --state J --screenshot P
#   build/patchc build PATCH -o LIB.so ; build/patchhost LIB.so IN OUT --block N
#   build/patchc pkg PATCH --library DIR -o PKGDIR ; render --library DIR [--preset FILE]
# Renders are measured with her tools/wavstat.py (the `wavstat` input), run as a separate command.
import os

BUILD = ["cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release", "cmake --build build"]
PC = "build/patchc"


def smoke(ctx):
    return ctx.run([PC, "--help"])


def _measure(ctx, wavstat, wav, m):
    cmd = ["python3", wavstat, wav]
    for k in ("from", "to", "first", "goertzel"):
        if k in (m or {}):
            cmd += ["--" + k, str(m[k])]
    return ctx.run(cmd + ["--only", m["key"]])


def _render_args(patch, input="", events="", seconds="", engine="", block=""):
    a = ["render", patch]
    a += ["--in", input] if input else []
    a += ["--events", events] if events else []
    a += ["--seconds", str(seconds)] if seconds else []
    a += ["--engine", engine] if engine else []
    a += ["--block", str(block)] if block else []
    return a


def act_render_measure(ctx, patch, wavstat, measure, input="", events="", seconds="", engine="", block=""):
    out = os.path.join(ctx.out, "out.wav")
    r = ctx.run([PC] + _render_args(patch, input, events, seconds, engine, block) + ["-o", out], timeout=300)
    if r["rc"] != 0 or not os.path.exists(out):
        return r
    return _measure(ctx, wavstat, out, measure)


def act_render_messages(ctx, patch, input="", events="", options=None):
    extra = []
    for o in options or []:
        extra += ["--engine", "compiled"] if "compiled" in o else (["--guard"] if "guard" in o else [])
    r = ctx.run([PC] + _render_args(patch, input, events, "1") + extra + ["-o", os.path.join(ctx.out, "out.wav")])
    r["result"] = r["out"] + r["err"]
    return r


def act_live_session(ctx, patch, events, reloads, frames, part, wavstat="", measure=None):
    w, j, p = (os.path.join(ctx.out, n) for n in ("live.wav", "state.json", "scope.png"))
    cmd = [PC, "live", patch, "--headless", "--events", events, "--frames", str(frames), "--record", w,
           "--state", j, "--screenshot", p]
    for rl in reloads or []:
        cmd += ["--reload-at", str(rl["at"]), rl["patch"]]
    r = ctx.run(cmd, env={"SDL_VIDEODRIVER": "offscreen", "SDL_AUDIODRIVER": "dummy"})
    if part == "wav" and os.path.exists(w):
        return _measure(ctx, wavstat, w, measure)
    if part == "state" and os.path.exists(j):
        r["result"] = ctx.read(j)
    if part == "screenshot" and os.path.exists(p):
        return ctx.run(["file", p])
    return r


def act_spectrum(ctx, wav, size, window):
    return ctx.run([PC, "spectrum", wav, "--size", str(size), "--window", window])


def act_host_render(ctx, patch, input, block, wavstat, measure=None):
    lib, out = os.path.join(ctx.out, "libpatch.so"), os.path.join(ctx.out, "host.wav")
    b = ctx.run([PC, "build", patch, "-o", lib])
    if b["rc"] != 0:
        return b
    h = ctx.run(["build/patchhost", lib, input, out, "--block", str(block)])
    if not measure or not os.path.exists(out):
        return h
    return _measure(ctx, wavstat, out, measure)


def act_package_render(ctx, patch, library, wavstat, measure=None, preset="", from_package=False):
    out = os.path.join(ctx.out, "out.wav")
    if from_package:
        pkg = os.path.join(ctx.out, "pkg")
        ctx.run([PC, "pkg", patch, "--library", library, "-o", pkg])
        r = ctx.run([PC, "render", os.path.join(pkg, os.path.basename(patch)), "--library", pkg, "--seconds", "1", "-o", out])
    else:
        r = ctx.run([PC, "render", patch, "--library", library, "--seconds", "1"] + (["--preset", preset] if preset else []) + ["-o", out])
    if not measure or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    return _measure(ctx, wavstat, out, measure)


UNSUPPORTED = {}
