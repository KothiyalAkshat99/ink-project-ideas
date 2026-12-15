# Reference CLI adapter for qsplit (ranked-queue-delay-decomposition), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and flag
# below is a GUESS.
import os
import random
import shutil

BUILD = "go build -o qsplit ./cmd/qsplit"          # GUESS: could be `go build -o qsplit .`
EXE = "./qsplit"
ENV = {"GOPROXY": "off", "GOTOOLCHAIN": "local"}   # from s9 also GOFLAGS=-mod=vendor (klauspost/compress)


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _off(offsets):
    return ["--offsets", offsets] if offsets else []          # GUESS


def act_lifecycle(ctx, file, trace_id=None):
    return _both(ctx.run([EXE, "jobs", "--lifecycle", file] + (["--trace", trace_id] if trace_id else []), env=ENV))


def act_phases(ctx, files, offsets=None, trace_id=None, format=None):
    a = [EXE, "phases"] + _off(offsets) + (["--trace", trace_id] if trace_id else [])
    if format == "json":
        a.append("--json")
    return _both(ctx.run(a + list(files), env=ENV))


def act_compare(ctx, before, after, offsets=None):
    return _both(ctx.run([EXE, "compare"] + _off(offsets) + [before, after], env=ENV))


def act_tail(ctx, file, offsets=None, per_worker_own=False):
    a = [EXE, "tail", "--p", "99"] + _off(offsets) + (["--per-worker-own"] if per_worker_own else [])
    return _both(ctx.run(a + [file], env=ENV))


def _case(ctx, file, offsets):
    out = os.path.join(ctx.out, "case")
    r = ctx.run([EXE, "case"] + _off(offsets) + ["-o", out, file], env=ENV)
    return r, out


def act_make_case(ctx, file, offsets=None):
    r, out = _case(ctx, file, offsets)
    texts = []
    for root, _dirs, names in sorted(os.walk(out)):
        for n in sorted(names):
            texts.append(ctx.read(os.path.join(root, n)))
    r["result"] = "\n".join(texts) if texts else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_case_phases(ctx, file, offsets=None):
    _r, out = _case(ctx, file, offsets)
    return _both(ctx.run([EXE, "phases", out], env=ENV))     # the case alone, no offsets file


def act_ingest_day(ctx, folder, order, offsets=None):
    files = sorted(os.path.join(folder, n) for n in os.listdir(folder) if n.endswith(".zst"))
    if order == "reverse":
        files.reverse()
    elif order == "shuffle":
        random.Random(18).shuffle(files)
    return _both(ctx.run([EXE, "ingest"] + _off(offsets) + files, env=ENV, timeout=300))


def act_recipe_rerun(ctx, file, offsets):
    recipe = os.path.join(ctx.out, "recipe.json")
    ctx.run([EXE, "recipe", "save", "-o", recipe, "--tail", "p99"] + _off(offsets) + [file], env=ENV)
    return _both(ctx.run([EXE, "recipe", "run", recipe], env=ENV))


def act_recipe_changed_input(ctx, file, offsets, changed_file):
    work = os.path.join(ctx.out, "in")
    os.makedirs(work, exist_ok=True)
    mine = os.path.join(work, os.path.basename(file))
    shutil.copyfile(file, mine)
    recipe = os.path.join(ctx.out, "recipe.json")
    ctx.run([EXE, "recipe", "save", "-o", recipe, "--tail", "p99"] + _off(offsets) + [mine], env=ENV)
    shutil.copyfile(changed_file, mine)
    return _both(ctx.run([EXE, "recipe", "run", recipe], env=ENV))


def act_read_runbook(ctx):
    for name in ("RUNBOOK.md", "docs/RUNBOOK.md", "README.md"):
        if os.path.exists(name):
            return _both(ctx.run(["cat", name]))
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
