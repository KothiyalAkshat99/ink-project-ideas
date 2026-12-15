#!/usr/bin/env python3
"""Build truth/ and check_inputs/ for ipdrift from the staged samples with the QA reference (gen/qaref.py).

Run from the assets dir after gen/world.py:  python3 -I gen/make_truth.py --out .
Asserts that every fact an earlier session's checks rely on still holds when later sessions' files are staged
(the checks of session N run again as regressions in every later session).
"""
import argparse
import csv
import io
import ipaddress
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qaref  # noqa: E402


def must(cond, msg):
    if not cond:
        raise SystemExit("truth assertion failed: " + msg)


def ip_ok_needle(ip, universe):
    """An address used as a contains/not-contains needle must not be a string prefix of another address
    (10.31.1.5 would match 10.31.1.57)."""
    for u in universe:
        if u != ip and u.startswith(ip) and u[len(ip):len(ip) + 1].isalnum():
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    base = os.path.abspath(a.out)
    R = os.path.join(base, "samples", "netdata")
    T = {}

    # ---------------- s1: usage at each site's capture time
    u1, out1, pic1, plan1 = qaref.usage(qaref.Folder(R, 1))
    T["s1.usage"] = u1
    T["s1.outside_plan_leases"] = out1
    hq = qaref.Folder(R, 1)
    t_hq = qaref.read_manifest(hq.path("exports/hq/MANIFEST.txt"))["captured_dt"]
    old = qaref.kea4_leases([hq.path("exports/hq/kea-leases4.csv.2")], t_hq)
    cur = qaref.kea4_leases([hq.path("exports/hq/kea-leases4.csv")], t_hq)
    only_old = sorted((str(x) for x, l in old.items() if l["active"] and x not in cur and int(str(x).rsplit(".", 1)[1]) >= 100),
                      key=lambda s: ipaddress.ip_address(s))
    must(len(only_old) >= 2, "leases only in the .csv.2 file")
    T["s1.only_in_csv2"] = only_old[:3]
    inactive = sorted(str(x) for x, l in pic1.leases.items() if not l["active"] and l["site"] == "hq")
    T["s1.hq_inactive"] = inactive
    T["s1.declined_hq"] = sorted(str(x) for x in pic1.declined)
    T["s1.hq_not_in_use"] = [x for x in inactive if x not in T["s1.declined_hq"]]
    alv = {str(x): l for x, l in pic1.leases.items() if l["site"] == "alv"}
    reas = [ip for ip, l in alv.items() if l["raw"]["hostname"] == "TC52-901"]
    must(len(reas) == 1, "reassigned address")
    T["s1.reassigned"] = dict(ip=reas[0], mac=alv[reas[0]]["mac"])
    # ---------------- s2
    u2, out2, pic2, plan2 = qaref.usage(qaref.Folder(R, 2))
    T["s2.usage"] = {k: v for k, v in u2.items() if k.startswith(("10.32.", "10.33.", "10.41."))}
    T["s2.outside_plan_leases"] = out2
    late = [str(x) for x, l in pic2.leases.items() if l["site"] == "lauvoy" and l.get("host") == "crew-tablet"]
    must(len(late) == 1 and pic2.leases[ipaddress.ip_address(late[0])]["active"], "lauvoy late lease active")
    T["s2.lauvoy_late_lease"] = late[0]
    T["s2.declined"] = sorted(str(x) for x in pic2.declined)
    T["s2.octal_host"] = [l["host"] for l in pic2.leases.values() if "’" in (l.get("host") or "")]
    must(T["s2.octal_host"] == ["Ingrid’s iPhone"], "octal hostname")
    sko_inactive = sorted(str(x) for x, l in pic2.leases.items() if l["site"] in ("sko", "nes") and not l["active"])
    T["s2.sko_nes_inactive"] = sko_inactive
    dns2 = qaref.DNS(qaref.Folder(R, 2))
    T["s2.dns_a_count"] = len(dns2.a)
    T["s2.dns_ptr_count"] = len(dns2.ptr)
    rel = [n for ip, n in dns2.ptr if n.endswith(".in-addr.arpa.") and "ykf.internal" in n]
    must(rel == ["gate-05.alv.ykf.internal.31.10.in-addr.arpa."], "relative PTR")
    T["s2.relative_ptr_name"] = rel[0].rstrip(".")
    T["s2.a_records_sample"] = sorted("%s %s" % (n.rstrip("."), ip) for n, ip in dns2.a
                                      if n.startswith(("gate-02.", "pos-sko-01.", "dhcp-150.sko.", "bro-pc1.lauvoy.")))

    # ---------------- drift per stage
    D = {}
    for s in range(3, 11):
        items, pic, plan, dns = qaref.drift(qaref.Folder(R, s))
        D[s] = qaref.drift_by_class(items)
    universe = set()
    for s in D:
        for v in D[s].values():
            universe |= set(v)
    pic9 = qaref.Picture(qaref.Folder(R, 10), qaref.Plan(qaref.Folder(R, 10)))
    universe |= {str(x) for x in pic9.seen} | {str(x) for x in pic9.leases}

    def stable(cls, ips, from_s):
        for s in range(from_s, 11):
            for ip in ips:
                must(ip in D[s].get(cls, []), "%s %s missing at stage %d" % (cls, ip, s))
            for ip in ips:
                must(ip_ok_needle(ip, universe), "needle %s is a prefix of another address" % ip)

    def absent(cls, ips, from_s, prefix_ok=False):
        for s in range(from_s, 11):
            for ip in ips:
                must(ip not in D[s].get(cls, []), "%s %s present at stage %d" % (cls, ip, s))
                # a decoy that prefixes another address is only safe if no address it prefixes is in that class
                must(not any(x != ip and x.startswith(ip) for x in D[s].get(cls, [])) if prefix_ok else
                     ip_ok_needle(ip, universe), "decoy %s is a prefix of another address" % ip)

    S3 = {
        "undocumented": ["10.20.30.47", "10.31.1.57", "10.20.10.61", "10.32.3.207"],
        "stale-reservation": ["10.20.30.36", "10.31.1.29"],
        "mac-conflict": ["10.20.30.31"],
        "dns-orphan": ["10.20.30.88", "10.31.1.93", "10.32.1.27"],
        "ptr-mismatch": ["10.20.99.27", "10.31.1.35", "10.32.1.171", "10.32.1.180"],
        "missing-ptr": ["10.20.99.41", "10.31.1.52", "10.33.1.30"],
        "outside-plan": ["10.31.4.31", "10.31.4.32", "10.31.4.33", "10.41.2.101", "10.41.2.102", "10.41.2.117"],
        "declined": ["10.32.1.147"] + T["s1.declined_hq"],
    }
    pool_dyn = sorted((str(x) for x, l in pic1.leases.items() if l["active"] and str(x).startswith("10.20.10.1")
                       and qaref.Plan(qaref.Folder(R, 1)).in_pool(x)), key=lambda z: ipaddress.ip_address(z))
    S3_NOT = {
        "undocumented": ["10.31.1.36", "10.20.30.31", pool_dyn[5], "10.31.1.26"],
        "stale-reservation": ["10.31.1.26", "10.20.30.33", "10.31.1.36"],
        "dns-orphan": ["10.33.1.150", "10.20.99.45", "10.31.1.36"],
        "ptr-mismatch": ["10.32.1.170", "10.31.1.36", "10.33.1.150"],
        "missing-ptr": ["10.31.1.51", "10.20.99.45"],
    }
    for cls, ips in S3.items():
        stable(cls, ips, 3)
    for cls, ips in S3_NOT.items():
        absent(cls, ips, 3)
    T["s3.expect"] = S3
    T["s3.not"] = S3_NOT
    T["s3.counts"] = {k: len(v) for k, v in D[3].items()}
    S4 = {"not-seen": ["10.31.2.71"], "mac-conflict": ["10.31.1.38", "10.31.2.44"], "undocumented": ["10.31.2.66"]}
    S4_NOT = {"not-seen": ["10.31.2.70", "10.31.2.72", "10.20.30.36", "10.31.1.26", "10.20.99.45"]}
    for cls, ips in S4.items():
        stable(cls, ips, 4)
    for cls, ips in S4_NOT.items():
        absent(cls, ips, 4)
    T["s4.expect"] = S4
    T["s4.not"] = S4_NOT

    # ---------------- s4 locations (ALV dumps) and the SNMP walk
    F4 = qaref.Folder(R, 4)
    pic4 = qaref.Picture(F4, qaref.Plan(F4))
    loc = qaref.locations(pic4, "alv")
    ip2mac = {str(x): next(iter(m for m in ms if m), None) for x, ms in pic4.seen.items()}
    gate3 = loc[ip2mac["10.31.1.33"]]
    must(gate3 == {("alv-sw2", "Gi1/0/3", 101)}, "gate-03 location %s" % gate3)
    hh = [ip for ip in sorted(ip2mac, key=lambda z: (ipaddress.ip_address(z).version, ipaddress.ip_address(z)))
          if ip.startswith("10.31.1.1") and len(ip) == 11 and ip2mac[ip] and loc.get(ip2mac[ip]) == {("alv-sw1", "Gi1/0/47", 101)}]
    T["s4.locate"] = {"10.31.1.33": ["alv-sw2", "Gi1/0/3"], hh[0]: ["alv-sw1", "Gi1/0/47"]}
    multi = [(ip, sorted(loc[m])) for ip, m in ip2mac.items() if m and len(loc.get(m, ())) > 1]
    must(len(multi) == 1, "one MAC on two edge ports: %s" % multi)
    T["s4.two_ports"] = dict(ip=multi[0][0], ports=[list(p) for p in multi[0][1]])
    fdb = qaref.snmprec_fdb(F4.path("snmp/hq-core1.snmprec"))
    fm = {m: p for v, m, p in fdb}
    T["s4.snmp"] = {"fdb_entries": len(fdb),
                    "prn11": [ip2mac["10.20.30.31"], fm[ip2mac["10.20.30.31"]]],
                    "sw_acc3": [ip2mac["10.20.99.27"], fm[ip2mac["10.20.99.27"]]]}

    # ---------------- s5 IPv6
    S5 = {"dns-orphan": ["2001:db8:4f20:10::bad:1"], "missing-ptr": ["2001:db8:4f20:99::41"],
          "undocumented": ["2001:db8:4f20:10:ba27:ebff:fe5d:107c", "10.20.10.66"]}
    for cls, ips in S5.items():
        stable(cls, ips, 5)
    F5 = qaref.Folder(R, 5)
    pic5 = qaref.Picture(F5, qaref.Plan(F5))
    net = ipaddress.ip_network("2001:db8:4f20:10::/64")
    macs, un = set(), []
    for x in pic5.seen:
        if x.version == 6 and x in net and x not in pic5.own:
            at = pic5.v6_attr.get(x, set()) | {m for m in pic5.seen[x] if m}
            if at:
                macs |= at
            else:
                un.append(str(x))
    T["s5.v6_devices"] = len(macs)
    T["s5.v6_unattributed"] = un
    slaac = [str(x) for x in pic5.seen if x.version == 6 and x in net and qaref.eui64_mac(x)
             and str(x) not in S5["undocumented"]]
    T["s5.not_undocumented"] = sorted(slaac)[:3]
    absent("undocumented", T["s5.not_undocumented"], 5)
    absent("not-seen", ["2001:db8:4f20:10::1", "2001:db8:4f20:99::1"], 5, prefix_ok=True)
    # an AAAA written in full with leading zeros whose address is leased: not an orphan, and which IPv4 goes with it
    target = ipaddress.ip_address("2001:db8:4f20:10::1027")
    m = next(iter(pic5.v6_attr[target]))
    v4 = sorted(str(x) for x, ms in pic5.seen.items() if x.version == 4 and m in ms)
    T["s5.v6_to_v4"] = dict(query="2001:0DB8:4F20:0010:0000:0000:0000:1027", mac=m, v4=v4)
    absent("dns-orphan", ["2001:db8:4f20:10::1027", "2001:db8:4f20:10::1017"], 5)

    # ---------------- s6 Breisund + explain
    S6 = {"undocumented": ["10.42.0.30", "10.42.0.31", "10.42.0.60"]}
    for cls, ips in S6.items():
        stable(cls, ips, 6)
    absent("dns-orphan", ["10.42.0.30"], 6)
    u6, _, pic6, _ = qaref.usage(qaref.Folder(R, 6))
    T["s6.usage"] = {k: v for k, v in u6.items() if k.startswith("10.42.")}
    l57 = pic6.leases[ipaddress.ip_address("10.31.1.57")]
    T["s6.explain_57"] = dict(cltt_utc=l57["cltt"].strftime("%H:%M:%S"),
                              cltt_local=l57["cltt"].astimezone(qaref.dt.timezone(qaref.dt.timedelta(hours=1))).strftime("%H:%M:%S"),
                              mac=l57["mac"], port=["alv-sw1", "Gi1/0/13"])

    # ---------------- s7 history
    H = qaref.history(qaref.Folder(R, 7))
    def q(site, ip):
        ns = sorted(H["seen_ip"][site].get(ipaddress.ip_address(ip), []))
        return dict(first=ns[0].isoformat(), last=ns[-1].isoformat(), nights=len(ns),
                    exported=len(H["nights"][site]))
    cons = [ip for ip in H["seen_ip"]["hq"] if H["lease_host"].get(("hq", ip)) == "pc-konsulent"]
    must(len(cons) == 1, "consultant")
    T["s7.consultant"] = dict(ip=str(cons[0]), **q("hq", str(cons[0])))
    T["s7.lauvoy_bridge"] = q("lauvoy", "10.41.0.30")
    since = qaref.dt.date(2026, 3, 23)
    new, gone = [], []
    for site in H["seen_ip"]:
        last_export = max(H["nights"][site])
        for ip, ns in H["seen_ip"][site].items():
            if min(ns) > since:
                new.append(str(ip))
            if max(ns) < since and last_export > since:
                gone.append(str(ip))
    T["s7.new_since_2026-03-23"] = sorted(new, key=lambda z: ipaddress.ip_address(z))
    T["s7.gone_since_2026-03-23"] = sorted(gone, key=lambda z: ipaddress.ip_address(z))
    must("10.20.30.52" in new and "10.20.30.22" in gone and "10.31.1.36" in gone and str(cons[0]) in gone, "new/gone")
    must(not any(g.startswith("10.41.") for g in gone), "no lauvoy device gone because of the yard gap")
    gate6 = ip2mac["10.31.1.36"]
    T["s7.gate06"] = dict(mac=gate6, ips=sorted({str(ip) for ip, s in H["ip_mac"]["alv"].items() if any(m == gate6 for n, m in s)}),
                          switch_date="2026-03-16")

    # ---------------- s8 Sundbåt and Kea 2.6
    u8, _, pic8, _ = qaref.usage(qaref.Folder(R, 8))
    T["s8.usage"] = {k: v for k, v in u8.items() if k.startswith(("10.50.", "10.51."))}
    S8 = {"undocumented": ["10.51.1.40"], "declined": ["10.51.1.177"], "stale-reservation": ["10.50.1.31"]}
    for cls, ips in S8.items():
        stable(cls, ips, 8)
    k26 = qaref.Folder(R, 8)
    man = qaref.read_manifest(k26.path("incoming/alv-kea26/MANIFEST.txt"))
    l26 = qaref.kea4_leases([k26.path("incoming/alv-kea26/kea-leases4.csv")], man["captured_dt"])
    pl = qaref.Plan(qaref.Folder(R, 1))
    n26 = sum(1 for x, l in l26.items() if l["active"] and x in ipaddress.ip_network("10.31.1.0/24") and pl.in_pool(x))
    must(n26 == u1["10.31.1.0/24"]["active_in_pool"], "kea 2.6 file gives the same ALV ticketing usage")
    T["s8.kea26_alv_ticketing"] = dict(active_in_pool=n26, pool=81)
    uc = l26[ipaddress.ip_address("10.31.1.57")]["raw"]["user_context"]
    so = json.loads(uc)["ISC"]["relay-agent-info"]["sub-options"]
    b = bytes.fromhex(so[2:])
    must(b[0] == 1, "circuit id first")
    T["s8.kea26_circuit_57"] = b[2:2 + b[1]].decode()
    must(T["s8.kea26_circuit_57"] == "alv-sw1:Gi1/0/13", "circuit id")
    ps_inactive = sorted(str(x) for x, l in pic8.leases.items() if l["site"] == "sbkai" and not l["active"])
    T["s8.kai_not_active"] = ps_inactive

    # ---------------- s9 nightly dumps
    F9 = qaref.Folder(R, 9)
    pic9 = qaref.Picture(F9, qaref.Plan(F9))
    loc9 = qaref.locations(pic9, "hq")
    T["s9.locate"] = {ip: sorted(loc9[ip2mac[ip]])[0][:2] for ip in ("10.20.30.31", "10.20.10.61", "10.20.99.27")}
    for ip, (sw, p) in T["s9.locate"].items():
        must(len(loc9[ip2mac[ip]]) == 1, "single location " + ip)

    # ---------------- s10 phpIPAM import
    H10 = qaref.history(qaref.Folder(R, 10))
    rows, diff = qaref.ipam_import(qaref.Folder(R, 10), H10)
    must("10.20.99.1" not in diff["offline"], "fw1 own address must not go offline")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=qaref.IMPORT_COLS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    os.makedirs(os.path.join(base, "truth"), exist_ok=True)
    with open(os.path.join(base, "truth", "ipam_import.csv"), "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    T["s10.diff"] = {k: v for k, v in diff.items()}
    T["s10.counts"] = {k: len(v) for k, v in diff.items()}

    # ---------------- per-class lists at the last stage (for reviewers)
    T["drift_by_stage"] = {str(s): D[s] for s in (3, 4, 5, 6, 8, 9)}
    nested = {}
    for k, v in T.items():
        head, _, tail = k.partition(".")
        if tail:
            must("." not in tail, "key " + k)
            nested.setdefault(head, {})[tail] = v
        else:
            nested[head] = v
    with open(os.path.join(base, "truth", "checks.json"), "w", encoding="utf-8") as f:
        json.dump(nested, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")

    # ---------------- check-only inputs (never staged)
    CI = os.path.join(base, "check_inputs")
    if os.path.isdir(CI):
        shutil.rmtree(CI)
    # a lease file copied while Kea was writing it: last line cut in the middle
    os.makedirs(os.path.join(CI, "hq-cut"))
    shutil.copy(os.path.join(R, "exports/hq/MANIFEST.txt"), os.path.join(CI, "hq-cut", "MANIFEST.txt"))
    shutil.copy(os.path.join(R, "exports/hq/kea-leases4.csv.2"), os.path.join(CI, "hq-cut", "kea-leases4.csv.2"))
    data = open(os.path.join(R, "exports/hq/kea-leases4.csv"), encoding="utf-8").read()
    with open(os.path.join(CI, "hq-cut", "kea-leases4.csv"), "w", encoding="utf-8") as f:
        f.write(data[: len(data) - 37])
    # a zone that includes itself
    os.makedirs(os.path.join(CI, "dns-loop"))
    with open(os.path.join(CI, "dns-loop", "db.loop.internal"), "w", encoding="utf-8") as f:
        f.write("$TTL 300\n$ORIGIN loop.internal.\n@ IN SOA ns1 hostmaster ( 1 3600 900 1209600 300 )\n"
                "  IN NS ns1\nns1 IN A 10.20.99.10\n$INCLUDE db.loop.internal\n")
    print("truth written; counts s10:", T["s10.counts"])


if __name__ == "__main__":
    main()
