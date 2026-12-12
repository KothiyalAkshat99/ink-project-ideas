# Reference CLI adapter for wiredesk, hand-written 2026-12-12 against the idea file's "Test surface"
# (`wiredesk ingest|release|held|history|run|captions|migrate-outbox`, config wiredesk.yaml, wire log CSV).
# No build exists yet: a worked example for the check_adapter LLM; every flag and path is a GUESS. State lives in a
# fresh folder under ctx.out per action.
import os
import shutil
import tarfile

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _state(ctx, desks=None, topics=None, ostra_codes=None):
    root = os.path.join(ctx.out, "desk")
    if os.path.exists(root):
        shutil.rmtree(root)
    for sub in ("drop/kestrel", "drop/northgate", "drop/ostra", "outbox", "notices", "quarantine", "state"):
        os.makedirs(os.path.join(root, sub))
    cfg = [f"root: {root}", "dropRoot: drop", "outbox: outbox", "notices: notices", "quarantine: quarantine",
           "state: state"]
    if desks:
        cfg.append(f"desks: {desks}")
    if topics:
        cfg.append(f"topics: {topics}")
    if ostra_codes:
        cfg.append(f"ostraCodes: {ostra_codes}")
    conf = os.path.join(root, "wiredesk.yaml")
    with open(conf, "w") as f:
        f.write("\n".join(cfg) + "\n")
    return root, conf


def _place(root, agency, src):
    if src.endswith(".tar"):
        with tarfile.open(src) as t:
            t.extractall(os.path.join(root, "drop"))
        return ["kestrel", "northgate", "ostra"]
    for name in sorted(os.listdir(src)):
        shutil.copy(os.path.join(src, name), os.path.join(root, "drop", agency, name))
    return [agency]


def _show(ctx, root, conf, show, now=None):
    if show == "outbox":
        r = {"rc": 0, "out": "", "err": ""}
        r["result"] = "\n".join(ctx.files(os.path.join(root, "outbox"))) + "\n"
        return r
    if show.startswith("item:"):
        p = os.path.join(root, "outbox", show[5:])
        return {"rc": 0, "out": "", "err": "", "result": ctx.read(p) if os.path.exists(p) else ""}
    if show == "log":
        return {"rc": 0, "out": "", "err": "", "result": ctx.read(os.path.join(root, "state", "wire-log.csv"))}
    if show == "notices":
        d = os.path.join(root, "notices")
        return {"rc": 0, "out": "", "err": "",
                "result": "".join(f"== {n}\n" + ctx.read(os.path.join(d, n)) for n in ctx.files(d))}
    if show == "quarantine":
        return {"rc": 0, "out": "", "err": "", "result": "\n".join(ctx.files(os.path.join(root, "quarantine"))) + "\n"}
    if show == "held":
        r = ctx.run(EXE + ["held", "--config", conf] + (["--now", now] if now else []))
        r["result"] = r.get("out") or ""
        return r
    if show.startswith("history:"):
        r = ctx.run(EXE + ["history", show[8:], "--config", conf])
        r["result"] = r.get("out") or ""
        return r
    return {"rc": 2, "out": "", "err": f"unsupported show {show}"}


def act_ingest_folder(ctx, drops, show, agency="kestrel", now=None, desks=None, topics=None, ostra_codes=None):
    root, conf = _state(ctx, desks, topics, ostra_codes)
    for ag in _place(root, agency, drops):
        r = ctx.run(EXE + ["ingest", "--config", conf, "--agency", ag] + (["--now", now] if now else []),
                    timeout=600)
        if r["rc"] != 0:
            return r
    return _show(ctx, root, conf, show, now)


def act_timeline(ctx, captures, timeline, show, desks=None, topics=None, ostra_codes=None):
    root, conf = _state(ctx, desks, topics, ostra_codes)
    now = None
    for line in ctx.read(timeline).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        now = parts[0]
        if parts[1] == "ingest":
            _place(root, parts[2], os.path.join(captures, parts[3]))
            r = ctx.run(EXE + ["ingest", "--config", conf, "--agency", parts[2], "--now", now])
        else:
            r = ctx.run(EXE + ["release", "--config", conf, "--now", now])
        if r["rc"] != 0:
            return r
    return _show(ctx, root, conf, show, now)


def act_captions(ctx, captures, timeline, story):
    r = act_timeline(ctx, captures, timeline, "outbox")
    if r["rc"] != 0:
        return r
    conf = os.path.join(ctx.out, "desk", "wiredesk.yaml")
    c = ctx.run(EXE + ["captions", story, "--config", conf])
    c["result"] = c.get("out") or ""
    return c


def act_daemon(ctx, drops, seconds, show, agency="kestrel"):
    root, conf = _state(ctx)
    _place(root, agency, drops)
    r = ctx.run(EXE + ["run", "--config", conf], sigint_after=int(seconds), timeout=int(seconds) + 60)
    s = _show(ctx, root, conf, show)
    s["rc"] = r["rc"]
    s["err"] = r.get("err", "")
    return s


def act_migrate_outbox(ctx, old, file):
    root, conf = _state(ctx)
    for name in os.listdir(old):
        shutil.copy(os.path.join(old, name), os.path.join(root, "outbox", name))
    r = ctx.run(EXE + ["migrate-outbox", "--config", conf])
    p = os.path.join(root, "outbox", file)
    r["result"] = ctx.read(p) if os.path.exists(p) else ""
    return r
