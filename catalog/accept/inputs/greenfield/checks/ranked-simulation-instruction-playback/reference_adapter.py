# Reference CLI adapter for hintlog, hand-written 2026-12-11 against the idea file's "Test surface"
# (`hintlog module|attempts|revisions|compare|traces|gaps|hints|cohorts|effect|evidence|year|summary|verify|export`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS. CSV on stdout.
import os
import xml.etree.ElementTree as ET

BUILD = "python3 -m pip install -e . --no-deps --no-build-isolation -q"
EXE = ["python3", "-m", "hintlog"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _raw(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_steps(ctx, module):
    return _out(ctx.run(EXE + ["module", module, "--csv"]))


def act_attempts(ctx, statements, module):
    return _out(ctx.run(EXE + ["attempts", statements, "--module", module, "--csv"]))


def act_revisions(ctx, statements, module):
    return _out(ctx.run(EXE + ["revisions", statements, "--module", module, "--csv"]))


def act_compare_learner(ctx, statements, module, learner):
    return _out(ctx.run(EXE + ["compare", statements, "--module", module, "--learner", learner, "--csv"]))


def act_compare_learner_raw(ctx, statements, module, learner):
    return _raw(ctx.run(EXE + ["compare", statements, "--module", module, "--learner", learner]))


def act_traces(ctx, statements, module):
    return _out(ctx.run(EXE + ["traces", statements, "--module", module, "--csv"]))


def act_gaps(ctx, statements, module):
    return _out(ctx.run(EXE + ["gaps", statements, "--module", module, "--csv"]))


def act_hint_groups(ctx, statements, module, groups):
    return _out(ctx.run(EXE + ["hints", statements, "--module", module, "--groups", groups, "--csv"]))


def act_cohorts(ctx, statements, module):
    return _out(ctx.run(EXE + ["cohorts", statements, "--module", module, "--csv"]))


def act_step_effect(ctx, statements, module, step, variant):
    return _out(ctx.run(EXE + ["effect", statements, "--module", module, "--step", str(step), "--variant", variant,
                               "--csv"]))


def act_evidence(ctx, statements, module, step, variant, revision):
    return _out(ctx.run(EXE + ["evidence", statements, "--module", module, "--step", str(step), "--variant", variant,
                               "--revision", revision, "--csv"]))


def act_year_summary(ctx, folder, module):
    return _out(ctx.run(EXE + ["attempts", folder, "--module", module, "--totals", "--csv"]))


def act_verify_summary(ctx, statements, module):
    out = os.path.join(ctx.out, "summary.json")
    ctx.run(EXE + ["summary", statements, "--module", module, "-o", out])
    return _raw(ctx.run(EXE + ["verify", out, "--statements", statements]))


def act_export_review(ctx, statements, module, groups):
    d = os.path.join(ctx.out, "review")
    r = ctx.run(EXE + ["export", statements, "--module", module, "--groups", groups, "--dir", d])
    svgs, mds, valid = [], [], 0
    for dp, _, fns in os.walk(d) if os.path.isdir(d) else []:
        for fn in fns:
            p = os.path.join(dp, fn)
            if fn.endswith(".svg"):
                svgs.append(p)
                try:
                    ET.fromstring(ctx.read(p))
                    valid += 1
                except ET.ParseError:
                    pass
            elif fn.endswith(".md"):
                mds.append(p)
    r["result"] = f"svg {len(svgs)}\nvalid {valid}\nmarkdown {len(mds)}\n"
    return r


def act_revisions_by_date(ctx, statements, module):
    return _raw(ctx.run(EXE + ["revisions", statements, "--module", module, "--by-date"]))


def act_run_tests(ctx):
    return _raw(ctx.run(["python3", "-m", "pytest", "-q"]))
