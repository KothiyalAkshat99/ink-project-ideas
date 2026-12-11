# Reference CLI adapter for embedded-relational-database, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED
# shell: no build of ledgerdb exists yet; per session the check_adapter LLM writes the real one from the README.
# Assumed shell: target/release/ledgerdb DBDIR -f SCRIPT  (statements end with ';', SELECT -> CSV with header,
# NULL empty), dot-commands .import CSV TABLE, .conn NAME, .stats, .compact, .backup DIR, .open DIR, .transfers CSV,
# .integrity, .print TEXT; crash hook env LEDGERDB_CRASH_AFTER_WRITES=N.
import os

BUILD = "cargo build --release --offline"
BIN = "target/release/ledgerdb"


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def _script(ctx, lines, name="script.sql"):
    p = os.path.join(ctx.out, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(l if l.startswith(".") or l.rstrip().endswith(";") else l + ";" for l in lines) + "\n")
    return p


def _plain(line, ctx):
    low = line.lower()
    if low.startswith("apply transfers "):
        return ".transfers " + line.split()[-2]
    if low.startswith("back up the database"):
        return ".backup " + os.path.join(ctx.out, "copy")
    if low.startswith("open the backup copy"):
        return ".open " + os.path.join(ctx.out, "copy")
    return line


def _load(load):
    return [".import %s %s" % (p, t) for t, p in (load or {}).items()]


def act_run_sql(ctx, load, statements, schema=None, reopen_before_last=False, env=None):
    db = os.path.join(ctx.out, "db")
    body = list(schema or []) + _load(load) + [_plain(s, ctx) for s in statements]
    if reopen_before_last:
        ctx.run([BIN, db, "-f", _script(ctx, body[:-1], "a.sql")], env=env)
        body = body[-1:]
    r = ctx.run([BIN, db, "-f", _script(ctx, body)], env=env)
    r["result"] = r["out"] + r["err"]
    return r


def act_run_connections(ctx, load, steps):
    body = _load(load)
    for s in steps:
        body += [".conn " + s["conn"], s["sql"]]
    r = ctx.run([BIN, os.path.join(ctx.out, "db"), "-f", _script(ctx, body)], timeout=60)
    r["result"] = r["out"] + r["err"]
    return r


def act_crash_and_reopen(ctx, load, workload, crash_after_writes, query, schema=None):
    db = os.path.join(ctx.out, "db")
    ctx.run([BIN, db, "-f", _script(ctx, list(schema or []) + _load(load), "setup.sql")])
    work = [".transfers " + workload] if isinstance(workload, str) else list(workload)
    ctx.run([BIN, db, "-f", _script(ctx, work, "work.sql")], env={"LEDGERDB_CRASH_AFTER_WRITES": str(crash_after_writes)})
    r = ctx.run([BIN, db, "-f", _script(ctx, [query, ".integrity"], "check.sql")])
    r["result"] = r["out"] + r["err"]
    return r


def act_explain_query(ctx, load, setup, query, analyze=False):
    kw = "EXPLAIN ANALYZE " if analyze else "EXPLAIN "
    return ctx.run([BIN, os.path.join(ctx.out, "db"), "-f", _script(ctx, _load(load) + list(setup) + [kw + query])])


def act_storage_stats(ctx, load, statements, compact=False):
    body = _load(load) + list(statements) + [".stats"] + ([".compact", ".stats"] if compact else [])
    return ctx.run([BIN, os.path.join(ctx.out, "db"), "-f", _script(ctx, body)])


def act_backup_during_writes(ctx, load, transfers, backup_after, query):
    db, cp = os.path.join(ctx.out, "db"), os.path.join(ctx.out, "copy")
    body = _load(load) + [".transfers %s --first %d" % (transfers, backup_after), ".conn b", ".backup " + cp,
                          ".conn a", ".transfers %s --skip %d" % (transfers, backup_after)]
    ctx.run([BIN, db, "-f", _script(ctx, body, "w.sql")])
    a = ctx.run([BIN, cp, "-f", _script(ctx, [query], "q1.sql")])
    b = ctx.run([BIN, db, "-f", _script(ctx, [".print source", query], "q2.sql")])   # .print echoes its text
    b["result"] = a["out"] + b["out"]
    return b


def act_import_timed(ctx, load, query, setup=None):
    body = _load(load) + list(setup or []) + [query]
    return ctx.run([BIN, os.path.join(ctx.out, "db"), "-f", _script(ctx, body)], timeout=600)


UNSUPPORTED = {}
