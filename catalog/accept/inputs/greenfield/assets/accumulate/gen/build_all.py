#!/usr/bin/env python3
"""Build every accumulate fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

    python3 -I gen/build_all.py            # needs gen/src/* (downloaded once, see ASSETS.md)

Real inputs: Lee County (FL) GIS republication of the FEMA FIRM flood zones, current and the pre-coastal-study
(16 Nov 2022) vintage, cut to a window over southern Pine Island; US Census TIGER/Line 2024 places and the 2024
cartographic boundary counties; NHC HURDAT2 best track of Hurricane Ian (AL092022). Everything about the insurer,
its policies, streets list and documents is synthetic (seeded).
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geo  # noqa: E402

ROOT = HERE.parent
SRC, S, T, C = HERE / "src", ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
W = (-82.12, 26.50, -82.04, 26.56)
TRUTH = {}
D = Decimal
BANDS = [(0, 10, D("0.45")), (10, 20, D("0.30")), (20, 23, D("0.15")), (23, 25, D("0.06"))]
RANK = {"VE": 6, "CAZ": 5, "AE": 4, "X (shaded)": 2, "X": 1, "OPEN WATER": 0}


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def csvtext(rows):
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows(rows)
    return b.getvalue()


def margin_ok(d):
    return all(abs(d - e) > 0.3 for b in BANDS for e in b[:2])


def money(x):
    return D(x).quantize(D("0.01"), ROUND_HALF_UP)


# ------------------------------------------------------------------------------------------------ hazard layers
def load_zones(name, keep):
    feats = []
    for f in json.loads((SRC / name).read_text())["features"]:
        g = geo.clip_geom(f["geometry"], W) if f["geometry"] else None
        if g:
            feats.append({"type": "Feature", "properties": {k: f["properties"].get(k) for k in keep}, "geometry": g})
    feats.sort(key=lambda f: f["properties"]["OBJECTID"])
    return feats


CUR_KEEP = ["OBJECTID", "FLD_ZONE", "Zone_Subty", "SFHA_TF", "STATIC_BFE", "DEPTH", "FLOODZONE", "FLOODWAY", "FIRMCommunity", "SOURCE_CIT"]
OLD_KEEP = ["OBJECTID", "FLD_AR_ID", "FLD_ZONE", "FLOODZONE", "FLDZON_NUM", "SFHA_TF", "BFE_ELEV", "STATIC_BFE", "V_DATUM", "LEN_UNIT",
            "AR_REVERT", "FLOODWAY", "FIRMCommunity", "SOURCE_CIT"]


def fc(feats, name):
    return json.dumps({"type": "FeatureCollection", "name": name, "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
                       "features": feats}, separators=(",", ":"))


def zone_of(ix, feats, x, y):
    hs = ix.hits(x, y)
    zs = [feats[i]["properties"]["FLD_ZONE"] for i in hs]
    return hs, zs


def old_zone_label(p):
    """The 2022 layer's zone as the persona maps it: FLD_ZONE, or the zone part of FLOODZONE when FLD_ZONE is empty."""
    return p.get("FLD_ZONE")


# ------------------------------------------------------------------------------------------------ main
def main():
    rng = random.Random(9)
    cur = load_zones("lee_FIRM_pine_island_south.geojson", CUR_KEEP)
    old = load_zones("lee_FIRM_PreCoastalStudy_20221116_pine_island_south.geojson", OLD_KEEP)
    w("hazard/lee_firm_flood_zones_2025.geojson", fc(cur, "FIRM Flood Zones (Lee County GIS), cut to southern Pine Island"))
    w("hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson",
      fc(old, "FIRM Flood Zones (Pre-Coastal Study - 11/16/2022) (Lee County GIS), cut to southern Pine Island"))
    icur, iold = geo.Index(cur), geo.Index(old)

    # boundaries: Census places and counties
    places = []
    for r, g in geo.read_shp_zip(SRC / "tl_2024_12_place.zip", "tl_2024_12_place"):
        if r["NAME"] in ("St. James City", "Pine Island Center", "Matlacha", "Pine Island", "Bokeelia", "Sanibel", "Cape Coral"):
            places.append({"type": "Feature", "properties": {"GEOID": r["GEOID"], "NAME": r["NAME"], "NAMELSAD": r["NAMELSAD"]},
                           "geometry": geo.shp_rings_to_geojson(g)})
    places.sort(key=lambda f: f["properties"]["GEOID"])
    counties = []
    for r, g in geo.read_shp_zip(SRC / "cb_2024_us_county_500k.zip", "cb_2024_us_county_500k"):
        if r["STATEFP"] == "12" and r["NAME"] in ("Lee", "Collier", "Charlotte"):
            counties.append({"type": "Feature", "properties": {"GEOID": r["GEOID"], "NAME": r["NAME"], "STATEFP": r["STATEFP"]},
                             "geometry": geo.shp_rings_to_geojson(g)})
    counties.sort(key=lambda f: f["properties"]["GEOID"])
    w("boundaries/tiger2024_places_pine_island.geojson", fc(places, "TIGER/Line 2024 places (FL), Pine Island area"))
    w("boundaries/cb2024_counties_lee_collier_charlotte.geojson", fc(counties, "Census cartographic boundary counties 2024 (1:500k)"))
    iplace, icounty = geo.Index(places), geo.Index(counties)

    def place_of(x, y):
        h = iplace.hits(x, y)
        return places[h[0]]["properties"]["NAME"] if h else "(no place)"

    def county_of(x, y):
        h = icounty.hits(x, y)
        return counties[h[0]]["properties"]["NAME"] if h else "(outside counties)"

    TOL = 3e-6        # ~0.3 m: keep ordinary policies off zone edges

    def good_point(x, y, want_zone=True):
        hs, zs = zone_of(icur, cur, x, y)
        if len(hs) > 1:
            return None
        if hs and (zs[0] in (None, "OPEN WATER")):
            return None
        if hs and icur.near_edge(hs[0], x, y, TOL):
            return None
        if want_zone and not hs:
            return None
        if county_of(x, y) != "Lee":
            return None
        if not (margin_ok(geo.dist_to_polyline_km(y, x, line, 100)) and margin_ok(geo.dist_to_polyline_km(y, x, shift, 100))):
            return None
        # stay off place and old-zone edges too
        for idx, fs in ((iplace, places), (iold, old)):
            for i in range(len(fs)):
                if idx.bbox[i] and idx.near_edge(i, x, y, TOL):
                    return None
        return zs[0] if zs else "(no zone)"

    track = []
    lines = (SRC / "hurdat2-1851-2025-092326.txt").read_text().splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith("AL092022"))
    cnt = int(lines[i].split(",")[2])
    for ln in lines[i + 1:i + 1 + cnt]:
        f = [x.strip() for x in ln.split(",")]
        if "20220928" <= f[0] <= "20220929" and (f[0] == "20220928" or f[1] == "0000"):
            lat = float(f[4][:-1]) * (1 if f[4].endswith("N") else -1)
            lon = float(f[5][:-1]) * (-1 if f[5].endswith("W") else 1)
            track.append((f[0], f[1], f[2], lat, lon, int(f[6])))
    w("events/ian_2022_best_track.csv", csvtext([["date", "time_utc", "record", "lat", "lon", "max_wind_kt"]] +
                                               [[a, b, c, f"{la:.1f}", f"{lo:.1f}", v] for a, b, c, la, lo, v in track]))
    line = [(la, lo) for _, _, _, la, lo, _ in track]
    shift = [(la - 0.10, lo) for la, lo in line]

    # ---- streets (synthetic names, the persona's own street-range table)
    names = ["Stringfellow Rd", "Pelican Ave", "Tarpon Rd", "Oleander St", "Galt Island Ave", "Monroe Ave", "Ibis Ln", "Heron Ct", "Snook Dr",
             "Mangrove Way", "Sabal Palm Ct", "Osprey Ln", "Coconut Dr", "Redfish Pt", "Sea Grape Ave", "Barracuda Ln", "Manatee Ct",
             "Seahorse Ln", "Grouper Dr", "Cobia Ct", "Pompano Dr", "Bonefish Ave", "Conch Ct", "Sandpiper Way"]
    streets = []
    while len(streets) < len(names):
        x1, y1 = rng.uniform(W[0] + 0.004, W[2] - 0.004), rng.uniform(W[1] + 0.004, W[3] - 0.004)
        ang = rng.uniform(0, math.pi)
        L = rng.uniform(0.006, 0.02)
        x2, y2 = x1 + L * math.cos(ang), y1 + L * math.sin(ang)
        if not (W[0] < x2 < W[2] and W[1] < y2 < W[3]):
            continue
        if not good_point(x1, y1) or not good_point(x2, y2):
            continue
        lo = rng.choice([100, 1000, 2000, 3000])
        streets.append({"street": names[len(streets)], "from": lo, "to": lo + rng.choice([400, 600, 800, 1200]),
                        "lat1": round(y1, 6), "lon1": round(x1, 6), "lat2": round(y2, 6), "lon2": round(x2, 6)})
    w("geocoding/street_ranges.csv", csvtext([["street", "from_number", "to_number", "start_lat", "start_lon", "end_lat", "end_lon"]] +
                                             [[s["street"], s["from"], s["to"], f'{s["lat1"]:.6f}', f'{s["lon1"]:.6f}', f'{s["lat2"]:.6f}',
                                               f'{s["lon2"]:.6f}'] for s in streets]))
    SD = {s["street"]: s for s in streets}

    def geocode(no, street):
        s = SD[street]
        t = (no - s["from"]) / (s["to"] - s["from"])
        return round(s["lon1"] + (s["lon2"] - s["lon1"]) * t, 6), round(s["lat1"] + (s["lat2"] - s["lat1"]) * t, 6)

    # ---- the book
    pol = []

    def new_policy(k, x=None, y=None, addr=None):
        prod = rng.choice(["HO3"] * 4 + ["HO6"])
        bld = rng.randrange(180, 1400) * 1000 if prod == "HO3" else rng.randrange(60, 300) * 1000
        cnt = round(bld * rng.choice([0.25, 0.5, 0.5, 0.7]) / 1000) * 1000 if prod == "HO3" else rng.randrange(30, 150) * 1000
        ded = rng.choice(["1000", "2500", "2500", "5000", "2%", "5%"])
        return {"policy": f"PI-{k:06d}", "product": prod, "addr": addr, "lat": y, "lon": x, "year_built": rng.randrange(1958, 2025),
                "construction": rng.choice(["frame", "frame", "masonry", "masonry", "elevated frame"]), "bldg": bld, "cnt": cnt, "ded": ded}

    k = 1
    while len(pol) < 5600:
        x, y = round(rng.uniform(*W[0::2]), 6), round(rng.uniform(*W[1::2]), 6)
        z = good_point(x, y)
        if not z:
            continue
        p = new_policy(k, x, y)
        p["street_no"], p["street"] = rng.randrange(10, 9999), rng.choice(names)
        pol.append(p)
        k += 1
    addr_only = []
    while len(addr_only) < 400:
        st = rng.choice(streets)
        no = rng.randrange(st["from"], st["to"])
        x, y = geocode(no, st["street"])
        if not good_point(x, y, want_zone=False):
            continue
        p = new_policy(k)
        p["street_no"], p["street"] = no, st["street"]
        addr_only.append(p)
        k += 1
    book = pol + addr_only
    rng.shuffle(book)

    BH = ["policy_no", "product", "street_no", "street", "city", "state", "zip", "latitude", "longitude", "year_built", "construction",
          "building_tiv", "contents_tiv", "deductible"]

    def row(p, with_coords=True):
        has = with_coords and p["lat"] is not None
        return [p["policy"], p["product"], p["street_no"], p["street"], "St. James City", "FL", "33956", f'{p["lat"]:.6f}' if has else "",
                f'{p["lon"]:.6f}' if has else "", p["year_built"], p["construction"], p["bldg"], p["cnt"], p["ded"]]

    w("book/pine_island_book_2025-12-31.csv", csvtext([BH] + [row(p) for p in book]))

    def locate(p, use_geocoder=True):
        if p["lat"] is not None:
            return p["lon"], p["lat"], "coords"
        if use_geocoder and p.get("street") in SD:
            x, y = geocode(p["street_no"], p["street"])
            return x, y, "geocoded"
        return None, None, "ungeocoded"

    def assign(p, idx=icur, feats=cur, rule=False, use_geocoder=True):
        x, y, how = locate(p, use_geocoder)
        if x is None:
            return None, how
        hs = idx.hits(x, y)
        zs = sorted({feats[i]["properties"]["FLD_ZONE"] for i in hs if feats[i]["properties"]["FLD_ZONE"]}, key=lambda z: -RANK.get(z, 0))
        return (zs[0] if zs else "(no zone)"), how

    def tiv(p):
        return p["bldg"] + p["cnt"]

    def accumulate(bk, use_geocoder=True, extra_zone=None):
        zone, place, county, cells = Counter(), Counter(), Counter(), Counter()
        counts = Counter()
        unlocated = []
        zones = {}
        for p in bk:
            z, how = (extra_zone[p["policy"]], "coords") if extra_zone and p["policy"] in extra_zone else assign(p, use_geocoder=use_geocoder)
            if z is None:
                unlocated.append(p["policy"])
                continue
            zones[p["policy"]] = z
            x, y, _ = locate(p, use_geocoder)
            zone[z] += tiv(p)
            counts[z] += 1
            place[place_of(x, y)] += tiv(p)
            county[county_of(x, y)] += tiv(p)
            cells[f"{math.floor(y * 100) / 100:.2f},{math.floor(x * 100) / 100:.2f}"] += tiv(p)
        top = cells.most_common(10)
        return {"tiv_by_zone": dict(zone), "count_by_zone": dict(counts), "tiv_by_place": dict(place), "tiv_by_county": dict(county),
                "top_cells": [[c, v] for c, v in top], "book_tiv": sum(tiv(p) for p in bk), "unlocated": sorted(unlocated)}, zones

    coords_only = [p for p in book if p["lat"] is not None]
    s1, z1 = accumulate(coords_only)
    probes1 = {}
    for zname in ["VE", "CAZ", "AE", "X (shaded)", "(no zone)"]:
        for p in coords_only:
            if z1[p["policy"]] == zname and p["policy"] not in probes1:
                probes1[p["policy"]] = zname
                break
    TRUTH["s1"] = {"policies_with_coords": len(coords_only), "policies_without_coords": len(addr_only), "count_by_zone": s1["count_by_zone"],
                   "tiv_by_zone": s1["tiv_by_zone"], "tiv_by_place": s1["tiv_by_place"], "top_cells": s1["top_cells"],
                   "probes": probes1}
    s2, z2 = accumulate(book)
    geoprobe = {p["policy"]: z2[p["policy"]] for p in addr_only[:6]}
    TRUTH["s2"] = dict(s2, geocoded=len(addr_only), geocoded_probes=geoprobe)

    # ---- s3 event footprints: Ian best track buffer bands + a what-if shifted track + her drawn polygon

    def ded_amount(p):
        return money(D(p["bldg"]) * D(p["ded"][:-1]) / 100) if p["ded"].endswith("%") else D(p["ded"])

    def event(bk, dist_fn, zones):
        exp_tiv, gross, net = D(0), D(0), D(0)
        hit, by_band = 0, Counter()
        per = {}
        for p in bk:
            if p["policy"] not in zones:
                continue
            x, y, _ = locate(p)
            d = dist_fn(y, x)
            band = next((b for b in BANDS if b[0] <= d < b[1]), None)
            if not band:
                continue
            g = money(D(tiv(p)) * band[2])
            n = max(D(0), g - ded_amount(p))
            exp_tiv += tiv(p)
            gross += g
            net += n
            hit += 1
            by_band[f"{band[0]}-{band[1]} km"] += tiv(p)
            per[p["policy"]] = str(n)
        return {"exposed_tiv": str(exp_tiv), "gross_loss": str(gross), "loss_after_deductible": str(net), "policies": hit,
                "tiv_by_band": dict(by_band)}, per

    dist_cache = {}
    for p in book:
        x, y, _ = locate(p)
        if x is None:
            continue
        dist_cache[p["policy"]] = (geo.dist_to_polyline_km(y, x, line, 200), geo.dist_to_polyline_km(y, x, shift, 200))
    bad = [pid for pid, (a, b) in dist_cache.items() if not (margin_ok(a) and margin_ok(b))]
    # move policies too close to a band edge 400 m east (same street, another lot): regenerate their coordinates
    TRUTH["_band_margin_moved"] = len(bad)
    if bad:
        raise SystemExit(f"{len(bad)} policies within 300 m of a band edge; adjust BANDS")
    ev, per_ev = event(book, lambda la, lo: geo.dist_to_polyline_km(la, lo, line, 200), z2)
    ev2, _ = event(book, lambda la, lo: geo.dist_to_polyline_km(la, lo, shift, 200), z2)
    w("events/footprint_rules.txt", f"""Event footprints for reinsurance what-ifs (my notes, December 2025)

Track buffer: distance from the location to the best track polyline (straight lines between the fixes in
events/ian_2022_best_track.csv), great-circle distance with a sphere of radius 6371.0088 km.

  band            damage ratio (building + contents)
  0 to <10 km     0.45
  10 to <20 km    0.30
  20 to <23 km    0.15
  23 to <25 km    0.06
  25 km and more  0 (not exposed)

Gross loss = (building TIV + contents TIV) x damage ratio, to the cent.
Loss after deductible = gross loss minus the deductible, not below zero. Deductibles are dollars, or a percentage
of the building TIV ("2%").
What-if "Ian 11 km south": every fix moved 0.10 degrees of latitude south.
""")
    ev_c, _ = event(coords_only, lambda la, lo: geo.dist_to_polyline_km(la, lo, line, 200), z1)
    ev2_c, _ = event(coords_only, lambda la, lo: geo.dist_to_polyline_km(la, lo, shift, 200), z1)
    TRUTH["s3"] = {"ian_coords_only": ev_c, "ian_shifted_south_coords_only": ev2_c, "ian": ev, "ian_shifted_south": ev2, "probe_losses": dict(list(sorted(per_ev.items()))[:5]),
                   "track_points": len(track)}

    # ---- s4 boundary survey: locations exactly on shared vertices of two different zones
    vert = defaultdict(set)
    for fi, f in enumerate(cur):
        z = f["properties"]["FLD_ZONE"]
        if z in (None, "OPEN WATER"):
            continue
        for poly in geo.rings_of(f["geometry"]):
            for r in poly:
                for pt in r[:-1]:
                    if W[0] + 1e-4 < pt[0] < W[2] - 1e-4 and W[1] + 1e-4 < pt[1] < W[3] - 1e-4:
                        vert[(pt[0], pt[1])].add(z)
    shared = sorted(v for v, zs in vert.items() if len(zs) > 1 and county_of(*v) == "Lee")
    rng4 = random.Random(44)
    pick = rng4.sample(shared, 12)
    survey = []
    for n, (x, y) in enumerate(pick):
        p = new_policy(900001 + n, x, y)
        p["street_no"], p["street"] = rng4.randrange(10, 9999), rng4.choice(names)
        p["expected_zone"] = sorted(vert[(x, y)], key=lambda z: -RANK[z])[0]
        p["zones_touching"] = sorted(vert[(x, y)])
        survey.append(p)
    w("book/boundary_locations_2026-01.csv", csvtext([BH] + [row(p) for p in survey]))
    w("notes/reinsurer_submission_guidelines_2026.txt", """Flood accumulation submission - guidelines for the 1 June 2026 renewal (from the lead reinsurer's
cat team, received 12 January 2026)

1. Every location is counted in exactly one flood zone. The zone totals must add up to the total insured value of
   the book; locations outside every zone polygon go on an "unmapped" line, never dropped.
2. A location on the boundary between two zones (on the shared line or a shared corner) is counted in the zone with
   the higher hazard: VE, then CAZ (coastal A zone), then AE, then X (shaded), then X.
3. Open water polygons are not a zone; a location inside one is reported separately.
4. Please list the locations that sit on a zone boundary with the two zones.
""")
    zb = {p["policy"]: p["expected_zone"] for p in survey}
    s4, _ = accumulate(book + survey, extra_zone=zb)
    TRUTH["s4"] = {"boundary": {p["policy"]: {"zone": p["expected_zone"], "touching": p["zones_touching"], "lat": p["lat"], "lon": p["lon"]}
                                for p in survey}, "tiv_by_zone": s4["tiv_by_zone"], "book_tiv": s4["book_tiv"],
                   "tiv_by_zone_coords_only": accumulate(book + survey, use_geocoder=False, extra_zone=zb)[0]["tiv_by_zone"]}

    # ---- s5 broker stress file (1,000,000 rows, regenerated, not committed)
    base = [p for p in book if p["lat"] is not None]
    tz = Counter()
    rows = [BH]
    n = 0
    while n < 1_000_000:
        p = base[n % len(base)]
        mult = 1 + (n // len(base)) % 7 / 10
        q = dict(p, policy=f"BRK-{n + 1:07d}", bldg=int(p["bldg"] * mult), cnt=int(p["cnt"] * mult))
        rows.append(row(q))
        tz[z2[p["policy"]]] += tiv(q)
        n += 1
    w("book/broker_stress_1m.csv", csvtext(rows))
    TRUTH["s5"] = {"rows": 1_000_000, "tiv_by_zone": dict(tz), "book_tiv": sum(tz.values())}

    # ---- s6 the older vintage
    change = Counter()
    probes6 = {}
    for p in base:
        zo, _ = assign(p, iold, old)
        zn = z2[p["policy"]]
        change[f"{zo} -> {zn}"] += 1
        key = f"{zo} -> {zn}"
        if key not in probes6 and zo != zn:
            probes6[key] = p["policy"]
    tiv_old = Counter()
    for p in base:
        tiv_old[assign(p, iold, old)[0]] += tiv(p)
    TRUTH["s6"] = {"transitions": dict(change), "tiv_by_zone_2022": dict(tiv_old), "probes": probes6}

    # ---- s8 monthly refresh
    rng8 = random.Random(88)
    feb = [dict(p) for p in book]
    moved = rng8.sample([p for p in feb if p["lat"] is not None], 60)
    for p in moved:
        while True:
            x, y = round(rng8.uniform(*W[0::2]), 6), round(rng8.uniform(*W[1::2]), 6)
            if good_point(x, y):
                p["lon"], p["lat"] = x, y
                break
    for p in rng8.sample([p for p in feb if p not in moved], 50):
        p["bldg"] = int(p["bldg"] * 1.08)
    cancelled = set(p["policy"] for p in rng8.sample(feb, 30))
    feb = [p for p in feb if p["policy"] not in cancelled]
    k8 = 950001
    while k8 < 950041:
        x, y = round(rng8.uniform(*W[0::2]), 6), round(rng8.uniform(*W[1::2]), 6)
        if good_point(x, y):
            p = new_policy(k8, x, y)
            p["street_no"], p["street"] = rng8.randrange(10, 9999), rng8.choice(names)
            feb.append(p)
            k8 += 1
    w("book/pine_island_book_2026-02-28.csv", csvtext([BH] + [row(p) for p in feb]))
    s8, _ = accumulate(feb)
    s8c, _ = accumulate(feb, use_geocoder=False)
    TRUTH["s8"] = {"tiv_by_zone_coords_only": s8c["tiv_by_zone"], "located_tiv_coords_only": sum(s8c["tiv_by_zone"].values()),
                   "tiv_by_zone": s8["tiv_by_zone"], "book_tiv": s8["book_tiv"], "moved": len(moved), "new": 40, "cancelled": len(cancelled),
                   "tiv_changed": 50, "needing_zone_assignment": len(moved) + 40}

    # ---- s9 the inspection vendor's coordinate feed (first batch) and how far the street-range guesses were off
    rng9 = random.Random(99)
    checked = rng9.sample(addr_only, 120)
    wrong = 0
    rows9 = [["policy_no", "street_no", "street", "inspected_lat", "inspected_lon", "inspection_date"]]
    true_loc = {}
    for p in checked:
        gx0, gy0 = geocode(p["street_no"], p["street"])
        while True:
            dm, ang = rng9.uniform(30, 450), rng9.uniform(0, 2 * math.pi)
            x = round(gx0 + dm * math.cos(ang) / (111320 * math.cos(math.radians(gy0))), 6)
            y = round(gy0 + dm * math.sin(ang) / 110574, 6)
            if W[0] < x < W[2] and W[1] < y < W[3] and good_point(x, y):
                break
        true_loc[p["policy"]] = (x, y)
        rows9.append([p["policy"], p["street_no"], p["street"], f"{y:.6f}", f"{x:.6f}", f"2026-02-{rng9.randrange(2, 27):02d}"])
        gx, gy = geocode(p["street_no"], p["street"])
        if assign({"lat": gy, "lon": gx, "policy": "x"})[0] != assign({"lat": y, "lon": x, "policy": "x"})[0]:
            wrong += 1
    w("notes/inspection_coordinates_2026-02.csv", csvtext(rows9))
    mar = [dict(p) for p in feb]
    have = {p["policy"] for p in mar}
    for p in mar:
        if p["policy"] in true_loc:
            p["lon"], p["lat"] = true_loc[p["policy"]]
    still = sorted(p["policy"] for p in mar if p["lat"] is None)
    w("book/pine_island_book_2026-03-31.csv", csvtext([BH] + [row(p) for p in mar]))
    s9, z9 = accumulate(mar, use_geocoder=False)
    TRUTH["s9"] = {"geocoder_checked": len(checked), "geocoder_wrong_zone": wrong, "ungeocoded": still, "ungeocoded_count": len(still),
                   "tiv_by_zone": s9["tiv_by_zone"], "unlocated_tiv": sum(tiv(p) for p in mar if p["lat"] is None),
                   "checked_in_book": len([c for c in checked if c["policy"] in have])}

    # ---- s10 OED location export
    w("notes/oed_location_fields.csv", csvtext([
        ["field", "required", "type", "notes"],
        ["PortNumber", "yes", "text(20)", "our portfolio: PINE-ISLAND-HO"], ["AccNumber", "yes", "text(40)", "policy number"],
        ["LocNumber", "yes", "text(20)", "1 per policy (one location each)"], ["CountryCode", "yes", "ISO 3166 alpha-2", "US"],
        ["LocPerilsCovered", "yes", "OED peril codes, ';' separated", "WSS;OO1 (storm surge; flood without surge)"],
        ["LocCurrency", "yes", "ISO 4217", "USD"], ["Latitude", "for this submission", "decimal [-90,90]", "6 decimals"],
        ["Longitude", "for this submission", "decimal [-180,180]", "6 decimals"],
        ["OccupancyCode", "no", "OED occupancy code", "HO3 -> 1051 single-family; HO6 -> 1055 apartment/condo"],
        ["ConstructionCode", "no", "OED construction code", "frame -> 5050, elevated frame -> 5050, masonry -> 5100"],
        ["YearBuilt", "no", "integer", ""], ["BuildingTIV", "no", "number >= 0", ""], ["ContentsTIV", "no", "number >= 0", ""],
        ["LocDedType1Building", "no", "0 = amount, 2 = % of TIV", "percentage deductibles -> 2"],
        ["LocDed1Building", "no", "number >= 0", "amount, or the fraction (0.02 for 2%)"],
        ["FloodZone", "no", "text(20)", "our zone after the boundary rule"],
    ]))
    oed_rows = [p for p in mar if p["lat"] is not None]
    probe10 = {}
    for p in oed_rows[:3] + [q for q in oed_rows if q["ded"].endswith("%")][:2]:
        probe10[p["policy"]] = {"OccupancyCode": 1051 if p["product"] == "HO3" else 1055,
                                "ConstructionCode": 5100 if p["construction"] == "masonry" else 5050,
                                "LocDedType1Building": 2 if p["ded"].endswith("%") else 0,
                                "LocDed1Building": str(D(p["ded"][:-1]) / 100) if p["ded"].endswith("%") else p["ded"],
                                "FloodZone": z9[p["policy"]], "BuildingTIV": p["bldg"]}
    TRUTH["s10"] = {"rows": len(oed_rows), "probes": probe10, "building_tiv_total": sum(p["bldg"] for p in oed_rows),
                    "contents_tiv_total": sum(p["cnt"] for p in oed_rows)}
    bad = [["PortNumber", "AccNumber", "LocNumber", "CountryCode", "LocPerilsCovered", "LocCurrency", "Latitude", "Longitude", "BuildingTIV"],
           ["PINE-ISLAND-HO", "PI-000001", "1", "US", "WSS;OO1", "USD", "26.530000", "-82.080000", "350000"],
           ["PINE-ISLAND-HO", "PI-000002", "1", "USA", "WSS;OO1", "USD", "26.531000", "-82.081000", "250000"],
           ["PINE-ISLAND-HO", "PI-000003", "1", "US", "WSS;FLD", "USD", "26.532000", "-82.082000", "150000"],
           ["PINE-ISLAND-HO", "PI-000004", "1", "US", "WSS;OO1", "USD", "126.53", "-82.083000", "-5"],
           ["PINE-ISLAND-HO", "", "1", "US", "WSS;OO1", "", "26.534000", "-82.084000", "100000"]]
    w("oed_location_with_errors.csv", csvtext(bad), base=C)
    TRUTH["s10"]["bad_file_errors"] = {"row 3": "CountryCode USA", "row 4": "peril FLD", "row 5": "Latitude 126.53 / BuildingTIV -5",
                                       "row 6": "AccNumber and LocCurrency missing"}
    w("notes/README_pine_island.txt", """Pine Island book - what is where (my notes)

book/        policy extracts from the policy system (one location per policy). Older policies have no coordinates,
             only the street address.
hazard/      FIRM flood zones from Lee County GIS (2025 maps) cut to the south end of Pine Island where the book is.
boundaries/  Census places and counties.
geocoding/   street_ranges.csv: my own table of street segments with house-number ranges, from the policy system's
             addresses and the aerials. Interpolate along the segment by house number.
events/      Ian's best track (NHC HURDAT2) and my footprint rules.
""")

    T.mkdir(parents=True, exist_ok=True)
    (T / "accumulate.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n")


if __name__ == "__main__":
    main()
