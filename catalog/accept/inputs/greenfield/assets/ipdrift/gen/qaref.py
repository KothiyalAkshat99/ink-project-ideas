#!/usr/bin/env python3
"""QA-side reference for ipdrift (stdlib only: csv, ipaddress, datetime).

It reads Eirik's netdata/ folder exactly as staged for a given session (files are filtered by the session that
introduces them, see STAGE) and computes what the hidden checks compare against: per-subnet usage, drift classes,
MAC locations, IPv6 attribution, history (first/last seen) and the phpIPAM import rows with the dry-run diff.
It never looks at the generator's world model: truth comes from parsing the files.
"""
import csv
import datetime as dt
import io
import ipaddress
import os
import re
from collections import defaultdict

UTC = dt.timezone.utc

# session that first stages each path (prefix match on the path relative to samples/netdata/)
STAGE = [
    ("ipam/phpipam_subnets.csv", 1), ("ipam/phpipam_addresses.csv", 1), ("ipam/EXPORT_NOTES.txt", 1),
    ("exports/hq/MANIFEST.txt", 1), ("exports/hq/kea-leases4.csv", 1), ("exports/alv/MANIFEST.txt", 1),
    ("exports/alv/kea-leases4.csv", 1),
    ("exports/sko/", 2), ("exports/nes/", 2), ("exports/lauvoy/", 2), ("dns/db.ykf.internal", 2),
    ("dns/terminals.inc", 2), ("dns/vessels.inc", 2), ("dns/db.10.", 2), ("notes/dns-copies.md", 2),
    ("notes/drift-classes.md", 3),
    ("exports/hq/ip-neigh.txt", 4), ("exports/alv/ip-neigh.txt", 4), ("exports/alv/alv-sw", 4), ("snmp/", 4),
    ("tools/", 4), ("notes/switch-ports.md", 4),
    ("exports/hq-v6/", 5), ("dns/db.ipv6.ykf.internal", 5), ("dns/db.2001-db8-4f20.ip6.arpa", 5),
    ("ipam/phpipam_subnets_v6.csv", 5), ("ipam/phpipam_addresses_v6.csv", 5), ("notes/ipv6-pilot.md", 5),
    ("exports/breisund/", 6), ("notes/sources.md", 6),
    ("history/", 7), ("notes/history.md", 7),
    ("exports/sundbat-", 8), ("ipam/sundbat/", 8), ("incoming/", 8), ("notes/sundbat.md", 8),
    ("switches/", 9), ("notes/security-review-2026-04.md", 9),
    ("ipam/phpipam_import_template.csv", 10), ("notes/ipam-update-rules.md", 10),
]


def stage_of(rel):
    best = None
    for p, s in STAGE:
        if rel == p or rel.startswith(p):
            if best is None or len(p) > best[0]:
                best = (len(p), s)
    if best is None:
        raise KeyError("no stage for " + rel)
    return best[1]


class Folder:
    def __init__(self, root, session):
        self.root = root
        self.session = session

    def has(self, rel):
        return os.path.exists(os.path.join(self.root, rel)) and stage_of(rel) <= self.session

    def path(self, rel):
        return os.path.join(self.root, rel)

    def files(self, sub=""):
        out = []
        base = os.path.join(self.root, sub)
        for dp, dn, fn in os.walk(base):
            dn.sort()
            for f in sorted(fn):
                rel = os.path.relpath(os.path.join(dp, f), self.root).replace(os.sep, "/")
                if stage_of(rel) <= self.session:
                    out.append(rel)
        return out


# ------------------------------------------------------------------ normalisation
def norm_mac(s):
    if not s:
        return None
    h = re.sub(r"[^0-9a-fA-F]", "", s).lower()
    if len(h) != 12:
        return None
    return ":".join(h[i:i + 2] for i in range(0, 12, 2))


def parse_ip(s):
    """Canonical address object; '::ffff:a.b.c.d' -> IPv4; zone id kept separately; None for junk."""
    s = s.strip()
    zone = None
    if "%" in s:
        s, zone = s.split("%", 1)
    try:
        a = ipaddress.ip_address(s)
    except ValueError:
        return None, None
    if a.version == 6 and a.ipv4_mapped:
        a = a.ipv4_mapped
    return a, zone


def eui64_mac(a):
    b = a.packed[8:]
    if b[3:5] != b"\xff\xfe":
        return None
    m = bytes([b[0] ^ 2]) + b[1:3] + b[5:]
    return ":".join("%02x" % x for x in m)


# ------------------------------------------------------------------ plan (phpIPAM exports)
def read_csv_text(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_range(net, text):
    out = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        lo, hi = [x.strip() for x in part.split("-")]
        if net.version == 4 and "." not in lo:
            base = str(net.network_address).rsplit(".", 1)[0]
            lo, hi = base + "." + lo, base + "." + hi
        out.append((ipaddress.ip_address(lo), ipaddress.ip_address(hi)))
    return out


class Plan:
    def __init__(self, F):
        self.subnets = []          # dicts: net, desc, vlan, section, location, ranges
        self.addr = {}             # ip -> row dict (+ 'ip', 'mac', 'subnet')
        self.rows = []             # in file order (all rows incl. link-local), for the s10 export
        subs, addrs = [], []
        for rel in F.files("ipam"):
            name = os.path.basename(rel)
            if name.startswith("phpipam_subnets"):
                subs.append(rel)
            elif name.startswith("phpipam_addresses"):
                addrs.append(rel)
        for rel in subs:
            for r in read_csv_text(F.path(rel)):
                mask = r["Mask"].strip()
                net = ipaddress.ip_network("%s/%s" % (r["Subnet"].strip(), mask), strict=True)
                self.subnets.append(dict(net=net, desc=r["Description"], vlan=r["VLAN"], section=r["Section"],
                                         location=r["Location"], ranges=parse_range(net, r["DHCP range"])))
        for rel in addrs:
            for r in read_csv_text(F.path(rel)):
                a, zone = parse_ip(r["IP address"])
                r = dict(r)
                r["ip"] = a
                r["zone"] = zone
                r["mac"] = norm_mac(r["MAC address"])
                r["subnet"] = self.subnet_of(a)
                self.rows.append(r)
                if a is not None and not (a.version == 6 and a.is_link_local):
                    self.addr[a] = r

    def subnet_of(self, a):
        best = None
        for s in self.subnets:
            if a is not None and a.version == s["net"].version and a in s["net"]:
                if best is None or s["net"].prefixlen > best["net"].prefixlen:
                    best = s
        return best

    def in_pool(self, a):
        s = self.subnet_of(a)
        return bool(s) and any(lo <= a <= hi for lo, hi in s["ranges"])

    def site_of_subnet(self, s):
        return s["location"]


# ------------------------------------------------------------------ exports
def read_manifest(path):
    kv = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                kv[k] = v
    kv["captured_dt"] = dt.datetime.fromisoformat(kv["captured"])
    return kv


def kea4_leases(paths, T):
    """Kea memfile v4: read the file set in order (.2 then current), last row per address wins."""
    last = {}
    for p in paths:
        with open(p, encoding="utf-8", newline="") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            for row in rd:
                if not row:
                    continue
                r = dict(zip(hdr, [c.replace("&#x2c", ",") for c in row]))
                last[r["address"]] = r
    out = {}
    for ip, r in last.items():
        st = int(r.get("state") or 0)
        valid = int(r["valid_lifetime"])
        exp = int(r["expire"])
        a = ipaddress.ip_address(ip)
        active = st == 0 and valid > 0 and exp > T.timestamp()
        out[a] = dict(mac=norm_mac(r["hwaddr"]), host=r.get("hostname", ""), active=active, declined=st == 1,
                      cltt=dt.datetime.fromtimestamp(exp - valid, UTC), raw=r)
    return out


def kea6_leases(path, T):
    last = {}
    with open(path, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        for r in rd:
            last[r["address"]] = r
    out = {}
    for ip, r in last.items():
        a, _ = parse_ip(ip)
        st = int(r.get("state") or 0)
        active = st == 0 and int(r["valid_lifetime"]) > 0 and int(r["expire"]) > T.timestamp()
        m = norm_mac(r.get("hwaddr"))
        duid = bytes.fromhex(r["duid"].replace(":", ""))
        if not m and len(duid) >= 4:
            t = int.from_bytes(duid[:2], "big")
            hw = int.from_bytes(duid[2:4], "big")
            if t == 1 and hw == 1 and len(duid) == 14:
                m = ":".join("%02x" % x for x in duid[8:])
            elif t == 3 and hw == 1 and len(duid) == 10:
                m = ":".join("%02x" % x for x in duid[4:])
        out[a] = dict(mac=m, active=active, duid_type=int.from_bytes(duid[:2], "big"))
    return out


_DHCPD_TIME = re.compile(r"^\d (\d{4})/(\d\d)/(\d\d) (\d\d):(\d\d):(\d\d)$")


def unescape_dhcpd(s):
    out = bytearray()
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 3 < len(s) + 1 and re.match(r"[0-7]{3}", s[i + 1:i + 4]):
            out.append(int(s[i + 1:i + 4], 8))
            i += 4
        elif s[i] == "\\" and i + 1 < len(s):
            out += s[i + 1].encode()
            i += 2
        else:
            out += s[i].encode()
            i += 1
    return out.decode("utf-8", "replace")


def dhcpd_leases(path, T):
    text = open(path, encoding="utf-8").read()
    last = {}
    for m in re.finditer(r"^lease ([0-9.]+) \{(.*?)^\}", text, re.S | re.M):
        ip, body = m.group(1), m.group(2)
        d = {}
        for st in body.split(";"):
            st = st.strip()
            if not st:
                continue
            if st.startswith("binding state"):
                d["state"] = st.split()[-1]
            elif st.startswith("ends"):
                v = st[5:].strip()
                d["ends"] = None if v == "never" else dt.datetime(*map(int, _DHCPD_TIME.match(v).groups()), tzinfo=UTC)
            elif st.startswith("starts"):
                d["starts"] = dt.datetime(*map(int, _DHCPD_TIME.match(st[7:].strip()).groups()), tzinfo=UTC)
            elif st.startswith("hardware ethernet"):
                d["mac"] = norm_mac(st.split()[-1])
            elif st.startswith("client-hostname"):
                d["host"] = unescape_dhcpd(st.split(" ", 1)[1].strip().strip('"'))
        last[ip] = d
    out = {}
    for ip, d in last.items():
        st = d.get("state")
        active = st == "active" and (d.get("ends") is None or d["ends"] > T)
        out[ipaddress.ip_address(ip)] = dict(mac=d.get("mac"), host=d.get("host", ""), active=active,
                                             declined=st == "abandoned", cltt=d.get("starts"))
    return out


def neigh_file(path):
    own, when, rows = [], None, []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            m = re.search(r"captured (\S+);", line)
            if m:
                when = dt.datetime.fromisoformat(m.group(1))
            m = re.search(r"own addresses: (.*)$", line)
            if m:
                own = [parse_ip(x)[0] for x in m.group(1).split()]
            continue
        if not line.strip():
            continue
        t = line.split()
        a, _ = parse_ip(t[0])
        dev = t[t.index("dev") + 1]
        state = t[-1]
        m = norm_mac(t[t.index("lladdr") + 1]) if "lladdr" in t else None
        rows.append(dict(ip=a, dev=dev, mac=m, state=state, usable=bool(m) and state not in ("FAILED", "INCOMPLETE")))
    return own, when, rows


def mac_table(path):
    out = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*(\d+|All)\s+([0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+(\S+)\s+(\S+)\s*$", line)
        if not m or m.group(3) != "DYNAMIC":
            continue
        out.append((int(m.group(1)), norm_mac(m.group(2)), m.group(4)))
    return out


def snmprec_fdb(path):
    recs = {}
    for line in open(path, encoding="utf-8"):
        oid, typ, val = line.rstrip("\n").split("|", 2)
        recs[oid] = val
    bp_if, ifname, fdb = {}, {}, []
    for oid, val in recs.items():
        if oid.startswith("1.3.6.1.2.1.17.1.4.1.2."):
            bp_if[int(oid.rsplit(".", 1)[1])] = int(val)
        elif oid.startswith("1.3.6.1.2.1.31.1.1.1.1."):
            ifname[int(oid.rsplit(".", 1)[1])] = val
    for oid, val in recs.items():
        if oid.startswith("1.3.6.1.2.1.17.7.1.2.2.1.2."):
            parts = oid[len("1.3.6.1.2.1.17.7.1.2.2.1.2."):].split(".")
            vlan = int(parts[0])
            m = ":".join("%02x" % int(x) for x in parts[1:])
            fdb.append((vlan, m, ifname[bp_if[int(val)]]))
    return fdb


def wlc_clients(path):
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            m = norm_mac(r["Client MAC"])
            addrs = []
            for x in [r["IPv4 Address"]] + r["IPv6 Addresses"].split():
                a, z = parse_ip(x)
                if a is not None:
                    addrs.append(a)
            out.append((m, addrs))
    return out


def windows_ps(path, T):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    if lines and lines[0].startswith("#TYPE"):
        lines = lines[1:]
    out = {}
    for r in csv.DictReader(io.StringIO("\n".join(lines))):
        a = ipaddress.ip_address(r["IPAddress"])
        st = r["AddressState"]
        exp = None
        if r["LeaseExpiryTime"]:
            exp = dt.datetime.strptime(r["LeaseExpiryTime"], "%m/%d/%Y %I:%M:%S %p").replace(
                tzinfo=dt.timezone(dt.timedelta(hours=1)))
        active = st == "ActiveReservation" or (st == "Active" and exp and exp > T)
        out[a] = dict(mac=norm_mac(r["ClientId"]), host=r["HostName"], active=active, declined=st == "Declined",
                      reservation=st.endswith("Reservation"))
    return out


def windows_mmc(path, T):
    raw = open(path, "rb").read()
    text = raw.decode("utf-16")
    if text.startswith("﻿"):
        text = text[1:]
    rows = list(csv.reader(io.StringIO(text), delimiter="\t"))
    out = {}
    for r in rows[1:]:
        if not r:
            continue
        a = ipaddress.ip_address(r[0])
        name, exp, uid = r[1], r[2], r[4]
        if name == "BAD_ADDRESS":
            out[a] = dict(mac=None, host="", active=False, declined=True)
            continue
        if exp.startswith("Reservasjon"):
            active = "aktiv" in exp and "inaktiv" not in exp
        else:
            e = dt.datetime.strptime(exp, "%d.%m.%Y %H:%M:%S").replace(tzinfo=dt.timezone(dt.timedelta(hours=2)))
            active = e > T
        out[a] = dict(mac=norm_mac(uid), host=name, active=active, declined=False)
    return out


# ------------------------------------------------------------------ DNS (BIND master files, the subset used)
def _tokens(line):
    out, cur, q = [], "", False
    for ch in line:
        if q:
            cur += ch
            if ch == '"':
                q = False
            continue
        if ch == '"':
            q = True
            cur += ch
        elif ch == ";":
            break
        elif ch.isspace():
            if cur:
                out.append(cur)
                cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


TYPES = {"A", "AAAA", "PTR", "CNAME", "NS", "MX", "TXT", "SOA", "SRV"}


def zone_records(path, origin=None):
    """Returns list of (owner_fqdn, type, rdata_tokens)."""
    recs = []
    base = os.path.dirname(path)
    lines = open(path, encoding="utf-8").read().splitlines()
    i, last_owner = 0, None
    while i < len(lines):
        line = lines[i]
        i += 1
        toks = _tokens(line)
        if not toks:
            continue
        if "(" in " ".join(toks):
            while ")" not in " ".join(toks) and i < len(lines):
                toks += _tokens(lines[i])
                i += 1
            toks = [t for t in toks if t not in ("(", ")")]
        if toks[0] == "$ORIGIN":
            origin = toks[1]
            continue
        if toks[0] == "$TTL":
            continue
        if toks[0] == "$INCLUDE":
            recs += zone_records(os.path.join(base, toks[1]), origin)
            continue
        if toks[0] == "$GENERATE":
            lo, hi = map(int, toks[1].split("-"))
            rest = toks[2:]
            for n in range(lo, hi + 1):
                g = [t.replace("$", str(n)) for t in rest]
                recs.append(_rec(g[0], [x for x in g[1:] if x != "IN"], origin))
            continue
        if line[:1].isspace():
            owner = last_owner
            body = toks
        else:
            owner = toks[0]
            body = toks[1:]
        body = [t for t in body if t.upper() != "IN"]
        if body and body[0].isdigit():
            body = body[1:]
        r = _rec(owner, body, origin, absolute_owner=line[:1].isspace())
        recs.append(r)
        last_owner = r[0]
    return recs


def _fq(name, origin):
    if name == "@":
        return origin.lower()
    if name.endswith("."):
        return name.lower()
    return (name + "." + origin).lower()


def _rec(owner, body, origin, absolute_owner=False):
    owner = owner if absolute_owner else _fq(owner, origin)
    typ = body[0].upper()
    data = body[1:]
    if typ in ("PTR", "CNAME", "NS"):
        data = [_fq(data[0], origin)]
    return (owner, typ, data)


def ptr_to_ip(owner):
    if owner.endswith(".in-addr.arpa."):
        parts = owner[: -len(".in-addr.arpa.")].split(".")
        return ipaddress.ip_address(".".join(reversed(parts)))
    if owner.endswith(".ip6.arpa."):
        nib = owner[: -len(".ip6.arpa.")].split(".")
        h = "".join(reversed(nib))
        return ipaddress.ip_address(":".join(h[i:i + 4] for i in range(0, 32, 4)))
    return None


class DNS:
    def __init__(self, F):
        self.a = []         # (name, ip)
        self.ptr = []       # (ip, name)
        self.reverse_cover = []
        for rel in F.files("dns"):
            if rel.endswith(".inc"):
                continue
            for owner, typ, data in zone_records(F.path(rel)):
                if typ == "SOA":
                    cov = rev_cover(owner)
                    if cov is not None:
                        self.reverse_cover.append(cov)
                if typ in ("A", "AAAA"):
                    self.a.append((owner, parse_ip(data[0])[0]))
                elif typ == "PTR":
                    self.ptr.append((ptr_to_ip(owner), data[0]))

    def covered(self, a):
        return any(a.version == c.version and a in c for c in self.reverse_cover)


def rev_cover(owner):
    if owner.endswith(".in-addr.arpa."):
        parts = list(reversed(owner[: -len(".in-addr.arpa.")].split(".")))
        return ipaddress.ip_network(".".join(parts + ["0"] * (4 - len(parts))) + "/%d" % (8 * len(parts)))
    if owner.endswith(".ip6.arpa."):
        nib = list(reversed(owner[: -len(".ip6.arpa.")].split(".")))
        h = "".join(nib) + "0" * (32 - len(nib))
        return ipaddress.ip_network(":".join(h[i:i + 4] for i in range(0, 32, 4)) + "/%d" % (4 * len(nib)))
    return None


# ------------------------------------------------------------------ the current picture (exports/)
class Picture:
    """Everything seen in the latest exports of a session, per site."""

    def __init__(self, F, plan):
        self.F = F
        self.plan = plan
        self.leases = {}          # ip -> lease dict (+site)
        self.seen = defaultdict(set)      # ip -> set of MACs (None allowed = seen without MAC)
        self.seen_src = defaultdict(list)  # ip -> [(source, time)]
        self.site_macs = defaultdict(set)
        self.neigh_sites = defaultdict(set)   # site -> {4, 6}
        self.declined = {}
        self.own = set()
        self.switch = defaultdict(list)       # site -> [(switch, vlan, mac, port)]
        self.v6_attr = {}                     # v6 ip -> set of MACs
        self.site_of_ip = {}
        sites = {}
        for rel in F.files("exports"):
            if rel.endswith("MANIFEST.txt"):
                sites[os.path.dirname(rel)] = read_manifest(F.path(rel))
        for folder, man in sorted(sites.items()):
            site = man["site"]
            T = man["captured_dt"]
            names = [r for r in F.files(folder) if os.path.dirname(r) == folder]
            kea = [F.path(r) for r in sorted(names, key=lambda r: (not r.endswith(".2"), r))
                   if os.path.basename(r).startswith("kea-leases4.csv")]
            if kea:
                self._leases(kea4_leases(kea, T), site, "kea4", T)
            for r in names:
                b = os.path.basename(r)
                if b == "dhcpd.leases":
                    self._leases(dhcpd_leases(F.path(r), T), site, "dhcpd", T)
                elif b == "DhcpServerv4Lease.csv":
                    self._leases(windows_ps(F.path(r), T), site, "windows", T)
                elif b == "AddressLeases.txt":
                    self._leases(windows_mmc(F.path(r), T), site, "windows", T)
                elif b == "kea-leases6.csv":
                    for a, l in kea6_leases(F.path(r), T).items():
                        if l["active"]:
                            self._see(a, l["mac"], site, "kea6", T)
                            self.v6_attr.setdefault(a, set())
                            if l["mac"]:
                                self.v6_attr[a].add(l["mac"])
                elif b in ("ip-neigh.txt", "ip6-neigh.txt"):
                    own, when, rows = neigh_file(F.path(r))
                    for a in own:
                        self.own.add(a)
                        self._see(a, None, site, "own", when)
                    fam = 6 if b == "ip6-neigh.txt" else 4
                    self.neigh_sites[site].add(fam)
                    for x in rows:
                        if x["ip"].version == 6 and x["ip"].is_link_local:
                            if x["mac"]:
                                self.site_macs[site].add(x["mac"])
                            continue
                        if x["usable"]:
                            self._see(x["ip"], x["mac"], site, "neigh", when)
                            if x["ip"].version == 6:
                                self.v6_attr.setdefault(x["ip"], set()).add(x["mac"])
                elif b == "wlc-clients.csv":
                    for m, addrs in wlc_clients(F.path(r)):
                        self.site_macs[site].add(m)
                        for a in addrs:
                            if a.version == 6 and a.is_link_local:
                                continue
                            self._see(a, m, site, "wlc", T)
                            if a.version == 6:
                                self.v6_attr.setdefault(a, set()).add(m)
                elif b.endswith("_mac-address-table.txt"):
                    sw = b.split("_")[0]
                    for vlan, m, port in mac_table(F.path(r)):
                        self.switch[site].append((sw, vlan, m, port))
                        self.site_macs[site].add(m)
        for a in list(self.v6_attr):
            em = eui64_mac(a)
            if em:
                self.v6_attr[a].add(em)
        # HQ core switch: SNMP walk (s4..s8), then the nightly dumps (s9+)
        if F.session < 9 and F.has("snmp/hq-core1.snmprec"):
            for vlan, m, port in snmprec_fdb(F.path("snmp/hq-core1.snmprec")):
                self.switch["hq"].append(("hq-core1", vlan, m, port))
                self.site_macs["hq"].add(m)
        if F.session >= 9:
            for rel in F.files("switches/nightly"):
                if rel.endswith(".txt") and not rel.endswith("README.txt"):
                    sw = os.path.basename(rel)[:-4]
                    for vlan, m, port in mac_table(F.path(rel)):
                        self.switch["hq"].append((sw, vlan, m, port))
                        self.site_macs["hq"].add(m)

    def _leases(self, ls, site, src, T):
        for a, l in ls.items():
            l = dict(l, site=site, src=src)
            self.leases[a] = l
            self.site_of_ip[a] = site
            if l["active"]:
                self._see(a, l["mac"], site, src, l.get("cltt") or T)
            if l.get("declined"):
                self.declined[a] = site

    def _see(self, a, m, site, src, when):
        self.seen[a].add(m)
        self.seen_src[a].append((src, when))
        self.site_of_ip.setdefault(a, site)
        if m:
            self.site_macs[site].add(m)


def site_for_subnet(s):
    return {"Hovedkontor": "hq", "Alvøy ferjekai": "alv", "Skorvik ferjekai": "sko", "Nesvåg ferjekai": "nes",
            "MF Lauvøy": "lauvoy", "MF Breisund": "breisund", "Sundbåt kaikontor": "sbkai",
            "Sundbåt verksted": "sbverk"}[s["location"]]


# ------------------------------------------------------------------ usage (s1)
def usage(F):
    plan = Plan(F)
    pic = Picture(F, plan)
    out = {}
    for s in plan.subnets:
        if s["net"].version != 4:
            continue
        pool = sum(int(hi) - int(lo) + 1 for lo, hi in s["ranges"])
        act = [a for a, l in pic.leases.items() if l["active"] and a in s["net"]]
        in_pool = [a for a in act if plan.in_pool(a)]
        documented = [a for a, r in plan.addr.items() if a in s["net"] and r["Tag"] in ("Used", "Reserved")]
        out[str(s["net"])] = dict(pool=pool, active=len(act), active_in_pool=len(in_pool),
                                  outside_pool=len(act) - len(in_pool),
                                  pct=round(100.0 * len(in_pool) / pool, 1) if pool else None,
                                  declined=sum(1 for a in pic.declined if a in s["net"]),
                                  documented=len(documented))
    outside = sorted(str(a) for a, l in pic.leases.items() if l["active"] and plan.subnet_of(a) is None)
    return out, outside, pic, plan


# ------------------------------------------------------------------ drift (s3+)
def drift(F):
    plan = Plan(F)
    pic = Picture(F, plan)
    dns = DNS(F) if F.session >= 2 else None
    known_macs = {r["mac"] for r in plan.addr.values() if r["mac"]}
    items = []

    def add(cls, a, detail=""):
        s = plan.subnet_of(a)
        items.append((cls, str(a), str(s["net"]) if s else "-", detail))

    for a in sorted(pic.seen, key=lambda x: (x.version, x)):
        if a in pic.own:
            continue
        macs = {m for m in pic.seen[a] if m}
        s = plan.subnet_of(a)
        if s is None:
            add("outside-plan", a)
            continue
        r = plan.addr.get(a)
        if r is not None:
            if r["Tag"] in ("Offline", "DHCP"):
                pass
            if (r["mac"] and any(m != r["mac"] for m in macs)) or len(macs) > 1:
                add("mac-conflict", a, ",".join(sorted(macs)))
            continue
        if len(macs) > 1:
            add("mac-conflict", a, ",".join(sorted(macs)))
            continue
        if plan.in_pool(a):
            continue
        if a.version == 6:
            site = site_for_subnet(s)
            attr = pic.v6_attr.get(a, set()) | macs
            v4_macs = {m for b, ms in pic.seen.items() if b.version == 4 and pic.site_of_ip.get(b) == site
                       for m in ms if m}
            if any(m in known_macs or m in v4_macs for m in attr):
                continue
        add("undocumented", a)
    for a, site in sorted(pic.declined.items(), key=lambda x: (x[0].version, x[0])):
        add("declined", a)
    for a, r in sorted(plan.addr.items(), key=lambda x: (x[0].version, x[0])):
        if r["Tag"] not in ("Used", "Reserved") or r["subnet"] is None:
            continue
        site = site_for_subnet(r["subnet"])
        if a in pic.seen or a in pic.own:
            continue
        if r["Tag"] == "Reserved" and r["mac"] and r["mac"] not in pic.site_macs[site]:
            add("stale-reservation", a, r["mac"])
            continue
        if a.version in pic.neigh_sites[site]:
            add("not-seen", a)
    if dns:
        ptr_by_ip = defaultdict(set)
        for ip, name in dns.ptr:
            ptr_by_ip[ip].add(name)
        a_by_name = defaultdict(set)
        for name, ip in dns.a:
            a_by_name[name].add(ip)
        for name, ip in sorted(dns.a, key=lambda x: (x[1].version, x[1], x[0])):
            if ip not in pic.seen and ip not in plan.addr and not plan.in_pool(ip) and ip not in pic.own:
                add("dns-orphan", ip, name)
            if dns.covered(ip) and not ptr_by_ip.get(ip):
                add("missing-ptr", ip, name)
        for ip, name in sorted(dns.ptr, key=lambda x: (x[0].version, x[0], x[1])):
            if ip not in a_by_name.get(name, set()):
                add("ptr-mismatch", ip, name)
    return items, pic, plan, dns


def drift_by_class(items):
    out = defaultdict(list)
    for cls, ip, net, det in items:
        out[cls].append(ip)
    return {k: sorted(set(v), key=lambda x: (ipaddress.ip_address(x).version, ipaddress.ip_address(x))) for k, v in out.items()}


def drift_counts(items):
    c = defaultdict(int)
    for cls, ip, net, det in set(items):
        c[(net, cls)] += 1
    return c


# ------------------------------------------------------------------ MAC locations (s4)
UPLINKS = {"alv-sw1": {"Po1", "Gi1/0/48"}, "alv-sw2": {"Gi1/0/52"}, "hq-core1": {"Po1", "Te1/1/1", "Te1/1/2"},
           "hq-acc1": {"Te1/1/1"}, "hq-acc2": {"Te1/1/1"}}


def locations(pic, site):
    where = defaultdict(set)
    for sw, vlan, m, port in pic.switch[site]:
        if port in UPLINKS.get(sw, set()):
            continue
        where[m].add((sw, port, vlan))
    return where


# ------------------------------------------------------------------ history (s7)
def history(F):
    nights = defaultdict(set)     # site -> {date}
    seen_ip = defaultdict(lambda: defaultdict(set))   # site -> ip -> {date}
    seen_mac = defaultdict(lambda: defaultdict(set))
    ip_mac = defaultdict(lambda: defaultdict(set))    # site -> (ip) -> {(date, mac)}
    lease_host = {}
    own_all = set()
    for rel in F.files("history"):
        if not rel.endswith("MANIFEST.txt"):
            continue
        folder = os.path.dirname(rel)
        night = dt.date.fromisoformat(folder.split("/")[1])
        man = read_manifest(F.path(rel))
        site, T = man["site"], man["captured_dt"]
        nights[site].add(night)
        seen = defaultdict(set)
        kp = F.path(folder + "/kea-leases4.csv")
        if os.path.exists(kp):
            for a, l in kea4_leases([kp], T).items():
                if l["active"]:
                    seen[a].add(l["mac"])
                    lease_host[(site, a)] = l["host"]
        dp = F.path(folder + "/dhcpd.leases")
        if os.path.exists(dp):
            for a, l in dhcpd_leases(dp, T).items():
                if l["active"]:
                    seen[a].add(l["mac"])
                    lease_host[(site, a)] = l["host"]
        np_ = F.path(folder + "/ip-neigh.txt")
        if os.path.exists(np_):
            own, when, rows = neigh_file(np_)
            for o in own:
                seen[o].add(None)
                own_all.add(o)
            for x in rows:
                if x["usable"]:
                    seen[x["ip"]].add(x["mac"])
        for a, ms in seen.items():
            seen_ip[site][a].add(night)
            for m in ms:
                if m:
                    seen_mac[site][m].add(night)
                    ip_mac[site][a].add((night, m))
    return dict(nights=nights, seen_ip=seen_ip, seen_mac=seen_mac, ip_mac=ip_mac, lease_host=lease_host, own=own_all)


# ------------------------------------------------------------------ phpIPAM import (s10)
IMPORT_COLS = ["Section", "Subnet", "IP address", "Hostname", "Description", "MAC address", "Owner", "Device", "Port",
               "Tag", "Note"]


def ipam_import(F, H):
    plan = Plan(F)
    last_date = max(max(v) for v in H["nights"].values())
    rows, diff = [], defaultdict(list)
    neigh_sites = {"hq", "alv"}     # sites whose history carries neighbour tables
    hist_sites = set(H["nights"])
    last7 = {s: sorted(H["nights"][s])[-7:] for s in hist_sites}
    last14 = {s: sorted(H["nights"][s])[-14:] for s in hist_sites}
    known_ips = set(plan.addr)
    offline_rows = {}
    # (3) Used/Reserved not seen on any of the last 14 exported nights -> Offline (sites with neighbour data)
    for a, r in plan.addr.items():
        if r["subnet"] is None or a.version != 4:
            continue
        site = site_for_subnet(r["subnet"])
        if site not in neigh_sites or r["Tag"] not in ("Used", "Reserved") or "keep" in r["Note"].lower():
            continue
        if not (H["seen_ip"][site].get(a, set()) & set(last14[site])):
            offline_rows[a] = r
    # (1) undocumented: seen on >= 3 of the last 7 exported nights, inside a planned subnet, outside the DHCP range
    adds, needs_subnet = [], []
    for site in sorted(hist_sites):
        for a, ns in sorted(H["seen_ip"][site].items()):
            if a in known_ips or a in H["own"] or len(ns & set(last7[site])) < 3:
                continue
            s = plan.subnet_of(a)
            if s is None:
                needs_subnet.append(a)
                continue
            if plan.in_pool(a):
                continue
            macs = sorted({m for (n, m) in H["ip_mac"][site][a] if n in last7[site]})
            adds.append((site, a, macs[-1] if macs else ""))
    # (2) MAC conflict: the same other MAC on every one of the last 7 exported nights -> update the MAC
    updates = []
    for a, r in plan.addr.items():
        if r["subnet"] is None or a.version != 4 or a in offline_rows:
            continue
        site = site_for_subnet(r["subnet"])
        if site not in hist_sites:
            continue
        per = defaultdict(set)
        for n, m in H["ip_mac"][site].get(a, set()):
            per[n].add(m)
        cands = None
        for n in last7[site]:
            ms = per.get(n, set())
            cands = ms if cands is None else cands & ms
        cands = {m for m in (cands or set()) if m != r["mac"]}
        if r["mac"] and len(cands) == 1 and "keep" not in r["Note"].lower():
            updates.append((a, r, cands.pop()))
    # moves: an added address whose MAC belongs to a row going Offline copies that row's details
    off_by_mac = {r["mac"]: (a, r) for a, r in offline_rows.items() if r["mac"]}

    def out_row(r, **ch):
        d = {c: r.get(c, "") for c in IMPORT_COLS}
        d["Subnet"] = str(r["subnet"]["net"])
        d["MAC address"] = r["mac"] or ""
        d.update(ch)
        return d
    for a, r in sorted(offline_rows.items()):
        rows.append(out_row(r, Tag="Offline"))
        diff["offline"].append(str(a))
    for a, r, m in sorted(updates, key=lambda x: x[0]):
        rows.append(out_row(r, **{"MAC address": m}))
        diff["mac"].append(str(a))
    for site, a, m in sorted(adds, key=lambda x: x[1]):
        s = plan.subnet_of(a)
        host = H["lease_host"].get((site, a), "") or ""
        host = host.lower()
        base = dict(Section=s["section"], Subnet=str(s["net"]), **{"IP address": str(a)}, Hostname=host,
                    Description="added by ipdrift %s" % last_date.isoformat(), **{"MAC address": m}, Owner="",
                    Device="", Port="", Tag="Used", Note="")
        if m in off_by_mac:
            oa, orow = off_by_mac[m]
            base.update(Hostname=orow["Hostname"], Description=orow["Description"], Owner=orow["Owner"],
                        Device=orow["Device"], Port=orow["Port"], Tag=orow["Tag"], Note="moved from %s" % oa)
            diff["move"].append("%s->%s" % (oa, a))
        rows.append(base)
        diff["add"].append(str(a))
    diff["needs-subnet"] = [str(a) for a in sorted(set(needs_subnet))]
    return rows, diff
