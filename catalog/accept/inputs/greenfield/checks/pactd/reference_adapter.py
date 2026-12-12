# Reference CLI adapter for pactd, hand-written 2026-12-12 against the idea file's "Test surface"
# (`pactd deadlines|query|validate|history|migrate|ics`, `pactd serve`, `pactd ctl`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. State, outbox and the maildir live under ctx.out.
import os
import shlex

BUILD = "python3 -m venv .venv && .venv/bin/pip install --no-index --find-links wheels -e . && .venv/bin/pytest -q"
PY = ".venv/bin/python"


def smoke(ctx):
    return ctx.run([PY, "-m", "pactd", "--help"])


def _q(x):
    return shlex.quote(str(x))


def _common(contracts, today=None, calendars=None, amendments=None, service_rules=None, owners=None):
    s = f" --contracts {_q(contracts)}"
    if today:
        s += f" --today {_q(today)}"
    if calendars:
        s += f" --calendars {_q(calendars)}"
    if amendments:
        s += f" --amendments {_q(amendments)}"
    if service_rules:
        s += f" --service-rules {_q(service_rules)}"
    if owners:
        s += f" --owners {_q(owners)}"
    return s


def _sh(ctx, script, timeout=600):
    r = ctx.run(["sh", "-c", script], timeout=timeout)
    r["result"] = r["out"]
    return r


def _copy(ctx, contracts):
    """work on a copy so migrations and added files never touch the fixture"""
    d = os.path.join(ctx.out, "contracts")
    return d, f"rm -rf {_q(d)} && cp -r {_q(contracts)} {_q(d)}"


def act_deadlines(ctx, contracts, today, calendars=None, amendments=None, service_rules=None, owners=None, migrate=None):
    d, cp = _copy(ctx, contracts)
    pre = f"{cp} && "
    if migrate:
        pre += f"{PY} -m pactd migrate --contracts {_q(d)} --owners {_q(owners)} >/dev/null && "
    return _sh(ctx, pre + f"{PY} -m pactd deadlines" + _common(d, today, calendars, amendments, service_rules) + " --csv")


def act_query(ctx, contracts, today, q, calendars=None, amendments=None, bulk_amendments=None, via_socket=None, repeat=None):
    d, cp = _copy(ctx, contracts)
    am = amendments
    pre = f"{cp} && "
    if bulk_amendments:
        am = os.path.join(ctx.out, "amendments")
        pre += f"mkdir -p {_q(am)} && tar -xzf {_q(bulk_amendments)} -C {_q(am)} --strip-components=1 && "
    if not via_socket:
        return _sh(ctx, pre + f"{PY} -m pactd query" + _common(d, today, calendars, am) + f" {_q(q)}")
    sock = os.path.join(ctx.out, "pactd.sock")
    n = int(repeat or 1)
    script = (pre + f"{PY} -m pactd serve" + _common(d, today, calendars, am) + f" --state {_q(ctx.out)}/state --socket {_q(sock)} & P=$!; "
              f"for i in $(seq 1 50); do [ -S {_q(sock)} ] && break; sleep 0.2; done; "
              f"for i in $(seq 1 {n}); do {PY} -m pactd ctl --socket {_q(sock)} query {_q(q)} > {_q(ctx.out)}/last.txt; done; kill $P; cat {_q(ctx.out)}/last.txt")
    return _sh(ctx, script)


def act_validate(ctx, contracts):
    r = ctx.run([PY, "-m", "pactd", "validate", "--contracts", contracts])
    r["result"] = r["out"]
    return r


def act_daemon(ctx, contracts, today, lead_days, add_file=None):
    d, cp = _copy(ctx, contracts)
    o = ctx.out
    stub = (f"mkdir -p {_q(o)}/bin {_q(o)}/maildir/new {_q(o)}/maildir/cur {_q(o)}/maildir/tmp {_q(o)}/outbox && "
            f"printf '#!/bin/sh\\ncat > {o}/maildir/new/$(date +%s%N).msg\\n' > {_q(o)}/bin/sendmail && chmod +x {_q(o)}/bin/sendmail")
    serve = (f"PATH={_q(o)}/bin:$PATH {PY} -m pactd serve" + _common(d, today) + f" --lead-days {int(lead_days)} --outbox {_q(o)}/outbox "
             f"--mail-command 'sendmail -t' --state {_q(o)}/state --socket {_q(o)}/pactd.sock")
    script = f"{cp} && {stub} && ({serve} & echo $! > {_q(o)}/pid); sleep 4; "
    if add_file:
        script += f"cp {_q(add_file)} {_q(d)}/ && sleep 4; "
    script += f"kill $(cat {_q(o)}/pid); cat {_q(o)}/outbox/* {_q(o)}/maildir/new/* 2>/dev/null"
    return _sh(ctx, script)


def act_history(ctx, contracts, amendments, id, today):
    r = ctx.run([PY, "-m", "pactd", "history", "--contracts", contracts, "--amendments", amendments, "--today", today, id])
    r["result"] = r["out"]
    return r


def act_migrate_dry_run(ctx, contracts, owners):
    d, cp = _copy(ctx, contracts)
    return _sh(ctx, f"{cp} && {PY} -m pactd migrate --contracts {_q(d)} --owners {_q(owners)} --dry-run 2>&1")


def act_ics(ctx, contracts, owners, calendars, amendments, service_rules, today, owner):
    d, cp = _copy(ctx, contracts)
    ics = os.path.join(ctx.out, "owner.ics")
    script = (f"{cp} && {PY} -m pactd migrate --contracts {_q(d)} --owners {_q(owners)} >/dev/null && "
              f"{PY} -m pactd ics" + _common(d, today, calendars, amendments, service_rules) + f" --owner {_q(owner)} --out {_q(ics)} && "
              f"cat {_q(ics)} && echo VEVENTS $(grep -c BEGIN:VEVENT {_q(ics)})")
    return _sh(ctx, script)


def act_digest(ctx, contracts, owners, calendars, amendments, service_rules, today, owner):
    d, cp = _copy(ctx, contracts)
    out = os.path.join(ctx.out, "digest.txt")
    script = (f"{cp} && {PY} -m pactd migrate --contracts {_q(d)} --owners {_q(owners)} >/dev/null && "
              f"{PY} -m pactd digest" + _common(d, today, calendars, amendments, service_rules) + f" --owner {_q(owner)} --out {_q(out)} && cat {_q(out)}")
    return _sh(ctx, script)
