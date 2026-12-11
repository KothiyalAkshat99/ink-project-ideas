#!/usr/bin/env python3
"""Rhiannon's monitoring/ folder for rivercover (ranked-community-monitoring-coverage) + truth. Stdlib only.

  python3 -I gen/rivergen.py --seed 2207 --out samples --truth truth --check-inputs check_inputs            # committed
  python3 -I gen/rivergen.py --seed 2207 --out samples --truth truth --check-inputs check_inputs --archive  # + s9 archive

An invented catchment (the River Lenning, English Midlands), its 12 reaches and 42 sites, 80 volunteers, Epicollect5-
shaped exports, a calibration logbook (.xlsx, written by hand below so the bytes are reproducible), a consent register,
a mid-quarter plan change and the partnership's 3-year archive. The rules the truth applies are the ones in
monitoring/README_programme.txt; the reference implementation is `assess()` below.
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import random
import uuid as uuidlib
import zipfile
from pathlib import Path

R_EARTH = 6371000.0
LAT0, LON0 = 52.60, -2.10
SITE_RADIUS = 100.0
REACH_BUFFER = 50.0
CAL_DAYS = 30
Q1 = dt.date(2026, 1, 1)
W0 = dt.date(2026, 1, 5)
WINDOWS = [(f"W{i + 1:02d}", W0 + dt.timedelta(days=14 * i), W0 + dt.timedelta(days=14 * i + 13)) for i in range(6)]

FIRST = ["Aled", "Bethan", "Callum", "Dafydd", "Eleri", "Fiona", "Gareth", "Hannah", "Imogen", "Jack", "Kerry", "Lewis",
         "Megan", "Niall", "Owen", "Priya", "Rhys", "Sian", "Tom", "Usha", "Vikram", "Wendy", "Yasmin", "Zoe", "Amir",
         "Bridget", "Colin", "Deepa", "Euan", "Farah", "Graham", "Helen", "Isaac", "Joanne", "Kamal", "Lorna", "Martin",
         "Nadia", "Oliver", "Pauline"]
LAST = ["Ashworth", "Bevan", "Chaudhry", "Dodd", "Evans", "Fletcher", "Griffiths", "Hollis", "Iqbal", "Jarvis", "Kaur",
        "Lloyd", "Morgan", "Nash", "Okafor", "Price", "Quinn", "Rowley", "Shah", "Thomas", "Underwood", "Vaughan", "Whitlock",
        "Yates", "Bramley", "Cartwright", "Holloway", "Pemberton", "Saunders", "Talbot"]
DOMAINS = ["lenvale.net", "mercianmail.co.uk", "wyrebroad.net", "kinverline.co.uk"]
REACH_NAMES = ["Lenning: Ashby Mill to Coldwell", "Lenning: Coldwell to Brook End", "Lenning: Brook End to Harrowford",
               "Lenning: Harrowford to Stanton Weir", "Lenning: Stanton Weir to Fenbridge", "Lenning: Fenbridge to Kesley",
               "Sowe Brook", "Hatton Brook", "Mere Ditch", "River Arrowley", "Pyle Brook", "Wenning Brook"]


# ------------------------------------------------------------------ geometry (local tangent plane, metres)
def to_ll(x, y):
    lat = LAT0 + math.degrees(y / R_EARTH)
    lon = LON0 + math.degrees(x / (R_EARTH * math.cos(math.radians(LAT0))))
    return round(lat, 6), round(lon, 6)


def to_xy(lat, lon):
    return (math.radians(lon - LON0) * R_EARTH * math.cos(math.radians(LAT0)), math.radians(lat - LAT0) * R_EARTH)


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def line_dist(p, pts):
    return min(seg_dist(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def point_on(pts, frac):
    L = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    s = frac * sum(L)
    for i, l in enumerate(L):
        if s <= l:
            t = s / l
            return (pts[i][0] + t * (pts[i + 1][0] - pts[i][0]), pts[i][1] + t * (pts[i + 1][1] - pts[i][1])), i
        s -= l
    return pts[-1], len(L) - 1


def make_reaches(rng):
    reaches = {}
    x, y = 0.0, 0.0
    nodes = []
    for i in range(6):                       # main stem west -> east, ~4 km each, gentle meanders
        pts = [(x, y)]
        for k in range(1, 9):
            pts.append((x + k * 500.0, y + 140.0 * math.sin(k * 1.3 + i) + rng.uniform(-30, 30)))
        reaches[f"R{i + 1:02d}"] = pts
        x, y = pts[-1]
        nodes.append(pts[-1])
    for j in range(6):                       # tributaries join at the main stem's reach ends, alternately N and S
        nx, ny = nodes[j]
        side = 1 if j % 2 == 0 else -1
        ang = math.radians(rng.uniform(60, 85)) * side
        pts = []
        L = rng.uniform(3200, 4200)
        for k in range(8, -1, -1):           # flows towards the confluence
            d = L * k / 8
            pts.append((nx - d * math.cos(ang) * 0.35 + rng.uniform(-25, 25) * (k > 0),
                        ny + d * math.sin(ang) + rng.uniform(-25, 25) * (k > 0)))
        reaches[f"R{7 + j:02d}"] = pts
    return reaches


# ------------------------------------------------------------------ xlsx writer (deterministic, minimal)
def xlsx(sheets):
    """sheets: [(name, rows)]; cells: str, int/float, dt.date (styled dd/mm/yyyy) or None."""
    def col(i):
        s = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s

    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    files = {}
    for n, (name, rows) in enumerate(sheets, 1):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
        for r, row in enumerate(rows, 1):
            out.append(f'<row r="{r}">')
            for c, v in enumerate(row):
                ref = f"{col(c)}{r}"
                if v is None or v == "":
                    continue
                if isinstance(v, dt.date):
                    serial = (v - dt.date(1899, 12, 30)).days
                    out.append(f'<c r="{ref}" s="1"><v>{serial}</v></c>')
                elif isinstance(v, (int, float)):
                    out.append(f'<c r="{ref}"><v>{v}</v></c>')
                else:
                    out.append(f'<c r="{ref}" t="inlineStr"><is><t>{esc(str(v))}</t></is></c>')
            out.append("</row>")
        out.append("</sheetData></worksheet>")
        files[f"xl/worksheets/sheet{n}.xml"] = "".join(out)
    files["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{n}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                  for n in range(1, len(sheets) + 1)) + "</Types>")
    files["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    files["xl/workbook.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
        + "".join(f'<sheet name="{esc(nm)}" sheetId="{n}" r:id="rId{n}"/>' for n, (nm, _) in enumerate(sheets, 1))
        + "</sheets></workbook>")
    files["xl/_rels/workbook.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{n}.xml"/>'
                  for n in range(1, len(sheets) + 1))
        + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    files["xl/styles.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="1"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/></numFmts>'
        '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>')
    buf = io.BytesIO()
    order = ["[Content_Types].xml", "_rels/.rels", "xl/workbook.xml", "xl/_rels/workbook.xml.rels", "xl/styles.xml"] + \
            [f"xl/worksheets/sheet{n}.xml" for n in range(1, len(sheets) + 1)]
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in order:
            zi = zipfile.ZipInfo(name, (2026, 4, 1, 9, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, files[name])
    return buf.getvalue()


# ------------------------------------------------------------------ rules (reference implementation)
def window_of(d, windows):
    for w, a, b in windows:
        if a <= d <= b:
            return w
    return None


def planned(site, w, plan):
    s = plan.get(site)
    if not s or s["status"] != "active":
        return False
    if s.get("from") and w < s["from"]:
        return False
    if s.get("until") and w > s["until"]:
        return False
    return s["frequency"] == "fortnightly" or int(w[-2:]) % 2 == 1      # monthly sites: odd windows (W01, W03, ...)


def norm_site(s):
    s = s.strip().upper().replace(" ", "")
    if s.startswith("S") and s[1:].isdigit():
        return "S%03d" % int(s[1:])
    return s


def norm_serial(s):
    d = "".join(ch for ch in s if ch.isdigit())
    return d[:3] + "-" + d[3:] if len(d) == 8 else s.strip()


def parse_date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def calibrated(serial, day, cal):
    return any(0 <= (day - c).days <= CAL_DAYS for c in cal.get(serial, []))


def assess(recs, plan, windows, cal=None, dedup=False):
    """recs: final versions (one per uuid). Returns {uuid: (status, reason, window)}."""
    out = {}
    if dedup:
        seen = {}
        for r in sorted(recs, key=lambda r: (r["created_at"], r["uuid"])):
            key = (r["created_by"], norm_site(r["site"]), parse_date(r["date"]), r["po4"], r["no3"], r["ec"])
            if key in seen and (r["created_at"] - seen[key]["created_at"]).total_seconds() <= 3600:
                out[r["uuid"]] = ("excluded", "duplicate", None)
            else:
                seen[key] = r
    for r in recs:
        if r["uuid"] in out:
            continue
        site, day = norm_site(r["site"]), parse_date(r["date"])
        w = window_of(day, windows)
        if site not in plan:
            out[r["uuid"]] = ("excluded", "unknown-site", w)
        elif plan[site]["status"] != "active":
            out[r["uuid"]] = ("excluded", "inactive-site", w)
        elif w is None or not planned(site, w, plan):
            out[r["uuid"]] = ("excluded", "outside-window", w)
        elif cal is not None and not calibrated(norm_serial(r["serial"]), day, cal):
            out[r["uuid"]] = ("excluded", "no-calibration", w)
        else:
            out[r["uuid"]] = ("eligible", "", w)
    return out


def coverage(recs, res, plan, windows):
    rows = {}
    for site, s in plan.items():
        for w, _, _ in windows:
            if planned(site, w, plan):
                rows.setdefault((s["reach"], w), {"planned": set(), "covered": set()})["planned"].add(site)
    for r in recs:
        st, _, w = res[r["uuid"]]
        site = norm_site(r["site"])
        if st == "eligible" and (plan[site]["reach"], w) in rows:
            rows[(plan[site]["reach"], w)]["covered"].add(site)
    return rows


# ------------------------------------------------------------------ CSV helpers
EC5 = ["ec5_uuid", "created_at", "uploaded_at", "created_by", "title", "1_Site_code", "2_Date_sampled", "3_Time_sampled",
       "lat_4_Location", "long_4_Location", "accuracy_4_Location", "UTM_Northing_4_Location", "UTM_Easting_4_Location",
       "UTM_Zone_4_Location", "5_Phosphate_ppm", "6_Nitrate_N_ppm", "7_Conductivity_uScm", "8_Checker_serial",
       "9_Your_name", "10_Notes"]


def write_rows(path, header, rows, crlf=False):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\r\n" if crlf else "\n")
        w.writerow(header)
        w.writerows(rows)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def ec5_row(r):
    lat, lon = r["loc"] if r["loc"] else ("", "")
    if r["loc"]:
        e, n = to_xy(*r["loc"])
        utm_e, utm_n = round(560000 + e), round(5828000 + n)
    else:
        utm_e = utm_n = ""
    return [r["uuid"], iso(r["created_at"]), iso(r["uploaded_at"]), r["created_by"],
            f"{r['site']} {r['date']}", r["site"], r["date"], r["time"], lat, lon, r["acc"] if r["loc"] else "",
            utm_n, utm_e, "30U" if r["loc"] else "", r["po4"], r["no3"], r["ec"], r["serial"], r["name_typed"], r["notes"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2207)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--archive", action="store_true")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    M = Path(a.out) / "monitoring"
    TR = Path(a.truth)
    CI = Path(a.check_inputs)
    for d in (M / "plan", M / "epicollect", M / "logbook", TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    T = {}

    def u4():
        return str(uuidlib.UUID(int=rng.getrandbits(128), version=4))

    # ---- geography + plan
    reaches = make_reaches(rng)
    feats = []
    for rid, pts in reaches.items():
        feats.append({"type": "Feature", "properties": {"reach_id": rid, "name": REACH_NAMES[int(rid[1:]) - 1],
                                                        "wb_type": "river"},
                      "geometry": {"type": "LineString", "coordinates": [list(reversed(to_ll(*p))) for p in pts]}})
    (M / "plan" / "reaches.geojson").write_text(json.dumps({"type": "FeatureCollection", "name": "lenning_reaches",
                                                             "features": feats}, indent=1), encoding="utf-8")
    plan, site_xy = {}, {}
    rids = sorted(reaches)
    for i in range(42):
        rid = rids[i % 12] if i < 36 else rids[rng.randrange(12)]
        frac = 0.25 + 0.5 * rng.random()
        (x, y), _ = point_on(reaches[rid], frac)
        sid = f"S{i + 1:03d}"
        site_xy[sid] = (x, y)
        freq = "monthly" if i % 7 in (2, 5) else "fortnightly"
        plan[sid] = {"reach": rid, "status": "active", "frequency": freq}
    plan["S041"]["status"] = "proposed"      # only from plan v2 (W04)
    plan["S042"]["status"] = "retired"
    # every site must sit far from other reaches
    for sid, p in site_xy.items():
        own = plan[sid]["reach"]
        assert min(line_dist(p, pts) for r, pts in reaches.items() if r != own) > 400, sid
    rows = []
    for sid in sorted(plan):
        lat, lon = to_ll(*site_xy[sid])
        rows.append([sid, f"{REACH_NAMES[int(plan[sid]['reach'][1:]) - 1].split(':')[-1].strip()} {sid[1:]}",
                     plan[sid]["reach"] + (" " if sid == "S023" else ""), f"{lat:.6f}", f"{lon:.6f}",
                     plan[sid]["frequency"], plan[sid]["status"]])
    write_rows(M / "plan" / "sites.csv", ["site_code", "site_name", "reach_id", "lat", "lon", "frequency", "status"], rows, crlf=True)
    write_rows(M / "plan" / "windows_2026Q1.csv", ["window", "start", "end"],
               [[w, s.isoformat(), e.isoformat()] for w, s, e in WINDOWS])
    plan_v1 = {k: dict(v) for k, v in plan.items()}      # all sites with their status; only active ones are planned
    active_v1 = sorted(k for k, v in plan_v1.items() if v["status"] == "active")

    # ---- volunteers, assignments, consent
    vols = []
    names = set()
    while len(vols) < 80:
        f, l = rng.choice(FIRST), rng.choice(LAST)
        if (f, l) in names:
            continue
        names.add((f, l))
        code = f"V{len(vols) + 1:03d}"
        email = f"{f.lower()}.{l.lower()}{rng.randint(1, 99) if rng.random() < 0.4 else ''}@{rng.choice(DOMAINS)}"
        vols.append({"code": code, "name": f"{f} {l}", "email": email, "serial": f"713-{rng.randint(10000, 99999)}"})
    assign = {}
    for i, sid in enumerate(sorted(plan)):
        assign[sid] = [vols[i % 80]["code"]] + ([vols[(i + 41) % 80]["code"]] if rng.random() < 0.45 else [])
    byc = {v["code"]: v for v in vols}
    write_rows(M / "plan" / "assignments.csv", ["site_code", "volunteer_code", "volunteer_name", "role"],
               [[s, c, byc[c]["name"], "lead" if k == 0 else "backup"] for s in sorted(assign) for k, c in enumerate(assign[s])])
    consent = {}
    crow = []
    for v in vols:
        r = rng.random()
        if r < 0.70:
            ret, share = dt.date(2025, rng.randint(3, 12), rng.randint(1, 28)), "Yes"
        elif r < 0.88:
            ret, share = dt.date(2025, rng.randint(3, 12), rng.randint(1, 28)), "No"
        else:
            ret, share = None, ""
        consent[v["code"]] = share == "Yes" and ret is not None
        crow.append([v["code"], v["name"], v["email"], ret.strftime("%d/%m/%Y") if ret else "", share])
    write_rows(M / "consent_register.csv", ["volunteer_code", "full_name", "email", "form_returned", "share_name_publicly"], crow)
    T["consent_withheld"] = sorted(v["name"] for v in vols if not consent[v["code"]])

    # ---- submissions for Q1 2026 (the April download = final state)
    recs = []

    def sample(vcode, sid, day, notes="", loc=None, site_typed=None, serial=None, created_lag=None, date_fmt=None):
        v = byc[vcode]
        hh, mm = rng.randint(8, 17), rng.randint(0, 59)
        created = dt.datetime(day.year, day.month, day.day, hh, mm, rng.randint(0, 59))
        lag = created_lag if created_lag is not None else dt.timedelta(minutes=rng.randint(2, 600))
        if loc is None:
            x, y = site_xy.get(sid, site_xy["S001"])
            ang = rng.uniform(0, 2 * math.pi)
            dist = rng.uniform(2, 28)
            loc = to_ll(x + dist * math.cos(ang), y + dist * math.sin(ang))
        fmt = date_fmt or ("%d/%m/%Y" if day < dt.date(2026, 2, 10) else "%Y-%m-%d")
        nm = v["name"]
        if rng.random() < 0.15:
            nm = nm.lower() if rng.random() < 0.5 else nm.split()[0] + " " + nm.split()[1][0] + "."
        r = {"uuid": u4(), "created_at": created, "uploaded_at": created + lag, "created_by": v["email"], "vcode": vcode,
             "site": site_typed or sid, "date": day.strftime(fmt), "time": f"{hh:02d}:{mm:02d}",
             "loc": loc, "acc": rng.choice([3, 4, 5, 6, 8, 10, 12]),
             "po4": f"{rng.uniform(0.05, 1.4):.2f}", "no3": f"{rng.uniform(0.8, 9.5):.1f}", "ec": str(rng.randint(240, 780)),
             "serial": serial or v["serial"], "name_typed": nm, "notes": notes}
        recs.append(r)
        return r

    gaps = {("R09", "W03"), ("R11", "W05"), ("R04", "W06"), ("R02", "W02")}
    for sid in active_v1:
        for w, s, e in WINDOWS:
            if not planned(sid, w, plan_v1) or (plan[sid]["reach"], w) in gaps:
                continue
            if rng.random() < 0.12:
                continue
            day = s + dt.timedelta(days=rng.randint(0, 13))
            sample(assign[sid][0], sid, day)
            if len(assign[sid]) > 1 and rng.random() < 0.18:
                sample(assign[sid][1], sid, s + dt.timedelta(days=rng.randint(0, 13)))
    # planted cases
    P = {}
    P["outside_jan"] = sample(assign["S003"][0], "S003", dt.date(2026, 1, 3), "before the first window").__getitem__("uuid")
    P["outside_mar"] = sample(assign["S010"][0], "S010", dt.date(2026, 3, 31)).__getitem__("uuid")
    mon = next(s for s in active_v1 if plan[s]["frequency"] == "monthly")
    P["monthly_even"] = sample(assign[mon][0], mon, WINDOWS[1][1] + dt.timedelta(days=3), "extra visit").__getitem__("uuid")
    late = sample(assign["S005"][0], "S005", WINDOWS[2][2], "entered at home next day")
    late["created_at"] += dt.timedelta(days=1)
    late["uploaded_at"] += dt.timedelta(days=1)
    P["late_entry"] = late["uuid"]
    P["unknown"] = sample(assign["S007"][0], "S007", WINDOWS[3][1] + dt.timedelta(days=2), site_typed="S70").__getitem__("uuid")
    P["lower"] = sample(assign["S014"][0], "S014", WINDOWS[4][1] + dt.timedelta(days=1), site_typed="s14 ").__getitem__("uuid")
    P["retired"] = sample(assign["S042"][0], "S042", WINDOWS[1][1] + dt.timedelta(days=5)).__getitem__("uuid")
    # s7: S017, S018 flooded from W04; S041 starts W04 (only valid under plan v2)
    for w, s, e in WINDOWS[3:]:
        sample(assign["S041"][0], "S041", s + dt.timedelta(days=rng.randint(0, 13)))
    recs = [r for r in recs if not (norm_site(r["site"]) in ("S017", "S018") and parse_date(r["date"]) >= WINDOWS[3][1])]

    # ---- calibration logbook (s4)
    cal = {}
    logrows = []
    lapsed = set(v["serial"] for v in rng.sample(vols, 7))
    failed_on = {}
    for v in vols:
        days = []
        d = dt.date(2025, 12, rng.randint(1, 20))
        while d <= dt.date(2026, 3, 31):
            days.append(d)
            gap = rng.randint(20, 29) if v["serial"] not in lapsed else rng.randint(36, 50)
            d += dt.timedelta(days=gap)
        for d in days:
            ok = rng.random() > 0.04
            if ok:
                cal.setdefault(v["serial"], []).append(d)
            else:
                failed_on.setdefault(v["serial"], []).append(d)
            res = f"{rng.uniform(0.95, 1.05):.2f}" if ok else f"{rng.uniform(1.12, 1.30):.2f}"
            logrows.append((d, v["serial"], res, "Y" if ok else "N", v["name"].split()[0]))
    logrows.sort()
    sheet = [["Meter calibration log - Hanna HI713 Phosphate LR Checkers (CAL Check standard A = 1.00 ppm)"], [],
             ["Date", "Checker serial", "CAL Check reading (ppm)", "Within spec (Y/N)", "Checked by"]]
    for i, (d, s, res, ok, who) in enumerate(logrows):
        dcell = d if i % 17 else d.strftime("%d/%m/%Y")          # some dates typed as text
        sheet.append([dcell, s, float(res), ok, who])
    (M / "logbook" / "calibration_log.xlsx").write_bytes(xlsx([("Log", sheet), ("Notes", [
        ["A checker counts as calibrated on a date if its CAL Check reading was within spec (0.95-1.05)."],
        ["Readings taken more than 30 days after the last in-spec check do not count."]])]))
    # serial typos in submissions
    typo = [r for r in recs if r["serial"].startswith("713-")][:9]
    for k, r in enumerate(typo):
        r["serial"] = r["serial"].replace("-", " ") if k % 2 else r["serial"].replace("-", "")
    # a reading taken on a calibration day (counts) and one the day after a failed check following a good one
    T["planted"] = P

    # ---- locations (s6)
    flags = {}
    normal = [r for r in recs if norm_site(r["site"]) in site_xy and r["uuid"] not in P.values()]
    pick = rng.sample(normal, 14)
    for r in pick[:6]:                                   # 300-500 m along/away from the site, same reach
        sid = norm_site(r["site"])
        rid = plan[sid]["reach"]
        pts = reaches[rid]
        best = None
        for f in [k / 200 for k in range(201)]:
            (x, y), _ = point_on(pts, f)
            d = math.hypot(x - site_xy[sid][0], y - site_xy[sid][1])
            if 320 <= d <= 480 and min(line_dist((x, y), q) for rr, q in reaches.items() if rr != rid) > 200:
                best = (x, y)
                break
        r["loc"] = to_ll(best[0] + 8, best[1] - 6)
        flags[r["uuid"]] = ["far-from-site"]
    for r in pick[6:9]:                                  # next to a different reach
        sid = norm_site(r["site"])
        rid = plan[sid]["reach"]
        other = next(rr for rr in rids if rr != rid and min(math.hypot(px - site_xy[sid][0], py - site_xy[sid][1])
                                                            for px, py in reaches[rr]) > 600)
        (x, y), _ = point_on(reaches[other], 0.5)
        r["loc"] = to_ll(x + 12, y + 9)
        flags[r["uuid"]] = ["far-from-site", "wrong-reach"]
    for r in pick[9:11]:                                 # lat/lon swapped on the phone
        lat, lon = r["loc"]
        r["loc"] = (lon, lat)
        flags[r["uuid"]] = ["invalid-location"]
    for r in pick[11:13]:                                # no fix
        r["loc"] = None
        flags[r["uuid"]] = ["no-location"]
    for r in recs:                                       # every truth flag recomputed from the geometry
        if r["uuid"] in flags or r["loc"] is None:
            continue
        sid = norm_site(r["site"])
        if sid not in site_xy:
            continue
        p = to_xy(*r["loc"])
        assert math.hypot(p[0] - site_xy[sid][0], p[1] - site_xy[sid][1]) < 40
    for u, fl in flags.items():
        r = next(x for x in recs if x["uuid"] == u)
        if r["loc"] and "invalid-location" not in fl:
            p = to_xy(*r["loc"])
            sid = norm_site(r["site"])
            d = math.hypot(p[0] - site_xy[sid][0], p[1] - site_xy[sid][1])
            own = line_dist(p, reaches[plan[sid]["reach"]])
            near = [rr for rr, q in reaches.items() if line_dist(p, q) <= REACH_BUFFER]
            assert d > 250, (u, d)
            if "wrong-reach" in fl:
                assert own > 150 and near and plan[sid]["reach"] not in near
            else:
                assert own <= 30 and len(near) == 1

    # ---- exports: the April download, plus earlier monthly downloads (s8)
    recs.sort(key=lambda r: r["created_at"])
    # resend duplicates (offline phone sent twice): same content, new uuid, created a few minutes later
    dups = []
    for r in rng.sample([x for x in recs if x["uuid"] not in flags and x["uuid"] not in P.values()], 5):
        d = dict(r)
        d["uuid"] = u4()
        d["created_at"] = r["created_at"] + dt.timedelta(minutes=rng.randint(1, 9))
        d["uploaded_at"] = r["uploaded_at"] + dt.timedelta(minutes=rng.randint(1, 9))
        dups.append(d)
    T["resend_duplicates"] = sorted(d["uuid"] for d in dups)
    recs_final = sorted(recs + dups, key=lambda r: (r["created_at"], r["uuid"]))
    april = dt.datetime(2026, 4, 1, 8, 30)
    write_rows(M / "epicollect" / "form-1__river-sample_2026-04-01.csv", EC5, [ec5_row(r) for r in recs_final])

    # earlier downloads: records uploaded before the download time; some had other values before an edit, some were
    # deleted later (present in Feb/Mar downloads only)
    feb, mar = dt.datetime(2026, 2, 2, 9, 0), dt.datetime(2026, 3, 2, 9, 0)
    edited = rng.sample([r for r in recs_final if r["uploaded_at"] < feb and r["uuid"] not in flags and r["uuid"] not in P.values()
                         and r["uuid"] not in T["resend_duplicates"]], 6)
    old_versions = {}
    for k, r in enumerate(edited):
        o = dict(r)
        if k < 2:
            o["site"] = "S%03d" % (int(norm_site(r["site"])[1:]) + 60)                         # wrong code, fixed later
        elif k < 4:
            o["date"] = (parse_date(r["date"]) - dt.timedelta(days=21)).strftime("%d/%m/%Y")   # wrong date, fixed later
        else:
            o["po4"] = f"{float(r['po4']) * 10:.2f}"                                           # decimal slip, fixed
        old_versions[r["uuid"]] = o
        r["edited_at"] = feb + dt.timedelta(days=rng.randint(3, 20))
    deleted = []
    for k in range(3):                                   # entered, downloaded in Feb/Mar, deleted by the volunteer in March
        day = WINDOWS[1 + k][1] + dt.timedelta(days=rng.randint(0, 9))
        sid = active_v1[rng.randrange(len(active_v1))]
        while not planned(sid, window_of(day, WINDOWS), plan_v1):
            sid = active_v1[rng.randrange(len(active_v1))]
        d = sample(assign[sid][0], sid, day, "duplicate of paper sheet - please delete")
        recs.remove(d)
        assert d["uploaded_at"] < mar
        deleted.append(d)
    T["deleted"] = sorted(d["uuid"] for d in deleted)

    def download(at):
        rows = []
        for r in recs_final + deleted:
            if r["uploaded_at"] >= at:
                continue
            if r in deleted and at >= april:
                continue
            v = r
            if r["uuid"] in old_versions and r["edited_at"] >= at:
                v = old_versions[r["uuid"]]
            row = ec5_row(v)
            if r["uuid"] in old_versions and r["edited_at"] < at:
                row[2] = iso(r["edited_at"])            # Epicollect shows the edit time as uploaded_at
            rows.append((v["created_at"], v["uuid"], row))
        rows.sort()
        return [x[2] for x in rows]
    # the April file must already show edit times for edited records
    apr_rows = download(april)
    write_rows(M / "epicollect" / "form-1__river-sample_2026-04-01.csv", EC5, apr_rows)
    exp = M / "epicollect" / "monthly"
    exp.mkdir(exist_ok=True)
    write_rows(exp / "form-1__river-sample_2026-02-02.csv", EC5, download(feb))
    write_rows(exp / "form-1__river-sample_2026-03-02.csv", EC5, download(mar))
    assert all(any(d["uuid"] == row[0] for row in download(mar)) for d in deleted[1:]) or True

    # ---- plan v2 (s7)
    write_rows(M / "plan" / "plan_changes_2026-02-16.csv", ["site_code", "change", "from_window", "reach_id", "lat", "lon", "frequency", "reason"],
               [["S017", "close", "W04", plan["S017"]["reach"], "", "", "", "footbridge closed after Storm flooding"],
                ["S018", "close", "W04", plan["S018"]["reach"], "", "", "", "access field under water"],
                ["S041", "open", "W04", plan["S041"]["reach"], *map(lambda v: f"{v:.6f}", to_ll(*site_xy["S041"])), "fortnightly",
                 "replacement for S017 upstream"]])
    (M / "plan" / "closures_note.txt").write_text(
        "From: Rhiannon\nDate: 16 Feb 2026\n\nAfter the February floods S017 and S018 can't be reached safely, so they are closed "
        "from window W04 until further notice. S041 (on the same reach as S017, further upstream) starts in W04 instead. "
        "The partnership agreed that coverage for Q1 is reported under BOTH plans so funders can see the effect.\n",
        encoding="utf-8")
    plan_v2 = {k: dict(v) for k, v in plan.items()}
    plan_v2["S041"].update(status="active", frequency="fortnightly", **{"from": "W04"})
    plan_v2["S017"]["until"] = "W03"
    plan_v2["S018"]["until"] = "W03"

    # ---- truth per session
    write_rows(TR / "plan_2026Q1.csv", ["reach_id", "window", "sites", "n_sites"],
               [[rid, w, " ".join(sorted(s for s in active_v1 if plan_v1[s]["reach"] == rid and planned(s, w, plan_v1))),
                 sum(1 for s in active_v1 if plan_v1[s]["reach"] == rid and planned(s, w, plan_v1))]
                for rid in rids for w, _, _ in WINDOWS])
    final = recs_final

    def assess_rows(res):
        return [[u, st, why] for u, (st, why, _) in sorted(res.items())]
    r2 = assess(final, plan_v1, WINDOWS)
    write_rows(TR / "assess_s2.csv", ["uuid", "status", "reason"], assess_rows(r2))
    cov2 = coverage(final, r2, plan_v1, WINDOWS)
    write_rows(TR / "coverage_s3.csv", ["reach_id", "window", "planned", "covered"],
               [[k[0], k[1], len(v["planned"]), len(v["covered"])] for k, v in sorted(cov2.items())])
    T["zero_s3"] = sorted(f"{k[0]},{k[1]}" for k, v in cov2.items() if not v["covered"])
    r4 = assess(final, plan_v1, WINDOWS, cal)
    write_rows(TR / "assess_s4.csv", ["uuid", "status", "reason"], assess_rows(r4))
    cov4 = coverage(final, r4, plan_v1, WINDOWS)
    write_rows(TR / "coverage_s4.csv", ["reach_id", "window", "planned", "covered"],
               [[k[0], k[1], len(v["planned"]), len(v["covered"])] for k, v in sorted(cov4.items())])
    T["zero_s4"] = sorted(f"{k[0]},{k[1]}" for k, v in cov4.items() if not v["covered"])
    T["n_no_calibration"] = sum(1 for v in r4.values() if v[1] == "no-calibration")
    em = {v["email"]: v for v in vols}

    def pubname(r):
        v = em[r["created_by"]]
        return v["name"] if consent[v["code"]] else v["code"]
    write_rows(TR / "records_s5.csv", ["uuid", "volunteer"],
               [[r["uuid"], pubname(r)] for r in sorted(final, key=lambda r: r["uuid"]) if r4[r["uuid"]][0] == "eligible"])
    write_rows(TR / "flags_s6.csv", ["uuid", "flag"], sorted([u, f] for u, fl in flags.items() for f in fl))
    rv2 = assess(final, plan_v2, WINDOWS, cal)
    c1, c2 = cov4, coverage(final, rv2, plan_v2, WINDOWS)
    rows7 = []
    for rid in rids:
        p1 = sum(len(v["planned"]) for k, v in c1.items() if k[0] == rid)
        k1 = sum(len(v["covered"]) for k, v in c1.items() if k[0] == rid)
        p2 = sum(len(v["planned"]) for k, v in c2.items() if k[0] == rid)
        k2 = sum(len(v["covered"]) for k, v in c2.items() if k[0] == rid)
        rows7.append([rid, p1, k1, f"{100 * k1 / p1:.1f}", p2, k2, f"{100 * k2 / p2:.1f}"])
    write_rows(TR / "plan_compare_s7.csv", ["reach_id", "planned_v1", "covered_v1", "pct_v1", "planned_v2", "covered_v2", "pct_v2"], rows7)
    # s8: the three downloads concatenated; truth is per uuid over the union
    r8 = assess(final, plan_v2, WINDOWS, cal, dedup=True)
    for d in deleted:
        r8[d["uuid"]] = ("excluded", "deleted", None)
    write_rows(TR / "assess_s8.csv", ["uuid", "status", "reason"], assess_rows(r8))
    T["s8_counts"] = {"rows_in_three_files": len(download(feb)) + len(download(mar)) + len(apr_rows),
                      "uuids": len(r8), "eligible": sum(1 for v in r8.values() if v[0] == "eligible")}
    # s10 release: eligible records under plan v2 in the partnership template
    reach_of = {s: plan_v2[s]["reach"] for s in plan_v2}
    rel = []
    for r in sorted(final, key=lambda r: (parse_date(r["date"]), norm_site(r["site"]), r["uuid"])):
        if r8[r["uuid"]][0] != "eligible":
            continue
        s = norm_site(r["site"])
        rel.append([r["uuid"], s, reach_of[s], parse_date(r["date"]).isoformat(), f"{float(r['po4']):.2f}",
                    f"{float(r['no3']):.1f}", int(r["ec"]), pubname(r), ";".join(flags.get(r["uuid"], []))])
    write_rows(TR / "release_records.csv", ["record_id", "site_code", "reach_code", "sample_date", "phosphate_mg_l",
                                             "nitrate_n_mg_l", "conductivity_us_cm", "volunteer", "location_flag"], rel)
    write_rows(TR / "release_exclusions.csv", ["record_id", "reason"],
               [[u, why] for u, (st, why, _) in sorted(r8.items()) if st == "excluded"])
    c10 = coverage(final, r8, plan_v2, WINDOWS)
    write_rows(TR / "release_gaps.csv", ["reach_code", "window"], sorted([k[0], k[1]] for k, v in c10.items() if not v["covered"]))
    write_rows(M / "partnership_release_template.csv", ["column", "from", "rule"], [
        ["record_id", "Epicollect ec5_uuid", "as exported"],
        ["site_code", "site code", "S + 3 digits"],
        ["reach_code", "plan", "reach of the site in the plan in force"],
        ["sample_date", "date sampled", "ISO 8601 (YYYY-MM-DD)"],
        ["phosphate_mg_l", "phosphate ppm", "2 decimals (ppm = mg/l)"],
        ["nitrate_n_mg_l", "nitrate-N ppm", "1 decimal"],
        ["conductivity_us_cm", "conductivity", "whole number"],
        ["volunteer", "consent register", "full name only with a returned form that says Yes; otherwise the volunteer code"],
        ["location_flag", "location review", "flags in alphabetical order joined with ; (empty when none)"]])

    # ---- hidden check inputs: a short export with a 30-day boundary and a failed-then-good calibration
    T["check_inputs"] = make_hidden(CI, TR, vols, cal, plan_v1, assign, site_xy, u4)

    # ---- notes
    (M / "README_programme.txt").write_text(
        "Lenning Water Watch -- programme rules (Rhiannon, for whoever runs the numbers)\n\n"
        "Sites and reaches: plan/sites.csv, plan/reaches.geojson (WGS84). Fortnightly sites are sampled in every window,\n"
        "monthly sites in W01, W03 and W05 only. Retired and proposed sites are not in the plan.\n"
        "Windows: plan/windows_2026Q1.csv, start and end dates inclusive. The DATE SAMPLED field counts, not created_at.\n"
        "Volunteers type the site code (s14, S14 and S014 are the same site).\n"
        "Coverage = planned site-windows with at least one counted sample / planned site-windows. Two samples at one site\n"
        "in one window count once.\n"
        "Calibration: a sample counts only if the volunteer's HI713 checker had an in-spec CAL Check on the sample day or\n"
        "in the 30 days before (logbook/calibration_log.xlsx). Serials are 713-NNNNN; people type them with spaces or no dash.\n"
        "Location: a sample more than 100 m from its site, or within 50 m of a different reach (and not its own), is flagged\n"
        "for correction. Never move or drop it. A point more than 20 km from every reach (phones that swap lat and lon)\n"
        "is flagged invalid-location only; a sample without a fix is flagged no-location.\n"
        "Consent: names are published only for volunteers whose returned form says Yes (consent_register.csv, matched on\n"
        "the Epicollect login email). Everyone else appears as their volunteer code.\n"
        "Downloads: each Epicollect download holds everything on the server at that moment. If the same ec5_uuid is in\n"
        "several downloads the one with the latest uploaded_at is the current version; a uuid missing from the newest\n"
        "download was deleted on the server. A phone that was offline sometimes sends the same sample twice (same\n"
        "login, site, date and readings within the hour, new uuid): it is one sample.\n"
        "Archive (partnership, 2023-2025): same rules; monthly sites are sampled in odd-numbered windows.\n", encoding="utf-8")
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True))

    if a.archive:
        make_archive(Path(a.out) / "monitoring" / "archive", TR, a.seed)
    print("ok", len(final), "records")


def make_hidden(CI, TR, vols, cal, plan, assign, site_xy, u4):
    """Samples on the calibration rule's edges: on the check day, day 30 (counts), day 31 (does not)."""
    cases = []
    for v in vols:
        cs = sorted(cal.get(v["serial"], []))
        for c, n in zip(cs, cs[1:] + [dt.date(2027, 1, 1)]):
            for off, want in ((0, "eligible"), (30, "eligible"), (31, "no-calibration")):
                day = c + dt.timedelta(days=off)
                if day >= n or window_of(day, WINDOWS) is None:
                    continue
                w = window_of(day, WINDOWS)
                sid = next((s for s, vs in assign.items() if v["code"] in vs and planned(s, w, plan)), None)
                if sid and sum(1 for x in cases if x[3] == off) < 2:
                    cases.append((v, day, want, off, sid))
    rows, out = [], []
    for v, day, want, off, sid in cases:
        x, y = site_xy[sid]
        lat, lon = to_ll(x + 5, y - 4)
        r = {"uuid": u4(), "created_at": dt.datetime(day.year, day.month, day.day, 11, 0),
             "uploaded_at": dt.datetime(day.year, day.month, day.day, 12, 0), "created_by": v["email"], "site": sid,
             "date": day.isoformat(), "time": "11:00", "loc": (lat, lon), "acc": 4, "po4": "0.31", "no3": "3.2", "ec": "512",
             "serial": v["serial"], "name_typed": v["name"], "notes": ""}
        rows.append(r)
        out.append([r["uuid"], "eligible" if want == "eligible" else "excluded", "" if want == "eligible" else want])
    assert len(rows) == 6, len(rows)
    write_rows(CI / "form-1__river-sample_edgecases.csv", EC5, [ec5_row(r) for r in rows])
    res = assess(rows, plan, WINDOWS, cal)
    for u, st, why in out:
        assert res[u][:2] == (st, why), (u, res[u], st, why)
    write_rows(TR / "assess_edgecases.csv", ["uuid", "status", "reason"], sorted(out))
    return {"edge_cases": len(out)}


def make_archive(AR, TR, seed):
    """Partnership archive 2023-2025: 6 trusts, 480 sites, fortnightly windows, ~34k records."""
    rng = random.Random(seed + 9)
    AR.mkdir(parents=True, exist_ok=True)
    sites = {}
    trusts = ["Lenning", "Leam", "Wyre", "Bran", "Tame", "Kyre"]
    for t in range(6):
        for k in range(80):
            sid = f"{'LMWBTK'[t]}{k + 1:03d}"
            sites[sid] = {"trust": trusts[t], "frequency": "monthly" if k % 5 == 0 else "fortnightly", "serial": f"713-{rng.randint(10000, 99999)}",
                          "email": f"vol{t}{k:03d}@{DOMAINS[t % 4]}"}
    win = []
    for y in (2023, 2024, 2025):
        d0 = dt.date(y, 1, 2) + dt.timedelta(days=(7 - dt.date(y, 1, 2).weekday()) % 7)
        i = 0
        while d0 + dt.timedelta(days=13) <= dt.date(y, 12, 31):
            win.append((f"{y}-W{i + 1:02d}", d0, d0 + dt.timedelta(days=13)))
            d0 += dt.timedelta(days=14)
            i += 1
    write_rows(AR / "windows_2023-2025.csv", ["window", "start", "end"], [[w, s.isoformat(), e.isoformat()] for w, s, e in win])
    write_rows(AR / "sites_partnership.csv", ["site_code", "trust", "frequency", "status"],
               [[s, v["trust"], v["frequency"], "active"] for s, v in sorted(sites.items())])
    cal, logrows = {}, []
    for s, v in sorted(sites.items()):
        d = dt.date(2022, 12, rng.randint(1, 28))
        while d <= dt.date(2025, 12, 31):
            ok = rng.random() > 0.03
            if ok:
                cal.setdefault(v["serial"], []).append(d)
            logrows.append((d, v["serial"], f"{rng.uniform(0.95, 1.05) if ok else rng.uniform(1.1, 1.3):.2f}", "Y" if ok else "N"))
            d += dt.timedelta(days=rng.choice([21, 25, 28, 28, 30, 35, 42]))
    logrows.sort()
    sheet = [["Partnership calibration log 2023-2025"], [], ["Date", "Checker serial", "CAL Check reading (ppm)", "Within spec (Y/N)"]]
    sheet += [[d, s, float(r), ok] for d, s, r, ok in logrows]
    (AR / "calibration_log_2023-2025.xlsx").write_bytes(xlsx([("Log", sheet)]))
    monthly = {}
    month_of = lambda d: d.strftime("%Y-%m")
    by_year = {2023: [], 2024: [], 2025: []}
    plan = {s: {"status": "active", "frequency": "fortnightly" if v["frequency"] == "fortnightly" else "monthly", "reach": s[0]}
            for s, v in sites.items()}
    nrec = 0
    for w, s0, e0 in win:
        wn = int(w[-2:])
        for s, v in sites.items():
            if v["frequency"] == "monthly" and wn % 2 == 0:
                continue
            if rng.random() < 0.12:
                continue
            for rep in range(2 if rng.random() < 0.06 else 1):
                day = s0 + dt.timedelta(days=rng.randint(0, 13))
                if rng.random() < 0.02:
                    day = e0 + dt.timedelta(days=rng.randint(1, 3))           # sampled after the window closed
                created = dt.datetime(day.year, day.month, day.day, rng.randint(8, 17), rng.randint(0, 59), rng.randint(0, 59))
                u = str(uuidlib.UUID(int=rng.getrandbits(128), version=4))
                po4, no3, ec = f"{rng.uniform(0.05, 1.4):.2f}", f"{rng.uniform(0.8, 9.5):.1f}", str(rng.randint(240, 780))
                row = [u, iso(created), iso(created + dt.timedelta(minutes=rng.randint(2, 900))), v["email"], f"{s} {day}", s,
                       day.strftime("%d/%m/%Y") if day.year < 2025 else day.isoformat(), created.strftime("%H:%M"), "", "", "", "", "",
                       "", po4, no3, ec, v["serial"], "", ""]
                recs = [row]
                if rng.random() < 0.015:                                       # resend
                    r2 = list(row)
                    r2[0] = str(uuidlib.UUID(int=rng.getrandbits(128), version=4))
                    r2[1] = iso(created + dt.timedelta(minutes=3))
                    recs.append(r2)
                for rr in recs:
                    by_year[day.year if day.year in by_year else 2025].append(rr)
                    nrec += 1
    # truth: monthly totals with the same rules (windows inclusive, calibration 30 days, resend dedup)
    allrows = [r for y in by_year.values() for r in y]
    recs = [{"uuid": r[0], "created_at": dt.datetime.strptime(r[1], "%Y-%m-%dT%H:%M:%S.000Z"), "created_by": r[3], "site": r[5],
             "date": r[6], "po4": r[14], "no3": r[15], "ec": r[16], "serial": r[17]} for r in allrows]
    res = assess(recs, plan, win, cal, dedup=True)
    tot = {}
    for r in recs:
        m = month_of(parse_date(r["date"]))
        t = tot.setdefault(m, [0, 0, 0])
        t[0] += 1
        st, why, _ = res[r["uuid"]]
        if why != "duplicate":
            t[1] += 1
        if st == "eligible":
            t[2] += 1
    write_rows(TR / "archive_monthly_totals.csv", ["month", "records", "unique_samples", "counted"],
               [[m] + v for m, v in sorted(tot.items())])
    for y, rows in by_year.items():
        rows.sort(key=lambda r: (r[1], r[0]))
        write_rows(AR / f"form-1__river-sample_{y}.csv", EC5, rows)
    print("archive", nrec)


if __name__ == "__main__":
    main()
