# Reference CLI adapter for cfrwatch, hand-written 2026-12-12 against the idea file's "Test surface"
# (`cfrwatch --home DIR load|show|changes|align|obl|review|tags|report|proc ...`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Each action uses a fresh store under ctx.out.
import os
import shlex

BUILD = "go build -o cfrwatch ./cmd/cfrwatch && go test ./..."
BIN = "./cfrwatch"


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def _q(x):
    return shlex.quote(str(x))


def _base(ctx, files, registers=None, procedures=None):
    home = os.path.join(ctx.out, "home")
    c = f"{BIN} --home {_q(home)}"
    s = f"{c} load " + " ".join(_q(f) for f in files)
    if procedures:
        s += f" && {c} proc import {_q(procedures)}"
    for r in registers or []:
        s += f" && {c} obl import {_q(r)}"
    return c, s


def _run(ctx, script, timeout=600):
    r = ctx.run(["sh", "-c", script], timeout=timeout)
    r["result"] = r["out"]
    return r


def act_show(ctx, files, citation, date):
    c, s = _base(ctx, files)
    return _run(ctx, f"{s} >/dev/null && {c} show {_q(citation)} --date {_q(date)}")


def act_register(ctx, files, registers, procedures, owner=None, procedure=None, crosswalk=None, trail=None):
    c, s = _base(ctx, files, registers, procedures)
    if crosswalk:
        s += f" && {c} proc crosswalk {_q(crosswalk)}"
    if trail:
        tail = f"{c} obl trail"
    else:
        tail = f"{c} obl list" + (f" --owner {_q(owner)}" if owner else "") + (f" --procedure {_q(procedure)}" if procedure else "")
    return _run(ctx, f"{s} >/dev/null; {tail}")


def act_review(ctx, files, registers, procedures, **kw):
    c, s = _base(ctx, files, registers, procedures)
    return _run(ctx, f"{s} >/dev/null && {c} review sync --from {_q(kw['from'])} --to {_q(kw['to'])} >/dev/null && {c} review list --csv")


def act_align(ctx, files, part, **kw):
    c, s = _base(ctx, files)
    return _run(ctx, f"{s} >/dev/null && {c} align --part {_q(part)} --from {_q(kw['from'])} --to {_q(kw['to'])}")


def act_carry(ctx, files, registers, procedures, **kw):
    c, s = _base(ctx, files, registers, procedures)
    return _run(ctx, f"{s} >/dev/null && {c} tags carry --from {_q(kw['from'])} --to {_q(kw['to'])} && {c} tags review-list")


def act_impact(ctx, files, registers, procedures, quarter, as_of):
    c, s = _base(ctx, files, registers, procedures)
    return _run(ctx, f"{s} >/dev/null && {c} review sync --from 2000-01-01 --to {_q(as_of)} >/dev/null && "
                     f"{c} report impact --quarter {_q(quarter)} --as-of {_q(as_of)}")


def act_changes(ctx, files, part, **kw):
    c, s = _base(ctx, files)
    return _run(ctx, f"{s} >/dev/null && {c} changes --part {_q(part)} --from {_q(kw['from'])} --to {_q(kw['to'])}", timeout=900)


def act_store_size(ctx, files):
    c, s = _base(ctx, files)
    return _run(ctx, f"{s} >/dev/null && cd {_q(os.path.join(ctx.out, 'home'))} && du -sk .", timeout=900)
