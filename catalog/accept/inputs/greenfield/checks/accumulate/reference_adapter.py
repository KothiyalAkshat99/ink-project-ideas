# Reference CLI adapter for accumulate, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS.
import os

BUILD = "cargo build --release --offline"
EXE = ["target/release/accumulate"]


def _run(ctx, args, **kw):
    r = ctx.run(EXE + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _files(ctx, r, folder):
    if os.path.isdir(folder):
        for f in sorted(ctx.files(folder)):
            r["result"] += "\n" + ctx.read(f)
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_assign_zones(ctx, book, zones):
    out = os.path.join(ctx.out, "zones")
    return _files(ctx, _run(ctx, ["assign", "--book", book, "--zones", zones, "--out", out]), out)


def act_accumulate(ctx, books, zones, places, counties):
    out = os.path.join(ctx.out, "acc")
    a = ["accumulate", "--zones", zones, "--places", places, "--counties", counties, "--out", out]
    for b in books:
        a += ["--book", b]
    return _files(ctx, _run(ctx, a, timeout=600), out)


def act_event_loss(ctx, book, zones, track, shift_lat):
    out = os.path.join(ctx.out, "event")
    return _files(ctx, _run(ctx, ["event", "--book", book, "--zones", zones, "--track", track, "--shift-lat", str(shift_lat), "--out", out]), out)


def act_zone_change(ctx, book, current, older):
    out = os.path.join(ctx.out, "change")
    return _files(ctx, _run(ctx, ["compare-maps", "--book", book, "--current", current, "--older", older, "--out", out]), out)


def act_refresh(ctx, old_book, new_book, zones):
    cache = os.path.join(ctx.out, "cache")
    _run(ctx, ["accumulate", "--book", old_book, "--zones", zones, "--cache", cache, "--out", os.path.join(ctx.out, "a1")])
    out = os.path.join(ctx.out, "a2")
    return _files(ctx, _run(ctx, ["accumulate", "--book", new_book, "--zones", zones, "--cache", cache, "--out", out]), out)


def act_oed_export(ctx, book, zones):
    f = os.path.join(ctx.out, "oed_location.csv")
    r = _run(ctx, ["export-oed", "--book", book, "--zones", zones, "--out", f])
    if os.path.exists(f):
        r["result"] += "\n" + ctx.read(f)
    return r


def act_oed_validate(ctx, file):
    return _run(ctx, ["validate-oed", file])


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
