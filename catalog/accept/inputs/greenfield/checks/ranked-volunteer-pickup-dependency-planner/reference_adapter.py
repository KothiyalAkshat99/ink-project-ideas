# Reference CLI adapter for rescueroute, hand-written 2026-12-11 against the idea file's "Test surface"
# (`rescueroute offers|timeline|check|plan|unserved|status|replan|split|dock|compare|sheets|handoff`). No build exists
# yet: a worked example for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import os
import re
import zipfile

BUILD = "python3 -m pip install -e . --no-deps --no-build-isolation -q"
EXE = ["python3", "-m", "rescueroute"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_read_offers(ctx, workbook):
    return _out(ctx.run(EXE + ["offers", workbook, "--csv"]))


def act_evaluate_whiteboard(ctx, workbook, travel):
    return _out(ctx.run(EXE + ["timeline", workbook, "--travel", travel, "--whiteboard", "--csv"]))


def act_whiteboard_problems(ctx, workbook, travel):
    return _out(ctx.run(EXE + ["check", workbook, "--travel", travel, "--whiteboard", "--csv"]))


def _plan(ctx, workbook, travel, extra=()):
    out = os.path.join(ctx.out, "plan.csv")
    r = ctx.run(EXE + ["plan", workbook, "--travel", travel, "-o", out] + list(extra))
    return r, out


def act_plan_summary(ctx, workbook, travel):
    r, out = _plan(ctx, workbook, travel)
    return _out(ctx.run(EXE + ["summary", out, "--workbook", workbook, "--travel", travel, "--csv"]))


def act_plan_problems(ctx, workbook, travel):
    r, out = _plan(ctx, workbook, travel)
    return _out(ctx.run(EXE + ["check", workbook, "--travel", travel, "--plan", out, "--csv"]))


def act_unserved(ctx, workbook, travel):
    r, out = _plan(ctx, workbook, travel)
    return _out(ctx.run(EXE + ["unserved", out, "--workbook", workbook, "--csv"]))


def act_timeline_with_status(ctx, workbook, travel, approved, status):
    return _out(ctx.run(EXE + ["status", workbook, "--travel", travel, "--plan", approved, "--message", status, "--csv"]))


def act_replan_after_cancel(ctx, workbook, travel, approved, cancel):
    return _out(ctx.run(EXE + ["replan", workbook, "--travel", travel, "--plan", approved, "--message", cancel, "--csv"]))


def act_replan_unplaced(ctx, workbook, travel, approved, cancel):
    return _out(ctx.run(EXE + ["replan", workbook, "--travel", travel, "--plan", approved, "--message", cancel,
                               "--unplaced", "--csv"]))


def act_offers_after_split(ctx, workbook):
    return _out(ctx.run(EXE + ["offers", workbook, "--split", "--csv"]))


def act_dock_timeline(ctx, workbook, travel, dock_rules):
    return _out(ctx.run(EXE + ["timeline", workbook, "--travel", travel, "--whiteboard", "--dock", dock_rules, "--csv"]))


def act_objectives(ctx, workbook, travel):
    return _out(ctx.run(EXE + ["compare", workbook, "--travel", travel, "--csv"]))


def act_driver_sheets_text(ctx, workbook, travel):
    out = os.path.join(ctx.out, "sheets")
    r = ctx.run(EXE + ["sheets", workbook, "--travel", travel, "-o", out])
    texts = []
    for root, _, files in os.walk(out):
        for f in sorted(files):
            if not f.endswith(".xlsx"):
                continue
            with zipfile.ZipFile(os.path.join(root, f)) as z:
                for n in z.namelist():
                    if n.endswith(".xml"):
                        x = z.read(n).decode("utf-8", "replace")
                        texts += [re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<(?:t|v)[^>]*>.*?</(?:t|v)>", x, re.S)]
    r["result"] = "\n".join(texts) + "\n"
    return r


def act_reconciliation(ctx, workbook, approved, status):
    return _out(ctx.run(EXE + ["handoff", workbook, "--plan", approved, "--message", status, "--csv"]))


def act_by_recipient(ctx, workbook, approved, status):
    return _out(ctx.run(EXE + ["handoff", workbook, "--plan", approved, "--message", status, "--by-recipient", "--csv"]))


def act_run_tests(ctx):
    r = ctx.run(["python3", "-m", "pytest", "-q"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
