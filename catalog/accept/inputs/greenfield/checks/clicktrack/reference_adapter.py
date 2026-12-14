# Reference CLI adapter for clicktrack, hand-written 2026-12-14 against the idea file's "Test surface"
# (`clicktrack detect|deployment|live|whistles|season|ledger migrate|show|compare`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --offline --release"
BIN = "target/release/clicktrack"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _pcm(ctx, wav):
    """Raw sample bytes of a 16-bit PCM WAV: the data chunk only (what arecord -t raw would give)."""
    b = open(wav, "rb").read()
    i = 12
    while i < len(b):
        cid, ln = b[i:i + 4], int.from_bytes(b[i + 4:i + 8], "little")
        if cid == b"data":
            return b[i + 8:i + 8 + ln]
        i += 8 + ln
    return b""


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_detect(ctx, files, detector):
    return _both(ctx.run([BIN, "detect", "--detector", detector] + list(files), timeout=900))


def act_detect_window(ctx, file, from_s, to_s):
    return _both(ctx.run([BIN, "detect", file, "--from", str(from_s), "--to", str(to_s)]))


def act_deployment_summary(ctx, files):
    return _both(ctx.run([BIN, "deployment"] + list(files)))


def act_live_detect(ctx, file, block):
    name = os.path.basename(file).split(".")
    start = "20" + name[1][:2] + "-" + name[1][2:4] + "-" + name[1][4:6] + "T" + name[1][6:8] + ":" + name[1][8:10] + ":" + name[1][10:12] + "Z"
    return _both(ctx.run([BIN, "live", "--block", str(block), "--start", start, "--deployment", "CS01-2025-01",
                          "--log", os.path.join(ctx.out, "live.detlog")], stdin=_pcm(ctx, file), timeout=600))


def act_whistles(ctx, file, from_s, to_s):
    return _both(ctx.run([BIN, "whistles", file, "--from", str(from_s), "--to", str(to_s)]))


def act_season_report(ctx, folder):
    return _both(ctx.run([BIN, "season", folder], timeout=1800))


def act_detect_parallel(ctx, files, threads):
    out = os.path.join(ctx.out, "detections.csv")
    ctx.run([BIN, "detect", "--threads", str(threads), "-o", out] + list(files), timeout=1200)
    r = ctx.run(["cat", out])
    return r


def act_ledger_migrate(ctx):
    led = os.path.join(ctx.out, "deployments.csv")
    ctx.run(["cp", "ledger/deployments.csv", led])
    rep = ctx.run([BIN, "ledger", "migrate", "--ledger", led])
    cat = ctx.run(["cat", led])
    rep["result"] = (rep.get("out") or "") + (rep.get("err") or "") + "\n" + (cat.get("out") or "")
    return rep


def act_show_detections(ctx, file):
    return _both(ctx.run([BIN, "show", file]))


def act_compare_deployments(ctx, logs):
    return _both(ctx.run([BIN, "compare"] + list(logs)))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1200))
