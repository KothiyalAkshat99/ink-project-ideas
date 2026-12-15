#!/usr/bin/env python3
"""pktgen assets: CCSDS space packets for a fictional two-satellite cubesat mission (NILA-1, NILA-2).

Stdlib only, deterministic (fixed seeds). Writes samples/, check_inputs/ and truth/pktgen.json next to gen/.
Every packet is built from field values chosen here; truth is those values, never a re-decode.

Packet: CCSDS 133.0-B-2 primary header (6 bytes) + mission secondary header (TM 13 bytes PUS-C style with CUC 4+2
time since 2020-01-01T00:00:00Z; TC 5 bytes) + user data (big-endian, MSB-first bit fields) + CRC-16/CCITT-FALSE.
Ground pass files wrap each packet in a station record: ASM 1ACFFC1D, ERT seconds (u32 Unix), ERT ms (u16), length.
"""
import json
import random
import struct
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, CI, TR = ROOT / "samples", ROOT / "check_inputs", ROOT / "truth"
EPOCH = datetime(2020, 1, 1, tzinfo=timezone.utc)
IST = timezone(timedelta(hours=5, minutes=30))
ASM = bytes.fromhex("1ACFFC1D")
TRUTH = {}

MODE = "0:SAFE,1:IDLE,2:SUN,3:NADIR,4:IMAGING,5:DOWNLINK"
# (name, type, attrs) ; type uN / iN / padN ; attrs: scale, unit, enum, c_name, range
HK1 = [("obc_temp", "i16", dict(scale="0.01", unit="degC")), ("batt_v", "u16", dict(scale="0.001", unit="V")),
       ("batt_i", "i16", dict(scale="0.001", unit="A")), ("mode", "u8", dict(enum=MODE)), ("reset_count", "u8", {}),
       ("sun_flags", "u6", {}), ("_", "pad2", {}), ("wheel_rpm_x", "i16", dict(unit="rpm")),
       ("wheel_rpm_y", "i16", dict(unit="rpm")), ("wheel_rpm_z", "i16", dict(unit="rpm")), ("uptime", "u32", dict(unit="s"))]
HK2 = [("obc_temp", "i16", dict(scale="0.01", unit="degC")), ("batt_v", "u16", dict(scale="0.001", unit="V")),
       ("batt_i", "i16", dict(scale="0.001", unit="A")), ("mode", "u8", dict(enum=MODE)), ("fsw_build", "u16", {}),
       ("reset_count", "u16", {}), ("sun_flags", "u6", {}), ("navic_lock", "u1", {}), ("_", "pad1", {}),
       ("wheel_rpm_x", "i16", dict(unit="rpm")), ("wheel_rpm_y", "i16", dict(unit="rpm")),
       ("wheel_rpm_z", "i16", dict(unit="rpm")), ("uptime", "u32", dict(unit="s")), ("heater_duty", "u8", dict(unit="%"))]
ADCS = [("q0", "i32", dict(scale="0.000000001")), ("q1", "i32", dict(scale="0.000000001")),
        ("q2", "i32", dict(scale="0.000000001")), ("q3", "i32", dict(scale="0.000000001")),
        ("rate_x", "i16", dict(scale="0.001", unit="deg/s")), ("rate_y", "i16", dict(scale="0.001", unit="deg/s")),
        ("rate_z", "i16", dict(scale="0.001", unit="deg/s")),
        ("adcs_mode", "u4", dict(enum="0:DETUMBLE,1:SUN_ACQ,2:NADIR,3:TARGET")), ("sun_valid", "u1", {}),
        ("mag_valid", "u1", {}), ("star_valid", "u1", {}), ("_", "pad1", {})]
EPS = [(f"panel_i_{p}", "u12", dict(scale="0.001", unit="A")) for p in ("px", "mx", "py", "my", "pz", "mz")] + [
    ("bus_v", "u14", dict(scale="0.002", unit="V")), ("batt_temp", "i10", dict(scale="0.1", unit="degC")),
    ("charge_state", "u2", dict(enum="0:BULK,1:ABSORB,2:FLOAT,3:OFF")), ("_", "pad6", {})]
NAVIC = [("navic_week", "u16", {}), ("tow_ms", "u32", dict(unit="ms")), ("lat", "i32", dict(scale="0.0000001", unit="deg")),
         ("lon", "i32", dict(scale="0.0000001", unit="deg")), ("alt", "i32", dict(scale="0.001", unit="m")),
         ("sats_used", "u5", {}), ("fix_type", "u3", dict(enum="0:NONE,1:FIX2D,2:FIX3D,3:FIX3D_NAVIC_GPS"))]
PAY = [("img_mode", "u8", dict(enum="0:OFF,1:STANDBY,2:CAPTURE,3:READOUT", c_name="IMG_MODE")),
       ("frame_count", "u32", dict(c_name="frameCnt")), ("ccd_temp_raw", "u12", dict(unit="count", c_name="ccdTempAdc")),
       ("focus_step", "i12", dict(c_name="focusStep"))]
TC_MODE = [("mode", "u8", dict(enum=MODE)), ("duration_s", "u16", dict(unit="s", range="0..3600"))]
TC_WHEEL = [("wheel", "u2", dict(enum="0:X,1:Y,2:Z")), ("_", "pad6", {}), ("rpm", "i16", dict(unit="rpm", range="-6000..6000"))]

PACKETS = [  # (apid, name, kind, service, subtype, layout)
    (0x064, "hk", "tm", 3, 25, HK1), (0x065, "navic", "tm", 3, 26, NAVIC), (0x0C8, "adcs", "tm", 3, 27, ADCS),
    (0x12C, "eps", "tm", 3, 28, EPS), (0x1F4, "payload_status", "tm", 210, 1, PAY),
    (0x3E8, "tc_set_mode", "tc", 200, 1, TC_MODE), (0x3E9, "tc_wheel_target", "tc", 200, 2, TC_WHEEL)]
FSW23 = datetime(2025, 6, 12, 6, 40, 0, tzinfo=timezone.utc)


def bits_of(t):
    return int(t[3:]) if t.startswith("pad") else int(t[1:])


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


class Bits:
    def __init__(self):
        self.v, self.n = 0, 0

    def put(self, val, nb):
        val &= (1 << nb) - 1
        self.v = (self.v << nb) | val
        self.n += nb

    def bytes(self):
        assert self.n % 8 == 0, self.n
        return self.v.to_bytes(self.n // 8, "big") if self.n else b""


def eng(raw, attrs):
    if "scale" in attrs:
        sc = Decimal(attrs["scale"])
        return format((Decimal(raw) * sc).quantize(sc), "f")
    if "enum" in attrs:
        return dict(x.split(":") for x in attrs["enum"].split(","))[str(raw)]
    return str(raw)


def pack_fields(layout, raws):
    b = Bits()
    for name, t, _a in layout:
        nb = bits_of(t)
        b.put(0 if t.startswith("pad") else raws[name], nb)
    return b.bytes()


def obt_of(dt):
    s = (dt - EPOCH).total_seconds()
    coarse = int(s)
    fine = int(round((s - coarse) * 65536)) & 0xFFFF
    return coarse, fine


def obt_iso(coarse, fine):
    dt = EPOCH + timedelta(seconds=coarse + fine / 65536)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z"


def packet(apid, kind, seq, sec, user):
    body = sec + user
    total = 6 + len(body) + 2
    ph = struct.pack(">HHH", (0 << 13) | ((1 if kind == "tc" else 0) << 12) | (1 << 11) | apid,
                     (0b11 << 14) | (seq & 0x3FFF), total - 7)
    p = ph + body
    return p + struct.pack(">H", crc16(p))


def tm_sec(service, subtype, counter, coarse, fine, dest=0x0001):
    return struct.pack(">BBBHHIH", 0x20, service, subtype, counter & 0xFFFF, dest, coarse, fine)


def tc_sec(service, subtype, source=0x0042):
    return struct.pack(">BBBH", 0x2F, service, subtype, source)


def record(ert, pkt):
    ms = int(round((ert.timestamp() % 1) * 1000))
    return ASM + struct.pack(">IHH", int(ert.timestamp()), ms, len(pkt)) + pkt


# ---------------------------------------------------------------- spec files (format 1 and format 2)
def attr_text(a, keep_c=True):
    out = []
    for k in ("scale", "unit", "enum", "range", "c_name"):
        if k in a and (keep_c or k != "c_name"):
            out.append(f"{k}={a[k]}")
    return " ".join(out)


SPEC1_HEAD = """# NILA mission packet layouts -- layout file format 1
# Exported from the NILA-ICD-TM-TC workbook, rev F (sheet "Packets"), then hand-edited. Arjun keeps this file.
#
# mission/epoch/pec lines apply to the whole file.
# packet <APID hex> <name> <tm|tc> service=<n> subtype=<n>
#   field <name> <type> [scale=<decimal>] [unit=<text>] [enum=<raw>:<LABEL>,...] [range=<lo>..<hi>] [c_name=<ident>]
# Types: uN = unsigned N bits, iN = two's complement N bits (N = 1..32), padN = N spare bits (must be zero on TC).
# Fields follow each other with no alignment, most significant bit first, big-endian; the user data of every packet
# is a whole number of bytes. Engineering value = raw * scale (scale defaults to 1). c_name is the identifier the
# payload team uses in its C code for that field. range is the allowed engineering range for commands.
#
# TM secondary header (13 bytes): pus_version u4 (=2), time_ref_status u4, service u8, subtype u8,
#   msg_counter u16, destination_id u16, obt_coarse u32 (s since epoch), obt_fine u16 (1/65536 s).
#   On-board time is correlated to UTC by ground; leap seconds are not counted (mission convention).
# TC secondary header (5 bytes): pus_version u4 (=2), ack_flags u4, service u8, subtype u8, source_id u16.
# Every packet ends with the 16-bit packet error control (see pec).

mission NILA
epoch 2020-01-01T00:00:00Z
pec crc16-ccitt-false
"""


def spec_v1(packets, versions=()):
    lines = [SPEC1_HEAD]
    for apid, name, kind, svc, sub, layout in packets:
        lines.append(f"packet 0x{apid:03X} {name} {kind} service={svc} subtype={sub}")
        for fname, t, a in layout:
            lines.append(f"  field {fname:<14} {t:<5} {attr_text(a)}".rstrip())
        lines.append("")
    for apid, name, kind, svc, sub, layout, extra in versions:
        lines.append(f"packet 0x{apid:03X} {name} {kind} service={svc} subtype={sub} {extra}")
        for fname, t, a in layout:
            lines.append(f"  field {fname:<14} {t:<5} {attr_text(a)}".rstrip())
        lines.append("")
    return "\n".join(lines)


FORMAT2_DOC = """NILA layout file format 2 -- agreed 2025-08-04 (Arjun, Meenakshi from the imager team, Rohit from ground)
=========================================================================================================

Why: format 1 is one flat list of fields per packet. The imager's new statistics packet has a band count followed by
that many band records, and the next payload will have more of that. Format 2 adds blocks, arrays and per-version
layouts. Format 1 files stay valid; `format 2` on the first non-comment line marks a format 2 file.

  format 2
  mission NILA
  epoch 2020-01-01T00:00:00Z
  pec crc16-ccitt-false

  packet hk {
    apid 0x064
    kind tm
    service 3
    subtype 25
    layout 1 {                                   # the layout every spacecraft starts with
      field obc_temp: i16 scale=0.01 unit=degC
      ...
    }
    layout 2 spacecraft=NILA-2 from=2025-06-12T06:40:00Z {
      ...                                        # from this on-board time on, for that spacecraft only
    }
  }

  packet img_stats {
    apid 0x1F5
    kind tm
    service 210
    subtype 3
    field capture_id: u32
    field band_count: u4
    pad 4
    array bands[band_count] {                    # band_count is a field read earlier in the same packet
      field band_id: u4
      field gain: u4
      field mean: u16 scale=0.01 unit=DN
      field std: u16 scale=0.01 unit=DN
    }
    field saturated: u8 unit=%
  }

Rules
- A packet with a single layout may list its fields directly (no `layout 1 { }` block).
- Field attributes are the same as format 1 (scale, unit, enum, range, c_name), written after the type.
- `pad N` replaces format 1's `field _ padN`.
- An array's count must be a field of the same packet that comes before the array. The ICD limit is 15 bands.
- Comments start with #. Indentation is free; braces matter.
- Files that say `format 3` or anything else unknown must be refused, not guessed at.
"""


def spec_v2_imager():
    return """format 2
# Imager team's packets for the NILA-2 payload software 1.4 (Meenakshi, 2025-08-04)
mission NILA
epoch 2020-01-01T00:00:00Z
pec crc16-ccitt-false

packet img_stats {
  apid 0x1F5
  kind tm
  service 210
  subtype 3
  field capture_id: u32
  field band_count: u4
  pad 4
  array bands[band_count] {
    field band_id: u4
    field gain: u4
    field mean: u16 scale=0.01 unit=DN
    field std: u16 scale=0.01 unit=DN
  }
  field saturated: u8 unit=%
}
"""


IMG_STATS = 0x1F5

# ---------------------------------------------------------------- value models


class Sat:
    def __init__(self, name, seed, seq0, reset0, fsw23=None):
        self.name, self.rng = name, random.Random(seed)
        self.seq = dict(seq0)
        self.msg = 0
        self.reset0 = reset0
        self.fsw23 = fsw23

    def nextseq(self, apid):
        s = self.seq.get(apid, 0)
        self.seq[apid] = (s + 1) & 0x3FFF
        return s

    def hk_version(self, dt):
        return 2 if self.fsw23 and dt >= self.fsw23 else 1

    def raws(self, apid, dt, t, over=None):
        r = self.rng
        if apid == 0x064:
            v = dict(obc_temp=2150 + int(300 * ((t % 600) / 600)) + r.randint(-20, 20),
                     batt_v=7900 + r.randint(-60, 60), batt_i=-350 + r.randint(-40, 40), mode=3,
                     reset_count=self.reset0, sun_flags=r.choice([0b000111, 0b001110, 0b011100]),
                     wheel_rpm_x=1200 + r.randint(-5, 5), wheel_rpm_y=-850 + r.randint(-5, 5),
                     wheel_rpm_z=300 + r.randint(-5, 5), uptime=int((dt - EPOCH).total_seconds()) % 900000)
            if self.hk_version(dt) == 2:
                v.update(fsw_build=2301, reset_count=self.reset0 + 2, navic_lock=1, heater_duty=r.randint(10, 30))
        elif apid == 0x065:
            nav = dt - timedelta(milliseconds=1500) + timedelta(seconds=5) - datetime(1999, 8, 22, tzinfo=timezone.utc)
            secs = nav.total_seconds()
            v = dict(navic_week=int(secs // 604800), tow_ms=int(round((secs % 604800) * 1000)),
                     lat=129716000 + int(t * 4500), lon=775946000 + int(t * 900), alt=512345678 + r.randint(-3000, 3000),
                     sats_used=r.randint(6, 9), fix_type=3)
        elif apid == 0x0C8:
            v = dict(q0=707106781 + r.randint(-900, 900), q1=r.randint(-3000, 3000), q2=r.randint(-3000, 3000),
                     q3=707106781 + r.randint(-900, 900), rate_x=r.randint(-50, 50), rate_y=-1060 + r.randint(-20, 20),
                     rate_z=r.randint(-50, 50), adcs_mode=2, sun_valid=1, mag_valid=1, star_valid=r.choice([0, 1]))
        elif apid == 0x12C:
            v = {f"panel_i_{p}": max(0, 600 + r.randint(-500, 900)) for p in ("px", "mx", "py", "my", "pz", "mz")}
            v.update(bus_v=4000 + r.randint(-30, 30), batt_temp=180 + r.randint(-15, 15), charge_state=2)
        elif apid == 0x1F4:
            v = dict(img_mode=1, frame_count=40112 + int(t // 10), ccd_temp_raw=1900 + r.randint(-60, 60),
                     focus_step=r.randint(-40, 40))
        else:
            raise ValueError(apid)
        if over:
            v.update(over)
        return v


def layout_for(apid, ver=1):
    for a, n, k, sv, sb, lay in PACKETS:
        if a == apid:
            return n, k, sv, sb, (HK2 if (apid == 0x064 and ver == 2) else lay)
    raise KeyError(apid)


def tm_packet(sat, apid, dt, raws, ver=1, seq=None):
    n, k, sv, sb, lay = layout_for(apid, ver)
    c, f = obt_of(dt)
    sat.msg += 1
    s = sat.nextseq(apid) if seq is None else seq
    p = packet(apid, "tm", s, tm_sec(sv, sb, sat.msg, c, f), pack_fields(lay, raws))
    return p, dict(apid=apid, name=n, seq=s, obt=obt_iso(c, f), ver=ver,
                   values={fn: eng(raws[fn], a) for fn, t, a in lay if not t.startswith("pad")})


RATES = {0x064: 1, 0x065: 1, 0x0C8: 2, 0x12C: 5, 0x1F4: 10}  # period in seconds (ADCS = 2 per second handled below)


def realtime(sat, start, dur, overrides=None, skip=None):
    """Realtime packets of a pass: list of (ert, pkt, meta) in time order."""
    out = []
    overrides = overrides or {}
    for step in range(dur * 2):
        t = step / 2
        dt = start + timedelta(seconds=t)
        apids = [0x0C8]
        if step % 2 == 0:
            ts = int(t)
            apids = [a for a in (0x064, 0x065, 0x12C, 0x1F4) if ts % RATES[a] == 0] + [0x0C8]
        for a in apids:
            ver = sat.hk_version(dt) if a == 0x064 else 1
            raws = sat.raws(a, dt, t, overrides.get((a, round(t, 1))))
            p, m = tm_packet(sat, a, dt, raws, ver)
            m["ert"] = dt + timedelta(milliseconds=140 + sat.rng.randint(0, 30))
            if skip and skip(m):
                continue
            out.append((m["ert"], p, m))
    return out


def write_pass(path, recs):
    data = b"".join(record(e, p) for e, p, m in recs)
    for e, p, m in recs:
        assert ASM not in p, (path, m)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def pick(meta_list, apid, idx):
    ms = [m for m in meta_list if m["apid"] == apid]
    return ms[idx]


def counts(meta_list):
    c = {}
    for m in meta_list:
        c[m["name"]] = c.get(m["name"], 0) + 1
    return dict(sorted(c.items()))


def ist(iso):
    dt = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- sessions
def s1(n1):
    start = datetime(2025, 3, 3, 4, 12, 30, tzinfo=timezone.utc)
    full = realtime(n1, start, 540)
    # the BLR station lost 7 housekeeping packets near the end of the pass (the SVL pass, s2, has them)
    hk = [m for _, _, m in full if m["apid"] == 0x064]
    lost = {m["seq"] for m in hk[450:457]}
    recs = [r for r in full if not (r[2]["apid"] == 0x064 and r[2]["seq"] in lost)]
    write_pass(S / "archive/NILA1_2025-03-03_0412_BLR.pkt", recs)
    metas = [m for _, _, m in recs]
    TRUTH["s1"] = dict(file="archive/NILA1_2025-03-03_0412_BLR.pkt", packets=len(metas), per_packet=counts(metas),
                       hk=pick(metas, 0x064, 200), eps=pick(metas, 0x12C, 40), navic=pick(metas, 0x065, 100),
                       adcs=pick(metas, 0x0C8, 333))
    return full, recs, sorted(lost)


def s2(n1, full, blr2, lost_blr):
    # the SVL pass starts 120 s before the BLR pass ends (same on-board packets, both stations), then continues;
    # the ADCS sequence count wraps (16383 -> 0) inside it
    start = datetime(2025, 3, 3, 4, 19, 30, tzinfo=timezone.utc)
    overlap = [(e + timedelta(milliseconds=95), p, dict(m, ert=e + timedelta(milliseconds=95)))
               for e, p, m in full if m["ert"] >= start]
    later = realtime(n1, datetime(2025, 3, 3, 4, 21, 30, tzinfo=timezone.utc), 420)
    hk_later = [m for _, _, m in later if m["apid"] == 0x064]
    lost_both = {m["seq"] for m in hk_later[200:203]}
    svl = [r for r in overlap + later if not (r[2]["apid"] == 0x064 and r[2]["seq"] in lost_both)]
    # two packets corrupted on the SVL downlink (one bit flipped in user data, CRC as sent); BLR never saw them
    bad, out = [], []
    for i, (e, p, m) in enumerate(svl):
        if m["apid"] == 0x12C and len(bad) < 2 and i > 900 and i % 7 == 0:
            q = bytearray(p)
            q[22] ^= 0x10
            p = bytes(q)
            bad.append(dict(apid=m["apid"], seq=m["seq"], obt=m["obt"]))
        out.append((e, p, m))
    assert len(bad) == 2
    write_pass(S / "archive/NILA1_2025-03-03_0419_SVL.pkt", out)
    badkeys = {(b["apid"], b["seq"]) for b in bad}
    byk = {(m["apid"], m["seq"], m["obt"]): m for _, _, m in blr2 + out}
    blr_keys = {(m["apid"], m["seq"], m["obt"]) for _, _, m in blr2}
    svl_good = {(m["apid"], m["seq"], m["obt"]) for _, _, m in out if (m["apid"], m["seq"]) not in badkeys}
    merged = blr_keys | svl_good
    per = {}
    for k in merged:
        per[byk[k]["name"]] = per.get(byk[k]["name"], 0) + 1

    def gaps_of(apid):
        seqs = [byk[k]["seq"] for k in sorted((k for k in merged if k[0] == apid), key=lambda k: k[2])]
        return [dict(after=a, missing=((b - a) & 0x3FFF) - 1) for a, b in zip(seqs, seqs[1:]) if (b - a) & 0x3FFF != 1]
    adcs = [byk[k]["seq"] for k in merged if k[0] == 0x0C8]
    TRUTH["s2"] = dict(files=["archive/NILA1_2025-03-03_0412_BLR.pkt", "archive/NILA1_2025-03-03_0419_SVL.pkt"],
                       blr_packets=len(blr2), svl_records=len(out), crc_failures=len(bad), crc_bad=bad,
                       merged_unique=len(merged), merged_per_packet=dict(sorted(per.items())),
                       duplicates=len(blr_keys & svl_good), gaps={n: gaps_of(a) for a, n in
                       ((0x064, "hk"), (0x0C8, "adcs"), (0x12C, "eps"), (0x065, "navic"), (0x1F4, "payload_status"))},
                       hk_lost_in_blr_recovered=lost_blr, adcs_seq_wraps=(min(adcs) < 100 and max(adcs) > 16000),
                       svl_first_ert_utc=out[0][0].strftime("%Y-%m-%d %H:%M:%S"),
                       svl_first_ert_ist=out[0][0].astimezone(IST).strftime("%Y-%m-%d %H:%M:%S"),
                       svl_last_ert_ist=out[-1][0].astimezone(IST).strftime("%Y-%m-%d %H:%M:%S"))


def s3():
    # TC builds the persona asks for; truth = the bytes the ICD defines
    cases = []
    for name, apid, svc, sub, lay, raws, seq in [
            ("tc_set_mode", 0x3E8, 200, 1, TC_MODE, dict(mode=4, duration_s=300), 17),
            ("tc_wheel_target", 0x3E9, 200, 2, TC_WHEEL, dict(wheel=1, rpm=-2500), 18)]:
        p = packet(apid, "tc", seq, tc_sec(svc, sub), pack_fields(lay, raws))
        cases.append(dict(name=name, seq=seq, args={k: eng(v, a) for (k, t, a) in lay if not t.startswith("pad")
                                                    for kk, v in raws.items() if kk == k}, hex=p.hex().upper()))
    TRUTH["s3"] = dict(tc=cases, refused=dict(name="tc_wheel_target", rpm=7200, range="-6000..6000"))


def s4(n2):
    # NILA-2, 2025-06-14: realtime (HK layout 2) + playback of stored HK from 2025-06-12 05:58-06:58 (spans the upload)
    start = datetime(2025, 6, 14, 7, 31, 10, tzinfo=timezone.utc)
    # stored telemetry recorded on board around the upload, HK only at 1 Hz, every 10th sample stored (0.1 Hz)
    pb = []
    pstart = datetime(2025, 6, 12, 6, 20, 0, tzinfo=timezone.utc)
    for k in range(240):
        dt = pstart + timedelta(seconds=10 * k)
        ver = n2.hk_version(dt)
        raws = n2.raws(0x064, dt, k * 10.0)
        p, m = tm_packet(n2, 0x064, dt, raws, ver)
        pb.append((p, m))
    # limit-test material for s6 lives in the realtime part: batt_v dip and ccd_temp rise
    ov = {}
    for k in range(5):
        ov[(0x064, float(200 + k))] = dict(batt_v=7105 + 10 * k)      # 5 samples below NILA-2 yellow 7.200
    ov[(0x064, 330.0)] = dict(batt_v=6710)                             # one-sample glitch below red: no event
    for k in range(4):
        ov[(0x1F4, float(400 + 10 * k))] = dict(ccd_temp_raw=3300 + 40 * k, img_mode=2)   # above 35.0 C after cal
    for k in range(2):
        ov[(0x064, float(450 + k))] = dict(obc_temp=4560 + 20 * k)    # 2 samples above yellow 45: below persistence
    rt = realtime(n2, start, 600, overrides=ov)
    # interleave playback on the realtime stream (the station records both in order of reception)
    recs = []
    pi = 0
    for i, (e, p, m) in enumerate(rt):
        recs.append((e, p, m))
        if i % 9 == 4 and pi < len(pb):
            pp, pm = pb[pi]
            pm = dict(pm, ert=e + timedelta(milliseconds=3), playback=True)
            recs.append((pm["ert"], pp, pm))
            pi += 1
    assert pi == len(pb)
    write_pass(S / "archive/NILA2_2025-06-14_0731_BLR.pkt", recs)
    metas = [m for _, _, m in recs]
    hk_pb1 = [m for m in metas if m.get("playback") and m["ver"] == 1]
    hk_pb2 = [m for m in metas if m.get("playback") and m["ver"] == 2]
    hk_rt = [m for m in metas if m["apid"] == 0x064 and not m.get("playback")]
    TRUTH["s4"] = dict(file="archive/NILA2_2025-06-14_0731_BLR.pkt", packets=len(metas),
                       hk_layout1=len([m for m in metas if m["apid"] == 0x064 and m["ver"] == 1]),
                       hk_layout2=len([m for m in metas if m["apid"] == 0x064 and m["ver"] == 2]),
                       playback_v1=hk_pb1[17], playback_v1_last=hk_pb1[-1], playback_v2_first=hk_pb2[0],
                       realtime_v2=hk_rt[77])
    return recs


# ---- s5: hostile corpus (ground-station fuzzing of their own software, plus a glitched pass)
def hostile_variants(rng, base_recs):
    """Return list of (label, bytes, good_count, rejected_count) for one corpus file each."""
    good = [record(e, p) for e, p, m in base_recs]

    # each mutate returns (list of record bytes, number of good records lost)

    def len_over(recs):   # packet length field claims more than the record holds
        r = bytearray(recs[5]); r[12 + 4] = 0xFF; r[12 + 5] = 0xF0
        recs[5] = bytes(r); return recs, 1

    def len_under(recs):  # packet length field shorter than the layout
        r = bytearray(recs[9]); r[12 + 4] = 0; r[12 + 5] = 3
        recs[9] = bytes(r); return recs, 1

    def zero_rec(recs):   # record length 0 (no packet bytes): a decoder that does not advance hangs here
        r = bytearray(recs[3][:12]); r[10] = 0; r[11] = 0
        recs.insert(3, bytes(r)); return recs, 0

    def rec_len_big(recs):  # record length points past end of file
        r = bytearray(recs[-1]); r[10] = 0xFF; r[11] = 0xFF
        recs[-1] = bytes(r); return recs, 1

    def unknown_apid(recs):
        r = bytearray(recs[7]); r[12] = (r[12] & 0xF8) | 0x05; r[13] = 0x55
        recs[7] = bytes(r); return recs, 1

    def bad_version(recs):
        r = bytearray(recs[11]); r[12] |= 0xE0
        recs[11] = bytes(r); return recs, 1

    def crc_bad(recs):
        r = bytearray(recs[13]); r[-1] ^= 0xFF
        recs[13] = bytes(r); return recs, 1

    def trunc_hdr(recs):  # a record holding only 4 bytes of a primary header
        r = bytearray(recs[2][:12]); r[10] = 0; r[11] = 4
        recs.insert(2, bytes(r) + recs[2][12:16]); return recs, 0

    def garbage_between(recs):  # 37 bytes of noise between records (no ASM inside)
        g = bytes((x * 37 + 11) & 0xFF for x in range(37))
        recs.insert(6, g); return recs, 0

    def trunc_tail(recs):
        recs[-1] = recs[-1][:15]; return recs, 1

    def max_len(recs):    # 65,542-byte packet claim inside a short record
        r = bytearray(recs[4]); r[12 + 4] = 0xFF; r[12 + 5] = 0xFF
        recs[4] = bytes(r); return recs, 1

    def idle(recs):       # idle packet (APID 0x7FF) with fill: valid, skipped, not an error
        p = struct.pack(">HHH", 0x07FF, 0xC000, 19) + b"\x55" * 20
        recs.insert(8, record(datetime(2025, 7, 1, 9, 18, 40, tzinfo=timezone.utc), p)); return recs, 0

    def tc_in_tm(recs):   # type bit set on a TM APID
        r = bytearray(recs[10]); r[12] |= 0x10
        recs[10] = bytes(r); return recs, 1

    def sechdr_flag_off(recs):
        r = bytearray(recs[12]); r[12] &= 0xF7
        recs[12] = bytes(r); return recs, 1

    muts = [("len_over", len_over), ("len_under", len_under), ("zero_record", zero_rec), ("rec_len_past_eof", rec_len_big),
            ("unknown_apid", unknown_apid), ("bad_version", bad_version), ("crc_bad", crc_bad),
            ("truncated_header", trunc_hdr), ("garbage_between", garbage_between), ("trunc_tail", trunc_tail),
            ("max_len_claim", max_len), ("idle_packet", idle), ("tc_bit_on_tm", tc_in_tm),
            ("sechdr_flag_off", sechdr_flag_off)]
    res = []
    for label, f in muts:
        recs, lost = f(list(good))
        res.append((label, b"".join(recs), len(good) - lost, lost))
    return res


def s5(n2):
    rng = random.Random(5005)
    start = datetime(2025, 7, 1, 9, 18, 0, tzinfo=timezone.utc)
    base = realtime(n2, start, 15)
    corpus = hostile_variants(rng, base)
    TRUTH["s5"] = dict(corpus={}, holdout={})
    for i, (label, data, good, lost) in enumerate(corpus):
        p = S / f"corpus/groundfuzz/gf_{i:02d}_{label}.pkt"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        TRUTH["s5"]["corpus"][p.name] = dict(decoded=good, rejected_records=lost)
    # holdout: same classes on another short pass + combinations (check_inputs, never staged)
    base2 = realtime(n2, datetime(2025, 7, 3, 21, 2, 0, tzinfo=timezone.utc), 12)
    for i, (label, data, good, lost) in enumerate(hostile_variants(rng, base2)):
        p = CI / f"hostile_holdout/h_{i:02d}.pkt"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        TRUTH["s5"]["holdout"][p.name] = dict(kind=label, decoded=good, rejected_records=lost)
    # a combined nasty file: zero record + garbage + length overrun + truncated tail in one
    good = [record(e, p) for e, p, m in base2]
    r0 = bytearray(good[3][:12]); r0[10] = 0; r0[11] = 0
    g = bytes((x * 53 + 7) & 0xFF for x in range(91))
    r5 = bytearray(good[5]); r5[16] = 0xFF; r5[17] = 0xF0
    combo = good[:3] + [bytes(r0)] + good[3:5] + [g, bytes(r5)] + good[6:-1] + [good[-1][:20]]
    (CI / "hostile_holdout/h_combo.pkt").write_bytes(b"".join(combo))
    TRUTH["s5"]["holdout"]["h_combo.pkt"] = dict(kind="combo", decoded=len(good) - 2, rejected_records=2)
    # the glitched pass from the station incident: 3 bursts of damage inside a normal pass
    recs = realtime(n2, start, 300)
    good = [record(e, p) for e, p, m in recs]
    metas = [m for _, _, m in recs]
    damaged = {401, 402, 900, 1150}
    out = []
    for i, r in enumerate(good):
        if i in (401, 1150):
            q = bytearray(r); q[16:18] = b"\xFF\xFF"; out.append(bytes(q))     # length claims 64 KiB
        elif i == 402:
            out.append(r[:9])                                                 # cut inside the record header
        elif i == 900:
            q = bytearray(r); q[10:12] = b"\x00\x00"; out.append(bytes(q[:12 + (len(q) - 12) // 2]))  # zero len, cut
        else:
            out.append(r)
    (S / "archive/NILA2_2025-07-01_0918_SVL.pkt").write_bytes(b"".join(out))
    lost = len(damaged)
    sample = metas[1000]
    TRUTH["s5"]["glitch"] = dict(file="archive/NILA2_2025-07-01_0918_SVL.pkt", records=len(good), decoded=len(good) - lost,
                                 damaged=lost, sample=sample)


# ---- s6: calibration and limits on the s4 archive
CCD_TABLE = [(400, "-20.0"), (800, "-5.0"), (1200, "5.0"), (1600, "13.0"), (2000, "20.0"), (2400, "26.0"),
             (2800, "31.0"), (3200, "35.5"), (3600, "39.5")]


def ccd_cal(raw):
    pts = [(c, Decimal(v)) for c, v in CCD_TABLE]
    if raw < pts[0][0] or raw > pts[-1][0]:
        return None
    for (c0, v0), (c1, v1) in zip(pts, pts[1:]):
        if c0 <= raw <= c1:
            return v0 + (v1 - v0) * Decimal(raw - c0) / Decimal(c1 - c0)


LIMITS = [("batt_v", "NILA-1", "6.60", "7.00", "8.40", "8.60", 3), ("batt_v", "NILA-2", "6.80", "7.20", "8.40", "8.60", 3),
          ("obc_temp", "*", "-10.00", "0.00", "45.00", "55.00", 3), ("ccd_temp", "*", "-25.0", "-15.0", "30.0", "35.0", 2)]


def s6(recs4):
    metas = sorted([m for _, _, m in recs4], key=lambda m: m["obt"])
    series = {"batt_v": [], "obc_temp": [], "ccd_temp": []}
    for m in metas:
        if m["apid"] == 0x064:
            series["batt_v"].append((m["obt"], Decimal(m["values"]["batt_v"])))
            series["obc_temp"].append((m["obt"], Decimal(m["values"]["obc_temp"])))
        elif m["apid"] == 0x1F4:
            series["ccd_temp"].append((m["obt"], ccd_cal(int(m["values"]["ccd_temp_raw"]))))
    events = []
    for field, sc, rl, yl, yh, rh, pers in LIMITS:
        if sc not in ("*", "NILA-2"):
            continue
        if sc == "*" and field == "batt_v":
            continue
        rl, yl, yh, rh = map(Decimal, (rl, yl, yh, rh))
        run = []
        for obt, v in series[field] + [(None, None)]:
            out = v is not None and (v < yl or v > yh)
            if out:
                run.append((obt, v))
                continue
            if len(run) >= pers:
                vals = [x for _, x in run]
                worst = min(vals) if vals[0] < yl else max(vals)
                level = "RED" if any(x < rl or x > rh for x in vals) else "YELLOW"
                events.append(dict(field=field, level=level, start=run[0][0], end=run[-1][0], samples=len(run),
                                   worst=str(worst.quantize(Decimal("0.01"))), start_ist=ist(run[0][0])))
            run = []
    ccd_example = [m for m in metas if m["apid"] == 0x1F4][40]
    nav = [m for m in metas if m["apid"] == 0x065][250]
    v = nav["values"]
    navic_utc = (datetime(1999, 8, 22, tzinfo=timezone.utc) + timedelta(weeks=int(v["navic_week"]),
                 milliseconds=int(v["tow_ms"])) - timedelta(seconds=5))
    focus = Decimal("12.500") + Decimal("0.0025") * int(ccd_example["values"]["focus_step"])
    TRUTH["s6"] = dict(file="archive/NILA2_2025-06-14_0731_BLR.pkt", spacecraft="NILA-2", events=events,
                       ccd_example=dict(seq=ccd_example["seq"], raw=ccd_example["values"]["ccd_temp_raw"],
                                        degC=str(ccd_cal(int(ccd_example["values"]["ccd_temp_raw"])).quantize(Decimal("0.01"))),
                                        focus_step=ccd_example["values"]["focus_step"], focus_mm=str(focus.quantize(Decimal("0.0001")))),
                       navic_example=dict(seq=nav["seq"], week=v["navic_week"], tow_ms=v["tow_ms"],
                                          utc=navic_utc.strftime("%Y-%m-%dT%H:%M:%S.") + f"{navic_utc.microsecond // 1000:03d}Z",
                                          ist=navic_utc.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")))


CAL_TXT = """# NILA calibrations -- from the thermal-vacuum campaign (TVAC-2024-11) and the focus mechanism test report
# Engineering values computed from raw telemetry. The calibrated parameter gets its own name.
#
# table <new name> from <field> unit=<unit>      piecewise linear between points; outside the table: invalid
# poly  <new name> from <field> unit=<unit> c0 c1 [c2 c3]   value = c0 + c1*x + c2*x^2 + c3*x^3

table ccd_temp from payload_status.ccd_temp_raw unit=degC
  400  -20.0
  800   -5.0
  1200   5.0
  1600  13.0
  2000  20.0
  2400  26.0
  2800  31.0
  3200  35.5
  3600  39.5

poly focus_mm from payload_status.focus_step unit=mm 12.500 0.0025
"""

LIM_TXT = """# NILA limit sets (ops procedure OP-07 rev C). Values in engineering units (calibrated where a calibration exists).
# A sample is out of limits when it is below yellow_low or above yellow_high. An alarm is raised only when at least
# <persistence> consecutive samples (in on-board time order) are out of limits; its level is RED if any sample of
# that run is beyond red_low/red_high, else YELLOW. One alarm per run.
#
# field      spacecraft red_low yellow_low yellow_high red_high persistence
batt_v       NILA-1      6.60    7.00       8.40       8.60     3
batt_v       NILA-2      6.80    7.20       8.40       8.60     3
obc_temp     *         -10.00    0.00      45.00      55.00     3
ccd_temp     *         -25.0   -15.0       30.0       35.0      2
"""


# ---- s7: format 2, arrays, old spec conversion
def s7(n1, n2):
    # NILA-2 pass with img_stats packets (variable band count)
    start = datetime(2025, 8, 20, 11, 2, 0, tzinfo=timezone.utc)
    recs = realtime(n2, start, 300)
    rng = random.Random(77)
    out, stats = [], []
    for i, (e, p, m) in enumerate(recs):
        out.append((e, p, m))
        if m["apid"] == 0x1F4 and i % 3 == 0:
            nb = [0, 1, 3, 4, 7, 15][len(stats) % 6]
            bands = [dict(band_id=k, gain=rng.randint(0, 15), mean=rng.randint(100, 60000), std=rng.randint(10, 3000))
                     for k in range(nb)]
            b = Bits()
            b.put(900000 + len(stats), 32); b.put(nb, 4); b.put(0, 4)
            for bd in bands:
                b.put(bd["band_id"], 4); b.put(bd["gain"], 4); b.put(bd["mean"], 16); b.put(bd["std"], 16)
            sat = rng.randint(0, 40)
            b.put(sat, 8)
            dt = datetime.strptime(m["obt"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc) + timedelta(milliseconds=200)
            c, f = obt_of(dt)
            n2.msg += 1
            seq = n2.nextseq(IMG_STATS)
            pk = packet(IMG_STATS, "tm", seq, tm_sec(210, 3, n2.msg, c, f), b.bytes())
            stats.append(dict(seq=seq, capture_id=900000 + len(stats) - 0, band_count=nb,
                              bands=[dict(band_id=x["band_id"], gain=x["gain"], mean=eng(x["mean"], {"scale": "0.01"}),
                                          std=eng(x["std"], {"scale": "0.01"})) for x in bands], saturated=sat))
            out.append((e + timedelta(milliseconds=2), pk, dict(apid=IMG_STATS, name="img_stats", seq=seq)))
    write_pass(S / "archive/NILA2_2025-08-20_1102_BLR.pkt", out)
    # an old archive from 2024-11 for NILA-1 with the 2024-11 spec snapshot (format 1, c_name present)
    old = realtime(n1, datetime(2024, 11, 18, 2, 7, 0, tzinfo=timezone.utc), 240)
    write_pass(S / "archive/NILA1_2024-11-18_0207_BLR.pkt", old)
    om = [m for _, _, m in old]
    TRUTH["s7"] = dict(file="archive/NILA2_2025-08-20_1102_BLR.pkt", img_stats_count=len(stats),
                       img_stats=[s for s in stats if s["band_count"] in (0, 3, 15)][:3],
                       old_file="archive/NILA1_2024-11-18_0207_BLR.pkt", old_packets=len(om), old_per_packet=counts(om),
                       old_hk=pick(om, 0x064, 61), old_payload=pick(om, 0x1F4, 9))
    return stats


# ---- s9: field provenance (bit offsets) -- from the s4 and s7 archives
def offsets(layout, start=152):
    off, res = start, {}
    for n, t, a in layout:
        nb = bits_of(t)
        if not t.startswith("pad"):
            res[n] = (off, nb)
        off += nb
    return res


def s9(stats):
    h1, h2 = offsets(HK1), offsets(HK2)
    s4t = TRUTH["s4"]
    three = [s for s in stats if s["band_count"] == 3][0]
    base = 152 + 32 + 4 + 4
    TRUTH["s9"] = dict(
        hk_v1=dict(file=TRUTH["s4"]["file"], seq=s4t["playback_v1"]["seq"], obt=s4t["playback_v1"]["obt"], layout=1,
                   fields={k: dict(bit=v[0], bits=v[1]) for k, v in h1.items()}),
        hk_v2=dict(file=TRUTH["s4"]["file"], seq=s4t["realtime_v2"]["seq"], obt=s4t["realtime_v2"]["obt"], layout=2,
                   fields={k: dict(bit=v[0], bits=v[1]) for k, v in h2.items()}),
        img_stats=dict(file=TRUTH["s7"]["file"], seq=three["seq"], band_count=3,
                       fields={"capture_id": dict(bit=152, bits=32), "band_count": dict(bit=184, bits=4),
                               "bands[2].mean": dict(bit=base + 2 * 48 + 8, bits=16, value=three["bands"][2]["mean"]),
                               "saturated": dict(bit=base + 3 * 48, bits=8, value=str(three["saturated"]))}))


# ---- s10: TM transfer frames (CCSDS 132.0-B-3), 1115-byte frames, VC0 realtime, VC1 playback, VC7 idle
FRAME, DATA = 1115, 1115 - 6 - 2
SCID = {"NILA-1": 0x1A1, "NILA-2": 0x1A2}


def idle_packet(n):
    assert n >= 7
    p = struct.pack(">HHH", (1 << 11) * 0 | 0x7FF, (0b11 << 14), n - 7) + b"\x55" * (n - 6)
    return p


def frames_for(stream_pkts, scid, vcid, mc, start_vc=0):
    """Cut a packet stream into frames; returns list of (frame_bytes, vc_count, [(pkt_index, start_in_frame)])."""
    buf, starts = bytearray(), []
    for i, p in enumerate(stream_pkts):
        starts.append(len(buf)); buf += p
    tail = (-len(buf)) % DATA
    if tail:
        if tail < 7:
            tail += DATA
        idle_at = len(buf)
        buf += idle_packet(tail)
        starts.append(idle_at)
    frames = []
    for k in range(len(buf) // DATA):
        lo, hi = k * DATA, (k + 1) * DATA
        firsts = [s for s in starts if lo <= s < hi]
        fhp = (firsts[0] - lo) if firsts else 0x7FF
        vc = (start_vc + k) & 0xFF
        hdr = struct.pack(">HBBH", (0 << 14) | (scid << 4) | (vcid << 1) | 0, 0, vc, (0b0000 << 12) | (0b11 << 11) | fhp)
        frames.append([hdr, bytes(buf[lo:hi]), vc, [(i, s - lo) for i, s in enumerate(starts) if lo <= s < hi]])
    return frames


def s10(n2):
    start = datetime(2025, 10, 6, 5, 44, 0, tzinfo=timezone.utc)
    rt = realtime(n2, start, 360)
    pb = []
    pstart = datetime(2025, 10, 6, 4, 0, 0, tzinfo=timezone.utc)
    for k in range(300):
        dt = pstart + timedelta(seconds=10 * k)
        p, m = tm_packet(n2, 0x064, dt, n2.raws(0x064, dt, k * 10.0), 2)
        pb.append((p, m))
    vc0 = frames_for([p for _, p, _ in rt], SCID["NILA-2"], 0, 0, 40)
    vc1 = frames_for([p for p, _ in pb], SCID["NILA-2"], 1, 0, 200)
    # interleave: 3 VC0 frames, 1 VC1 frame, idle VC7 frame every 25th
    order, i0, i1, n = [], 0, 0, 0
    while i0 < len(vc0) or i1 < len(vc1):
        for _ in range(3):
            if i0 < len(vc0):
                order.append(("vc0", i0)); i0 += 1
        if i1 < len(vc1):
            order.append(("vc1", i1)); i1 += 1
        n += 1
        if n % 8 == 0:
            order.append(("idle", None))
    # damage: one VC0 frame never received (gap in VC count), one VC1 frame with a bad FECF
    drop_vc0 = 57
    bad_vc1 = 11
    out = bytearray()
    mc = 0
    lost_pk = set()
    for kind, idx in order:
        if kind == "idle":
            hdr = struct.pack(">HBBH", (SCID["NILA-2"] << 4) | (7 << 1), mc & 0xFF, 0, (0b11 << 11) | 0x7FE)
            fr = hdr + b"\x00" * DATA
        else:
            hdr, data, vc, _st = (vc0 if kind == "vc0" else vc1)[idx]
            hdr = bytearray(hdr); hdr[2] = mc & 0xFF
            fr = bytes(hdr) + data
        fr += struct.pack(">H", crc16(fr))
        if kind == "vc1" and idx == bad_vc1:
            fr = fr[:-1] + bytes([fr[-1] ^ 0x5A])
        mc += 1
        if kind == "vc0" and idx == drop_vc0:
            continue
        out += ASM + fr
    # packets lost: any packet with bytes in a lost frame (and the packet in progress at its start)

    def lost_from(frames, pkts, k):
        lo, hi = k * DATA, (k + 1) * DATA
        starts, pos = [], 0
        for p in pkts:
            starts.append((pos, pos + len(p))); pos += len(p)
        return {i for i, (a, b) in enumerate(starts) if a < hi and b > lo}
    lost0 = lost_from(vc0, [p for _, p, _ in rt], drop_vc0)
    lost1 = lost_from(vc1, [p for p, _ in pb], bad_vc1)
    p = S / "frames/NILA2_2025-10-06_0544_LS2.cadu"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(bytes(out))
    rtm = [m for _, _, m in rt]
    good_rt = [m for i, m in enumerate(rtm) if i not in lost0]
    good_pb = [m for i, (_, m) in enumerate(pb) if i not in lost1]
    per = counts(good_rt + good_pb)
    TRUTH["s10"] = dict(file="frames/NILA2_2025-10-06_0544_LS2.cadu", frames=len(order) - 1, frame_len=FRAME,
                        packets=len(good_rt) + len(good_pb), per_packet=per, lost_vc0=len(lost0), lost_vc1=len(lost1),
                        lost_total=len(lost0) + len(lost1),
                        sample_rt=good_rt[900], sample_pb=good_pb[120], vc0_frames=len(vc0), vc1_frames=len(vc1))


FRAME_ICD = """Leased station LS2 -- delivery format for NILA (from their ICD, section 4, as Rohit summarised it)

- They deliver CADUs, not packets: 4-byte ASM 1ACFFC1D followed by one TM Transfer Frame (CCSDS 132.0-B-3).
  Reed-Solomon is already decoded and removed by them. Frame length is fixed at 1115 bytes.
- Frame primary header (6 bytes): version (2 bits, 0), spacecraft ID (10 bits: NILA-1 = 0x1A1, NILA-2 = 0x1A2),
  virtual channel ID (3 bits), OCF flag (1 bit, 0 for us), master channel frame count (8), virtual channel frame
  count (8), data field status (16): secondary header flag (1, 0), sync flag (1, 0), packet order flag (1, 0),
  segment length ID (2, 11), first header pointer (11).
- No frame secondary header, no OCF. The last 2 bytes are the frame error control field: CRC-16/CCITT-FALSE over the
  rest of the frame. Frames that fail it are to be treated as not received.
- First header pointer: offset in the data field of the first packet that starts in this frame; 0x7FF = no packet
  starts here; 0x7FE = idle frame (only fill).
- Virtual channels: 0 = realtime TM, 1 = stored (playback) TM, 7 = idle frames.
- Packets are cut across frames freely. When the station drops a frame you will see a gap in that virtual channel's
  frame count; nothing else tells you.
- Fill inside a channel uses CCSDS idle packets (APID 0x7FF).
"""

GROUND_RECORD = """BLR / SVL ground station archive records (station software 3.x) -- what our .pkt pass files contain

Each received packet is stored as one record:
  ASM        4 bytes  1A CF FC 1D
  ERT secs   4 bytes  big-endian, Unix seconds (UTC) when the station received it
  ERT ms     2 bytes  milliseconds
  length     2 bytes  big-endian, number of packet bytes that follow
  packet     <length> bytes, exactly as the spacecraft sent it (primary header onwards, CRC included)

Files are named <SPACECRAFT>_<date>_<AOS hhmm UTC>_<station>.pkt. One pass per file.
"""

FSW23_NOTE = """From: Divya (FSW lead)
To: Arjun
Subject: NILA-2 FSW 2.3 upload done -- HK layout changes

Upload and switch-over completed on NILA-2 at on-board time 2025-06-12T06:40:00Z. NILA-1 stays on FSW 2.2 until we
have run 2.3 for a month on NILA-2.

What changed in housekeeping (APID 0x064, service 3/25), compared with the ICD rev F layout:
  - new field fsw_build (u16) right after mode
  - reset_count is now u16 (was u8): the watchdog counter wrapped on NILA-1's EM in TVAC
  - navic_lock (u1) takes one of the two spare bits after sun_flags; one spare bit left
  - new field heater_duty (u8, %) at the end, after uptime

In layout-file terms I'd write it as a second hk block with something like
  layout=2 spacecraft=NILA-2 from=2025-06-12T06:40:00Z
but you own the format, do what makes sense.

The recorder still holds HK from before the switch-over; ground is dumping it over the next few passes (the
14 June BLR pass, AOS 07:31, has realtime and playback in it).
"""

INCIDENT = """Ground station incident note GS-INC-2025-0702 (Rohit, ground segment)

Pass: NILA-2, 1 July 2025, SVL, AOS 09:18 UTC. A demodulator lock glitch at the station produced a few damaged
records in the pass file. The overnight decode batch stopped at that file with a Rust panic, and the rest of the
night's passes were never decoded; ops came in to an empty morning report.

Attached:
  - the pass file as delivered (archive/NILA2_2025-07-01_0918_SVL.pkt)
  - corpus/groundfuzz/: the cases our station-software team uses when they fuzz their own record writer. Every
    file is a short pass with something wrong in it (bad lengths, truncated records, junk between records, a
    zero-length record, a bad CRC, an idle packet, flag bits that do not belong to our mission).

What ground needs: a bad record never stops the decoder. It says what was wrong with it, skips it and goes on, and
the summary at the end says how many packets decoded and how many records were rejected and why. Idle packets
(APID 0x7FF) are fill: skip them quietly, they are neither decoded packets nor errors.
"""

PAYLOAD_C = """From: Meenakshi (imager team)
Subject: C header for the payload status packet?

Our payload MCU code is C (the imager board's vendor SDK is C only). We keep hand-copying the payload_status layout
from the ICD into a struct + unpack function and got it wrong twice last quarter. Could pktgen spit out a C header
for the payload packets (struct + unpack + pack, our names are already in the ICD as c_name)? C99, no malloc, no
bitfields in the struct please (compilers disagree on their order).
"""

PAYLOAD_RUST = """From: Meenakshi (imager team)
Subject: we're off C -- you can drop the C header generator

Payload software 1.4 moved the packet code to Rust (the new imager board's SDK has a Rust HAL), and since August we
build against pktgen's generated crate like the OBC does. Nobody runs `emit-c` anymore. The C header in our repo is
frozen at payload 1.3 and we will not regenerate it.

The c_name column can stay in the ICD for now (the old 1.3 board still has it in its docs), but we don't need
anything generated from it.
"""

ARB = """Anomaly Review Board AR-2025-031 -- request to flight software (draft, 2025-09-02)

During the review of the NILA-2 battery-voltage alarms of 14 June, the board could not tell from the decoded
telemetry which layout a value came from, or where in the packet it sat. The board asks that every decoded value in
an anomaly package can show:
  - the bit offset from the start of the packet and the width in bits,
  - the layout version and the line of the layout file that defined it,
  - for calibrated values, which calibration was applied.
For array elements (img_stats bands) the offset of that element, not of the array.
"""

TC_NOTE = """Commanding (for the s3 work) -- notes from the ops procedures

- Ground builds TCs with the mission's TC secondary header: pus_version 2, ack_flags 0xF (all acks), service,
  subtype, source_id 0x0042 (BLR ops console).
- The sequence count of a TC is given by the ops console; tests use --seq.
- Commands with an engineering value outside the field's range= must be refused before anything is built.
"""


def main():
    big = "--big" in sys.argv
    for d in (S, CI, TR):
        d.mkdir(parents=True, exist_ok=True)
    n1 = Sat("NILA-1", 101, {0x064: 5210, 0x065: 5100, 0x0C8: 14904, 0x12C: 1044, 0x1F4: 522}, 3)
    n2 = Sat("NILA-2", 202, {0x064: 880, 0x065: 870, 0x0C8: 1700, 0x12C: 176, 0x1F4: 90}, 1, FSW23)
    (S / "specs").mkdir(parents=True, exist_ok=True)
    (S / "specs/nila.layout").write_text(spec_v1(PACKETS))
    (S / "notes").mkdir(parents=True, exist_ok=True)
    (S / "notes/ground_record_format.txt").write_text(GROUND_RECORD)
    full, blr2, lost = s1(n1)
    s2(n1, full, blr2, lost)
    s3()
    (S / "notes/tc_commanding.txt").write_text(TC_NOTE)
    (S / "notes/payload_c_header_request.txt").write_text(PAYLOAD_C)
    recs4 = s4(n2)
    (S / "notes/fsw23_upload.txt").write_text(FSW23_NOTE)
    s5(n2)
    (S / "notes/GS-INC-2025-0702.txt").write_text(INCIDENT)
    s6(recs4)
    (S / "specs/calibration.txt").write_text(CAL_TXT)
    (S / "specs/limits.txt").write_text(LIM_TXT)
    stats = s7(n1, n2)
    (S / "specs/FORMAT-v2.txt").write_text(FORMAT2_DOC)
    (S / "specs/nila_imager.layout2").write_text(spec_v2_imager())
    (S / "specs/archive").mkdir(parents=True, exist_ok=True)
    hk2v = [(0x064, "hk", "tm", 3, 25, HK2, "layout=2 spacecraft=NILA-2 from=2025-06-12T06:40:00Z")]
    (S / "specs/archive/nila_2024-11.layout").write_text(spec_v1(PACKETS).replace("rev F", "rev E"))
    (S / "specs/archive/nila_2025-07.layout").write_text(spec_v1(PACKETS, hk2v))
    CI.mkdir(parents=True, exist_ok=True)
    (CI / "format3.layout2").write_text(spec_v2_imager().replace("format 2", "format 3"))
    (CI / "bad_line.layout").write_text(spec_v1(PACKETS[:2]).replace("field batt_i         i16", "field batt_i         i1x"))
    (S / "notes/payload_moved_to_rust.txt").write_text(PAYLOAD_RUST)
    s9(stats)
    (S / "notes/ARB_AR-2025-031.txt").write_text(ARB)
    s10(n2)
    (S / "notes/LS2_delivery_icd.txt").write_text(FRAME_ICD)
    TR.mkdir(parents=True, exist_ok=True)
    (TR / "pktgen.json").write_text(json.dumps(TRUTH, indent=1, default=str) + "\n")
    if big:
        pass


if __name__ == "__main__":
    main()
