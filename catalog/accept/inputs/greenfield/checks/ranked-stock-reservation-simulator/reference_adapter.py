# Reference CLI adapter for holdreplay (ranked-stock-reservation-simulator), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
# Planned CLI (Node 20, compiled TypeScript in dist/):
#   holdreplay run EVENTS... [--policy FILE|DIR] [--until ISO] [--format text|json|csv]
#   holdreplay order ORDER_ID EVENTS... [--policy ...]      holdreplay compare EVENTS --a P1 --b P2
#   holdreplay spike --seed N --orders N --lag-minutes M -o FILE   holdreplay run FILE --check-invariants
#   holdreplay policy-at DIR ISO                           holdreplay shrink EVENTS --policy P --property stranded-hold -o DIR
import os

BUILD = "npm ci --offline --no-audit --no-fund && npm run build"
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _pol(policy):
    return ["--policy", policy] if policy else []


def act_replay_stock(ctx, events, policy=None, until=None):
    # GUESS: `--format csv` prints exactly sku,available,held,committed,shipped (the product's own CSV export)
    a = EXE + ["run"] + list(events) + _pol(policy) + (["--until", until] if until else []) + ["--format", "csv"]
    return ctx.run(a)


def act_replay_report(ctx, events, policy=None):
    return _both(ctx.run(EXE + ["run"] + list(events) + _pol(policy)))


def act_order_status(ctx, events, order_id, policy=None):
    return _both(ctx.run(EXE + ["order", order_id] + list(events) + _pol(policy)))


def act_compare_policies(ctx, events, policy_a, policy_b):
    return _both(ctx.run(EXE + ["compare", events, "--a", policy_a, "--b", policy_b]))


def act_generate_spike(ctx, seed, orders, lag_minutes, then_replay=False):
    out = os.path.join(ctx.out, "spike.jsonl")
    r = ctx.run(EXE + ["spike", "--seed", str(seed), "--orders", str(orders), "--lag-minutes", str(lag_minutes),
                       "-o", out])
    if r["rc"] != 0:
        return _both(r)
    if then_replay:
        return _both(ctx.run(EXE + ["run", out, "--check-invariants"]))
    r["result"] = ctx.read(out)
    return r


def act_policy_at(ctx, policies, at):
    return _both(ctx.run(EXE + ["policy-at", policies, at]))


def act_shrink_scenario(ctx, events, policy):
    out = os.path.join(ctx.out, "fixture")
    r = ctx.run(EXE + ["shrink", events, "--policy", policy, "--property", "stranded-hold", "-o", out], timeout=600)
    if r["rc"] != 0:
        return _both(r)
    r["result"] = ctx.read(os.path.join(out, "events.jsonl"))
    return r


def act_run_tests(ctx):
    return _both(ctx.run(["npm", "test", "--offline"], timeout=600))
