# Reference CLI adapter for tslog, hand-written 2026-12-14 against the idea file's test surface
# (`tslog mkfs|append|info|extract|fsck|daily|migrate|stitch`, `--stats`, TSLOG_TEAR_AT / TSLOG_TEAR_BYTES).
# No build exists yet: a worked example for the check_adapter LLM; every flag and path is a GUESS.
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
MAX_TEARS = 2000


def _exe(ctx):
    return os.path.join(ctx.src, "build", "tslog")


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _stat(r, key):
    for tok in reversed(_all(r).split()):
        if tok.startswith(key + "="):
            return tok.split("=", 1)[1]
    return ""


def _copy(ctx, src, name):
    dst = os.path.join(ctx.out, name)
    ctx.run(["rm", "-rf", dst])
    ctx.run(["cp", "--sparse=always", src, dst])
    return dst


def _extract(ctx, card, channel, frm="", to="", stats=False, name="x.csv"):
    out = os.path.join(ctx.out, name)
    cmd = [_exe(ctx), "extract", card, "--channel", channel, "--csv", out]
    if frm:
        cmd += ["--from", frm]
    if to:
        cmd += ["--to", to]
    if stats:
        cmd.append("--stats")
    return ctx.run(cmd), out


def _sel(text):
    return "".join(ln + "\n" for ln in text.splitlines() if ln.startswith(("station:", "time:", "channel ")))


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_info(ctx, card, only):
    r = ctx.run([_exe(ctx), "info", card])
    if only == "sel":
        r["result"] = _sel(r.get("out") or "")
    elif r["rc"] != 0:
        r["result"] = _all(r)
    return r


def act_extract(ctx, card, channel, frm, to, show):
    r, out = _extract(ctx, card, channel, frm, to, stats=(show == "reads"))
    if show == "csv" and r["rc"] == 0:
        r["result"] = ctx.read(out)
    elif show == "reads":
        r["result"] = _stat(r, "block_reads")
    elif show == "gaps":
        r["result"] = "".join(ln + "\n" for ln in (r.get("err") or "").splitlines() if ln.startswith("gap:"))
    elif show == "output":
        r["result"] = _all(r)
    return r


def act_fresh(ctx, chan, blocks, block_size, csv1, csv2, show):
    card = os.path.join(ctx.out, "fresh.img")
    ctx.run(["rm", "-f", card])
    cmd = [_exe(ctx), "mkfs", card, "--blocks", blocks, "--station", "RO-AP-11", "--name", "Gilău", "--channels", chan]
    if block_size:
        cmd += ["--block-size", block_size]
    r = ctx.run(cmd)
    if r["rc"] != 0:
        return r
    for f in [csv1] + ([csv2] if csv2 else []):
        r = ctx.run([_exe(ctx), "append", card, "--csv", f])
        if r["rc"] != 0 and show != "append" and show != "info_after":
            return r
    if show == "append":
        r["result"] = _all(r)
        return r
    if show.startswith("extract:"):
        x, out = _extract(ctx, card, show.split(":", 1)[1])
        if x["rc"] == 0:
            x["result"] = ctx.read(out)
        return x
    i = ctx.run([_exe(ctx), "info", card])
    if show == "info_sel":
        i["result"] = _sel(i.get("out") or "")
    elif show == "blocks":
        i["result"] = "".join(ln + "\n" for ln in (i.get("out") or "").splitlines() if ln.startswith("blocks:"))
    return i


def act_fsck(ctx, card, quick, show):
    c = _copy(ctx, card, "card.img")
    cmd = [_exe(ctx), "fsck", c] + (["--quick"] if quick == "yes" else [])
    if show == "reads":
        r = ctx.run(cmd + ["--stats"])
        r["result"] = _stat(r, "block_reads")
        return r
    r = ctx.run(cmd)
    if show == "out" or r["rc"] != 0:
        return r
    if show == "again":
        return ctx.run(cmd)
    x, out = _extract(ctx, c, show.split(":", 1)[1])
    if x["rc"] == 0:
        x["result"] = ctx.read(out)
    return x


def act_daily(ctx, card, channel, from_day, to_day):
    out = os.path.join(ctx.out, "daily.csv")
    cmd = [_exe(ctx), "daily", card, "--channel", channel, "--csv", out]
    if from_day:
        cmd += ["--from-day", from_day]
    if to_day:
        cmd += ["--to-day", to_day]
    r = ctx.run(cmd)
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def _csv_rows(text):
    return [ln.split(",")[-1] for ln in text.splitlines()[1:] if ln.strip()]


def act_tear_sweep(ctx, card, batch, sync_every, tear_bytes, quick, keep_from, show):
    probe = _copy(ctx, card, "probe.img")
    clean = ctx.run([_exe(ctx), "append", probe, "--csv", batch, "--sync-every", sync_every, "--stats"])
    if clean["rc"] != 0:
        return clean
    if show == "clean":
        clean["result"] = "".join(ln + "\n" for ln in (clean.get("out") or "").splitlines() if ln.strip())
        return clean
    w = int(_stat(clean, "block_writes") or 0)
    prefix, durable, old = set(), set(), set()
    cuts = 0
    fsck = ["fsck"] + (["--quick"] if quick == "yes" else [])
    for k in range(1, min(w, MAX_TEARS) + 1):
        c = _copy(ctx, card, "torn.img")
        t = ctx.run([_exe(ctx), "append", c, "--csv", batch, "--sync-every", sync_every],
                    env={"TSLOG_TEAR_AT": str(k), "TSLOG_TEAR_BYTES": tear_bytes})
        if t["rc"] == 75 and "TORN WRITE" in (t.get("err") or ""):
            cuts += 1
        synced = [ln.split()[1] for ln in (t.get("out") or "").splitlines() if ln.startswith("synced ")]
        f = ctx.run([_exe(ctx), *fsck[:1], c, *fsck[1:]])
        if f["rc"] != 0:
            prefix.add(f"fsck failed after a tear at write {k} (exit {f['rc']})")
            durable.add(f"fsck failed after a tear at write {k} (exit {f['rc']})")
            continue
        x, out = _extract(ctx, c, "probe", name="probe.csv")
        vals = _csv_rows(ctx.read(out)) if x["rc"] == 0 else ["extract-failed"]
        prefix.add(f"rows={len(vals)} first={vals[0] if vals else '-'} last={vals[-1] if vals else '-'}")
        durable.add(f"synced={synced[-1] if synced else 0} rows={len(vals)}")
        y, out2 = _extract(ctx, c, "level", keep_from, name="level.csv")
        h = ctx.run(["sha256sum", out2]) if y["rc"] == 0 else y
        old.add(((h.get("out") or "").split() or ["level-extract-failed"])[0])
    pick = {"prefix": prefix, "durable": durable, "old": old, "cuts": {f"cuts={cuts}/{w}"}}[show]
    return {"rc": 0, "out": "", "err": "", "result": "".join(ln + "\n" for ln in sorted(pick))}


def act_big_append(ctx, card, batch, channel, frm, show):
    c = _copy(ctx, card, "big.img")
    a = ctx.run([_exe(ctx), "append", c, "--csv", batch, "--stats"])
    if a["rc"] != 0:
        return a
    if show == "append_reads":
        a["result"] = _stat(a, "block_reads")
        return a
    x, out = _extract(ctx, c, channel, frm, stats=True)
    if show == "extract_reads":
        x["result"] = _stat(x, "block_reads")
    elif x["rc"] == 0:
        x["result"] = ctx.read(out)
    return x


def act_migrate(ctx, folder, blocks, show):
    card = os.path.join(ctx.out, "migrated.img")
    rep = os.path.join(ctx.out, "report.txt")
    ctx.run(["rm", "-f", card, rep])
    r = ctx.run([_exe(ctx), "migrate", folder, card, "--blocks", blocks, "--report", rep])
    if r["rc"] != 0:
        return r
    if show == "report":
        r["result"] = ctx.read(rep)
        return r
    if show.startswith("extract:"):
        x, out = _extract(ctx, card, show.split(":", 1)[1])
        if x["rc"] == 0:
            x["result"] = ctx.read(out)
        return x
    i = ctx.run([_exe(ctx), "info", card])
    i["result"] = _sel(i.get("out") or "")
    return i


def act_on_folder(ctx, folder, command):
    out = os.path.join(ctx.out, "o.csv")
    cmd = {"info": ["info", folder], "extract": ["extract", folder, "--channel", "level", "--csv", out],
           "daily": ["daily", folder, "--channel", "rain", "--csv", out], "fsck": ["fsck", folder]}[command]
    r = ctx.run([_exe(ctx)] + cmd)
    r["result"] = _all(r)
    return r


def act_stitch(ctx, folder, names, channel, gap, show):
    out = os.path.join(ctx.out, "stitched.csv")
    cmd = [_exe(ctx), "stitch"] + [os.path.join(folder, n) for n in names.split(",")] + ["--channel", channel, "--csv", out]
    if gap:
        cmd += ["--gap", gap]
    r = ctx.run(cmd)
    if r["rc"] != 0:
        r["result"] = _all(r)
    elif show == "csv":
        r["result"] = ctx.read(out)
    return r
