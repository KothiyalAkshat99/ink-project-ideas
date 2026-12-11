# Reference CLI adapter for legible, hand-written 2026-12-11 against the idea file's "Test surface"
# (`legible points|scale|measure|design|printcheck|audit|compare|layout|export`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Output is asked as CSV where the tool offers it, and the adapter
# only keeps the lines that mention the requested floor mark / label (reshaping, no computing).
import os

BUILD = "npm run build --silent"
CLI = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(CLI + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _only(r, needle):
    if needle:
        text = (r.get("out") or "") + "\n" + (r.get("err") or "")
        r["result"] = "\n".join(line for line in text.splitlines() if needle in line)
    else:
        _both(r)
    return r


def _room(svgs, photos, photo_index, font_metrics=None, obstructions=None, standard=None):
    a = []
    for s in svgs or []:
        a += ["--svg", s]
    for p in photos or []:
        a += ["--photo", p]
    for i in ([photo_index] if isinstance(photo_index, str) else photo_index or []):
        a += ["--photo-index", i]
    if font_metrics:
        a += ["--font-metrics", font_metrics]
    if obstructions:
        a += ["--obstructions", obstructions]
    if standard:
        a += ["--standard", standard]
    return a


def act_viewing_points(ctx, disto, tripod_mm, labels=None, point=None):
    a = CLI + ["points", disto, "--tripod-mm", str(tripod_mm), "--format", "csv"]
    if labels:
        a += ["--labels", labels]
    return _only(ctx.run(a), point)


def act_photo_scale(ctx, photo):
    return _both(ctx.run(CLI + ["scale", photo]))


def act_measure_photo(ctx, photo, label):
    return _both(ctx.run(CLI + ["measure", photo, "--label", label]))


def act_design_sizes(ctx, svg, font_metrics=None):
    a = CLI + ["design", svg] + (["--font-metrics", font_metrics] if font_metrics else [])
    return _both(ctx.run(a))


def act_print_check(ctx, svgs, photos, photo_index, font_metrics=None, label=None):
    return _only(ctx.run(CLI + ["printcheck"] + _room(svgs, photos, photo_index, font_metrics) + ["--format", "csv"]),
                 label)


def act_audit_room(ctx, standard, disto, tripod_mm, svgs, photos, photo_index, font_metrics=None,
                   obstructions=None, point=None):
    a = CLI + ["audit", disto, "--tripod-mm", str(tripod_mm), "--format", "csv"]
    a += _room(svgs, photos, photo_index, font_metrics, obstructions, standard)
    return _only(ctx.run(a), point)


def act_compare_visits(ctx, visit1, visit2, standard, svgs, photos, photo_index, font_metrics=None,
                       obstructions=None, point=None):
    a = CLI + ["compare", visit1["disto"], "--tripod-mm", str(visit1["tripod_mm"]),
               visit2["disto"], "--tripod-mm", str(visit2["tripod_mm"]), "--format", "csv"]
    a += _room(svgs, photos, photo_index, font_metrics, obstructions, standard)
    return _only(ctx.run(a), point)


def act_compare_layout(ctx, current, layout, revised_svgs, standard, svgs, photos, photo_index, font_metrics=None,
                       obstructions=None, point=None):
    a = CLI + ["layout", current["disto"], "--tripod-mm", str(current["tripod_mm"]), "--plan", layout,
               "--format", "csv"]
    for s in revised_svgs:
        a += ["--revised-svg", s]
    a += _room(svgs, photos, photo_index, font_metrics, obstructions, standard)
    return _only(ctx.run(a), point)


def _pack(ctx, r, out):
    """the export's own messages, the files it wrote, `file` on every image, then the CSV text (reshaping only)."""
    names = sorted(os.path.join(root, f) for root, _d, files in os.walk(out) for f in files)
    text = (r.get("out") or "") + (r.get("err") or "") + "\n" + "\n".join(os.path.relpath(n, out) for n in names)
    for n in names:
        if n.lower().endswith((".jpg", ".jpeg", ".png")):
            text += "\n" + (ctx.run(["file", n]).get("out") or "")
    for n in names:
        if n.lower().endswith(".csv"):
            text += "\n" + ctx.read(n)
    r["result"] = text
    return r


def act_export_pack(ctx, standard, disto, svgs, photos, photo_index, font_metrics=None, obstructions=None):
    out = os.path.join(ctx.out, "pacchetto")
    a = CLI + ["export", disto["disto"], "--tripod-mm", str(disto["tripod_mm"]), "-o", out]
    a += _room(svgs, photos, photo_index, font_metrics, obstructions, standard)
    return _pack(ctx, ctx.run(a), out)


def act_run_tests(ctx):
    return _both(ctx.run(["npx", "vitest", "run"], timeout=600))
