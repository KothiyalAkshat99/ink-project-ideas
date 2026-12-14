# Reference CLI adapter for bandwidth, hand-written 2026-12-14 against the idea file's "Test surface"
# (`bandwidth ingest|report|lost|bills|export|bs|serve|replay`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The kill hook is the environment variable Pemba asks for in s5
# (BANDWIDTH_KILL_AFTER_DATAGRAMS).
import os, shlex, shutil

BUILD = "go build -mod=vendor -o bin/bandwidth ./cmd/bandwidth"
BIN = "bin/bandwidth"


def _cli(ctx, args, **kw):
    return ctx.run([BIN] + args, **kw)


def _store(ctx):
    d = os.path.join(ctx.out, "store")
    shutil.rmtree(d, ignore_errors=True)
    return d


def _conf(people, sites, bundles=None, bs_table=None):
    a = ["--people", people, "--sites", sites]
    if bundles:
        a += ["--bundles", bundles]
    if bs_table:
        a += ["--bs-table", bs_table]
    return a


def _ingest(ctx, store, captures, people, sites, bundles=None, bs_table=None, extra=(), **kw):
    return _cli(ctx, ["ingest", "--store", store] + _conf(people, sites, bundles, bs_table) + list(extra) + list(captures),
                timeout=kw.pop("timeout", 3600), **kw)


def _peak(*rs):
    last = dict(rs[-1])
    m = [r.get("max_rss_mb") for r in rs if r.get("max_rss_mb") is not None]
    if m:
        last["max_rss_mb"] = max(m)
    bad = [r for r in rs if r.get("rc") not in (0, None)]
    if bad and bad[0] is not rs[-1]:
        return bad[0]
    return last


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_ip_totals(ctx, captures):
    return _cli(ctx, ["ip-totals", "--csv"] + list(captures), timeout=600)


def _daily(ctx, store, people, sites, bundles, bs_table):
    return _cli(ctx, ["report", "daily", "--store", store, "--csv"] + _conf(people, sites, bundles, bs_table))


def act_daily(ctx, captures, people, sites, bundles, bs_table):
    st = _store(ctx)
    r = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    return _peak(r, _daily(ctx, st, people, sites, bundles, bs_table))


def act_daily_workers(ctx, captures, people, sites, bundles, bs_table, workers):
    st = _store(ctx)
    r = _ingest(ctx, st, captures, people, sites, bundles, bs_table, ["--workers", str(workers)])
    return _peak(r, _daily(ctx, st, people, sites, bundles, bs_table))


def act_lost(ctx, captures):
    st = _store(ctx)
    r = _cli(ctx, ["ingest", "--store", st] + list(captures), timeout=600)
    return _peak(r, _cli(ctx, ["lost", "--store", st, "--csv"]))


def act_live_replay(ctx, capture, people, sites):
    st = _store(ctx)
    q = shlex.quote
    serve = f"{BIN} serve --store {q(st)} --listen 127.0.0.1:39055 --people {q(people)} --sites {q(sites)}"
    script = (f"{serve} & P=$!; sleep 2; {BIN} replay --to 127.0.0.1:39055 {q(capture)}; R=$?; sleep 2; "
              f"kill -INT $P; wait $P; S=$?; [ $S -ge 128 ] && [ $S -ne 130 ] && exit $S; exit $R")
    return ctx.run(script, timeout=900)


def act_bs_months(ctx, months, bs_table):
    return _cli(ctx, ["bs", "months", "--bs-table", bs_table, "--csv"] + list(months))


def act_bills(ctx, captures, people, sites, bundles, bs_table, bs_month):
    st = _store(ctx)
    r = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    return _peak(r, _cli(ctx, ["bills", "--store", st, "--month", bs_month, "--csv"] + _conf(people, sites, bundles, bs_table),
                         timeout=1800))


def act_ingest_twice(ctx, captures, people, sites, bundles, bs_table):
    st = _store(ctx)
    a = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    b = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    return _peak(a, b, _daily(ctx, st, people, sites, bundles, bs_table))


def act_ingest_killed(ctx, captures, people, sites, bundles, bs_table, kill_after):
    st = _store(ctx)
    _ingest(ctx, st, captures, people, sites, bundles, bs_table, env={"BANDWIDTH_KILL_AFTER_DATAGRAMS": str(kill_after)})
    b = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    return _peak(b, _daily(ctx, st, people, sites, bundles, bs_table))


def act_export(ctx, captures, people, sites, bundles, bs_table, bs_month):
    st = _store(ctx)
    out = os.path.join(ctx.out, "export.csv")
    r = _ingest(ctx, st, captures, people, sites, bundles, bs_table)
    e = _cli(ctx, ["export", "--store", st, "--month", bs_month, "-o", out] + _conf(people, sites, bundles, bs_table), timeout=1800)
    if os.path.exists(out):
        e["result"] = ctx.read(out)
    return _peak(r, e)


def act_help_text(ctx):
    r = _cli(ctx, ["--help"])
    text = r.get("out", "") + r.get("err", "")
    for sub in ("ingest", "report", "lost", "bills", "export", "bs", "serve", "replay"):
        s = _cli(ctx, [sub, "--help"])
        text += "\n" + s.get("out", "") + s.get("err", "")
    r["result"] = text
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "-mod=vendor", "./..."], timeout=1800)
