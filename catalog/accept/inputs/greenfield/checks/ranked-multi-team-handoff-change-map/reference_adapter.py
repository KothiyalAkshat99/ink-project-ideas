# Reference CLI adapter for handoffdiff, hand-written 2026-12-11 against the idea file's "Test surface". No build
# exists yet: a worked example for the check_adapter LLM; every flag below is a GUESS.
# Planned CLI (Node 20, TypeScript compiled to dist/): handoffdiff [--repo DIR] list [--rev R] [--team T] [--json] |
#   ack --team T REV | acks | diff --team T [--json] | impact --team T [--json] | questions import CSV |
#   questions add ID --team T TEXT | questions resolve TEXT-OR-QID | questions list [--open] |
#   merge OURS THEIRS | conflicts | resolve ID FIELD VALUE | show ID | evidence --team T |
#   evidence extract ID --team T -o FILE | report --team T --format md|json -o FILE
# Every action starts from a fresh clone of the bundle it names, with every remote branch as a local branch.
import os
import shlex

BUILD = "npm ci --offline --no-audit --no-fund && npx tsc -p ."
CLI = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(CLI + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _clone(ctx, bundle, name="repo"):
    repo = os.path.join(ctx.out, name)
    script = ('git clone -q "$0" "$1" && cd "$1" && git config user.name "Daniel Osei" && '
              'git config user.email daniel.osei@charger.example && '
              'for b in $(git for-each-ref --format="%(refname:strip=3)" refs/remotes/origin); do '
              '[ "$b" = HEAD ] || [ "$b" = main ] || git branch -q --track "$b" "origin/$b"; done')
    ctx.run(["sh", "-c", script, bundle, repo])
    return repo


def _hd(ctx, repo, *args, **kw):
    return ctx.run(CLI + ["--repo", repo] + [str(a) for a in args], **kw)


def _acks(ctx, repo, acks):
    outs = []
    for team, rev in acks or []:
        outs.append(_hd(ctx, repo, "ack", "--team", team, rev))
    return outs


def act_list_commitments(ctx, repo, rev=None, team=None):
    r = _clone(ctx, repo)
    a = ["list", "--json"] + (["--rev", rev] if rev else []) + (["--team", team] if team else [])
    return _both(_hd(ctx, r, *a))


def _sh(ctx, repo, steps, **kw):
    """Runs several CLI calls in one shell so the person's whole sequence is one product transcript; the exit code
    is the first failing step's (0 if none)."""
    cli = " ".join(shlex.quote(c) for c in CLI + ["--repo", repo])
    body = "rc=0; " + " ".join(cli + " " + " ".join(shlex.quote(str(x)) for x in st) + ' || { [ $rc = 0 ] && rc=$?; }; '
                               for st in steps) + "exit $rc"
    return ctx.run(["sh", "-c", body], **kw)


def act_record_acks(ctx, repo, acks):
    r = _clone(ctx, repo)
    steps = [["ack", "--team", team, rev] for team, rev in acks] + [["acks"]]
    return _both(_sh(ctx, r, steps))


def act_team_diff(ctx, repo, acks, team):
    r = _clone(ctx, repo)
    _acks(ctx, r, acks)
    return _both(_hd(ctx, r, "diff", "--team", team, "--json"))


def act_team_impact(ctx, repo, acks, team):
    r = _clone(ctx, repo)
    _acks(ctx, r, acks)
    return _both(_hd(ctx, r, "impact", "--team", team, "--json", timeout=60))


def act_questions(ctx, repo, jira=None, commands=None, update=None, open_only=False):
    r = _clone(ctx, repo)
    steps = [["questions", "import", jira]] if jira else []
    for cmd in commands or []:
        if cmd[0] == "add":
            steps.append(["questions", "add", cmd[1], "--team", cmd[2], cmd[3]])
        elif cmd[0] == "resolve":
            steps.append(["questions", "resolve", cmd[1]])
    listing = [["questions", "list"] + (["--open"] if open_only else [])]
    if not update:
        return _both(_sh(ctx, r, steps + listing))
    if steps:
        _sh(ctx, r, steps)
    ctx.run(["git", "-C", r, "pull", "-q", "--ff-only", update, "main"])
    return _both(_sh(ctx, r, listing))


def act_merge_branches(ctx, repo, ours, theirs, look, resolutions=None):
    r = _clone(ctx, repo)
    ctx.run(["git", "-C", r, "checkout", "-q", ours])
    _hd(ctx, r, "merge", ours, theirs)
    for cid, field, value in resolutions or []:
        _hd(ctx, r, "resolve", cid, field, value)
    if look == "conflicts":
        return _both(_hd(ctx, r, "conflicts"))
    return _both(_hd(ctx, r, "show", look))


def act_evidence_check(ctx, repo, acks, team):
    r = _clone(ctx, repo)
    _acks(ctx, r, acks)
    return _both(_hd(ctx, r, "evidence", "--team", team))


def act_extract_evidence(ctx, repo, acks, team, commitment):
    r = _clone(ctx, repo)
    _acks(ctx, r, acks)
    out = os.path.join(ctx.out, "evidence-" + commitment + ".pdf")
    cli = " ".join(shlex.quote(c) for c in CLI + ["--repo", r, "evidence", "extract", commitment, "--team", team,
                                                   "-o", out])
    return _both(ctx.run(["sh", "-c", cli + " && sha256sum " + shlex.quote(out)]))


def act_team_report(ctx, repo, acks, team, format, jira=None):
    r = _clone(ctx, repo)
    _acks(ctx, r, acks)
    if jira:
        _hd(ctx, r, "questions", "import", jira)
    out = os.path.join(ctx.out, "report-" + team + "." + format)
    x = _hd(ctx, r, "report", "--team", team, "--format", format, "-o", out, timeout=120)
    if x.get("rc") == 0 and os.path.exists(out):
        x["result"] = ctx.read(out)
    else:
        _both(x)
    return x


def act_run_tests(ctx):
    return _both(ctx.run(["npm", "test", "--silent"], timeout=600))
