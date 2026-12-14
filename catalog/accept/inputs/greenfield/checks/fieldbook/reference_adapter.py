# Reference CLI adapter for fieldbook, hand-written 2026-12-14 against the idea file's "Test surface"
# (`fieldbook init|import|export|bundle|search|sheet|harris|register NOTEBOOK ...`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --offline --release"
BIN = "target/release/fieldbook"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _fresh(ctx, name="nb"):
    nb = os.path.join(ctx.out, name)
    ctx.run([BIN, "init", nb])
    return nb


def _load(ctx, sources, name="nb"):
    nb = _fresh(ctx, name)
    rs = [ctx.run([BIN, "import", nb, s]) for s in sources]
    return nb, rs


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_import_export(ctx, sources, what, columns):
    nb, _ = _load(ctx, sources)
    return ctx.run([BIN, "export", nb, what, "--columns", columns])


def act_import_lines(ctx, sources):
    nb = _fresh(ctx)
    lines = " ; ".join(f"{BIN} import {nb} '{s}' 2>&1" for s in sources)
    return _both(ctx.run(lines))


def act_roundtrip(ctx, sources, columns):
    nb, _ = _load(ctx, sources)
    out = os.path.join(ctx.out, "roundtrip_bundle")
    ctx.run([BIN, "bundle", nb, out])
    nb2, _ = _load(ctx, [out], "nb2")
    return ctx.run([BIN, "export", nb2, "contexts", "--columns", columns])


def act_search(ctx, sources, query):
    nb, _ = _load(ctx, sources)
    return ctx.run([BIN, "search", nb, query])


def act_sheet(ctx, sources, context):
    nb, _ = _load(ctx, sources)
    return ctx.run([BIN, "sheet", nb, context])


def act_harris(ctx, sources):
    nb, _ = _load(ctx, sources)
    return ctx.run([BIN, "harris", nb])


def act_register(ctx, sources, site, year):
    nb, _ = _load(ctx, sources)
    return ctx.run([BIN, "register", nb, "--site", site, "--year", str(year)])


def act_season_stats(ctx, season):
    nb = _fresh(ctx)
    return _both(ctx.run(f"{BIN} import --stats {nb} $(ls -d '{season}'/*/ | sort)", timeout=3600))


def act_season_export(ctx, season, columns):
    nb = _fresh(ctx)
    ctx.run(f"{BIN} import {nb} $(ls -d '{season}'/*/ | sort)", timeout=3600)
    return ctx.run([BIN, "export", nb, "contexts", "--columns", columns])


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
