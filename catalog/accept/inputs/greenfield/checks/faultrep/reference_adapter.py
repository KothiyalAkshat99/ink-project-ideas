# Reference CLI adapter for faultrep, hand-written 2026-12-12 against the idea file's "Test surface"
# (`faultrep --register DIR ingest|list|summary|settings|expect|review|trends|extract|stats ...`). No build exists
# yet: a worked example for the check_adapter LLM; every flag is a GUESS. The register goes to ctx.out.
import csv
import functools
import io
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j && ctest --test-dir build -N"
EXE = ["build/faultrep"]


def _project(text, columns):
    rows = [r for r in csv.reader(io.StringIO(text)) if r]
    if not rows:
        return text
    idx = {h.strip().lower(): i for i, h in enumerate(rows[0])}
    if not all(c.lower() in idx for c in columns):
        return text
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for r in rows:
        w.writerow([r[idx[c.lower()]] if idx[c.lower()] < len(r) else "" for c in columns])
    return buf.getvalue()


def projected(fn):
    """csv-equal column subsets: the result keeps only the asked columns."""
    @functools.wraps(fn)
    def wrap(ctx, *a, columns=None, **kw):
        r = fn(ctx, *a, **kw)
        if columns and r.get("rc") == 0:
            r["result"] = _project(r.get("result") or "", columns)
        return r
    return wrap


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _reg(ctx, name="register"):
    return ["--register", os.path.join(ctx.out, name)]


def _ingest(ctx, drops, relays, settings=None, name="register"):
    base = EXE + _reg(ctx, name) + ["--relays", relays]
    r = None
    if settings:
        r = ctx.run(base + ["settings", "load", settings])
        if r["rc"] != 0:
            return base, r
    for d in drops:
        r = ctx.run(base + ["ingest", d], timeout=600)
        if r["rc"] != 0:
            return base, r
    return base, r


def act_ingest(ctx, drops, relays):
    base = EXE + _reg(ctx) + ["--relays", relays]
    out = {"rc": 0, "out": "", "err": ""}
    for d in drops:
        r = ctx.run(base + ["ingest", d])
        out["out"] += r.get("out") or ""
        out["err"] += r.get("err") or ""
        out["rc"] = r["rc"] or out["rc"]
    return _both(out)


@projected
def act_register_list(ctx, drops, relays):
    base, r = _ingest(ctx, drops, relays)
    if r and r["rc"] != 0:
        return _both(r)
    s = ctx.run(base + ["list", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_channel_peak(ctx, recording, channel, relays):
    r = ctx.run(EXE + ["--relays", relays, "show", recording, "--channel", channel, "--peak"])
    r["result"] = (r.get("out") or "").strip()
    return r


@projected
def act_summarise(ctx, drops, relays):
    base, r = _ingest(ctx, drops, relays)
    if r and r["rc"] != 0:
        return _both(r)
    s = ctx.run(base + ["summary", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_register_files(ctx, drops, relays, ask_for_plots=None):
    base, r = _ingest(ctx, drops, relays)
    if r and r["rc"] != 0:
        return _both(r)
    s = ctx.run(base + ["summary"] + (["--plots"] if ask_for_plots else []))
    listing = "\n".join(ctx.files())
    s["result"] = listing + "\n" + (s.get("out") or "") + (s.get("err") or "")
    return s


def act_expected_time(ctx, settings, relay, phase_current, at, relays, ground_current=None):
    base = EXE + _reg(ctx) + ["--relays", relays]
    r = ctx.run(base + ["settings", "load", settings])
    if r["rc"] != 0:
        return _both(r)
    args = ["expect", relay, "--current", str(phase_current), "--at", at]
    if ground_current is not None:
        args += ["--ground-current", str(ground_current)]
    s = ctx.run(base + args)
    s["result"] = s.get("out") or ""
    return s


def _signoffs(ctx, base, signoffs):
    for so in signoffs or []:
        r = ctx.run(base + ["review", "sign", "--relay", so["relay"], "--trigger", so["trigger_time"], "--by", so["by"]])
        if r["rc"] != 0:
            return r
    return None


@projected
def act_review(ctx, drops, relays, settings, settings_export=None, signoffs=None):
    base, r = _ingest(ctx, drops, relays, settings)
    if r and r["rc"] != 0:
        return _both(r)
    r = _signoffs(ctx, base, signoffs)
    if r:
        return _both(r)
    if settings_export:
        r = ctx.run(base + ["settings", "import", settings_export])
        if r["rc"] != 0:
            return _both(r)
    s = ctx.run(base + ["review", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_review_queue(ctx, drops, relays, settings, signoffs=None):
    base, r = _ingest(ctx, drops, relays, settings)
    if r and r["rc"] != 0:
        return _both(r)
    r = _signoffs(ctx, base, signoffs)
    if r:
        return _both(r)
    s = ctx.run(base + ["review", "queue"])
    s["result"] = s.get("out") or ""
    return s


@projected
def act_trends(ctx, drops, relays, settings, report):
    base, r = _ingest(ctx, drops, relays, settings)
    if r and r["rc"] != 0:
        return _both(r)
    sub = {"repeat": "repeat-faults", "breakers": "slow-breakers", "nosettings": "no-settings"}[report]
    s = ctx.run(base + ["trends", sub, "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_extract(ctx, recording, channels, from_s, to_s, relays):
    out = os.path.join(ctx.out, "extract.csv")
    r = ctx.run(EXE + ["--relays", relays, "extract", recording, "--channels", ",".join(channels),
                       "--from", str(from_s), "--to", str(to_s), "-o", out])
    if r["rc"] != 0 or not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_bulk_ingest(ctx, tar, manifest, relays, then_manifest=None, remove_dat_files=None):
    r = ctx.run(["tar", "-xf", tar, "-C", ctx.out])
    if r["rc"] != 0:
        return _both(r)
    root = os.path.join(ctx.out, "archive_sample")
    base = EXE + _reg(ctx) + ["--relays", relays]
    r = ctx.run(base + ["ingest", root, "--manifest", os.path.join(root, manifest)], timeout=600)
    if r["rc"] != 0:
        return _both(r)
    pre = ""
    if then_manifest:
        r = ctx.run(base + ["ingest", root, "--manifest", os.path.join(root, then_manifest)], timeout=600)
        if r["rc"] != 0:
            return _both(r)
        pre = (r.get("out") or "") + (r.get("err") or "")
    if remove_dat_files:
        ctx.run(["find", root, "-name", "*.dat", "-delete"])
    s = ctx.run(base + ["stats", "--csv"])
    s["result"] = pre + (s.get("out") or "")
    return s


@projected
def act_rereview(ctx, drops, relays, settings, settings_export, signoffs=None):
    base, r = _ingest(ctx, drops, relays, settings)
    if r and r["rc"] != 0:
        return _both(r)
    r = _signoffs(ctx, base, signoffs)
    if r:
        return _both(r)
    r = ctx.run(base + ["settings", "import", settings_export])
    if r["rc"] != 0:
        return _both(r)
    s = ctx.run(base + ["review", "rereview", "--csv"])
    s["result"] = s.get("out") or ""
    return s


def act_settings_diff(ctx, settings, settings_export, relay):
    base = EXE + _reg(ctx)
    for a in (["settings", "load", settings], ["settings", "import", settings_export]):
        r = ctx.run(base + a)
        if r["rc"] != 0:
            return _both(r)
    s = ctx.run(base + ["settings", "diff", relay])
    s["result"] = s.get("out") or ""
    return s
