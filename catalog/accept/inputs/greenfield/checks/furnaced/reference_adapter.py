# Reference CLI adapter for furnaced, hand-written 2026-12-12 against the idea file's "Test surface"
# (`furnaced` daemon + `furnacectl` socket client). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS. Each action starts its own daemon on a socket in ctx.out and stops it at the end.
import os
import shlex

BUILD = "cmake -S . -B build && cmake --build build"
D = "build/furnaced"
CTL = "build/furnacectl"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _script(ctx, lines, timeout=600):
    sock = os.path.join(ctx.out, "furnaced.sock")
    store = os.path.join(ctx.out, "store")
    q = shlex.quote
    sh = [f"{D} --socket {q(sock)} --store {q(store)} --replay-fast & DPID=$!",
          f"for i in $(seq 50); do [ -S {q(sock)} ] && break; sleep 0.1; done"]
    sh += [f"{CTL} --socket {q(sock)} " + " ".join(q(a) for a in l) for l in lines]
    sh += [f"{CTL} --socket {q(sock)} shutdown >/dev/null 2>&1; wait $DPID"]
    return ctx.run("\n".join(sh), timeout=timeout)


def _setup(recipes, registers):
    lines = [["recipe", "add", r] for r in recipes]
    lines += [["register", "import", g] for g in registers]
    return lines


def _runlines(furnace, recipe, load, recorder, override=""):
    start = ["start", furnace, "--recipe", recipe, "--load", load, "--recorder", recorder]
    if override:
        start += ["--override", override]
    return [start, ["wait", furnace], ["run", "show", load]]


def smoke(ctx):
    return ctx.run([D, "--help"])


def act_recipe_check(ctx, files):
    return _both(ctx.run([CTL, "recipe", "check"] + list(files)))


def act_recipe_diff(ctx, old, new):
    return _both(_script(ctx, [["recipe", "add", old], ["recipe", "add", new], ["recipe", "diff", "--from", old, "--to", new]]))


def act_recipe_list(ctx, files):
    return _both(_script(ctx, [["recipe", "add", f] for f in files] + [["recipe", "list"]]))


def act_run(ctx, recipes, registers, furnace, recipe, load, recorder, override):
    return _both(_script(ctx, _setup(recipes, registers) + _runlines(furnace, recipe, load, recorder, override)))


def act_runs_query(ctx, recipes, registers, runs, query):
    lines = _setup(recipes, registers)
    for x in runs:
        lines += _runlines(x["furnace"], x["recipe"], x["load"], x["recorder"])[:2]
    q = ["runs", "list"]
    for kv in query:
        q += ["--" + kv["key"].replace("_", "-"), kv["value"]]
    return _both(_script(ctx, lines + [q]))


def act_cert_export(ctx, recipes, registers, runs, load):
    lines = _setup(recipes, registers)
    for x in runs:
        lines += _runlines(x["furnace"], x["recipe"], x["load"], x["recorder"])[:2]
    out = os.path.join(ctx.out, "cert.csv")
    r = _script(ctx, lines + [["cert", load, "--csv", out]])
    if os.path.exists(out):
        r["result"] = ctx.read(out)
        return r
    return _both(r)


def act_survey_import(ctx, classes, surveys, as_of):
    lines = [["register", "import", classes]] + [["survey", "import", s] for s in surveys]
    return _both(_script(ctx, lines + [["survey", "list", "--as-of", as_of]]))


def act_legacy_import(ctx, file):
    return _both(ctx.run([CTL, "recipe", "import-legacy", file]))


def act_multi_run(ctx, recipes, registers, adapters, runs):
    lines = _setup(recipes, registers) + [["adapter", "add", a] for a in adapters]
    for x in runs:
        lines.append(["start", x["furnace"], "--recipe", x["recipe"], "--load", x["load"], "--recorder", x["recorder"]])
    for x in runs:
        lines += [["wait", x["furnace"]], ["run", "show", x["load"]]]
    return _both(_script(ctx, lines))


def act_run_tests(ctx):
    b = ctx.run(["cmake", "--build", "build"], timeout=900)
    if b.get("rc"):
        return _both(b)
    return _both(ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=900))
