# Reference CLI adapter for quotecheck, hand-written 2026-12-11 against the idea file's "Test surface"
# (`quotecheck cites|check|numbers|claims|compare|revision|review|annotate`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV; result is passed through as text.
import os

BUILD = "python3 -m pip install -e . --no-deps --no-build-isolation -q"
EXE = ["python3", "-m", "quotecheck"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _src(sources):
    a = []
    for s in sources or []:
        a += ["--sources", s]
    return a


def act_list_citations(ctx, draft, refs):
    return _out(ctx.run(EXE + ["cites", draft, "--refs", refs, "--csv"]))


def act_check_quotes(ctx, draft, refs, sources):
    return _out(ctx.run(EXE + ["check", draft, "--refs", refs, "--quotes-only", "--csv"] + _src(sources)))


def act_check_numbers(ctx, draft, refs, sources):
    return _out(ctx.run(EXE + ["numbers", draft, "--refs", refs, "--csv"] + _src(sources)))


def act_unsupported_claims(ctx, draft):
    return _out(ctx.run(EXE + ["claims", draft, "--unsupported", "--csv"]))


def act_claim_summary(ctx, draft):
    return _both(ctx.run(EXE + ["claims", draft]))


def act_compare_drafts(ctx, old, new):
    return _out(ctx.run(EXE + ["compare", old, new, "--csv"]))


def act_revision_impact(ctx, draft, refs, key, old_sources, new_sources):
    return _out(ctx.run(EXE + ["revision", draft, "--refs", refs, "--key", key, "--old", old_sources,
                               "--new", new_sources, "--csv"]))


def act_check_all(ctx, draft, refs, sources):
    return _out(ctx.run(EXE + ["check", draft, "--refs", refs, "--problems-only", "--csv"] + _src(sources)))


def act_review_list(ctx, draft, refs, sources):
    return _out(ctx.run(EXE + ["review", draft, "--refs", refs, "--csv"] + _src(sources)))


def act_annotate(ctx, draft, refs, sources):
    out = os.path.join(ctx.out, "annotated.md")
    r = ctx.run(EXE + ["annotate", draft, "--refs", refs, "-o", out] + _src(sources))
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_hedge_check(ctx, old, new, hedges):
    cfg = os.path.join(ctx.out, "quotecheck.yaml")
    with open(cfg, "w", encoding="utf-8") as f:
        f.write("hedges:\n" + "".join(f"  - \"{h}\"\n" for h in hedges))
    return _out(ctx.run(EXE + ["compare", old, new, "--hedges-only", "--config", cfg, "--csv"]))


def act_run_check(ctx, draft, refs, sources=None, options=None):
    return _both(ctx.run(EXE + ["check", draft, "--refs", refs] + _src(sources) + list(options or [])))


def act_run_tests(ctx):
    return _both(ctx.run(["python3", "-m", "pytest", "-q"]))
