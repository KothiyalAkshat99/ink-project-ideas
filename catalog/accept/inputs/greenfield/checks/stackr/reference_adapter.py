# Reference CLI adapter for stackr, hand-written 2026-12-11 against the idea file's "Test surface"
# (`stackr info|stars|register|stack|calibrate|grades|nights|cosmetic|auto|doctor`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Nights are copied into the project's sky/ folder first.
import os
import shutil

BUILD = "cargo build --release --offline"
EXE = "target/release/stackr"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _night(ctx, src, only_first=None, folder_name=None):
    dst = os.path.join(ctx.src, "sky", folder_name or os.path.basename(src.rstrip("/")))
    shutil.rmtree(dst, ignore_errors=True)
    if only_first:
        os.makedirs(dst)
        for f in sorted(os.listdir(src))[:only_first]:
            shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    else:
        shutil.copytree(src, dst)
    return dst


def _join(*rs):
    return "\n".join((r.get("out") or "") + (r.get("err") or "") for r in rs)


def act_frame_info(ctx, file):
    return ctx.run([EXE, "info", file])


def act_star_list(ctx, file):
    return ctx.run([EXE, "stars", file])


def act_register_row(ctx, night, frame):
    r = ctx.run([EXE, "register", _night(ctx, night)], timeout=600)
    lines = (r.get("out") or "").splitlines()
    r["result"] = "\n".join(lines[:1] + [l for l in lines if frame in l]) + "\n" + (r.get("err") or "")
    return r


def act_stack_night(ctx, night, method=None, exclude=None, drizzle=None, bayer=None, only_first=None, folder_name=None):
    d = _night(ctx, night, only_first, folder_name)
    out = os.path.join(ctx.out, "out.fits")
    a = [EXE, "stack", d, "-o", out] + (["--method", method] if method else [])
    a += (["--exclude", ",".join(map(str, exclude))] if exclude else []) + (["--drizzle", str(drizzle)] if drizzle else [])
    a += ["--bayer", bayer] if bayer else []
    r = ctx.run(a, timeout=900)
    info = ctx.run([EXE, "info", out]) if os.path.exists(out) else {}
    r["result"] = _join(r, info)
    return r


def act_stack_checksum(ctx, night):
    out = os.path.join(ctx.out, "out.fits")
    ctx.run([EXE, "stack", _night(ctx, night), "-o", out], timeout=900)
    r = ctx.run(["sha256sum", out])
    r["result"] = (r.get("out") or "").split(" ")[0]
    return r


def act_preview_png(ctx, night):
    out = os.path.join(ctx.out, "out.fits")
    ctx.run([EXE, "stack", _night(ctx, night), "-o", out, "--preview", os.path.join(ctx.out, "preview.png")], timeout=900)
    return ctx.run(["file", os.path.join(ctx.out, "preview.png")])


def act_calibration_masters(ctx, night):
    d = _night(ctx, night)
    masters = os.path.join(ctx.out, "masters")
    r = ctx.run([EXE, "calibrate", d, "--masters", masters], timeout=900)
    stats = [ctx.read(os.path.join(masters, f)) for f in sorted(os.listdir(masters)) if f.endswith(".csv")] if os.path.isdir(masters) else []
    darks = [f for f in sorted(os.listdir(masters)) if "dark" in f.lower() and "flat" not in f.lower() and f.endswith(".fits")] if os.path.isdir(masters) else []
    info = ctx.run([EXE, "info", os.path.join(masters, darks[0])]) if darks else {}
    r["result"] = _join(r) + "\n" + "\n".join(stats) + "\n" + _join(info)
    return r


def act_rejection_report(ctx, night, method, only_first=None):
    d = _night(ctx, night, only_first)
    csv_path, png = os.path.join(ctx.out, "rejection.csv"), os.path.join(ctx.out, "rejection.png")
    r = ctx.run([EXE, "stack", d, "-o", os.path.join(ctx.out, "out.fits"), "--method", method,
                 "--rejection-csv", csv_path, "--rejection-map", png], timeout=900)
    extra = ctx.read(csv_path) if os.path.exists(csv_path) else ""
    f = ctx.run(["file", png]) if os.path.exists(png) else {}
    r["result"] = _join(r) + "\n" + extra + "\n" + _join(f)
    return r


def act_grade_night(ctx, night, twice=False):
    d = _night(ctx, night)
    r = ctx.run([EXE, "grade", d], timeout=900)
    if twice:
        ctx.run([EXE, "grade", d], timeout=900)
    g = ctx.run([EXE, "grades", "--night", os.path.basename(d)])
    n = ctx.run([EXE, "nights"])
    rows = sum(1 for l in (g.get("out") or "").splitlines() if ".fits" in l)
    r["result"] = _join(r, g, n) + "\nrows: %d\n" % rows
    return r


def act_big_run(ctx, night, dry_run=False, interrupt_after_seconds=None):
    out = os.path.join(ctx.out, "out.fits")
    a = [EXE, "stack", night, "-o", out] + (["--dry-run"] if dry_run else [])
    r = ctx.run(a, timeout=900, sigint_after=interrupt_after_seconds)
    r["result"] = _join(r)
    if interrupt_after_seconds:
        r["result"] += "\nout.fits: %s\n" % ("present" if os.path.exists(out) else "absent")
    return r


def act_colour_stack(ctx, night, bayer=None):
    d = _night(ctx, os.path.dirname(night.rstrip("/")))
    sub = os.path.join(d, os.path.basename(night.rstrip("/")))
    out, png = os.path.join(ctx.out, "out.fits"), os.path.join(ctx.out, "preview.png")
    r = ctx.run([EXE, "stack", sub, "-o", out, "--preview", png] + (["--bayer", bayer] if bayer else []), timeout=900)
    info = ctx.run([EXE, "info", out]) if os.path.exists(out) else {}
    f = ctx.run(["file", png]) if os.path.exists(png) else {}
    r["result"] = _join(r, info, f)
    return r


def act_cosmetic_list(ctx, night):
    csv_path = os.path.join(ctx.out, "fixed.csv")
    r = ctx.run([EXE, "stack", _night(ctx, night), "-o", os.path.join(ctx.out, "out.fits"), "--cosmetic",
                 "--cosmetic-csv", csv_path], timeout=900)
    text = ctx.read(csv_path) if os.path.exists(csv_path) else ""
    rows = max(0, len([l for l in text.splitlines() if l.strip()]) - 1)
    r["result"] = _join(r) + "\n" + text + "\nrows: %d\n" % rows
    return r


def act_auto_report(ctx, night, only_first=None, folder_name=None):
    d = _night(ctx, night, only_first, folder_name)
    out = os.path.join(ctx.out, "auto")
    os.makedirs(out, exist_ok=True)
    r = ctx.run([EXE, "auto", d, "-o", out], timeout=900)
    text, pngs = [], []
    for f in sorted(os.listdir(out)):
        p = os.path.join(out, f)
        if f.endswith(".md"):
            text.append(ctx.read(p))
        elif f.endswith(".png"):
            pngs.append(_join(ctx.run(["file", p])))
    r["result"] = _join(r) + "\n" + "\n".join(text) + "\n" + "\n".join(pngs)
    return r


def act_doctor(ctx, folder):
    r = ctx.run([EXE, "doctor", folder])
    r["result"] = _join(r)
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], timeout=900)
