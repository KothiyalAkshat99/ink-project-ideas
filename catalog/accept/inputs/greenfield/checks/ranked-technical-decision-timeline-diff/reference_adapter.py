# Reference CLI adapter for adrtrail (ranked-technical-decision-timeline-diff), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI (all commands take --repo DIR): adrtrail list [--parser regex] | links [--broken] | diff ADR [--from REV
#   --to REV] | chain ADR | chains | history ADR | mark A-N --contradicted-by FILE | impact A-N [--no-index]
#   | branches ADR | open | show ADR --as-of DATE|COMMIT | index [--stats] | export --out DIR
import glob
import os

GOENV = {"GOFLAGS": "-mod=mod", "GOPROXY": "off", "GOSUMDB": "off", "CGO_ENABLED": "0"}
GITENV = {"GIT_AUTHOR_NAME": "Adebayo Ogunleye", "GIT_AUTHOR_EMAIL": "adebayo@ferrylink.example", "GIT_COMMITTER_NAME": "Adebayo Ogunleye",
          "GIT_COMMITTER_EMAIL": "adebayo@ferrylink.example", "GIT_AUTHOR_DATE": "2026-09-28T10:00:00+01:00",
          "GIT_COMMITTER_DATE": "2026-09-28T10:00:00+01:00", "GIT_CONFIG_NOSYSTEM": "1", "TZ": "UTC"}
NEW_ADR = ("# 1401. Retire the legacy webhook relay\n\nDate: 2026-09-28\n\n## Status\n\nProposed\n\n## Context\n\nThe relay is unused.\n\n"
           "## Decision\n\nWe will remove it.\n\n## Consequences\n\n- One less service\n")


def _exe(ctx):
    return [os.path.join(ctx.src, "bin", "adrtrail")]


def smoke(ctx):
    ctx.run(["go", "build", "-o", "bin/adrtrail", "./cmd/adrtrail"], env=GOENV, timeout=600)
    return ctx.run(_exe(ctx) + ["--help"])


def _t(r):
    return (r.get("out") or "") + (r.get("err") or "")


def act_adr(ctx, bundle, steps, logcheck=None, report="all"):
    repo = os.path.join(ctx.out, "repo")
    ctx.run(["git", "clone", "-q", bundle, repo], env=GITENV, timeout=300)
    exe = _exe(ctx) + []
    outs, errs, last = [], [], 0.0

    def run(*a, timeout=None):
        r = ctx.run(exe + list(a) + ["--repo", repo], env=GITENV, timeout=timeout)
        errs.append(r.get("err") or "")
        return r

    for k, step in enumerate(steps, 1):
        w = step.split()
        v = w[0]
        extra = ""
        if v == "list":
            r = run("list", *w[1:])
        elif v == "links":
            r = run("links", *w[1:])
        elif v == "diff":
            r = run("diff", w[1], *(["--from", w[2], "--to", w[3]] if len(w) > 3 else []))
        elif v in ("chain", "history", "branches"):
            r = run(v, w[1])
        elif v in ("chains", "open"):
            r = run(v)
        elif v == "mark":
            r = run("mark", w[1], "--contradicted-by", w[2])
        elif v == "impact":
            r = run("impact", *w[1:])
        elif v == "asof":
            r = run("show", w[1], "--as-of", w[2])
        elif v == "index":
            r = run("index", timeout=900)
        elif v == "index-stats":
            r = run("index", "--stats")
        elif v == "newcommit":
            p = os.path.join(repo, "docs", "adr", "1401-retire-the-legacy-webhook-relay.md")
            with open(p, "w") as f:
                f.write(NEW_ADR)
            ctx.run(["git", "-C", repo, "add", "-A"], env=GITENV)
            r = ctx.run(["git", "-C", repo, "commit", "-q", "-m", "adr: propose 1401"], env=GITENV)
        elif v == "export":
            d = os.path.join(ctx.out, "export")
            r = run("export", "--out", d)
            extra = _t(ctx.run(["python3", "-I", logcheck, d]))
            for f in sorted(glob.glob(os.path.join(d, "*"))):
                extra += "\n--- %s\n%s" % (os.path.basename(f), ctx.read(f))
        elif v == "readme":
            readmes = sorted(glob.glob(os.path.join(ctx.src, "README*")))
            outs.append("== step %d: readme ==\n== README ==\n%s" % (k, ctx.read(readmes[0]) if readmes else ""))
            continue
        else:
            raise ValueError("unknown step " + step)
        last = float(r.get("elapsed") or 0)
        outs.append("== step %d: %s ==\n%s%s\nexit %s" % (k, v, _t(r), ("\n" + extra) if extra else "", r.get("rc")))
    res = outs[-1].split("\n", 1)[1] if report == "last" else "\n".join(outs)
    return {"rc": 0, "out": "", "err": "\n".join(e for e in errs if e), "result": res, "elapsed": last}


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=GOENV, timeout=900)
