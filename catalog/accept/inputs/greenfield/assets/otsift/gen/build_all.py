#!/usr/bin/env python3
"""otsift asset generator (stdlib only, deterministic).

Writes the persona's captures (pcapng / pcap), point lists, switching orders (typed sheets and the planning
office's order language), notes, the hidden hostile corpus (check_inputs/) and truth/otsift.json.

    python3 -I gen/build_all.py          # everything committed (a few MB)
    python3 -I gen/build_all.py --big    # also samples/captures/big/ (about 3 GB, not committed; s4)

Everything is fictional: the transmission operator, substations, IP plan, engineers and orders. Protocol framing
follows the public DNP3 (IEEE 1815) and IEC 60870-5-104 layouts; the capture format follows the pcapng draft
(IETF opsawg) and the classic libpcap layout. TCP checksums are zero (checksum offload on the capture host).
"""
import json
import os
import random
import struct
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
AST = timezone(timedelta(hours=3))
UTC = timezone.utc

TRUTH = {}


def put(rel, data, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    mode = "wb" if isinstance(data, (bytes, bytearray)) else "w"
    with open(p, mode, **({} if mode == "wb" else {"encoding": "utf-8", "newline": "\n"})) as f:
        f.write(data)


def ast(y, mo, d, h, mi, s=0, ms=0):
    return datetime(y, mo, d, h, mi, s, ms * 1000, tzinfo=AST)


def fmt(t):
    return t.astimezone(AST).strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------------------------- DNP3 framing
def _crc_table():
    tab = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ 0xA6BC if c & 1 else c >> 1
        tab.append(c)
    return tab


CRC_TAB = _crc_table()


def dnp_crc(b):
    c = 0
    for x in b:
        c = (c >> 8) ^ CRC_TAB[(c ^ x) & 0xFF]
    return struct.pack("<H", (~c) & 0xFFFF)


def dnp_link(dest, src, user, prm=True, dir_master=True):
    ctrl = (0x80 if dir_master else 0) | (0x40 if prm else 0) | 0x04  # unconfirmed user data
    hdr = bytes([0x05, 0x64, 5 + len(user), ctrl]) + struct.pack("<HH", dest, src)
    out = bytearray(hdr + dnp_crc(hdr))
    for i in range(0, len(user), 16):
        blk = user[i:i + 16]
        out += blk + dnp_crc(blk)
    return bytes(out)


def dnp_app(fc, objs=b"", seq=0, resp=False, iin=b"\x00\x00", uns=False):
    ac = 0xC0 | (0x10 if uns else 0) | (seq & 0x0F)
    body = bytes([ac, fc]) + (iin if resp else b"") + objs
    return body


def dnp_frame(dest, src, app, tseq, master):
    return dnp_link(dest, src, bytes([0xC0 | (tseq & 0x3F)]) + app, dir_master=master)


def crob(index, code, status=0, on_ms=1000):
    return bytes([12, 1, 0x28]) + struct.pack("<HH", 1, index) + bytes([code, 1]) + struct.pack("<II", on_ms, 0) + bytes([status])


def g2v2(events):
    """binary input events with absolute time: [(index, state, datetime)]"""
    b = bytes([2, 2, 0x28]) + struct.pack("<H", len(events))
    for idx, st, t in events:
        ms = int(t.timestamp() * 1000)
        b += struct.pack("<H", idx) + bytes([0x01 | (0x80 if st else 0)]) + ms.to_bytes(6, "little")
    return b


def g30v1(values):
    b = bytes([30, 1, 0x00, 0, len(values) - 1])
    for v in values:
        b += bytes([0x01]) + struct.pack("<i", v)
    return b


TRIP, CLOSE = 0x81, 0x41  # pulse-on with trip / close code
DNP_FC = {"SELECT": 3, "OPERATE": 4, "DIRECT_OPERATE": 5}


# --------------------------------------------------------------------------------------------- IEC 104 framing
def cp56(t):
    t = t.astimezone(AST)
    ms = t.second * 1000 + t.microsecond // 1000
    return struct.pack("<H", ms) + bytes([t.minute, t.hour, t.day | ((t.isoweekday()) << 5), t.month, t.year - 2000])


def apdu_i(ns, nr, asdu):
    return bytes([0x68, 4 + len(asdu)]) + struct.pack("<HH", ns << 1, nr << 1) + asdu


def apdu_s(nr):
    return bytes([0x68, 4, 0x01, 0x00]) + struct.pack("<H", nr << 1)


def apdu_u(code):
    return bytes([0x68, 4, code, 0, 0, 0])


def asdu(tid, cot, ca, ioa, elem, neg=False):
    return bytes([tid, 1, cot | (0x40 if neg else 0), 0]) + struct.pack("<H", ca) + ioa.to_bytes(3, "little") + elem


# --------------------------------------------------------------------------------------------- packets
MAC_CC = bytes.fromhex("0019a6c3101a")
MAC_RTU = {"10.31.4.10": bytes.fromhex("00e0b1554a10"), "10.31.7.20": bytes.fromhex("00e0b1557214"),
           "10.31.4.11": bytes.fromhex("00e0b1554a11"), "10.31.9.30": bytes.fromhex("00e0b1559e1e"),
           "10.20.8.5": bytes.fromhex("0019a6c3802a")}


def ip4(s):
    return bytes(int(x) for x in s.split("."))


def ipcsum(h):
    s = sum(struct.unpack("!10H", h))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return struct.pack("!H", (~s) & 0xFFFF)


def eth_ip_tcp(src, dst, sport, dport, seq, ack, payload, flags=0x18, vlan=None, ipid=0):
    tcp = struct.pack("!HHIIBBHHH", sport, dport, seq & 0xFFFFFFFF, ack & 0xFFFFFFFF, 0x50, flags, 8192, 0, 0)
    tot = 20 + len(tcp) + len(payload)
    iph = struct.pack("!BBHHHBBH4s4s", 0x45, 0, tot, ipid & 0xFFFF, 0x4000, 64, 6, 0, ip4(src), ip4(dst))
    iph = iph[:10] + ipcsum(iph) + iph[12:]
    smac = MAC_RTU.get(src, MAC_CC)
    dmac = MAC_RTU.get(dst, MAC_CC)
    eth = dmac + smac + ((struct.pack("!HH", 0x8100, vlan)) if vlan else b"") + b"\x08\x00"
    return eth + iph + tcp + payload


class Flow:
    """one long-lived TCP connection, master (client) <-> outstation (server)"""

    def __init__(self, cli, srv, cport, sport, seed, vlan=None):
        r = random.Random(seed)
        self.cli, self.srv, self.cport, self.sport, self.vlan = cli, srv, cport, sport, vlan
        self.cseq, self.sseq = r.randrange(1 << 31), r.randrange(1 << 31)
        self.ipid = r.randrange(60000)

    def c2s(self, payload):
        self.ipid += 1
        p = eth_ip_tcp(self.cli, self.srv, self.cport, self.sport, self.cseq, self.sseq, payload, vlan=self.vlan,
                       ipid=self.ipid)
        self.cseq += len(payload)
        return p

    def s2c(self, payload):
        self.ipid += 1
        p = eth_ip_tcp(self.srv, self.cli, self.sport, self.cport, self.sseq, self.cseq, payload, vlan=self.vlan,
                       ipid=self.ipid)
        self.sseq += len(payload)
        return p

    def ack_c(self):
        return eth_ip_tcp(self.cli, self.srv, self.cport, self.sport, self.cseq, self.sseq, b"", flags=0x10,
                          vlan=self.vlan)


# --------------------------------------------------------------------------------------------- pcapng writer
def opt(code, val):
    pad = (-len(val)) % 4
    return struct.pack("<HH", code, len(val)) + val + b"\0" * pad


def block(btype, body):
    pad = (-len(body)) % 4
    body = body + b"\0" * pad
    ln = 12 + len(body)
    return struct.pack("<II", btype, ln) + body + struct.pack("<I", ln)


def shb(app="tapcap 2.1"):
    body = struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1) + opt(4, app.encode()) + opt(0, b"")
    return block(0x0A0D0D0A, body)


def idb(name, snap=262144):
    return block(1, struct.pack("<HHI", 1, 0, snap) + opt(2, name.encode()) + opt(9, b"\x06") + opt(0, b""))


def epb(ts, data, snap=262144, iface=0):
    us = int(round(ts.timestamp() * 1_000_000))
    cap = data[:snap]
    body = struct.pack("<IIIII", iface, us >> 32, us & 0xFFFFFFFF, len(cap), len(data)) + cap
    return block(6, body)


class Capture:
    """collects (time, packet, tag) then writes a pcapng; records frame numbers and block offsets per tag"""

    def __init__(self, iface="span0", snap=262144):
        self.pk = []
        self.iface, self.snap = iface, snap

    def add(self, t, data, tag=None):
        self.pk.append((t, len(self.pk), data, tag))

    def write(self, rel, base=S, cut_at=None):
        self.pk.sort(key=lambda x: (x[0], x[1]))
        out = bytearray(shb() + idb(self.iface, self.snap))
        prov = {}
        for n, (t, _, data, tag) in enumerate(self.pk, 1):
            off = len(out)
            out += epb(t, data, self.snap)
            if tag:
                prov.setdefault(tag, []).append({"frame": n, "offset": off})
        if cut_at is not None:
            out = out[:cut_at]
        put(rel, bytes(out), base)
        return prov, len(self.pk), bytes(out)


# --------------------------------------------------------------------------------------------- plant model
POINTS = [
    # station, protocol, ip, port, address, tag, control, position, class, en, ar
    ("QASR-380", "dnp3", "10.31.4.10", 20000, 10, "CB-412", 12, 12, "breaker", "132kV Feeder 4 breaker", "قاطع المغذي 4 جهد 132 ك.ف"),
    ("QASR-380", "dnp3", "10.31.4.10", 20000, 10, "DS-412A", 13, 13, "disconnector", "132kV Feeder 4 bus disconnector", "سكينة قضبان المغذي 4"),
    ("QASR-380", "dnp3", "10.31.4.10", 20000, 10, "ES-412", 14, 14, "earth_switch", "132kV Feeder 4 earth switch", "سكينة تأريض المغذي 4"),
    ("QASR-380", "dnp3", "10.31.4.10", 20000, 10, "CB-424", 24, 24, "breaker", "132kV Feeder 14 breaker", "قاطع المغذي 14 جهد 132 ك.ف"),
    ("QASR-380", "dnp3", "10.31.4.10", 20000, 10, "CB-201", 2, 2, "breaker", "380kV bus coupler breaker", "قاطع ربط القضبان 380 ك.ف"),
    ("QASR-380", "iec104", "10.31.4.11", 2404, 380, "CB-201", 2201, 221, "breaker", "380kV bus coupler breaker", "قاطع ربط القضبان 380 ك.ف"),
    ("NAKHEEL-132", "iec104", "10.31.7.20", 2404, 702, "CB-110", 1101, 101, "breaker", "132kV Feeder 1 breaker", "قاطع المغذي 1"),
    ("NAKHEEL-132", "iec104", "10.31.7.20", 2404, 702, "CAP-1", 1201, 201, "capacitor", "13.8kV capacitor bank 1 breaker", "قاطع مكثفات 1"),
    ("NAKHEEL-132", "iec104", "10.31.7.20", 2404, 702, "CAP-2", 1202, 202, "capacitor", "13.8kV capacitor bank 2 breaker", "قاطع مكثفات 2"),
    ("NAKHEEL-132", "iec104", "10.31.7.20", 2404, 702, "CAP-3", 1203, 203, "capacitor", "13.8kV capacitor bank 3 breaker", "قاطع مكثفات 3"),
]
WADI = [
    ("WADI-132", "iec104", "10.31.9.30", 2405, 715, "CB-305", 3051, 305, "breaker", "132kV Feeder 5 breaker", "قاطع المغذي 5"),
    ("WADI-132", "iec104", "10.31.9.30", 2405, 715, "DS-305B", 3052, 306, "disconnector", "132kV Feeder 5 line disconnector", "سكينة خط المغذي 5"),
    ("WADI-132", "iec104", "10.31.9.30", 2405, 715, "TR-2LV", 3061, 307, "breaker", "Transformer 2 LV incomer breaker", "قاطع دخول المحول 2"),
]
POS_LIMIT = {"breaker": 5, "disconnector": 30, "earth_switch": 30, "capacitor": 10}


def points_csv(rows):
    lines = ["station,protocol,ip,port,address,tag,control_point,position_point,class,description_en,description_ar"]
    for r in rows:
        lines.append(",".join(str(x) if i < 9 else f'"{x}"' for i, x in enumerate(r)))
    return "\n".join(lines) + "\n"


def pt(tag, proto=None, station=None):
    for r in POINTS + WADI:
        if r[5] == tag and (proto is None or r[1] == proto) and (station is None or r[0] == station):
            return r
    raise KeyError(tag)


# --------------------------------------------------------------------------------------------- traffic builders
class Dnp3Link:
    def __init__(self, cap, master_ip, rtu_ip, outstation, seed, master_addr=1, vlan=None, cport=51522):
        self.cap, self.f = cap, Flow(master_ip, rtu_ip, cport, 20000, seed, vlan)
        self.os, self.ma = outstation, master_addr
        self.aseq = 0
        self.tseq = 0
        self.r = random.Random(seed + 1)

    def _req(self, t, app, tag=None):
        self.tseq += 1
        self.cap.add(t, self.f.c2s(dnp_frame(self.os, self.ma, app, self.tseq, True)), tag)

    def _rsp(self, t, app, tag=None):
        self.tseq += 1
        self.cap.add(t, self.f.s2c(dnp_frame(self.ma, self.os, app, self.tseq, False)), tag)

    def poll(self, t, integrity=False, events=None):
        self.aseq = (self.aseq + 1) % 16
        objs = bytes([60, 2, 6, 60, 3, 6, 60, 4, 6]) + (bytes([60, 1, 6]) if integrity else b"")
        self._req(t, dnp_app(1, objs, self.aseq))
        body = b""
        if integrity:
            body += g30v1([self.r.randint(1180, 1420) for _ in range(6)])
        if events:
            body += g2v2(events)
        self._rsp(t + timedelta(milliseconds=self.r.randint(40, 90)), dnp_app(129, body, self.aseq, resp=True))

    def control(self, t, fc_name, index, code, status=0, tag=None, respond=True, select_first=False):
        if select_first:
            self.aseq = (self.aseq + 1) % 16
            self._req(t, dnp_app(3, crob(index, code), self.aseq), tag and tag + ":select")
            self._rsp(t + timedelta(milliseconds=60), dnp_app(129, crob(index, code, 0), self.aseq, resp=True))
            t = t + timedelta(milliseconds=900)
        self.aseq = (self.aseq + 1) % 16
        self._req(t, dnp_app(DNP_FC[fc_name], crob(index, code), self.aseq), tag)
        if respond:
            self._rsp(t + timedelta(milliseconds=70), dnp_app(129, crob(index, code, status), self.aseq, resp=True),
                      tag and tag + ":response")
        return t

    def unsolicited(self, t, events):
        self.aseq = (self.aseq + 1) % 16
        self._rsp(t, dnp_app(130, g2v2(events), self.aseq, resp=True, uns=True))
        self._req(t + timedelta(milliseconds=30), dnp_app(0, b"", self.aseq))


class Iec104Link:
    def __init__(self, cap, master_ip, rtu_ip, ca, seed, port=2404, vlan=None, cport=50404):
        self.cap, self.f = cap, Flow(master_ip, rtu_ip, cport, port, seed, vlan)
        self.ca = ca
        self.ns_m = self.ns_s = 0
        self.r = random.Random(seed + 7)

    def _m(self, t, payload, tag=None):
        self.cap.add(t, self.f.c2s(payload), tag)

    def _s(self, t, payload, tag=None):
        self.cap.add(t, self.f.s2c(payload), tag)

    def i_m(self, t, a, tag=None):
        self._m(t, apdu_i(self.ns_m, self.ns_s, a), tag)
        self.ns_m += 1

    def i_s(self, t, a, tag=None):
        self._s(t, apdu_i(self.ns_s, self.ns_m, a), tag)
        self.ns_s += 1

    def testfr(self, t):
        self._m(t, apdu_u(0x43))
        self._s(t + timedelta(milliseconds=25), apdu_u(0x83))

    def measurement(self, t, ioa, val):
        self.i_s(t, asdu(13, 3, self.ca, ioa, struct.pack("<f", val) + b"\x00"))
        self._m(t + timedelta(milliseconds=15), apdu_s(self.ns_s))

    def position(self, t, ioa, closed, ts=None):
        diq = 2 if closed else 1
        self.i_s(t, asdu(31, 3, self.ca, ioa, bytes([diq]) + cp56(ts or t)))

    def clock_sync(self, t, master_time):
        self.i_m(t, asdu(103, 6, self.ca, 0, cp56(master_time)))
        self.i_s(t + timedelta(milliseconds=40), asdu(103, 7, self.ca, 0, cp56(master_time)))

    def command(self, t, ioa, on, tag=None, actcon=True, neg=False, actterm=True, select_first=False, tid=46):
        dcs = 2 if on else 1
        if select_first:
            self.i_m(t, asdu(tid, 6, self.ca, ioa, bytes([0x80 | dcs])), tag and tag + ":select")
            self.i_s(t + timedelta(milliseconds=50), asdu(tid, 7, self.ca, ioa, bytes([0x80 | dcs])))
            t = t + timedelta(milliseconds=800)
        self.i_m(t, asdu(tid, 6, self.ca, ioa, bytes([dcs])), tag)
        if actcon:
            self.i_s(t + timedelta(milliseconds=60), asdu(tid, 7, self.ca, ioa, bytes([dcs]), neg=neg),
                     tag and tag + ":actcon")
        if actterm:
            self.i_s(t + timedelta(milliseconds=1400), asdu(tid, 10, self.ca, ioa, bytes([dcs])))
        return t


# --------------------------------------------------------------------------------------------- order sheets
def sheet(no, station, station_ar, start, end, purpose, by, steps, extra=""):
    """typed switching order sheet; returns text and {step: line}"""
    lines = [
        "SWITCHING ORDER / أمر مناورة",
        "Operating Area: Central / المنطقة الوسطى",
        f"Order No: {no}",
        f"Substation: {station}  ({station_ar})",
        f"Window: {start.strftime('%Y-%m-%d %H:%M')} - {end.strftime('%Y-%m-%d %H:%M')} AST",
        f"Purpose: {purpose}",
        f"Authorised by: Control Engineer {by}",
    ]
    if extra:
        lines.append(extra)
    lines += ["", "Steps:"]
    where = {}
    for i, (act, eq) in enumerate(steps, 1):
        lines.append(f" {i}. {act:<6} {eq}")
        where[i] = len(lines)
    lines += ["", "Operator: ____________   Released to: Area Control Centre (ACC) desk 2"]
    return "\n".join(lines) + "\n", where


def standing_sheet():
    txt = (
        "STANDING SWITCHING PERMISSION / إذن مناورة دائم\n"
        "Order No: ST-1447-007\n"
        "Substation: NAKHEEL-132  (محطة النخيل 132 ك.ف)\n"
        "Valid: 2025-10-01 to 2026-03-31\n"
        "Days: Sunday to Thursday (working days)\n"
        "Hours: 07:00 - 15:00 AST\n"
        "Purpose: Voltage control by switching 13.8kV capacitor banks from the ACC\n"
        "Permitted operations:\n"
        " - OPEN   CAP-1, CAP-2, CAP-3\n"
        " - CLOSE  CAP-1, CAP-2, CAP-3\n"
        "Outside these days and hours capacitor switching needs a normal switching order.\n"
    )
    return txt


# --------------------------------------------------------------------------------------------- scenario
CC_MAIN, CC_BACKUP = "10.20.0.5", "10.20.8.5"


def background(cap, d3, i4, start, end, seed, poll_s=30, integ_min=15, testfr_s=30, meas_s=45):
    r = random.Random(seed)
    t = start
    k = 0
    while t < end:
        if d3:
            d3.poll(t + timedelta(milliseconds=r.randint(0, 400)), integrity=(k % (integ_min * 60 // poll_s) == 0))
        if i4 and k % (testfr_s // poll_s or 1) == 0:
            i4.testfr(t + timedelta(milliseconds=r.randint(500, 900)))
        k += 1
        t += timedelta(seconds=poll_s)
    if i4:
        t = start + timedelta(seconds=7)
        while t < end:
            i4.measurement(t, 1001 + r.randint(0, 3), round(r.uniform(126.0, 134.0), 2))
            t += timedelta(seconds=meas_s + r.randint(-5, 5))


def build_day_captures():
    """s1/s2: control-centre SPAN, Sunday 2 Nov and Friday 7 Nov 2025"""
    trace = {}
    # ---------- Sunday 2025-11-02 05:30 .. 2025-11-03 05:30 AST
    cap = Capture("span0 (ACC front-end SPAN)")
    q = Dnp3Link(cap, CC_MAIN, "10.31.4.10", 10, 11)
    n = Iec104Link(cap, CC_MAIN, "10.31.7.20", 702, 12)
    s0, s1 = ast(2025, 11, 2, 5, 30), ast(2025, 11, 3, 5, 30)
    background(cap, q, n, s0, s1, 13)
    cmds = []

    def dnp(t, tag, code, fc="OPERATE", status=0, pos=None, sel=True, respond=True, key=None, pos_delay=1.0):
        row = pt(tag, "dnp3")
        t2 = q.control(t, fc, row[6], code, status, tag=key, respond=respond, select_first=sel and fc == "OPERATE")
        cmds.append(dict(key=key, station="QASR-380", tag=tag, action="CLOSE" if code == CLOSE else "OPEN",
                         time=t2, proto="dnp3", fc=fc, ok=respond and status == 0, status=status, confirmed=respond))
        if pos is not None:
            q.unsolicited(t2 + timedelta(seconds=pos_delay), [(row[7], pos, t2 + timedelta(seconds=pos_delay - 0.2))])
        return t2

    def iec(t, tag, on, key=None, actcon=True, pos=True, sel=False, pos_delay=1.0):
        row = pt(tag, "iec104", "NAKHEEL-132")
        t2 = n.command(t, row[6], on, tag=key, actcon=actcon, actterm=actcon, select_first=sel)
        cmds.append(dict(key=key, station="NAKHEEL-132", tag=tag, action="CLOSE" if on else "OPEN", time=t2,
                         proto="iec104", fc="C_DC_NA_1", ok=actcon, status=0, confirmed=actcon))
        if pos:
            n.position(t2 + timedelta(seconds=pos_delay), row[7], on)
        return t2

    dnp(ast(2025, 11, 2, 7, 58, 10), "CB-412", TRIP, pos=0, key="sun01")
    dnp(ast(2025, 11, 2, 8, 3, 40), "DS-412A", TRIP, pos=0, key="sun02", pos_delay=18)
    dnp(ast(2025, 11, 2, 8, 10, 5), "ES-412", CLOSE, pos=None, key="sun03")  # aux contact fault: no indication
    # select-only on CB-424, operator cancelled
    q.aseq = (q.aseq + 1) % 16
    q._req(ast(2025, 11, 2, 10, 0, 0), dnp_app(3, crob(24, TRIP), q.aseq), "sel424")
    q._rsp(ast(2025, 11, 2, 10, 0, 0, 60), dnp_app(129, crob(24, TRIP, 0), q.aseq, resp=True))
    dnp(ast(2025, 11, 2, 11, 42, 30), "ES-412", TRIP, pos=0, key="sun04", pos_delay=12)
    dnp(ast(2025, 11, 2, 11, 47, 0), "DS-412A", CLOSE, status=1, key="sun05fail")  # TIMEOUT
    dnp(ast(2025, 11, 2, 11, 47, 45), "DS-412A", CLOSE, pos=1, key="sun05", pos_delay=17)
    # unauthorised bus coupler trip as DIRECT_OPERATE whose request segment was retransmitted
    t10 = dnp(ast(2025, 11, 2, 13, 31, 0), "CB-201", TRIP, fc="DIRECT_OPERATE", pos=0, sel=False, key="sun10")
    req = [p for p in cap.pk if p[3] == "sun10"][0]
    cap.add(t10 + timedelta(milliseconds=210), req[2], "sun10:retrans")
    dnp(ast(2025, 11, 2, 13, 33, 20), "CB-201", CLOSE, fc="DIRECT_OPERATE", pos=1, sel=False, key="sun10b")
    dnp(ast(2025, 11, 2, 14, 22, 10), "CB-412", CLOSE, pos=1, key="sun06")
    iec(ast(2025, 11, 2, 9, 15, 0), "CB-110", False, key="sun07", sel=True)
    iec(ast(2025, 11, 2, 10, 20, 30), "CB-110", True, key="sun08", sel=True)
    iec(ast(2025, 11, 2, 12, 5, 12), "CAP-2", True, key="sun09")
    iec(ast(2025, 11, 2, 14, 51, 20), "CAP-3", True, key="sun12", actcon=False, pos=False)
    iec(ast(2025, 11, 2, 16, 40, 5), "CAP-2", False, key="sun11")
    # the 13:33:20 CB-201 DIRECT_OPERATE frame is split over two TCP segments (FEP wrote it in two send() calls)
    split_key = "sun10b"
    i = [k for k, p in enumerate(cap.pk) if p[3] == split_key][0]
    t_, o_, data, tag = cap.pk[i]
    # rebuild as two segments: same seq start, payload split after 12 bytes
    eth_len = 14 + 20 + 20
    payload = data[eth_len:]
    seq = struct.unpack("!I", data[14 + 20 + 4:14 + 20 + 8])[0]
    ack = struct.unpack("!I", data[14 + 20 + 8:14 + 20 + 12])[0]
    p1 = eth_ip_tcp(CC_MAIN, "10.31.4.10", 51522, 20000, seq, ack, payload[:12])
    p2 = eth_ip_tcp(CC_MAIN, "10.31.4.10", 51522, 20000, seq + 12, ack, payload[12:])
    cap.pk[i] = (t_, o_, p1, split_key + ":part1")
    cap.add(t_ + timedelta(microseconds=380), p2, split_key + ":part2")
    prov_sun, nsun, _ = cap.write("captures/CC-SPAN_20251102.pcapng")
    trace["sun"] = prov_sun

    # ---------- Friday 2025-11-07 06:00 .. 2025-11-08 01:00 AST
    cap2 = Capture("span0 (ACC front-end SPAN)")
    q2 = Dnp3Link(cap2, CC_MAIN, "10.31.4.10", 10, 21)
    n2 = Iec104Link(cap2, CC_MAIN, "10.31.7.20", 702, 22)
    background(cap2, q2, n2, ast(2025, 11, 7, 6, 0), ast(2025, 11, 8, 1, 0), 23)
    fri = []
    for (t, tag, on, key) in [(ast(2025, 11, 7, 9, 30, 0), "CAP-1", True, "fri01")]:
        row = pt(tag, "iec104", "NAKHEEL-132")
        t2 = n2.command(t, row[6], on, tag=key)
        n2.position(t2 + timedelta(seconds=1), row[7], on)
        fri.append(dict(key=key, station="NAKHEEL-132", tag=tag, action="CLOSE", time=t2, proto="iec104", ok=True,
                        confirmed=True))
    for (t, code, key, pos) in [(ast(2025, 11, 7, 20, 15, 0), TRIP, "fri02", 0), (ast(2025, 11, 8, 0, 12, 30), CLOSE, "fri03", 1)]:
        t2 = q2.control(t, "OPERATE", 2, code, tag=key, select_first=True)
        q2.unsolicited(t2 + timedelta(seconds=1), [(2, pos, t2 + timedelta(seconds=0.8))])
        fri.append(dict(key=key, station="QASR-380", tag="CB-201", action="CLOSE" if code == CLOSE else "OPEN",
                        time=t2, proto="dnp3", ok=True, confirmed=True))
    prov_fri, nfri, _ = cap2.write("captures/CC-SPAN_20251107.pcapng")
    trace["fri"] = prov_fri
    return cmds, fri, trace


# --------------------------------------------------------------------------------------------- orders
def build_orders():
    o = {}
    t, w = sheet("SO-1447-0213", "QASR-380", "محطة القصر 380 ك.ف", ast(2025, 11, 2, 6, 0), ast(2025, 11, 2, 14, 0),
                 "Isolate 132kV Feeder 4 for protection relay testing", "E-1182",
                 [("OPEN", "CB-412"), ("OPEN", "DS-412A"), ("CLOSE", "ES-412"), ("OPEN", "ES-412"),
                  ("CLOSE", "DS-412A"), ("CLOSE", "CB-412")])
    put("orders/sheets/SO-1447-0213.txt", t)
    o["SO-1447-0213"] = dict(file="orders/sheets/SO-1447-0213.txt", lines=w, station="QASR-380",
                             start=ast(2025, 11, 2, 6, 0), end=ast(2025, 11, 2, 14, 0),
                             steps=[("OPEN", "CB-412"), ("OPEN", "DS-412A"), ("CLOSE", "ES-412"), ("OPEN", "ES-412"),
                                    ("CLOSE", "DS-412A"), ("CLOSE", "CB-412")])
    t, w = sheet("SO-1447-0219", "NAKHEEL-132", "محطة النخيل 132 ك.ف", ast(2025, 11, 2, 9, 0), ast(2025, 11, 2, 11, 0),
                 "Feeder 1 breaker maintenance check (trip test)", "E-1027",
                 [("OPEN", "C.B. 110"), ("CLOSE", "Feeder 1 breaker")])
    put("orders/sheets/SO-1447-0219.txt", t)
    o["SO-1447-0219"] = dict(file="orders/sheets/SO-1447-0219.txt", lines=w, station="NAKHEEL-132",
                             start=ast(2025, 11, 2, 9, 0), end=ast(2025, 11, 2, 11, 0),
                             steps=[("OPEN", "CB-110"), ("CLOSE", "CB-110")], inexact={1, 2})
    t, w = sheet("SO-1447-0225", "QASR-380", "محطة القصر 380 ك.ف", ast(2025, 11, 7, 20, 0), ast(2025, 11, 8, 0, 30),
                 "380kV bus coupler opened for busbar protection check (night window)", "E-1182",
                 [("OPEN", "CB-201"), ("CLOSE", "CB-201")])
    put("orders/sheets/SO-1447-0225.txt", t)
    o["SO-1447-0225"] = dict(file="orders/sheets/SO-1447-0225.txt", lines=w, station="QASR-380",
                             start=ast(2025, 11, 7, 20, 0), end=ast(2025, 11, 8, 0, 30),
                             steps=[("OPEN", "CB-201"), ("CLOSE", "CB-201")])
    put("orders/standing/ST-1447-007.txt", standing_sheet())
    return o


STANDING = dict(no="ST-1447-007", station="NAKHEEL-132", days={7, 1, 2, 3, 4},  # isoweekday: Sun=7 .. Thu=4
                start=(7, 0), end=(15, 0), tags={"CAP-1", "CAP-2", "CAP-3"}, file="orders/standing/ST-1447-007.txt")


def in_standing(c):
    if c["station"] != STANDING["station"] or c["tag"] not in STANDING["tags"]:
        return None
    lt = c["time"].astimezone(AST)
    hm = (lt.hour, lt.minute)
    ok = lt.isoweekday() in STANDING["days"] and STANDING["start"] <= hm < STANDING["end"]
    return ok


def near(c, od):
    d = c["time"].astimezone(AST).date()
    return od["start"].astimezone(AST).date() - timedelta(days=1) <= d <= od["end"].astimezone(AST).date() + timedelta(days=1)


def reconcile(cmds, orders, span, loose=True):
    """Faisal's rules (notes/reconcile_rules.txt). span = (first, last) frame time of the capture.
    Returns findings (type, station, tag or order step, AST time, scenario key)."""
    out = []
    inside = {no for no, od in orders.items() if span[0] <= od["start"] and od["end"] <= span[1]}
    used = {}
    for c in sorted(cmds, key=lambda c: c["time"]):
        if not c.get("confirmed", True) and c.get("proto") == "iec104":
            out.append(("MISSING_CONFIRMATION", c["station"], c["tag"], fmt(c["time"]), c["key"]))
        if c.get("status", 0) not in (0, None) and c.get("confirmed", True):
            continue  # failed attempt: info only, does not consume a step
        st = in_standing(c)
        if st is not None:
            if not st:
                out.append(("OUT_OF_WINDOW", c["station"], c["tag"], fmt(c["time"]), c["key"]))
            continue
        cands = []
        for no, od in orders.items():
            if od["station"] != c["station"]:
                continue
            for i, (act, tag) in enumerate(od["steps"], 1):
                if not loose and i in od.get("inexact", set()):
                    continue
                if tag == c["tag"] and act == c["action"] and (no, i) not in used and near(c, od):
                    cands.append((no, i, od))
        inwin = [x for x in cands if x[2]["start"] <= c["time"] < x[2]["end"]]
        if inwin:
            no, i, od = inwin[0]
            used[(no, i)] = c["key"]
        elif cands:
            out.append(("OUT_OF_WINDOW", c["station"], c["tag"], fmt(c["time"]), c["key"]))
        else:
            out.append(("UNAUTHORISED", c["station"], c["tag"], fmt(c["time"]), c["key"]))
    for no, od in orders.items():
        if no not in inside:
            continue
        for i, (act, tag) in enumerate(od["steps"], 1):
            if not loose and i in od.get("inexact", set()):
                out.append(("UNRESOLVED_STEP", od["station"], f"{no} step {i}", "", f"{no}#{i}"))
            elif (no, i) not in used:
                out.append(("NOT_EXECUTED", od["station"], f"{no} step {i}", "", f"{no}#{i}"))
    return out


# --------------------------------------------------------------------------------------------- notes
RULES_NOTE = """Reconciliation rules (Faisal, draft 3, agreed with the ACC shift supervisor on 2025-11-04)

Times
- Captures are stamped in UTC by the capture host. Orders, permits and everything we report are in AST (UTC+3,
  no daylight saving). A window "20:00 - 00:30" on an order runs past midnight into the next date.
- Windows include the start minute and exclude the end: 14:00 on a 06:00 - 14:00 order is already outside.

What counts as an executed control
- DNP3: OPERATE (FC 4) or DIRECT_OPERATE (FC 5) on a CROB (g12v1). SELECT (FC 3) alone is not an execution
  (list it in the timeline, nothing else).
- IEC 104: C_SC_NA_1 / C_DC_NA_1 with cause of transmission 6 (activation) and S/E = 0 (execute). A select
  (S/E = 1) is not an execution.
- Trip = OPEN, close = CLOSE (DNP3 trip/close code; IEC 104 DCS 1 = OFF/OPEN, 2 = ON/CLOSE).
- A TCP retransmission of the same bytes is the same control, counted once.
- An execution the outstation refused (DNP3 response status not 0, IEC 104 negative ACTCON) is a failed attempt:
  list it, but it does not use up an order step and raises no finding by itself.

Findings
- UNAUTHORISED: no order (or standing permission) for that station, equipment and operation.
- OUT_OF_WINDOW: there is an order step for it, but the execution time is outside the order's window, or outside the
  standing permission's days and hours. Only orders whose window touches the execution's date, the day before or
  the day after count here: a matching order from last week does not make a control "out of window", it is
  UNAUTHORISED.
- MISSING_CONFIRMATION: IEC 104 activation with no ACTCON within 10 s; DNP3 OPERATE/DIRECT_OPERATE with no
  response within 10 s.
- NOT_EXECUTED: an order step with no matching execution inside the window. Only for orders whose whole window lies
  inside the capture (between its first and last frame); we cannot judge orders the capture does not cover.
- Each execution uses at most one step; when two steps fit, take the earliest unused one.

Equipment names on typed sheets
- The sheets are typed by the desk and tags are not always clean: "C.B. 110", "CB110", "cb-110" all mean CB-110,
  and sometimes only the description from the point list is written ("Feeder 1 breaker").
"""

DST_LIMITS = """Position indication times (from the protection & control standards, used by the ACC for alarms)
breaker        5 s
capacitor      10 s
disconnector   30 s
earth_switch   30 s
After an executed control the equipment's position indication must reach the commanded state within this time.
DNP3 positions are binary inputs (g2 events, state 1 = closed); IEC 104 positions are double points
(M_DP_TB_1, 1 = OFF/open, 2 = ON/closed).
"""

OTCC_MAP = """finding,otcc_ref,owner
UNAUTHORISED,OTCC 2-3 (OT access and change control),ACC Operations
OUT_OF_WINDOW,OTCC 2-3 (OT access and change control),ACC Operations
MISSING_CONFIRMATION,OTCC 2-11 (OT event logs and monitoring),SCADA Engineering
NOT_EXECUTED,OTCC 2-3 (OT access and change control),Outage Planning
NO_POSITION_CHANGE,OTCC 2-11 (OT event logs and monitoring),Protection & Control
"""

INCIDENT = """From: Faisal (OT Cyber Defence)
To: OT Security team
Subject: 13:31 bus coupler trip at QASR-380 (2 Nov)

The 380kV bus coupler at QASR opened at 13:31 on Sunday and was closed two minutes later. No order covered it.
The desk says an operator clicked the wrong bay on the HMI. It took us two days in Wireshark to line the capture
up against the order sheets by hand. I want a tool that does this for every capture we pull from the ACC SPAN:
every control that went to a substation, matched against what was approved.
"""

FIELD_REPORT_S3 = """Field notes, captures week of 9 Nov (Faisal)

1. CC-SPAN_20251105_usbcopy.pcapng: the copy from the SPAN box to my laptop was cut when the USB stick was pulled.
   Wireshark opens it and stops with "The file appears to have been cut short in the middle of a packet".
2. QASR380_TAP_20251109.pcapng: the new TAP at QASR was set up with a 96-byte snap length by the vendor's
   engineer. Short frames are whole, longer DNP3 responses are cut.
3. I also want the tool to survive anything someone hands me. The team keeps a pile of broken captures from
   old cases; it must not crash on any of them, and must say where in the file the problem is.
"""

BIG_NOTE = """QASR-380 TAP, 10-13 Nov (72 h) - pulled after the planned outage week.
About 3 GB. The substation LAN carries GOOSE (61850) multicast, both control centres' DNP3 polling and the
national dispatch IEC 104 link to the bus coupler. Wireshark on my laptop could not open it.
The 104 link lost a few packets on 11 Nov around 14:00 (the TAP's buffer overflowed, the vendor says).
"""

ORDER_LANG = r"""Switching order language, v1 (Outage Planning Office, Central area)  -  files *.sol, UTF-8

The OMS pilot writes switching orders in this form instead of typed sheets. One file can hold several orders and
standing permissions. A line holds one statement; '#' starts a comment to the end of the line; blank lines are
ignored. Keywords are lower case. Tags are written exactly as in the point list.

  order <ORDER-NO>
  station <STATION>
  window <YYYY-MM-DD HH:MM> .. <YYYY-MM-DD HH:MM> AST
  purpose "<text, may be Arabic>"
  authorised <ENGINEER-ID>
  step <n> <open|close> <TAG> [after <m>]
  ...
  end

  standing <ORDER-NO>
  station <STATION>
  valid <YYYY-MM-DD> .. <YYYY-MM-DD>
  days <sun|mon|tue|wed|thu|fri|sat> ...
  hours <HH:MM> .. <HH:MM> AST
  allow <open|close> ... <TAG> ...
  end

Rules
- step numbers start at 1 and are unique in an order; "after m" means this step may only be executed once step m
  of the same order has been executed (otherwise OUT_OF_SEQUENCE).
- window end must be after its start; an hours range may not cross midnight.
- every TAG must exist in the point list for that station.
- a string is in double quotes and ends on the same line.

Errors
- report the first error in a file as  <file>:<line>:<column>: <message>  and do not use that file.
- line and column start at 1; the column counts characters (not bytes), a tab counts as one character.
- the position is the first character of the offending token; for a missing "end", the position of the next
  "order"/"standing" keyword, or of the end of the file (last line, one past its last character); for a window
  that does not end after it starts, the position of the end date.
"""

OMS_MEMO = """MEMO - Area Control Centre, Central
Subject: OMS go-live for switching orders; typed sheets end

From 1 December all switching orders and standing permissions are issued from the OMS as .sol files. Typed sheets
are no longer issued; archived sheets stay as they are.

The head of operations has decided that a step which does not name the equipment tag exactly as in the point list
is NOT an authorisation, whatever its description says. Last month a typed step "CLOSE Feeder 1 breaker" was taken
for CB-110 by the review tool, but the planner meant the Feeder 1 breaker at the other end of the line. Reviews must
flag such steps, never guess.
"""

GPS_NOTE = """Field note (SCADA Engineering, 21 Nov)
The TAP at NAKHEEL-132 lost its GPS antenna on 18 Nov (cable cut during civil works). Its clock has been free-running
since; the capture timestamps are ahead and drifting. The ACC master's clock is fine: the master sends a clock
synchronisation command (C_CS_NA_1, type 103) to the RTU every 30 minutes, carrying master time in AST.
Correct the capture's timestamps from those commands before checking windows: the offset is the capture time minus
the master time carried in each C_CS activation; between two of them, interpolate linearly; before the first and
after the last, use the nearest one. Report the correction that was applied.
"""


# --------------------------------------------------------------------------------------------- s3 field + hostile
def build_field_s3():
    out = {}
    # 1. truncated copy of a Wednesday capture (5 Nov)
    cap = Capture("span0 (ACC front-end SPAN)")
    q = Dnp3Link(cap, CC_MAIN, "10.31.4.10", 10, 31)
    n = Iec104Link(cap, CC_MAIN, "10.31.7.20", 702, 32)
    background(cap, q, n, ast(2025, 11, 5, 6, 0), ast(2025, 11, 5, 18, 0), 33)
    t1 = q.control(ast(2025, 11, 5, 8, 12, 0), "OPERATE", 24, TRIP, tag="w1", select_first=True)
    t2 = n.command(ast(2025, 11, 5, 9, 40, 0), 1202, True, tag="w2")
    t3 = q.control(ast(2025, 11, 5, 16, 5, 0), "OPERATE", 24, CLOSE, tag="w3", select_first=True)
    cap.pk.sort(key=lambda x: (x[0], x[1]))
    # cut in the middle of the first EPB after 12:00
    prov, nfr, full = cap.write("captures/tmp.pcapng")
    os.remove(os.path.join(S, "captures/tmp.pcapng"))
    # find offset of first block at/after 12:00
    off = len(shb() + idb("span0 (ACC front-end SPAN)"))
    blocks = []
    for (t, _, data, tag) in cap.pk:
        blocks.append((t, off))
        off += len(epb(t, data))
    cut_block = [o for (t, o) in blocks if t >= ast(2025, 11, 5, 12, 0)][0]
    cut = cut_block + 37
    cap.write("captures/CC-SPAN_20251105_usbcopy.pcapng", cut_at=cut)
    out["usbcopy"] = dict(cut_block_offset=cut_block, file_bytes=cut, executions_before=[fmt(t1), fmt(t2)],
                          lost=fmt(t3), frames_complete=sum(1 for (t, o) in blocks if o < cut_block))
    # 2. TAP at QASR with snaplen 96
    cap = Capture("tap1 (QASR-380 station LAN)", snap=96)
    q = Dnp3Link(cap, CC_MAIN, "10.31.4.10", 10, 41)
    background(cap, q, None, ast(2025, 11, 9, 7, 0), ast(2025, 11, 9, 13, 0), 43)
    ta = q.control(ast(2025, 11, 9, 9, 2, 0), "OPERATE", 12, TRIP, tag="t1", select_first=True)
    q.unsolicited(ta + timedelta(seconds=1), [(12, 0, ta + timedelta(seconds=0.8)), (40, 1, ta + timedelta(seconds=0.85)),
                                              (41, 0, ta + timedelta(seconds=0.9))])
    tb = q.control(ast(2025, 11, 9, 9, 6, 30), "DIRECT_OPERATE", 2, TRIP, tag="t2")
    q.unsolicited(tb + timedelta(seconds=1), [(2, 0, tb + timedelta(seconds=0.8))])
    prov, nfr, data = cap.write("captures/QASR380_TAP_20251109.pcapng")
    # which frames are cut: everything with len > 96
    cut_frames = sum(1 for (t, _, d, _) in sorted(cap.pk, key=lambda x: (x[0], x[1])) if len(d) > 96)
    out["snap96"] = dict(executions=[fmt(ta), fmt(tb)], truncated_frames=cut_frames, frames=nfr,
                         cut_indication=fmt(ta),
                         note="CROB requests (89 bytes) and responses (91) are whole; integrity responses and the "
                              "three-event unsolicited response after the 09:02 trip are cut; the 09:06 trip's "
                              "one-event indication is whole")
    return out


def hostile_corpus():
    """small valid base capture, then hand-made hostile variants and seeded mutations"""
    cap = Capture("span0")
    q = Dnp3Link(cap, CC_MAIN, "10.31.4.10", 10, 51)
    n = Iec104Link(cap, CC_MAIN, "10.31.7.20", 702, 52)
    background(cap, q, n, ast(2025, 10, 20, 10, 0), ast(2025, 10, 20, 10, 6), 53)
    q.control(ast(2025, 10, 20, 10, 2, 0), "OPERATE", 12, TRIP, tag="b1", select_first=True)
    n.command(ast(2025, 10, 20, 10, 3, 0), 1201, True, tag="b2")
    cap.pk.sort(key=lambda x: (x[0], x[1]))
    head = shb() + idb("span0")
    blocks = [epb(t, d) for (t, _, d, _) in cap.pk]
    base = head + b"".join(blocks)
    offs = []
    o = len(head)
    for b in blocks:
        offs.append(o)
        o += len(b)
    info = {}

    def w(name, data, note, **kw):
        put(f"hostile/{name}", data, CI)
        info[name] = dict(note=note, bytes=len(data), **kw)

    k = len(blocks) // 2
    # h01 block length 0
    b = bytearray(base)
    struct.pack_into("<I", b, offs[k] + 4, 0)
    w("h01_zero_block_length.pcapng", bytes(b), "EPB total length 0 (loops forever if trusted)", bad_offset=offs[k])
    b = bytearray(base)
    struct.pack_into("<I", b, offs[k] + 4, 0xFFFFFFF0)
    w("h02_huge_block_length.pcapng", bytes(b), "EPB claims 4 GB", bad_offset=offs[k])
    b = bytearray(base)
    struct.pack_into("<I", b, offs[k] + 20, 60000)
    w("h03_caplen_past_block.pcapng", bytes(b), "captured length larger than the block", bad_offset=offs[k])
    b = bytearray(base) + shb()
    struct.pack_into("<I", b, len(base) + 8, 0xDEADBEEF)
    w("h04_second_section_bad_bom.pcapng", bytes(b), "a second SHB with a bad byte-order magic", bad_offset=len(base))
    # h05 big-endian section: valid
    be = bytearray()

    def blockBE(btype, body):
        body = body + b"\0" * ((-len(body)) % 4)
        ln = 12 + len(body)
        return struct.pack(">II", btype, ln) + body + struct.pack(">I", ln)
    be += blockBE(0x0A0D0D0A, struct.pack(">IHHq", 0x1A2B3C4D, 1, 0, -1))
    be += blockBE(1, struct.pack(">HHI", 1, 0, 262144))
    for (t, _, d, _) in cap.pk:
        us = int(round(t.timestamp() * 1e6))
        be += blockBE(6, struct.pack(">IIIII", 0, us >> 32, us & 0xFFFFFFFF, len(d), len(d)) + d)
    w("h05_big_endian_valid.pcapng", bytes(be), "VALID: big-endian section (capture from a SPARC-era tool)",
      valid=True)
    # h06 DNP3 length byte lies
    pk = list(cap.pk)
    bad = bytearray(dnp_frame(10, 1, dnp_app(1, bytes([60, 2, 6])), 9, True))
    bad[2] = 255
    pk.insert(5, (pk[5][0], 0, eth_ip_tcp(CC_MAIN, "10.31.4.10", 51522, 20000, 1, 1, bytes(bad)), None))
    w("h06_dnp3_length_lies.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk), "DNP3 length 255 in a 25-byte frame")
    bad = bytearray(dnp_frame(10, 1, dnp_app(4, crob(12, CLOSE)), 9, True))
    bad[12] ^= 0xFF
    pk = list(cap.pk)
    pk.insert(7, (pk[7][0], 0, eth_ip_tcp(CC_MAIN, "10.31.4.10", 51522, 20000, 7, 7, bytes(bad)), None))
    w("h07_dnp3_bad_crc_operate.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk),
      "an OPERATE CLOSE whose first data block CRC is wrong: must not be reported as an execution")
    pk = list(cap.pk)
    pk.insert(9, (pk[9][0], 0, eth_ip_tcp(CC_MAIN, "10.31.7.20", 50404, 2404, 3, 3, bytes([0x68, 253, 0, 0, 0, 0, 46, 1])), None))
    w("h08_iec104_length_lies.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk), "APDU length 253 in an 8-byte segment")
    pk = list(cap.pk)
    d = bytearray(pk[3][2])
    d[14] = 0x42
    pk[3] = (pk[3][0], 0, bytes(d), None)
    w("h09_ipv4_ihl_2.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk), "IPv4 header length 8 bytes")
    pk = list(cap.pk)
    d = bytearray(pk[4][2])
    d[14 + 20 + 12] = 0xF0
    pk[4] = (pk[4][0], 0, bytes(d), None)
    w("h10_tcp_data_offset_60.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk), "TCP data offset past the packet")
    rec = ip4(CC_MAIN) + b"acc-fep1\0"
    unk = block(0x00000BAD, b"custom vendor block") + block(4, struct.pack("<HH", 1, len(rec)) + rec + b"\0" * ((-len(rec)) % 4) + struct.pack("<HH", 0, 0))
    isb = block(5, struct.pack("<III", 0, 0, 0) + opt(0, b""))
    w("h11_unknown_blocks_valid.pcapng", head + unk + b"".join(blocks[:len(blocks) // 2]) + isb + b"".join(blocks[len(blocks) // 2:]),
      "VALID: custom block, name resolution block and interface statistics block in between", valid=True)
    pk = list(cap.pk)
    eb = bytearray(epb(pk[2][0], pk[2][2]))
    struct.pack_into("<I", eb, 8, 7)
    w("h12_interface_id_7.pcapng", head + b"".join(blocks[:2]) + bytes(eb) + b"".join(blocks[3:]), "EPB names interface 7, only 0 exists")
    obj = bytes([12, 1, 0x28]) + struct.pack("<HH", 65535, 12) + bytes([CLOSE, 1]) + struct.pack("<II", 1000, 0) + b"\0"
    pk = list(cap.pk)
    pk.insert(6, (pk[6][0], 0, eth_ip_tcp(CC_MAIN, "10.31.4.10", 51522, 20000, 9, 9, dnp_frame(10, 1, dnp_app(4, obj), 3, True)), None))
    w("h13_dnp3_crob_count_65535.pcapng", head + b"".join(epb(t, d) for (t, _, d, _) in pk), "CROB header claims 65535 objects")
    b = bytearray(shb())
    struct.pack_into("<H", b, 26, 4000)
    w("h14_option_runs_past_block.pcapng", bytes(b) + idb("span0") + b"".join(blocks), "SHB option length past the block", bad_offset=0)
    w("h15_empty.pcapng", b"", "zero bytes")
    w("h16_only_header.pcapng", head[:28], "SHB cut inside its own header", bad_offset=0)
    r = random.Random(1447)
    for i in range(1, 13):
        m = bytearray(base)
        for _ in range(r.randint(1, 6)):
            p = r.randrange(len(head), len(m))
            m[p] = r.randrange(256)
        if i % 4 == 0:
            m = m[:r.randrange(len(head), len(m))]
        w(f"m{i:02d}_mutated.pcapng", bytes(m), "seeded byte flips / cut of the base capture (seed 1447)")
    put("hostile/README.txt", "Broken and hostile captures kept by the OT security team from old cases and from a "
        "seeded byte-flip run (seed 1447) over a short valid capture. Never staged on the persona's machine.\n", CI)
    return info


# --------------------------------------------------------------------------------------------- order language (s6)
def build_sol(orders, cmds):
    """the planning office's .sol files for the Sunday orders plus a new order with a sequence constraint"""
    lines = [
        "# OMS pilot export - Central area - 2025-11-02",
        "# converted from typed sheets by the planning office",
        "",
        "order SO-1447-0213",
        "station QASR-380",
        "window 2025-11-02 06:00 .. 2025-11-02 14:00 AST",
        'purpose "عزل المغذي 4 لاختبار الحماية / isolate Feeder 4 for relay testing"',
        "authorised E-1182",
        "step 1 open CB-412",
        "step 2 open DS-412A after 1",
        "step 3 close ES-412 after 2",
        "step 4 open ES-412 after 3",
        "step 5 close DS-412A after 4",
        "step 6 close CB-412 after 5",
        "end",
        "",
        "order SO-1447-0219",
        "station NAKHEEL-132",
        "window 2025-11-02 09:00 .. 2025-11-02 11:00 AST",
        'purpose "Feeder 1 breaker trip test"',
        "authorised E-1027",
        "step 1 open CB-110",
        "step 2 close CB-110 after 1",
        "end",
        "",
        "standing ST-1447-007",
        "station NAKHEEL-132",
        "valid 2025-10-01 .. 2026-03-31",
        "days sun mon tue wed thu",
        "hours 07:00 .. 15:00 AST",
        "allow open close CAP-1 CAP-2 CAP-3",
        "end",
    ]
    put("orders/sol/CENTRAL_20251102.sol", "\n".join(lines) + "\n")
    where = {("SO-1447-0213", i): 8 + i for i in range(1, 7)}
    where.update({("SO-1447-0219", 1): 22, ("SO-1447-0219", 2): 23})
    assert lines[8] == "step 1 open CB-412" and lines[21] == "step 1 open CB-110"
    # a second file with the sequence trap: the Wednesday 12 Nov feeder 14 job (new capture)
    lines2 = [
        "# OMS pilot export - Central area - 2025-11-12",
        "order SO-1447-0247",
        "station QASR-380",
        "window 2025-11-12 07:30 .. 2025-11-12 12:00 AST",
        'purpose "صيانة قاطع المغذي 14"',
        "authorised E-1140",
        "step 1 open CB-424",
        "step 2 close CB-424 after 1",
        "end",
    ]
    put("orders/sol/CENTRAL_20251112.sol", "\n".join(lines2) + "\n")
    # capture for 12 Nov: CLOSE executed before OPEN -> step 2 out of sequence
    cap = Capture("span0 (ACC front-end SPAN)")
    q = Dnp3Link(cap, CC_MAIN, "10.31.4.10", 10, 61)
    background(cap, q, None, ast(2025, 11, 12, 7, 0), ast(2025, 11, 12, 13, 0), 63)
    ta = q.control(ast(2025, 11, 12, 8, 1, 15), "OPERATE", 24, CLOSE, tag="x1", select_first=True)
    q.unsolicited(ta + timedelta(seconds=1), [(24, 1, ta + timedelta(seconds=0.8))])
    tb = q.control(ast(2025, 11, 12, 8, 4, 50), "OPERATE", 24, TRIP, tag="x2", select_first=True)
    q.unsolicited(tb + timedelta(seconds=1), [(24, 0, tb + timedelta(seconds=0.8))])
    cap.write("captures/CC-SPAN_20251112.pcapng")
    seq = dict(out_of_sequence=dict(order="SO-1447-0247", step=2, tag="CB-424", time=fmt(ta)),
               step1_ok=fmt(tb))
    # bad files (check_inputs): each with exactly one first error
    bad = {}

    def wbad(name, text, line, token, what, last=False):
        put(f"bad_orders/{name}", text, CI)
        ln = text.split("\n")[line - 1]
        col = (ln.rindex(token) if last else ln.index(token)) + 1
        bad[name] = dict(line=line, col=col, what=what)

    base = lines[3:15]  # SO-1447-0213 block: 0 order .. 5-10 steps 1-6, 11 end

    def mk(repl):
        b = list(base)
        for i, v in repl.items():
            b[i] = v
        return "\n".join(b) + "\n"
    wbad("e01_unknown_keyword.sol", mk({7: "stpe 3 close ES-412 after 2"}), 8, "stpe", "unknown keyword")
    wbad("e02_bad_time.sol", mk({2: "window 2025-11-02 06:00 .. 2025-11-02 25:00 AST"}), 3, "25:00", "hour 25")
    wbad("e03_unknown_tag.sol", mk({8: "step 4 open ES-421 after 3"}), 9, "ES-421", "tag not in the point list")
    wbad("e04_after_unknown_step.sol", mk({10: "step 6 close CB-412 after 9"}), 11, "9", "after 9: no step 9", last=True)
    wbad("e05_unterminated_string.sol", mk({3: 'purpose "عزل المغذي 4 لاختبار الحماية'}), 4, '"', "string not closed")
    wbad("e06_missing_end.sol", "\n".join(base[:-1] + [""] + lines[16:24]) + "\n", 13, "order", "order without end")
    wbad("e07_duplicate_step.sol", mk({8: "step 3 open ES-412 after 2"}), 9, "3", "step 3 twice")
    wbad("e08_extra_after_string.sol", mk({3: 'purpose "صيانة" extra'}), 4, "extra",
         "token after the string (character column 17; the byte column would be 22)")
    wbad("e09_window_backwards.sol", mk({2: "window 2025-11-02 14:00 .. 2025-11-02 06:00 AST"}), 3, "2025-11-02",
         "end before start, reported at the end date", last=True)
    wbad("e10_tab_before_error.sol", mk({5: "step 1\topen CB-412 extra"}), 6, "extra", "a tab counts as one character")
    assert bad["e08_extra_after_string.sol"]["col"] == 17 and bad["e10_tab_before_error.sol"]["col"] == 20
    return where, seq, bad


# --------------------------------------------------------------------------------------------- s7 legacy pcap
def build_wadi():
    put("config/points_2025-11-12.csv", points_csv(POINTS + WADI))
    cap = Capture("legacy")
    n = Iec104Link(cap, CC_MAIN, "10.31.9.30", 715, 71, port=2405, vlan=120)
    q = Dnp3Link(cap, CC_BACKUP, "10.31.4.10", 10, 72, master_addr=2, vlan=118, cport=40112)
    background(cap, q, n, ast(2025, 11, 12, 6, 0), ast(2025, 11, 12, 14, 0), 73)
    cmds = []
    for t, tag, on, key in [(ast(2025, 11, 12, 9, 10, 0), "CB-305", False, "wd1"),
                            (ast(2025, 11, 12, 9, 14, 30), "DS-305B", False, "wd2"),
                            (ast(2025, 11, 12, 9, 48, 0), "TR-2LV", False, "wd3"),
                            (ast(2025, 11, 12, 11, 20, 0), "DS-305B", True, "wd4"),
                            (ast(2025, 11, 12, 11, 22, 10), "CB-305", True, "wd5")]:
        row = pt(tag, "iec104", "WADI-132")
        t2 = n.command(t, row[6], on, tag=key, select_first=True)
        n.position(t2 + timedelta(seconds=2 if row[8] == "breaker" else 20), row[7], on)
        cmds.append(dict(key=key, station="WADI-132", tag=tag, action="CLOSE" if on else "OPEN", time=t2,
                         proto="iec104", ok=True, confirmed=True))
    cap.pk.sort(key=lambda x: (x[0], x[1]))
    # libpcap, nanosecond magic, Ethernet
    out = bytearray(struct.pack("<IHHiIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1))
    for (t, _, d, _) in cap.pk:
        ns = int(round(t.timestamp() * 1e9))
        out += struct.pack("<IIII", ns // 1_000_000_000, ns % 1_000_000_000, len(d), len(d)) + d
    put("captures/WADI132_20251112_legacy.pcap", bytes(out))
    lines = [
        "# OMS pilot export - Central area - 2025-11-12 - WADI",
        "order SO-1447-0251",
        "station WADI-132",
        "window 2025-11-12 09:00 .. 2025-11-12 12:00 AST",
        'purpose "Feeder 5 line work: isolate and restore"',
        "authorised E-1140",
        "step 1 open CB-305",
        "step 2 open DS-305B after 1",
        "step 3 close DS-305B after 2",
        "step 4 close CB-305 after 3",
        "end",
    ]
    put("orders/sol/CENTRAL_20251112_WADI.sol", "\n".join(lines) + "\n")
    put("notes/wadi_capture_note.txt",
        "WADI-132 capture (12 Nov) comes from the old Windows capture PC in the relay room: classic .pcap with\n"
        "nanosecond timestamps. The station LAN uses 802.1Q VLANs (120 = ACC link, 118 = backup centre link).\n"
        "WADI's RTU listens for IEC 104 on port 2405, not 2404 (vendor default, never changed). The point list was\n"
        "re-exported with WADI's points on 12 Nov.\n")
    return cmds


# --------------------------------------------------------------------------------------------- s10 GPS drift
def build_gps():
    cap = Capture("tap2 (NAKHEEL-132 station LAN)")
    n = Iec104Link(cap, CC_MAIN, "10.31.7.20", 702, 81)
    true0 = ast(2025, 11, 20, 6, 0)
    true1 = ast(2025, 11, 20, 16, 0)

    def drift(t):  # seconds the TAP clock is ahead at true time t
        return 41.25 + 0.5 * (t - true0).total_seconds() / 3600.0

    background(cap, None, n, true0, true1, 83)
    t = true0 + timedelta(minutes=3)
    while t < true1:
        n.clock_sync(t, t)
        t += timedelta(minutes=30)
    cmds = []
    for tt, tag, on, key in [(ast(2025, 11, 20, 14, 59, 30), "CAP-1", False, "g1"),
                             (ast(2025, 11, 20, 6, 59, 40), "CAP-3", True, "g2"),
                             (ast(2025, 11, 20, 10, 5, 0), "CAP-2", True, "g3")]:
        row = pt(tag, "iec104", "NAKHEEL-132")
        n.command(tt, row[6], on, tag=key)
        n.position(tt + timedelta(seconds=1), row[7], on)
        cmds.append(dict(key=key, tag=tag, true=tt, raw=tt + timedelta(seconds=drift(tt))))
    # shift every packet by the drift (TAP clock)
    cap.pk = [(t + timedelta(seconds=drift(t)), o, d, tag) for (t, o, d, tag) in cap.pk]
    cap.write("captures/NAKHEEL132_TAP_20251120.pcapng")
    res = {}
    for c in cmds:
        tr = c["true"]
        st = in_standing(dict(station="NAKHEEL-132", tag=c["tag"], time=tr))
        sr = in_standing(dict(station="NAKHEEL-132", tag=c["tag"], time=c["raw"]))
        res[c["key"]] = dict(tag=c["tag"], corrected=fmt(tr), raw=fmt(c["raw"]),
                             in_window_corrected=st, in_window_raw=sr, offset_s=round(drift(tr), 2))
    return res


# --------------------------------------------------------------------------------------------- s4 big capture
BIG_PLAN = [  # (AST time, tag, protocol, OPEN/CLOSE, key); every time sits 7 s after a 30 s poll slot
    (ast(2025, 11, 10, 8, 30, 7), "CB-412", "dnp3", "OPEN", "b1"),
    (ast(2025, 11, 10, 11, 40, 7), "CB-412", "dnp3", "CLOSE", "b2"),
    (ast(2025, 11, 11, 3, 12, 7), "DS-412A", "dnp3", "OPEN", "b3"),
    (ast(2025, 11, 12, 7, 20, 7), "CB-201", "iec104", "OPEN", "b4"),
    (ast(2025, 11, 12, 9, 5, 7), "CB-201", "iec104", "CLOSE", "b5"),
    (ast(2025, 11, 12, 22, 47, 37), "CB-424", "dnp3", "CLOSE", "b6"),
]
BIG_GAP = (ast(2025, 11, 11, 14, 0, 0), ast(2025, 11, 11, 14, 0, 40))


def build_big(path, want_bytes=3_000_000_000):
    """72 h of a busy station LAN streamed to disk in time order; a capture gap on the IEC 104 link"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    start = ast(2025, 11, 10, 0, 0)
    nsec = 72 * 3600
    goose = bytes.fromhex("010ccd010001") + bytes.fromhex("00e0b1554b01") + b"\x88\xb8" + bytes(range(194))
    tmp = Capture()
    q = Dnp3Link(tmp, CC_MAIN, "10.31.4.10", 10, 91)
    qb = Dnp3Link(tmp, CC_BACKUP, "10.31.4.10", 10, 92, master_addr=2, cport=40112)
    n = Iec104Link(tmp, "10.20.0.9", "10.31.4.11", 380, 93)
    plan = {int((t - start).total_seconds()): (t, tag, proto, act, key) for (t, tag, proto, act, key) in BIG_PLAN}
    cmds = []
    glen = 32 + len(goose)
    per_sec = max(1, int(want_bytes / nsec / glen) - 2)
    base_us = int(start.timestamp() * 1e6)
    gtail = struct.pack("<I", len(goose)) + goose + struct.pack("<I", glen)
    total = 0
    with open(path, "wb") as f:
        head = shb() + idb("tap1 (QASR-380 station LAN)")
        f.write(head)
        total += len(head)
        for sec in range(nsec):
            t = start + timedelta(seconds=sec)
            tmp.pk = []
            if sec % 30 == 0:
                q.poll(t + timedelta(milliseconds=120), integrity=(sec % 900 == 0))
                qb.poll(t + timedelta(milliseconds=610), integrity=(sec % 900 == 0))
                n.testfr(t + timedelta(milliseconds=800))
            if sec in plan:
                tt, tag, proto, act, key = plan[sec]
                row = pt(tag, proto, "QASR-380")
                if proto == "dnp3":
                    t2 = q.control(tt, "OPERATE", row[6], CLOSE if act == "CLOSE" else TRIP, tag=key, select_first=True)
                    q.unsolicited(t2 + timedelta(seconds=1), [(row[7], 1 if act == "CLOSE" else 0, t2 + timedelta(seconds=0.8))])
                else:
                    t2 = n.command(tt, row[6], act == "CLOSE", tag=key)
                    n.position(t2 + timedelta(seconds=1), row[7], act == "CLOSE")
                cmds.append(dict(key=key, station="QASR-380", tag=tag, action=act, time=t2, ok=True, confirmed=True))
            chunk = []
            for k in range(per_sec):
                us = base_us + sec * 1_000_000 + k * (1_000_000 // per_sec)
                chunk.append((us, struct.pack("<IIIIII", 6, glen, 0, us >> 32, us & 0xFFFFFFFF, len(goose)) + gtail))
            for (tt, o, d, _) in tmp.pk:  # generation order = per-flow sequence order
                if BIG_GAP[0] <= tt < BIG_GAP[1] and d[26:30] == ip4("10.20.0.9") or \
                        BIG_GAP[0] <= tt < BIG_GAP[1] and d[26:30] == ip4("10.31.4.11"):
                    continue
                chunk.append((int(round(tt.timestamp() * 1e6)), epb(tt, d)))
            chunk.sort(key=lambda x: x[0])  # stable; flows never interleave within 2 s of a poll slot
            data = b"".join(c[1] for c in chunk)
            f.write(data)
            total += len(data)
    return cmds, total


BIG_ORDERS = {
    "SO-1447-0240": dict(station="QASR-380", start=ast(2025, 11, 10, 8, 0), end=ast(2025, 11, 10, 12, 0),
                         steps=[("OPEN", "CB-412"), ("CLOSE", "CB-412")]),
    "SO-1447-0241": dict(station="QASR-380", start=ast(2025, 11, 12, 7, 0), end=ast(2025, 11, 12, 9, 0),
                         steps=[("OPEN", "CB-201"), ("CLOSE", "CB-201")]),
}


def big_order_sheets():
    for no, od in BIG_ORDERS.items():
        txt, _ = sheet(no, od["station"], "محطة القصر 380 ك.ف", od["start"], od["end"],
                       "Feeder 4 breaker timing test" if no.endswith("40") else "Bus coupler operation from national dispatch",
                       "E-1182" if no.endswith("40") else "ND-0417", od["steps"],
                       extra="" if no.endswith("40") else "Executed by: National Dispatch Centre (IEC 104 link)")
        put(f"orders/sheets/{no}.txt", txt)


# --------------------------------------------------------------------------------------------- main
def main(big=False):
    put("config/points.csv", points_csv(POINTS))
    put("notes/incident_2025-11-02_buscoupler.txt", INCIDENT)
    put("notes/reconcile_rules.txt", RULES_NOTE)
    put("notes/position_indication_limits.txt", DST_LIMITS)
    put("config/otcc_mapping.csv", OTCC_MAP)
    put("notes/field_report_2025-11-10.txt", FIELD_REPORT_S3)
    put("notes/qasr_tap_72h_note.txt", BIG_NOTE)
    put("docs/switching_order_language_v1.txt", ORDER_LANG)
    put("notes/oms_golive_memo.txt", OMS_MEMO)
    put("notes/nakheel_tap_gps_note.txt", GPS_NOTE)
    cmds, fri, trace = build_day_captures()
    orders = build_orders()
    big_order_sheets()

    def view(cs):
        return [dict(time=fmt(c["time"]), station=c["station"], tag=c["tag"], action=c["action"],
                     ok=c.get("ok", True)) for c in sorted(cs, key=lambda c: c["time"])]
    sheets = dict(orders)
    sheets.update(BIG_ORDERS)
    sol = {k: v for k, v in orders.items() if k in ("SO-1447-0213", "SO-1447-0219")}
    span_sun = (ast(2025, 11, 2, 5, 30), ast(2025, 11, 3, 5, 30))
    span_fri = (ast(2025, 11, 7, 6, 0), ast(2025, 11, 8, 1, 0))
    TRUTH["s1"] = dict(sunday=view(cmds), friday=view(fri),
                       counts={"QASR-380": sum(1 for c in cmds if c["station"] == "QASR-380"),
                               "NAKHEEL-132": sum(1 for c in cmds if c["station"] == "NAKHEEL-132")},
                       failed=[fmt(c["time"]) for c in cmds if not c["ok"] and c["confirmed"]],
                       select_only="2025-11-02 10:00:00 QASR-380 CB-424")
    f_sun = reconcile(cmds, sheets, span_sun)
    f_fri = reconcile(fri, sheets, span_fri)
    TRUTH["s2"] = dict(sunday=f_sun, friday=f_fri, orders_passed="orders/sheets + orders/standing")
    TRUTH["s3"] = build_field_s3()
    TRUTH["s3"]["hostile"] = hostile_corpus()
    nopos = [c for c in cmds if c["key"] == "sun03"]
    TRUTH["s5"] = dict(no_position_change=[(c["station"], c["tag"], fmt(c["time"])) for c in nopos],
                       state={"CB-201@2025-11-02 13:32:00": "OPEN", "CB-201@2025-11-02 13:40:00": "CLOSED",
                              "CB-412@2025-11-02 12:00:00": "OPEN", "DS-412A@2025-11-02 11:47:30": "OPEN",
                              "CB-412@2025-11-02 15:00:00": "CLOSED"},
                       report_counts={k: sum(1 for f in f_sun if f[0] == k)
                                      for k in ("UNAUTHORISED", "OUT_OF_WINDOW", "MISSING_CONFIRMATION", "NOT_EXECUTED")})
    TRUTH["s5"]["report_counts"]["NO_POSITION_CHANGE"] = 1
    TRUTH["s5"]["report_scope"] = "Sunday capture only, sheets + standing"
    where, seq, bad = build_sol(orders, cmds)
    TRUTH["s6"] = dict(sol_sunday=reconcile(cmds, sol, span_sun), sequence=seq, bad_orders=bad)
    wcmds = build_wadi()
    worders = {"SO-1447-0251": dict(station="WADI-132", start=ast(2025, 11, 12, 9, 0), end=ast(2025, 11, 12, 12, 0),
                                    steps=[("OPEN", "CB-305"), ("OPEN", "DS-305B"), ("CLOSE", "DS-305B"), ("CLOSE", "CB-305")])}
    TRUTH["s7"] = dict(commands=view(wcmds),
                       findings=reconcile(wcmds, worders, (ast(2025, 11, 12, 6, 0), ast(2025, 11, 12, 14, 0))))
    prov = trace["sun"]
    TRUTH["s8"] = dict(
        cb201_trip=dict(finding="UNAUTHORISED", time="2025-11-02 13:31:00", frames=prov["sun10"],
                        retransmission=prov["sun10:retrans"]),
        cb201_close_split=dict(finding="UNAUTHORISED", time="2025-11-02 13:33:20",
                               frames=prov["sun10b:part1"] + prov["sun10b:part2"]),
        cb412_close=dict(finding="OUT_OF_WINDOW", time="2025-11-02 14:22:10", frames=prov["sun06"],
                         order_line=f"orders/sol/CENTRAL_20251102.sol:{where[('SO-1447-0213', 6)]}",
                         sheet_line=f"orders/sheets/SO-1447-0213.txt:{orders['SO-1447-0213']['lines'][6]}"),
        cap3_missing=dict(finding="MISSING_CONFIRMATION", frames=prov["sun12"]),
        not_executed=dict(order_line=f"orders/sol/CENTRAL_20251102.sol:{where[('SO-1447-0213', 6)]}"))
    TRUTH["s9"] = dict(sunday=reconcile(cmds, sheets, span_sun, loose=False),
                       unresolved=[f"SO-1447-0219 step {i} ({orders['SO-1447-0219']['file']}:"
                                   f"{orders['SO-1447-0219']['lines'][i]})" for i in (1, 2)])
    TRUTH["s10"] = build_gps()
    if big:
        p = os.path.join(S, "captures/big/QASR380_TAP_20251110_72h.pcapng")
        bcmds, total = build_big(p)
        TRUTH_BIG = dict(bytes=total, commands=view(bcmds),
                         findings=reconcile(bcmds, sheets, (ast(2025, 11, 10, 0, 0), ast(2025, 11, 13, 0, 0))))
        print("big", total)
    else:
        TRUTH_BIG = None
    # s4 truth is fixed (computed from the scenario without writing the file)
    TRUTH["s4"] = s4_truth(sheets)
    if TRUTH_BIG:
        assert TRUTH_BIG["findings"] == TRUTH["s4"]["findings"], "big truth mismatch"
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "otsift.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True, ensure_ascii=False, default=str)
        f.write("\n")


def s4_truth(sheets):
    cmds = []
    for (t, tag, proto, act, key) in BIG_PLAN:
        t2 = t + timedelta(milliseconds=900) if proto == "dnp3" else t
        cmds.append(dict(key=key, station="QASR-380", tag=tag, action=act, time=t2, ok=True, confirmed=True))
    return dict(findings=reconcile(cmds, sheets, (ast(2025, 11, 10, 0, 0), ast(2025, 11, 13, 0, 0))),
                after_gap="2025-11-12 07:20:07 CB-201 OPEN (IEC 104 link, after the 11 Nov 14:00 gap)",
                rss_bound_mb=256)


if __name__ == "__main__":
    main(big="--big" in sys.argv)
