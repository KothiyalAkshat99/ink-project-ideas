# Reference CLI adapter for ratebook, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS. Assumed: `ratebook import <csv
# folder> --into <dir>` turns actuary CSV folders into the product's table files; `--tables <dir>` reads them.
import os

BUILD = "npm run build"
EXE = ["node", "dist/cli.js"]


def _run(ctx, args, **kw):
    r = ctx.run(EXE + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _tables(ctx, folders):
    lib = os.path.join(ctx.out, "tables")
    for f in folders:
        _run(ctx, ["import", f, "--into", lib])
    return lib


def _files(ctx, r, folder):
    if os.path.isdir(folder):
        for f in sorted(ctx.files(folder)):
            r["result"] += "\n" + ctx.read(f)
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_rate_quote(ctx, tables, quotes, quote, as_of):
    return _run(ctx, ["rate", "--tables", _tables(ctx, tables), "--quotes", quotes, "--id", quote, "--as-of", as_of, "--worksheet"])


def act_rate_policies(ctx, tables, book, policies, as_of):
    a = ["rate", "--tables", _tables(ctx, tables), "--book", book, "--as-of", as_of, "--worksheet"]
    for p in policies:
        a += ["--id", p]
    return _run(ctx, a)


def act_impact_study(ctx, current, proposed, book, as_of):
    cur, new = _tables(ctx, current), os.path.join(ctx.out, "proposed")
    for f in proposed:
        _run(ctx, ["import", f, "--into", new])
    out = os.path.join(ctx.out, "study")
    return _files(ctx, _run(ctx, ["impact", "--current", cur, "--proposed", new, "--book", book, "--as-of", as_of, "--out", out], timeout=900), out)


def act_capping_study(ctx, current, proposed, book, policies, year):
    cur, new = _tables(ctx, current), os.path.join(ctx.out, "proposed")
    for f in proposed:
        _run(ctx, ["import", f, "--into", new])
    out = os.path.join(ctx.out, "capping")
    a = ["capping", "--current", cur, "--proposed", new, "--book", book, "--year", str(year), "--out", out]
    for p in policies:
        a += ["--show", p]
    return _files(ctx, _run(ctx, a, timeout=900), out)


def act_compile_tables(ctx, tables):
    lib = os.path.join(ctx.out, "tables")
    text = ""
    for f in tables:
        text += _run(ctx, ["import", f, "--into", lib])["result"]
    r = _run(ctx, ["check", "--tables", lib])
    r["result"] = text + r["result"]
    return r


def act_legacy_import_rate(ctx, legacy, quotes, quote, as_of):
    lib = os.path.join(ctx.out, "tables")
    first = _run(ctx, ["import-legacy", legacy, "--into", lib, "--round-trip"])["result"]
    r = _run(ctx, ["rate", "--tables", lib, "--quotes", quotes, "--id", quote, "--as-of", as_of, "--worksheet"])
    r["result"] = first + r["result"]
    return r


def act_filing_export(ctx, before, after, as_of):
    old, new = os.path.join(ctx.out, "before"), os.path.join(ctx.out, "after")
    for f in before:
        _run(ctx, ["import", f, "--into", old])
    for f in after:
        _run(ctx, ["import", f, "--into", new])
    out = os.path.join(ctx.out, "filing")
    return _files(ctx, _run(ctx, ["filing-export", "--from", old, "--to", new, "--as-of", as_of, "--out", out]), out)


def act_run_tests(ctx):
    r = ctx.run(["npm", "test"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
