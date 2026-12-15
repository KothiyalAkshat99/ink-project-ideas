# Reference CLI adapter for asof, hand-written 2026-12-14 against the idea file's "Test surface"
# (`asof features|training|restated|explain|snapshot`). No build exists yet: a worked example for the check_adapter
# LLM; every flag is a GUESS. Column picking and hashing happen here.
import csv
import glob
import hashlib
import io
import os
import shutil

BUILD = "cargo build --offline --release"
BIN = "target/release/asof"


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _pick(text, keys, cols, keep=None):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return ""
    head = rows[0]
    idx = [head.index(c) if c in head else None for c in keys + cols]
    out = [",".join(keys + cols)]
    for r in rows[1:]:
        if keep and r[head.index(keys[0])] not in keep:
            continue
        out.append(",".join(r[i] if i is not None and i < len(r) else "" for i in idx))
    return "\n".join(out)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_features(ctx, points, source, labels, partner, columns):
    out = os.path.join(ctx.out, "features.csv")
    cmd = [BIN, "features", "--points", points, "--source", source, "-o", out]
    if labels:
        cmd += ["--labels", labels]
    if partner:
        cmd += ["--partner", partner]
    r = ctx.run(cmd, timeout=900)
    r["result"] = _pick(open(out).read(), ["customer_id", "as_of"], columns) if os.path.exists(out) else _both(r)
    return r


def act_training(ctx, source, labels, snapshot, maturity_days, policy, columns, txn_ids):
    out = os.path.join(ctx.out, "training.csv")
    cmd = [BIN, "training", "--source", source, "--labels", labels, "--snapshot", snapshot,
           "--maturity-days", str(maturity_days), "-o", out]
    if policy:
        cmd += ["--policy", policy]
    r = ctx.run(cmd, timeout=900)
    if not os.path.exists(out):
        r["result"] = _both(r)
        return r
    text = open(out).read()
    rows = list(csv.DictReader(io.StringIO(text)))
    head = "rows=%d positives=%d" % (len(rows), sum(1 for x in rows if x.get("label") == "1"))
    want = set(txn_ids)
    picked = [",".join(["txn_id"] + columns)] + [",".join([x["txn_id"]] + [x.get(c, "") for c in columns])
                                                for x in rows if x["txn_id"] in want]
    r["result"] = head + ("\n" + "\n".join(picked) if txn_ids else "")
    return r


def act_year_features(ctx, customers, columns):
    out = os.path.join(ctx.out, "year.csv")
    r = ctx.run([BIN, "features", "--points", "points/weekly_2018_2019.csv", "--source", "year/log",
                 "--labels", "year/labels/labels_year.csv", "-o", out], timeout=3600)
    if not os.path.exists(out):
        r["result"] = _both(r)
        return r
    n = -1
    keep = set(customers)
    lines = []
    with open(out) as f:
        head = next(csv.reader([f.readline()]))
        ci = head.index("customer_id")
        idx = [head.index(c) if c in head else None for c in ["customer_id", "as_of"] + columns]
        n = 0
        for line in f:
            n += 1
            p = line.rstrip("\n").split(",")
            if p[ci] in keep:
                lines.append(",".join(p[i] if i is not None else "" for i in idx))
    r["result"] = "rows=%d\n%s\n%s" % (n, ",".join(["customer_id", "as_of"] + columns), "\n".join(lines))
    return r


def act_restated(ctx, mode, known_through, field):
    work = os.path.join(ctx.out, "restated_" + mode)
    table = os.path.join(work, "table.csv")
    state = os.path.join(work, "state")
    os.makedirs(work, exist_ok=True)
    recomputed = 0
    if mode == "full":
        r = ctx.run([BIN, "restated", "build", "--log", "log", "--labels", "labels/labels_2019.csv",
                     "--known-through", known_through, "--state", state, "-o", table], timeout=1800)
    else:
        logcopy = os.path.join(work, "log")
        parts = sorted(glob.glob("log/known_date=*"))
        first = [p for p in parts if os.path.basename(p) < "known_date=2019-04-01"]
        for p in first:
            shutil.copytree(p, os.path.join(logcopy, os.path.basename(p)))
        r = ctx.run([BIN, "restated", "build", "--log", logcopy, "--labels", "labels/labels_2019.csv",
                     "--known-through", "2019-04-01T00:00:00Z", "--state", state, "-o", table], timeout=1800)
        for p in parts[len(first):]:
            shutil.copytree(p, os.path.join(logcopy, os.path.basename(p)))
            day = os.path.basename(p).split("=")[1]
            u = ctx.run([BIN, "restated", "update", "--state", state, "--partition", os.path.join(logcopy, os.path.basename(p)),
                         "--labels", "labels/labels_2019.csv", "--known-through", day + "T23:59:59Z", "-o", table])
            for tok in _both(u).split():
                if tok.startswith("recomputed="):
                    recomputed += int(tok.split("=")[1])
        r = ctx.run([BIN, "restated", "update", "--state", state, "--labels", "labels/labels_2019.csv",
                     "--known-through", known_through, "-o", table])
        for tok in _both(r).split():
            if tok.startswith("recomputed="):
                recomputed += int(tok.split("=")[1])
    data = open(table, "rb").read() if os.path.exists(table) else b""
    if field == "sha256":
        r["result"] = hashlib.sha256(data).hexdigest() if data else ""
    elif field == "rows":
        r["result"] = str(max(0, data.count(b"\n") - 1))
    elif field == "recomputed":
        r["result"] = str(recomputed)
    else:
        keep = {"C%05d" % n for n in range(97, 801, 97)}
        r["result"] = _pick(data.decode(), ["customer_id", "day"],
                            ["n_txn_24h", "sum_amount_7d", "n_merchants_30d", "n_today_local", "prior_labels",
                             "n_pix_keys_7d"], keep)
    return r


def act_explain(ctx, customer, as_of, feature):
    r = ctx.run([BIN, "explain", "--source", "log", "--labels", "labels/labels_2019.csv", "--customer", customer,
                 "--as-of", as_of, "--feature", feature])
    import re
    refs = sorted(set(re.findall(r"\b[TP]\d{9,10}@[A-Za-z0-9_]+", _both(r))))
    r["result"] = "\n".join(refs)
    return r


def act_snapshot_cmd(ctx, day):
    r = ctx.run([BIN, "snapshot", "--source", "log", "--day", day, "-o", os.path.join(ctx.out, "snap")])
    r["result"] = _both(r) + "\nexit=%s" % r.get("rc")
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=1200)
    r["result"] = _both(r)
    return r
