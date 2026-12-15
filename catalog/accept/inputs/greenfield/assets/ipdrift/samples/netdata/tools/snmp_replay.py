#!/usr/bin/env python3
"""snmp_replay.py - answer SNMP v2c GET / GETNEXT / GETBULK from a recorded walk, on localhost UDP.

I recorded hq-core1 with `snmpwalk -v2c -c <community> -ObentU hq-core1 .1.3.6.1.2.1.1`, `... .1.3.6.1.2.1.17` and
`... .1.3.6.1.2.1.31.1.1.1.1` and turned it into snmpsim's .snmprec layout (OID|type|value, sorted by OID), so the
poller can be tried at my desk without the switch. Types used: 2 INTEGER, 4 OCTET STRING, 4x hex string,
6 OID, 64 IpAddress, 65 Counter32, 66 Gauge32, 67 TimeTicks.

    python3 tools/snmp_replay.py snmp/hq-core1.snmprec --port 16100 --community ykf-ro-2019

Like the real switch it drops packets with the wrong community (no answer at all), only speaks v2c, and listens on
127.0.0.1 only. --delay-ms adds a reply delay (the terminal VPN is about 400 ms). Stop it with Ctrl-C.
Standard library only.
"""
import argparse
import bisect
import socket
import sys
import time


# ---------------------------------------------------------------- BER
def enc_len(n):
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def tlv(tag, body):
    return bytes([tag]) + enc_len(len(body)) + body


def enc_int(v, tag=0x02):
    if v == 0:
        b = b"\x00"
    else:
        b = v.to_bytes((v.bit_length() + 8) // 8, "big", signed=True) if tag == 0x02 else \
            v.to_bytes(max(1, (v.bit_length() + 7) // 8), "big")
        if tag != 0x02 and b[0] & 0x80:
            b = b"\x00" + b
    return tlv(tag, b)


def enc_oid(oid):
    parts = [int(x) for x in oid.split(".")]
    body = bytes([40 * parts[0] + parts[1]])
    for p in parts[2:]:
        chunk = [p & 0x7F]
        p >>= 7
        while p:
            chunk.append(0x80 | (p & 0x7F))
            p >>= 7
        body += bytes(reversed(chunk))
    return tlv(0x06, body)


def dec(buf, i):
    tag = buf[i]
    ln = buf[i + 1]
    j = i + 2
    if ln & 0x80:
        k = ln & 0x7F
        ln = int.from_bytes(buf[j:j + k], "big")
        j += k
    return tag, buf[j:j + ln], j + ln


def dec_int(b):
    return int.from_bytes(b, "big", signed=True)


def dec_oid(b):
    parts = [b[0] // 40, b[0] % 40]
    v = 0
    for x in b[1:]:
        v = (v << 7) | (x & 0x7F)
        if not x & 0x80:
            parts.append(v)
            v = 0
    return ".".join(str(p) for p in parts)


def enc_value(typ, val):
    if typ == "2":
        return enc_int(int(val))
    if typ == "4":
        return tlv(0x04, val.encode("utf-8"))
    if typ == "4x":
        return tlv(0x04, bytes.fromhex(val))
    if typ == "6":
        return enc_oid(val)
    if typ == "64":
        return tlv(0x40, bytes(int(x) for x in val.split(".")))
    if typ in ("65", "66", "67"):
        return enc_int(int(val), {"65": 0x41, "66": 0x42, "67": 0x43}[typ])
    raise ValueError("unsupported type " + typ)


# ---------------------------------------------------------------- the recorded walk
def load(path):
    recs = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        oid, typ, val = line.split("|", 2)
        recs.append((tuple(int(x) for x in oid.split(".")), oid, typ, val))
    recs.sort()
    return recs


class Walk:
    def __init__(self, recs):
        self.recs = recs
        self.keys = [r[0] for r in recs]
        self.by_oid = {r[1]: r for r in recs}

    def get(self, oid):
        r = self.by_oid.get(oid)
        return (oid, enc_value(r[2], r[3])) if r else (oid, tlv(0x80, b""))   # noSuchObject

    def next(self, oid):
        k = tuple(int(x) for x in oid.split("."))
        i = bisect.bisect_right(self.keys, k)
        if i >= len(self.recs):
            return oid, tlv(0x82, b"")                                       # endOfMibView
        r = self.recs[i]
        return r[1], enc_value(r[2], r[3])


def answer(walk, pkt, community):
    tag, msg, _ = dec(pkt, 0)
    if tag != 0x30:
        return None
    t, ver, i = dec(msg, 0)
    if dec_int(ver) != 1:
        return None                         # v2c only
    t, comm, i = dec(msg, i)
    if comm.decode("utf-8", "replace") != community:
        return None                         # wrong community: silence, like the switch
    pdu_tag, pdu, _ = dec(msg, i)
    t, reqid, j = dec(pdu, 0)
    t, a1, j = dec(pdu, j)
    t, a2, j = dec(pdu, j)
    t, vbl, _ = dec(pdu, j)
    oids = []
    k = 0
    while k < len(vbl):
        t, vb, k = dec(vbl, k)
        t2, o, _ = dec(vb, 0)
        oids.append(dec_oid(o))
    out = []
    if pdu_tag == 0xA0:
        out = [walk.get(o) for o in oids]
    elif pdu_tag == 0xA1:
        out = [walk.next(o) for o in oids]
    elif pdu_tag == 0xA5:
        nonrep, maxrep = max(0, dec_int(a1)), max(0, dec_int(a2))
        out = [walk.next(o) for o in oids[:nonrep]]
        cur = oids[nonrep:]
        for _ in range(maxrep):
            if not cur:
                break
            step = [walk.next(o) for o in cur]
            out += step
            cur = [o for o, v in step if v[0] != 0x82]
            if len(cur) < len(step):
                break
    else:
        return None
    body = b"".join(tlv(0x30, enc_oid(o) + v) for o, v in out)
    resp = tlv(0xA2, tlv(0x02, reqid) + enc_int(0) + enc_int(0) + tlv(0x30, body))
    return tlv(0x30, enc_int(1) + tlv(0x04, comm) + resp)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("walk", help="recorded walk in .snmprec layout")
    ap.add_argument("--port", type=int, default=16100)
    ap.add_argument("--community", default="ykf-ro-2019")
    ap.add_argument("--delay-ms", type=int, default=0)
    a = ap.parse_args()
    walk = Walk(load(a.walk))
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", a.port))
    print("snmp_replay: %d OIDs from %s on 127.0.0.1:%d" % (len(walk.recs), a.walk, a.port), file=sys.stderr, flush=True)
    try:
        while True:
            pkt, addr = s.recvfrom(65535)
            try:
                r = answer(walk, pkt, a.community)
            except (IndexError, ValueError):
                r = None
            if r is not None:
                if a.delay_ms:
                    time.sleep(a.delay_ms / 1000.0)
                s.sendto(r, addr)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
