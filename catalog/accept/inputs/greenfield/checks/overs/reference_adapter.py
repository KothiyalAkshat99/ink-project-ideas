# Reference CLI adapter for overs, hand-written 2026-12-14 against the idea file's "Test surface"
# (`overs score BOOK --script FILE`, `card BOOK --csv DIR`, `season DIR --csv DIR`, `zones DIR --player NAME`,
# `import-cricsheet`, `import-office`, `merge`, `resolve`, `query --file Q --books DIR --stats`, `migrate`).
# No build exists yet: a worked example for the check_adapter LLM; every flag and path is a GUESS.
import os
import re
import shutil

BUILD = "npm ci --offline && npm run build"
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _card(ctx, book, show):
    out = os.path.join(ctx.out, "card")
    if os.path.exists(out):
        shutil.rmtree(out)
    r = ctx.run(EXE + ["card", book, "--csv", out])
    if show == "output" or r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    name = {"batting": "batting.csv", "bowling": "bowling.csv", "summary": "summary.csv", "result": "result.txt"}[show]
    r["result"] = ctx.read(os.path.join(out, name))
    return r


def act_score_script(ctx, script, show):
    book = os.path.join(ctx.out, "match.book")
    if os.path.exists(book):
        os.remove(book)
    r = ctx.run(EXE + ["score", book, "--script", script])
    if show == "output":
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    return _card(ctx, book, show)


def act_card(ctx, book, show):
    return _card(ctx, book, show)


def act_season(ctx, books, show):
    out = os.path.join(ctx.out, "season")
    r = ctx.run(EXE + ["season", books, "--csv", out])
    if r["rc"] != 0:
        return r
    r["result"] = ctx.read(os.path.join(out, f"season_{show}.csv"))
    return r


def act_zones(ctx, books, player):
    r = ctx.run(EXE + ["zones", books, "--player", player])
    # the table on success; the product's own message (stdout+stderr) when it refuses
    return {"rc": 0, "out": r.get("out", ""), "err": r.get("err", ""),
            "result": (r.get("out") or "") + (r.get("err") or "")}


def act_import_cricsheet(ctx, json, show):
    book = os.path.join(ctx.out, "imported.book")
    r = ctx.run(EXE + ["import-cricsheet", json, "--out", book])
    if r["rc"] != 0 or show == "output":
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    return _card(ctx, book, show)


def act_import_office(ctx, csv, register, show):
    book = os.path.join(ctx.out, "office.book")
    r = ctx.run(EXE + ["import-office", csv, "--register", register, "--out", book])
    if r["rc"] != 0 or show == "output":
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    return _card(ctx, book, show)


def act_merge(ctx, book_a, book_b, register, show):
    merged = os.path.join(ctx.out, "merged.book")
    disputes = os.path.join(ctx.out, "disputes.csv")
    r = ctx.run(EXE + ["merge", book_a, book_b, "--register", register, "--out", merged, "--disputes", disputes])
    if show == "output" or r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    r["result"] = ctx.read(disputes)
    return r


def act_merge_resolve(ctx, book_a, book_b, register, resolutions, show):
    merged = os.path.join(ctx.out, "merged.book")
    disputes = os.path.join(ctx.out, "disputes.csv")
    r = ctx.run(EXE + ["merge", book_a, book_b, "--register", register, "--out", merged, "--disputes", disputes])
    if r["rc"] != 0:
        return r
    for line in ctx.read(resolutions).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        inn, over, ball, who = line.split(None, 3)
        ctx.run(EXE + ["resolve", merged, "--innings", inn, "--over", over, "--ball", ball, "--take", who])
    return _card(ctx, merged, show)


def _query(ctx, books, query, stats):
    return ctx.run(EXE + ["query", "--file", query, "--books", books] + (["--stats"] if stats else []))


def act_query(ctx, books, query, show):
    r = _query(ctx, books, query, show == "books_read")
    if show == "rows":
        r["result"] = r.get("out") or ""
    elif show == "output":
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
    else:
        m = re.search(r"books_read\s*[=:]\s*(\d+)", (r.get("err") or "") + (r.get("out") or ""))
        r["result"] = m.group(1) if m else ""
    return r


def act_query_after_replace(ctx, books, replace, replacement, query):
    copy = os.path.join(ctx.out, "archive")
    if os.path.exists(copy):
        shutil.rmtree(copy)
    shutil.copytree(books, copy)
    _query(ctx, copy, query, False)
    shutil.copy(replacement, os.path.join(copy, replace))
    r = _query(ctx, copy, query, False)
    r["result"] = r.get("out") or ""
    return r


def act_migrate(ctx, book, show):
    new = os.path.join(ctx.out, "migrated.book")
    r = ctx.run(EXE + ["migrate", book, "--out", new])
    if show == "report" or r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
        return r
    if show == "book":
        r["result"] = ctx.read(new)
        return r
    return _card(ctx, new, show)
