# Reference CLI adapter for warmcold (ranked-incremental-build-drift-watcher), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and
# flag below is a GUESS (pair, diff, locate --why, steps, watch --db --history --once, drifts --target, export, replay).
import os
import tempfile

BUILD = "go build -mod=vendor -o warmcold ."
EXE = "./warmcold"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _db():
    # outside ctx.out so same-bytes-twice compares the listing, not the database file
    return os.path.join(tempfile.mkdtemp(prefix="warmcold-db-"), "history.db")


def act_pair(ctx, a, b):
    return _both(ctx.run([EXE, "pair", a, b], env=ENV))


def act_diff(ctx, clean, warm, allow=None):
    return _both(ctx.run([EXE, "diff", clean, warm] + (["--allow", allow] if allow else []), env=ENV))


def act_locate(ctx, clean, warm, allow=None):
    return _both(ctx.run([EXE, "locate", clean, warm] + (["--allow", allow] if allow else []), env=ENV))


def act_why(ctx, clean, warm, target):
    return _both(ctx.run([EXE, "locate", clean, warm, "--why", target], env=ENV))


def act_steps(ctx, a, b):
    return _both(ctx.run([EXE, "steps", a, b], env=ENV))


def _watch(ctx, db, inbox, history, **kw):
    return ctx.run([EXE, "watch", "--db", db, "--history", history, "--once", inbox], env=ENV, **kw)


def act_watch(ctx, inbox, history):
    db = _db()
    r1 = _watch(ctx, db, inbox, history, timeout=240)
    r2 = ctx.run([EXE, "drifts", "--db", db], env=ENV)
    r1["result"] = "\n".join([r1.get("out") or "", r1.get("err") or "", r2.get("out") or "", r2.get("err") or ""])
    return r1


def act_watch_again(ctx, inbox, history):
    db = _db()
    _watch(ctx, db, inbox, history)
    return _both(_watch(ctx, db, inbox, history))


def act_watch_resume(ctx, inbox, history, late, interrupt_after_s=1.0):
    work = tempfile.mkdtemp(prefix="warmcold-inbox-")
    box = os.path.join(work, "inbox")
    ctx.run(["cp", "-a", inbox, box])
    db = _db()
    r1 = _watch(ctx, db, box, history, sigint_after=interrupt_after_s)
    r2 = _watch(ctx, db, box, history)
    dst = os.path.join(box, os.path.basename(late.rstrip("/")))
    ctx.run(["rm", "-rf", dst])
    ctx.run(["cp", "-a", late, dst])
    r3 = _watch(ctx, db, box, history)
    r4 = ctx.run([EXE, "drifts", "--db", db], env=ENV)
    r4["result"] = "\n".join((r.get("out") or "") + (r.get("err") or "") for r in (r1, r2, r3, r4))
    return r4


def act_history_query(ctx, inbox, history, target=None):
    db = _db()
    _watch(ctx, db, inbox, history, timeout=240)
    return _both(ctx.run([EXE, "drifts", "--db", db] + (["--target", target] if target else []), env=ENV))


def act_export_replay(ctx, clean, warm, allow):
    work = tempfile.mkdtemp(prefix="warmcold-pair-")
    c, w = os.path.join(work, "clean"), os.path.join(work, "warm")
    ctx.run(["cp", "-a", clean, c])
    ctx.run(["cp", "-a", warm, w])
    bundle = os.path.join(ctx.out, "bundle")
    ctx.run([EXE, "export", c, w, "--allow", allow, "-o", bundle], env=ENV)
    ctx.run(["rm", "-rf", work])        # the bundle must replay without the original trees
    r = ctx.run([EXE, "replay", bundle], env=ENV)
    ls = ctx.run(["find", bundle, "-type", "f"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + "\n--- bundle files ---\n" + (ls.get("out") or "")
    return r


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
