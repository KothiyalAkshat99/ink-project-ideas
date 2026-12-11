# Reference CLI adapter for backportctl (ranked-git-history-rehearsal), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and flag of
# backportctl below is a GUESS. The git commands (clone, branch, worktree list, for-each-ref, status) are the fixed
# part described in actions.yaml.
import os

BUILD = "cargo build --offline --release"
EXE = os.path.abspath("target/release/backportctl")
ENV = {"GIT_AUTHOR_NAME": "Tamar Ben-David", "GIT_AUTHOR_EMAIL": "tamar@example.invalid",
       "GIT_COMMITTER_NAME": "Tamar Ben-David", "GIT_COMMITTER_EMAIL": "tamar@example.invalid",
       "CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _clone(ctx, bundle, name="repo"):
    d = os.path.join(ctx.out, name)
    ctx.run(["git", "clone", "-q", bundle, d], env=ENV)
    heads = ctx.run(["git", "-C", d, "for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin/"], env=ENV)
    for b in (heads.get("out") or "").split():
        if b.startswith("bsp-") and b != "bsp-5.15":
            ctx.run(["git", "-C", d, "branch", "-q", b, "origin/" + b], env=ENV)
    return d


def _state(ctx, repo):
    refs = ctx.run(["git", "-C", repo, "for-each-ref", "--format=%(objectname) %(refname)"], env=ENV)
    wts = ctx.run(["git", "-C", repo, "worktree", "list", "--porcelain"], env=ENV)
    st = ctx.run(["git", "-C", repo, "status", "--porcelain", "--untracked-files=no"], env=ENV)
    return ("=== git state ===\nrefs:\n" + (refs.get("out") or "") + "worktrees:\n" + (wts.get("out") or "")
            + "status:\n" + (st.get("out") or "") + "=== end ===\n")


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _with_state(ctx, r, repo):
    r["result"] = _both(r) + "\n" + _state(ctx, repo)
    return r


def act_inspect_series(ctx, bundle, series, branch):
    repo = _clone(ctx, bundle)
    r = ctx.run([EXE, "inspect", series, "--repo", repo, "--onto", branch], env=ENV)
    r["result"] = _both(r)
    return r


def act_rehearse(ctx, bundle, series, branch, upstream=None):
    repo = _clone(ctx, bundle)
    a = [EXE, "rehearse", series, "--repo", repo, "--onto", branch]
    if upstream:
        a += ["--upstream", upstream]
    return _with_state(ctx, ctx.run(a, env=ENV), repo)


def act_quick_check(ctx, bundle, series, branch):
    repo = _clone(ctx, bundle)
    r = ctx.run([EXE, "rehearse", series, "--repo", repo, "--onto", branch, "--no-worktree"], env=ENV)
    return _with_state(ctx, r, repo)


def act_deps(ctx, series, bundle=None):
    a = [EXE, "deps", series]
    if bundle:
        a += ["--repo", _clone(ctx, bundle)]
    r = ctx.run(a, env=ENV)
    r["result"] = _both(r)
    return r


def act_deps_graph(ctx, series, bundle=None):
    out = os.path.join(ctx.out, "deps.dot")
    a = [EXE, "deps", series, "--dot", out]
    if bundle:
        a += ["--repo", _clone(ctx, bundle)]
    r = ctx.run(a, env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else _both(r)
    return r


def act_pick(ctx, bundle, series, branch, patch, upstream=None):
    repo = _clone(ctx, bundle)
    a = [EXE, "pick", series, str(patch), "--repo", repo, "--onto", branch]
    if upstream:
        a += ["--upstream", upstream]
    return _with_state(ctx, ctx.run(a, env=ENV), repo)


def act_explain(ctx, bundle, series, branch):
    repo = _clone(ctx, bundle)
    r = ctx.run([EXE, "rehearse", series, "--repo", repo, "--onto", branch, "--explain"], env=ENV)
    r["result"] = _both(r)
    return r


def act_resolve_and_rehearse(ctx, bundle, series, branch, patch, path, resolved_file, replay_bundle=None):
    store = os.path.join(ctx.out, "resolutions")
    first = _clone(ctx, bundle, "repo1")
    ctx.run([EXE, "rehearse", series, "--repo", first, "--onto", branch, "--store", store, "--keep"], env=ENV)
    ctx.run([EXE, "resolve", "record", str(patch), path, resolved_file, "--repo", first, "--store", store], env=ENV)
    ctx.run([EXE, "rehearse", series, "--repo", first, "--onto", branch, "--store", store, "--approve"], env=ENV)
    second = _clone(ctx, replay_bundle or bundle, "repo2")
    r = ctx.run([EXE, "rehearse", series, "--repo", second, "--onto", branch, "--store", store], env=ENV)
    return _with_state(ctx, r, second)


def act_two_branches(ctx, bundle, series, branches):
    repo = _clone(ctx, bundle)
    logs = [os.path.join(ctx.out, "%s.log" % b) for b in branches]
    script = " ; ".join("%s rehearse %s --repo %s --onto %s > %s 2>&1 &" % (EXE, series, repo, b, log)
                        for b, log in zip(branches, logs)) + " wait"
    r = ctx.run(["sh", "-c", script], env=ENV)
    r["result"] = "".join("--- %s\n%s\n" % (b, ctx.read(log)) for b, log in zip(branches, logs)) + _state(ctx, repo)
    return r


def act_summary_screen(ctx, bundle, series, branches):
    repo = _clone(ctx, bundle)
    for b in branches:
        ctx.run([EXE, "rehearse", series, "--repo", repo, "--onto", b], env=ENV)
    r = ctx.run([EXE, "status", "--repo", repo, "--dump"], env=ENV)
    r["result"] = _both(r)
    return r


def act_interrupt(ctx, bundle, series, branch, stop_after, then, residue=None):
    repo = _clone(ctx, bundle)
    ctx.run([EXE, "rehearse", series, "--repo", repo, "--onto", branch, "--stop-after", str(stop_after)], env=ENV)
    if residue:
        wl = ctx.run(["git", "-C", repo, "worktree", "list", "--porcelain"], env=ENV)
        paths = [l[9:] for l in (wl.get("out") or "").splitlines() if l.startswith("worktree ")]
        others = [p for p in paths if os.path.realpath(p) != os.path.realpath(repo)]
        if others:
            ctx.run(["git", "-C", others[0], "apply", "--index", residue], env=ENV)
    r = ctx.run([EXE, then, "--repo", repo], env=ENV)
    return _with_state(ctx, r, repo)


def act_package_and_replay(ctx, bundle, series, branch, patch, path, resolved_file, replay_bundle):
    store = os.path.join(ctx.out, "resolutions")
    work = os.path.join(ctx.out, "series.mbox")
    ctx.run(["cp", series, work])
    first = _clone(ctx, bundle, "tamar")
    ctx.run([EXE, "rehearse", work, "--repo", first, "--onto", branch, "--store", store, "--keep"], env=ENV)
    ctx.run([EXE, "resolve", "record", str(patch), path, resolved_file, "--repo", first, "--store", store], env=ENV)
    pkg = os.path.join(ctx.out, "rehearsal-pkg")
    ctx.run([EXE, "package", work, "--repo", first, "--onto", branch, "--store", store, "-o", pkg], env=ENV)
    ctx.run(["rm", "-f", work])
    second = _clone(ctx, replay_bundle, "omer")
    r = ctx.run([EXE, "replay", pkg, "--repo", second], env=ENV)
    return _with_state(ctx, r, second)


def act_read_readme(ctx):
    r = ctx.run(["cat", "README.md"])
    r["result"] = _both(r)
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], env=ENV, timeout=900)
