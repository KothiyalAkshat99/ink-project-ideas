# Reference CLI adapter for pincheck (ranked-code-review-experiment-attachment), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI (run inside the reviewed repo): pincheck add NAME --series DIR --patch NNNN --file F (--line N | --match T)
#   --check CHECK.json | list | run NAME | replay NAME | reanchor --series DIR | run --all | history NAME [--json]
#   | bundle NAME --out TAR | replay-bundle TAR | doctor | import CSV --series DIR --root DIR | queue | export
import glob
import os

GITENV = {"GIT_COMMITTER_NAME": "Hamid Karimi", "GIT_COMMITTER_EMAIL": "hamid.karimi@fenlane.example",
          "GIT_COMMITTER_DATE": "2026-09-20T09:00:00+01:00", "GIT_AUTHOR_DATE": "2026-09-20T09:00:00+01:00",
          "GIT_CONFIG_NOSYSTEM": "1", "TZ": "UTC", "SOURCE_DATE_EPOCH": "1790150400"}


def _exe(ctx):
    return ["node", os.path.join(ctx.src, "dist/cli.js")]


def smoke(ctx):
    return ctx.run(_exe(ctx) + ["--help"])


def _text(r):
    return (r.get("out") or "") + (r.get("err") or "")


def act_review(ctx, bundle, checks, steps, series_v1=None, series_v2=None, series_v21=None, series_v3=None,
               series_zones=None, archive_checks=None, pins=None, report="all"):
    series = {"v1": series_v1, "v2": series_v2, "v2.1": series_v21, "v3": series_v3, "zones": series_zones}
    repo = os.path.join(ctx.out, "repo")
    ctx.run(["git", "clone", "-q", bundle, repo], env=GITENV)
    base = _text(ctx.run(["git", "rev-parse", "HEAD"], cwd=repo)).strip()
    state = {"on": None}
    exe = _exe(ctx)

    def checkout(v):
        if state["on"] != v:
            ctx.run(["git", "checkout", "-q", "-f", "-B", "series-" + v.replace(".", "_"), base], cwd=repo, env=GITENV)
            ctx.run(["git", "am", "-q"] + sorted(glob.glob(os.path.join(series[v], "*.patch"))), cwd=repo, env=GITENV)
            state["on"] = v

    def check_json(c):
        if c.startswith("archive:"):
            return os.path.join(archive_checks, c[8:] + ".check.json")
        return os.path.join(checks, c + ".check.json")

    errs = []

    def pc(*a, timeout=None):
        r = ctx.run(exe + list(a), cwd=repo, env=GITENV, timeout=timeout)
        errs.append(r.get("err") or "")
        return r

    outs = []
    for k, step in enumerate(steps, 1):
        w = step.split()
        verb = w[0]
        res = ""
        if verb == "add":
            name, v, patch, f, line, c = w[1:7]
            checkout(v)
            res = _text(pc("add", name, "--series", series[v], "--patch", patch, "--file", f, "--line", line, "--check", check_json(c)))
        elif verb == "add-match":
            head, text = step.split(" :: ", 1)
            name, v, patch, f, c = head.split()[1:6]
            checkout(v)
            res = _text(pc("add", name, "--series", series[v], "--patch", patch, "--file", f, "--match", text, "--check", check_json(c)))
        elif verb == "list":
            res = _text(pc("list"))
        elif verb == "state":
            res = _text(ctx.run(["sh", "-c", "find .pincheck -type f | sort"], cwd=repo))
        elif verb == "run":
            checkout(w[2])
            res = _text(pc("run", w[1], timeout=120))
        elif verb == "replay":
            res = _text(pc("replay", w[1], timeout=120))
        elif verb == "reanchor":
            checkout(w[1])
            res = _text(pc("reanchor", "--series", series[w[1]]))
        elif verb == "run-all":
            checkout(w[1])
            res = _text(pc("run", "--all", timeout=300))
        elif verb == "history":
            res = _text(pc("history", w[1]))
        elif verb == "history-json":
            res = _text(pc("history", w[1], "--json"))
        elif verb == "bundle":
            tar = os.path.join(ctx.out, w[1] + ".tar")
            res = _text(pc("bundle", w[1], "--out", tar))
            res += "\n-- files --\n" + _text(ctx.run(["tar", "-tf", tar]))
            res += "\n-- contents --\n" + _text(ctx.run(["tar", "-xOf", tar]))
        elif verb == "replay-bundle":
            checkout(w[2])
            res = _text(pc("replay-bundle", os.path.join(ctx.out, w[1] + ".tar"), timeout=120))
        elif verb == "check-files":
            res = _text(pc("doctor"))
        elif verb == "import-csv":
            checkout("v1")
            res = _text(pc("import", pins, "--series", series["v1"], "--root", os.path.dirname(checks.rstrip("/"))))
        elif verb == "queue":
            res = _text(pc("queue"))
        elif verb == "export":
            res = _text(pc("export"))
        elif verb == "readme":
            readmes = sorted(glob.glob(os.path.join(ctx.src, "README*")))
            res = "== README ==\n" + (ctx.read(readmes[0]) if readmes else "")
        outs.append("== step %d: %s ==\n%s" % (k, verb, res))
    result = outs[-1].split("\n", 1)[1] if report == "last" else "\n".join(outs)
    # err carries pincheck's stderr only, so a crash in any step is seen by the harness
    return {"rc": 0, "out": "", "err": "\n".join(e for e in errs if e), "result": result}


def act_run_tests(ctx):
    return ctx.run(["npm", "test"], timeout=900)
