# Reference CLI adapter for breakdesk, hand-written 2026-12-12 against the idea file's "Test surface"
# (`breakdesk reconcile|probable|order|queue|tui|explain|pack`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The TUI is driven through its scripted mode (Lanterna virtual terminal).
import os

BUILD = "mvn -o -q -DskipTests package"
JAR = "target/breakdesk.jar"


def _cli(ctx, args, state=None, **kw):
    state = state or os.path.join(ctx.out, "state.json")
    return ctx.run(["java", "-jar", JAR, "--state", state] + args, **kw)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _days(days, dropcopy, oms_dir):
    a = []
    for d in days:
        a += ["--day", d]
    return a + ["--dropcopy", dropcopy, "--oms-dir", oms_dir]


def smoke(ctx):
    return ctx.run(["java", "-jar", JAR, "--help"])


def act_reconcile(ctx, days, dropcopy, oms_dir, config=None):
    out = os.path.join(ctx.out, "breaks.csv")
    a = ["reconcile"] + _days(days, dropcopy, oms_dir) + ["--out", out] + (["--config", config] if config else [])
    r = _cli(ctx, a)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "")
    return r


def act_reconcile_log(ctx, days, dropcopy, oms_dir):
    if os.path.isfile(dropcopy):
        return _both(_cli(ctx, ["reconcile", "--log", dropcopy, "--day", days[0], "--oms-dir", oms_dir]))
    return _both(_cli(ctx, ["reconcile"] + _days(days, dropcopy, oms_dir)))


def act_probable_pairs(ctx, day, dropcopy, oms_dir):
    return _both(_cli(ctx, ["probable"] + _days([day], dropcopy, oms_dir)))


def act_order_view(ctx, day, dropcopy, oms_dir, clordid):
    return _both(_cli(ctx, ["order", clordid] + _days([day], dropcopy, oms_dir)))


def act_queue_script(ctx, days, dropcopy, oms_dir, steps, rerun=False):
    for d in days:
        _cli(ctx, ["reconcile"] + _days([d], dropcopy, oms_dir))
    for s in steps:
        if s["op"] == "assign":
            _cli(ctx, ["queue", "assign", s["id"], s["who"]])
        elif s["op"] == "comment":
            _cli(ctx, ["queue", "comment", s["id"], s["text"]])
        else:
            _cli(ctx, ["queue", "resolve", s["id"], "--reason", s.get("text", "")])
    if rerun:
        for d in days:
            _cli(ctx, ["reconcile"] + _days([d], dropcopy, oms_dir))
    return _both(_cli(ctx, ["queue", "list", "--all"]))


def act_tui_dump(ctx, day, dropcopy, oms_dir, keys=None):
    _cli(ctx, ["reconcile"] + _days([day], dropcopy, oms_dir))
    kf, dump = os.path.join(ctx.out, "keys.txt"), os.path.join(ctx.out, "screen.txt")
    with open(kf, "w") as fh:
        fh.write("\n".join(list(keys or []) + ["q"]) + "\n")
    r = _cli(ctx, ["tui", "--keys", kf, "--dump-screen", dump])
    r["result"] = ctx.read(dump) if os.path.exists(dump) else (r.get("out") or "")
    return r


def act_explain(ctx, day, dropcopy, oms_dir, id):
    return _both(_cli(ctx, ["explain", id] + _days([day], dropcopy, oms_dir)))


def act_evidence_pack(ctx, day, dropcopy, oms_dir, as_of, resolve=None):
    _cli(ctx, ["reconcile"] + _days([day], dropcopy, oms_dir))
    for i in resolve or []:
        _cli(ctx, ["queue", "resolve", i, "--reason", "checked"])
    pack = os.path.join(ctx.out, "pack")
    r = _cli(ctx, ["pack"] + _days([day], dropcopy, oms_dir) + ["--as-of", as_of, "--out", pack])
    files = sorted(ctx.files(pack)) if os.path.isdir(pack) else []
    text = "\n".join(files) + "\n"
    for f in files:
        text += ctx.read(f).replace("\x01", "|")
    r["result"] = text
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["mvn", "-o", "-q", "test"], timeout=900))
