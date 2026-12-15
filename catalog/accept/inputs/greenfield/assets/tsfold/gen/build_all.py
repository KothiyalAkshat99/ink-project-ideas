#!/usr/bin/env python3
"""tsfold assets: Matías's archive excerpts, incoming miniSEED files, format notes and truth.

Stdlib only, deterministic (one seed per dataset). Run from the asset dir: python3 -I gen/build_all.py
The large check inputs (one month x 6 channels, 10,000 SOH streams) are made by gen/bulk.py (committed:false).
All waveforms are synthetic (seeded random walks with a few synthetic quakes); networks, stations and the data centre
are fictional.
"""
import json, os, random, struct, sys, zlib
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mseed import ms2_record, ms2_parse, ms3_record, ms3_parse, us_of, iso_of, EPOCH  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UTC = timezone.utc


def w(path, data):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb" if isinstance(data, (bytes, bytearray)) else "w") as fh:
        fh.write(data)


def signal(rng, n, base=0, quakes=(), noise=6):
    """Seeded random walk around base with synthetic quake bursts [(index, amplitude, length)]."""
    import math
    x = base
    out = []
    qs = sorted(quakes)
    for i in range(n):
        x += rng.randint(-noise, noise) - (x - base) // 300
        v = x
        for qi, amp, ln in qs:
            k = i - qi
            if 0 <= k < ln:
                v += int(amp * math.exp(-k / (ln / 5)) * math.sin(k * 0.9))
        out.append(v)
    return out


def summary(samples):
    return {"count": len(samples), "sum": sum(samples), "min": min(samples), "max": max(samples)}


def encode_stream(net, sta, loc, cha, t0_us, samples, period_us, reclen=512, steim=2, rate=(100, 1), little=False,
                  time_corr=0, act_flags=0, skip=()):
    """-> list of (start_us, n, record bytes, first_index). skip = [(i_from, i_to)] sample ranges left out (gaps)."""
    recs, i, prev, seq = [], 0, 0, 1
    n = len(samples)
    skip = sorted(skip)
    while i < n:
        hit = next((s for s in skip if s[0] <= i < s[1]), None)
        if hit:
            i = hit[1]
            continue
        nxt = min([s[0] for s in skip if s[0] > i] + [n])
        sub = samples[:nxt]
        rec, used = ms2_record(seq, net, sta, loc, cha, t0_us + i * period_us - (time_corr * 100 if (time_corr and not act_flags & 2) else 0),
                               sub, i, prev, reclen, steim, rate, little, time_corr, act_flags)
        recs.append((t0_us + i * period_us, used, rec, i))
        prev = samples[i + used - 1]
        i += used
        seq += 1
    return recs


def kept(samples, skip):
    out = []
    for i, v in enumerate(samples):
        if not any(a <= i < b for a, b in skip):
            out.append((i, v))
    return out


def window(samples, t0_us, period_us, a_us, b_us, skip=()):
    """samples with a_us <= t < b_us"""
    return [v for i, v in kept(samples, skip) if a_us <= t0_us + i * period_us < b_us]


def gaps_of(t0_us, period_us, n, skip):
    out = []
    for a, b in sorted(skip):
        if 0 < a and b < n:
            out.append({"last_before": iso_of(t0_us + (a - 1) * period_us), "first_after": iso_of(t0_us + b * period_us),
                        "seconds": round((b - a + 1) * period_us / 1e6, 4), "missing_samples": b - a})
    return out


# ---------------------------------------------------------------- the prototype's TSF v1 segment format
def tsf_v1(stream, rate, blocks):
    """blocks: list of (start_us, n, record). Little-endian, see samples/docs/tsf_segment_v1.txt."""
    num, den = rate
    first = blocks[0][0]
    last = blocks[-1][0] + (blocks[-1][1] - 1) * (1_000_000 * den // num)
    head = b"TSF1" + struct.pack("<HH", 1, 0) + stream.encode().ljust(32, b"\0") + struct.pack("<qqiiI", first, last, num, den, len(blocks))
    head += struct.pack("<I", zlib.crc32(head) & 0xFFFFFFFF)
    off = len(head) + 24 * len(blocks)
    idx = b""
    data = b""
    for s, n, rec in blocks:
        idx += struct.pack("<qIIIB3x", s, n, off + len(data), len(rec), 11 if rec[52] == 11 else 10)
        data += rec
    return head + idx + data


DOC_V1 = """TSF segment format, version 1 (the 2023 Python prototype; this is what is on the archive disks)
Written by M. Rojas, Oct 2023. All integers little-endian.

A segment file holds one stream (NET.STA.LOC.CHA) and a span of time inside one UTC day. The data blocks are the
original miniSEED 2 records, verbatim (we never re-encode what the stations sent).

  off   size  field
  0     4     magic "TSF1"
  4     2     format version (1)
  6     2     flags (bit 0: written by compaction)
  8     32    stream id, ASCII "NET.STA.LOC.CHA", NUL padded (empty location stays empty: "TS.PAN01..HHZ")
  40    8     first sample time, microseconds since 1970-01-01T00:00:00Z (i64)
  48    8     last sample time, microseconds (i64)
  56    4     sample rate numerator (i32)       100 Hz = 100/1, 0.1 Hz = 1/10
  60    4     sample rate denominator (i32)
  64    4     number of blocks N (u32)
  68    4     CRC-32 (IEEE, as zlib) of bytes 0..67
  72    24*N  block index, one entry per block, in time order:
                start time us (i64) | samples (u32) | file offset (u32) | length (u32) | encoding (u8: 10 Steim1,
                11 Steim2) | 3 bytes zero
  ...         the blocks

File layout of the prototype archive: <root>/<year>/<NET>/<STA>/<CHA>.D/<NET>.<STA>.<LOC>.<CHA>.D.<year>.<doy>.<hh>.tsf
(one file per hour). There is no manifest: the prototype scanned the directories at start-up.
"""


def s1(truth):
    rng = random.Random(20251102)
    t0 = us_of("2025-11-02T00:00:00Z")
    n = 2 * 3600 * 100
    tr = {"proto": {}, "incoming": {}}
    for k, cha in enumerate(("HHZ", "HHN", "HHE")):
        sm = signal(rng, n, base=[310, -95, 40][k], quakes=[(410_000 + k * 37, 9000 - k * 1500, 2400)])
        recs = encode_stream("TS", "PAN01", "", cha, t0, sm, 10_000)
        for hh in (0, 1):
            a, b = t0 + hh * 3_600_000_000, t0 + (hh + 1) * 3_600_000_000
            blocks = [(s, u, r) for s, u, r, _ in recs if a <= s < b]
            w(f"samples/archive_proto/2025/TS/PAN01/{cha}.D/TS.PAN01..{cha}.D.2025.306.{hh:02d}.tsf",
              tsf_v1(f"TS.PAN01..{cha}", (100, 1), blocks))
        tr["proto"][cha] = {"all": summary(sm),
                            "w_005950_010010": summary(window(sm, t0, 10_000, us_of("2025-11-02T00:59:50Z"), us_of("2025-11-02T01:00:10Z"))),
                            "first": iso_of(t0), "last": iso_of(t0 + (n - 1) * 10_000)}
        if cha == "HHZ":
            ws = window(sm, t0, 10_000, us_of("2025-11-02T01:08:20Z"), us_of("2025-11-02T01:08:20.1Z"))
            tr["proto"]["HHZ_first10_at_010820"] = ws
    w("samples/docs/tsf_segment_v1.txt", DOC_V1)

    # today's incoming files (miniSEED 2, 512-byte Steim2), PAN01 six channels, one hour, with a quake
    t1 = us_of("2025-11-03T00:00:00Z")
    n = 3600 * 100
    rng = random.Random(20251103)
    for k, cha in enumerate(("HHZ", "HHN", "HHE", "HNZ", "HNN", "HNE")):
        big = 600_000 if cha.startswith("HH") else 42_000
        sm = signal(rng, n, base=[300, -90, 35, 12, -4, 7][k], quakes=[(200_000 + k * 11, big, 6000)], noise=6 if k < 3 else 3)
        skip = []
        if cha == "HHZ":
            skip = [(247_250, 251_000)]  # 00:41:12.50 .. 00:41:50.00 missing (telemetry dropout)
        if cha == "HNZ":
            skip = [(120_000, 120_037)]  # 00:20:00.00 .. 00:20:00.37 missing (a 0.37 s hole)
        recs = encode_stream("TS", "PAN01", "", cha, t1, sm, 10_000, skip=skip)
        w(f"samples/incoming/2025-11-03/TS.PAN01..{cha}.D.2025.307.mseed", b"".join(r for _, _, r, _ in recs))
        kv = [v for _, v in kept(sm, skip)]
        tr["incoming"][cha] = {"all": summary(kv), "gaps": gaps_of(t1, 10_000, n, skip), "records": len(recs),
                               "max_abs_diff": max(abs(sm[i] - sm[i - 1]) for i in range(1, n))}
        if cha == "HNZ":
            tr["incoming"]["HNZ_w_0019_0021"] = summary(window(sm, t1, 10_000, us_of("2025-11-03T00:19:00Z"),
                                                               us_of("2025-11-03T00:21:00Z"), skip))
            # what linear interpolation across the 0.37 s hole would add (s6 option, removed in s10)
            a, b = sm[119_999], sm[120_037]
            interp = [round(a + (b - a) * (j + 1) / 38) for j in range(37)]
            tr["incoming"]["HNZ_interp_37"] = {"values": interp, "count_with": 12_000,
                                               "sum_with": tr["incoming"]["HNZ_w_0019_0021"]["sum"] + sum(interp)}
        if cha == "HHZ":
            tr["incoming"]["HHZ_quake_w"] = summary(window(sm, t1, 10_000, us_of("2025-11-03T00:33:20Z"),
                                                           us_of("2025-11-03T00:33:30Z"), skip))
    # a damaged record for the hunt spec
    good = open(os.path.join(ROOT, "samples/incoming/2025-11-03/TS.PAN01..HHE.D.2025.307.mseed"), "rb").read()
    bad = bytearray(good[:512 * 3])
    bad[512 + 30:512 + 32] = struct.pack(">H", 9999)        # sample count larger than the frames hold
    bad[1024 + 64:1024 + 68] = b"\xff\xff\xff\xff"          # nonsense Steim control word
    bad += b"\x00" * 200                                     # a cut-off record
    w("check_inputs/damaged_records.mseed", bytes(bad))
    truth["s1"] = tr


def s2(truth):
    """VAL03, a mountain station: realtime file with a radio outage, then the station's buffer backfill."""
    rng = random.Random(20251104)
    t0 = us_of("2025-11-04T00:00:00Z")
    n = 3 * 3600 * 100
    tr = {}
    out_rt, out_bf = b"", b""
    for k, cha in enumerate(("HHZ", "HHN")):
        sm = signal(rng, n, base=[150, -60][k], quakes=[(712_000, 31_000, 3000)])
        outage = (420_000, 960_000)   # 01:10:00 .. 02:40:00 not delivered live
        lost = (690_000, 710_000)     # 01:55:00 .. 01:58:20 lost for good (buffer overflow)
        recs = encode_stream("TS", "VAL03", "", cha, t0, sm, 10_000, skip=[lost])
        live = [r for r in recs if not (outage[0] <= r[3] < outage[1])]
        late = [r for r in recs if outage[0] <= r[3] < outage[1]]
        # radio retransmissions: a dozen live records arrive up to a minute late, out of order
        order = list(range(len(live)))
        for j in range(12):
            p = rng.randrange(20, len(live) - 30)
            order.insert(p + rng.randint(3, 12), order.pop(p))
        out_rt += b"".join(live[i][2] for i in order)
        dup = [r for r in recs if outage[0] - 2000 <= r[3] < outage[0]][-5:]
        out_bf += b"".join(r[2] for r in dup) + b"".join(r[2] for r in late)
        kv = [v for _, v in kept(sm, [lost])]
        tr[cha] = {"all": summary(kv), "live_only": summary([v for i, v in kept(sm, [lost, outage])]),
                   "gap_after": gaps_of(t0, 10_000, n, [lost]), "gap_live_only": gaps_of(t0, 10_000, n, [outage]),
                   "duplicates_in_backfill": len(dup), "late_records": len(late), "live_records": len(live)}
    w("samples/incoming/2025-11-04/TS.VAL03..HH.D.2025.308.realtime.mseed", out_rt)
    w("samples/incoming/2025-11-04/TS.VAL03..HH.D.2025.308.backfill-0612.mseed", out_bf)
    w("samples/notes/val03_radio.txt", """VAL03 (Valle Nevado ridge, 3,120 m): the radio link died at 01:10 UTC on 4 Nov (snow on the
dish). Station kept recording to its buffer. Link back 02:40; the station pushed its buffer at 06:12 (backfill file).
The buffer overflowed for a few minutes in the middle, so that bit is gone for good. Analysts want the day complete
wherever it can be.
""")
    truth["s2"] = tr


def s3(truth):
    """QLL04: records trickling in as 160 tiny files (one per telemetry poll), with repeats and disorder."""
    rng = random.Random(20251105)
    t0 = us_of("2025-11-05T00:00:00Z")
    n = 2 * 3600 * 100
    sm = signal(rng, n, base=75, quakes=[(300_000, 22_000, 2500)])
    recs = encode_stream("TS", "QLL04", "", "HHZ", t0, sm, 10_000)
    items = [r[2] for r in recs]
    files, i = [], 0
    while i < len(items):
        k = rng.randint(1, 5)
        chunk = items[i:i + k]
        if rng.random() < 0.12 and i > 5:
            chunk = [items[i - rng.randint(1, 4)]] + chunk  # a repeat of an earlier record
        files.append(chunk)
        i += k
    for j in range(8):  # some polls delivered out of order
        p = rng.randrange(5, len(files) - 6)
        files.insert(p + rng.randint(1, 4), files.pop(p))
    for j, ch in enumerate(files):
        w(f"samples/incoming/2025-11-05/trickle/QLL04_{j:03d}.mseed", b"".join(ch))
    truth["s3"] = {"files": len(files), "records": len(recs), "all": summary(sm), "crash_points": [1, 7, 40],
                   "w_0050_0110": summary(window(sm, t0, 10_000, us_of("2025-11-05T00:50:00Z"), us_of("2025-11-05T01:10:00Z")))}


def s4(truth):
    """A partner network's old datalogger: 4096-byte records, Steim1, little-endian headers, time correction."""
    rng = random.Random(20251106)
    t0 = us_of("2025-11-06T00:00:00Z")
    n = 3600 * 40
    tr = {}
    for cha, tc, flags in (("BHZ", 153, 0), ("BHN", 153, 0x02)):
        sm = signal(rng, n, base=-20, quakes=[(90_000, 18_000, 1500)], noise=40)
        # BHZ: header time + correction = true time (correction NOT yet applied); BHN: correction already applied (bit 1)
        recs = encode_stream("TP", "LIR02", "10", cha, t0, sm, 25_000, reclen=4096, steim=1, rate=(40, 1), little=True,
                             time_corr=tc, act_flags=flags)
        w(f"samples/partner/2025-11-06/TP.LIR02.10.{cha}.D.2025.310.mseed", b"".join(r for _, _, r, _ in recs))
        p = ms2_parse(recs[0][2])
        tr[cha] = {"all": summary(sm), "first_sample": iso_of(p["start_us"]), "records": len(recs),
                   "w_0010_0011": summary(window(sm, t0, 25_000, us_of("2025-11-06T00:10:00Z"), us_of("2025-11-06T00:11:00Z")))}
    tr["BHZ"]["header_time_first"] = "2025-11-05T23:59:59.984700Z"
    w("samples/docs/partner_datalogger.txt", """Partner network TP (Liria valley array): what their old dataloggers send
(from their tech's email, Nov 2025)

- miniSEED 2, 4096-byte records, Steim1 (encoding 10).
- Header byte order is little-endian (word order 0 in blockette 1000). The Steim frames themselves are big-endian,
  as the SEED manual requires.
- Location code "10" on every channel.
- The GPS on LIR02 is slow to lock; the logger writes a time correction (header field at byte 40, units of
  0.0001 s). On BHZ it is NOT applied to the start time yet; on BHN the "time correction applied" bit (activity
  flags, bit 1) is set. Apply it only when the bit is clear, like the SEED manual says.
""")
    truth["s4"] = tr


def s6(truth):
    """Analysts ask by local day: ANT05 (Santiago time, DST on 7 Sep 2025) and PNT01 (Punta Arenas, UTC-3 all year)."""
    rng = random.Random(20250906)
    t0 = us_of("2025-09-06T00:00:00Z")
    n = 3 * 86400
    tr = {}
    for sta, zone in (("ANT05", "America/Santiago"), ("PNT01", "America/Punta_Arenas")):
        sm = signal(rng, n, base=500, noise=3)
        recs = encode_stream("TS", sta, "", "LHZ", t0, sm, 1_000_000, rate=(1, 1))
        w(f"samples/archive_lh/TS.{sta}..LHZ.D.2025.249-251.mseed", b"".join(r for _, _, r, _ in recs))
        z = ZoneInfo(zone)
        for day in ("2025-09-06", "2025-09-07"):
            a = datetime.fromisoformat(day).replace(tzinfo=z)
            b = (a.replace(tzinfo=None) + timedelta(days=1)).replace(tzinfo=z)
            au, bu = int((a - EPOCH).total_seconds() * 1e6), int((b - EPOCH).total_seconds() * 1e6)
            ws = window(sm, t0, 1_000_000, au, bu)
            tr[f"{sta}_{day}"] = dict(summary(ws), utc_start=iso_of(au), utc_end=iso_of(bu), zone=zone)
    w("samples/requests/requests_2025-09_mesa.csv", "station,channel,local_day,zone,requested_by\n"
      "ANT05,LHZ,2025-09-06,America/Santiago,turno noche\nANT05,LHZ,2025-09-07,America/Santiago,turno noche\n"
      "PNT01,LHZ,2025-09-07,America/Punta_Arenas,turno noche\n")
    w("samples/notes/analysts_local_days.txt", """From the duty analysts (mesa de turno):
We think in local days. Santiago changed to summer time on Sunday 7 Sep 2025 (00:00 became 01:00), so "7 September"
is only 23 hours long there. Magallanes stations (PNT01) stay on UTC-3 all year. The old picking program also cannot
cope with holes; for its exports please fill holes shorter than one second by straight lines between the neighbours.
""")
    truth["s6"] = tr


DOC_V2 = """TSF segment format, version 2 (M. Rojas, Nov 2025; for the miniSEED 3 stations). Little-endian.

Changes from version 1:
  - magic "TSF2", format version 2
  - stream id becomes the FDSN source identifier, up to 64 bytes ("FDSN:TS_PAN02__H_H_Z"); version-1 ids
    "NET.STA.LOC.CHA" convert as FDSN:NET_STA_LOC_B_S_SS (band, source, subsource from the 3-letter channel)
  - times in nanoseconds since 1970 (i64) instead of microseconds
  - sample rate as f64 (Hz; negative = period in seconds, as in miniSEED 3) instead of the rational pair
  - each index entry gains: record format (u8: 2 = miniSEED 2, 3 = miniSEED 3) and data publication version (u8)

  off   size  field
  0     4     magic "TSF2"
  4     2     format version (2)
  6     2     flags (bit 0: written by compaction)
  8     64    source id, ASCII, NUL padded
  72    8     first sample time, ns (i64)
  80    8     last sample time, ns (i64)
  88    8     sample rate (f64)
  96    4     number of blocks N (u32)
  100   4     CRC-32 (IEEE) of bytes 0..99
  104   32*N  block index: start ns (i64) | samples (u32) | offset (u32) | length (u32) | encoding (u8) |
              record format (u8) | publication version (u8) | 9 bytes zero
  ...         the blocks (original miniSEED 2 or miniSEED 3 records, verbatim)

Version-1 segments must stay readable for as long as the archive exists. Compaction writes version 2 only, so old
segments turn into version 2 as they get compacted. A reader that meets a version it does not know must refuse that
segment by name and keep serving the others.
"""


def s7(truth):
    rng = random.Random(20251110)
    t0 = us_of("2025-11-10T09:00:00Z")
    n = 2 * 3600 * 100
    sm = signal(rng, n, base=-210, quakes=[(355_000, 120_000, 4000)])
    half = 3600 * 100
    recs = encode_stream("TS", "PAN02", "", "HHZ", t0, sm[:half], 10_000)
    w("samples/incoming/2025-11-10/TS.PAN02..HHZ.D.2025.314.0900.mseed", b"".join(r for _, _, r, _ in recs))
    out, i, prev = b"", half, sm[half - 1]
    extra = b'{"FDSN":{"Time":{"Quality":100}}}'
    while i < n:
        rec, used = ms3_record("FDSN:TS_PAN02__H_H_Z", (t0 + i * 10_000) * 1000, sm, i, prev, 100.0, 7, 1, extra)
        p = ms3_parse(rec)
        assert p["samples"] == sm[i:i + used]
        out += rec
        prev = sm[i + used - 1]
        i += used
    w("samples/incoming/2025-11-10/TS.PAN02..HHZ.2025.314.1000.ms3", out)
    w("samples/docs/tsf_segment_v2.txt", DOC_V2)
    w("samples/notes/pan02_new_digitizer.txt", """PAN02 got the new digitizer at 10:00 UTC on 10 Nov. Before: miniSEED 2 as always.
From 10:00 the station sends miniSEED 3 (FDSN 2023: little-endian header, CRC-32C, nanosecond start, source id
FDSN:TS_PAN02__H_H_Z, extra headers in JSON). Same sensor, same 100 Hz; analysts want one continuous HHZ.
""")
    # a segment written by a future version: must be refused clearly while the rest keeps working
    v3 = bytearray(b"TSF2" + struct.pack("<HH", 3, 0) + b"FDSN:TS_PAN02__H_H_Z".ljust(64, b"\0") + b"\0" * 32)
    struct.pack_into("<I", v3, 100, zlib.crc32(bytes(v3[:100])) & 0xFFFFFFFF)
    w("check_inputs/future/2025/TS/PAN02/HHZ.D/TS.PAN02..HHZ.D.2025.314.11.tsf", bytes(v3))
    truth["s7"] = {"all": summary(sm), "ms3_hour": summary(sm[half:]), "ms2_hour": summary(sm[:half]),
                   "w_0930_1030": summary(window(sm, t0, 10_000, us_of("2025-11-10T09:30:00Z"), us_of("2025-11-10T10:30:00Z"))),
                   "first_ms3_sample": "2025-11-10T10:00:00.000000000Z"}


def notes():
    w("samples/notes/october_request_crash.txt", """Ticket from the analysts, 3 Nov 2025: "PAN01, all six channels, the whole of October".
The prototype loaded it into memory, the archive VM (8 GB, shared with the SeedLink server) went into swap and the
real-time feed stalled for 20 minutes. A month of PAN01 is about 1.25 GB of miniSEED (4096-byte records, the
October dump on the archive disk). The engine must stay under 256 MB whatever the request.
""")
    w("samples/docs/partner_networks.txt", """From 1 Dec 2025 the centre archives three partner networks (TP, TQ, TR) besides our own TS.
Together about 1,700 stations; every station sends six state-of-health channels at 0.1 Hz (VM1-VM3 mass positions,
VEI supply voltage, VKI temperature, VCO clock quality) besides its seismic channels: about 10,000 SOH streams.
soh/soh_200streams_2025-11-01_02.mseed is a 200-stream excerpt (two days) for the bench.
""")
    w("samples/notes/availability_report.txt", """Monthly data-availability report (for the partners and the ministry): one line per stream with its
gaps. On the 10,000 SOH streams the prototype's report ran for 40 minutes and kept the archive disk at 100% the
whole time. It should read the index, not the data: at most 2,000 seeks for the whole report.
""")


def s10(truth):
    w("samples/notes/dq_committee_2025-12.txt", """Data quality committee, minutes, 2 Dec 2025 (excerpt)

3. Interpolated samples. A conference poster used PAN01 accelerations that contained straight-line fills made by our
own export for the old picking program. Decision: nothing that leaves the centre may contain samples that were not
recorded. The old picking program is retired this month; the new one reads gaps natively. Exports must keep holes
as holes and say where they are.
""")


def main():
    truth = {"network": "TS (fictional code)", "gap_rule": "a gap is reported from the last sample before to the first "
             "sample after, when they are more than 1.5 sample periods apart"}
    s1(truth)
    s2(truth)
    s3(truth)
    s4(truth)
    s6(truth)
    s7(truth)
    notes()
    s10(truth)
    w("truth/tsfold.json", json.dumps(truth, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
