#!/usr/bin/env python3
"""caseclimate asset generator (seeded, stdlib only). Run from the assets folder:
    python3 -I gen/make_all.py            # samples/, check_inputs/, truth/ (year set too, gitignored)
Writes Femke's klimaat/ folder: HOBOware CSV exports (fixed GMT+01:00 clock), Tinytag Explorer exports (local time
with DST), the logger register, Axiell-style movement exports, loan terms, calibration certificates, what-if plans,
the lender's report template and the 2026 year set; truth/ holds the reference engine's answers."""
import json, math, os, random, sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "klimaat")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
UTC = timezone.utc
SEED = 2607


def last_sunday(y, m):
    d = datetime(y, m + 1, 1) - timedelta(days=1) if m < 12 else datetime(y, 12, 31)
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return d


def ams_offset(t_utc):
    """Europe/Amsterdam offset (h) for a naive-UTC datetime (EU rule: 01:00 UTC last Sun Mar / Oct)."""
    y = t_utc.year
    start = last_sunday(y, 3).replace(hour=1)
    end = last_sunday(y, 10).replace(hour=1)
    return 2 if start <= t_utc < end else 1


def local_to_utc(s):
    """'YYYY-MM-DD HH:MM' Amsterdam local (never inside the repeated/skipped hour in our data) -> naive UTC."""
    t = datetime.strptime(s, "%Y-%m-%d %H:%M")
    for off in (2, 1):
        u = t - timedelta(hours=off)
        if ams_offset(u) == off:
            return u
    raise ValueError(s)


def utc_to_local(u):
    return u + timedelta(hours=ams_offset(u))


def wjoin(*p):
    path = os.path.join(*p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def write(path, text, enc="utf-8", nl="\n"):
    with open(wjoin(path), "w", encoding=enc, newline=nl) as f:
        f.write(text)


# ---------------------------------------------------------------- climate model
class Logger:
    def __init__(self, serial, model, location, unit="C", interval=15, kind="hobo", title=None):
        self.serial, self.model, self.location, self.unit = serial, model, location, unit
        self.interval, self.kind, self.title = interval, kind, title or location
        self.readings = []      # (t_utc naive, rh raw, t_c raw)  values exactly as written (after rounding)
        self.events = []        # (t_utc, column) HOBOware event rows


def base_climate(rng, t, base_t, base_rh, amp_t=0.5, amp_rh=0.8, phase=0.0):
    h = (t.hour + t.minute / 60.0) / 24.0 * 2 * math.pi
    doy = t.timetuple().tm_yday / 365.0 * 2 * math.pi
    tc = base_t + amp_t * math.sin(h - 1.9 + phase) + 0.6 * math.sin(doy - 1.6) + rng.gauss(0, 0.05)
    rh = base_rh + amp_rh * math.sin(h + 0.7 + phase) + 1.2 * math.sin(doy - 0.9) + rng.gauss(0, 0.15)
    return tc, rh


def grid(start_utc, end_utc, minutes):
    t = start_utc
    while t < end_utc:
        yield t
        t += timedelta(minutes=minutes)


def c_to_f(c):
    return c * 9 / 5 + 32


# ---------------------------------------------------------------- the loan L-2026-07 loggers (s1 ..)
G1 = timedelta(hours=1)
L07_START = datetime(2026, 3, 1, 0, 0) - G1       # 2026-03-01 00:00 GMT+01:00
L07_END = datetime(2026, 5, 1, 0, 0) - G1


def make_v07():
    rng = random.Random(SEED + 7)
    lg = Logger("20871431", "UX100-011", "Vitrine 07", "C", title="Vitrine 07")
    hum0 = datetime(2026, 4, 3, 9, 0) - G1        # humidifier fault, logger clock 09:00
    exact = {hum0 + timedelta(minutes=15 * k) for k in (1, 2, 9)}
    gap0, gap1 = datetime(2026, 4, 20, 11, 0) - G1, datetime(2026, 4, 20, 13, 30) - G1
    for t in grid(L07_START, L07_END, 15):
        if gap0 <= t < gap1:
            continue
        tc, rh = base_climate(rng, t, 20.1, 49.6)
        dt = (t - hum0).total_seconds() / 60
        if 0 <= dt <= 180:
            rh = 49.8 + 6.6 * math.sin(math.pi * dt / 180) + rng.gauss(0, 0.1)
        rh, tc = round(rh, 2), round(tc, 3)
        if t in exact:
            rh = 55.00
        lg.readings.append((t, rh, tc))
    lg.events = [(gap0, "Stopped"), (gap1 - timedelta(minutes=2), "Host Connected"), (L07_END - timedelta(minutes=15) + timedelta(minutes=3), "End Of File")]
    return lg


def make_v12():
    rng = random.Random(SEED + 12)
    lg = Logger("20871456", "UX100-011", "Vitrine 12", "F", title="Vit 12")
    fail0 = datetime(2026, 3, 25, 8, 0) - G1
    fail1 = datetime(2026, 3, 31, 8, 0) - G1
    reseal = datetime(2026, 4, 14, 11, 0) - G1
    for t in grid(L07_START, L07_END, 15):
        tc, rh = base_climate(rng, t, 20.8, 50.3, amp_t=0.35, amp_rh=0.6)
        if fail0 <= t < reseal:
            frac = min(1.0, (t - fail0) / (fail1 - fail0))
            target = 43.1 + 0.9 * math.sin((t.hour / 24) * 2 * math.pi)
            rh = rh * (1 - frac) + (target + rng.gauss(0, 0.12)) * frac
        elif t >= reseal:
            k = (t - reseal).total_seconds() / 3600
            if k < 24:
                rh = rh - (rh - 43.3) * math.exp(-k / 2.0)
        lg.readings.append((t, round(rh, 2), round(c_to_f(tc), 3)))
    lg.events = [(L07_END - timedelta(minutes=15) + timedelta(minutes=4), "End Of File")]
    return lg


Z3_DIPS = [2, 1, 2, 1, 1, 2, 1, 2, 1, 1, 2, 1]
Z3_GAPS = [1, 1, 1, 1, 1, 1, 6, 1, 1, 1, 1]


def make_z3():
    rng = random.Random(SEED + 3)
    lg = Logger("20871478", "UX100-011", "Zaal 3", "C", title="Zaal 3 wandkast")
    first = local_to_utc("2026-04-17 18:00")
    low = set()
    k = 0
    for i, d in enumerate(Z3_DIPS):
        for j in range(d):
            low.add(first + timedelta(minutes=15 * (k + j)))
        k += d + (Z3_GAPS[i] if i < len(Z3_GAPS) else 0)
    warm0, warm1 = local_to_utc("2026-04-17 19:00"), local_to_utc("2026-04-17 23:30")
    for t in grid(L07_START, L07_END, 15):
        tc, rh = base_climate(rng, t, 20.4, 50.1, amp_t=0.6, amp_rh=0.9)
        if t in low:
            rh = 41.2 + rng.random() * 2.9
        elif first - timedelta(hours=1) <= t <= first + timedelta(hours=9):
            rh = 46.3 + rng.random() * 1.8
        if warm0 <= t <= warm1:
            tc = 22.3 + 1.1 * math.sin(math.pi * (t - warm0) / (warm1 - warm0)) + rng.gauss(0, 0.05)
        lg.readings.append((t, round(rh, 2), round(tc, 3)))
    lg.events = [(L07_END - timedelta(minutes=15) + timedelta(minutes=2), "End Of File")]
    return lg


def hobo_ts(t_utc):
    t = t_utc + G1
    return t.strftime("%m/%d/%y %I:%M:%S %p")


def write_hobo(lg, path):
    u = "°F" if lg.unit == "F" else "°C"
    s = lg.serial
    lines = ['"Plot Title: %s"' % lg.title,
             '"#","Date Time, GMT+01:00","Temp, %s (LGR S/N: %s, SEN S/N: %s)","RH, %% (LGR S/N: %s, SEN S/N: %s)",'
             '"Host Connected (LGR S/N: %s)","Stopped (LGR S/N: %s)","End Of File (LGR S/N: %s)"' % (u, s, s, s, s, s, s, s)]
    rows = [(t, "r", (rh, tc)) for t, rh, tc in lg.readings] + [(t, "e", c) for t, c in lg.events]
    rows.sort(key=lambda r: (r[0], r[1] == "r"))
    cols = ["Host Connected", "Stopped", "End Of File"]
    for n, (t, k, v) in enumerate(rows, 1):
        if k == "r":
            lines.append("%d,%s,%.3f,%.2f,,," % (n, hobo_ts(t), v[1], v[0]))
        else:
            ev = ["Logged" if c == v else "" for c in cols]
            lines.append("%d,%s,,,%s" % (n, hobo_ts(t), ",".join(ev)))
    write(path, "\n".join(lines) + "\n")


def write_tinytag(lg, path, desc):
    lines = ['"","","%s",""' % desc,
             '"Serial Number","%s","",""' % lg.serial,
             '"Product","TGU-4500","",""',
             '"Logging Interval","%d Minutes","",""' % lg.interval,
             '"Time Zone","(UTC+01:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna","",""',
             '"Index","Date/Time","Temperature","Humidity"']
    for n, (t, rh, tc) in enumerate(lg.readings, 1):
        loc = utc_to_local(t)
        lines.append('"%d","%s","%.2f °C","%.1f %%RH"' % (n, loc.strftime("%d/%m/%Y %H:%M:%S"), tc, rh))
    write(path, "\r\n".join(lines) + "\r\n", enc="utf-8-sig", nl="")


# ---------------------------------------------------------------- reference engine
def apply_cal(cal, serial, t, rh, tc):
    best = None
    for c in cal.get(serial, []):
        if c[0] <= t and (best is None or c[0] > best[0]):
            best = c
    if best:
        return rh + best[1], tc + best[2]
    return rh, tc


def logger_at(register, location, t):
    for serial, loc, f, to in register:
        if loc == location and f <= t and (to is None or t < to):
            return serial
    return None


def pieces(obj, movements, loggers, register, cal, end_utc):
    """object's experienced series: [(start, end, rh, tc, serial)] + unknown spans [(start, end)]"""
    mv = sorted(movements[obj])
    out, unknown = [], []
    for i, (t0, loc) in enumerate(mv):
        t1 = mv[i + 1][0] if i + 1 < len(mv) else end_utc
        t1 = min(t1, end_utc)
        if t0 >= t1:
            continue
        covered = []
        # loggers may change within a segment (register from/to): walk readings of every logger at that location
        for serial, lg in loggers.items():
            if lg.location != loc and not any(r[1] == loc and r[0] == serial for r in register):
                continue
            iv = timedelta(minutes=lg.interval)
            for (t, rh, tc) in lg.readings:
                a, b = max(t, t0), min(t + iv, t1)
                if a >= b:
                    continue
                if logger_at(register, loc, t) != serial:
                    continue
                r2, t2 = apply_cal(cal, serial, t, rh, tc)
                covered.append((a, b, round(r2, 4), round(t2, 4), serial))
        covered.sort()
        cur = t0
        for p in covered:
            if p[0] > cur:
                unknown.append((cur, p[0]))
            cur = max(cur, p[1])
        if cur < t1:
            unknown.append((cur, t1))
        out += covered
    out.sort()
    return out, unknown


def mins(a, b):
    return (b - a).total_seconds() / 60.0


def measures(ps, unk, band):
    lo, hi, tlo, thi, mc = band["rh_min"], band["rh_max"], band["t_min"], band["t_max"], band["rh_change_24h"]
    rh_out = sum(mins(a, b) for a, b, rh, tc, s in ps if rh < lo or rh > hi)
    rh_low = sum(mins(a, b) for a, b, rh, tc, s in ps if rh < lo)
    rh_high = sum(mins(a, b) for a, b, rh, tc, s in ps if rh > hi)
    t_out = sum(mins(a, b) for a, b, rh, tc, s in ps if tc < tlo or tc > thi)
    change = 0.0
    from collections import deque
    win = deque()
    for p in ps:
        win.append(p)
        while win and win[0][0] <= p[0] - timedelta(hours=24):
            win.popleft()
        vals = [q[2] for q in win]
        if max(vals) - min(vals) > mc + 1e-9:
            change += mins(p[0], p[1])
    return {"rh_out_min": round(rh_out, 1), "rh_low_min": round(rh_low, 1), "rh_high_min": round(rh_high, 1),
            "temp_out_min": round(t_out, 1), "rh_change_min": round(change, 1),
            "unknown_min": round(sum(mins(a, b) for a, b in unk), 1),
            "covered_min": round(sum(mins(a, b) for a, b, *_ in ps), 1)}


def events(ps, band, merge_gap):
    lo, hi = band["rh_min"], band["rh_max"]
    outs = [(a, b) for a, b, rh, tc, s in ps if rh < lo or rh > hi]
    ev = []
    for a, b in outs:
        if ev and mins(ev[-1][1], a) <= merge_gap:
            ev[-1][1] = b
            ev[-1][2] += mins(a, b)
        else:
            ev.append([a, b, mins(a, b)])
    return ev


# ---------------------------------------------------------------- files
REGISTER_ROWS = []   # (serial, model, location, from_local, to_local, note)


def build_register(year_loggers):
    rows = [("20871431", "HOBO UX100-011", "Vitrine 07", "2025-09-12", "", ""),
            ("20871456", "HOBO UX100-011", "Vitrine 12", "2025-11-04", "", "logt in Fahrenheit (oude launch)"),
            ("20871478", "HOBO UX100-011", "Zaal 3", "2025-06-02", "", "wandkast naast deur"),
            ("1042873", "Tinytag Ultra 2 TGU-4500", "Vitrine 14", "2024-10-01", "", ""),
            ("1042911", "Tinytag Ultra 2 TGU-4500", "Vitrine 15", "2024-10-01", "", "")]
    for lg in year_loggers:
        rows.append((lg.serial, "HOBO UX100-011" if lg.kind == "hobo" else "Tinytag Ultra 2 TGU-4500",
                     lg.location, "2025-01-15", "", ""))
    return rows


def write_register(rows, path, extra_note=""):
    out = ["serial;model;locatie;vanaf;tot;opmerking"]
    for r in rows:
        out.append(";".join(r))
    write(path, "\n".join(out) + "\n")


def reg_tuples(rows):
    res = []
    for serial, model, loc, f, to, note in rows:
        res.append((serial, loc, local_to_utc(f + " 00:00"), local_to_utc(to + " 00:00") if to else None))
    return res


def axiell(rows, path):
    out = ["object_number,title,current_location,location_date,location_time,movement_reason,handled_by"]
    for r in rows:
        out.append(",".join('"%s"' % x if ("," in x) else x for x in r))
    write(path, "\n".join(out) + "\n")


L07_OBJ = {
    "L2026.07.1": "Paneel, Maria met Kind, ca. 1520",
    "L2026.07.2": "Verguld zilveren bokaal, 1612",
    "L2026.07.3": "Wandtapijtfragment, Oudenaarde, ca. 1560",
    "L2026.07.4": "Getijdenboek, losse folio met miniatuur",
}
MV07_CASES = [
    ("L2026.07.1", "Vitrine 07", "2026-03-02", "14:30", "opstelling tentoonstelling", "F. Hartog"),
    ("L2026.07.4", "Vitrine 07", "2026-03-02", "14:45", "opstelling tentoonstelling", "F. Hartog"),
    ("L2026.07.2", "Vitrine 12", "2026-03-02", "15:10", "opstelling tentoonstelling", "F. Hartog"),
    ("L2026.07.3", "Zaal 3", "2026-03-03", "10:00", "opstelling tentoonstelling", "R. Bakker"),
    ("L2026.07.1", "Vitrine 12", "2026-03-30", "09:15", "herinrichting zaal 2", "F. Hartog"),
]
MV07_FULL_EXTRA = [
    ("L2026.07.1", "Transport (koerier)", "2026-03-02", "06:40", "aankomst bruikleen", "koerier"),
    ("L2026.07.2", "Transport (koerier)", "2026-03-02", "06:40", "aankomst bruikleen", "koerier"),
    ("L2026.07.4", "Transport (koerier)", "2026-03-02", "06:40", "aankomst bruikleen", "koerier"),
    ("L2026.07.3", "Transport (koerier)", "2026-03-03", "07:00", "aankomst bruikleen", "koerier"),
    ("L2026.07.4", "Fotostudio", "2026-04-08", "10:00", "opname catalogus", "J. Visser"),
    ("L2026.07.4", "Vitrine 07", "2026-04-08", "12:05", "terug na fotografie", "J. Visser"),
]


def mv_dict(rows):
    d = {}
    for obj, loc, day, hm, *_ in rows:
        d.setdefault(obj, []).append((local_to_utc(day + " " + hm), loc))
    return d


def main():
    os.makedirs(T, exist_ok=True)
    truth = {}
    v07, v12, z3 = make_v07(), make_v12(), make_z3()
    write_hobo(v07, os.path.join(S, "hobo", "L-2026-07", "vitrine_07.csv"))
    write_hobo(v12, os.path.join(S, "hobo", "L-2026-07", "vitrine_12.csv"))
    write_hobo(z3, os.path.join(S, "hobo", "L-2026-07", "zaal_3.csv"))
    # check input: a truncated export (copied mid-write from the shuttle)
    txt = open(os.path.join(S, "hobo", "L-2026-07", "zaal_3.csv"), encoding="utf-8").read()
    cut = txt[: txt.index("\n", len(txt) // 3) + 30]
    write(os.path.join(CI, "zaal_3_afgebroken.csv"), cut)

    # s1 truth (logger clock days, °C)
    def summ(lg):
        tcs = [(tc - 32) * 5 / 9 if lg.unit == "F" else tc for _, _, tc in lg.readings]
        rhs = [rh for _, rh, _ in lg.readings]
        return {"count": len(lg.readings), "mean_t_c": round(sum(tcs) / len(tcs), 3), "min_rh": min(rhs),
                "max_rh": max(rhs), "min_t_c": round(min(tcs), 3), "max_t_c": round(max(tcs), 3)}
    for lg in (v07, v12, z3):
        truth["s1." + lg.serial] = summ(lg)
    day = [(t, rh, (tc - 32) * 5 / 9) for t, rh, tc in v12.readings if (t + G1).date().isoformat() == "2026-03-29"]
    truth["s1.v12_day_2026-03-29"] = {"count": len(day), "mean_t_c": round(sum(x[2] for x in day) / len(day), 3),
                                      "min_rh": min(x[1] for x in day), "max_rh": max(x[1] for x in day)}
    cut_rows = sum(1 for ln in cut.splitlines()[2:] if ln.count(",") >= 6 and ln.split(",")[2])
    truth["s1.truncated_complete_rows"] = cut_rows

    # ---- year loggers (also in the register)
    rngy = random.Random(SEED + 2026)
    year_loggers = []
    for i in range(34):
        loc = ["Vitrine %02d" % n for n in range(16, 40)] + ["Zaal %d" % n for n in range(4, 12)] + ["Depot A", "Depot B"]
        year_loggers.append(Logger(str(20872000 + 37 * i + rngy.randrange(30)), "UX100-011", loc[i], "C"))
    for i in range(6):
        year_loggers.append(Logger(str(1043000 + 53 * i + rngy.randrange(40)), "TGU-4500", "Kabinet %d" % (i + 1),
                                   "C", interval=10, kind="tinytag"))
    reg_rows = build_register(year_loggers)
    write_register(reg_rows, os.path.join(S, "loggers.csv"))
    register = reg_tuples(reg_rows)
    cal07 = {}

    # ---- s2 movements (cases only) + where-was truth
    axiell([(o, L07_OBJ[o], loc, d, hm, why, who) for o, loc, d, hm, why, who in MV07_CASES],
           os.path.join(S, "bewegingen", "L-2026-07_vitrines.csv"))
    loggers07 = {lg.serial: lg for lg in (v07, v12, z3)}
    mv1 = mv_dict(MV07_CASES)
    end07 = local_to_utc("2026-05-01 00:00")

    def reading_at(lg, t):
        best = None
        for r in lg.readings:
            if r[0] <= t < r[0] + timedelta(minutes=lg.interval):
                best = r
        return best
    for key, obj, when in (("before_move", "L2026.07.1", "2026-03-30 08:50"),
                           ("after_move", "L2026.07.1", "2026-03-30 09:40"),
                           ("cup", "L2026.07.2", "2026-03-29 14:20")):
        u = local_to_utc(when)
        loc = [l for t, l in sorted(mv1[obj]) if t <= u][-1]
        ser = logger_at(register, loc, u)
        r = reading_at(loggers07[ser], u)
        tc = r[2] if loggers07[ser].unit == "C" else (r[2] - 32) * 5 / 9
        truth["s2.where_" + key] = {"object": obj, "at": when, "location": loc, "serial": ser, "rh": r[1],
                                    "t_c": round(tc, 3)}

    def cvt(lgs):
        # copy of loggers with °C values for the engine
        res = {}
        for s, lg in lgs.items():
            n = Logger(lg.serial, lg.model, lg.location, "C", lg.interval, lg.kind)
            n.readings = [(t, rh, (tc - 32) * 5 / 9 if lg.unit == "F" else tc) for t, rh, tc in lg.readings]
            res[s] = n
        return res
    L07C = cvt(loggers07)

    # ---- s3 terms
    band07 = {"rh_min": 45.0, "rh_max": 55.0, "t_min": 18.0, "t_max": 22.0, "rh_change_24h": 5.0}
    write(os.path.join(S, "bruiklenen", "L-2026-07.yaml"), """\
# Bruikleenvoorwaarden L-2026-07 (overgenomen uit de bruikleenovereenkomst, art. 7 en bijlage B)
loan: L-2026-07
lender: Particuliere collectie, Gent
period: {start: 2026-03-02, end: 2026-04-30}      # einddatum telt mee (t/m 30 april)
objects: [L2026.07.1, L2026.07.2, L2026.07.3, L2026.07.4]
rh:
  min: 45          # %RH; 45,00 en 55,00 zelf zijn nog goed
  max: 55
  max_change_24h: 5   # %RH: verschil hoogste-laagste meting binnen de voorgaande 24 uur (glijdend venster)
temperature:
  min: 18          # °C
  max: 22
# Een meting geldt voor het meetinterval vanaf haar tijdstip (HOBO's: 15 minuten).
""")
    truth["s3"] = {}
    for obj in L07_OBJ:
        ps, unk = pieces(obj, mv1, L07C, register, {}, end07)
        truth["s3"][obj] = measures(ps, unk, band07)
    # ---- s4 calibration
    cal_rows = [("20871431", "KC-25-0917", "2025-09-11", "+0.5", "0.0", "Vaisala HMK15 zoutoplossingen"),
                ("20871456", "KC-25-1102", "2025-11-03", "-0.6", "0.0", ""),
                ("20871456", "KC-26-0318", "2026-03-18", "+2.1", "-0.3", "na herkalibratie maart"),
                ("20871478", "KC-26-0318", "2026-03-18", "0.0", "0.0", "binnen tolerantie")]
    out = ["serial,certificaat,geldig_vanaf,rh_correctie_pct,temp_correctie_c,opmerking"]
    out += [",".join(r) for r in cal_rows]
    write(os.path.join(S, "kalibratie", "certificaten_2025-2026.csv"), "\n".join(out) + "\n")
    cal = {}
    for s, c, f, rh, tc, _ in cal_rows:
        cal.setdefault(s, []).append((local_to_utc(f + " 00:00"), float(rh), float(tc)))
    truth["s4"] = {}
    for obj in L07_OBJ:
        ps, unk = pieces(obj, mv1, L07C, register, cal, end07)
        truth["s4"][obj] = measures(ps, unk, band07)
    # a reading at the effective boundary: Vitrine 12, 2026-03-18 00:00 local
    b = local_to_utc("2026-03-18 00:00")
    r = [x for x in v12.readings if x[0] == b][0]
    truth["s4.boundary_v12"] = {"raw_rh": r[1], "cal_rh": round(r[1] + 2.1, 2)}
    write(os.path.join(CI, "certificaten_onbekende_logger.csv"),
          "serial,certificaat,geldig_vanaf,rh_correctie_pct,temp_correctie_c,opmerking\n"
          "20871431,KC-25-0917,2025-09-11,+0.5,0.0,\n20879999,KC-26-0401,2026-04-01,+1.0,0.0,logger niet in register\n")

    # ---- s5 full movements
    full = MV07_CASES + MV07_FULL_EXTRA
    full.sort(key=lambda r: (r[2], r[3], r[0]))
    axiell([(o, L07_OBJ[o], loc, d, hm, why, who) for o, loc, d, hm, why, who in full],
           os.path.join(S, "bewegingen", "L-2026-07_volledig.csv"))
    mv2 = mv_dict(full)
    truth["s5"] = {}
    for obj in L07_OBJ:
        ps, unk = pieces(obj, mv2, L07C, register, cal, end07)
        m = measures(ps, unk, band07)
        m["unknown_spans"] = [[utc_to_local(a).strftime("%Y-%m-%d %H:%M"), utc_to_local(b).strftime("%Y-%m-%d %H:%M")] for a, b in unk]
        truth["s5"][obj] = m

    # ---- s6 Tinytag loan L-2026-19 (local time, DST end 25 Oct)
    rng = random.Random(SEED + 19)
    t14 = Logger("1042873", "TGU-4500", "Vitrine 14", "C", interval=10, kind="tinytag")
    t15 = Logger("1042911", "TGU-4500", "Vitrine 15", "C", interval=10, kind="tinytag")
    s0, s1 = local_to_utc("2026-10-01 00:00"), local_to_utc("2026-11-16 00:00")
    spike0 = datetime(2026, 10, 25, 1, 0)   # UTC = the second 02:00 local (CET)
    for t in grid(s0, s1, 10):
        tc, rh = base_climate(rng, t, 19.6, 47.8, amp_t=0.3, amp_rh=0.5)
        if spike0 <= t < spike0 + timedelta(hours=1):
            rh = 56.4 + rng.random() * 1.5        # humidifier restart after the clock change
        t14.readings.append((t, round(rh, 1), round(tc, 2)))
        tc2, rh2 = base_climate(rng, t, 19.9, 46.1, amp_t=0.3, amp_rh=0.6, phase=1.0)
        if datetime(2026, 11, 3, 6, 0) <= t < datetime(2026, 11, 3, 9, 20):
            rh2 = 44.1 + rng.random() * 0.7
        t15.readings.append((t, round(rh2, 1), round(tc2, 2)))
    write_tinytag(t14, os.path.join(S, "tinytag", "L-2026-19", "vitrine_14.csv"), "Vitrine 14 oost")
    write_tinytag(t15, os.path.join(S, "tinytag", "L-2026-19", "vitrine_15.csv"), "Vitrine 15")
    L19_OBJ = {"L2026.19.1": "Zilveren reliekhouder, ca. 1480", "L2026.19.2": "Ivoren diptiekje, ca. 1350"}
    mv19 = [("L2026.19.1", "Vitrine 14", "2026-10-02", "11:20", "opstelling", "F. Hartog"),
            ("L2026.19.2", "Vitrine 14", "2026-10-02", "11:35", "opstelling", "F. Hartog"),
            ("L2026.19.2", "Vitrine 15", "2026-10-28", "10:00", "andere opstelling", "F. Hartog")]
    axiell([(o, L19_OBJ[o], loc, d, hm, why, who) for o, loc, d, hm, why, who in mv19],
           os.path.join(S, "bewegingen", "L-2026-19.csv"))
    band19 = {"rh_min": 40.0, "rh_max": 55.0, "t_min": 16.0, "t_max": 22.0, "rh_change_24h": 6.0}
    write(os.path.join(S, "bruiklenen", "L-2026-19.yaml"), """\
# Bruikleenvoorwaarden L-2026-19 (bruikleengever: kerkfabriek, Maastricht)
loan: L-2026-19
lender: Kerkfabriek, Maastricht
period: {start: 2026-10-02, end: 2026-11-15}
objects: [L2026.19.1, L2026.19.2]
rh: {min: 40, max: 55, max_change_24h: 6}
temperature: {min: 16, max: 22}
# Tinytags meten elke 10 minuten; een meting geldt voor die 10 minuten.
""")
    L19 = {"1042873": t14, "1042911": t15}
    end19 = local_to_utc("2026-11-16 00:00")
    m19 = mv_dict(mv19)
    truth["s6"] = {"count_1042873": len(t14.readings), "count_1042911": len(t15.readings)}
    for obj in L19_OBJ:
        ps, unk = pieces(obj, m19, L19, register, {}, end19)
        truth["s6"][obj] = measures(ps, unk, band19)

    # ---- s7 events (L-2026-07, full movements + calibration)
    ps3, _ = pieces("L2026.07.3", mv2, L07C, register, cal, end07)
    ps1, _ = pieces("L2026.07.1", mv2, L07C, register, cal, end07)
    truth["s7"] = {}
    for g in (0, 60):
        ev = events(ps3, band07, g)
        truth["s7"]["tapestry_gap%d" % g] = {"count": len(ev), "longest_min": max(e[2] for e in ev),
                                             "first_start": utc_to_local(ev[0][0]).strftime("%Y-%m-%d %H:%M")}
        ev1 = events(ps1, band07, g)
        truth["s7"]["panel_gap%d" % g] = {"count": len(ev1), "longest_min": round(max(e[2] for e in ev1), 1)}
    ev = events(ps3, band07, 60)
    truth["s7"]["tapestry_gap60_events"] = [[utc_to_local(a).strftime("%Y-%m-%d %H:%M"),
                                             utc_to_local(b).strftime("%Y-%m-%d %H:%M"), m] for a, b, m in ev]

    # ---- s8 what-if
    write(os.path.join(S, "wat_als", "paneel_week_later.yaml"), """\
# Wat als het paneel een week later naar vitrine 12 was gegaan?
object: L2026.07.1
replace_move:
  original: {to: Vitrine 12, at: 2026-03-30 09:15}
  new_at: 2026-04-06 09:15
""")
    write(os.path.join(S, "wat_als", "paneel_na_reparatie.yaml"), """\
# En als we hadden gewacht tot de afdichting van vitrine 12 gerepareerd was?
object: L2026.07.1
replace_move:
  original: {to: Vitrine 12, at: 2026-03-30 09:15}
  new_at: 2026-04-15 09:15
""")
    truth["s8"] = {"real": truth["s5"]["L2026.07.1"]}
    for name, new in (("week_later", "2026-04-06 09:15"), ("after_repair", "2026-04-15 09:15")):
        alt = [r for r in full if not (r[0] == "L2026.07.1" and r[1] == "Vitrine 12")] + \
              [("L2026.07.1", "Vitrine 12", new[:10], new[11:], "wat-als", "")]
        ps, unk = pieces("L2026.07.1", mv_dict(alt), L07C, register, cal, end07)
        truth["s8"][name] = measures(ps, unk, band07)

    # ---- s9 lender template
    write(os.path.join(S, "rapport", "sjabloon_bruikleengever.txt"), """\
Klimaatverantwoording bruikleen — gevraagde onderdelen (uit de mail van de registrar in Gent, 12 mei)

Per object:
 1. objectnummer en titel
 2. periode (van–tot) en de standplaatsen met data
 3. afgesproken klimaatband (RH, temperatuur, max. RH-verandering per 24 uur)
 4. tijd buiten de band: RH te laag, RH te hoog, temperatuur, 24-uursverandering (in uren en minuten)
 5. tijd zonder metingen (transport, fotografie, uitval logger) apart vermelden, niet als "in orde"
 6. lijst van afwijkingen (begin, eind, duur, laagste/hoogste RH, welke logger)
 7. een grafiek van RH en temperatuur over de hele periode, met de band erin
Graag als één document per bruikleen, met de grafieken als afbeeldingen erbij.
""")
    truth["s9"] = {o: truth["s5"][o] for o in L07_OBJ}

    # ---- s10 year set (staging-only: gitignored)
    yroot = os.path.join(S, "jaar_2026")
    ys, ye = datetime(2025, 12, 31, 23, 0), datetime(2026, 12, 31, 23, 0)
    for i, lg in enumerate(year_loggers):
        r = random.Random(SEED * 100 + i)
        bt, brh = 19.0 + r.random() * 2.5, 46.5 + r.random() * 6
        exc = [(ys + timedelta(days=r.randrange(360), hours=r.randrange(24)), r.choice([-1, 1]), 2 + r.random() * 30)
               for _ in range(r.randrange(2, 7))]
        for t in grid(ys, ye, lg.interval):
            tc, rh = base_climate(r, t, bt, brh, amp_t=0.5, amp_rh=0.9, phase=i * 0.3)
            for e0, sg, hrs in exc:
                dt = (t - e0).total_seconds() / 3600
                if 0 <= dt < hrs:
                    rh += sg * 6.5 * math.sin(math.pi * dt / hrs)
            if lg.kind == "hobo":
                lg.readings.append((t, round(rh, 2), round(tc, 3)))
            else:
                lg.readings.append((t, round(rh, 1), round(tc, 2)))
        if lg.kind == "hobo":
            lg.events = [(ye - timedelta(minutes=12), "End Of File")]
            write_hobo(lg, os.path.join(yroot, "hobo", "%s.csv" % lg.serial))
        else:
            write_tinytag(lg, os.path.join(yroot, "tinytag", "%s.csv" % lg.serial), lg.location)
    yobj = {}
    rows = []
    locs = [lg.location for lg in year_loggers]
    kinds = ["Schotel, Delfts blauw", "Portretminiatuur op ivoor", "Zilveren tabaksdoos", "Gebedenboek, perkament",
             "Lakdoos met parelmoer", "Tekening, rood krijt", "Kazuifel, zijde", "Waaier, beschilderd perkament",
             "Bronzen vijzel", "Atlasblad, handgekleurd", "Glazen roemer", "Merklap, 1784", "Houten beeldje, eik",
             "Brief met zegel", "Pastel op papier", "Affiche, steendruk, 1898"]
    for k in range(60):
        o = "%s.%d" % (rngy.choice(["2019.044", "2021.112", "L2026.11", "L2026.14", "1987.310", "2004.017"]), k + 1)
        title = rngy.choice(kinds)
        nmv = rngy.randrange(1, 5)
        days = sorted(rngy.sample(range(5, 355), nmv))
        loc0 = rngy.choice(locs)
        rows.append((o, title, loc0, "2026-01-02", "09:%02d" % rngy.randrange(0, 60, 5), "jaaropname", "F. Hartog"))
        for d in days:
            dd = (datetime(2026, 1, 1) + timedelta(days=d)).strftime("%Y-%m-%d")
            if rngy.random() < 0.25:
                rows.append((o, title, "Transport (intern)", dd, "08:%02d" % rngy.randrange(0, 60, 5), "verplaatsing", "R. Bakker"))
            rows.append((o, title, rngy.choice(locs), dd, "%02d:%02d" % (rngy.randrange(10, 16), rngy.randrange(0, 60, 5)), "verplaatsing", "R. Bakker"))
        yobj[o] = True
    # objects whose case is one of the two swapped loggers' locations (makes the correction matter)
    swap_a, swap_b = year_loggers[3], year_loggers[4]
    rows.append(("2019.044.99", "Lakkabinetje, Japan, ca. 1680", swap_a.location, "2026-01-02", "09:30", "jaaropname", "F. Hartog"))
    rows.sort(key=lambda r: (r[3], r[4], r[0]))
    axiell(rows, os.path.join(S, "bewegingen", "2026_alle_objecten.csv"))
    write(os.path.join(S, "bruiklenen", "jaar_2026.yaml"), """\
# Huisnorm vaste collectie 2026 (jaaroverzicht)
loan: HUIS-2026
period: {start: 2026-01-02, end: 2026-12-31}
objects: all
rh: {min: 45, max: 55, max_change_24h: 5}
temperature: {min: 18, max: 22}
""")
    # correction: the two loggers were swapped at the battery round of 1 June
    corr = [r for r in reg_rows]
    corr_rows = ["serial;model;locatie;vanaf;tot;opmerking"]
    for r in corr:
        if r[0] in (swap_a.serial, swap_b.serial):
            corr_rows.append(";".join((r[0], r[1], r[2], r[3], "2026-06-01", r[5])))
            other = swap_b.location if r[0] == swap_a.serial else swap_a.location
            corr_rows.append(";".join((r[0], r[1], other, "2026-06-01", "", "omgewisseld bij batterijronde 1 juni (correctie dec. 2026)")))
        else:
            corr_rows.append(";".join(r))
    write(os.path.join(S, "loggers_correctie_2026-12.csv"), "\n".join(corr_rows) + "\n")
    reg_c = []
    for ln in corr_rows[1:]:
        p = ln.split(";")
        reg_c.append((p[0], p[2], local_to_utc(p[3] + " 00:00"), local_to_utc(p[4] + " 00:00") if p[4] else None))
    for lg in year_loggers:
        lg.unit = "C"
    YL = {lg.serial: lg for lg in year_loggers}
    mvy = mv_dict([(r[0], r[2], r[3], r[4]) for r in rows])
    endy = local_to_utc("2027-01-01 00:00")
    endy = min(endy, ye)
    bandy = band07
    truth["s10"] = {"objects": len(mvy), "loggers": len(YL)}
    picks = ["2019.044.99"] + sorted(o for o in mvy if o != "2019.044.99")[:2]
    for o in picks:
        ps, unk = pieces(o, mvy, YL, register, {}, endy)
        before = measures(ps, unk, bandy)
        ps, unk = pieces(o, mvy, YL, reg_c, {}, endy)
        after = measures(ps, unk, bandy)
        truth["s10"][o] = {"before_fix": before, "after_fix": after}
    json.dump(truth, open(wjoin(os.path.join(T, "truth.json")), "w"), indent=1, sort_keys=True, default=str)
    # checks.json: same answers, dots in keys -> "_" (spec keys are dotted JSON paths), lists dropped
    def san(v):
        if isinstance(v, dict):
            d = {k.replace(".", "_"): san(x) for k, x in v.items() if not isinstance(x, list)}
            for k, x in list(d.items()):
                if k.endswith("_min") and isinstance(x, (int, float)):
                    d[k[:-4] + "_h"] = round(x / 60.0, 2)
            return d
        return v
    json.dump(san(truth), open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    write(os.path.join(ROOT, ".gitignore"), "samples/klimaat/jaar_2026/\n")


if __name__ == "__main__":
    main()
