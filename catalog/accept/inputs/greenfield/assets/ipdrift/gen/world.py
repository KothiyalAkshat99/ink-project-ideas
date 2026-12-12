#!/usr/bin/env python3
"""ipdrift asset generator: Eirik's netdata/ folder (the ferry company's exports) + check-only inputs.

Deterministic (seed 2929), stdlib only. Run from the assets dir:  python3 -I gen/world.py --out .
Everything is fictional: 10.x (RFC 1918) for IPv4, 2001:db8::/32 (RFC 3849) for IPv6, the internal zone ykf.internal
(.internal is reserved for private use), invented hosts, sites and vessels. MAC OUIs are real vendor prefixes (public
IEEE registry) so the exports look like the real thing; the device parts are random.
"""
import argparse
import datetime as dt
import ipaddress
import os
import random
import shutil

SEED = 2929
UTC = dt.timezone.utc
CET = dt.timezone(dt.timedelta(hours=1))
CEST = dt.timezone(dt.timedelta(hours=2))
DST_START = dt.datetime(2026, 3, 29, 1, 0, tzinfo=UTC)


def oslo(d):
    return d.astimezone(CEST if d >= DST_START else CET)


def epoch(d):
    return int(d.timestamp())


R = random.Random(SEED)

OUI = {
    "dell": "d4:81:d7", "lenovo": "8c:16:45", "hp": "3c:52:82", "axis": "00:40:8c", "yealink": "80:5e:c0",
    "ingenico": "54:7f:54", "rpi": "b8:27:eb", "zebra": "00:07:4d", "apc": "00:c0:b7", "advantech": "00:d0:c9",
    "cisco": "00:1b:54", "aruba": "20:4c:03", "siemens": "00:1b:1b", "hik": "44:19:b6",
}
_used_macs = set()


def mac(vendor=None, private=False):
    while True:
        if private:
            first = R.choice("0123456789abcdef") + R.choice("26ae")
            m = first + ":" + ":".join("%02x" % R.randrange(256) for _ in range(5))
        else:
            m = OUI[vendor] + ":" + ":".join("%02x" % R.randrange(256) for _ in range(3))
        if m not in _used_macs:
            _used_macs.add(m)
            return m


def fixed_mac(m):
    _used_macs.add(m)
    return m


# ------------------------------------------------------------------ the address plan (phpIPAM)
# (site, section, cidr, description, vlan, location, dhcp range text as the predecessor typed it, mask style)
SUBNETS = [
    ("hq", "Hovedkontor", "10.20.10.0/24", "HQ staff", 10, "Hovedkontor", "10.20.10.100-10.20.10.199", "bits"),
    ("hq", "Hovedkontor", "10.20.20.0/24", "HQ voice", 20, "Hovedkontor", "50-199", "bits"),
    ("hq", "Hovedkontor", "10.20.30.0/24", "HQ printers and AV", 30, "Hovedkontor", "10.20.30.150-10.20.30.199", "bits"),
    ("hq", "Hovedkontor", "10.20.99.0/24", "HQ management", 99, "Hovedkontor", "", "dotted"),
    ("alv", "Terminaler", "10.31.1.0/24", "ALV ticketing (POS, gates, kiosks)", 101, "Alvøy ferjekai", "10.31.1.100-10.31.1.180", "bits"),
    ("alv", "Terminaler", "10.31.2.0/24", "ALV CCTV", 102, "Alvøy ferjekai", "", "bits"),
    ("alv", "Terminaler", "10.31.3.0/25", "ALV staff", 103, "Alvøy ferjekai", "10.31.3.20-10.31.3.120", "bits"),
    ("alv", "Terminaler", "10.31.3.128/25", "ALV guest Wi-Fi", 104, "Alvøy ferjekai", "140-250", "bits"),
    ("sko", "Terminaler", "10.32.1.0/24", "SKO ticketing", 101, "Skorvik ferjekai", "10.32.1.100-10.32.1.180, 10.32.1.200-10.32.1.220", "bits"),
    ("sko", "Terminaler", "10.32.3.0/24", "SKO staff", 103, "Skorvik ferjekai", "10.32.3.20-10.32.3.200", "bits"),
    ("nes", "Terminaler", "10.33.1.0/24", "NES ticketing", 101, "Nesvåg ferjekai", "10.33.1.100-10.33.1.180", "bits"),
    ("nes", "Terminaler", "10.33.3.0/24", "NES staff", 103, "Nesvåg ferjekai", "10.33.3.20-10.33.3.200", "bits"),
    ("lauvoy", "Fartøy", "10.41.0.0/24", "MF Lauvøy bridge and crew", 10, "MF Lauvøy", "10.41.0.100-10.41.0.200", "bits"),
    ("lauvoy", "Fartøy", "10.41.1.0/24", "MF Lauvøy kiosk and POS", 20, "MF Lauvøy", "10.41.1.100-10.41.1.150", "bits"),
    ("breisund", "Fartøy", "10.42.0.0/24", "MF Breisund bridge and crew", 10, "MF Breisund", "10.42.0.100-10.42.0.200", "bits"),
    ("breisund", "Fartøy", "10.42.1.0/24", "MF Breisund kiosk and POS", 20, "MF Breisund", "10.42.1.100-10.42.1.150", "bits"),
]
SUNDBAT_SUBNETS = [
    ("sbkai", "Sundbåt", "10.50.1.0/24", "Sundbåt quay office", 1, "Sundbåt kaikontor", "10.50.1.50-10.50.1.150", "bits"),
    ("sbverk", "Sundbåt", "10.51.1.0/24", "Sundbåt workshop", 1, "Sundbåt verksted", "10.51.1.100-10.51.1.200", "bits"),
]
V6_SUBNETS = [
    ("hq", "Hovedkontor", "2001:db8:4f20:10::/64", "HQ staff (IPv6 pilot)", 10, "Hovedkontor",
     "2001:db8:4f20:10::1000-2001:db8:4f20:10::1fff", "bits"),
    ("hq", "Hovedkontor", "2001:db8:4f20:99::/64", "HQ management (IPv6 pilot)", 99, "Hovedkontor", "", "bits"),
]


def ranges_of(cidr, text):
    net = ipaddress.ip_network(cidr)
    out = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        lo, hi = part.split("-")
        if "." not in lo and ":" not in lo:
            base = str(net.network_address).rsplit(".", 1)[0]
            lo, hi = base + "." + lo, base + "." + hi
        out.append((ipaddress.ip_address(lo), ipaddress.ip_address(hi)))
    return out


SUBNET_RANGES = {s[2]: ranges_of(s[2], s[6]) for s in SUBNETS + SUNDBAT_SUBNETS}


def in_pool(ip):
    a = ipaddress.ip_address(ip)
    for c, rs in SUBNET_RANGES.items():
        if a in ipaddress.ip_network(c):
            return any(lo <= a <= hi for lo, hi in rs)
    return False


# ------------------------------------------------------------------ devices
# A device: dict(site, ip, mac, host, kind, plan=None|dict, lease=bool, neigh=state|None, a=bool, ptr=..., port=...)
DEV = []


def dev(site, ip, m, host, kind, plan=None, lease=False, neigh=None, a=False, ptr=None, port=None, **kw):
    d = dict(site=site, ip=ip, mac=m, host=host, kind=kind, plan=plan, lease=lease, neigh=neigh, a=a, ptr=ptr,
             port=port)
    d.update(kw)
    DEV.append(d)
    return d


def plan(tag, desc="", owner="", device="", port="", mac_style="colon", note="", host=None, mac=None):
    return dict(tag=tag, desc=desc, owner=owner, device=device, port=port, mac_style=mac_style, note=note,
                host=host, mac=mac)


def build_world():
    # ---------------- HQ ----------------
    # management: switches, firewall, APs, UPS (static, documented, A+PTR)
    hq_mgmt = [("fw1", 1, "cisco"), ("core1", 2, "cisco"), ("acc1", 11, "cisco"), ("acc2", 12, "cisco"),
               ("acc3", 27, "cisco"), ("wlc1", 30, "aruba"), ("ups1", 41, "apc"), ("ns1", 10, "dell"),
               ("dhcp1", 9, "dell"), ("nas1", 44, "dell"), ("ap01", 51, "aruba"), ("ap02", 52, "aruba"),
               ("ap03", 53, "aruba"), ("ap04", 54, "aruba"), ("pdu1", 42, "apc")]
    styles = ["colon", "upper", "cisco", "dash"]
    for i, (h, o, v) in enumerate(hq_mgmt):
        ip = "10.20.99.%d" % o
        name = ("sw-" + h) if h.startswith(("core", "acc")) else h
        p = plan("Used", desc={"fw1": "Brannmur / router", "ups1": "UPS serverrom"}.get(h, ""), device=name,
                 mac_style=styles[i % 4], owner="IT")
        ptr = "ok"
        if h == "acc3":
            ptr = "other:sw-old.hq.ykf.internal."      # PTR left from the switch it replaced -> ptr-mismatch
        if h == "ups1":
            ptr = None                                  # A without PTR -> missing-ptr
        dev("hq", ip, mac(v), name, "static", plan=p, neigh=None if h == "fw1" else "REACHABLE", a=True, ptr=ptr,
            port=("hq-core1", "Gi1/0/%d" % (10 + i), 99))
    # printers and AV: static documented, a few reservations, planted anomalies
    for o in range(21, 31):
        dev("hq", "10.20.30.%d" % o, mac("hp"), "prn-%02d" % (o - 20), "static",
            plan=plan("Used", desc="Skriver %d. etg" % (1 + o % 3), mac_style=styles[o % 4]),
            neigh="REACHABLE", a=True, ptr="ok", port=("hq-core1", "Gi2/0/%d" % (o - 10), 30))
    # 10.20.30.31: printer replaced; plan still has the old MAC -> mac-conflict (seen via its reservation lease)
    dev("hq", "10.20.30.31", fixed_mac("3c:52:82:99:0e:31"), "prn-11", "reserved",
        plan=plan("Reserved", desc="Skriver resepsjon", mac="3c:52:82:11:22:31"), lease=True, neigh="REACHABLE",
        a=True, ptr="ok", port=("hq-core1", "Gi2/0/17", 30))
    # 10.20.30.36: reserved for a Raspberry Pi signage player that was removed -> stale-reservation
    dev("hq", "10.20.30.36", fixed_mac("b8:27:eb:00:30:36"), "skilt-pi", "ghost",
        plan=plan("Reserved", desc="Infoskjerm resepsjon"))
    # 10.20.30.47: a Kea reservation for a label printer nobody put in phpIPAM -> undocumented
    dev("hq", "10.20.30.47", mac("zebra"), "zebra-lager", "reserved", lease=True, neigh="REACHABLE", a=True,
        ptr="ok", port=("hq-core1", "Gi2/0/29", 30))
    # 10.20.30.88: DNS A for a scanner that is gone -> dns-orphan
    dev("hq", "10.20.30.88", None, "oldscan", "dnsonly", a=True, ptr="ok")
    # meeting room AV (reservations, documented)
    for o, h in ((33, "av-mote1"), (34, "av-mote2")):
        dev("hq", "10.20.30.%d" % o, mac("siemens"), h, "reserved", plan=plan("Reserved", desc="Møterom AV"),
            lease=True, neigh="STALE", a=True, ptr="ok", port=("hq-core1", "Gi2/0/%d" % (o - 10), 30))
    # dynamic printers pool (a few)
    for k in range(4):
        dev("hq", "10.20.30.%d" % (150 + k * 3), mac("hp"), "NPI%06X" % R.randrange(1 << 24), "dynamic", lease=True,
            neigh="STALE", port=("hq-core1", "Gi2/0/%d" % (30 + k), 30))
    # staff: dynamic laptops in the pool (no plan), a documented reservation, an undocumented reservation
    staff_ips = R.sample(range(100, 200), 58)
    for n, o in enumerate(sorted(staff_ips)):
        private = n % 5 == 0
        v = "lenovo" if n % 2 else "dell"
        h = ("iPhone" if private else "pc-%04d" % (400 + n))
        dev("hq", "10.20.10.%d" % o, mac(v, private=private), h, "dynamic", lease=True,
            neigh=("STALE" if n % 3 else "REACHABLE"), wifi=private or n % 4 == 0,
            port=("hq-core1", "Gi%d/0/%d" % (3 + n % 2, 1 + n % 40), 10) if not (private or n % 4 == 0) else
            ("hq-core1", "Gi1/0/%d" % (20 + n % 4), 10))
    dev("hq", "10.20.10.40", mac("dell"), "pc-ceo", "reserved", plan=plan("Reserved", desc="Adm. dir. laptop"),
        lease=True, neigh="REACHABLE", a=True, ptr="ok", port=("hq-core1", "Gi3/0/44", 10))
    dev("hq", "10.20.10.61", mac("lenovo"), "pc-cfo", "reserved", lease=True, neigh="REACHABLE", a=True, ptr="ok",
        port=("hq-core1", "Gi3/0/45", 10))   # undocumented reservation
    # voice: Yealink phones dynamic
    for n, o in enumerate(sorted(R.sample(range(50, 200), 47))):
        dev("hq", "10.20.20.%d" % o, mac("yealink"), "SIP-T54W", "dynamic", lease=True, neigh="STALE",
            port=("hq-core1", "Gi%d/0/%d" % (3 + n % 2, 1 + n % 40), 20))

    # ---------------- ALV terminal ----------------
    for o in range(21, 25):     # POS terminals (documented reservations)
        dev("alv", "10.31.1.%d" % o, mac("ingenico"), "pos-alv-%02d" % (o - 20), "reserved",
            plan=plan("Reserved", desc="Billettluke %d" % (o - 20), mac_style=styles[o % 4]), lease=True,
            neigh="REACHABLE", a=True, ptr="ok", port=("alv-sw1", "Gi1/0/%d" % (o - 20), 101))
    dev("alv", "10.31.1.29", fixed_mac("00:30:de:4a:01:29"), "gate-09", "ghost",
        plan=plan("Reserved", desc="Port 9 (fjernet)", mac_style="cisco"))           # stale-reservation
    for o in range(31, 39):     # ticket gates (documented reservations)
        d = dev("alv", "10.31.1.%d" % o, mac("siemens"), "gate-%02d" % (o - 30), "reserved",
                plan=plan("Reserved", desc="Billettport %d" % (o - 30), mac_style=styles[o % 4]), lease=True,
                neigh="REACHABLE", a=True, ptr="ok", port=("alv-sw2", "Gi1/0/%d" % (o - 30), 101))
        if o == 35:
            d["ptr"] = "relative"                          # PTR written without the trailing dot -> ptr-mismatch
        if o == 38:
            d["neigh_mac"] = fixed_mac("8c:16:45:5e:01:38")  # a service laptop set statically to .38 -> mac-conflict (s4)
            d["neigh"] = "REACHABLE"
            d["dup_port"] = ("alv-sw1", "Gi1/0/19", 101)
    for o in (51, 52):          # self-service kiosks (documented); kiosk-02 has no PTR
        dev("alv", "10.31.1.%d" % o, mac("advantech"), "kiosk-%02d" % (o - 50), "reserved",
            plan=plan("Reserved", desc="Selvbetjening %d" % (o - 50)), lease=True, neigh="STALE", a=True,
            ptr=("ok" if o == 51 else None), port=("alv-sw1", "Gi1/0/%d" % (o - 40), 101))
    dev("alv", "10.31.1.57", mac("advantech"), "kiosk-03", "reserved", lease=True, neigh="STALE", a=False,
        port=("alv-sw1", "Gi1/0/13", 101))                 # undocumented reservation
    dev("alv", "10.31.1.93", None, "tvm-03", "dnsonly", a=True, ptr="ok")   # dns-orphan (ticket vending machine removed)
    for n, o in enumerate(sorted(R.sample(range(100, 181), 37))):            # dynamic: handhelds, card readers
        dev("alv", "10.31.1.%d" % o, mac("zebra" if n % 3 else "ingenico"), "TC52-%03d" % n if n % 3 else "",
            "dynamic", lease=True, neigh="STALE", port=("alv-sw1", "Gi1/0/47", 101))  # behind the AP on Gi1/0/47
    # CCTV: Axis cameras, static documented (seen via neighbour table only, s4)
    for o in range(30, 74):
        if o in (44, 66):
            continue
        st = "FAILED" if o == 71 else ("REACHABLE" if o % 2 else "STALE")
        dev("alv", "10.31.2.%d" % o, mac("axis"), "cam-%02d" % (o - 29), "static",
            plan=plan("Used", desc="Kamera %d" % (o - 29), mac_style=styles[o % 4]), neigh=st,
            a=o < 40, ptr="ok" if o < 40 else None if o == 39 else None,
            port=(("alv-sw2" if o % 2 else "alv-sw1"), "Gi1/0/%d" % (20 + (o - 30) // 2), 102))
    # 10.31.2.44: camera swapped after a lightning strike; plan has the old MAC -> mac-conflict (s4)
    dev("alv", "10.31.2.44", fixed_mac("00:40:8c:bb:02:44"), "cam-15", "static",
        plan=plan("Used", desc="Kamera 15 (byttet 2025)", mac="00:40:8c:aa:02:44"), neigh="REACHABLE",
        port=("alv-sw2", "Gi1/0/37", 102))
    # 10.31.2.66: a contractor's Hikvision camera, not in the plan -> undocumented (s4, neighbour only)
    dev("alv", "10.31.2.66", fixed_mac("44:19:b6:6e:02:66"), "", "static", neigh="REACHABLE",
        port=("alv-sw2", "Gi1/0/38", 102))
    # staff + guest dynamic
    for n, o in enumerate(sorted(R.sample(range(20, 121), 24))):
        dev("alv", "10.31.3.%d" % o, mac("lenovo", private=n % 3 == 0), "pc-alv-%02d" % n, "dynamic", lease=True,
            neigh="STALE", port=("alv-sw1", "Gi1/0/%d" % (30 + n % 8), 103))
    for n, o in enumerate(sorted(R.sample(range(140, 251), 52))):
        dev("alv", "10.31.3.%d" % o, mac(None, private=True), "", "dynamic", lease=True, neigh=None)
    # 10.31.4.0/24: EV chargers on a VLAN someone created in Kea, not in the plan -> outside-plan
    for o in (31, 32, 33):
        dev("alv", "10.31.4.%d" % o, mac("siemens"), "evc-%d" % (o - 30), "dynamic", lease=True, neigh="STALE",
            outside=True, port=("alv-sw1", "Gi1/0/%d" % (40 + o - 31), 105))

    # ---------------- SKO / NES terminals (ISC dhcpd) ----------------
    for site, net in (("sko", "10.32"), ("nes", "10.33")):
        for o in range(21, 25):
            dev(site, "%s.1.%d" % (net, o), mac("ingenico"), "pos-%s-%02d" % (site, o - 20), "static",
                plan=plan("Used", desc="Billettluke %d" % (o - 20)), a=True, ptr="ok")
        for n, o in enumerate(sorted(R.sample(list(range(100, 181)) + (list(range(200, 221)) if site == "sko" else []),
                                             30 if site == "sko" else 22))):
            dev(site, "%s.1.%d" % (net, o), mac("zebra"), "TC52-%s-%02d" % (site, n), "dynamic", lease=True)
        for n, o in enumerate(sorted(R.sample(range(20, 201), 34 if site == "sko" else 27))):
            dev(site, "%s.3.%d" % (net, o), mac("dell", private=n % 4 == 0), "pc-%s-%02d" % (site, n), "dynamic",
                lease=True)
    dev("sko", "10.32.1.27", None, "infotavle", "dnsonly", a=True, ptr="ok")     # dns-orphan
    dev("nes", "10.33.1.30", mac("advantech"), "kiosk-nes-01", "static", plan=plan("Used", desc="Selvbetjening"),
        a=True, ptr=None)                                                          # missing-ptr

    # ---------------- MF Lauvøy (ISC dhcpd on the bridge PC) ----------------
    dev("lauvoy", "10.41.0.30", mac("advantech"), "bro-pc1", "static", plan=plan("Used", desc="Bro PC"), a=True,
        ptr="ok")
    dev("lauvoy", "10.41.0.31", mac("advantech"), "ecdis-1", "static", plan=plan("Used", desc="ECDIS"), a=True,
        ptr="ok")
    for n, o in enumerate(sorted(R.sample(range(100, 201), 21))):
        dev("lauvoy", "10.41.0.%d" % o, mac("lenovo", private=n % 2 == 0), "crew-%02d" % n, "dynamic", lease=True)
    for n, o in enumerate(sorted(R.sample(range(100, 151), 9))):
        dev("lauvoy", "10.41.1.%d" % o, mac("ingenico"), "kiosk-lv-%02d" % n, "dynamic", lease=True)
    for o in (101, 102, 117):   # crew Wi-Fi 10.41.2.0/24, not in the plan -> outside-plan
        dev("lauvoy", "10.41.2.%d" % o, mac(None, private=True), "", "dynamic", lease=True, outside=True)


build_world()


def used_ips():
    return {d["ip"] for d in DEV}


def free(prefix, lo, hi, step=1):
    """First address prefix.N (lo <= N <= hi, walking by step) that no device uses; reserves it."""
    u = used_ips() | _reserved_free
    n = lo
    while True:
        ip = "%s.%d" % (prefix, n)
        if ip not in u:
            _reserved_free.add(ip)
            return ip
        n += step
        assert lo <= n <= hi or lo >= n >= hi, (prefix, lo, hi)


_reserved_free = set()


def site_devs(site, pred=lambda d: True):
    return [d for d in DEV if d["site"] == site and pred(d)]


# ------------------------------------------------------------------ helpers for file writers
def mac_fmt(m, style):
    h = m.replace(":", "")
    if style == "upper":
        return m.upper()
    if style == "cisco":
        return "%s.%s.%s" % (h[0:4], h[4:8], h[8:12])
    if style == "dash":
        return "-".join(h[i:i + 2] for i in range(0, 12, 2)).upper()
    return m


def write(path, text, encoding="utf-8", newline="\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=encoding, newline=newline) as f:
        f.write(text)


def csv_cell(v):
    v = str(v)
    if any(c in v for c in ',"\n'):
        return '"' + v.replace('"', '""') + '"'
    return v


def csv_line(cells):
    return ",".join(csv_cell(c) for c in cells)


def manifest_txt(site, host, captured, files):
    return ("# written by pull-exports.sh (cron on mgmt-jump1)\nsite=%s\nhost=%s\ncaptured=%s\nfiles=%s\n"
            % (site, host, captured.isoformat(), ",".join(files)))


CAPT = {
    "hq": dt.datetime(2026, 3, 2, 6, 0, 14, tzinfo=CET),
    "alv": dt.datetime(2026, 3, 2, 6, 0, 41, tzinfo=CET),
    "sko": dt.datetime(2026, 3, 2, 6, 1, 5, tzinfo=CET),
    "nes": dt.datetime(2026, 3, 2, 6, 1, 30, tzinfo=CET),
    "lauvoy": dt.datetime(2026, 3, 1, 22, 14, 9, tzinfo=CET),     # pulled when the ship docked the evening before
    "breisund": dt.datetime(2026, 3, 9, 21, 47, 33, tzinfo=CET),
}


# ------------------------------------------------------------------ phpIPAM plan export
def write_plan(root, subnets, devs, tagfile="", extra_rows=()):
    sub = ["Section,Subnet,Mask,Description,VLAN,Location,DHCP range,Master subnet"]
    for s in subnets:
        net = ipaddress.ip_network(s[2])
        mask = str(net.netmask) if s[7] == "dotted" else str(net.prefixlen)
        sub.append(csv_line([s[1], str(net.network_address), mask, s[3], s[4], s[5], s[6], ""]))
    addr = ["Section,Subnet,IP address,Hostname,Description,MAC address,Owner,Device,Port,Tag,Last seen,Note"]
    section = {s[2]: s[1] for s in subnets}
    rows = []
    for d in devs:
        p = d["plan"]
        if not p:
            continue
        net = next(c for c in section if ipaddress.ip_address(d["ip"].split("%")[0]) in ipaddress.ip_network(c))
        m = p["mac"] or d["mac"] or ""
        host = p["host"] if p["host"] is not None else (d["host"] or "")
        dom = {"hq": "hq", "alv": "alv", "sko": "sko", "nes": "nes", "lauvoy": "lauvoy",
               "breisund": "breisund"}.get(d["site"], d["site"])
        fq = (host + "." + dom + ".ykf.internal") if host and d["site"] in ("hq", "alv") and d["kind"] != "ghost" else host
        rows.append((ipaddress.ip_address(d["ip"].split("%")[0]),
                     [section[net], net, d["ip"], fq, p["desc"], mac_fmt(m, p["mac_style"]) if m else "",
                      p["owner"], p["device"], p["port"], p["tag"],
                      p.get("last_seen", "2023-05-11 09:12:40" if p["tag"] != "Offline" else "0000-00-00 00:00:00"),
                      p["note"]]))
    for r in extra_rows:
        rows.append((ipaddress.ip_address(r[2].split("%")[0]), r))
    rows.sort(key=lambda x: (x[0].version, x[0]))
    addr += [csv_line(r) for _, r in rows]
    write(os.path.join(root, "phpipam_subnets%s.csv" % tagfile), "﻿" + "\r\n".join(sub) + "\r\n", newline="")
    write(os.path.join(root, "phpipam_addresses%s.csv" % tagfile), "﻿" + "\r\n".join(addr) + "\r\n", newline="")


# ------------------------------------------------------------------ Kea memfile lease4
KEA_HDR_22 = "address,hwaddr,client_id,valid_lifetime,expire,subnet_id,fqdn_fwd,fqdn_rev,hostname,state,user_context"
KEA_HDR_26 = KEA_HDR_22 + ",pool_id"
KEA_SUBNET_ID = {"10.20.10.0/24": 1, "10.20.20.0/24": 2, "10.20.30.0/24": 3, "10.31.1.0/24": 11,
                 "10.31.3.0/25": 13, "10.31.3.128/25": 14, "10.31.4.0/24": 15}
VALID = {"10.20.10": 28800, "10.20.20": 86400, "10.20.30": 604800, "10.31.1": 43200, "10.31.3": 14400,
         "10.31.4": 86400}


def kea_subnet(ip):
    a = ipaddress.ip_address(ip)
    for c, i in KEA_SUBNET_ID.items():
        if a in ipaddress.ip_network(c):
            return c, i
    raise ValueError(ip)


def relay_context(d):
    """Kea 2.6 keeps DHCP option 82 in user-context: circuit-id (sub-option 1) = "<switch>:<port>", remote-id (2)."""
    circ = ("%s:%s" % (d["port"][0], d["port"][1])).encode()
    rem = b"alv-sw1"
    hexs = "0x01%02X%s02%02X%s" % (len(circ), circ.hex().upper(), len(rem), rem.hex().upper())
    return ('{ "ISC": { "relay-agent-info": { "sub-options": "%s", "relay-id": "0A1F0101" } }, "kiosk": "hall A" }'
            % hexs)


def kea_rows(site, T, rng, layout26=False):
    """Current lease state rows at capture time T, plus the noise a real memfile has. Returns (old_file_rows,
    current_rows) as lists of dict rows (old file = the .csv.2 left by the last lease file cleanup)."""
    cur, old = [], []
    for d in site_devs(site, lambda d: d["lease"]):
        c, sid = kea_subnet(d["ip"])
        valid = VALID[d["ip"].rsplit(".", 1)[0]]
        age = rng.randrange(60, valid // 2)
        cltt = T - dt.timedelta(seconds=age)
        host = (d["host"].lower() + ".%s.ykf.internal" % site) if d["host"] and d["kind"] != "dynamic" else d["host"]
        row = dict(address=d["ip"], hwaddr=d["mac"], client_id="01:" + d["mac"], valid_lifetime=valid,
                   expire=epoch(cltt) + valid, subnet_id=sid, fqdn_fwd=0, fqdn_rev=0, hostname=host, state=0,
                   user_context="", pool_id=0)
        if d["kind"] == "reserved":
            row["fqdn_fwd"] = row["fqdn_rev"] = 1
        if layout26 and site == "alv" and d["ip"] in ("10.31.1.51", "10.31.1.52", "10.31.1.57"):
            row["user_context"] = relay_context(d)
        if layout26 and in_pool(d["ip"]):
            row["pool_id"] = 1 if d["ip"].startswith("10.31.1.") else 2
        to_old = site == "hq" and rng.random() < 0.15 and d["kind"] == "dynamic"
        # a quarter of the leases were renewed: an older row for the same address sits earlier in the file set
        if rng.random() < 0.25:
            prev = dict(row)
            prev["expire"] = row["expire"] - valid // 2
            prev["user_context"] = ""
            (old if (to_old or rng.random() < 0.5) else cur).append(prev)
        # some leases only live in the .csv.2 file (not renewed since the last cleanup) but are still valid
        (old if to_old else cur).append(row)
    return old, cur


NOISE = {}


def noise_ips(site):
    """Fixed pool addresses for the lease-file noise, chosen once among free addresses (3-digit last octets)."""
    if site not in NOISE:
        if site == "hq":
            NOISE[site] = dict(released=free("10.20.10", 177, 199), expired=free("10.20.10", 188, 199),
                               reclaimed=free("10.20.10", 126, 199), declined=free("10.20.10", 143, 199))
        else:
            NOISE[site] = dict(reassigned=free("10.31.1", 179, 100, step=-1))
    return NOISE[site]


def _kr(address, m, valid, expire, sid, host, state=0):
    return dict(address=address, hwaddr=m, client_id=("01:" + m) if m else "", valid_lifetime=valid, expire=expire,
                subnet_id=sid, fqdn_fwd=0, fqdn_rev=0, hostname=host, state=state, user_context="", pool_id=0)


def kea_noise(site, T):
    """Rows that must NOT count as in use at T (released, expired, reclaimed, declined), and an address leased to
    one handheld and later to another (only the later client counts). Each is asserted by the reference."""
    rows = []
    n = noise_ips(site)
    if site == "hq":
        m = NOISE.setdefault("hq_macs", [mac("dell"), mac("lenovo"), mac("dell")])
        cl = T - dt.timedelta(hours=3)
        rows.append(_kr(n["released"], m[0], 28800, epoch(cl) + 28800, 1, "pc-0477"))
        rows.append(_kr(n["released"], m[0], 0, epoch(cl + dt.timedelta(hours=1)), 1, "pc-0477"))
        rows.append(_kr(n["expired"], m[1], 28800, epoch(T - dt.timedelta(minutes=40)), 1, "pc-0391"))
        rows.append(_kr(n["reclaimed"], m[2], 28800, epoch(T - dt.timedelta(hours=6)), 1, "", state=2))
        rows.append(_kr(n["declined"], "", 86400, epoch(T - dt.timedelta(hours=2)) + 86400, 1, "", state=1))
    if site == "alv":
        m = NOISE.setdefault("alv_macs", [mac("zebra"), mac("zebra")])
        cl = T - dt.timedelta(hours=5)
        rows.append(_kr(n["reassigned"], m[0], 43200, epoch(cl) + 43200, 11, "TC52-900"))
        rows.append(_kr(n["reassigned"], m[0], 0, epoch(cl + dt.timedelta(hours=1)), 11, "TC52-900"))
        cl2 = T - dt.timedelta(hours=2)
        rows.append(_kr(n["reassigned"], m[1], 43200, epoch(cl2) + 43200, 11, "TC52-901"))
    return rows


def kea_text(rows, layout26=False):
    cols = (KEA_HDR_26 if layout26 else KEA_HDR_22).split(",")
    out = [",".join(cols)]
    for r in rows:
        cells = []
        for c in cols:
            v = str(r.get(c, ""))
            if layout26:
                v = v.replace(",", "&#x2c")   # Kea escapes commas inside fields
            cells.append(v)
        out.append(",".join(cells))
    return "\n".join(out) + "\n"


def write_kea(root, site, T, rng, layout26=False, split_old=True):
    old, cur = kea_rows(site, T, rng, layout26)
    noise = kea_noise(site, T)
    wt = lambda r: (r["expire"] - int(r["valid_lifetime"])) if int(r["valid_lifetime"]) else r["expire"]
    cur.sort(key=wt)
    cur = sorted(cur + noise, key=wt)   # noise rows are in time order already; sort is stable
    if split_old and site == "hq" and old:
        old.sort(key=wt)
        write(os.path.join(root, "kea-leases4.csv.2"), kea_text(old, layout26))
        write(os.path.join(root, "kea-leases4.csv"), kea_text(cur, layout26))
        return ["kea-leases4.csv.2", "kea-leases4.csv"]
    allrows = sorted(old + cur, key=wt)
    write(os.path.join(root, "kea-leases4.csv"), kea_text(allrows, layout26))
    return ["kea-leases4.csv"]


# ------------------------------------------------------------------ ISC dhcpd.leases
def dhcpd_time(d):
    d = d.astimezone(UTC)
    return "%d %s" % ((d.weekday() + 1) % 7, d.strftime("%Y/%m/%d %H:%M:%S"))


def octal_str(b):
    out = []
    for ch in b:
        if 32 <= ch < 127 and ch not in (34, 92):
            out.append(chr(ch))
        else:
            out.append("\\%03o" % ch)
    return "".join(out)


def dhcpd_block(ip, m, host, starts, ends, state, uid=True, ddns=None):
    lines = ["lease %s {" % ip, "  starts %s;" % dhcpd_time(starts),
             "  ends %s;" % (dhcpd_time(ends) if ends else "never"),
             "  tstp %s;" % dhcpd_time(ends) if ends and state != "active" else None,
             "  cltt %s;" % dhcpd_time(starts),
             "  binding state %s;" % state,
             "  next binding state %s;" % ("free" if state == "active" else "free"),
             "  rewind binding state free;" if state == "active" else None]
    if m:
        lines.append("  hardware ethernet %s;" % m)
        if uid:
            lines.append('  uid "%s";' % octal_str(bytes([1]) + bytes.fromhex(m.replace(":", ""))))
    if host:
        lines.append('  client-hostname "%s";' % octal_str(host.encode("utf-8")))
    if ddns:
        lines.append('  set ddns-fwd-name = "%s";' % ddns)
    lines.append("}")
    return "\n".join(x for x in lines if x is not None)


LEASE_HDR = ("# The format of this file is documented in the dhcpd.leases(5) manual page.\n"
             "# This lease file was written by isc-dhcp-4.4.3-P1\n\n"
             "# authoring-byte-order entry is generated, DO NOT DELETE\nauthoring-byte-order little-endian;\n\n")


def write_dhcpd(root, site, T, rng):
    blocks = []
    leases = site_devs(site, lambda d: d["lease"])
    times = {"sko": 43200, "nes": 43200, "lauvoy": 86400, "breisund": 86400}[site]
    for d in leases:
        st = T - dt.timedelta(seconds=rng.randrange(120, times // 2))
        en = st + dt.timedelta(seconds=times)
        host = d["host"]
        if rng.random() < 0.3:     # an earlier block for the same address (dhcpd appends; the last block wins)
            st0 = st - dt.timedelta(seconds=times // 2)
            blocks.append((st0, dhcpd_block(d["ip"], d["mac"], host, st0, st0 + dt.timedelta(seconds=times), "active")))
        blocks.append((st, dhcpd_block(d["ip"], d["mac"], host, st, en, "active")))
    if site == "sko":
        # abandoned: dhcpd's ping check found the address answering -> declined class
        st = T - dt.timedelta(hours=7)
        blocks.append((st, dhcpd_block(free("10.32.1", 147, 180), None, None, st, st + dt.timedelta(seconds=86400), "abandoned")))
        # free and expired blocks (not in use)
        m = mac("zebra")
        st = T - dt.timedelta(hours=20)
        blocks.append((st, dhcpd_block(free("10.32.1", 161, 180), m, "TC52-sko-90", st, st + dt.timedelta(hours=12), "free")))
        m = mac("dell")
        st = T - dt.timedelta(hours=14)
        blocks.append((st, dhcpd_block(free("10.32.3", 198, 100, -1), m, "pc-sko-91", st, st + dt.timedelta(hours=12), "active")))
        # ^ binding state still says active but ends is 2 h before the export: not in use at T
        # a hostname with a curly apostrophe (UTF-8, written as octal escapes by dhcpd)
        m = mac(None, private=True)
        st = T - dt.timedelta(hours=1)
        DEV.append(dict(site="sko", ip="10.32.3.207", mac=m, host="Ingrid’s iPhone", kind="dynamic", plan=None,
                        lease=True, neigh=None, a=False, ptr=None, port=None))
        blocks.append((st, dhcpd_block("10.32.3.207", m, "Ingrid’s iPhone", st, st + dt.timedelta(hours=12),
                                       "active")))
    if site == "nes":
        m = mac("ingenico")
        st = T - dt.timedelta(hours=30)
        blocks.append((st, dhcpd_block(free("10.33.1", 177, 100, -1), m, "kiosk-nes-02", st, st + dt.timedelta(hours=12), "backup")))
    if site == "lauvoy":
        # the bridge PC lease is infinite (ends never)
        d = next(x for x in DEV if x["ip"] == "10.41.0.30")
        st = dt.datetime(2025, 11, 3, 7, 2, 11, tzinfo=UTC)
        blocks.append((st, dhcpd_block("10.41.0.30", d["mac"], "bro-pc1", st, None, "active")))
        d["lease"] = True
        # ends 01:00 UTC on 2 March: active when the ship's export was pulled (21:14 UTC on 1 March), expired
        # by the time the terminals were pulled -> per-export capture time matters
        m = mac("lenovo")
        st = dt.datetime(2026, 3, 1, 1, 0, 0, tzinfo=UTC)
        ip188 = free("10.41.0", 188, 100, -1)
        DEV.append(dict(site="lauvoy", ip=ip188, mac=m, host="crew-tablet", kind="dynamic", plan=None,
                        lease=True, neigh=None, a=False, ptr=None, port=None, late_expiry=True))
        blocks.append((st, dhcpd_block(ip188, m, "crew-tablet", st, st + dt.timedelta(hours=24), "active")))
    blocks.sort(key=lambda b: b[0])
    text = LEASE_HDR + 'server-duid "\\000\\001\\000\\001.\\366\\341\\247\\000\\320\\311\\032+\\004";\n\n'
    text += "\n".join(b for _, b in blocks) + "\n"
    write(os.path.join(root, "dhcpd.leases"), text)


# ------------------------------------------------------------------ BIND zones
def write_zones(root):
    def a_lines(site):
        out = []
        for d in sorted(site_devs(site, lambda d: d["a"]), key=lambda d: ipaddress.ip_address(d["ip"])):
            name = d["host"]
            if d["kind"] == "static" and d["host"].startswith("cam-") and d["ip"].endswith("2.33"):
                out.append("%-14s 300 IN A %s" % (name, d["ip"]))
            elif name.startswith("gate-0") and name.endswith("2"):
                out.append("%-14s A    %s" % (name.upper(), d["ip"]))          # class omitted, upper case owner
            else:
                out.append("%-14s IN A %s" % (name, d["ip"]))
            if name == "kiosk-01":
                out.append('%-14s IN TXT "selvbetjening; hall A"' % "")           # owner inherited, ; in quotes
        return out

    fwd = ["$TTL 3600", "$ORIGIN ykf.internal.",
           "@       IN SOA  ns1.hq.ykf.internal. hostmaster.ykf.internal. (",
           "                2026022701 ; serial", "                3600       ; refresh",
           "                900        ; retry", "                1209600    ; expire",
           "                300 )      ; negative TTL",
           "        IN NS   ns1.hq.ykf.internal.", "        IN MX   10 mail.hq.ykf.internal.", "",
           "intranet IN CNAME web1.hq", "", "$ORIGIN hq.ykf.internal."]
    fwd += a_lines("hq")
    fwd += ["web1           IN A 10.20.99.45", "mail           IN CNAME web1"]
    fwd += ["", "; terminals and vessels live in their own include files", "$INCLUDE terminals.inc",
            "$INCLUDE vessels.inc", ""]
    write(os.path.join(root, "db.ykf.internal"), "\n".join(fwd) + "\n")
    # web1 is documented? -> it is: add it to the plan as Used (seen by neighbour later)
    term = ["; terminals (generated pools: dhcp-NNN names)", "$ORIGIN alv.ykf.internal."] + a_lines("alv")
    term += ["$GENERATE 100-180 dhcp-$ A 10.31.1.$", "", "$ORIGIN sko.ykf.internal."] + a_lines("sko")
    term += ["$GENERATE 100-170 dhcp-$ A 10.32.1.$", "", "$ORIGIN nes.ykf.internal."] + a_lines("nes")
    term += ["$GENERATE 100-180 dhcp-$ A 10.33.1.$"]
    write(os.path.join(root, "terminals.inc"), "\n".join(term) + "\n")
    ves = ["$ORIGIN lauvoy.ykf.internal."] + a_lines("lauvoy") + ["$ORIGIN breisund.ykf.internal.",
                                                                  "bro-pc1        IN A 10.42.0.30"]
    write(os.path.join(root, "vessels.inc"), "\n".join(ves) + "\n")

    def rev(zone_net, sites, extra=()):
        z = ipaddress.ip_network(zone_net)
        o = str(z.network_address).split(".")
        origin = "%s.%s.in-addr.arpa." % (o[1], o[0])
        lines = ["$TTL 3600", "$ORIGIN %s" % origin,
                 "@ IN SOA ns1.hq.ykf.internal. hostmaster.ykf.internal. ( 2026022701 3600 900 1209600 300 )",
                 "  IN NS ns1.hq.ykf.internal.", ""]
        for d in sorted([d for d in DEV if d["site"] in sites and d["ptr"] and
                         ipaddress.ip_address(d["ip"]) in z], key=lambda d: ipaddress.ip_address(d["ip"])):
            a, b, c, e = d["ip"].split(".")
            owner = "%s.%s" % (e, c)
            fq = "%s.%s.ykf.internal." % (d["host"].lower(), d["site"])
            if d["ptr"] == "relative":
                lines.append("%-8s IN PTR %s" % (owner, fq.rstrip(".")))
            elif d["ptr"].startswith("other:"):
                lines.append("%-8s IN PTR %s" % (owner, d["ptr"][6:]))
            else:
                lines.append("%-8s IN PTR %s" % (owner, fq))
        lines += list(extra)
        return "\n".join(lines) + "\n"

    write(os.path.join(root, "db.10.20"), rev("10.20.0.0/16", ("hq",), ["45.99    IN PTR web1.hq.ykf.internal."]))
    write(os.path.join(root, "db.10.31"), rev("10.31.0.0/16", ("alv",),
                                             ["$GENERATE 100-180 $.1 PTR dhcp-$.alv.ykf.internal."]))
    write(os.path.join(root, "db.10.32"), rev("10.32.0.0/16", ("sko",),
                                             ["$GENERATE 100-180 $.1 PTR dhcp-$.sko.ykf.internal."]))
    write(os.path.join(root, "db.10.33"), rev("10.33.0.0/16", ("nes",),
                                             ["$GENERATE 100-180 $.1 PTR dhcp-$.nes.ykf.internal."]))
    write(os.path.join(root, "db.10.41"), rev("10.41.0.0/16", ("lauvoy",)))


# ------------------------------------------------------------------ neighbour tables, MAC tables, SNMP walk
def neigh_header(host, when, own):
    return "# ip neigh show on %s, captured %s; own addresses: %s" % (host, when.isoformat(), " ".join(own))


OWN = {"hq": ("hq-fw1", ["10.20.99.1", "10.20.10.1", "10.20.20.1", "10.20.30.1"]),
       "alv": ("alv-fw1", ["10.31.1.1", "10.31.2.1", "10.31.3.1", "10.31.3.129", "10.31.4.1"]),
       "breisund": ("breisund-fw1", ["10.42.0.1", "10.42.1.1"])}


def neigh_text(site, vlan_if, devs=None, extra=(), when=None):
    lines = [neigh_header(OWN[site][0], when, OWN[site][1])] if when else []
    for d in sorted(devs if devs is not None else site_devs(site, lambda d: d["neigh"]),
                    key=lambda d: ipaddress.ip_address(d["ip"])):
        st = d["neigh"]
        dev_if = vlan_if(d["ip"])
        if st in ("FAILED", "INCOMPLETE"):
            lines.append("%s dev %s  %s" % (d["ip"], dev_if, st))
        else:
            m = d.get("neigh_mac") or d["mac"]
            lines.append("%s dev %s lladdr %s %s" % (d["ip"], dev_if, m, st))
    lines += list(extra)
    return "\n".join(lines) + "\n"


def vlan_if_hq(ip):
    return "vlan%s" % ip.split(".")[2]


def vlan_if_alv(ip):
    return {"1": "vlan101", "2": "vlan102", "3": "vlan103" if int(ip.split(".")[3]) < 128 else "vlan104",
            "4": "vlan105"}[ip.split(".")[2]]


MAC_HDR = ("          Mac Address Table\n-------------------------------------------\n\n"
           "Vlan    Mac Address       Type        Ports\n----    -----------       --------    -----\n")


def cisco_mac(m):
    h = m.replace(":", "")
    return "%s.%s.%s" % (h[0:4], h[4:8], h[8:12])


def mac_table_text(switch, entries, uplink):
    """entries: list of (vlan, mac, port). Adds CPU/static entries and uplink-learned MACs like a real dump."""
    lines = [" All    0100.0ccc.cccc    STATIC      CPU", " All    0100.0ccc.cccd    STATIC      CPU",
             " All    0180.c200.0000    STATIC      CPU"]
    for v, m, p in sorted(entries, key=lambda e: (e[0], e[1])):
        lines.append("%4d    %s    DYNAMIC     %s" % (v, cisco_mac(m), p))
    return (MAC_HDR + "\n".join(lines) + "\nTotal Mac Addresses for this criterion: %d\n" % len(lines))


def alv_mac_tables():
    tabs = {"alv-sw1": [], "alv-sw2": []}
    fw_mac = "00:1b:54:0a:31:01"
    for d in site_devs("alv", lambda d: d["port"] and d["mac"]):
        sw, port, vlan = d["port"]
        tabs[sw].append((vlan, d["mac"], port))
        other = "alv-sw2" if sw == "alv-sw1" else "alv-sw1"
        # the other switch learns the MAC on its uplink
        tabs[other].append((vlan, d["mac"], "Gi1/0/48" if other == "alv-sw1" else "Gi1/0/52"))
        if d.get("neigh_mac"):
            sw2, port2, vlan2 = d["dup_port"]
            tabs[sw2].append((vlan2, d["neigh_mac"], port2))
    # a MAC on two access ports at once (a small unmanaged switch looped back by the cleaners): ALV staff PC
    d = next(x for x in site_devs("alv") if x["ip"].startswith("10.31.3.") and x["port"] and x["mac"]
             and not x["mac"][1] in "26ae")
    tabs["alv-sw2"].append((103, d["mac"], "Gi1/0/41"))
    for sw in tabs:
        tabs[sw].append((101, fw_mac, "Po1" if sw == "alv-sw1" else "Gi1/0/52"))
    return tabs, d


def snmprec(switch_devs):
    """snmpsim .snmprec recorded walk of hq-core1: system, IF-MIB ifName, BRIDGE-MIB basePortIfIndex, Q-BRIDGE fdb."""
    recs = []

    def oid_key(o):
        return [int(x) for x in o.split(".")]
    recs.append(("1.3.6.1.2.1.1.1.0", "4", "Cisco IOS Software [Cupertino], Catalyst L3 Switch Software (CAT9K_IOSXE), Version 17.9.4a"))
    recs.append(("1.3.6.1.2.1.1.3.0", "67", "1520331245"))
    recs.append(("1.3.6.1.2.1.1.5.0", "4", "hq-core1"))
    recs.append(("1.3.6.1.2.1.1.6.0", "4", "Hovedkontor serverrom"))
    ports = {}
    # ifIndex numbering like a 4-member stack: Gi{m}/0/{p} -> ifIndex 8 + (m-1)*56 + p ; Po1 -> 1001
    def ifindex(p):
        if p.startswith("Po"):
            return 1000 + int(p[2:])
        m, _, q = p[2:].split("/")
        return 8 + (int(m) - 1) * 56 + int(q)
    all_ports = set()
    for d in switch_devs:
        all_ports.add(d["port"][1])
    all_ports.add("Po1")
    for m in range(1, 5):
        for q in (1, 2, 47, 48):
            all_ports.add("Gi%d/0/%d" % (m, q))
    bp = {}
    for i, p in enumerate(sorted(all_ports, key=ifindex), start=1):
        bp[p] = i
    for p in sorted(all_ports, key=ifindex):
        recs.append(("1.3.6.1.2.1.17.1.4.1.2.%d" % bp[p], "2", str(ifindex(p))))
    for p in sorted(all_ports, key=ifindex):
        recs.append(("1.3.6.1.2.1.31.1.1.1.1.%d" % ifindex(p), "4", p))
    fdb = []
    for d in switch_devs:
        sw, p, vlan = d["port"]
        mo = ".".join(str(int(x, 16)) for x in d["mac"].split(":"))
        fdb.append(("1.3.6.1.2.1.17.7.1.2.2.1.2.%d.%s" % (vlan, mo), "2", str(bp[p])))
    fw = "00:1b:54:0a:20:01"
    for vlan in (10, 20, 30, 99):
        mo = ".".join(str(int(x, 16)) for x in fw.split(":"))
        fdb.append(("1.3.6.1.2.1.17.7.1.2.2.1.2.%d.%s" % (vlan, mo), "2", str(bp["Po1"])))
    recs += fdb
    recs.sort(key=lambda r: oid_key(r[0]))
    return "".join("%s|%s|%s\n" % r for r in recs), bp


# ------------------------------------------------------------------ IPv6 pilot (s5)
V6_STAFF = ipaddress.ip_network("2001:db8:4f20:10::/64")
V6_MGMT = ipaddress.ip_network("2001:db8:4f20:99::/64")


def eui64(m, net):
    b = bytearray(bytes.fromhex(m.replace(":", "")))
    b[0] ^= 0x02
    iid = bytes(b[:3]) + b"\xff\xfe" + bytes(b[3:])
    return ipaddress.ip_address(int(net.network_address) | int.from_bytes(iid, "big"))


def link_local(m):
    return eui64(m, ipaddress.ip_network("fe80::/64"))


def expanded(a):
    return a.exploded


def upper(a):
    return str(a).upper()


def zeros_spelt(a):
    # 2001:db8:4f20:10:0:0:0:1a7 style: no :: compression
    return ":".join("%x" % int(g, 16) for g in a.exploded.split(":"))


def write_v6(root, dns_root, ipam_root, T, rng):
    """HQ IPv6 pilot exports. Returns facts for the reference's sanity asserts."""
    staff = [d for d in site_devs("hq", lambda d: d["ip"].startswith("10.20.10.") and d["lease"])]
    facts = {}
    lease_rows = []
    neigh = []
    wifi = []
    aaaa = []
    plan_rows = []
    hdr6 = ("address,duid,valid_lifetime,expire,subnet_id,pref_lifetime,lease_type,iaid,prefix_len,fqdn_fwd,"
            "fqdn_rev,hostname,hwaddr,state,user_context,hwtype,hwaddr_source")
    k = 0x1000
    dhcp6, slaac, privacy, duid_en = [], [], [], []
    for n, d in enumerate(staff):
        if d["mac"][1] in "26ae":       # phones with private MACs: SLAAC with privacy (random) addresses
            privacy.append(d)
        elif n % 7 == 3:
            slaac.append(d)              # Linux laptops: SLAAC EUI-64
        else:
            dhcp6.append(d)
    for i, d in enumerate(dhcp6):
        addr = ipaddress.ip_address(int(V6_STAFF.network_address) + k + 0x10 * i + 7)
        d["v6"] = addr
        if i in (4, 11, 17):            # Windows DUID-EN (no MAC inside), hwaddr column empty
            duid = "00:02:00:00:01:37:" + ":".join("%02x" % rng.randrange(256) for _ in range(10))
            hw = ""
            duid_en.append(d)
        else:
            t = 0x2f3a0000 + rng.randrange(1 << 16)
            duid = "00:01:00:01:" + ":".join("%02x" % x for x in t.to_bytes(4, "big")) + ":" + d["mac"]
            hw = d["mac"] if i % 2 else ""
        cl = T - dt.timedelta(seconds=rng.randrange(300, 3000))
        lease_rows.append(",".join(str(x) for x in [
            addr, duid, 3600, epoch(cl) + 3600, 1, 1800, 0, 0x10000 + i, 128, 0, 0, "", hw, 0, "",
            1 if hw else 0, 4 if hw else 0]))
    # one DUID-LL (type 3) client and one expired lease
    d = slaac[0]
    slaac_ll = d
    addr = ipaddress.ip_address(int(V6_STAFF.network_address) + 0x1f00 + 0x21)
    dhcp6.append(d)
    d["v6_extra"] = addr
    lease_rows.append(",".join(str(x) for x in [
        addr, "00:03:00:01:" + d["mac"], 3600, epoch(T - dt.timedelta(minutes=20)) + 3600, 1, 1800, 0, 7, 128, 0, 0,
        "", "", 0, "", 0, 0]))
    gone = ipaddress.ip_address(int(V6_STAFF.network_address) + 0x1e00 + 0x99)
    lease_rows.append(",".join(str(x) for x in [
        gone, "00:01:00:01:2f:3a:11:22:" + mac("dell"), 3600, epoch(T - dt.timedelta(hours=3)), 1, 1800, 0, 9, 128,
        0, 0, "", "", 0, "", 0, 0]))
    facts["expired_v6"] = str(gone)
    for d in slaac:
        d["v6_slaac"] = eui64(d["mac"], V6_STAFF)
    for d in privacy:
        d["v6_priv"] = ipaddress.ip_address(int(V6_STAFF.network_address) | rng.getrandbits(64) & ~(1 << 57))
    # neighbour table on hq-fw1 (ip -6 neigh): global + link-local entries
    for d in staff:
        dev_if = "vlan10"
        for key in ("v6", "v6_slaac", "v6_priv", "v6_extra"):
            if key in d:
                if d in duid_en and d is duid_en[2]:
                    continue             # the third DUID-EN client never shows up in the neighbour table
                neigh.append("%s dev %s lladdr %s %s" % (d[key], dev_if, d["mac"], "STALE" if rng.random() < .7 else "REACHABLE"))
        if d in slaac or d in privacy or rng.random() < 0.3:
            neigh.append("%s dev %s lladdr %s STALE" % (link_local(d["mac"]), dev_if, d["mac"]))
    gw = "00:1b:54:0a:20:01"
    neigh.append("fe80::1 dev vlan10 lladdr %s router REACHABLE" % gw)
    neigh.append("fe80::1 dev vlan99 lladdr %s router REACHABLE" % gw)
    # mgmt: switches SLAAC EUI-64
    mg = [d for d in site_devs("hq", lambda d: d["ip"].startswith("10.20.99.") and d["host"].startswith("sw-"))]
    for d in mg:
        d["v6_mgmt"] = eui64(d["mac"], V6_MGMT)
        neigh.append("%s dev vlan99 lladdr %s REACHABLE" % (d["v6_mgmt"], d["mac"]))
    ups = next(d for d in site_devs("hq") if d["host"] == "ups1")
    ups["v6_mgmt"] = ipaddress.ip_address("2001:db8:4f20:99::41")
    neigh.append("2001:db8:4f20:99::41 dev vlan99 lladdr %s STALE" % ups["mac"])
    neigh.append("2001:db8:4f20:99::77 dev vlan99  FAILED")
    pi = fixed_mac("b8:27:eb:5d:10:7c")
    pi6 = eui64(pi, V6_STAFF)
    neigh.append("%s dev vlan10 lladdr %s STALE" % (pi6, pi))
    facts["unknown_pi"] = (pi, str(pi6))
    neigh.sort(key=lambda s: (s.split()[2], ipaddress.ip_address(s.split()[0])))
    neigh.insert(0, "# ip -6 neigh show on hq-fw1, captured %s; own addresses: 2001:db8:4f20:10::1 "
                    "2001:db8:4f20:99::1 fe80::1" % (T + dt.timedelta(seconds=7)).isoformat())
    # Wi-Fi controller client list: IPv4 shown as IPv4-mapped IPv6 (dual-stack socket), IPv6 in mixed forms
    wl = ["Client MAC,IPv4 Address,IPv6 Addresses,User,AP Name,SSID,VLAN,Last Seen"]
    wifi_devs = [d for d in staff if d.get("wifi")]
    for i, d in enumerate(wifi_devs):
        v6s = []
        for key in ("v6", "v6_slaac", "v6_priv"):
            if key in d:
                a = d[key]
                v6s.append([upper(a), expanded(a), str(a)][i % 3])
        if rng.random() < 0.5:
            v6s.append(str(link_local(d["mac"])).upper() + "%wlan0")
        wl.append(csv_line([d["mac"].upper(), "::ffff:" + d["ip"], " ".join(v6s), "", "ap0%d" % (1 + i % 4),
                            "YKF-Ansatt", 10, (T - dt.timedelta(minutes=rng.randrange(1, 50))).strftime("%d/%m/%Y %H:%M:%S")]))
    # a laptop with a hand-set static IPv4 outside the pool, only visible to the Wi-Fi controller
    lone = mac("lenovo")
    DEV.append(dict(site="hq", ip="10.20.10.66", mac=lone, host="", kind="static", plan=None, lease=False,
                    neigh=None, a=False, ptr=None, port=None, wifi_only=True))
    wl.append(csv_line([lone.upper(), "::ffff:10.20.10.66", "", "", "ap02", "YKF-Ansatt", 10,
                        (T - dt.timedelta(minutes=9)).strftime("%d/%m/%Y %H:%M:%S")]))
    facts["wifi_only_v4"] = "10.20.10.66"
    # DNS: pilot zone with AAAA in assorted spellings, and the ip6.arpa zone
    z = ["$TTL 3600", "$ORIGIN ipv6.ykf.internal.",
         "@ IN SOA ns1.hq.ykf.internal. hostmaster.ykf.internal. ( 2026030101 3600 900 1209600 300 )",
         "  IN NS ns1.hq.ykf.internal.", ""]
    rz = ["$TTL 3600", "$ORIGIN 0.2.f.4.8.b.d.0.1.0.0.2.ip6.arpa.",
          "@ IN SOA ns1.hq.ykf.internal. hostmaster.ykf.internal. ( 2026030101 3600 900 1209600 300 )",
          "  IN NS ns1.hq.ykf.internal.", ""]
    forms = [upper, expanded, zeros_spelt, str]
    named = []
    for i, d in enumerate([x for x in dhcp6 if "v6" in x][:14]):
        named.append((d["host"].lower() if d["host"] != "iPhone" else "pc-v6-%d" % i, d["v6"]))
    for d in mg:
        named.append((d["host"], d["v6_mgmt"]))
    named.append(("ups1", ups["v6_mgmt"]))
    named.append(("gw-staff", ipaddress.ip_address("2001:db8:4f20:10::1")))
    named.append(("gw-mgmt", ipaddress.ip_address("2001:db8:4f20:99::1")))
    orphan6 = ipaddress.ip_address("2001:db8:4f20:10::bad:1")
    named.append(("testpc-ipv6", orphan6))      # a test box from the pilot that is gone -> dns-orphan (v6)
    facts["orphan6"] = str(orphan6)
    nameset = []
    for i, (h, a) in enumerate(named):
        z.append("%-16s IN AAAA %s" % (h, forms[i % 4](a)))
        nameset.append((h, a))
    for i, (h, a) in enumerate(nameset):
        if h in ("ups1",):
            continue                             # no PTR -> missing-ptr (v6)
        nib = ".".join(reversed(a.exploded.replace(":", "")))
        owner = nib[: -len("0.2.f.4.8.b.d.0.1.0.0.2") - 1]
        rz.append("%s IN PTR %s.ipv6.ykf.internal." % (owner, h))
    write(os.path.join(dns_root, "db.ipv6.ykf.internal"), "\n".join(z) + "\n")
    write(os.path.join(dns_root, "db.2001-db8-4f20.ip6.arpa"), "\n".join(rz) + "\n")
    # plan (phpIPAM v6 subnets + a few documented v6 addresses in the spellings people typed)
    gwa = ipaddress.ip_address("2001:db8:4f20:10::1")
    plan_rows.append(["Hovedkontor", "2001:db8:4f20:10::/64", "2001:DB8:4F20:10::1", "gw-staff.ipv6.ykf.internal",
                      "Gateway staff (HSRP)", "", "IT", "fw1", "", "Used", "0000-00-00 00:00:00", ""])
    plan_rows.append(["Hovedkontor", "2001:db8:4f20:10::/64", "fe80::1%vlan10", "", "Link-local gateway", "", "IT",
                      "fw1", "", "Used", "0000-00-00 00:00:00", "same on every VLAN"])
    plan_rows.append(["Hovedkontor", "2001:db8:4f20:99::/64", "2001:0db8:4f20:0099:0000:0000:0000:0001",
                      "gw-mgmt.ipv6.ykf.internal", "Gateway mgmt", "", "IT", "fw1", "", "Used",
                      "0000-00-00 00:00:00", ""])
    plan_rows.append(["Hovedkontor", "2001:db8:4f20:99::/64", "2001:db8:4f20:99:0:0:0:41", "ups1.ipv6.ykf.internal",
                      "UPS serverrom", "", "IT", "", "", "Used", "0000-00-00 00:00:00", ""])
    for d in mg:
        plan_rows.append(["Hovedkontor", "2001:db8:4f20:99::/64", upper(d["v6_mgmt"]), d["host"] + ".ipv6.ykf.internal",
                          "SLAAC", "", "IT", d["host"], "", "Used", "0000-00-00 00:00:00", ""])
    sub = ["Section,Subnet,Mask,Description,VLAN,Location,DHCP range,Master subnet"]
    for s in V6_SUBNETS:
        net = ipaddress.ip_network(s[2])
        sub.append(csv_line([s[1], str(net.network_address), str(net.prefixlen), s[3], s[4], s[5], s[6], ""]))
    addr = ["Section,Subnet,IP address,Hostname,Description,MAC address,Owner,Device,Port,Tag,Last seen,Note"]
    addr += [csv_line(r) for r in plan_rows]
    write(os.path.join(ipam_root, "phpipam_subnets_v6.csv"), "﻿" + "\r\n".join(sub) + "\r\n", newline="")
    write(os.path.join(ipam_root, "phpipam_addresses_v6.csv"), "﻿" + "\r\n".join(addr) + "\r\n", newline="")
    write(os.path.join(root, "kea-leases6.csv"), hdr6 + "\n" + "\n".join(lease_rows) + "\n")
    write(os.path.join(root, "ip6-neigh.txt"), "\n".join(neigh) + "\n")
    write(os.path.join(root, "wlc-clients.csv"), "\r\n".join(wl) + "\r\n", newline="")
    facts.update(duid_en_unseen=str(duid_en[2]["v6"]), duid_en_seen=[str(d["v6"]) for d in duid_en[:2]],
                 slaac=[(d["mac"], str(d["v6_slaac"])) for d in slaac], duid_ll=(slaac_ll["mac"], str(slaac_ll["v6_extra"])),
                 privacy=[(d["mac"], str(d["v6_priv"])) for d in privacy])
    return facts


# ------------------------------------------------------------------ history (s7): 28 nights
NIGHTS = [dt.date(2026, 3, 3) + dt.timedelta(days=i) for i in range(28)]
LAUVOY_GAP = {dt.date(2026, 3, 12) + dt.timedelta(days=i) for i in range(7)}   # at the yard: no exports


def history_schedule():
    """Per (site, night) -> list of (ip, mac, host, via) present. Planted stories are fixed; the rest are steady."""
    plans = {}
    hq_dyn = [d for d in site_devs("hq", lambda d: d["kind"] == "dynamic" and d["ip"].startswith("10.20.10."))]
    stories = {}
    # a visiting consultant's laptop: 9 -> 17 March
    cons = dict(ip=free("10.20.10", 133, 199), mac=fixed_mac("d4:81:d7:c0:ff:33"), host="pc-konsulent", site="hq")
    stories["consultant"] = (cons, [n for n in NIGHTS if dt.date(2026, 3, 9) <= n <= dt.date(2026, 3, 17)])
    # a new NAS that appeared on 24 March (undocumented, outside the pool)
    nas = dict(ip="10.20.30.52", mac=fixed_mac("00:11:32:5a:30:52"), host="nas-marked", site="hq")
    stories["new_nas"] = (nas, [n for n in NIGHTS if n >= dt.date(2026, 3, 24)])
    # printer prn-02 (10.20.30.22) died on 10 March: last seen 10 March -> Offline in the s10 export
    # printer prn-07 (10.20.30.27) last seen 20 March -> only 10 nights unseen: stays Used
    # ALV gate-06 renumbered from 10.31.1.36 to 10.31.1.46 on 16 March (same MAC)
    # a flapping card reader at ALV: every other night
    flap = dict(ip="10.31.1.48", mac=fixed_mac("54:7f:54:0f:1a:48"), host="kortleser-48", site="alv")
    stories["flap"] = (flap, [n for i, n in enumerate(NIGHTS) if i % 2 == 0])
    # the 10.20.30.31 printer: the plan's MAC never seen, the new MAC seen every night -> s10 updates the MAC
    # the 10.31.1.38 duplicate: the service laptop only seen 3-8 March (not the last 7 nights) -> no MAC update
    return stories


def write_history(root, rng):
    stories = history_schedule()
    out_files = 0
    hq_static = site_devs("hq", lambda d: d["kind"] in ("static", "reserved") and d.get("mac") and not d.get("wifi_only"))
    for night in NIGHTS:
        for site in ("hq", "alv", "lauvoy"):
            if site == "lauvoy" and night in LAUVOY_GAP:
                continue
            # 00:30 Oslo time: still CET on 29 March (the clocks go forward at 02:00), CEST from the 30th
            capt = dt.datetime(night.year, night.month, night.day, 0, 30, {"hq": 5, "alv": 8, "lauvoy": 11}[site],
                               tzinfo=CEST if night >= dt.date(2026, 3, 30) else CET)
            folder = os.path.join(root, night.isoformat(), site)
            present = []
            for d in site_devs(site, lambda d: d["mac"] and (d["lease"] or d["neigh"])):
                if d.get("wifi_only"):
                    continue
                ip = d["ip"]
                if site == "hq" and ip == "10.20.30.22" and night > dt.date(2026, 3, 10):
                    continue
                if site == "hq" and ip == "10.20.30.27" and night > dt.date(2026, 3, 20):
                    continue
                if site == "alv" and ip == "10.31.1.36" and night >= dt.date(2026, 3, 16):
                    ip = "10.31.1.46"
                if site == "alv" and ip == "10.31.1.38" and night > dt.date(2026, 3, 8):
                    d2 = dict(d)
                    d2.pop("neigh_mac", None)
                    present.append(d2)
                    continue
                if d["kind"] == "dynamic" and rng.random() < 0.12:
                    continue   # dynamic clients come and go
                dd = dict(d)
                dd["ip"] = ip
                present.append(dd)
            for key, (s, nights) in stories.items():
                if s["site"] == site and night in nights:
                    present.append(dict(site=site, ip=s["ip"], mac=s["mac"], host=s["host"], kind="story",
                                        lease=key == "consultant", neigh="STALE", plan=None))
            if site in ("hq", "alv"):
                T = capt
                rows = []
                for d in present:
                    if not d.get("lease"):
                        continue
                    c, sid = kea_subnet(d["ip"])
                    valid = VALID[d["ip"].rsplit(".", 1)[0]]
                    cl = T - dt.timedelta(seconds=rng.randrange(60, valid // 2))
                    host = d["host"] if d["kind"] in ("dynamic", "story") else d["host"].lower() + ".%s.ykf.internal" % site
                    rows.append(dict(address=d["ip"], hwaddr=d["mac"], client_id="01:" + d["mac"],
                                     valid_lifetime=valid, expire=epoch(cl) + valid, subnet_id=sid, fqdn_fwd=0,
                                     fqdn_rev=0, hostname=host, state=0, user_context=""))
                rows.sort(key=lambda r: r["expire"])
                write(os.path.join(folder, "kea-leases4.csv"), kea_text(rows))
                ndevs = [dict(d, neigh=d.get("neigh") or "STALE") for d in present if d.get("neigh") or d["kind"] == "story"]
                write(os.path.join(folder, "ip-neigh.txt"),
                      neigh_text(site, vlan_if_hq if site == "hq" else vlan_if_alv, devs=ndevs,
                                 when=capt + dt.timedelta(seconds=4)))
                files = ["kea-leases4.csv", "ip-neigh.txt"]
            else:
                blocks = []
                for d in present:
                    if not d.get("lease"):
                        continue
                    st = capt - dt.timedelta(seconds=rng.randrange(120, 40000))
                    en = None if d["ip"] == "10.41.0.30" else st + dt.timedelta(seconds=86400)
                    blocks.append((st, dhcpd_block(d["ip"], d["mac"], d["host"], st, en, "active")))
                blocks.sort(key=lambda b: b[0])
                write(os.path.join(folder, "dhcpd.leases"), LEASE_HDR + "\n".join(b for _, b in blocks) + "\n")
                files = ["dhcpd.leases"]
            write(os.path.join(folder, "MANIFEST.txt"),
                  manifest_txt(site, {"hq": "hq-dhcp1", "alv": "alv-dhcp1", "lauvoy": "lauvoy-bro1"}[site], capt, files))
            out_files += len(files) + 1
    return out_files


# ------------------------------------------------------------------ s8: Sundbåt (Windows DHCP) and Kea 2.6
def sundbat_world():
    devs = []
    kai = ipaddress.ip_network("10.50.1.0/24")
    for o, h in ((10, "SB-DC01"), (11, "SB-FIL01"), (20, "SB-PRN01")):
        devs.append(dict(site="sbkai", ip="10.50.1.%d" % o, mac=mac("dell" if o < 20 else "hp"), host=h,
                         kind="static", plan=plan("Used", desc="Sundbåt " + h), lease=False, neigh=None, a=False,
                         ptr=None, port=None))
    for n, o in enumerate(sorted(R.sample(range(50, 151), 31))):
        devs.append(dict(site="sbkai", ip="10.50.1.%d" % o, mac=mac("lenovo"), host="SB-PC%02d.sundbat.local" % n,
                         kind="dynamic", plan=None, lease=True, neigh=None, a=False, ptr=None, port=None))
    # reservations: one active (documented), one inactive (documented, device gone -> stale-reservation)
    devs.append(dict(site="sbkai", ip="10.50.1.30", mac=mac("zebra"), host="SB-ETIKETT.sundbat.local",
                     kind="reserved", plan=plan("Reserved", desc="Etikettskriver"), lease=True, neigh=None, a=False,
                     ptr=None, port=None, res="active"))
    devs.append(dict(site="sbkai", ip="10.50.1.31", mac=fixed_mac("00:07:4d:31:00:31"), host="SB-ETIKETT2.sundbat.local",
                     kind="ghost", plan=plan("Reserved", desc="Etikettskriver 2"), lease=False, neigh=None, a=False,
                     ptr=None, port=None, res="inactive"))
    # verksted (MMC export, nb-NO)
    for n, o in enumerate(sorted(R.sample(range(100, 201), 18))):
        devs.append(dict(site="sbverk", ip="10.51.1.%d" % o, mac=mac("lenovo" if n % 2 else "dell"),
                         host="VERK-PC%02d.sundbat.local" % n, kind="dynamic", plan=None, lease=True, neigh=None,
                         a=False, ptr=None, port=None))
    devs.append(dict(site="sbverk", ip="10.51.1.40", mac=mac("siemens"), host="VERK-PLC.sundbat.local",
                     kind="reserved", plan=None, lease=True, neigh=None, a=False, ptr=None, port=None,
                     res="active"))     # reservation nobody documented -> undocumented
    devs.append(dict(site="sbverk", ip="10.51.1.177", mac=None, host="BAD_ADDRESS", kind="bad", plan=None,
                     lease=True, neigh=None, a=False, ptr=None, port=None))                 # conflict -> declined
    return devs


def write_windows(root_kai, root_verk, ipam_root, T):
    devs = sundbat_world()
    DEV.extend(devs)
    # PowerShell: Get-DhcpServerv4Scope | Get-DhcpServerv4Lease | Export-Csv -NoTypeInformation:$false (PS 5.1)
    cols = ["IPAddress", "ScopeId", "AllocatedIPAddress", "AddressState", "ClientId", "ClientType", "Description",
            "DnsRegistration", "DnsRR", "HostName", "LeaseExpiryTime", "NapCapable", "NapStatus", "PolicyName",
            "ProbationEnds", "ServerIP", "PSComputerName"]
    lines = ["#TYPE Microsoft.Management.Infrastructure.CimInstance#root/Microsoft/Windows/DHCP/DhcpServerv4Lease",
             ",".join('"%s"' % c for c in cols)]

    def us_time(d):
        d = d.astimezone(CET)
        h = d.hour % 12 or 12
        return "%d/%d/%d %d:%02d:%02d %s" % (d.month, d.day, d.year, h, d.minute, d.second, "AM" if d.hour < 12 else "PM")
    for d in [x for x in devs if x["site"] == "sbkai" and (x["lease"] or x.get("res"))]:
        if d.get("res") == "active":
            state, exp = "ActiveReservation", ""
        elif d.get("res") == "inactive":
            state, exp = "InactiveReservation", ""
        else:
            state, exp = "Active", us_time(T + dt.timedelta(hours=R.randrange(1, 190)))
        vals = [d["ip"], "10.50.1.0", d["ip"], state, "-".join(d["mac"].split(":")), "Dhcp", "", "NoRegistration", "",
                d["host"], exp, "False", "FullAccess", "", "", "10.50.1.10", "SB-DC01"]
        lines.append(",".join('"%s"' % v for v in vals))
    # an expired lease still listed (AddressState Expired), and a declined one
    m = mac("lenovo")
    lines.append(",".join('"%s"' % v for v in ["10.50.1.149", "10.50.1.0", "10.50.1.149", "Expired", "-".join(m.split(":")),
                                                "Dhcp", "", "NoRegistration", "", "SB-PC99.sundbat.local",
                                                us_time(T - dt.timedelta(hours=5)), "False", "FullAccess", "", "",
                                                "10.50.1.10", "SB-DC01"]))
    write(os.path.join(root_kai, "DhcpServerv4Lease.csv"), "\r\n".join(lines) + "\r\n", newline="")
    write(os.path.join(root_kai, "MANIFEST.txt"), manifest_txt("sbkai", "SB-DC01", T, ["DhcpServerv4Lease.csv"]))
    # MMC "Export List..." from the DHCP console: Unicode text, tab separated, nb-NO dates
    hdr = ["Klientens IP-adresse", "Navn", "Leieavtalen utløper", "Type", "Unik ID", "Beskrivelse",
           "Nettverkstilgangsbeskyttelse", "Utløp av prøvetid", "Filter"]
    rows = ["\t".join(hdr)]
    for d in [x for x in devs if x["site"] == "sbverk"]:
        if d["kind"] == "bad":
            rows.append("\t".join([d["ip"], "BAD_ADDRESS", (T + dt.timedelta(hours=40)).astimezone(CET).strftime("%d.%m.%Y %H:%M:%S"),
                                   "DHCP", "%08x" % int(ipaddress.ip_address(d["ip"])), "Konflikt oppdaget",
                                   "Full tilgang", "I/T", "Ingen"]))
        elif d.get("res"):
            rows.append("\t".join([d["ip"], d["host"], "Reservasjon (aktiv)", "DHCP", d["mac"].replace(":", "-"),
                                   "PLS sveisecelle", "Full tilgang", "I/T", "Ingen"]))
        else:
            rows.append("\t".join([d["ip"], d["host"],
                                   (T + dt.timedelta(hours=R.randrange(1, 190))).astimezone(CET).strftime("%d.%m.%Y %H:%M:%S"),
                                   "DHCP", d["mac"].replace(":", ""), "", "Full tilgang", "I/T", "Ingen"]))
    data = ("﻿" + "\r\n".join(rows) + "\r\n").encode("utf-16-le")
    os.makedirs(root_verk, exist_ok=True)
    with open(os.path.join(root_verk, "AddressLeases.txt"), "wb") as f:
        f.write(data)
    write(os.path.join(root_verk, "MANIFEST.txt"), manifest_txt("sbverk", "SB-VERK-DC", T, ["AddressLeases.txt"]))
    # their plan, typed into phpIPAM last week and exported (same export format)
    write_plan(ipam_root, SUNDBAT_SUBNETS, [d for d in devs if d["plan"]], tagfile="")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    base = os.path.abspath(a.out)
    S = os.path.join(base, "samples", "netdata")
    CI = os.path.join(base, "check_inputs")
    # generated paths only: notes/, tools/, the import template and READMEs in samples are hand-written
    for p in ["exports", "incoming", "history", "dns", "snmp", "switches/nightly/2026-04-14", "ipam/sundbat"]:
        if os.path.isdir(os.path.join(S, p)):
            shutil.rmtree(os.path.join(S, p))
    for f in ("phpipam_subnets.csv", "phpipam_addresses.csv", "phpipam_subnets_v6.csv", "phpipam_addresses_v6.csv"):
        if os.path.exists(os.path.join(S, "ipam", f)):
            os.remove(os.path.join(S, "ipam", f))
    rng = random.Random(SEED + 1)

    # s1: plan + Kea (HQ, ALV)
    dhcp_hosts = {"hq": "hq-dhcp1", "alv": "alv-dhcp1", "sko": "sko-dhcp1", "nes": "nes-dhcp1",
                  "lauvoy": "lauvoy-bro1", "breisund": "breisund-bro1"}
    for site in ("hq", "alv"):
        files = write_kea(os.path.join(S, "exports", site), site, CAPT[site], rng)
        write(os.path.join(S, "exports", site, "MANIFEST.txt"), manifest_txt(site, dhcp_hosts[site], CAPT[site], files))
    # s2: dhcpd (SKO, NES, Lauvøy) + zones
    for site in ("sko", "nes", "lauvoy"):
        write_dhcpd(os.path.join(S, "exports", site), site, CAPT[site], rng)
        write(os.path.join(S, "exports", site, "MANIFEST.txt"),
              manifest_txt(site, dhcp_hosts[site], CAPT[site], ["dhcpd.leases"]))
    write_zones(os.path.join(S, "dns"))
    # plan: written after the dhcpd writers so late-added devices are known (none of them are in the plan)
    web1 = dict(site="hq", ip="10.20.99.45", mac=mac("dell"), host="web1", kind="static",
                plan=plan("Used", desc="Intranett", owner="IT", device="web1"), lease=False, neigh="REACHABLE",
                a=False, ptr=None, port=("hq-core1", "Gi1/0/30", 99))
    DEV.append(web1)
    stale_ptr_dev = None
    write_plan(os.path.join(S, "ipam"), SUBNETS, [d for d in DEV if d["plan"]],
               extra_rows=[["Terminaler", "10.31.1.0/24", "10.31.1.26", "reserve-skanner.alv.ykf.internal",
                            "Reserve håndskanner", "", "", "", "", "Offline", "0000-00-00 00:00:00", "keep"]])
    # s4: neighbour tables (HQ fw, ALV fw), ALV switch dumps, HQ core SNMP walk
    hq_extra = ["10.20.99.77 dev vlan99  INCOMPLETE"]
    write(os.path.join(S, "exports", "hq", "ip-neigh.txt"), neigh_text("hq", vlan_if_hq, extra=hq_extra,
                                                                         when=CAPT["hq"] + dt.timedelta(seconds=6)))
    write(os.path.join(S, "exports", "alv", "ip-neigh.txt"), neigh_text("alv", vlan_if_alv,
                                                                           when=CAPT["alv"] + dt.timedelta(seconds=3)))
    tabs, loopdev = alv_mac_tables()
    for sw, ent in tabs.items():
        write(os.path.join(S, "exports", "alv", "%s_mac-address-table.txt" % sw),
              mac_table_text(sw, ent, None))
    hq_port_devs = site_devs("hq", lambda d: d["port"] and d["mac"])
    rec, bp = snmprec(hq_port_devs)
    write(os.path.join(S, "snmp", "hq-core1.snmprec"), rec)
    # s5: IPv6 pilot
    facts6 = write_v6(os.path.join(S, "exports", "hq-v6"), os.path.join(S, "dns"), os.path.join(S, "ipam"),
                      CAPT["hq"], rng)
    write(os.path.join(S, "exports", "hq-v6", "MANIFEST.txt"),
          manifest_txt("hq", "hq-fw1 + hq-dhcp1 + hq-wlc1", CAPT["hq"], ["kea-leases6.csv", "ip6-neigh.txt", "wlc-clients.csv"]))
    # s6: MF Breisund back from refit: dhcpd + neighbour table
    br = [("10.42.0.30", "advantech", "bro-pc1"), ("10.42.0.31", "advantech", "ecdis-1")]
    for ip, v, h in br:
        DEV.append(dict(site="breisund", ip=ip, mac=mac(v), host=h, kind="static", plan=None, lease=False,
                        neigh="REACHABLE", a=h == "bro-pc1", ptr=None, port=None))
    for n, o in enumerate(sorted(R.sample(range(100, 201), 14))):
        DEV.append(dict(site="breisund", ip="10.42.0.%d" % o, mac=mac("lenovo", private=n % 2 == 0), host="crew-%02d" % n,
                        kind="dynamic", plan=None, lease=True, neigh="STALE", a=False, ptr=None, port=None))
    for n, o in enumerate(sorted(R.sample(range(100, 151), 6))):
        DEV.append(dict(site="breisund", ip="10.42.1.%d" % o, mac=mac("ingenico"), host="kiosk-br-%02d" % n,
                        kind="dynamic", plan=None, lease=True, neigh="STALE", a=False, ptr=None, port=None))
    DEV.append(dict(site="breisund", ip="10.42.0.60", mac=mac("rpi"), host="", kind="static", plan=None, lease=False,
                    neigh="REACHABLE", a=False, ptr=None, port=None))   # the yard left a Raspberry Pi -> undocumented
    write_dhcpd(os.path.join(S, "exports", "breisund"), "breisund", CAPT["breisund"], rng)
    write(os.path.join(S, "exports", "breisund", "ip-neigh.txt"),
          neigh_text("breisund", lambda ip: "eth1.%s" % ("10" if ip.split(".")[2] == "0" else "20"),
                     when=CAPT["breisund"] + dt.timedelta(seconds=2)))
    write(os.path.join(S, "exports", "breisund", "MANIFEST.txt"),
          manifest_txt("breisund", "breisund-bro1", CAPT["breisund"], ["dhcpd.leases", "ip-neigh.txt"]))
    # s7: history
    write_history(os.path.join(S, "history"), random.Random(SEED + 7))
    # s8: Sundbåt + ALV on Kea 2.6
    T8 = dt.datetime(2026, 4, 7, 6, 2, 10, tzinfo=CEST)
    write_windows(os.path.join(S, "exports", "sundbat-kai"), os.path.join(S, "exports", "sundbat-verk"),
                  os.path.join(S, "ipam", "sundbat"), T8)
    T8a = dt.datetime(2026, 4, 7, 6, 0, 39, tzinfo=CEST)
    rng26 = random.Random(SEED + 26)
    files = write_kea(os.path.join(S, "incoming", "alv-kea26"), "alv", T8a, rng26, layout26=True, split_old=False)
    write(os.path.join(S, "incoming", "alv-kea26", "MANIFEST.txt"), manifest_txt("alv", "alv-dhcp1", T8a, files))
    # s9: nightly switch dumps for HQ (the switch team's job replaces SNMP polling)
    night = os.path.join(S, "switches", "nightly", "2026-04-14")
    acc = {"hq-acc1": [], "hq-acc2": [], "hq-core1": []}
    for d in hq_port_devs:
        sw, p, vlan = d["port"]
        if d["ip"].startswith("10.20.99."):
            acc["hq-core1"].append((vlan, d["mac"], p))
            continue
        target = "hq-acc2" if d["ip"].startswith("10.20.30.") else "hq-acc1"
        m_, _, q = p[2:].split("/")
        acc[target].append((vlan, d["mac"], "Gi1/0/%s" % q))
        acc["hq-core1"].append((vlan, d["mac"], "Te1/1/1" if target == "hq-acc1" else "Te1/1/2"))
        other = "hq-acc2" if target == "hq-acc1" else "hq-acc1"
        acc[other].append((vlan, d["mac"], "Te1/1/1"))
    for sw, ent in acc.items():
        write(os.path.join(night, "%s.txt" % sw), mac_table_text(sw, ent, None))
    return dict(facts6=facts6, loopdev=loopdev, bp=bp)


if __name__ == "__main__":
    main()
