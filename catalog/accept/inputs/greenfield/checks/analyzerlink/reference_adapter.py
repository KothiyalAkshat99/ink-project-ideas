# Reference CLI adapter for analyzerlink, hand-written 2026-12-12 against the idea file's "Test surface"
# (`analyzerlink serve`, `analyzerlink sim`, `analyzerlink learn|approve|drift|history|stats|replay|retro`). No build
# exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. Journal and hand-off files go to ctx.out.
import os
import shlex

BUILD = "npm ci --offline && npm run build && npm test"
CLI = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(CLI + ["--help"])


def _learn_approve(ctx, captures, analyser, home):
    a = CLI + ["learn", "--home", home, "--analyser", analyser]
    for c in captures:
        a += [c]
    ctx.run(a)
    return ctx.run(CLI + ["approve", "--home", home, "--analyser", analyser])


def act_replay(ctx, capture, analyser, analysers, transport, report, learn_from=None, rules=None, orders=None, crash_after=None):
    home = os.path.join(ctx.out, "home")
    q = shlex.quote
    if learn_from:
        _learn_approve(ctx, learn_from, analyser, home)
    serve = f"{' '.join(CLI)} serve --home {q(home)} --analysers {q(analysers)}"
    if rules:
        serve += f" --rules {q(rules)}"
    if orders:
        serve += f" --orders {q(orders)}"
    sim = f"{' '.join(CLI)} sim --home {q(home)} --analyser {q(analyser)} --transport {q(transport)} --capture {q(capture)}"
    if crash_after:
        script = (f"{serve} & P=$!; sleep 2; {sim} --stop-after {int(crash_after)}; kill -9 $P; sleep 1; "
                  f"{serve} & P=$!; sleep 2; {sim} --skip {int(crash_after)}; sleep 2; kill $P")
    else:
        script = f"{serve} & P=$!; sleep 2; {sim} --print-responses > {q(ctx.out)}/responses.txt; sleep 2; kill $P"
    if report == "results":
        script += f"; {' '.join(CLI)} results --home {q(home)} --csv"
    elif report == "stats":
        script += f"; {' '.join(CLI)} stats --home {q(home)}"
    elif report == "responses":
        script += f"; cat {q(ctx.out)}/responses.txt"
    elif report.startswith("history:"):
        script += f"; {' '.join(CLI)} history --home {q(home)} {q(report.split(':', 1)[1])}"
    elif report.startswith("replay_from:"):
        script += f"; {' '.join(CLI)} replay --home {q(home)} --from {q(report.split(':', 1)[1])} --dry-run --csv"
    r = ctx.run(["sh", "-c", script], timeout=600)
    r["result"] = r["out"]
    return r


def act_learn(ctx, captures, analyser):
    r = ctx.run(CLI + ["learn", "--home", os.path.join(ctx.out, "home"), "--analyser", analyser] + list(captures))
    r["result"] = r["out"]
    return r


def act_drift(ctx, approved_from, new_capture, analyser):
    home = os.path.join(ctx.out, "home")
    _learn_approve(ctx, approved_from, analyser, home)
    r = ctx.run(CLI + ["drift", "--home", home, "--analyser", analyser, new_capture])
    r["result"] = r["out"]
    return r


def act_retrospective(ctx, lis_export):
    r = ctx.run(CLI + ["retro", "--lis-export", lis_export, "--csv"])
    r["result"] = r["out"]
    return r
