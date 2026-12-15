# Reference CLI adapter for labelrecon, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = None
LR = ["python3", "-m", "labelrecon"]
OFF = {"QT_QPA_PLATFORM": "offscreen"}


def smoke(ctx):
    return ctx.run(LR + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _csv_with_extra(ctx, decisions, extra):
    path = os.path.join(ctx.out, "decisions.csv")
    ctx.run(["sh", "-c", 'cp "$1" "$2" && shift 2 && for r in "$@"; do printf "%s,\\n" "$r" >> "$0"; done', path,
             decisions, path] + list(extra or []))
    return path


def act_info(ctx, a, b, raw):
    return _both(ctx.run(LR + ["info", a, b, "--raw", raw]))


def act_compare(ctx, a, b, raw):
    return _both(ctx.run(LR + ["diff", a, b, "--raw", raw]))


def act_metrics(ctx, a, b, raw=None):
    return _both(ctx.run(LR + ["metrics", a, b] + (["--raw", raw] if raw else [])))


def act_view_flags(ctx, a, b, raw, steps):
    png = os.path.join(ctx.out, "shot.png")
    st = os.path.join(ctx.out, "state.json")
    r = ctx.run(LR + ["view", a, b, "--raw", raw, "--headless", "--next", str(steps), "--screenshot", png,
                      "--state", st], env=OFF, timeout=120)
    t = ctx.run(["sh", "-c", 'cat "$1"; echo; file "$2"', "x", st, png])
    r["result"] = (t.get("out") or "") + (r.get("err") or "")
    return r


def act_apply_decisions(ctx, a, b, raw, decisions, extra, reference):
    csv = _csv_with_extra(ctx, decisions, extra)
    out = os.path.join(ctx.out, "reconciled.tif")
    r = ctx.run(LR + ["apply", a, b, "--raw", raw, "--decisions", csv, "-o", out])
    c = ctx.run(LR + ["diff", out, reference, "--raw", raw])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (c.get("out") or "") + (c.get("err") or "")
    return r


def act_history_undo(ctx, a, b, raw, decisions, extra, reference):
    csv = _csv_with_extra(ctx, decisions, extra)
    sess = os.path.join(ctx.out, "review.lrs")
    r = ctx.run(LR + ["review", "new", a, b, "--raw", raw, "-s", sess])
    ctx.run(["sh", "-c", 'tail -n +2 "$1" | while IFS=, read a t c n; do "$2" "$3" "$4" decide -s "$5" --ana "$a" '
             '--tomas "$t" --choice "$c"; done', "x", csv, LR[0], LR[1], LR[2], sess])
    ctx.run(LR + ["review", "undo", "-s", sess])
    out = os.path.join(ctx.out, "reconciled.tif")
    w = ctx.run(LR + ["review", "write", "-s", sess, "-o", out])
    c = ctx.run(LR + ["diff", out, reference, "--raw", raw])
    r["result"] = (w.get("out") or "") + (w.get("err") or "") + (c.get("out") or "") + (c.get("err") or "")
    return r


def act_slide_diff(ctx, a, b):
    return _both(ctx.run(LR + ["diff", a, b, "--tiled"], timeout=600))


def act_export_handover(ctx, a, b, raw, decisions):
    out = os.path.join(ctx.out, "handover")
    r = ctx.run(LR + ["export", a, b, "--raw", raw, "--decisions", decisions, "--out", out])
    t = ctx.run(["sh", "-c", 'ls -R "$1"; for f in $(find "$1" -name "*.csv"); do head -n 1 "$f"; done', "x", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (t.get("out") or "")
    return r


def act_old_csv_import(ctx, decisions):
    return _both(ctx.run(LR + ["import-csv", decisions]))


def act_run_tests(ctx):
    return ctx.run(["python3", "-m", "pytest", "-q"], env=OFF, timeout=600)
