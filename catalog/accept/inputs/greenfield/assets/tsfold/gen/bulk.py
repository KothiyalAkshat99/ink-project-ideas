#!/usr/bin/env python3
"""tsfold bulk inputs, built from pre-encoded record templates (fast, deterministic, stdlib).

  python3 -I gen/bulk.py month    check_inputs/month/TS.PAN01..<CHA>.D.2025.10.mseed  (6 x ~270 MB, committed:false)
                                   + truth/s5_month.json
  python3 -I gen/bulk.py soh10k   check_inputs/soh/soh_10k_2025-11-01_02.mseed        (~128 MB, committed:false)
                                   + truth/s9_soh10k.json, truth/s9_soh10k_gaps.csv
  python3 -I gen/bulk.py soh200   samples/soh/soh_200streams_2025-11-01_02.mseed      (~2.6 MB, committed)
                                   + truth/s8_soh200.json

Each template is a real Steim2 record whose samples are known; only the sequence number and start time in the fixed
header change from copy to copy, so every record decodes, and sums are exact.
"""
import json, os, random, struct, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mseed import ms2_record, steim_decode, btime, us_of, iso_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def templates(rng, k, net, sta, loc, cha, reclen, rate, noise, base):
    out = []
    for _ in range(k):
        x, s = base, []
        for _i in range(9000 if reclen == 4096 else 1200):
            x += rng.randint(-noise, noise) - (x - base) // 400
            s.append(x)
        rec, used = ms2_record(1, net, sta, loc, cha, 0, s, 0, s[0], reclen, 2, rate)
        vals = s[:used]
        assert steim_decode(rec[64:], used, 2) == vals
        out.append((rec, used, vals))
    return out


def stamp(rec, seq, us):
    y, doy, hh, mm, ss, frac = btime(us)
    b = bytearray(rec)
    b[0:6] = b"%06d" % (seq % 1_000_000)
    struct.pack_into(">HHBBBBH", b, 20, y, doy, hh, mm, ss, 0, frac)
    return bytes(b)


def stream_records(tpls, rng, t0, t1, period, skip_spans=()):
    """yield (start_us, template index) covering [t0, t1); records starting inside a skip span are left out."""
    t, j = t0, rng.randrange(len(tpls))
    while t < t1:
        rec, used, vals = tpls[j]
        if not any(a <= t < b for a, b in skip_spans):
            yield t, j
        t += used * period
        j = (j + 1 + rng.randrange(3)) % len(tpls)


def month():
    rng = random.Random(202510)
    t0, t1 = us_of("2025-10-01T00:00:00Z"), us_of("2025-11-01T00:00:00Z")
    period = 10_000
    wa, wb = us_of("2025-10-15T12:00:00Z"), us_of("2025-10-15T14:00:00Z")
    tr = {"span": ["2025-10-01T00:00:00Z", "2025-11-01T00:00:00Z"], "channels": {}}
    d = os.path.join(ROOT, "check_inputs/month")
    os.makedirs(d, exist_ok=True)
    for k, cha in enumerate(("HHZ", "HHN", "HHE", "HNZ", "HNN", "HNE")):
        tpls = templates(rng, 40, "TS", "PAN01", "", cha, 4096, (100, 1), 20 if cha.startswith("HH") else 14, 100 * k)
        # outages: whole records missing
        gaps = [(us_of(a), us_of(b)) for a, b in (("2025-10-04T03:10:00Z", "2025-10-04T03:16:30Z"),
                                                  ("2025-10-19T22:47:00Z", "2025-10-19T23:05:00Z"))]
        if cha == "HHZ":
            gaps.append((us_of("2025-10-27T08:00:00Z"), us_of("2025-10-27T08:00:40Z")))
        recs = list(stream_records(tpls, rng, t0, t1, period, gaps))
        # late arrivals: 30 records written 2-20 minutes of data later in the file
        order = list(range(len(recs)))
        for _ in range(30):
            p = rng.randrange(1000, len(order) - 400)
            order.insert(p + rng.randint(30, 300), order.pop(p))
        cnt = tot = 0
        mn, mx = None, None
        wc = ws = 0
        prev_end, glist = None, []
        for s, j in recs:
            _, used, vals = tpls[j]
            cnt += used
            tot += sum(vals)
            mn = min(vals) if mn is None else min(mn, min(vals))
            mx = max(vals) if mx is None else max(mx, max(vals))
            if prev_end is not None and s - prev_end > 1.5 * period:
                glist.append({"last_before": iso_of(prev_end), "first_after": iso_of(s)})
            prev_end = s + (used - 1) * period
            if s < wb and prev_end >= wa:
                for i, v in enumerate(vals):
                    if wa <= s + i * period < wb:
                        wc += 1
                        ws += v
        with open(os.path.join(d, f"TS.PAN01..{cha}.D.2025.10.mseed"), "wb") as fh:
            buf = []
            for q, i in enumerate(order):
                s, j = recs[i]
                buf.append(stamp(tpls[j][0], q + 1, s))
                if len(buf) == 4096:
                    fh.write(b"".join(buf))
                    buf = []
            fh.write(b"".join(buf))
        tr["channels"][cha] = {"records": len(recs), "count": cnt, "sum": tot, "min": mn, "max": mx, "gaps": glist,
                               "bytes": len(recs) * 4096}
        if cha == "HHZ":
            tr["HHZ_w_1015_1200_1400"] = {"count": wc, "sum": ws}
    tr["total_bytes"] = sum(c["bytes"] for c in tr["channels"].values())
    with open(os.path.join(ROOT, "truth/s5_month.json"), "w") as fh:
        fh.write(json.dumps(tr, indent=1, sort_keys=True) + "\n")
    print({k: (v["records"], v["count"]) for k, v in tr["channels"].items()}, tr["total_bytes"])


SYL = ["CHA", "PU", "LIM", "QUI", "ANT", "TAL", "CUR", "VAL", "LOS", "ARI", "TOC", "COP", "OVA", "SER", "RAN", "TEM",
       "OSO", "AYS", "COY", "NAV", "MEL", "PIC", "LAJ", "HUA", "CAL", "MAU", "ELQ", "LON", "PAR", "SAL"]


def soh(nstreams, path, truth_name, seed, gaps_csv=None):
    rng = random.Random(seed)
    nets = ["TS", "TP", "TQ", "TR"]
    chans = ["VM1", "VM2", "VM3", "VEI", "VKI", "VCO"]
    nsta = (nstreams + 5) // 6
    stations, seen = [], set()
    while len(stations) < nsta:
        name = rng.choice(SYL) + rng.choice(SYL)[:1] + str(rng.randrange(10))
        if name in seen:
            continue
        seen.add(name)
        stations.append((rng.choice(nets), name))
    streams = [(n, s, c) for n, s in stations for c in chans][:nstreams]
    sidx = {st: i for i, st in enumerate(stations)}
    t0, t1 = us_of("2025-11-01T00:00:00Z"), us_of("2025-11-03T00:00:00Z")
    period = 10_000_000
    tpls = templates(rng, 32, "TS", "XXXXX", "", "VM1", 512, (-10, 1), 2, 0)
    down = set(rng.sample(range(nsta), max(1, nsta * 7 // 1667)))
    rows, glist, per = [], [], {}
    order = list(range(len(streams)))
    rng.shuffle(order)
    out = bytearray()
    for si in order:
        net, sta, cha = streams[si]
        spans = []
        if sidx[(net, sta)] in down:
            spans.append((us_of("2025-11-02T09:00:00Z"), us_of("2025-11-02T15:00:00Z")))
        if rng.random() < 0.03:
            a = t0 + rng.randrange(0, 40) * 3600 * 1_000_000
            spans.append((a, a + rng.choice((2, 3, 5)) * 3600 * 1_000_000))
        recs = list(stream_records(tpls, rng, t0, t1, period, spans))
        sid = f"{net}.{sta}..{cha}"
        prev_end = None
        cnt = 0
        for q, (s, j) in enumerate(recs):
            rec, used, _ = tpls[j]
            b = bytearray(stamp(rec, q + 1, s))
            b[8:13] = sta.ljust(5).encode()
            b[13:15] = b"  "
            b[15:18] = cha.encode()
            b[18:20] = net.encode()
            out += b
            if prev_end is not None and s - prev_end > 1.5 * period:
                glist.append((sid, iso_of(prev_end), iso_of(s)))
            prev_end = s + (used - 1) * period
            cnt += used
        per[sid] = cnt
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(out)
    glist.sort()
    info = {"file": path, "streams": len(streams), "stations": nsta, "records": len(out) // 512,
            "gaps": len(glist), "streams_with_gaps": len({g[0] for g in glist}),
            "stations_down_0900_1500": sorted(f"{stations[i][0]}.{stations[i][1]}" for i in down),
            "gap_samples": [{"stream": g[0], "last_before": g[1], "first_after": g[2]} for g in glist[::max(1, len(glist) // 12)]],
            "samples_per_stream_example": {k: per[k] for k in sorted(per)[:3]}}
    with open(os.path.join(ROOT, f"truth/{truth_name}.json"), "w") as fh:
        fh.write(json.dumps(info, indent=1, sort_keys=True) + "\n")
    if gaps_csv:
        with open(os.path.join(ROOT, gaps_csv), "w") as fh:
            fh.write("stream,last_before,first_after\n" + "".join(f"{a},{b},{c}\n" for a, b, c in glist))
    print({k: info[k] for k in ("streams", "records", "gaps", "streams_with_gaps")})


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "month":
        month()
    elif what == "soh10k":
        soh(10_000, "check_inputs/soh/soh_10k_2025-11-01_02.mseed", "s9_soh10k", 20251101, "truth/s9_soh10k_gaps.csv")
    elif what == "soh200":
        soh(200, "samples/soh/soh_200streams_2025-11-01_02.mseed", "s8_soh200", 20251102)
    else:
        sys.exit("month | soh10k | soh200")
