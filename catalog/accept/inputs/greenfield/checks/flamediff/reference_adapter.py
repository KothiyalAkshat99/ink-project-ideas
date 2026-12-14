# Reference CLI adapter for flamediff, hand-written 2026-12-14 against the idea file's "Test surface"
# (`flamediff fold|top|phases|lines|diff`). No build exists yet: a worked example for the check_adapter LLM; every flag is
# a GUESS. Sorting folded lines and picking CSV rows/columns happen here.
import csv
import io
import re

BUILD = "cargo build --offline --release"
BIN = "target/release/flamediff"


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _src(elf, store):
    return ["--store", store] if store else ["--elf", elf]


def _fail(r):
    r["result"] = "exit=%s\n%s" % (r.get("rc"), _both(r))
    return r


def _rows(text):
    return list(csv.reader(io.StringIO(text.strip())))


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_fold(ctx, dump, elf, store, fold_isr):
    cmd = [BIN, "fold", dump] + _src(elf, store) + (["--fold-isr"] if fold_isr else [])
    r = ctx.run(cmd, timeout=3600)
    if r.get("rc") != 0:
        return _fail(r)
    lines = [l for l in (r.get("out") or "").splitlines() if l.strip()]
    r["result"] = "\n".join(sorted(lines))
    return r


def act_top(ctx, dump, elf, by, n, columns):
    r = ctx.run([BIN, "top", dump, "--elf", elf, "--by", by, "-n", str(n)], timeout=3600)
    if r.get("rc") != 0:
        return _fail(r)
    rows = _rows(r.get("out") or "")
    head = rows[0]
    idx = [0] + [head.index(c) for c in columns if c in head]
    r["result"] = "\n".join([",".join([head[0]] + columns)] + [",".join(row[i] for i in idx) for row in rows[1:n + 1]])
    return r


def act_phases(ctx, dump, elf, log):
    r = ctx.run([BIN, "phases", dump, "--elf", elf] + (["--log", log] if log else []))
    r["result"] = (r.get("out") or "").strip() if r.get("rc") == 0 else _fail(r)["result"]
    return r


def act_lines(ctx, dump, elf, function):
    r = ctx.run([BIN, "lines", dump, "--elf", elf, "--function", function])
    r["result"] = (r.get("out") or "").strip() if r.get("rc") == 0 else _fail(r)["result"]
    return r


def act_diff(ctx, base_dump, base_elf, new_dump, new_elf, functions, k):
    r = ctx.run([BIN, "diff", base_dump, new_dump, "--base-elf", base_elf, "--new-elf", new_elf])
    if r.get("rc") != 0:
        return _fail(r)
    rows = _rows(r.get("out") or "")
    head = rows[0]
    want = [head.index(c) for c in ("function", "base_self_pct", "new_self_pct", "delta")]
    body = rows[1:]
    picked = sorted((row for row in body if row[want[0]] in set(functions)), key=lambda row: row[want[0]])
    r["result"] = "order=%s\n%s" % (",".join(row[want[0]] for row in body[:k]),
                                    "\n".join(["function,base_self_pct,new_self_pct,delta"] +
                                              [",".join(row[i] for i in want) for row in picked]))
    return r


def act_stats(ctx, dump, elf, field):
    r = ctx.run([BIN, "fold", dump, "--elf", elf, "--stats", "-o", ctx.out + "/stats.folded"], timeout=3600)
    m = re.search(r"\b%s=(\d+)" % re.escape(field), r.get("err") or "") or re.search(r"\b%s=(\d+)" % re.escape(field), _both(r))
    r["result"] = m.group(1) if m else _both(r)
    return r


def act_refuse(ctx, dump, elf, store):
    r = ctx.run([BIN, "fold", dump] + _src(elf, store))
    r["result"] = "%s\nexit=%s" % (_both(r), r.get("rc"))
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=1200)
    r["result"] = _both(r)
    return r
