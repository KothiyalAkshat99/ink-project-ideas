#!/usr/bin/env python3
"""Build every metervee fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:
  python3 -I gen/build_all.py           committed samples (NEM12, NEM13, DST file, late actuals), truth
  python3 -I gen/build_all.py --bulk    + samples/bulk/ (1,000 NMIs x 3 years, monthly gzipped NEM12, not committed)

NEM12 / NEM13 records follow AEMO's public "Meter Data File Format Specification NEM12 & NEM13" (100/200/300/400/500/
900 and 250/550): field order, quality flags (A, E, F, N, S, V), 30- and 5-minute interval lengths, market time (AEST,
UTC+10, no daylight saving). The retailer, metering data providers, participant ids, customers and NMIs are fictional.
Load shapes are synthetic; faults are injected; truth is computed here by the rules in samples/notes/.
"""
import sys
sys.dont_write_bytecode = True
import gzip, json, math, random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


CLASSES = {"OFFICE": (0.25, 1.0, 8, 18), "RETAIL": (0.3, 1.0, 9, 21), "COLD_STORE": (0.8, 1.0, 0, 24), "WORKSHOP": (0.15, 1.0, 7, 16)}


def class_shape(cls, weekday, n=48):
    base, peak, h0, h1 = CLASSES[cls]
    out = []
    for i in range(n):
        h = (i + 0.5) * 24 / n
        on = h0 <= h < h1 and (weekday < 5 or cls in ("RETAIL", "COLD_STORE"))
        v = peak if on else base
        if on:
            v *= 0.85 + 0.15 * math.sin(math.pi * (h - h0) / max(h1 - h0, 1))
        out.append(v)
    s = sum(out)
    return [x / s for x in out]


def site_day(rng, cls, daily_kwh, d, n=48):
    shp = class_shape(cls, d.weekday(), n)
    scale = daily_kwh * (0.9 + 0.2 * rng.random()) * (0.75 if d.weekday() >= 5 and cls in ("OFFICE", "WORKSHOP") else 1.0)
    return [round(scale * s * (0.92 + 0.16 * rng.random()), 3) for s in shp]


def f3(v):
    return f"{v:.3f}"


def nem12(sender, rows, created="202504020600", n=48):
    """rows: list of (nmi, meter, [(date, values, quality, events400)], reads500)"""
    out = [f"100,NEM12,{created},{sender},RETAILX"]
    for nmi, meter, days, reads, interval in rows:
        out.append(f"200,{nmi},E1,E1,E1,N1,{meter},KWH,{interval},")
        for d, vals, q, ev in days:
            if ev:
                out.append(f"300,{d:%Y%m%d}," + ",".join(f3(v) for v in vals) + f",V,,,{d + timedelta(days=1):%Y%m%d}060000,")
                for a, b, qq, rc in ev:
                    out.append(f"400,{a},{b},{qq},{rc},")
            else:
                out.append(f"300,{d:%Y%m%d}," + ",".join(f3(v) for v in vals) + f",{q},,,{d + timedelta(days=1):%Y%m%d}060000,")
        for ts, idx in reads:
            out.append(f"500,O,,{ts:%Y%m%d%H%M%S},{idx:.1f}")
    out.append("900")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- estimation rules (Jordan's notes)
def linear(prev, nxt, n):
    return [round(prev + (nxt - prev) * k / (n + 1), 3) for k in range(1, n + 1)]


def like_day(series, d, idxs, weeks=4):
    out = []
    for i in idxs:
        vals = []
        for wk in range(1, weeks + 1):
            dd = d - timedelta(days=7 * wk)
            v = series.get(dd)
            if v is not None and v[1][i] == "A":
                vals.append(v[0][i])
        out.append(round(sum(vals) / len(vals), 3) if vals else None)
    return out


def main(bulk=False):
    t = {}
    rng = random.Random(1203)
    start, end = date(2025, 1, 20), date(2025, 3, 31)
    days = [start + timedelta(days=k) for k in range((end - start).days + 1)]
    sites = [("4103000011", "Lindqvist Dental", "OFFICE", 95), ("4103000012", "Parkway Florists", "RETAIL", 60),
             ("4103000013", "Brennan Joinery", "WORKSHOP", 180), ("4103000014", "Quayside Chambers", "OFFICE", 240),
             ("4103000015", "Mulberry Grocers", "RETAIL", 310), ("4103000016", "Ostrander Print", "WORKSHOP", 150),
             ("4103000017", "Tallis Physio", "OFFICE", 70), ("4103000018", "Corella Cafe", "RETAIL", 120),
             ("4103000019", "Harbour Cold Stores - Pier 4", "COLD_STORE", 900), ("4103000020", "Westgate Malls - Kiosk 12", "RETAIL", 85),
             ("4103000021", "Ridge Veterinary", "OFFICE", 110), ("4103000022", "Fenwick Motors", "WORKSHOP", 260)]
    customer = {n: c.split(" - ")[0] for n, c, _, _ in sites}
    w("master/sites.csv", "nmi,customer,site,class\n" + "".join(f"{n},{customer[n]},{c},{cl}\n" for n, c, cl, k in sites))
    w("profiles/class_profiles.csv", "class,daytype," + ",".join(f"i{i + 1}" for i in range(48)) + "\n" + "".join(
        f"{cl},{dt}," + ",".join(f"{v:.6f}" for v in class_shape(cl, wd)) + "\n" for cl in CLASSES for dt, wd in (("weekday", 0), ("saturday", 5), ("sunday", 6))))
    truth_series = {}
    file_days = {}
    reads = {}
    for nmi, cname, cls, kwh in sites:
        r = random.Random(int(nmi))
        ser = {d: site_day(r, cls, kwh, d) for d in days}
        truth_series[nmi] = ser
        fd = {d: (list(v), ["A"] * 48) for d, v in ser.items()}
        file_days[nmi] = fd
    # ---- plants
    B, Cn, D, E, Fm, G, H, I, J = ("4103000012", "4103000013", "4103000014", "4103000015", "4103000016", "4103000017",
                                   "4103000018", "4103000019", "4103000020")
    dB, iB = date(2025, 3, 12), list(range(20, 23))          # 3 intervals 10:00-11:30
    dC, iC = date(2025, 3, 18), list(range(16, 28))          # 12 intervals 08:00-14:00
    dD, iD = date(2025, 3, 20), list(range(16, 32))          # zero run 08:00-16:00
    dE, iE = date(2025, 3, 25), 29                           # spike 14:30-15:00
    dG = date(2025, 3, 15)                                   # missing day (no 300 record)
    dH = date(2025, 3, 6)                                    # V day with 400 records
    dI, iI = date(2025, 3, 19), list(range(30, 36))          # 6 intervals 15:00-18:00 (cold store)
    dJ, iJ = date(2025, 3, 26), list(range(24, 34))          # 10 intervals (Westgate)
    for nmi, d, idx in ((B, dB, iB), (Cn, dC, iC), (I, dI, iI), (J, dJ, iJ)):
        v, q = file_days[nmi][d]
        for i in idx:
            v[i], q[i] = 0.0, "N"
    v, q = file_days[D][dD]
    for i in iD:
        v[i] = 0.0
    v, q = file_days[E][dE]
    v[iE] = round(v[iE] * 11, 3)
    del file_days[G][dG]
    v, q = file_days[H][dH]
    for i in range(10, 14):
        q[i] = "S14"
    # register reads: C and F at start and end of March; F's register runs 5 % ahead of its intervals
    def reg(nmi, factor=1.0):
        tot = sum(sum(truth_series[nmi][d]) for d in days if d >= date(2025, 3, 1))
        return [(datetime(2025, 3, 1, 0, 0), 48210.0), (datetime(2025, 4, 1, 0, 0), round(48210.0 + tot * factor, 1))]
    reads[Cn] = reg(Cn)
    reads[Fm] = reg(Fm, 1.05)
    rows = []
    for nmi, cname, cls, kwh in sites:
        dl = []
        for d in days:
            if d not in file_days[nmi]:
                continue
            v, q = file_days[nmi][d]
            if all(x == "A" for x in q):
                dl.append((d, v, "A", None))
            else:
                ev, k = [], 0
                while k < 48:
                    j = k
                    while j + 1 < 48 and q[j + 1] == q[k]:
                        j += 1
                    qq = q[k]
                    ev.append((k + 1, j + 1, qq if qq != "S14" else "S14", "" if qq == "A" else ("79" if qq == "N" else "51")))
                    k = j + 1
                dl.append((d, v, None, ev))
        rows.append((nmi, f"MTR{nmi[-4:]}", dl, reads.get(nmi, []), 30))
    w("nem12/MDPNORTH_NEM12_20250120_20250331.csv", nem12("MDPNORTH", rows))
    tot = lambda nmi, d: round(sum(truth_series[nmi][d]), 3)
    t["s1"] = {"nmis": len(sites), "daily_total": {"nmi": "4103000011", "date": "2025-03-03", "kwh": tot("4103000011", date(2025, 3, 3))},
               "march_total_A": round(sum(tot("4103000011", d) for d in days if d.month == 3), 3),
               "h_substituted": {"nmi": H, "date": "2025-03-06", "intervals": [11, 12, 13, 14], "flag": "S14"},
               "missing_day": {"nmi": G, "date": "2025-03-15"},
               "reads": {Cn: [r[1] for r in reads[Cn]], Fm: [r[1] for r in reads[Fm]]}}
    def reg_pct(nmi):
        isum = sum(v for d, (vals, qs) in file_days[nmi].items() if d.month == 3 for v in vals)
        dreg = reads[nmi][1][1] - reads[nmi][0][1]
        return round(100 * (dreg - isum) / isum, 2)
    # ---- s2: validation truth
    t["s2"] = {"gap": {B: {"date": "2025-03-12", "intervals": [i + 1 for i in iB]}, Cn: {"date": "2025-03-18", "intervals": [i + 1 for i in iC]},
                       G: {"date": "2025-03-15", "whole_day": True}},
               "zero_run": {"nmi": D, "date": "2025-03-20", "from": "08:00", "to": "16:00", "intervals": len(iD)},
               "spike": {"nmi": E, "date": "2025-03-25", "interval": iE + 1, "time": "14:30", "value": file_days[E][dE][0][iE]},
               "register_mismatch": {"nmi": Fm, "pct": reg_pct(Fm)}, "register_c_pct": reg_pct(Cn)}
    # ---- s3: estimation truth (default rules: linear <=4; class profile if register reads bracket; else like-day)
    series = {nmi: {d: (file_days[nmi][d][0], file_days[nmi][d][1]) for d in file_days[nmi]} for nmi in file_days}
    vB, _ = series[B][dB]
    estB = linear(vB[iB[0] - 1], vB[iB[-1] + 1], len(iB))
    # class profile for C: gap energy = register delta - all actual March intervals
    actual_march = sum(v for d, (vals, qs) in series[Cn].items() if d.month == 3 for v, qq in zip(vals, qs) if qq == "A")
    gapE = reads[Cn][1][1] - reads[Cn][0][1] - actual_march
    shp = class_shape("WORKSHOP", dC.weekday())
    sw = sum(shp[i] for i in iC)
    estC_cp = [round(gapE * shp[i] / sw, 3) for i in iC]
    estC_ld = like_day(series[Cn], dC, iC)
    estG = like_day(series[G], dG, range(48))
    estI_ld = like_day(series[I], dI, iI)
    vI, _ = series[I][dI]
    estI_lin = linear(vI[iI[0] - 1], vI[iI[-1] + 1], len(iI))
    estJ4 = like_day(series[J], dJ, iJ, 4)
    estJ6 = like_day(series[J], dJ, iJ, 6)
    t["s3"] = {"B_linear": estB, "C_class_profile": estC_cp, "C_class_profile_total": round(sum(estC_cp), 3), "gap_energy_C": round(gapE, 3),
               "G_like_day_total": round(sum(estG), 3), "G_like_day_first4": estG[:4], "I_like_day": estI_ld, "J_like_day4": estJ4,
               "methods": {B: "linear", Cn: "class_profile", G: "like_day", I: "like_day", J: "like_day"}}
    w("notes/validation_rules.txt", VAL_NOTE)
    w("notes/estimation_rules.txt", EST_NOTE)
    # ---- s4: DST local-time file
    t["s4"] = build_dst()
    # ---- s5: dispute export
    t["s5"] = {"nmi": Cn, "from": "2025-03-18", "to": "2025-03-18", "original_zero_intervals": len(iC), "estimate_total": t["s3"]["C_class_profile_total"]}
    # ---- s6: per-customer overrides
    w("config/customer_overrides.txt", OVERRIDES)
    t["s6"] = {"I_linear": estI_lin, "I_default_like_day": estI_ld, "J_like_day6": estJ6, "J_default_like_day4": estJ4,
               "unchanged_B": estB}
    # ---- s7: NEM13 + 5-minute NEM12
    t["s7"] = build_nem13_5min()
    # ---- s8: class profile removed
    w("notes/dispute_D-2025-117.txt", DISPUTE)
    t["s8"] = {"C_like_day": estC_ld, "C_like_day_total": round(sum(estC_ld), 3), "C_old_class_profile_total": t["s3"]["C_class_profile_total"]}
    # ---- s10: late actuals for the estimated gaps -> substitution report (s8 rules: C now like-day)
    late = []
    for nmi, d, idx in ((B, dB, iB), (Cn, dC, iC), (I, dI, iI), (J, dJ, iJ)):
        late.append((nmi, f"MTR{nmi[-4:]}", [(d, truth_series[nmi][d], "A", None)], [], 30))
    late.append((G, f"MTR{G[-4:]}", [(dG, truth_series[G][dG], "A", None)], [], 30))
    w("nem12/MDPNORTH_NEM12_LATE_20250410.csv", nem12("MDPNORTH", late, created="202504100600"))
    errs = {"linear": [], "like_day": []}
    for nmi, d, idx, est, m in ((B, dB, iB, estB, "linear"), (Cn, dC, iC, estC_ld, "like_day"), (I, dI, iI, estI_lin, "linear"),
                                (J, dJ, iJ, estJ6, "like_day"), (G, dG, list(range(48)), estG, "like_day")):
        for i, e in zip(idx, est):
            errs[m].append((e, truth_series[nmi][d][i]))
    t["s10"] = {m: {"n": len(v), "mae": round(sum(abs(a - b) for a, b in v) / len(v), 3),
                    "energy_err_pct": round(100 * (sum(a for a, b in v) - sum(b for a, b in v)) / sum(b for a, b in v), 2)} for m, v in errs.items()}
    t["s10"]["actual_B"] = truth_series[B][dB][iB[0]:iB[-1] + 1]
    # check-only
    w("broken_nem12.csv", "100,NEM12,2025040206,MDPNORTH,RETAILX\n200,4103000099,E1,E1,E1,N1,MTR0099,KWH,30,\n300,20250301,1.0,2.0\n"
      "400,5,2,Q,,\n300,2025-03-02," + ",".join(["x"] * 48) + ",A,,,\n500,O,,notadate,abc\n250,short\n", base=C)
    t["s9"] = BULK_TRUTH
    w("metervee.json", json.dumps(t, indent=1, sort_keys=True) + "\n", base=T)
    if bulk:
        build_bulk()


def build_dst():
    """MDPSOUTH wrote local time (AEDT from 5 Oct 2025 02:00) for two NMIs. True series is in market time."""
    out = {}
    rows = []
    start, end = date(2025, 9, 28), date(2025, 10, 12)
    for nmi, cls, kwh in (("4310000051", "OFFICE", 130), ("4310000052", "RETAIL", 210)):
        r = random.Random(int(nmi))
        market = {}
        for k in range((end - start).days + 1):
            d = start + timedelta(days=k)
            market[d] = site_day(r, cls, kwh, d)
        # flat list of (market timestamp start, value)
        flat = []
        for d in sorted(market):
            for i, v in enumerate(market[d]):
                flat.append((datetime(d.year, d.month, d.day) + timedelta(minutes=30 * i), v))
        change = datetime(2025, 10, 5, 2, 0)   # AEST 02:00 -> local 03:00
        local = {}
        for ts, v in flat:
            lt = ts + timedelta(hours=1) if ts >= change else ts
            local.setdefault(lt.date(), []).append(v)
        days = [(d, vals, "A", None) for d, vals in sorted(local.items()) if d <= end]
        rows.append((nmi, f"MTR{nmi[-4:]}", days, [], 30))
        out[nmi] = {"local_day_lengths": {str(d): len(v) for d, v in sorted(local.items()) if date(2025, 10, 4) <= d <= date(2025, 10, 6)},
                    "market_totals": {str(d): round(sum(market[d]), 3) for d in sorted(market) if date(2025, 10, 4) <= d <= date(2025, 10, 11)},
                    "repaired_tail_gap": {"date": "2025-10-12", "intervals": [47, 48]},
                    "local_totals_wrong": {str(d): round(sum(v), 3) for d, v in sorted(local.items()) if date(2025, 10, 5) <= d <= date(2025, 10, 6)}}
    w("nem12/MDPSOUTH_NEM12_20250928_20251012.csv", nem12("MDPSOUTH", rows, created="202510130600"))
    w("notes/MDPSOUTH_dst_email.txt", DST_NOTE)
    return out


def build_nem13_5min():
    out = {}
    # NEM13: accumulation reads, quarterly; one register rolls over at 99999
    recs = ["100,NEM13,202504020600,MDPWEST,RETAILX"]
    acc = {}
    for k, (nmi, prev, cur) in enumerate((("4407000101", 23105.0, 24982.0), ("4407000102", 81204.0, 84511.5),
                                         ("4407000103", 99512.0, 1288.0), ("4407000104", 5120.0, 5120.0))):
        qty = round((cur - prev) % 100000, 1)
        acc[nmi] = qty
        recs.append(f"250,{nmi},11,11,11,N1,MTR{nmi[-4:]},I,{prev:.1f},20250101093000,A,,,{cur:.1f},20250401101500,A,,,{qty:.1f},KWH,20250701,20250402060000,")
        recs.append("550,N,,A,")
    recs.append("900")
    w("nem13/MDPWEST_NEM13_2025Q1.csv", "\n".join(recs) + "\n")
    out["nem13"] = acc
    out["rollover"] = "4407000103"
    # NEM12 5-minute
    rows = []
    start, end = date(2025, 3, 1), date(2025, 3, 14)
    spikes = {}
    for nmi, cls, kwh in (("4103000301", "RETAIL", 400), ("4103000302", "OFFICE", 220), ("4103000303", "COLD_STORE", 1500)):
        r = random.Random(int(nmi))
        dl = []
        totals = {}
        for k in range((end - start).days + 1):
            d = start + timedelta(days=k)
            v = site_day(r, cls, kwh, d, n=288)
            if nmi == "4103000302" and d == date(2025, 3, 11):
                v[170] = round(v[170] * 12, 3)
                spikes[nmi] = {"date": "2025-03-11", "interval": 171, "time": "14:10"}
            totals[str(d)] = round(sum(v), 3)
            dl.append((d, v, "A", None))
        rows.append((nmi, f"MTR{nmi[-4:]}", dl, [], 5))
        out.setdefault("five_min_totals", {})[nmi] = {"2025-03-04": totals["2025-03-04"]}
    w("nem12/MDPNORTH_NEM12_5MIN_20250301_20250314.csv", nem12("MDPNORTH", rows, created="202503150600", n=288))
    out["five_min_spike"] = spikes
    return out


# ---------------------------------------------------------------- bulk (s9)
BULK_N, BULK_START, BULK_DAYS = 1000, date(2022, 7, 1), 1096
PROBES = {"4900000007": ("zero", date(2023, 11, 14), list(range(10, 34))), "4900000444": ("spike", date(2024, 6, 3), [27]),
          "4900000913": ("spike", date(2025, 2, 17), [33])}
BULK_TRUTH = {"nmis": BULK_N, "days": BULK_DAYS, "intervals": BULK_N * BULK_DAYS * 48,
              "probes": {k: {"kind": v[0], "date": str(v[1]), "intervals": [i + 1 for i in v[2]]} for k, v in PROBES.items()},
              "max_seconds": 60}


def build_bulk():
    cls_list = list(CLASSES)
    shapes = {(c, wd): class_shape(c, wd) for c in cls_list for wd in range(7)}
    month_rows = {}
    for n in range(BULK_N):
        nmi = f"49{n:08d}"
        r = random.Random(n)
        cls = cls_list[n % 4]
        kwh = r.uniform(40, 900)
        for k in range(BULK_DAYS):
            d = BULK_START + timedelta(days=k)
            shp = shapes[(cls, d.weekday())]
            sc = kwh * (0.9 + 0.2 * r.random())
            vals = [sc * s * (0.95 + 0.1 * ((i * 7919 + k * 104729 + n) % 100) / 100) for i, s in enumerate(shp)]
            if nmi in PROBES and PROBES[nmi][1] == d:
                kind, _, idx = PROBES[nmi]
                for i in idx:
                    vals[i] = 0.0 if kind == "zero" else vals[i] * 12
            month_rows.setdefault((d.year, d.month), {}).setdefault(nmi, []).append(
                f"300,{d:%Y%m%d}," + ",".join(f"{v:.3f}" for v in vals) + f",A,,,{d + timedelta(days=1):%Y%m%d}060000,")
    for (y, m), per in sorted(month_rows.items()):
        lines = [f"100,NEM12,{y}{m:02d}280600,MDPNORTH,RETAILX"]
        for nmi in sorted(per):
            lines.append(f"200,{nmi},E1,E1,E1,N1,MTR{nmi[-4:]},KWH,30,")
            lines += per[nmi]
        lines.append("900")
        p = S / f"bulk/MDPNORTH_NEM12_{y}{m:02d}.csv.gz"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as fh:
            with gzip.GzipFile(fileobj=fh, mode="wb", mtime=0) as g:
                g.write(("\n".join(lines) + "\n").encode())
        month_rows[(y, m)] = None


VAL_NOTE = """Validation rules (J. Nguyen) - run per NMI on 30-minute or 5-minute data, results per interval
GAP        an interval with quality N, or a day with no 300 record
ZERO_RUN   8 or more consecutive actual zero intervals (30-min; 48 for 5-min) on a site whose median for that
           interval over the previous 4 same weekdays is above 0.05 kWh (30-min)
SPIKE      an actual value more than 4 x the median of the same interval on the previous 4 same weekdays
REGISTER   over a period between two 500 register reads, the register difference and the sum of intervals differ
           by more than 1 % (report the difference in %); a period that contains a GAP is not checked (the
           missing energy is what estimation fills)
Substituted (S) and estimated (E) values from the MDP are kept and flagged, not validated as actuals.
"""
EST_NOTE = """Estimation (J. Nguyen) - originals are never changed; every estimate is a new version with method and reason
linear          a gap of 1-4 intervals with actual values on both sides: straight line between the last actual before
                and the first actual after
class_profile   a longer gap inside a period bracketed by two register reads, for a site with a class: the energy
                missing (register difference minus the actual intervals in the period) spread over the gap in
                proportion to the class profile (profiles/class_profiles.csv, weekday/saturday/sunday)
like_day        anything else: the average of the same interval on the same weekday in the previous 4 weeks (actual
                values only; skip weeks without one)
Round estimates to 3 decimals (kWh).
"""
OVERRIDES = """Contract estimation rules (from the two largest customers' supply agreements)
Harbour Cold Stores (all sites): linear interpolation for gaps of up to 8 intervals (their load is flat).
Westgate Malls (all sites): like-day uses the previous 6 same weekdays, not 4.
Everyone else: the default rules.
"""
DISPUTE = """Billing dispute D-2025-117 - Brennan Joinery (NMI 4103000013) - ombudsman reviewer's finding, 14 July
"The retailer's estimate for 18 March 08:00-14:00 was produced by scaling a generic workshop class profile to the
register read. Class profiles describe an average of many sites, not this site; the site's own history shows a
different daily shape. The estimate is not accepted."
Decision (J. Nguyen + billing): we stop using class profiles. Every estimate made with it is re-estimated with the
remaining methods; dispute exports show both versions.
"""
DST_NOTE = """From: MDPSOUTH data services
Subject: NEM12 files 28 Sep - 12 Oct
Our new MDM wrote interval timestamps in local time after the daylight saving change on 5 October. The 300 record for
5 October has 46 intervals. We are fixing it at our end from November. Files already sent will not be resent.
J. Nguyen: the spec says market time, no DST. Detect files like this, repair them into market time, and report what was
repaired.
"""


if __name__ == "__main__":
    main(bulk="--bulk" in sys.argv)
