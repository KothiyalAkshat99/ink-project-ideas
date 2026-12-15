# Reference CLI adapter for framescrub (ranked-ui-interaction-trace-scrubber), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and
# flag below is a GUESS (the model invents the real CLI in the chat).
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "./build/framescrub"
VIEW = "./build/framescrub-view"          # GUESS: Qt viewer as a second executable (could be `framescrub view`)
ENV = {"QT_QPA_PLATFORM": "offscreen"}


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _file(ctx, r, path):
    r["result"] = ctx.read(path) if os.path.exists(path) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_list_events(ctx, trace):
    return _both(ctx.run([EXE, "events", trace]))


def act_attach_a11y(ctx, trace, a11y):
    return _both(ctx.run([EXE, "a11y", trace, "--log", a11y]))


def act_frames(ctx, trace):
    return _both(ctx.run([EXE, "frames", trace]))


def act_view_frame(ctx, trace, frame):
    png = os.path.join(ctx.out, "frame%s.png" % frame)
    dump = os.path.join(ctx.out, "frame%s.json" % frame)
    r = ctx.run([VIEW, trace, "--frame", str(frame), "--screenshot", png, "--dump-model", dump], env=ENV)
    return _file(ctx, r, dump)


def act_slow(ctx, trace):
    return _both(ctx.run([EXE, "slow", trace]))


def act_diff_builds(ctx, before, after):
    return _both(ctx.run([EXE, "diff", before, after]))


def act_redact(ctx, trace):
    out = os.path.join(ctx.out, "redacted.trace.json")
    return _file(ctx, ctx.run([EXE, "redact", trace, "-o", out]), out)


def act_reduce(ctx, trace, component):
    out = os.path.join(ctx.out, "reduced.trace.json")
    return _file(ctx, ctx.run([EXE, "reduce", trace, "--component", component, "-o", out]), out)


def act_windows(ctx, trace):
    return _both(ctx.run([EXE, "windows", trace], timeout=240))


def _case(ctx, before, after, key):
    d = os.path.join(ctx.out, "case")
    r = ctx.run([EXE, "case", before, after, "--key", key, "-o", d])
    return r, d


def act_export_case(ctx, before, after, key):
    r, d = _case(ctx, before, after, key)
    return _file(ctx, r, os.path.join(d, "case.trace.json"))


def act_case_summary(ctx, before, after, key):
    r, d = _case(ctx, before, after, key)
    return _file(ctx, r, os.path.join(d, "summary.md"))


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    r = ctx.run(["sh", "-c", BUILD + " && ctest --test-dir build --output-on-failure"], env=ENV, timeout=900)
    return _both(r)
