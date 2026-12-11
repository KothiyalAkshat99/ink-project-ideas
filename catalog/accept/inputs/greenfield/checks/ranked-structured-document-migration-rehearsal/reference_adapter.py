# Reference CLI adapter for migdry, hand-written 2026-12-11 against the idea file's "Test surface"
# (`migdry profile|run|show|losses|rebuild|verify|quarantine|diff|resume|report`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. The product keeps its mapping (mapping/v3.yaml, v4.yaml), the
# approvals file and the run journal where the person set them up; each action writes its run into ctx.out.
import json
import os

BUILD = "npm ci --offline --no-audit --no-fund && npx tsc -p ."
EXE = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _canon(text):
    return json.dumps(json.loads(text), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _run(ctx, export, customers=None, mapping=None, extra=()):
    out = os.path.join(ctx.out, "run")
    a = EXE + ["run", export, "--out", out] + (["--customers", customers] if customers else [])
    a += (["--mapping", f"mapping/{mapping}.yaml"] if mapping else []) + list(extra)
    return ctx.run(a, timeout=900), out


def act_profile_export(ctx, export):
    return _both(ctx.run(EXE + ["profile", export]))


def act_migrate_record(ctx, export, id, customers=None, mapping=None):
    r, out = _run(ctx, export, customers, mapping)
    s = ctx.run(EXE + ["show", out, id])
    r["result"] = _canon(s["out"]) if s["rc"] == 0 and s.get("out", "").strip().startswith("{") else (s.get("out", "") + s.get("err", ""))
    return r


def act_loss_report(ctx, export):
    r, out = _run(ctx, export)
    p = os.path.join(out, "losses.csv")
    r["result"] = ctx.read(p) if os.path.exists(p) else (r.get("err") or "")
    return r


def act_run_migration(ctx, export, customers=None, approvals=None):
    r, _ = _run(ctx, export, customers, extra=(["--approvals", approvals] if approvals else []))
    return _both(r)


def act_rebuild_record(ctx, export, id, customers=None):
    r, out = _run(ctx, export, customers)
    s = ctx.run(EXE + ["rebuild", out, id])
    r["result"] = _canon(s["out"]) if s["rc"] == 0 else (s.get("out", "") + s.get("err", ""))
    return r


def act_round_trip(ctx, export, customers=None):
    r, out = _run(ctx, export, customers)
    return _both(ctx.run(EXE + ["verify", out]))


def act_quarantine_list(ctx, export, customers):
    r, out = _run(ctx, export, customers)
    p = os.path.join(out, "quarantine.ndjson")
    r["result"] = ctx.read(p) if os.path.exists(p) else (r.get("err") or "")
    return r


def act_diff_mappings(ctx, export, customers):
    return _both(ctx.run(EXE + ["diff", export, "--customers", customers, "--from", "mapping/v3.yaml",
                                "--to", "mapping/v4.yaml"], timeout=600))


def act_interrupted_run(ctx, export, customers, interrupt_after_s):
    out = os.path.join(ctx.out, "full")
    ctx.run(EXE + ["run", export, "--customers", customers, "--out", out], sigint_after=interrupt_after_s, timeout=900)
    r = ctx.run(EXE + ["resume", out], timeout=900)
    pol = os.path.join(out, "policies.ndjson")
    ids = "grep -o '\"legacy_id\":\"[^\"]*\"' " + pol
    c = ctx.run(["sh", "-c", f"echo lines $(wc -l < {pol}); echo distinct $({ids} | sort -u | wc -l); "
                             f"echo duplicates $({ids} | sort | uniq -d | wc -l)"])
    r["result"] = c.get("out", "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_full_run(ctx, export, customers):
    r, _ = _run(ctx, export, customers)
    return _both(r)


def act_signoff_report(ctx, export, customers):
    r, out = _run(ctx, export, customers)
    p = os.path.join(ctx.out, "signoff.md")
    ctx.run(EXE + ["report", out, "-o", p])
    r["result"] = ctx.read(p) if os.path.exists(p) else (r.get("err") or "")
    return r


def act_run_with_force(ctx, export):
    r, _ = _run(ctx, export, extra=("--force",))
    return _both(r)
