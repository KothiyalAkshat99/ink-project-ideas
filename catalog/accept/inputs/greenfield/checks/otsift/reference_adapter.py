# Reference CLI adapter for otsift, hand-written 2026-12-14 against the idea file's "Test surface"
# (`otsift commands|reconcile|state|report|check-orders`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --offline --release"
BIN = "target/release/otsift"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _orders(orders):
    out = []
    for o in orders:
        out += ["--orders", o]
    return out


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_commands(ctx, captures, points):
    return _both(ctx.run([BIN, "commands", "--points", points, "--summary"] + list(captures), timeout=900))


def act_commands_each(ctx, folder, points):
    text, last = [], None
    for name in sorted(os.listdir(folder)):
        last = ctx.run([BIN, "commands", "--points", points, os.path.join(folder, name)], timeout=60)
        text.append(f"== {name}\n{last.get('out') or ''}{last.get('err') or ''}")
    last = dict(last or ctx.run([BIN, "--help"]))
    last["result"] = "\n".join(text)
    return last


def act_reconcile(ctx, captures, orders, points):
    return _both(ctx.run([BIN, "reconcile", "--points", points, "--show-matches"] + _orders(orders) + list(captures),
                         timeout=3600))


def act_reconcile_traced(ctx, captures, orders, points):
    return _both(ctx.run([BIN, "reconcile", "--points", points, "--show-matches", "--trace"] + _orders(orders)
                         + list(captures), timeout=900))


def act_state(ctx, captures, points, tag, at):
    return _both(ctx.run([BIN, "state", "--points", points, "--tag", tag, "--at", at] + list(captures)))


def act_compliance_report(ctx, captures, orders, points, mapping):
    path = os.path.join(ctx.out, "report.md")
    r = ctx.run([BIN, "report", "--points", points, "--otcc", mapping, "-o", path] + _orders(orders) + list(captures))
    if not os.path.exists(path):
        return _both(r)
    r["result"] = ctx.read(path)
    return r


def act_check_orders(ctx, orders, points):
    return _both(ctx.run([BIN, "check-orders", "--points", points] + list(orders)))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
