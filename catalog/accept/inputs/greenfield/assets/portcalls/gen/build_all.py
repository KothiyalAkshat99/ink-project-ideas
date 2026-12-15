#!/usr/bin/env python3
"""Build the portcalls fixtures (samples/ except samples/ais/), check-only inputs and truth.

    python3 -I gen/build_all.py            # everything, including the gitignored year (samples/ais_year/, ~110 MB)

Real: samples/ais/AIS_2023_01_0[1-8]_mobile.csv, cut by gen/cut.py from NOAA/BOEM Marine Cadastre AIS daily files
(public domain). Synthetic: the persona's berth/anchorage polygons (gen/zones.py, drawn over the real moored clusters),
the year replay (the eight real days repeated in 8-day blocks with shifted MMSIs), the port receiver's NMEA log
(the real days 6-8 encoded as AIVDM, with planted position jumps) and the check-only jump file.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, random, shutil, zipfile
from datetime import datetime, timedelta, date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref, zones  # noqa: E402

ROOT = HERE.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
AIS = sorted(str(p) for p in (S / "ais").glob("AIS_2023_01_0*_mobile.csv"))
assert len(AIS) == 8, "run gen/cut.py first (samples/ais/)"
rng = random.Random(1301)
TRUTH = {}


def wjson(rel, obj, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1) + "\n")


def fc(features):
    return {"type": "FeatureCollection", "features": features}


def summarise(calls):
    return {f"{c['mmsi']}|{c['berth_arrival'] or 'open'}": c for c in calls}


def key_calls(calls, names):
    out = {}
    for c in calls:
        if c["name"] in names:
            out.setdefault(c["name"], []).append(c)
    return out


# ---------------------------------------------------------------- NMEA (AIVDM) encoding of real positions
def sixbit_str(s, n):
    s = (s or "").upper()[:n].ljust(n, "@")
    out = []
    for ch in s:
        v = ord(ch)
        v = v - 64 if 64 <= v < 96 else (v if 32 <= v < 64 else 32)
        out.append((v, 6))
    return out


def armour(fields):
    bits = "".join(format(v & ((1 << n) - 1), f"0{n}b") for v, n in fields)
    pad = (6 - len(bits) % 6) % 6
    bits += "0" * pad
    chars = []
    for i in range(0, len(bits), 6):
        v = int(bits[i:i + 6], 2)
        v += 48
        if v > 87:
            v += 8
        chars.append(chr(v))
    return "".join(chars), pad


def cks(s):
    x = 0
    for ch in s:
        x ^= ord(ch)
    return f"{x:02X}"


def sentence(payload, pad, ts, total=1, num=1, seq=""):
    body = f"AIVDM,{total},{num},{seq},A,{payload},{pad}"
    tag = f"c:{int(ts.replace(tzinfo=None).timestamp() - datetime(1970, 1, 1).timestamp())}"
    return f"\\{tag}*{cks(tag)}\\!{body}*{cks(body)}"


def type1(mmsi, ts, la, lo, sog, cog, hdg, status):
    f = [(1, 6), (0, 2), (int(mmsi), 30), (status, 4), (-128, 8), (min(1022, round(sog * 10)), 10), (0, 1),
         (round(lo * 600000), 28), (round(la * 600000), 27), (round((cog if cog < 360 else 360) * 10), 12),
         (hdg if 0 <= hdg <= 359 else 511, 9), (ts.second, 6), (0, 2), (0, 3), (0, 1), (0, 19)]
    return armour(f)


def type5(mmsi, imo, callsign, name, vtype, length, width, draft):
    imo_n = int(imo[3:]) if imo and imo.startswith("IMO") and imo[3:].isdigit() else 0
    bow = int(length * 0.85) if length else 0
    stern = int(length) - bow if length else 0
    port = int(width / 2) if width else 0
    f = [(5, 6), (0, 2), (int(mmsi), 30), (0, 2), (imo_n, 30)] + sixbit_str(callsign, 7) + sixbit_str(name, 20) + \
        [(vtype, 8), (bow, 9), (stern, 9), (port, 6), (int(width) - port if width else 0, 6), (1, 4), (0, 4), (0, 5), (24, 5),
         (60, 6), (int(round((draft or 0) * 10)), 8)] + sixbit_str("US MOB", 20) + [(0, 1), (0, 1)]
    return armour(f)


def build_nmea(paths, jumps):
    """returns {day: [lines]} and the decoded rows (what a correct decoder yields) for truth."""
    rows = []
    for p in paths:
        with open(p, newline="") as f:
            rows += list(csv.DictReader(f))
    rows.sort(key=lambda r: (r["BaseDateTime"], r["MMSI"]))
    static = {}
    for r in rows:
        static.setdefault(r["MMSI"], r)
    lines, decoded, last5 = {}, [], {}
    seq = 0
    jump_at = {(j["mmsi"], j["ts"]): j for j in jumps}
    for r in rows:
        ts = datetime.fromisoformat(r["BaseDateTime"])
        m = r["MMSI"]
        day = ts.date().isoformat()
        if m not in last5 or ts - last5[m] >= timedelta(hours=1) or last5[m].date() != ts.date():
            s = static[m]
            num = lambda v: float(v) if v else 0.0  # noqa: E731
            payload, pad = type5(m, s["IMO"], s["CallSign"], s["VesselName"], int(float(s["VesselType"])), num(s["Length"]),
                                 num(s["Width"]), num(s["Draft"]))
            seq = seq % 9 + 1
            a, b = payload[:60], payload[60:]
            lines.setdefault(day, []).append(sentence(a, 0, ts, 2, 1, str(seq)))
            lines.setdefault(day, []).append(sentence(b, pad, ts, 2, 2, str(seq)))
            last5[m] = ts
        sog = float(r["SOG"])
        la, lo = float(r["LAT"]), float(r["LON"])
        if sog >= 102.3:
            sog_enc = 102.3
        else:
            sog_enc = sog
        try:
            st = int(r["Status"]) if r["Status"] != "" else 15
        except ValueError:
            st = 15
        cog = float(r["COG"]) if r["COG"] else 360.0
        hdg = int(float(r["Heading"])) if r["Heading"] else 511
        payload, pad = type1(m, ts, la, lo, sog_enc, cog, hdg, st)
        lines.setdefault(day, []).append(sentence(payload, pad, ts))
        decoded.append({"MMSI": m, "BaseDateTime": r["BaseDateTime"], "LAT": f"{round(la * 600000) / 600000:.6f}",
                        "LON": f"{round(lo * 600000) / 600000:.6f}", "SOG": f"{min(102.2, round(sog * 10) / 10) if sog < 102.3 else 102.3}",
                        "VesselName": r["VesselName"], "VesselType": r["VesselType"]})
        j = jump_at.get((m, r["BaseDateTime"]))
        if j:
            jts = ts + timedelta(seconds=20)
            payload, pad = type1(m, jts, j["lat"], j["lon"], 0.1, 0.0, 511, 1)
            lines[day].append(sentence(payload, pad, jts))
            decoded.append({"MMSI": m, "BaseDateTime": jts.isoformat(), "LAT": f"{round(j['lat'] * 600000) / 600000:.6f}",
                            "LON": f"{round(j['lon'] * 600000) / 600000:.6f}", "SOG": "0.1", "VesselName": r["VesselName"],
                            "VesselType": r["VesselType"]})
    return lines, decoded


# ---------------------------------------------------------------- the year replay
def year_files(out):
    """365 daily zips (2023-01-01..2023-12-31): the eight real days repeated in blocks, MMSIs shifted per block."""
    src = []
    for p in AIS:
        with open(p, newline="") as f:
            src.append(f.read().splitlines())
    hdr = src[0][0]
    out.mkdir(parents=True, exist_ok=True)
    for doy in range(365):
        block, k = divmod(doy, 8)
        day = date(2023, 1, 1) + timedelta(days=doy)
        shift = timedelta(days=block * 8)
        b = io.StringIO()
        b.write(hdr + "\n")
        for line in src[k][1:]:
            p = line.split(",")
            if block:
                m = int(p[0])
                p[0] = str(m // 1000000 * 1000000 + (m % 1000000 + block * 7919) % 1000000)
                p[1] = (datetime.fromisoformat(p[1]) + shift).isoformat()
            b.write(",".join(p) + "\n")
        zp = out / f"AIS_{day:%Y_%m_%d}_mobile.zip"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            zi = zipfile.ZipInfo(f"AIS_{day:%Y_%m_%d}_mobile.csv", date_time=(2024, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, b.getvalue())


def stats_calls(calls):
    comp = [c for c in calls if c["dwell_hours"] is not None]
    return {"calls": len(calls), "complete": len(comp), "dwell_hours": round(sum(c["dwell_hours"] for c in comp), 2),
            "by_berth": {b: sum(1 for c in calls if c["berths"][0] == b) for b in sorted({c["berths"][0] for c in calls})}}


def main():
    for p in (T, C, S / "zones", S / "receiver", S / "notes"):
        if p.exists():
            shutil.rmtree(p)
    F = zones.features()
    wjson("zones/berths_anchorages.geojson", fc(F))
    # s9: berth CT-2 extended north after a survey; s10: P2-W split into two berths from 2023-01-05
    F9 = [f for f in F if f["properties"]["id"] not in ("NW-1", "NW-2")]
    F9.insert(14, zones.feature("NW-12", "berth", 30.7150, 30.7192, -88.0435, -88.0400))
    wjson("zones/berths_anchorages_2023-02-edit.geojson", fc(F9))
    F10 = []
    for f in F:
        if f["properties"]["id"] == "P2-W":
            F10.append(zones.feature("P2-W", "berth", 30.6980, 30.7050, -88.0410, -88.0378, valid_to="2023-01-04"))
            F10.append(zones.feature("P2-W1", "berth", 30.6980, 30.7015, -88.0410, -88.0378, valid_from="2023-01-05", replaces="P2-W"))
            F10.append(zones.feature("P2-W2", "berth", 30.7015, 30.7050, -88.0410, -88.0378, valid_from="2023-01-05", replaces="P2-W"))
        else:
            F10.append(f)
    wjson("zones/berths_anchorages_versions.geojson", fc(F10))
    (S / "notes").mkdir(parents=True, exist_ok=True)
    (S / "notes/p2w_split_2023-01-05.txt").write_text(
        "From 5 January 2023 the old P2-W berth is operated as two berths, P2-W1 (south half) and P2-W2 (north half).\n"
        "A ship that arrived before the change keeps the berth it arrived at for the whole stay.\n")
    (S / "notes/nw12_merge_2023-02.txt").write_text(
        "February: the fender between NW-1 and NW-2 has been removed; the two are now one berth, NW-12 (redrawn in the edit file).\n")

    # ------------------------------------------------ truth s1..s5 (CSV)
    st1 = {}
    T1, _ = ref.tracks(ref.load_rows(AIS[:3]), st1)
    TRUTH["s1"] = {"files": [Path(p).name for p in AIS[:3]], "stats": st1,
                   "positions_per_vessel": {m: len(v) for m, v in T1.items()},
                   "names": {m: n for m, n in _.items()}}
    c2, s2 = ref.register(AIS[:3], F)
    TRUTH["s2"] = {"files": [Path(p).name for p in AIS[:3]],
                   "stays": {m: [{k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in s.items()} for s in st] for m, st in s2.items()}}
    c3, s3 = ref.register(AIS[:5], F)
    TRUTH["s3"] = {"files": [Path(p).name for p in AIS[:5]], "calls": c3, "occupancy": ref.occupancy(s3), "summary": stats_calls(c3)}
    st4 = {}
    c4, s4 = ref.register(AIS, F, min_minutes=30, jumps=True, stats=st4)
    c4old, _ = ref.register(AIS, F)
    TRUTH["s4"] = {"files": [Path(p).name for p in AIS], "calls": c4, "summary": stats_calls(c4), "stats": st4,
                   "s2_rules_summary": stats_calls(c4old), "occupancy": ref.occupancy(s4)}
    c3new, _ = ref.register(AIS[:5], F, min_minutes=30, jumps=True)
    TRUTH["s3_after_s4"] = {"calls": c3new, "summary": stats_calls(c3new)}
    # check-only: an anchored vessel's track with one position thrown into CT-1
    rows = [r for r in ref.load_rows([AIS[5]]) if r["VesselName"] == "GHAT"]
    i = len(rows) // 2
    bad = dict(rows[i])
    bad["BaseDateTime"] = (datetime.fromisoformat(rows[i]["BaseDateTime"]) + timedelta(seconds=30)).isoformat()
    bad["LAT"], bad["LON"], bad["SOG"] = "30.66600", "-88.03300", "0.1"
    rows.insert(i + 1, bad)
    C.mkdir(parents=True, exist_ok=True)
    with open(C / "ais_jump_GHAT_2023-01-06.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    cj, _ = ref.register([str(C / "ais_jump_GHAT_2023-01-06.csv")], F, min_minutes=30, jumps=True)
    TRUTH["s4"]["jump_file_calls"] = cj
    # ------------------------------------------------ s6/s9: the year (truth by blocks)
    blk = stats_calls(c4)
    part = stats_calls(ref.register(AIS[:5], F, min_minutes=30, jumps=True)[0])
    TRUTH["s6"] = {"days": 365, "blocks": 45, "calls": 45 * blk["calls"] + part["calls"],
                   "complete": 45 * blk["complete"] + part["complete"],
                   "dwell_hours": round(45 * blk["dwell_hours"] + part["dwell_hours"], 1),
                   "by_berth": {b: 45 * blk["by_berth"].get(b, 0) + part["by_berth"].get(b, 0) for b in blk["by_berth"]}}
    b9 = stats_calls(ref.register(AIS, F9, min_minutes=30, jumps=True)[0])
    p9 = stats_calls(ref.register(AIS[:5], F9, min_minutes=30, jumps=True)[0])
    TRUTH["s9"] = {"calls": 45 * b9["calls"] + p9["calls"],
                   "by_berth": {b: 45 * b9["by_berth"].get(b, 0) + p9["by_berth"].get(b, 0) for b in b9["by_berth"]},
                   "dwell_hours": round(45 * b9["dwell_hours"] + p9["dwell_hours"], 1)}
    # ------------------------------------------------ s8: the receiver log
    jumps = []
    for r in ref.load_rows([AIS[6]]):
        if r["VesselName"] in ("CMB CHARDONNAY", "POTINA", "BASIC GLORY") and len([j for j in jumps if j["name"] == r["VesselName"]]) < 2 \
                and r["BaseDateTime"][11:13] in ("06", "14"):
            jumps.append({"mmsi": r["MMSI"], "ts": r["BaseDateTime"], "name": r["VesselName"], "lat": 30.6662, "lon": -88.0330})
    lines, decoded = build_nmea(AIS[5:], jumps)
    for day, ls in lines.items():
        p = S / "receiver" / f"aivdm_{day}.log"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\r\n".join(ls) + "\r\n")
    dec = C / "_decoded_tmp.csv"
    with open(dec, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(decoded[0].keys()))
        w.writeheader()
        w.writerows(decoded)
    c8, _ = ref.register([str(dec)], F, min_minutes=30, jumps=True)
    dec.unlink()
    c8csv, _ = ref.register(AIS[5:], F, min_minutes=30, jumps=True)
    TRUTH["s8"] = {"calls": c8, "summary": stats_calls(c8), "csv_same_days_summary": stats_calls(c8csv), "planted_jumps": jumps}
    # ------------------------------------------------ s10: versioned layout
    c10, _ = ref.register(AIS, F10, min_minutes=30, jumps=True, versioned=True)
    TRUTH["s10"] = {"calls": [c for c in c10 if any(b.startswith("P2-W") for b in c["berths"])], "summary": stats_calls(c10)}
    T.mkdir(parents=True, exist_ok=True)
    (T / "portcalls.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True) + "\n")
    if "--no-year" not in sys.argv:
        year_files(S / "ais_year")


if __name__ == "__main__":
    main()
    print("ok")
