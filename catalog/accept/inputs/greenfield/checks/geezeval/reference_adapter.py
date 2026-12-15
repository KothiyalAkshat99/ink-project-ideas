# Reference CLI adapter for geezeval, hand-written 2026-12-14 against the idea file's "Test surface"
# (`geezeval eval|norm|compare|line|classes|convert|errors|gallery|gate`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS.
import os, re

BUILD = "python3 -m venv .venv && .venv/bin/pip install --no-index --find-links vendor/wheels -e ."
BIN = ".venv/bin/geezeval"
UNSUPPORTED = []   # after s8 the adapter LLM adds "sera_view" here once the product has no SERA view


def _cli(ctx, args, **kw):
    return ctx.run([BIN] + args, **kw)


def _file(ctx, r, path):
    if os.path.exists(path):
        r["result"] = ctx.read(path)
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_evaluate(ctx, evalset, output):
    return _cli(ctx, ["eval", evalset, output, "--csv"])


def _by_language(r):
    rows = r["out"].splitlines()
    r["result"] = "\n".join(x for x in rows if "/" not in x.split(",")[0]) + "\n"
    return r


def act_evaluate_by_language(ctx, evalset, output):
    return _by_language(_cli(ctx, ["eval", evalset, output, "--csv"]))


def act_normalize(ctx, text, lang):
    r = _cli(ctx, ["norm", "--lang", lang, text])
    r["result"] = r["out"].rstrip("\n")
    return r


def act_compare_report(ctx, evalset, baseline, candidate):
    path = os.path.join(ctx.out, "report.md")
    return _file(ctx, _cli(ctx, ["compare", evalset, baseline, candidate, "-o", path]), path)


def act_line_view(ctx, evalset, output, line_id):
    return _cli(ctx, ["line", evalset, output, line_id])


def act_sera_view(ctx, evalset, output, line_id):
    return _cli(ctx, ["line", evalset, output, line_id, "--sera"])


def act_clusters(ctx, evalset, outputs):
    return _cli(ctx, ["classes", evalset] + list(outputs) + ["--csv"])


def act_convert(ctx, evalset):
    path = os.path.join(ctx.out, "converted.jsonl")
    return _file(ctx, _cli(ctx, ["convert", evalset, "-o", path]), path)


def act_convert_then_evaluate(ctx, evalset, output):
    path = os.path.join(ctx.out, "converted.jsonl")
    _cli(ctx, ["convert", evalset, "-o", path])
    return _by_language(_cli(ctx, ["eval", path, output, "--csv"]))


def act_error_lines(ctx, evalset, output):
    return _cli(ctx, ["errors", evalset, output, "--csv"])


def act_error_gallery(ctx, evalset, output):
    d = os.path.join(ctx.out, "gallery")
    r = _cli(ctx, ["gallery", evalset, output, "-o", d])
    r["result"] = "\n".join(sorted(os.listdir(d))) + "\n" if os.path.isdir(d) else ""
    return r


def _stats(ctx, evalset, output):
    return _cli(ctx, ["eval", evalset, output, "--stats"], timeout=3600)


def act_big_eval_cer(ctx, evalset, output):
    r = _stats(ctx, evalset, output)
    m = re.search(r"(?im)^\s*(?:all|overall)\b.*?cer\D*([\d.]+)", r["out"])
    r["result"] = m.group(1) if m else ""
    return r


def act_big_eval_cells(ctx, evalset, output):
    r = _stats(ctx, evalset, output)
    m = re.search(r"(?im)cells\D*([\d,]+)", r["out"] + r["err"])
    r["result"] = m.group(1).replace(",", "") if m else ""
    return r


def act_gate(ctx, evalsets, baseline_dir, candidate_dir, rules, as_of):
    return _cli(ctx, ["gate", "--rules", rules, "--baseline", baseline_dir, "--candidate", candidate_dir,
                      "--as-of", as_of] + list(evalsets))


def act_run_tests(ctx):
    return ctx.run([".venv/bin/python", "-m", "pytest", "-q"], timeout=1800)
