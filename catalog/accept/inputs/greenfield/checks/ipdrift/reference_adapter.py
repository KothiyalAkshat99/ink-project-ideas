# Reference CLI adapter for ipdrift, hand-written 2026-12-12 against the idea file's "Test surface"
# (`ipdrift usage|leases|dns|drift|locate|snmp-poll|v6|whois|explain|history|ipam-export`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. The SNMP action starts Eirik's own responder
# (netdata/tools/snmp_replay.py) on 127.0.0.1 with a free port and stops it afterwards.
import os
import socket

BUILD = "cargo build --release --offline"
EXE = "./target/release/ipdrift"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def act_usage_report(ctx, netdata, export=None):
    a = [EXE, "usage", "--data", netdata] + (["--export", export] if export else [])
    return _both(ctx.run(a))


def act_active_leases(ctx, netdata, site, export=None):
    a = [EXE, "leases", "--data", netdata, "--site", site] + (["--export", export] if export else [])
    return _both(ctx.run(a))


def act_dns_records(ctx, dns):
    return _both(ctx.run([EXE, "dns", "list", dns], timeout=60))


def act_drift_report(ctx, netdata, **kw):
    cls = kw.get("class")
    a = [EXE, "drift", "--data", netdata] + (["--class", cls] if cls else [])
    return _both(ctx.run(a))


def act_locate(ctx, netdata, address):
    return _both(ctx.run([EXE, "locate", "--data", netdata, address]))


def act_snmp_mac_table(ctx, walk, responder, community):
    port = _free_port()
    sh = ("python3 %s %s --port %d --community ykf-ro-2019 & R=$!; sleep 0.5; "
          "%s snmp-poll --host 127.0.0.1 --port %d --community %s --timeout 5 --retries 1; rc=$?; "
          "kill $R; exit $rc" % (responder, walk, port, EXE, port, community))
    return _both(ctx.run(["sh", "-c", sh], timeout=90))


def act_ipv6_summary(ctx, netdata, subnet):
    return _both(ctx.run([EXE, "v6", "summary", "--data", netdata, subnet]))


def act_device_of(ctx, netdata, address):
    return _both(ctx.run([EXE, "whois", "--data", netdata, address]))


def act_explain(ctx, netdata, address):
    return _both(ctx.run([EXE, "explain", "--data", netdata, address]))


def act_history_import(ctx, history, address, twice=False):
    db = os.path.join(ctx.out, "history.db")
    for _ in range(2 if twice else 1):
        r = ctx.run([EXE, "history", "import", "--db", db, history], timeout=300)
        if r["rc"] != 0:
            return _both(r)
    return _both(ctx.run([EXE, "history", "show", "--db", db, address]))


def act_history_changes(ctx, history, since):
    db = os.path.join(ctx.out, "history.db")
    r = ctx.run([EXE, "history", "import", "--db", db, history], timeout=300)
    if r["rc"] != 0:
        return _both(r)
    return _both(ctx.run([EXE, "history", "changes", "--db", db, "--since", since]))


def act_ipam_export(ctx, netdata, dry_run=False):
    db = os.path.join(ctx.out, "history.db")
    ctx.run([EXE, "history", "import", "--db", db, os.path.join(netdata, "history")], timeout=300)
    out = os.path.join(ctx.out, "phpipam_import.csv")
    a = [EXE, "ipam-export", "--data", netdata, "--db", db, "-o", out] + (["--dry-run"] if dry_run else [])
    r = _both(ctx.run(a))
    if not dry_run and r["rc"] == 0 and os.path.exists(out):
        r["result"] = ctx.read(out)
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], timeout=900)
