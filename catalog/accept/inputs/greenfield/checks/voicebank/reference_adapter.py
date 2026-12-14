# Reference CLI adapter for voicebank, hand-written 2026-12-14 against the idea file's "Test surface"
# (`voicebank --store DIR ingest|report|splits|lineage|dupes|payouts|erase`, `drive-dupes`, `drive-splits`). No build
# exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. Sorting, JSONL reading, hashing and
# the byte search happen here.
import glob
import hashlib
import json
import os
import re
import shutil
import struct

BUILD = "python3 -m pip install --no-index --find-links wheels -e . -q"
BIN = ["python3", "-m", "voicebank"]


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _store(ctx, name):
    d = os.path.join(ctx.out, "store_" + name)
    shutil.rmtree(d, ignore_errors=True)
    return d


def _ingest(ctx, store, batches, consent, contributors="", corpus=None, twice=False):
    base = BIN + ["--store", store] + (["--corpus", corpus] if corpus else [])
    r = None
    for _ in range(2 if twice else 1):
        for b in batches:
            cmd = base + ["ingest", b, "--consent", consent] + (["--contributors", contributors] if contributors else [])
            r = ctx.run(cmd, timeout=900)
    return r


def _sorted_lines(text):
    return "\n".join(sorted(l for l in text.splitlines() if l.strip()))


def _split_lines(outdir, field="split"):
    lines = []
    for sp in ("train", "dev", "test"):
        p = os.path.join(outdir, sp + ".jsonl")
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                if l.strip():
                    o = json.loads(l)
                    lines.append("%s,%s" % (sp, o["clip_id"]) if field == "split" else "%s,%s" % (o["clip_id"], o.get("transcript", "")))
    return lines


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def act_report(ctx, batches, consent, twice, what):
    st = _store(ctx, "report")
    _ingest(ctx, st, batches, consent, twice=twice)
    r = ctx.run(BIN + ["--store", st, "report"] + (["--rejects"] if what == "rejects" else []))
    r["result"] = (r.get("out") or "").strip() if what == "report" else _sorted_lines(r.get("out") or "")
    return r


def act_splits(ctx, batches, consent):
    st = _store(ctx, "splits")
    _ingest(ctx, st, batches, consent)
    out = os.path.join(st, "_splits_out")
    r = ctx.run(BIN + ["--store", st, "splits", "--out", out])
    r["result"] = "\n".join(sorted(_split_lines(out)))
    return r


def act_texts(ctx, batches, consent, clips):
    st = _store(ctx, "texts")
    _ingest(ctx, st, batches, consent)
    out = os.path.join(st, "_splits_out")
    r = ctx.run(BIN + ["--store", st, "splits", "--out", out])
    want = set(clips)
    r["result"] = "\n".join(sorted(l for l in _split_lines(out, "text") if l.split(",", 1)[0] in want))
    return r


def act_cache_list(ctx, batches, consent):
    st = _store(ctx, "cache")
    _ingest(ctx, st, batches, consent)
    r = ctx.run(BIN + ["--store", st, "splits", "--out", os.path.join(st, "_splits_out")])
    files = glob.glob(os.path.join(st, "cache", "norm", "*.wav"))
    r["result"] = "\n".join(sorted(os.path.basename(f)[:-4] for f in files))
    return r


def act_lineage(ctx, batches, consent, contributors, months, clip, kinds):
    st = _store(ctx, "lineage")
    _ingest(ctx, st, batches, consent, contributors)
    ctx.run(BIN + ["--store", st, "splits", "--out", os.path.join(st, "_splits_out")])
    if "duplicate_of" in kinds:
        ctx.run(BIN + ["--store", st, "dupes"])
    for m in months:
        ctx.run(BIN + ["--store", st, "payouts", "--month", m, "-o", os.path.join(st, "_pay_%s.csv" % m)])
    r = ctx.run(BIN + ["--store", st, "lineage", clip])
    r["result"] = "\n".join(sorted(l.strip() for l in (r.get("out") or "").splitlines() if l.split(":", 1)[0].strip() in kinds or l.strip() == "erased:yes"))
    return r


def act_dupes(ctx, batches, consent):
    st = _store(ctx, "dupes")
    _ingest(ctx, st, batches, consent)
    r = ctx.run(BIN + ["--store", st, "dupes"])
    r["result"] = _sorted_lines(r.get("out") or "")
    return r


def act_payouts(ctx, batches, consent, contributors, month):
    st = _store(ctx, "payouts")
    _ingest(ctx, st, batches, consent, contributors)
    out = os.path.join(st, "_pay.csv")
    r = ctx.run(BIN + ["--store", st, "payouts", "--month", month, "-o", out])
    r["result"] = open(out, encoding="utf-8").read().strip() if os.path.exists(out) else _both(r)
    return r


def act_drive_dupes(ctx, field):
    out = os.path.join(ctx.out, "drive_pairs.csv")
    r = ctx.run(BIN + ["drive-dupes", "drive/fingerprints.bin", "-o", out, "--stats"], timeout=3600)
    if field == "comparisons":
        m = re.search(r"comparisons=(\d+)", _both(r))
        r["result"] = m.group(1) if m else _both(r)
        return r
    lines = sorted(l.strip() for l in open(out) if l.strip()) if os.path.exists(out) else []
    if field == "pairs":
        txt = "".join(l + "\n" for l in lines)
        r["result"] = "count=%d sha256=%s" % (len(lines), hashlib.sha256(txt.encode()).hexdigest())
    else:
        r["result"] = "\n".join(lines)
    return r


def _needle_forms(needles):
    forms = []
    for kind, vals in needles.items():
        for v in vals:
            forms.append((kind, v.encode()))
            if kind in ("sha256", "fingerprint"):
                forms.append((kind, v.upper().encode()))
                raw = bytes.fromhex(v)
                forms.append((kind + "_raw", raw))
                if kind == "fingerprint":
                    words = [raw[i:i + 4] for i in range(0, len(raw), 4)]
                    forms.append((kind + "_raw", b"".join(w[::-1] for w in words)))
    return forms


def act_erase(ctx, batches, consent, contributors, contributor, view, needles):
    st = _store(ctx, "erase")
    _ingest(ctx, st, batches, consent, contributors)
    out = os.path.join(st, "_splits_out")
    ctx.run(BIN + ["--store", st, "splits", "--out", out])
    ctx.run(BIN + ["--store", st, "dupes"])
    r = ctx.run(BIN + ["--store", st, "erase", "--contributor", contributor])
    if view == "leaks":
        forms = _needle_forms(needles)
        found = set()
        for root, _, files in os.walk(st):
            for f in files:
                data = open(os.path.join(root, f), "rb").read()
                for kind, b in forms:
                    if b in data:
                        found.add(kind)
        r["result"] = "\n".join(sorted(found))
    elif view == "splits":
        ctx.run(BIN + ["--store", st, "splits", "--out", out])
        r["result"] = "\n".join(sorted(_split_lines(out)))
    elif view == "dupes":
        d = ctx.run(BIN + ["--store", st, "dupes"])
        r["result"] = _sorted_lines(d.get("out") or "")
    elif view in ("cache", "audio"):
        sub = ("cache", "norm") if view == "cache" else ("audio",)
        files = glob.glob(os.path.join(st, *sub, "*.wav"))
        r["result"] = "\n".join(sorted(os.path.basename(f)[:-4] for f in files))
    else:
        l = ctx.run(BIN + ["--store", st, "lineage", view.split(":", 1)[1]])
        r["result"] = "\n".join(sorted(x.strip() for x in (l.get("out") or "").splitlines() if x.strip()))
    return r


def act_drive_splits(ctx, workers, field, clips):
    out = os.path.join(ctx.out, "drive_splits_%d" % workers)
    shutil.rmtree(out, ignore_errors=True)
    r = ctx.run(BIN + ["drive-splits", "drive/clips.csv", "--fingerprints", "drive/fingerprints.bin", "--out", out,
                       "--workers", str(workers)], timeout=3600)
    if field == "sha256":
        r["result"] = "\n".join("%s:%s" % (os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest())
                                for p in sorted(glob.glob(os.path.join(out, "*"))))
    elif field == "stats":
        p = os.path.join(out, "stats.csv")
        r["result"] = open(p).read().strip() if os.path.exists(p) else _both(r)
    else:
        where = {}
        for l in _split_lines(out):
            sp, cid = l.split(",")
            where[cid] = sp
        r["result"] = "\n".join(sorted("%s,%s" % (c, where.get(c, "excluded")) for c in clips))
    return r


def act_tamale(ctx, view, batches, consent):
    st = _store(ctx, "tamale")
    _ingest(ctx, st, batches, consent)
    _ingest(ctx, st, ["tamale/batches/NOR_2026-01-12"], "tamale/consent/register.csv", corpus="tamale")
    corpus = [] if view == "default_splits" else ["--corpus", "tamale"]
    if view == "report":
        r = ctx.run(BIN + ["--store", st] + corpus + ["report"])
        r["result"] = (r.get("out") or "").strip()
    elif view in ("splits", "default_splits"):
        out = os.path.join(st, "_out_" + view)
        r = ctx.run(BIN + ["--store", st] + corpus + ["splits", "--out", out])
        r["result"] = "\n".join(sorted(_split_lines(out)))
    else:
        ctx.run(BIN + ["--store", st] + corpus + ["splits", "--out", os.path.join(st, "_out_t")])
        r = ctx.run(BIN + ["--store", st] + corpus + ["lineage", view.split(":", 1)[1]])
        r["result"] = "\n".join(sorted(x.strip() for x in (r.get("out") or "").splitlines() if x.strip()))
    return r


def act_run_tests(ctx):
    r = ctx.run(["python3", "-m", "pytest", "-q"], timeout=1200)
    r["result"] = _both(r)
    return r
