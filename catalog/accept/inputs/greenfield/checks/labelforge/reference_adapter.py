# Reference CLI adapter for labelforge, hand-written 2026-12-11 against the idea file's "Test surface"
# (`labelforge encode|check|export|render|verify|run|serial|audit|menu`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The staff menu (s10) is driven by piping the typed keys on stdin.
import os
import re

BUILD = "go build -mod=vendor -o labelforge ."
EXE = "./labelforge"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_encode_modules(ctx, symbology, data, options=None):
    return _both(ctx.run([EXE, "encode", symbology, data, "--modules"] + list(options or []), env=ENV))


def act_check_file(ctx, file):
    return _both(ctx.run([EXE, "check", "--file", file], env=ENV))


def act_export_utf8(ctx, file):
    out = os.path.join(ctx.out, "articulos_utf8.csv")
    r = ctx.run([EXE, "export", file, "-o", out], env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_render_labels(ctx, data, to, template=None, device=None, start_at=None):
    out = os.path.join(ctx.out, "labels." + to)
    a = [EXE, "render"] + ([template] if template else []) + [data, "--to", to, "-o", out]
    a += (["--device", device] if device else []) + (["--start-at", str(start_at)] if start_at else [])
    r = _both(ctx.run(a, env=ENV))
    if r["rc"] == 0 and os.path.exists(out):
        if to == "pdf":
            r["result"] += _both(ctx.run(["pdfinfo", out]))["result"] + _both(ctx.run(["pdftotext", "-layout", out, "-"]))["result"]
        elif to == "png":
            r["result"] += _both(ctx.run(["file", out]))["result"]
        else:
            r["result"] += ctx.read(out)
    return r


def act_verify_grid(ctx, grid):
    return _both(ctx.run([EXE, "verify", grid], env=ENV))


def act_production_run(ctx, run, dry_run=False, zpl_out=False):
    out = os.path.join(ctx.out, "run.zpl")
    r = ctx.run([EXE, "run", run, "-o", out] + (["--dry-run"] if dry_run else []), env=ENV, timeout=120)
    if zpl_out and os.path.exists(out):
        r["result"] = (r.get("out") or "") + (r.get("err") or "") + ctx.read(out)
        return r
    log = ctx.run([EXE, "log", "--export", "-"], env=ENV)
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (log.get("out") or "")
    return r


def act_pallet_serials(ctx, count, parallel=False):
    a = [EXE, "serial", "next", "--count", str(count)]
    if parallel:
        r = ctx.run(["sh", "-c", "(%s) & (%s); wait" % (" ".join(a), " ".join(a))], env=ENV)
    else:
        r = ctx.run(a, env=ENV)
    return _both(r)


def act_audit_zpl(ctx, file):
    return _both(ctx.run([EXE, "audit", file], env=ENV))


def act_staff_menu(ctx, run, keys):
    out = os.path.join(ctx.out, "menu.zpl")
    stdin = "\n".join(run if k == "<path>" else k for k in keys) + "\n"
    r = ctx.run([EXE, "menu", "--zpl-out", out], stdin=stdin, env=ENV, timeout=120)
    zpl = ctx.read(out) if os.path.exists(out) else ""
    log = ctx.run([EXE, "log", "--export", "-"], env=ENV)
    labels = 0
    for block in re.findall(r"\^XA(.*?)\^XZ", zpl, re.S):
        m = re.search(r"\^PQ(\d+)", block)
        labels += int(m.group(1)) if m else 1
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + "\n" + zpl + "\n" + (log.get("out") or "") + "\nlabels: %d\n" % labels
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
