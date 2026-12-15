# Reference CLI adapter for lottrace, hand-written 2026-12-12 against the idea file's "Test surface"
# (`lottrace import|trace|back|case|gaps|notice`). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS.
import os

BUILD = "go build -mod=vendor -o bin/lottrace ./cmd/lottrace"
BIN = "bin/lottrace"


def _cli(ctx, args, **kw):
    return ctx.run([BIN, "--store", os.path.join(ctx.out, "trace.db")] + args, **kw)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _load(ctx, files, **kw):
    return _cli(ctx, ["import"] + list(files), **kw)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_import_log(ctx, files):
    return _both(_load(ctx, files))


def act_trace_forward(ctx, files, lot):
    _load(ctx, files)
    return _both(_cli(ctx, ["trace", "forward", lot]))


def act_trace_backward(ctx, files, pallet):
    _load(ctx, files)
    return _both(_cli(ctx, ["trace", "back", pallet]))


def _case(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at):
    _load(ctx, files)
    _cli(ctx, ["stock", "import", stock])
    _cli(ctx, ["case", "open", "--id", "RC-001", "--lot", lot, "--at", opened_at])
    _cli(ctx, ["case", "scope", "RC-001", "--from", scope_from, "--to", scope_to, "--at", scoped_at])


def act_recall_hold(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at):
    _case(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at)
    return _both(_cli(ctx, ["case", "hold", "RC-001"]))


def act_recall_case(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at):
    _case(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at)
    return _both(_cli(ctx, ["case", "show", "RC-001"]))


def _notify(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks):
    _case(ctx, files, stock, lot, scope_from, scope_to, opened_at, scoped_at)
    out = os.path.join(ctx.out, "notices")
    _cli(ctx, ["case", "notify", "RC-001", "--template", template, "--out", out, "--at", notified_at])
    for a in acks:
        _cli(ctx, ["case", "ack", "RC-001", a["customer"], "--at", a["at"]])
    return out


def act_recall_notices(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks):
    out = _notify(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks)
    r = _cli(ctx, ["case", "closeout", "RC-001"])
    text = ""
    for f in sorted(x for x in ctx.files() if x.startswith("notices" + os.sep)):
        text += f + "\n" + ctx.read(os.path.join(ctx.out, f)) + "\n"
    r["result"] = text + (r.get("out") or "")
    return r


def _pack(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks, closed_at,
          late_files):
    _notify(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks)
    pack = os.path.join(ctx.out, "pack")
    _cli(ctx, ["case", "close", "RC-001", "--at", closed_at, "--pack", pack])
    _load(ctx, late_files)
    return pack, _cli(ctx, ["case", "rerun", "RC-001"])


def act_case_pack(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks,
                  closed_at, late_files):
    pack, r = _pack(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks,
                    closed_at, late_files)
    return _both(r)


def act_case_pack_files(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at,
                        acks, closed_at, late_files):
    pack, r = _pack(ctx, files, stock, template, lot, scope_from, scope_to, opened_at, scoped_at, notified_at, acks,
                    closed_at, late_files)
    names = sorted(x for x in ctx.files() if x.startswith("pack" + os.sep))
    text = "\n".join(names) + "\n"
    for f in names:
        if not f.endswith((".gz", ".zip", ".db")):
            text += ctx.read(os.path.join(ctx.out, f))
    r["result"] = text
    return r


def act_gaps(ctx, files):
    _load(ctx, files)
    return _both(_cli(ctx, ["gaps"]))


def act_supplier_notice(ctx, files, notice):
    _load(ctx, files)
    return _both(_cli(ctx, ["notice", "intake", notice]))


def act_bulk_trace(ctx, bulk, lot):
    _load(ctx, [bulk], timeout=1800)
    return _both(_cli(ctx, ["trace", "forward", lot, "--timing"]))


def act_run_tests(ctx):
    return _both(ctx.run(["go", "test", "-mod=vendor", "./..."], timeout=900))
