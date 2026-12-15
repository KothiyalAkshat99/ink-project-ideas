# Reference CLI adapter for inkrail, hand-written 2026-12-14 against the idea file's "Test surface"
# (`inkrail render|dump|glyphs|words|lines|dither|update|simulate|migrate|check`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Frame hashing, plan replay and the cost model are done
# here, never taken from the product.
import glob
import hashlib
import os
import re

BUILD = "cargo build --offline --release"
BIN = "target/release/inkrail"


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _netpbm(path):
    """Canonical rows: mono 0/1 (1 black), tricolour 0/1/2 (2 red), grey 0..3 (3 black)."""
    b = open(path, "rb").read()
    toks, i = [], 0
    while len(toks) < 4:
        while b[i:i + 1].isspace():
            i += 1
        if b[i:i + 1] == b"#":
            while b[i:i + 1] not in (b"\n", b""):
                i += 1
            continue
        j = i
        while not b[j:j + 1].isspace():
            j += 1
        toks.append(b[i:j].decode())
        i = j
        if toks[0] in ("P1", "P4") and len(toks) == 3:
            break
    magic, w, h = toks[0], int(toks[1]), int(toks[2])
    mx = int(toks[3]) if len(toks) > 3 else 1
    data = b[i + 1:]
    rows = []
    if magic == "P4":
        stride = (w + 7) // 8
        for y in range(h):
            row = data[y * stride:(y + 1) * stride]
            rows.append([(row[x // 8] >> (7 - x % 8)) & 1 for x in range(w)])
    elif magic == "P1":
        bits = [c for c in data.decode() if c in "01"]
        rows = [[int(c) for c in bits[y * w:(y + 1) * w]] for y in range(h)]
    elif magic in ("P5", "P2"):
        vals = list(data[:w * h]) if magic == "P5" else [int(v) for v in data.split()]
        two = set(vals) <= {0, mx}  # a black-and-white frame written as grey: mono digits
        rows = [[(1 if vals[y * w + x] == 0 else 0) if two else 3 - round(vals[y * w + x] * 3 / mx)
                 for x in range(w)] for y in range(h)]
    elif magic in ("P6", "P3"):
        vals = list(data[:w * h * 3]) if magic == "P6" else [int(v) for v in data.split()]
        rows = []
        for y in range(h):
            row = []
            for x in range(w):
                r, g, bl = vals[(y * w + x) * 3:(y * w + x) * 3 + 3]
                row.append(2 if (r > g + 64 and r > bl + 64) else (0 if r + g + bl > 3 * mx // 2 else 1))
            rows.append(row)
    return rows


def _summary(rows):
    text = "\n".join("".join(str(c) for c in r) for r in rows)
    flat = [c for r in rows for c in r]
    return "frame_sha256=%s width=%d height=%d black=%d red=%d" % (
        hashlib.sha256(text.encode()).hexdigest(), len(rows[0]) if rows else 0, len(rows),
        sum(1 for c in flat if c in (1, 3)), flat.count(2))


def _render(ctx, layout, feed, now, out):
    cmd = [BIN, "render", layout, "-o", out]
    if feed:
        cmd += ["--feed", feed]
    if now:
        cmd += ["--now", now]
    return ctx.run(cmd)


def _frame_out(ctx, name):
    return os.path.join(ctx.out, name)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_glyphs(ctx, text):
    r = ctx.run([BIN, "glyphs", "--font", "fonts/inkrail_test_24.bdf", text])
    r["result"] = _both(r)
    return r


def act_render(ctx, layout, feed, now):
    out = _frame_out(ctx, "frame.pnm")
    r = _render(ctx, layout, feed, now, out)
    files = glob.glob(out + "*")
    r["result"] = (_summary(_netpbm(files[0])) if files else "no frame") + "\n" + _both(r)
    return r


def act_dump(ctx, layout, feed, now):
    r = ctx.run([BIN, "render", layout, "--feed", feed, "--now", now, "--dump"])
    r["result"] = _both(r)
    return r


def act_words(ctx, text):
    r = ctx.run([BIN, "words", "--dict", "dict/thai_words.txt", text])
    r["result"] = _both(r)
    return r


def act_lines(ctx, text, width, max_lines):
    r = ctx.run([BIN, "lines", "--dict", "dict/thai_words.txt", "--font", "fonts/inkrail_test_24.bdf",
                 "--width", str(width), "--max-lines", str(max_lines), text])
    r["result"] = (r.get("out") or "").rstrip("\n")
    return r


def act_dither(ctx, image, kind):
    out = _frame_out(ctx, "dither.pnm")
    r = ctx.run([BIN, "dither", image, "--panel", kind, "-o", out])
    files = glob.glob(out + "*")
    r["result"] = (_summary(_netpbm(files[0])) if files else "no output") + "\n" + _both(r)
    return r


def _apply(prev, new, plan, step, kind):
    cur = [list(r) for r in prev]
    cost, aligned, windows, full = 0, 1, 0, 0
    H, W = len(new), len(new[0])
    for ln in plan.splitlines():
        p = ln.split()
        if not p:
            continue
        if p[0] == "full":
            cur = [list(r) for r in new]
            full = 1
            cost += (48 if kind == "mono" else 64) * W * H
        elif p[0] == "window":
            x, y, w, h = map(int, p[1:5])
            windows += 1
            if x % step or w % step:
                aligned = 0
            for yy in range(max(0, y), min(H, y + h)):
                cur[yy][max(0, x):min(W, x + w)] = new[yy][max(0, x):min(W, x + w)]
            cost += (12 if kind == "mono" else 16) * w * h + 2000
    return int(cur == new), aligned, cost, windows, full


def act_update(ctx, layout, feed, from_utc, to_utc, kind, field):
    a, b, plan = _frame_out(ctx, "a.pnm"), _frame_out(ctx, "b.pnm"), _frame_out(ctx, "plan.txt")
    r = ctx.run([BIN, "update", layout, "--feed", feed, "--from", from_utc, "--to", to_utc,
                 "--before", a, "--after", b, "--plan", plan])
    try:
        vals = _apply(_netpbm(a), _netpbm(b), open(plan).read(), 8 if kind == "mono" else 4, kind)
    except OSError:
        vals = (0, 0, 0, 0, 0)
    d = dict(zip(("equal", "aligned", "cost", "windows", "full"), vals))
    r["result"] = str(d[field]) if field else " ".join("%s=%s" % kv for kv in d.items())
    return r


def act_simulate(ctx, layout, feed, start, minutes):
    out = _frame_out(ctx, "sim")
    os.makedirs(out, exist_ok=True)
    r = ctx.run([BIN, "simulate", layout, "--feed", feed, "--start", start, "--minutes", str(minutes), "--out", out],
                timeout=1800)
    frames = sorted(glob.glob(os.path.join(out, "frame_*")))
    if not frames:
        r["result"] = "no frames\n" + _both(r)
        return r
    cur = _netpbm(frames[0])
    all_eq, al, streak, best, fulls, lines = 1, 1, 0, 0, [], []
    for m in range(1, minutes + 1):
        fr = [f for f in frames if re.search(r"frame_0*%d\." % m, os.path.basename(f))]
        pl = glob.glob(os.path.join(out, "plan_%03d*" % m))
        new = _netpbm(fr[0]) if fr else cur
        eq, a, cost, wins, full = _apply(cur, new, open(pl[0]).read() if pl else "", 8, "mono")
        all_eq &= eq
        al &= a
        cur = new
        if full:
            fulls.append(m)
            streak = 0
            kind = "full"
        elif wins:
            streak += 1
            kind = "partial"
        else:
            kind = "none"
        best = max(best, streak)
        lines.append("tick %03d %s cost=%d" % (m, kind, cost))
    r["result"] = "all_equal=%d aligned=%d max_partial_streak=%d full_count=%d full_minutes=%s\n%s" % (
        all_eq, al, best, len(fulls) + 1, ",".join(map(str, fulls)), "\n".join(lines))
    return r


def act_migrate(ctx, layout):
    dst = _frame_out(ctx, "migrated.layout")
    r = ctx.run([BIN, "migrate", layout, "-o", dst])
    text = open(dst).read() if os.path.exists(dst) else ""
    r["result"] = text + "\n" + _both(r) + "\nexit=%s" % r.get("rc")
    return r


def act_render_migrated(ctx, layout, feed, now):
    dst = os.path.join(os.path.dirname(os.path.abspath(layout)), "_migrated_copy.layout")
    ctx.run([BIN, "migrate", layout, "-o", dst])
    return act_render(ctx, dst, feed, now)


def act_load(ctx, layout):
    r = ctx.run([BIN, "check", layout])
    r["result"] = _both(r) + "\nexit=%s" % r.get("rc")
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline"], timeout=1200)
    r["result"] = _both(r)
    return r
