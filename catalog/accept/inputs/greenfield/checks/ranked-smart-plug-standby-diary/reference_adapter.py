# Reference CLI adapter for idlewatt (ranked-smart-plug-standby-diary), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "go build -mod=vendor -o idlewatt ."
EXE = "./idlewatt"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _fit(ctx, paired):
    for plug, ref in paired or []:
        ctx.run([EXE, "correct", "fit", plug, ref], env=ENV)


def act_read_log(ctx, file, protocol=None):
    return _both(ctx.run([EXE, "read", file] + (["--protocol", protocol] if protocol else []), env=ENV))


def act_modes(ctx, file, on_w, standby_w, min_dwell_s=None):
    a = [EXE, "modes", file, "--on-w", str(on_w), "--standby-w", str(standby_w)]
    if min_dwell_s:
        a += ["--min-dwell", "%ss" % min_dwell_s]
    return _both(ctx.run(a, env=ENV))


def act_stability(ctx, file):
    return _both(ctx.run([EXE, "stability", file], env=ENV))


def act_fit_correction(ctx, plug_file, ref_file):
    return _both(ctx.run([EXE, "correct", "fit", plug_file, ref_file], env=ENV))


def act_apply_correction(ctx, file, paired):
    _fit(ctx, paired)
    return _both(ctx.run([EXE, "correct", "apply", file], env=ENV))


def act_import_sheet(ctx, file):
    return _both(ctx.run([EXE, "import-sheet", file], env=ENV))


def act_gaps(ctx, file, protocol=None):
    return _both(ctx.run([EXE, "gaps", file] + (["--protocol", protocol] if protocol else []), env=ENV))


def act_units(ctx, sheet, folder):
    return _both(ctx.run([EXE, "units", "--sheet", sheet, folder], env=ENV))


def act_compare_firmware(ctx, before, paired, after=None, split_at=None):
    _fit(ctx, paired)
    a = [EXE, "compare", before] + ([after] if after else []) + (["--split-at", split_at] if split_at else [])
    return _both(ctx.run(a, env=ENV))


def act_survey(ctx, index):
    return _both(ctx.run([EXE, "survey", index], env=ENV, timeout=120))


def act_council_report(ctx, sheet, folder, paired):
    _fit(ctx, paired)
    out = os.path.join(ctx.out, "council.csv")
    r = ctx.run([EXE, "report", "--sheet", sheet, folder, "-o", out], env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_read_readme(ctx):
    r = ctx.run(["cat", "README.md"])
    return _both(r)


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
