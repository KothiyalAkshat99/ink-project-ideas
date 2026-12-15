# Reference CLI adapter for slugline, hand-written 2026-12-11 against the CLI the idea file's "Test surface" names
# (`slugline render|proof|pages|scenes|report|lock|revise|compare|fdx|sides`). No real build of slugline exists yet:
# this is the worked example for the check_adapter LLM and for dry runs, not a tested mapping. Every flag below is a
# GUESS at what the model will build; the per-session adapter is rewritten from the real README/--help.
# PDF text: poppler-utils (pdfinfo, pdftotext) on the check host (card machine_needs.qa_tools).
import os

BUILD = "cargo build --offline --release"
EXE = "target/release/slugline"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _opts(paper=None, options=None):
    a = ["--paper", paper] if paper else []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        a += [flag] if v is True else ([] if v in (False, None) else [flag, str(v)])
    return a


def _pdf_text(ctx, pdf):
    info = ctx.run(["pdfinfo", pdf])
    txt = ctx.run(["pdftotext", "-layout", pdf, "-"])
    r = dict(txt)
    r["result"] = (info.get("out") or "") + "\n" + (txt.get("out") or "")
    return r


def act_render_proof(ctx, script, paper=None, options=None):
    return ctx.run([EXE, "proof", script] + _opts(paper, options))


def act_render_pdf(ctx, script, output, paper=None, options=None, stdin_from=None):
    out = os.path.join(ctx.out, os.path.basename(output))
    r = ctx.run([EXE, "render", script, "-o", out] + _opts(paper, options))
    if r["rc"] != 0:
        return r
    return _pdf_text(ctx, out)


def act_page_count(ctx, script, paper=None, options=None):
    return ctx.run([EXE, "pages", script, "--count"] + _opts(paper, options))


def act_list_pages(ctx, script, paper=None, options=None):
    return ctx.run([EXE, "pages", script] + _opts(paper, options))


def act_list_scenes(ctx, script, paper=None, options=None):
    return ctx.run([EXE, "scenes", script] + _opts(None, options) + (["--paper", paper] if paper else []))


def act_script_report(ctx, script, report, options=None):
    return ctx.run([EXE, "report", report.replace("_", "-"), script] + _opts(None, options))


def _locked_copy(ctx, locked_script, revisions, paper=None):
    """lock the white draft in a scratch project dir, then issue each revision in colour order"""
    proj = os.path.join(ctx.out, "proj")
    os.makedirs(proj, exist_ok=True)
    last = ctx.run([EXE, "lock", locked_script, "--project", proj] + _opts(paper))
    for rev in revisions or []:
        last = ctx.run([EXE, "revise", rev, "--project", proj] + _opts(paper))
    return proj, last


def act_lock_and_revise(ctx, locked_script, revisions, report, lock_twice=False, paper=None):
    proj, last = _locked_copy(ctx, locked_script, revisions, paper)
    if lock_twice:
        ctx.run([EXE, "lock", locked_script, "--project", proj, "--force"])
    if report == "lock_file":
        r = dict(last)
        r["result"] = ctx.read(os.path.join(proj, ".slugline", "lock.json"))
        return r
    script = (revisions or [locked_script])[-1]
    if report == "scenes":
        return ctx.run([EXE, "scenes", script, "--locked", "--project", proj] + _opts(paper))
    if report == "revised_pages":
        return ctx.run([EXE, "revise", script, "--project", proj, "--list"])
    if report == "status":
        return ctx.run([EXE, "lock", "--status", "--project", proj])
    if report == "proof":
        return ctx.run([EXE, "proof", script, "--locked", "--project", proj] + _opts(paper))
    raise Unsupported("report " + report)


def act_fdx_import(ctx, fdx, output):
    out = os.path.join(ctx.out, os.path.basename(output))
    r = ctx.run([EXE, "fdx", "in", fdx, "-o", out])
    if r["rc"] == 0:
        r["result"] = ctx.read(out) + "\n" + (r.get("err") or "")
    return r


def act_fdx_export(ctx, script, output, options=None):
    out = os.path.join(ctx.out, os.path.basename(output))
    o = dict(options or {})
    if o.pop("round_trip", False):
        mid = os.path.join(ctx.out, "rt.fountain")
        ctx.run([EXE, "fdx", "in", script, "-o", mid])
        script = mid
    r = ctx.run([EXE, "fdx", "out", script, "-o", out] + _opts(None, o))
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_compare_drafts(ctx, old, new, output, options=None):
    if output == "report_pdf":
        pdf = os.path.join(ctx.out, "compare.pdf")
        r = ctx.run([EXE, "compare", old, new, "--pdf", pdf] + _opts(None, options))
        return r if r["rc"] != 0 else _pdf_text(ctx, pdf)
    flag = {"csv": [], "summary": ["--summary"], "cast": ["--cast"]}[output]
    return ctx.run([EXE, "compare", old, new] + flag + _opts(None, options))


def act_make_sides(ctx, locked_script, callsheets, output, revisions=None, options=None):
    proj, _ = _locked_copy(ctx, locked_script, revisions)
    script = (revisions or [locked_script])[-1]
    r = ctx.run([EXE, "sides", script, "--project", proj, "--out-dir", ctx.out] + list(callsheets) + _opts(None, options))
    if r["rc"] != 0 or output in ("pages", "cover", "csv"):
        if output == "csv":
            r["result"] = "\n".join(ctx.read(os.path.join(ctx.out, f)) for f in sorted(ctx.files()) if f.endswith(".csv"))
        return r
    pdfs = sorted(f for f in ctx.files() if f.endswith(".pdf"))
    return _pdf_text(ctx, os.path.join(ctx.out, pdfs[0])) if pdfs else r


def act_run_tests(ctx, env=None):
    return ctx.run(["cargo", "test", "--offline"], env=env)
