# Reference CLI adapter for metervee, hand-written 2026-12-12 against the idea file's "Test surface"
# (`metervee load|day|reads|energy|validate|estimate|dispute|late|revalidate`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Each action uses a fresh store in ctx.out.
import os

BUILD = "go build -mod=vendor -o bin/metervee ./cmd/metervee"
BIN = "bin/metervee"


def _cli(ctx, args, **kw):
    return ctx.run([BIN, "--db", os.path.join(ctx.out, "vee.db")] + args, **kw)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _load(ctx, files):
    _cli(ctx, ["sites", "import", "master/sites.csv"])
    return _cli(ctx, ["load"] + list(files), timeout=1800)


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_ingest(ctx, files):
    return _both(_load(ctx, files))


def act_day(ctx, files, nmi, date):
    _load(ctx, files)
    return _both(_cli(ctx, ["day", nmi, date]))


def act_register_reads(ctx, files, nmi):
    _load(ctx, files)
    return _both(_cli(ctx, ["reads", nmi]))


def act_consumption(ctx, files, nmi):
    _load(ctx, files)
    return _both(_cli(ctx, ["energy", nmi]))


def act_validate(ctx, files, nmi):
    _load(ctx, files)
    return _both(_cli(ctx, ["validate"] + (["--nmi", nmi] if nmi else [])))


def act_estimate(ctx, files, nmi, contract_rules):
    _load(ctx, files)
    _cli(ctx, ["validate"])
    rules = ["--rules", "config/estimation.toml"] if contract_rules else ["--default-rules"]
    return _both(_cli(ctx, ["estimate", "--nmi", nmi] + rules))


def act_dispute_export(ctx, files, nmi, **kw):
    _load(ctx, files)
    _cli(ctx, ["validate"])
    _cli(ctx, ["estimate"])
    path = os.path.join(ctx.out, "dispute.csv")
    r = _cli(ctx, ["dispute", nmi, "--from", kw["from"], "--to", kw["to"], "-o", path])
    r["result"] = ctx.read(path) if os.path.exists(path) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_late_actuals(ctx, files, late):
    _load(ctx, files)
    _cli(ctx, ["validate"])
    _cli(ctx, ["estimate", "--rules", "config/estimation.toml"])
    return _both(_cli(ctx, ["late"] + list(late)))


def act_bulk_revalidate(ctx, folder):
    _cli(ctx, ["sites", "import", "master/sites.csv"])
    _cli(ctx, ["load", "--dir", folder], timeout=1800)
    return _both(_cli(ctx, ["revalidate"], timeout=1800))


def act_run_tests(ctx):
    return _both(ctx.run(["go", "test", "-mod=vendor", "./..."], timeout=900))
