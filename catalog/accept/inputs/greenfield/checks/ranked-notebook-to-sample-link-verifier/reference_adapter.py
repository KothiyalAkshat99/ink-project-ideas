# Reference CLI adapter for fieldlink (ranked-notebook-to-sample-link-verifier), hand-written 2026-12-11 against the
# idea file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and
# flag below is a GUESS (--notes/--intake/--streams/--gpx/--discards/--decisions/--store, review reading piped lines).
import os

BUILD = "npm run build"
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _store(ctx, name="store"):
    # every action gets its own empty decision store inside its out dir
    return os.path.join(ctx.out, name)


def _files(notes, intake, streams=None, gpx=None, discards=None):
    a = []
    for n in notes:
        a += ["--notes", n]
    a += ["--intake", intake]
    if streams:
        a += ["--streams", streams]
    if gpx:
        a += ["--gpx", gpx]
    if discards:
        a += ["--discards", discards]
    return a


def _review(ctx, store, files, decisions=None, answers=None):
    if decisions:
        return ctx.run(EXE + ["review"] + files + ["--store", store, "--decisions", decisions])
    if answers is not None:
        return ctx.run(EXE + ["review"] + files + ["--store", store], stdin=answers, timeout=60)
    return None


def act_load_trip(ctx, notes, intake):
    return _both(ctx.run(EXE + ["load"] + _files(notes, intake)))


def act_link(ctx, notes, intake, streams=None, gpx=None, discards=None, decisions=None, answers=None):
    store = _store(ctx)
    files = _files(notes, intake, streams, gpx, discards)
    _review(ctx, store, files, decisions, answers)
    return _both(ctx.run(EXE + ["link"] + files + ["--store", store]))


def act_reopen(ctx, first, then_notes=None, damage_store=False):
    store = _store(ctx)
    files = _files(first["notes"], first["intake"], first.get("streams"), first.get("gpx"), first.get("discards"))
    _review(ctx, store, files, first.get("decisions"), first.get("answers"))
    if damage_store:
        ctx.run(["truncate", "-s", "-10", os.path.join(store, "decisions.jsonl")])
    files2 = _files(then_notes or first["notes"], first["intake"], first.get("streams"), first.get("gpx"),
                    first.get("discards"))
    return _both(ctx.run(EXE + ["link"] + files2 + ["--store", store]))


def _release(ctx, notes, intake, streams, gpx, discards):
    rel = os.path.join(ctx.out, "release.csv")
    wh = os.path.join(ctx.out, "withheld.csv")
    r = ctx.run(EXE + ["release"] + _files(notes, intake, streams, gpx, discards)
                + ["--store", _store(ctx), "-o", rel, "--withheld", wh])
    return r, rel, wh


def act_release_export(ctx, notes, intake, streams, gpx, discards):
    r, rel, _ = _release(ctx, notes, intake, streams, gpx, discards)
    r["result"] = ctx.read(rel) if os.path.exists(rel) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_withheld_list(ctx, notes, intake, streams, gpx, discards):
    r, _, wh = _release(ctx, notes, intake, streams, gpx, discards)
    r["result"] = ctx.read(wh) if os.path.exists(wh) else (r.get("out") or "") + (r.get("err") or "")
    return r


def _dwc(ctx, notes, intake, streams, gpx, discards, decisions):
    store = _store(ctx)
    files = _files(notes, intake, streams, gpx, discards)
    _review(ctx, store, files, decisions)
    occ = os.path.join(ctx.out, "occurrence.csv")
    unr = os.path.join(ctx.out, "unresolved.csv")
    r = ctx.run(EXE + ["export", "dwc"] + files + ["--store", store, "-o", occ, "--unresolved", unr])
    return r, occ, unr


def act_dwc_export(ctx, notes, intake, streams, gpx, discards, decisions=None):
    r, occ, _ = _dwc(ctx, notes, intake, streams, gpx, discards, decisions)
    r["result"] = ctx.read(occ) if os.path.exists(occ) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_unresolved_list(ctx, notes, intake, streams, gpx, discards, decisions=None):
    r, _, unr = _dwc(ctx, notes, intake, streams, gpx, discards, decisions)
    r["result"] = ctx.read(unr) if os.path.exists(unr) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["npx", "vitest", "run"], timeout=600)
