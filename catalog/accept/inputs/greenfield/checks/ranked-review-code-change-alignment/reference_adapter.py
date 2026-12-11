# Reference CLI adapter for tracegate (ranked-review-code-change-alignment), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and
# flag below is a GUESS. Exception stores and batch progress files always go under ctx.out (fresh per action).
import os

BUILD = "go build -mod=vendor -o tracegate ."
EXE = "./tracegate"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _record(ctx, store, exceptions, protocols, pr="412"):
    for e in exceptions or []:
        ctx.run([EXE, "exception", "add", "--store", store, "--pr", pr, "--req", e["req"], "--protocol", e["protocol"],
                 "--owner", e["owner"], "--date", str(e["date"]), "--protocols", protocols], env=ENV)


def act_changed_functions(ctx, diff, old_tree, new_tree):
    return _both(ctx.run([EXE, "functions", "--diff", diff, "--old", old_tree, "--new", new_tree], env=ENV))


def act_impact(ctx, diff, old_tree, new_tree, srs, junit=None, coverage=None, protocols=None, exceptions=None,
               count_generic=False):
    store = os.path.join(ctx.out, "exceptions.json")
    _record(ctx, store, exceptions, protocols)
    a = [EXE, "impact", "--diff", diff, "--old", old_tree, "--new", new_tree, "--srs", srs, "--store", store]
    a += (["--junit", junit] if junit else []) + (["--coverage", coverage] if coverage else [])
    a += (["--protocols", protocols] if protocols else []) + (["--count-generic"] if count_generic else [])
    return _both(ctx.run(a, env=ENV))


def act_add_exception(ctx, req, protocol, owner, date, protocols):
    store = os.path.join(ctx.out, "exceptions.json")
    return _both(ctx.run([EXE, "exception", "add", "--store", store, "--pr", "412", "--req", req, "--protocol", protocol,
                          "--owner", owner, "--date", str(date), "--protocols", protocols], env=ENV))


def act_list_exceptions(ctx, exceptions, protocols):
    store = os.path.join(ctx.out, "exceptions.json")
    _record(ctx, store, exceptions, protocols)
    return _both(ctx.run([EXE, "exception", "list", "--store", store], env=ENV))


def _amend(ctx, old_tree, v1_diff, v1_tree, v1_junit, v1_coverage, v2_diff, v2_tree, v2_junit, v2_coverage,
           interdiff, srs, protocols, exceptions, extra):
    store = os.path.join(ctx.out, "exceptions.json")
    _record(ctx, store, exceptions, protocols)
    ctx.run([EXE, "impact", "--pr", "412", "--diff", v1_diff, "--old", old_tree, "--new", v1_tree, "--srs", srs,
             "--junit", v1_junit, "--coverage", v1_coverage, "--protocols", protocols, "--store", store], env=ENV)
    return ctx.run([EXE, "impact", "--pr", "412", "--diff", v2_diff, "--old", old_tree, "--new", v2_tree, "--srs", srs,
                    "--junit", v2_junit, "--coverage", v2_coverage, "--protocols", protocols, "--store", store,
                    "--since", interdiff, "--prev", v1_tree] + extra, env=ENV)


def act_amend(ctx, **kw):
    return _both(_amend(ctx, extra=[], **kw))


def act_audit_report(ctx, **kw):
    out = os.path.join(ctx.out, "impact_pr412.md")
    r = _amend(ctx, extra=["--report", out], **kw)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_batch(ctx, index, srs, interrupt_after_s=None):
    state = os.path.join(ctx.out, "progress.json")
    a = [EXE, "batch", index, "--srs", srs, "--state", state]
    if interrupt_after_s:
        ctx.run(a, env=ENV, sigint_after=interrupt_after_s, timeout=120)
    return _both(ctx.run(a, env=ENV, timeout=120))


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
