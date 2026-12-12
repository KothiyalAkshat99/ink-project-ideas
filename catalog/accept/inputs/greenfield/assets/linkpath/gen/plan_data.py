"""Maren's own files (sites, plans, configs, notes) for linkpath. Deterministic (seed 3030).
Coordinates are hilltops and towns in the Driftless Area of SW Wisconsin picked from the SRTM3 tiles; site names are
place names plus a structure word; the ISP, its people and its leases are fictional."""
import gzip, math, random, itertools
from pathlib import Path

import linkref as L

ROOT = Path(__file__).resolve().parent.parent
AREA_BOX = (42.75, 45.25, -92.25, -89.75)   # the "swwi" ULS cut: S N W E

# (name, lat, lon, type, structure_m, owner, note); lat/lon get a small fixed jitter unless exact=True
_S1 = [
    ("WESTBY-RIDGE", 43.65583, -90.86333, "self-support tower", 61, "ours", "NOC; 2019 tower"),
    ("VIROQUA-WT", 43.5560, -90.8890, "water tank", 38, "city lease", "no mounts above 36 m (tank rail)"),
    ("CASHTON-RIDGE", 43.75333, -90.75083, "guyed tower", 46, "ours", ""),
    ("NORWALK-HILL", 43.85333, -90.65250, "self-support tower", 55, "lease", "shared with a cellular carrier"),
    ("WILTON-RIDGE", 43.83833, -90.55917, "guyed tower", 50, "ours", ""),
    ("ONTARIO-RIDGE", 43.74583, -90.56417, "monopole", 40, "lease", ""),
    ("LAFARGE-RIDGE", 43.60583, -90.66667, "guyed tower", 45, "ours", ""),
    ("LAFARGE-ELEV", 43.57500, -90.64000, "grain leg", 34, "co-op lease", "valley floor"),
    ("VIOLA-RIDGE", 43.47833, -90.65500, "guyed tower", 40, "ours", ""),
    ("READSTOWN-RIDGE", 43.47417, -90.78000, "self-support tower", 50, "ours", ""),
    ("SOLDIERS-GROVE-WT", 43.39600, -90.77600, "water tank", 30, "village lease", "river valley"),
    ("GAYS-MILLS-RIDGE", 43.32167, -90.82417, "guyed tower", 45, "ours", ""),
    ("YUBA-RIDGE", 43.55583, -90.40167, "guyed tower", 50, "ours", ""),
    ("HILLSBORO-RIDGE", 43.62500, -90.32917, "self-support tower", 60, "lease", ""),
    ("ELROY-RIDGE", 43.72833, -90.25500, "guyed tower", 45, "ours", ""),
    ("KENDALL-RIDGE", 43.77000, -90.39583, "self-support tower", 55, "lease", ""),
    ("RICHLAND-RIDGE", 43.34667, -90.36083, "self-support tower", 60, "lease", "busy tower, many licensed dishes"),
    ("WONEWOC-SILO", 43.65400, -90.22600, "concrete silo", 25, "farm lease", "valley"),
]
_S3 = [  # the west and north batch (tiles from the old GIS share)
    ("COON-VALLEY-BLUFF", 43.73250, -91.02000, "guyed tower", 45, "planned", ""),
    ("GRANDAD-BLUFF-E", 43.82167, -91.19167, "self-support tower", 50, "lease", ""),
    ("GENOA-BLUFF", 43.55750, -91.19333, "guyed tower", 40, "planned", ""),
    ("DESOTO-BLUFF", 43.45417, -91.17167, "guyed tower", 40, "planned", ""),
    ("GALESVILLE-BLUFF", 44.10833, -91.37917, "self-support tower", 60, "lease", ""),
    ("TOMAH-RIDGE", 43.96167, -90.47833, "guyed tower", 45, "planned", ""),
    ("WARRENS-HILL", 44.10667, -90.52750, "guyed tower", 40, "planned", ""),
    ("SPARTA-NORTH", 44.0, -90.86470, "monopole", 35, "planned", "survey pin on the county line", True),
    ("BLACK-RIVER-HILL", 44.32333, -90.87083, "self-support tower", 55, "lease", ""),
    ("HOLMEN-RIDGE", 43.94667, -91.23250, "guyed tower", 45, "planned", ""),
    ("ETTRICK-HILL", 44.19833, -91.27917, "guyed tower", 40, "planned", ""),
    ("BANGOR-TANK", 43.89300, -91.0, "water tank", 32, "village lease", "", True),
    ("WEST-SALEM-RIDGE", 43.87500, -91.05583, "guyed tower", 45, "planned", ""),
    ("FENNIMORE-WT", 42.98500, -90.65500, "water tank", 35, "city lease", ""),
]
GRANT = [  # link, a, b, band, ant_a, ant_b, note
    ("L01", "WESTBY-RIDGE", "CASHTON-RIDGE", 11, 45, 40, ""),
    ("L02", "CASHTON-RIDGE", "NORWALK-HILL", 11, 40, 45, ""),
    ("L03", "NORWALK-HILL", "WILTON-RIDGE", 18, 35, 30, ""),
    ("L04", "WILTON-RIDGE", "ELROY-RIDGE", 11, 40, 35, "long one over the Baraboo hills side"),
    ("L05", "ONTARIO-RIDGE", "HILLSBORO-RIDGE", 11, 30, 45, ""),
    ("L06", "WESTBY-RIDGE", "VIROQUA-WT", 18, 50, 30, ""),
    ("L07", "VIROQUA-WT", "LAFARGE-RIDGE", 11, 30, 40, ""),
    ("L08", "LAFARGE-RIDGE", "LAFARGE-ELEV", 18, 30, 25, "elevator is on the valley floor"),
    ("L09", "VIROQUA-WT", "READSTOWN-RIDGE", 11, 30, 35, ""),
    ("L10", "READSTOWN-RIDGE", "SOLDIERS-GROVE-WT", 11, 40, 28, "Kickapoo valley; tank is low"),
    ("L11", "HILLSBORO-RIDGE", "RICHLAND-RIDGE", 11, 50, 50, ""),
    ("L12", "ELROY-RIDGE", "WONEWOC-SILO", 18, 35, 20, ""),
    ("L13", "YUBA-RIDGE", "ELROY-RIDGE", 11, 35, 35, ""),
    ("L14", "KENDALL-RIDGE", "HILLSBORO-RIDGE", 11, 40, 40, ""),
]
WEST = [
    ("W01", "WESTBY-RIDGE", "COON-VALLEY-BLUFF", 11, 45, 35, "first hop toward the river"),
    ("W02", "CASHTON-RIDGE", "GALESVILLE-BLUFF", 6, 44, 55, "long 6 GHz shot"),
    ("W03", "TOMAH-RIDGE", "WARRENS-HILL", 11, 40, 35, ""),
    ("W04", "SPARTA-NORTH", "BLACK-RIVER-HILL", 11, 33, 50, ""),
    ("W05", "COON-VALLEY-BLUFF", "GRANDAD-BLUFF-E", 11, 40, 45, ""),
    ("W06", "GENOA-BLUFF", "DESOTO-BLUFF", 18, 35, 35, ""),
    ("W07", "GAYS-MILLS-RIDGE", "FENNIMORE-WT", 11, 40, 33, "south, for the school district"),
    ("W08", "HOLMEN-RIDGE", "ETTRICK-HILL", 11, 40, 38, ""),
    ("W09", "BANGOR-TANK", "WEST-SALEM-RIDGE", 18, 30, 35, ""),
]
# voids stamped into the "old unfilled" tiles: (row0,row1,col0,col1) inclusive
VOIDS = {
    "N43W092": [(326, 328, 1186, 1189), (323, 324, 1180, 1181),      # small holes on W01 near the seam
                (603, 606, 982, 984),                                 # small hole on W06 (valley)
                (250, 267, 1040, 1071)],                              # big hole on W05 (about 1.7 x 2.1 km)
    "N44W092": [(700, 702, 300, 303)],
}
SCATTER = {"N43W092": 40, "N44W091": 12, "N44W092": 25}
VOID_AVOID = {}

BANDS = {6: 6.175, 11: 11.2, 18: 18.7}
CH11 = [(10755, 11245), (10835, 11325), (10915, 11405), (10995, 11485), (11075, 11565), (11155, 11645)]
CH18 = [(17815, 19375), (17865, 19425), (17915, 19475), (18015, 19575)]
CH6 = [(6004.5, 6256.54), (6034.15, 6286.19), (6063.8, 6315.84), (6093.45, 6345.49)]
CHANNELS = {  # planned channel pairs (A->B on the first, B->A on the second)
    "L01": (11075, 11565), "L02": (10915, 11405), "L03": (17865, 19425), "L04": (10995, 11485),
    "L05": (10835, 11325), "L06": (17815, 19375), "L07": (11155, 11645), "L08": (17915, 19475),
    "L09": (10755, 11245), "L10": (11075, 11565), "L11": (10915, 11405), "L12": (18015, 19575),
    "L13": (11155, 11645), "L14": (10755, 11245),
    "W01": (10995, 11485), "W02": (6063.8, 6315.84), "W03": (10835, 11325), "W04": (11155, 11645),
    "W05": (10755, 11245), "W06": (17815, 19375), "W08": (10915, 11405), "W09": (17865, 19425),
}
EMISSION = {6: "30M0D7W", 11: "80M0D7W", 18: "50M0D7W"}
EQUIP = [  # band, radio, tx dBm, antenna, gain dBi, beamwidth deg
    (6, "Cambium PTP 820S", 28.0, "6 ft high-performance (HP6-59)", 39.5, 1.9),
    (11, "Aviat WTM 4100", 24.0, "2 ft high-performance (HP2-107)", 34.8, 3.2),
    (18, "Cambium PTP 820S", 18.0, "1 ft (SB1-190)", 33.2, 3.3),
]
SCREEN_RADIUS_KM = {6: 80, 11: 50, 18: 25}


def _jit(rng):
    return rng.uniform(-0.0004, 0.0004)


def sites():
    rng = random.Random(3030)
    out = {}
    for row in _S1 + _S3:
        name, la, lo, typ, h, own, note = row[:7]
        exact = len(row) > 7
        if not exact:
            la, lo = la + _jit(rng), lo + _jit(rng)
        out[name] = {"lat": round(la, 6), "lon": round(lo, 6), "type": typ, "h": h, "owner": own, "note": note}
    return out


def site_csv(names):
    S = sites()
    lines = ["site,lat,lon,type,structure_m,owner,notes"]
    for n in names:
        s = S[n]
        note = f'"{s["note"]}"' if "," in s["note"] else s["note"]
        lines.append(f'{n},{s["lat"]:.6f},{s["lon"]:.6f},{s["type"]},{s["h"]},{s["owner"]},{note}')
    return "\n".join(lines) + "\n"


def links_csv(rows):
    lines = ["link,site_a,site_b,band_ghz,ant_a_m,ant_b_m,notes"]
    for r in rows:
        lines.append(",".join(str(x) for x in r))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- the 3-year build plan (s8)
def _terrain():
    tiles = {t: L.read_hgt(ROOT / "_sources" / "srtm3" / f"{t}.hgt.gz")
             for t in ("N43W091", "N43W092", "N44W091", "N44W092")}
    return L.Terrain(tiles=tiles)


def candidate_sites():
    """hilltop candidates over the four tiles, at least 6 km apart, seeded pick of 58"""
    terr = _terrain()
    peaks = []
    for t, a in terr.tiles.items():
        la0, lo0 = int(t[1:3]) + 1, -int(t[4:7])
        W = 30
        for r in range(W, 1201 - W, 10):
            for c in range(W, 1201 - W, 10):
                v = a[r * 1201 + c]
                if v >= max(a[(r + dr) * 1201 + c + dc] for dr in range(-W, W + 1, 6) for dc in range(-W, W + 1, 6)):
                    peaks.append((v, round(la0 - r / 1200, 5), round(lo0 + c / 1200, 5)))
    peaks.sort(reverse=True)
    S = sites()
    taken = [(s["lat"], s["lon"]) for s in S.values() if 43 <= s["lat"] <= 45]
    chosen = []
    for v, la, lo in peaks:
        if all(L.hav_dist(la, lo, a, b) > 6000 for a, b in taken):
            taken.append((la, lo)); chosen.append((la, lo, v))
    rng = random.Random(3031)
    chosen = rng.sample(chosen, min(58, len(chosen)))
    chosen.sort()
    out = {}
    for i, (la, lo, v) in enumerate(chosen, 1):
        out[f"C{i:03d}"] = {"lat": round(la + _jit(rng), 6), "lon": round(lo + _jit(rng), 6), "type": "candidate hilltop",
                            "h": rng.choice([30, 36, 40, 45, 50]), "owner": "candidate", "note": ""}
    return out


def build_plan():
    S = dict(sites()); S.pop("FENNIMORE-WT")
    S.update(candidate_sites())
    names = sorted(S)
    pairs = []
    for a, b in itertools.combinations(names, 2):
        d = L.hav_dist(S[a]["lat"], S[a]["lon"], S[b]["lat"], S[b]["lon"])
        if 8000 <= d <= 35000:
            pairs.append((a, b, d))
    rng = random.Random(3032)
    pick = rng.sample(pairs, 300)
    pick.sort(key=lambda p: (p[0], p[1]))
    rows = []
    for i, (a, b, d) in enumerate(pick, 1):
        band = 6 if d > 30000 else (18 if d < 10000 else 11)
        ch = rng.choice({6: CH6, 11: CH11, 18: CH18}[band])
        ha, hb = rng.choice([25, 30, 35, 40, 45]), rng.choice([25, 30, 35, 40, 45])
        rows.append((f"P{i:03d}", a, b, band, ha, hb, ch[0], ch[1], EMISSION[band]))
    return S, rows


# ---------------------------------------------------------------- coordinator / tower company (s7)
def towerco_rows():
    """the tower company's export for the six leased sites (DMS strings in the styles their export mixes, feet)"""
    S = sites()
    picks = ["NORWALK-HILL", "ONTARIO-RIDGE", "HILLSBORO-RIDGE", "KENDALL-RIDGE", "RICHLAND-RIDGE", "GRANDAD-BLUFF-E",
             "GALESVILLE-BLUFF", "BLACK-RIVER-HILL"]
    terr = _terrain()
    styles = ["dash", "deg", "space", "dash0", "deg", "dash", "space", "dec"]
    rows = []
    for i, (n, st) in enumerate(zip(picks, styles)):
        s = dict(S[n])
        if n == "GRANDAD-BLUFF-E":  # surveyed by the tower company; Maren's sites_west.csv has the old phone-GPS point
            s["lat"] += 0.00041; s["lon"] -= 0.00022
        d1, m1, s1, h1 = L.dms(s["lat"], "N", "S")
        d2, m2, s2, h2 = L.dms(s["lon"], "E", "W")
        if st == "dash":
            la, lo = f"{d1}-{m1:02d}-{s1:04.1f}{h1}", f"{d2}-{m2:02d}-{s2:04.1f}{h2}"
        elif st == "dash0":
            la, lo = f"{d1:02d}-{m1:02d}-{s1:04.1f} {h1}", f"{d2:03d}-{m2:02d}-{s2:04.1f} {h2}"
        elif st == "deg":
            la, lo = f"{d1}° {m1:02d}' {s1:04.1f}\" {h1}", f"{d2}° {m2:02d}' {s2:04.1f}\" {h2}"
        elif st == "space":
            la, lo = f"{d1} {m1} {s1:.1f} {h1}", f"{d2} {m2} {s2:.1f} {h2}"
        else:
            la, lo = f"{s['lat']:.6f}", f"{s['lon']:.6f}"
        g, _ = terr.elev(s["lat"], s["lon"])
        rows.append((f"WI-{4100 + 37 * i}", n, la, lo, round(g / 0.3048), round(s["h"] / 0.3048)))
    return rows


def coordinator_links():
    return ["L02", "L05", "L11", "L14"]


def pcn_reply_text():
    S = sites()
    lines = ["Prior coordination notice - preliminary path data (our calculation, WGS84/NAD83 ellipsoid)",
             "Requested by: the ISP's RF engineering",
             "Coordinates as filed (NAD83). Distances are geodesic on the ellipsoid; azimuths are true, clockwise from north.",
             ""]
    links = {r[0]: r for r in GRANT}
    for lk in coordinator_links():
        _, a, b, band, ha, hb, _n = links[lk]
        A, B = S[a], S[b]
        dA = L.dms(A["lat"], "N", "S"), L.dms(A["lon"], "E", "W")
        dB = L.dms(B["lat"], "N", "S"), L.dms(B["lon"], "E", "W")
        la1, lo1 = L.parse_dms(*dA[0]), L.parse_dms(*dA[1])
        la2, lo2 = L.parse_dms(*dB[0]), L.parse_dms(*dB[1])
        s, az1, az2 = L.vincenty_inverse(la1, lo1, la2, lo2)
        back = (az2 + 180) % 360
        fmt = lambda d: f"{d[0]:02d}-{d[1]:02d}-{d[2]:04.1f} {d[3]}"
        lines += [f"Path {lk}: {a} - {b}",
                  f"  {a:<20s} {fmt(dA[0])}  {fmt(dA[1]).replace(' W', ' W').rjust(16)}",
                  f"  {b:<20s} {fmt(dB[0])}  {fmt(dB[1]).rjust(16)}",
                  f"  Path length      {s / 1000:.3f} km",
                  f"  Azimuth A->B     {az1:.2f} deg",
                  f"  Azimuth B->A     {back:.2f} deg", ""]
    lines += ["Note: the lengths in your request were about 0.2-0.3 % short and the azimuths a few hundredths to a tenth",
              "of a degree off. Please use ellipsoidal values in the PCN package.", ""]
    return "\n".join(lines)


def text_files():
    S = sites()
    files = {}
    files["sites.csv"] = site_csv([r[0] for r in _S1])
    files["plan/grant_links.csv"] = links_csv(GRANT)
    files["sites_west.csv"] = site_csv([r[0] for r in _S3])
    files["plan/west_links.csv"] = links_csv(WEST)
    files["criteria.toml"] = (
        "# Clearance rule for licensed hops (vendor planning guide, section 4)\n"
        "# k as the guide writes it; F1 fraction; trees on the ridges\n"
        "k = \"4/3\"\n"
        "f1_fraction = 0.6\n"
        "clutter_m = 15.0      # oak and maple on the ridge tops\n"
        "step_m = 30\n\n"
        "[band_ghz]           # frequency to use until channels are picked\n"
        "\"6\" = 6.175\n\"11\" = 11.2\n\"18\" = 18.7\n")
    files["criteria_2027.toml"] = (
        "# 2027 rule: both criteria, use whichever needs more height\n"
        "clutter_m = 15.0\nstep_m = 30\n\n"
        "[[criterion]]\nname = \"normal\"\nk = \"4/3\"\nf1_fraction = 0.6\n\n"
        "[[criterion]]\nname = \"sub-refraction\"\nk = \"2/3\"\nf1_fraction = 0.3\n\n"
        "[band_ghz]\n\"6\" = 6.175\n\"11\" = 11.2\n\"18\" = 18.7\n")
    tw = ["site,lowest_free_mount_m,highest_mount_m,note"]
    rng = random.Random(3033)
    for n in [r[0] for r in _S1] + [r[0] for r in _S3 if r[0] != "FENNIMORE-WT"]:
        s = S[n]
        hi = s["h"] - 2 if s["owner"] in ("ours", "planned") else s["h"] - rng.choice([4, 6, 8])
        if n == "VIROQUA-WT":
            hi = 36
        if n == "SOLDIERS-GROVE-WT":
            hi = 29
        lo = rng.choice([8, 10, 12, 15]) if s["owner"] != "planned" else 6
        note = {"NORWALK-HILL": "carrier has 38-44 m", "SOLDIERS-GROVE-WT": "tank rail is the top"}.get(n, "")
        tw.append(f"{n},{lo},{hi},{note}")
    files["towers.csv"] = "\n".join(tw) + "\n"
    files["plan/equipment.csv"] = "band_ghz,radio,tx_power_dbm,antenna,ant_gain_dbi,beamwidth_deg,emission\n" + "".join(
        f"{b},{r},{p},{a},{g},{bw},{EMISSION[b]}\n" for b, r, p, a, g, bw in EQUIP)
    ch = ["link,f_ab_mhz,f_ba_mhz,emission"]
    band = {r[0]: r[3] for r in GRANT + WEST}
    for lk, (fa, fb) in CHANNELS.items():
        ch.append(f"{lk},{fa},{fb},{EMISSION[band[lk]]}")
    files["plan/channels.csv"] = "\n".join(ch) + "\n"
    files["screening.toml"] = (
        "# how far out to look for licensed paths, per band (km)\n"
        "[radius_km]\n\"6\" = 80\n\"11\" = 50\n\"18\" = 25\n\n"
        "# when ULS has no beamwidth for an antenna\n"
        "default_beamwidth_deg = 3.0\n")
    files["coordinator/pcn_reply_2027-02-11.txt"] = pcn_reply_text()
    tc = ["Site ID,Site Name,Latitude (NAD83),Longitude (NAD83),Ground Elev (ft AMSL),Structure Height (ft AGL)"]
    for r in towerco_rows():
        tc.append(",".join(f'"{x}"' if isinstance(x, str) and ("," in x or "\"" in x) else str(x) for x in
                           (r[0], r[1], r[2].replace('"', '""') if '"' in r[2] else r[2],
                            r[3].replace('"', '""') if '"' in r[3] else r[3], r[4], r[5])))
    # quote fields that contain double quotes
    fixed = [tc[0]]
    for line, r in zip(tc[1:], towerco_rows()):
        cells = [r[0], r[1], r[2], r[3], str(r[4]), str(r[5])]
        cells = [f'"{c.replace(chr(34), chr(34) * 2)}"' if ('"' in c or "," in c) else c for c in cells]
        fixed.append(",".join(cells))
    files["coordinator/towerco_sites_2027-02.csv"] = "\n".join(fixed) + "\n"
    allS, plan = build_plan()
    files["sites_all.csv"] = "site,lat,lon,type,structure_m,owner,notes\n" + "".join(
        f'{n},{allS[n]["lat"]:.6f},{allS[n]["lon"]:.6f},{allS[n]["type"]},{allS[n]["h"]},{allS[n]["owner"]},'
        f'{(chr(34) + allS[n]["note"] + chr(34)) if "," in allS[n]["note"] else allS[n]["note"]}\n' for n in sorted(allS))
    files["plan/build_2027_2029.csv"] = "link,site_a,site_b,band_ghz,ant_a_m,ant_b_m,f_ab_mhz,f_ba_mhz,emission\n" + "".join(
        ",".join(str(x) for x in r) + "\n" for r in plan)
    files["coordinator/neighbour_reply_2027-05.txt"] = NEIGHBOUR
    files["coordinator/pcn_fields.txt"] = PCN_FIELDS
    return files


NEIGHBOUR = """From: (RF manager at the neighbouring licensee)
Subject: Re: heads-up on your planned 11 GHz path Ontario - Hillsboro

Thanks for the early heads-up. We ran your attachment past our consultant. Your sheet says
"estimated C/I 41 dB - OK" for our receiver on the Hillsboro side. That number is not something
we can accept as a basis for anything: it has no antenna patterns, no polarisation, no fade margin
and no objective. We will respond to the formal PCN from your coordinator, not to this.
Please don't send interference numbers in heads-up notes again; the geometry and channel list
were useful on their own.
"""

PCN_FIELDS = """What the coordinator needs per path for the PCN package (one sheet per path):
- call sign if known, else "NEW"
- both ends: site name, latitude and longitude NAD83 in DMS to 0.1 second, ground elevation (m AMSL)
- antenna centreline height above ground (m), antenna model, gain (dBi), beamwidth (deg), polarisation (H/V)
- azimuth (true, deg, 2 decimals, ellipsoidal) each way and path length (km, 3 decimals, ellipsoidal)
- transmit frequencies (MHz) each way, emission designator, transmitter power (dBm) and EIRP (dBm)
- the clearance result you used (criterion and worst point), for information only
No interference calculations: those are the coordinator's job.
"""


def check_input_files():
    S = sites()
    out = {}
    # s1: a point query outside the tiles Maren has, and a link file with a site east of the river by a sign slip
    out["s1_points.csv"] = ("name,lat,lon\nwestby-ridge-top,%.6f,%.6f\nseam-check,43.700000,-91.000000\n"
                            "outside,42.900000,-90.500000\n" % (S["WESTBY-RIDGE"]["lat"], S["WESTBY-RIDGE"]["lon"]))
    # s5: a ULS cut where one LO record is broken over two lines and one LO has blank coordinates
    src = ROOT / "samples" / "paths" / "uls" / "swwi_2026-12-06"
    for t in ("HD", "EN", "LO", "AN", "FR", "PA", "EM"):
        text = (src / f"{t}.dat").read_bytes().decode("latin-1")
        lines = text.split("\r\n")
        if t == "LO":
            for i, l in enumerate(lines):
                if "|WRBT639|" in l and "|T|1|" in l:
                    r = l.split("|"); r[13] = "VERNON\r\nCOUNTY"; lines[i] = "|".join(r)  # county split over two lines
                    break
            for i, l in enumerate(lines):
                if "|WRKD753|" in l:
                    r = l.split("|"); r[19:27] = [""] * 8; lines[i] = "|".join(r)
                    break
        out[f"uls_messy/{t}.dat"] = "\r\n".join(lines)
    # s9: a later daily file (QA-made from WSKE211's real records): the licensee adds path 9 from its tower near
    # Ontario to a new receive site 2.5 km past Hillsboro, on 11325 MHz, which our L05 transmits from Hillsboro
    fri = ROOT / "samples" / "paths" / "uls" / "daily" / "2026-12-11_fri"
    rec = {t: [l for l in (fri / f"{t}.dat").read_bytes().decode("latin-1").split("\r\n") if l.split("|")[1:2] == ["5202615"]]
           for t in ("HD", "EN", "LO", "AN", "FR", "PA", "EM")}
    lo1 = next(l.split("|") for l in rec["LO"] if l.split("|")[8] == "1")
    la1, lon1 = L.parse_dms(*lo1[19:23]), L.parse_dms(*lo1[23:27])
    hb = S["HILLSBORO-RIDGE"]
    dist, az, _ = L.vincenty_inverse(la1, lon1, hb["lat"], hb["lon"])
    la9, lo9 = L.vincenty_direct(la1, lon1, az, dist + 2500.0)
    d1, m1, s1, h1 = L.dms(la9, "N", "S"); d2, m2, s2, h2 = L.dms(lo9, "E", "W")
    hd = rec["HD"][0].split("|"); hd[43] = "12/14/2026"; rec["HD"] = ["|".join(hd)]
    new_lo = list(lo1); new_lo[7] = "R"; new_lo[8] = "9"; new_lo[18] = "371.0"
    new_lo[19:27] = [str(d1), str(m1), f"{s1:.1f}", h1, str(d2), str(m2), f"{s2:.1f}", h2]
    new_lo[37:41] = ["", "", "", ""]; new_lo[12] = "Hillsboro"; new_lo[13] = "VERNON"
    rec["LO"].append("|".join(new_lo))
    an_rx = next(l.split("|") for l in rec["AN"] if l.split("|")[9] == "R")
    an_rx = list(an_rx); an_rx[6] = "1"; an_rx[7] = "9"; an_rx[16] = "1.5"; an_rx[17] = "40.1"; an_rx[32] = "9"
    rec["AN"].append("|".join(an_rx))
    pa = next(l.split("|") for l in rec["PA"] if l.split("|")[7] == "1")
    pa = list(pa); pa[6] = "9"; pa[7] = "1"; pa[8] = "1"; pa[9] = "9"; pa[10] = "1"; pa[16] = ""
    rec["PA"].append("|".join(pa))
    for t, ls in rec.items():
        out[f"daily_extra/2026-12-14_mon/{t}.dat"] = "\r\n".join(ls) + "\r\n"
    return out
