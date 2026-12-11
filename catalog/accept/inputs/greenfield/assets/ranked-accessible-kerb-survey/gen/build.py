#!/usr/bin/env python3
"""kerbside asset generator (stdlib only, seeded, deterministic).

Writes Priya's `kerbs/` folder into samples/, the check-only inputs into check_inputs/ and the answers into
truth/truth.json. Run from the assets folder:   python3 -I gen/build.py

The fictional borough, its streets, crossings and surveyors are invented. Coordinates are British National Grid
(EPSG:27700) metres in a 2.6 km square (TQ 34 72); WGS84 copies are made with the same 7-parameter Helmert +
Transverse Mercator transform the product is told to use (gen/geo_jpeg.py), so checks compare within 2 m.

Every number in truth/ is computed here with reference implementations of the rules Priya states in the idea file
(`parse_upstand_v1`, `is_approx`, `reconcile`, `score_crossing`, `match_previous`, ...), applied to the records as
they were written to the files (rounded coordinates, typed strings), never to the generator's hidden true values.
"""
import json
import math
import os
import random
import sqlite3
import struct
import sys
from datetime import datetime, timedelta, timezone

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo_jpeg as geo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(ROOT, "samples", "kerbs")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
UTC = timezone.utc
TRUTH = {}
FEMI, ZOFIA, LEAD = "Femi Adeyemi", "Zofia Kowalczyk", "Marcus Hale"
DEV = {"T03": "QF-T03 (Samsung Galaxy Tab Active5)", "T07": "QF-T07 (Samsung Galaxy Tab Active3)"}
SURV = {"T03": FEMI, "T07": ZOFIA}


def wfile(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if mode == "wb":
        with open(path, "wb") as f:
            f.write(data)
    else:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(data)


def r1(x):
    return round(x + 0.0, 1)


# ================================================================================================ the borough
STREET_NAMES = [
    ("Cranmer Rise", "Unclassified", "N"), ("Hollins Way", "B road", "Y"), ("Bexwell Road", "A road", "Y"),
    ("Tannery Lane", "Unclassified", "N"), ("St Olave's Grove", "Unclassified", "N"),
    ("Marlowe Street", "C road", "Y"), ("Kingsdown Avenue", "B road", "N"), ("Fennell Road", "Unclassified", "N"),
    ("Brockway Close", "Unclassified", "N"), ("Larch Hill", "C road", "Y"), ("Whitcombe Street", "A road", "Y"),
    ("Ashgrove Road", "Unclassified", "N"), ("Pellow Terrace", "Unclassified", "N"),
    ("Danesfield Road", "B road", "Y"), ("Orchard Parade", "C road", "N"), ("Ravensbury Avenue", "Unclassified", "N"),
    ("Gossage Road", "Unclassified", "N"), ("Quarry Mews", "Unclassified", "N"),
]
LOCALITIES = ["Alder Vale", "Hythe Green", "Southmere", "Alder Vale", "Hythe Green", "Southmere"]


def make_streets(rng):
    out = []
    for i, (name, cls, bus) in enumerate(STREET_NAMES):
        e0 = 534120 + (i % 4) * 610 + rng.randint(-40, 40)
        n0 = 172140 + (i // 4) * 520 + rng.randint(-40, 40)
        bearing = math.radians(rng.choice([18, 27, 64, 81, 103, 118, 142, 157]) + rng.randint(-6, 6))
        length = rng.randint(430, 520)
        width = {"A road": 10.4, "B road": 9.2, "C road": 8.0}.get(cls, 7.2) + rng.randint(-4, 4) / 10
        out.append({"usrn": str(22710400 + i * 37 + rng.randint(0, 9)), "name": name, "locality": LOCALITIES[i % 6],
                    "road_class": cls, "bus_route": bus, "e0": e0, "n0": n0, "dx": math.sin(bearing),
                    "dy": math.cos(bearing), "length": length, "width": width})
    return out


def streets_csv(streets):
    lines = ["usrn,street_name,locality,road_class,bus_route,width_m,geometry_wkt"]
    for s in streets:
        e1, n1 = s["e0"] + s["dx"] * s["length"], s["n0"] + s["dy"] * s["length"]
        name = f'"{s["name"]}"' if "'" in s["name"] else s["name"]
        lines.append(f'{s["usrn"]},{name},{s["locality"]},{s["road_class"]},{s["bus_route"]},{s["width"]:.1f},'
                     f'"LINESTRING ({s["e0"]:.1f} {s["n0"]:.1f}, {e1:.1f} {n1:.1f})"')
    return "\r\n".join(lines) + "\r\n"


def crossing_geom(st, t, rng, jitter=0.35):
    ce, cn = st["e0"] + st["dx"] * t, st["n0"] + st["dy"] * t
    ne, nn = st["dy"], -st["dx"]          # normal (right of direction of travel)
    hw = st["width"] / 2 + 0.25           # approach point just behind the kerb face
    a = (ce - ne * hw + rng.gauss(0, jitter), cn - nn * hw + rng.gauss(0, jitter))
    b = (ce + ne * hw + rng.gauss(0, jitter), cn + nn * hw + rng.gauss(0, jitter))
    return (ce, cn), a, b


def uuid4(rng):
    return "{%08x-%04x-4%03x-%04x-%012x}" % (rng.getrandbits(32), rng.getrandbits(16), rng.getrandbits(12),
                                              0x8000 | rng.getrandbits(14), rng.getrandbits(48))


# ------------------------------------------------------------------------------------------------ time (London)
def last_sunday(y, m):
    d = datetime(y, m + 1, 1) - timedelta(days=1)
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return d


def london_offset(dt_utc):
    y = dt_utc.year
    a = last_sunday(y, 3).replace(hour=1, tzinfo=UTC)
    b = last_sunday(y, 10).replace(hour=1, tzinfo=UTC)
    return timedelta(hours=1) if a <= dt_utc < b else timedelta(0)


def local_str(dt_utc):
    return (dt_utc + london_offset(dt_utc)).strftime("%Y-%m-%dT%H:%M:%S")


def utc_str(dt_utc):
    return dt_utc.strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (dt_utc.microsecond // 1000)


def iso_z(dt_utc):
    return dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")


# ================================================================================================ records
TACT = ["yes"] * 6 + ["no"] * 2 + ["partial", "damaged"]
SURF = ["asphalt"] * 4 + ["block_paving"] * 3 + ["concrete_flags"] * 2 + ["asphalt_cracked"]
CONF = ["M"] * 14 + ["P", "P", "V"]


def rand_upstand(rng):
    if rng.random() < 0.55:
        return float(rng.choice([0, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6]))
    return float(rng.choice([7, 8, 8, 9, 10, 11, 12, 13, 14, 15, 17, 19, 22, 25]))


def new_rec(rng, ref, st, side, pos, dev, when, **kw):
    r = {"uuid": uuid4(rng), "ref": ref, "usrn": st["usrn"], "side": side, "E": pos[0], "N": pos[1],
         "mm": rand_upstand(rng), "grad": r1(rng.uniform(1.8, 10.5)), "tactile": rng.choice(TACT),
         "surface": rng.choice(SURF), "conf": rng.choice(CONF), "status": "approved", "dev": dev,
         "surveyor": SURV[dev], "observed": when, "edited": when + timedelta(seconds=rng.randint(40, 300)),
         "notes": "", "photos": [], "Z": None}
    r.update(kw)
    return r


def week_crossings(rng, streets, refs_by_street, dev_for, day0, per_day=5, t0=55, step=82):
    """Two approaches per crossing; returns list of records (A then B) in survey order."""
    recs, k = [], 0
    for si, refs in refs_by_street:
        st = streets[si]
        positions = [t0 + j * step + rng.randint(-8, 8) for j in range(len(refs))]
        for ref, t in zip(refs, positions):
            dev = dev_for(ref)
            day = day0 + timedelta(days=k // per_day)
            when = day + timedelta(hours=9, minutes=25 + (k % per_day) * 52 + rng.randint(0, 20),
                                   seconds=rng.randint(0, 59))
            centre, a, b = crossing_geom(st, t, rng)
            ra = new_rec(rng, ref, st, "A", a, dev, when)
            rb = new_rec(rng, ref, st, "B", b, dev, when + timedelta(seconds=rng.randint(130, 260)))
            ra["centre"] = rb["centre"] = centre
            ra["t"] = rb["t"] = t
            ra["street_idx"] = rb["street_idx"] = si
            recs += [ra, rb]
            k += 1
    return recs


def find(recs, ref, side):
    for r in recs:
        if r["ref"] == ref and r["side"] == side:
            return r
    raise KeyError((ref, side))


# ================================================================================================ writers
def gj_feature(props, coords):
    geom = "null" if coords is None else \
        '{ "type": "Point", "coordinates": [ %.7f, %.7f ] }' % coords
    return '{ "type": "Feature", "properties": %s, "geometry": %s }' % (
        json.dumps(props, ensure_ascii=False, separators=(", ", ": ")), geom)


def geojson_text(feats, name="kerb_approaches"):
    return ('{\n"type": "FeatureCollection",\n"name": "%s",\n'
            '"crs": { "type": "name", "properties": { "name": "urn:ogc:def:crs:OGC:1.3:CRS84" } },\n'
            '"features": [\n' % name + ",\n".join(feats) + "\n]\n}\n")


def lonlat_of(r):
    lon, lat = geo.bng_to_wgs84(r["E"], r["N"])
    return (round(lon, 7), round(lat, 7))


def write_geojson_v2(path, recs):
    feats, rows = [], []
    for i, r in enumerate(recs, 1):
        coords = None if r.get("null_geom") else lonlat_of(r)
        p = {"fid": i, "uuid": r["uuid"], "crossing_ref": r["ref"], "usrn": r["usrn"], "side": r["side"],
             "upstand_mm": r["mm"], "gradient_pct": r["grad"], "tactile": r["tactile"], "surface": r["surface"],
             "confidence": r["conf"] or None, "surveyor": r["surveyor"], "device_id": "QF-" + r["dev"],
             "observed_at": local_str(r["observed"]), "notes": r["notes"] or None,
             "photo": r["photos"][0] if r["photos"] else None}
        feats.append(gj_feature(p, coords))
        rows.append(("geojson_v2", p, coords))
    wfile(path, geojson_text(feats))
    return rows


def write_geojson_v1(path, recs):
    feats, rows = [], []
    for i, r in enumerate(recs, 1):
        coords = lonlat_of(r)
        p = {"fid": i, "uuid": r["uuid"], "crossing_ref": r["ref"], "usrn": r["usrn"], "side": r["side"],
             "upstand": r["typed"], "gradient": r["grad_typed"], "tactile": r["tactile"], "surface": r["surface"],
             "surveyor": r["surveyor"], "device_id": "QF-" + r["dev"],
             "observed_at": local_str(r["observed"]), "notes": r["notes"] or None}
        feats.append(gj_feature(p, coords))
        rows.append(("geojson_v1", p, coords))
    wfile(path, geojson_text(feats))
    return rows


WKT_27700 = ('PROJCS["OSGB36 / British National Grid",GEOGCS["OSGB36",DATUM["Ordnance_Survey_of_Great_Britain_1936",'
             'SPHEROID["Airy 1830",6377563.396,299.3249646,AUTHORITY["EPSG","7001"]],'
             'TOWGS84[446.448,-125.157,542.06,0.15,0.247,0.842,-20.489],AUTHORITY["EPSG","6277"]],'
             'PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,'
             'AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4277"]],PROJECTION["Transverse_Mercator"],'
             'PARAMETER["latitude_of_origin",49],PARAMETER["central_meridian",-2],'
             'PARAMETER["scale_factor",0.9996012717],PARAMETER["false_easting",400000],'
             'PARAMETER["false_northing",-100000],UNIT["metre",1,AUTHORITY["EPSG","9001"]],'
             'AXIS["Easting",EAST],AXIS["Northing",NORTH],AUTHORITY["EPSG","27700"]]')
WKT_4326 = ('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],'
            'AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],'
            'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AXIS["Latitude",NORTH],'
            'AXIS["Longitude",EAST],AUTHORITY["EPSG","4326"]]')


def gp_blob(E, N, Z=None, envelope=False, empty=False):
    flags = 0x01 | ((1 if envelope else 0) << 1) | (0x10 if empty else 0)
    out = b"GP" + bytes([0, flags]) + struct.pack("<i", 27700)
    if envelope and not empty:
        out += struct.pack("<4d", E, E, N, N)
    if empty:
        return out + struct.pack("<BIdd", 1, 1, float("nan"), float("nan"))
    if Z is not None:
        return out + struct.pack("<BIddd", 1, 1001, E, N, Z)
    return out + struct.pack("<BIdd", 1, 1, E, N)


def write_gpkg(path, recs, variant, stamp, attachments=(), dup_rows=()):
    """variant: 'env' (QGIS-written, XY envelope) or 'z' (QField with external GNSS: PointZ, no envelope)."""
    if os.path.exists(path):
        os.remove(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db = sqlite3.connect(path)
    c = db.cursor()
    c.execute("PRAGMA application_id = 1196444487")
    c.execute("PRAGMA user_version = 10300")
    c.execute("PRAGMA page_size = 4096")
    c.execute("""CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER NOT NULL PRIMARY KEY,
        organization TEXT NOT NULL, organization_coordsys_id INTEGER NOT NULL, definition TEXT NOT NULL,
        description TEXT)""")
    c.executemany("INSERT INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)", [
        ("Undefined cartesian SRS", -1, "NONE", -1, "undefined", "undefined cartesian coordinate reference system"),
        ("Undefined geographic SRS", 0, "NONE", 0, "undefined", "undefined geographic coordinate reference system"),
        ("WGS 84 geodetic", 4326, "EPSG", 4326, WKT_4326, "longitude/latitude coordinates in decimal degrees on "
         "the WGS 84 spheroid"),
        ("OSGB36 / British National Grid", 27700, "EPSG", 27700, WKT_27700, None)])
    c.execute("""CREATE TABLE gpkg_contents (table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL,
        identifier TEXT UNIQUE, description TEXT DEFAULT '', last_change DATETIME NOT NULL DEFAULT
        (strftime('%Y-%m-%dT%H:%M:%fZ','now')), min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE,
        srs_id INTEGER, CONSTRAINT fk_gc_r_srs_id FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys(srs_id))""")
    c.execute("""CREATE TABLE gpkg_geometry_columns (table_name TEXT NOT NULL, column_name TEXT NOT NULL,
        geometry_type_name TEXT NOT NULL, srs_id INTEGER NOT NULL, z TINYINT NOT NULL, m TINYINT NOT NULL,
        CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name),
        CONSTRAINT uk_gc_table_name UNIQUE (table_name),
        CONSTRAINT fk_gc_tn FOREIGN KEY (table_name) REFERENCES gpkg_contents(table_name),
        CONSTRAINT fk_gc_srs FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys (srs_id))""")
    c.execute("CREATE TABLE gpkg_ogr_contents(table_name TEXT NOT NULL PRIMARY KEY,feature_count INTEGER DEFAULT NULL)")
    c.execute("""CREATE TABLE "kerb_approaches" ( "fid" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, "geom" POINT,
        "uuid" TEXT(38), "crossing_ref" TEXT(10), "usrn" TEXT(8), "side" TEXT(1), "upstand_mm" REAL,
        "gradient_pct" REAL, "tactile" TEXT(10), "surface" TEXT(20), "confidence" TEXT(1), "review_status" TEXT(10),
        "surveyor" TEXT(40), "device_id" TEXT(10), "observed_at" DATETIME, "last_edited" DATETIME, "notes" TEXT)""")
    c.execute("""CREATE TABLE "attachments" ( "fid" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
        "approach_uuid" TEXT(38), "path" TEXT, "taken_at" DATETIME, "description" TEXT)""")
    rows_out = []
    seq = list(recs)
    for extra in dup_rows:                 # same feature written twice (double sync), different fid
        seq.insert(extra[0], extra[1])
    xs, ys = [], []
    for r in seq:
        empty = bool(r.get("empty_geom"))
        z = r["Z"] if variant == "z" else None
        blob = gp_blob(r["E"], r["N"], z, envelope=(variant == "env"), empty=empty)
        vals = (blob, r["uuid"], r["ref"], r["usrn"], r["side"], r["mm"], r["grad"], r["tactile"], r["surface"],
                r["conf"] or None, r["status"], r["surveyor"], "QF-" + r["dev"], utc_str(r["observed"]),
                utc_str(r["edited"]), r["notes"] or None)
        c.execute('INSERT INTO kerb_approaches (geom, uuid, crossing_ref, usrn, side, upstand_mm, gradient_pct, '
                  'tactile, surface, confidence, review_status, surveyor, device_id, observed_at, last_edited, '
                  'notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', vals)
        if not empty:
            xs.append(r["E"])
            ys.append(r["N"])
        p = dict(zip(["uuid", "crossing_ref", "usrn", "side", "upstand_mm", "gradient_pct", "tactile", "surface",
                      "confidence", "review_status", "surveyor", "device_id", "observed_at", "last_edited",
                      "notes"], vals[1:]))
        rows_out.append(("gpkg", p, None if empty else (round(r["E"], 3), round(r["N"], 3))))
    for a in attachments:
        c.execute("INSERT INTO attachments (approach_uuid, path, taken_at, description) VALUES (?,?,?,?)", a)
    c.execute("INSERT INTO gpkg_contents VALUES (?,?,?,?,?,?,?,?,?,?)",
              ("kerb_approaches", "features", "kerb_approaches", "", stamp, min(xs), min(ys), max(xs), max(ys), 27700))
    c.execute("INSERT INTO gpkg_contents VALUES (?,?,?,?,?,?,?,?,?,?)",
              ("attachments", "attributes", "attachments", "", stamp, None, None, None, None, None))
    c.execute("INSERT INTO gpkg_geometry_columns VALUES (?,?,?,?,?,?)",
              ("kerb_approaches", "geom", "POINT", 27700, 1 if variant == "z" else 0, 0))
    c.execute("INSERT INTO gpkg_ogr_contents VALUES (?,?)", ("kerb_approaches", len(seq)))
    c.execute("INSERT INTO gpkg_ogr_contents VALUES (?,?)", ("attachments", len(attachments)))
    db.commit()
    c.execute("VACUUM")
    db.close()
    return rows_out, [{"approach_uuid": a[0], "path": a[1]} for a in attachments]


# ================================================================================================ photos
FONT = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000", "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001", "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", " ": "00000 00000 00000 00000 00000 00000 00000",
}
PW, PH = 512, 384


class Img:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(self.w, int(x1)), min(self.h, int(y1))
        row = bytes(col) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, col):
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            half = rx * math.sqrt(1 - dy * dy)
            self.rect(cx - half, y, cx + half + 1, y + 1, col)

    def text(self, x, y, s, scale, col):
        for ch in s:
            rows = FONT[ch].split()
            for j, row in enumerate(rows):
                for i, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + i * scale, y + j * scale, x + (i + 1) * scale, y + (j + 1) * scale, col)
            x += 6 * scale

    def noise(self, rng, amp):
        p = self.px
        for i in range(len(p)):
            v = p[i] + rng.randint(-amp, amp)
            p[i] = 0 if v < 0 else 255 if v > 255 else v


def draw_photo(rng, spec):
    """A kerb photo: brick frontage, footway, kerb, carriageway; optional tactile paving, parked car (with a
    number plate) and a passer-by. Returns (Img, boxes) where boxes are the plate / face rectangles."""
    im = Img(PW, PH)
    sky = (178 + rng.randint(-8, 8), 192, 206)
    im.rect(0, 0, PW, 40, sky)
    brick = (148 + rng.randint(-12, 12), 82 + rng.randint(-8, 8), 62)
    im.rect(0, 40, PW, 150, brick)
    for y in range(44, 150, 9):
        im.rect(0, y, PW, y + 1, (196, 188, 172))
    for x in range(30, PW, 120):
        im.rect(x, 62, x + 52, 128, (60, 72, 84))
        im.rect(x + 25, 62, x + 27, 128, (220, 220, 214))
    im.rect(0, 150, PW, 236, (176, 174, 168))
    for x in range(0, PW, 46):
        im.rect(x, 150, x + 1, 236, (150, 148, 142))
    im.rect(0, 193, PW, 194, (150, 148, 142))
    if spec.get("tactile"):
        col = (178, 62, 52) if spec["tactile"] == "red" else (204, 182, 120)
        im.rect(170, 182, 350, 236, col)
        for y in range(188, 234, 9):
            for x in range(176, 348, 9):
                im.ellipse(x, y, 2.5, 2.2, tuple(max(0, v - 34) for v in col))
    im.rect(0, 236, PW, 248, (206, 204, 196))
    im.rect(0, 248, PW, PH, (74, 76, 80))
    im.rect(0, 330, PW, 334, (232, 226, 120))
    boxes = []
    if spec.get("car"):
        cx = spec["car"]
        body = rng.choice([(36, 52, 98), (150, 150, 156), (120, 24, 30), (22, 24, 28)])
        im.rect(cx - 150, 262, cx + 150, 352, body)
        im.rect(cx - 100, 222, cx + 92, 266, tuple(min(255, v + 30) for v in body))
        im.rect(cx - 88, 228, cx + 80, 260, (96, 120, 140))
        im.ellipse(cx - 100, 352, 26, 26, (20, 20, 22))
        im.ellipse(cx + 100, 352, 26, 26, (20, 20, 22))
        pw, ph = 160, 32
        px0, py0 = cx - pw // 2, 300
        im.rect(px0, py0, px0 + pw, py0 + ph, (236, 196, 32) if spec.get("rear", True) else (238, 238, 232))
        im.text(px0 + 7, py0 + 6, spec["plate"], 3, (16, 16, 18))
        boxes.append(("number plate", px0 - 5, py0 - 5, pw + 10, ph + 10))
    if spec.get("person"):
        hx = spec["person"]
        im.rect(hx - 26, 130, hx + 26, 236, rng.choice([(40, 60, 90), (90, 40, 40), (50, 70, 50)]))
        im.ellipse(hx, 104, 21, 27, (196, 150, 118))
        im.rect(hx - 21, 76, hx + 21, 90, (40, 30, 26))
        im.ellipse(hx - 8, 100, 3, 2, (30, 26, 24))
        im.ellipse(hx + 8, 100, 3, 2, (30, 26, 24))
        im.rect(hx - 7, 116, hx + 7, 119, (120, 60, 60))
        boxes.append(("face", hx - 27, 72, 54, 64))
    im.noise(rng, 2)
    return im, boxes


# ================================================================================================ reference rules
def parse_upstand_v1(typed):
    """Old form (v1, tablet T07 until wk14): text as typed. Rules from the S2/S3 asks:
    blank, 'n/m', '?' -> unknown; 'flush' -> 0; leading '~' or 'c.' -> approximate; trailing 'mm' or 'cm' is the
    unit; no unit means cm (the v1 label said '(cm)'); comma is a decimal point. mm rounded to 0.1."""
    s = (typed or "").strip().lower()
    approx = False
    if s in ("", "n/m", "?", "nm"):
        return None, False
    for p in ("~", "c."):
        if s.startswith(p):
            approx, s = True, s[len(p):].strip()
    if s == "flush":
        return 0.0, approx
    unit = "cm"
    if s.endswith("mm"):
        unit, s = "mm", s[:-2].strip()
    elif s.endswith("cm"):
        s = s[:-2].strip()
    v = float(s.replace(",", "."))
    return round(v * (10 if unit == "cm" else 1), 1), approx


def parse_gradient_v1(typed):
    s = (typed or "").strip()
    if not s:
        return None
    if s.startswith("1:"):
        return round(100 / float(s[2:]), 2)
    return float(s.rstrip("%").strip().replace(",", "."))


def normalise(fmt, p, coords, fname):
    """One file row -> observation dict (what the product should hold)."""
    o = {"uuid": p["uuid"], "ref": p["crossing_ref"], "usrn": p["usrn"], "side": p["side"] or "",
         "tactile": p["tactile"], "surface": p["surface"], "surveyor": p["surveyor"], "device": p["device_id"],
         "file": fname, "fmt": fmt, "status": "approved", "photos": [], "geom_ok": coords is not None}
    if fmt == "geojson_v1":
        o["mm"], o["approx_typed"] = parse_upstand_v1(p["upstand"])
        o["typed"] = p["upstand"]
        o["grad"] = parse_gradient_v1(p["gradient"])
        o["conf"] = None
        o["form"] = "v1"
    else:
        o["mm"] = None if p["upstand_mm"] is None else round(float(p["upstand_mm"]), 1)
        o["typed"] = None
        o["approx_typed"] = False
        o["grad"] = p["gradient_pct"]
        o["conf"] = p["confidence"]
        o["form"] = "v2"
    if fmt == "gpkg":
        o["status"] = p["review_status"]
        o["observed"] = p["observed_at"][:19] + "Z"
        o["edited"] = p["last_edited"][:19] + "Z"
        o["content"] = json.dumps({k: v for k, v in p.items()}, sort_keys=True) + json.dumps(coords)
        if coords:
            o["E"], o["N"] = coords
            o["lon"], o["lat"] = geo.bng_to_wgs84(*coords)
    else:
        local = datetime.strptime(p["observed_at"], "%Y-%m-%dT%H:%M:%S")
        # London local -> UTC (no ambiguous hour occurs in the files)
        guess = local.replace(tzinfo=UTC)
        utc = guess - london_offset(guess - timedelta(hours=1))
        o["observed"] = iso_z(utc)
        o["edited"] = o["observed"]
        o["content"] = json.dumps(p, sort_keys=True) + json.dumps(coords)
        if coords:
            o["lon"], o["lat"] = coords
            o["E"], o["N"] = geo.wgs84_to_bng(*coords)
    return o


def is_approx(o, blank_rule=True):
    """S3: approximate if confidence P or V, or typed with '~'/'c.'; (rule) v2 blank confidence = approximate.
    v1 records have no confidence field: measured unless typed with '~'."""
    if o["approx_typed"]:
        return True
    if o["form"] == "v1":
        return False
    if o["conf"] in ("P", "V"):
        return True
    return blank_rule and not o["conf"]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def load(rowsets):
    """rowsets: list of (fname, rows). Returns obs list (geometry-less rows dropped) and skip list."""
    obs, skipped = [], []
    for fname, rows in rowsets:
        for fmt, p, coords in rows:
            o = normalise(fmt, p, coords, fname)
            if not o["geom_ok"]:
                skipped.append((fname, o["ref"], o["side"]))
                continue
            obs.append(o)
    return obs, skipped


def dedupe(obs):
    """S6: same uuid + same content (fid ignored) = exact duplicate, dropped. Same uuid, different content =
    revisions: the latest last_edited is current, the others are history."""
    by = {}
    order = []
    for o in obs:
        if o["uuid"] not in by:
            by[o["uuid"]] = []
            order.append(o["uuid"])
        by[o["uuid"]].append(o)
    cur, dups, revised = [], 0, []
    for u in order:
        grp = by[u]
        uniq = {}
        for o in grp:
            if o["content"] in uniq:
                dups += 1
            else:
                uniq[o["content"]] = o
        vers = sorted(uniq.values(), key=lambda o: o["edited"])
        c = dict(vers[-1])
        c["history"] = vers[:-1]
        if len(vers) > 1:
            revised.append((c["ref"], c["side"]))
        cur.append(c)
    return cur, dups, revised


def infer_sides(obs):
    """S4 (rule): a blank side takes the other letter when the crossing's other approach is labelled."""
    by = {}
    for o in obs:
        by.setdefault(o["ref"], []).append(o)
    for ref, grp in by.items():
        blanks = [o for o in grp if not o["side"]]
        letters = {o["side"] for o in grp if o["side"]}
        if blanks and len(letters) == 1:
            other = "B" if letters == {"A"} else "A"
            for o in blanks:
                o["side"] = other
                o["side_inferred"] = True
    return obs


def reconcile(obs, approval=True):
    """Crossings: {ref: {...}}. S4: one approach per side letter; same letter twice more than 3 m apart = side
    conflict. S8: only approved records count (GeoJSON weeks predate approval = approved); approved values of one
    approach differing by more than 10 mm = contradiction (all kept); otherwise the latest approved is current."""
    by = {}
    for o in obs:
        by.setdefault(o["ref"], []).append(o)
    out = {}
    for ref, grp in sorted(by.items()):
        cx = {"ref": ref, "usrn": grp[0]["usrn"], "sides": {}, "reasons": [], "side_conflict": False}
        for side in ("A", "B"):
            recs = [o for o in grp if o["side"] == side]
            if not recs:
                continue
            pts = [(o["E"], o["N"]) for o in recs]
            if any(dist(p, q) > 3.0 for p in pts for q in pts):
                cx["side_conflict"] = True
            ok = [o for o in recs if (o["status"] == "approved" or not approval)]
            ok.sort(key=lambda o: o["observed"])
            ap = {"records": recs, "approved": ok, "current": ok[-1] if ok else None, "conflict": False}
            known = [o["mm"] for o in ok if o["mm"] is not None]
            if known and max(known) - min(known) > 10.0 + 1e-9:
                ap["conflict"] = True
            cx["sides"][side] = ap
        out[ref] = cx
    return out


def midpoint(cx):
    pts = []
    for side, ap in cx["sides"].items():
        for o in ap["records"]:
            pts.append((o["E"], o["N"]))
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


# ================================================================================================ build
def build():
    rng = random.Random(27700)
    streets = make_streets(rng)
    by_usrn = {s["usrn"]: s for s in streets}
    wfile(os.path.join(K, "streets.csv"), streets_csv(streets[:16]))   # 16 and 17 are outside the survey area
    rows = {}   # file key -> rows as written

    # ---------------------------------------------------------------- wk12 (T03, GeoJSON v2, 16-20 March, GMT)
    refs = [f"DK-{n:04d}" for n in range(201, 220)]
    wk12 = week_crossings(rng, streets, [(0, refs[0:5]), (1, refs[5:10]), (2, refs[10:15]), (3, refs[15:19])],
                          lambda r: "T03", datetime(2026, 3, 16, tzinfo=UTC), per_day=4)
    wk12 = [r for r in wk12 if not (r["ref"] == "DK-0212" and r["side"] == "B")]   # far side not surveyed
    find(wk12, "DK-0212", "A")["notes"] = "far side blocked by skip, come back"
    find(wk12, "DK-0219", "A")["null_geom"] = True                                    # saved without a GPS fix
    find(wk12, "DK-0219", "A")["notes"] = "no fix under the railway bridge"
    find(wk12, "DK-0215", "A")["usrn"] = "22799910"                                   # USRN typo on one side
    find(wk12, "DK-0215", "B")["usrn"] = "22799910"
    rows["wk12"] = write_geojson_v2(os.path.join(K, "exports", "survey_wk12.geojson"), wk12)

    # ---------------------------------------------------------------- wk13 T03 (v2) and T07 (v1), 23-27 March
    refs = [f"DK-{n:04d}" for n in range(220, 232)]
    wk13a = week_crossings(rng, streets, [(4, refs[0:6]), (5, refs[6:12])], lambda r: "T03",
                           datetime(2026, 3, 23, tzinfo=UTC))
    for ref, side, mm, conf in [("DK-0221", "A", 6.0, "M"), ("DK-0221", "B", 2.0, "M"), ("DK-0222", "A", 9.0, None),
                                ("DK-0222", "B", 4.0, "M"), ("DK-0224", "A", None, "M"), ("DK-0224", "B", 3.0, "M"),
                                ("DK-0225", "A", 2.0, "M"), ("DK-0225", "B", 11.0, "P"), ("DK-0227", "A", 6.5, "M"),
                                ("DK-0230", "A", 14.0, "M"), ("DK-0230", "B", 12.0, "M"), ("DK-0231", "A", 7.0, "V")]:
        r = find(wk13a, ref, side)
        r["mm"], r["conf"] = mm, conf
    find(wk13a, "DK-0224", "A")["notes"] = "gauge flat battery"
    for r in wk13a:
        if r["ref"] not in ("DK-0222", "DK-0225", "DK-0231") and r["conf"] != "M" and r["conf"] is not None:
            r["conf"] = "M"
    rows["wk13_T03"] = write_geojson_v2(os.path.join(K, "exports", "survey_wk13_T03.geojson"), wk13a)

    refs = [f"DK-{n:04d}" for n in range(232, 244)]
    wk13b = week_crossings(rng, streets, [(6, refs[0:6]), (7, refs[6:12])], lambda r: "T07",
                           datetime(2026, 3, 23, tzinfo=UTC))
    for r in wk13b:
        mm = r["mm"]
        r["typed"] = rng.choice([f"{mm / 10:g}", f"{mm / 10:g}".replace(".", ","), f"{mm:g}mm", f"{mm / 10:g} cm"]) \
            if mm else rng.choice(["flush", "0"])
        g = r["grad"]
        r["grad_typed"] = rng.choice([f"{g:g}", f"{g:g}%", f"{g:g} %"])
    special = {("DK-0233", "A"): "1,2", ("DK-0233", "B"): "0.3", ("DK-0235", "A"): "0.2", ("DK-0235", "B"): "0.6",
               ("DK-0236", "A"): "flush", ("DK-0236", "B"): "0.4", ("DK-0238", "A"): "0.3", ("DK-0238", "B"): "",
               ("DK-0240", "A"): "15mm", ("DK-0240", "B"): "0,9", ("DK-0241", "A"): "~1.5", ("DK-0241", "B"): "0.4",
               ("DK-0243", "A"): "c. 2", ("DK-0243", "B"): "0.65"}
    for (ref, side), typed in special.items():
        find(wk13b, ref, side)["typed"] = typed
    find(wk13b, "DK-0238", "B")["notes"] = "parked van on the kerb, could not measure"
    find(wk13b, "DK-0241", "A")["notes"] = "estimated, lorry unloading"
    for ref, side, g in [("DK-0234", "A", "1:12"), ("DK-0237", "B", "1:10"), ("DK-0239", "A", "1:15"),
                         ("DK-0242", "B", "")]:
        find(wk13b, ref, side)["grad_typed"] = g
    rows["wk13_T07"] = write_geojson_v1(os.path.join(K, "exports", "survey_wk13_T07.geojson"), wk13b)

    # ---------------------------------------------------------------- wk14 (both tablets, v2, 30 Mar - 3 Apr, BST)
    refs = [f"DK-{n:04d}" for n in range(244, 254)]
    wk14 = week_crossings(rng, streets, [(8, refs[0:5]), (9, refs[5:10])],
                          lambda r: "T03" if int(r[3:]) % 2 == 0 else "T07", datetime(2026, 3, 30, tzinfo=UTC))
    a, b = find(wk14, "DK-0247", "A"), find(wk14, "DK-0247", "B")
    a.update(mm=3.0, tactile="yes", surface="block_paving", grad=4.1, conf="M")
    b.update(mm=14.0, tactile="no", surface="asphalt_cracked", grad=9.6, conf="M")
    b["notes"] = "no tactile this side, kerb face chipped"
    find(wk14, "DK-0250", "B")["notes"] = "far side"
    find(wk14, "DK-0250", "B")["side"] = "A"                       # both approaches labelled A
    find(wk14, "DK-0252", "A")["side"] = ""                        # side left blank, partner is B
    for r in wk14:
        if r["ref"] in ("DK-0250", "DK-0252"):
            r["mm"] = r["mm"] if r["mm"] is not None else 3.0
    rows["wk14"] = write_geojson_v2(os.path.join(K, "exports", "survey_wk14.geojson"), wk14)

    # ---------------------------------------------------------------- wk15 GeoPackages (6-10 April, BST)
    photo_jobs = []    # (relative path under kerbs/qfield, spec, approach record or None)
    refs = [f"DK-{n:04d}" for n in range(254, 264)]
    wk15a = week_crossings(rng, streets, [(10, refs[0:5]), (11, refs[5:10])], lambda r: "T03",
                           datetime(2026, 4, 6, tzinfo=UTC))
    # DK-0260 / DK-0261: a new second crossing 6 m from the old one (island crossing split in 2025 works)
    st11 = streets[11]
    base_t = find(wk15a, "DK-0260", "A")["t"]
    for ref, t in (("DK-0260", base_t), ("DK-0261", base_t + 6.2)):
        centre, pa, pb = crossing_geom(st11, t, rng)
        for r, p in ((find(wk15a, ref, "A"), pa), (find(wk15a, ref, "B"), pb)):
            r["E"], r["N"], r["centre"], r["t"] = p[0], p[1], centre, t
    for ref, side, mm in [("DK-0254", "A", 7.0), ("DK-0255", "B", 5.0), ("DK-0256", "A", 8.0), ("DK-0257", "A", 4.0),
                          ("DK-0258", "B", 3.0)]:
        find(wk15a, ref, side).update(mm=mm, conf="M")
    find(wk15a, "DK-0259", "B")["empty_geom"] = True
    find(wk15a, "DK-0259", "B")["notes"] = "GPS lost, position to follow"
    find(wk15a, "DK-0263", "B")["status"] = "draft"
    refs = [f"DK-{n:04d}" for n in range(264, 274)]
    wk15b = week_crossings(rng, streets, [(12, refs[0:5]), (13, refs[5:10])], lambda r: "T07",
                           datetime(2026, 4, 6, tzinfo=UTC))
    for r in wk15b:
        r["Z"] = round(rng.uniform(31.0, 48.0), 3)
    for ref, side, mm in [("DK-0264", "A", 9.0), ("DK-0265", "A", 6.0), ("DK-0266", "B", 0.0)]:
        find(wk15b, ref, side).update(mm=mm, conf="M")
    att15a, att15b = [], []
    for ref, side, spec in [("DK-0256", "A", {"tactile": "red"}), ("DK-0256", "B", {"car": 330, "plate": "LK19 XRT"}),
                            ("DK-0255", "B", {}), ("DK-0261", "A", {"tactile": "buff"})]:
        r = find(wk15a, ref, side)
        name = "DCIM/kerb_%s.jpg" % (r["observed"] + london_offset(r["observed"])).strftime("%Y%m%d_%H%M%S")
        r["photos"].append(name)
        att15a.append((r["uuid"], name, utc_str(r["observed"] + timedelta(seconds=20)), None))
        photo_jobs.append((name, spec, r))
    r = find(wk15a, "DK-0256", "A")
    name2 = "DCIM/kerb_%s.jpg" % (r["observed"] + london_offset(r["observed"]) + timedelta(seconds=41)).strftime(
        "%Y%m%d_%H%M%S")
    r["photos"].append(name2)
    att15a.append((r["uuid"], name2, utc_str(r["observed"] + timedelta(seconds=41)), "close-up of upstand"))
    photo_jobs.append((name2, {"tactile": "red"}, r))
    for ref, side, spec in [("DK-0265", "A", {"person": 150}), ("DK-0268", "B", {})]:
        r = find(wk15b, ref, side)
        name = "DCIM/kerb_%s.jpg" % (r["observed"] + london_offset(r["observed"])).strftime("%Y%m%d_%H%M%S")
        r["photos"].append(name)
        att15b.append((r["uuid"], name, utc_str(r["observed"] + timedelta(seconds=20)), None))
        photo_jobs.append((name, spec, r))
    rows["T03_wk15"], atts_T03_15 = write_gpkg(os.path.join(K, "qfield", "T03_wk15.gpkg"), wk15a, "env",
                                               "2026-04-10T15:42:10.512Z", att15a)
    rows["T07_wk15"], atts_T07_15 = write_gpkg(os.path.join(K, "qfield", "T07_wk15.gpkg"), wk15b, "z",
                                               "2026-04-10T16:05:33.090Z", att15b)

    # ---------------------------------------------------------------- wk16 late syncs (13-17 April)
    refs = [f"DK-{n:04d}" for n in range(274, 290)]
    sync_a = week_crossings(rng, streets, [(14, refs[0:6])], lambda r: "T03", datetime(2026, 4, 13, tzinfo=UTC),
                            per_day=2, t0=40, step=55)
    sync_a2 = week_crossings(rng, streets, [(14, refs[6:8])], lambda r: "T03", datetime(2026, 4, 16, tzinfo=UTC),
                             per_day=2, t0=370, step=55)
    sync_new = week_crossings(rng, streets, [(15, refs[8:12])], lambda r: "T03", datetime(2026, 4, 16, tzinfo=UTC),
                              per_day=2, t0=40, step=60)
    sync_b = week_crossings(rng, streets, [(15, refs[12:16])], lambda r: "T07", datetime(2026, 4, 14, tzinfo=UTC),
                            per_day=2, t0=275, step=55)
    for r in sync_b:
        r["Z"] = round(rng.uniform(31.0, 48.0), 3)
    first = sync_a + sync_a2       # 8 crossings DK-0274..DK-0281, 16 records
    find(first, "DK-0277", "B")["mm"] = 9.0          # typo on the tablet, corrected before the second sync
    rows["sync_T03_0417"], _ = write_gpkg(os.path.join(K, "sync", "T03_2026-04-17.gpkg"), first, "env",
                                          "2026-04-17T17:20:04.331Z")
    second = []
    for r in first:
        if r["ref"] == "DK-0275":
            continue                                                  # lost after the tablet's project re-deploy
        c = dict(r)
        if (r["ref"], r["side"]) == ("DK-0277", "B"):
            c.update(mm=19.0, edited=datetime(2026, 4, 20, 8, 12, 40, tzinfo=UTC),
                     notes="re-read gauge, was 9 (typo)")
        if (r["ref"], r["side"]) == ("DK-0279", "A"):
            c.update(tactile="damaged", edited=datetime(2026, 4, 20, 8, 15, 2, tzinfo=UTC),
                     notes="two blister slabs cracked")
        second.append(c)
    second += sync_new
    rows["sync_T03_0421"], _ = write_gpkg(os.path.join(K, "sync", "T03_2026-04-21.gpkg"), second, "env",
                                          "2026-04-21T08:31:47.905Z")
    rows["sync_T07_0422"], _ = write_gpkg(os.path.join(K, "sync", "T07_2026-04-22.gpkg"), sync_b, "z",
                                          "2026-04-22T12:02:19.118Z", dup_rows=[(5, find(sync_b, "DK-0287", "A"))])

    # ---------------------------------------------------------------- wk17 re-measures (20-24 April) + photos
    wk17a, wk17b = [], []

    def remeasure(src, dev, mm, status, when, **kw):
        r = dict(src)
        r.update(uuid=uuid4(rng), dev=dev, surveyor=SURV[dev], mm=mm, status=status, observed=when,
                 edited=when + timedelta(minutes=rng.randint(2, 9)), photos=[], notes=kw.pop("notes", ""),
                 conf="M", Z=round(rng.uniform(31, 48), 3) if dev == "T07" else None)
        r["E"] += rng.gauss(0, 0.4)
        r["N"] += rng.gauss(0, 0.4)
        r.update(kw)
        return r

    d0 = datetime(2026, 4, 21, 9, 40, tzinfo=UTC)
    plan = [  # (source list, ref, side, new mm, status, device)
        (wk15a, "DK-0254", "A", 12.0, "approved", "T07"), (wk15a, "DK-0255", "B", 21.0, "approved", "T07"),
        (wk15a, "DK-0256", "A", 20.0, "approved", "T07"), (wk15a, "DK-0257", "A", 30.0, "draft", "T07"),
        (wk15a, "DK-0258", "B", 13.5, "approved", "T07"), (wk15b, "DK-0264", "A", 19.0, "approved", "T03"),
        (wk15b, "DK-0265", "A", 25.0, "rejected", "T03"), (wk15b, "DK-0266", "B", 6.0, "approved", "T03")]
    for i, (src, ref, side, mm, status, dev) in enumerate(plan):
        r = remeasure(find(src, ref, side), dev, mm, status,
                     d0 + timedelta(minutes=37 * i + rng.randint(0, 9), seconds=rng.randint(0, 59)))
        (wk17b if dev == "T07" else wk17a).append(r)
    find(wk17b, "DK-0255", "B")["notes"] = "kerb face 21 mm at the drainage channel, checked twice"
    find(wk17b, "DK-0257", "A")["notes"] = "not sure, gauge slipped"
    find(wk17a, "DK-0265", "A")["notes"] = "wrong crossing, ignore"
    photo17 = [  # (record list, ref, side, spec)
        (wk17b, "DK-0255", "B", {"car": 300, "plate": "GU68 FDE"}),
        (wk17b, "DK-0256", "A", {"tactile": "red", "person": 410}),
        (wk17b, "DK-0257", "A", {"car": 250, "plate": "YD21 MKN"}),
        (wk17b, "DK-0258", "B", {"car": 455, "plate": "LV70 SPB"}),
        (wk17b, "DK-0254", "A", {"tactile": "buff"}),
        (wk17a, "DK-0264", "A", {"person": 120, "car": 360, "plate": "KR16 TYU"}),
        (wk17a, "DK-0266", "B", {}),
    ]
    att17a, att17b = [], []
    for lst, ref, side, spec in photo17:
        r = find(lst, ref, side)
        name = "DCIM/kerb_%s.jpg" % (r["observed"] + london_offset(r["observed"])).strftime("%Y%m%d_%H%M%S")
        r["photos"].append(name)
        (att17b if lst is wk17b else att17a).append((r["uuid"], name, utc_str(r["observed"] + timedelta(seconds=25)),
                                                     None))
        photo_jobs.append((name, spec, r))
    rows["T03_wk17"], atts_T03_17 = write_gpkg(os.path.join(K, "qfield", "T03_wk17.gpkg"), wk17a, "env",
                                               "2026-04-24T15:10:51.020Z", att17a)
    rows["T07_wk17"], atts_T07_17 = write_gpkg(os.path.join(K, "qfield", "T07_wk17.gpkg"), wk17b, "z",
                                               "2026-04-24T15:48:09.774Z", att17b)

    # ---------------------------------------------------------------- photos + redaction boxes
    prng = random.Random(5150)
    redactions = []
    photo_meta = {}
    for name, spec, r in sorted(photo_jobs, key=lambda j: j[0]):
        im, boxes = draw_photo(prng, spec)
        wfile(os.path.join(K, "qfield", name), geo.jpeg_encode(PW, PH, im.px, 88), "wb")
        photo_meta[name] = {"ref": r["ref"], "side": r["side"], "status": r["status"], "boxes": []}
        if any(r is x for x in wk17a + wk17b):
            for what, x, y, w, h in boxes:
                redactions.append((os.path.basename(name), x, y, w, h, what))
                cx0, cy0 = max(0, x), max(0, y)
                cx1, cy1 = min(PW, x + w), min(PH, y + h)
                photo_meta[name]["boxes"].append([cx0, cy0, cx1 - cx0, cy1 - cy0, what])
    red_lines = ["photo,x,y,width,height,what,marked_by"]
    for fn, x, y, w, h, what in redactions:
        red_lines.append(f"{fn},{x},{y},{w},{h},{what},{LEAD}")
    wfile(os.path.join(K, "review", "redactions_wk17.csv"), "\n".join(red_lines) + "\n")

    # ---------------------------------------------------------------- last year's contractor survey (S7)
    gfiles = [("survey_wk12.geojson", rows["wk12"]), ("survey_wk13_T03.geojson", rows["wk13_T03"]),
              ("survey_wk13_T07.geojson", rows["wk13_T07"]), ("survey_wk14.geojson", rows["wk14"]),
              ("T03_wk15.gpkg", rows["T03_wk15"]), ("T07_wk15.gpkg", rows["T07_wk15"])]
    obs7, _ = load(gfiles)
    cx7 = reconcile(infer_sides(dedupe(obs7)[0]), approval=False)
    mids = {ref: midpoint(cx) for ref, cx in cx7.items()}
    prev = []
    prng2 = random.Random(2025)
    kid = 1
    designed = {"DK-0226", "DK-0229", "DK-0260", "DK-0261", "DK-0262", "DK-0212", "DK-0219"}
    for ref in sorted(mids):
        if ref in designed:
            continue
        if prng2.random() < 0.72:
            ang = prng2.uniform(0, 2 * math.pi)
            d = prng2.uniform(0.3, 2.6)
            m = mids[ref]
            prev.append((m[0] + d * math.cos(ang), m[1] + d * math.sin(ang), ref))

    def off(ref, d, ang):
        m = mids[ref]
        return (m[0] + d * math.cos(math.radians(ang)), m[1] + d * math.sin(math.radians(ang)), ref)

    prev += [off("DK-0226", 2.0, 30), off("DK-0226", 3.6, 200), off("DK-0229", 4.6, 75), off("DK-0262", 5.6, 110)]
    m60, m61 = mids["DK-0260"], mids["DK-0261"]
    prev.append(((m60[0] + m61[0]) / 2 + 0.4, (m60[1] + m61[1]) / 2 - 0.3, "DK-0260/1"))
    for si in (16, 17):                                   # streets dropped from this year's programme
        st = streets[si]
        for j in range(3):
            c, _, _ = crossing_geom(st, 70 + j * 120, prng2, 0)
            prev.append((c[0], c[1], None))
    prng2.shuffle(prev)
    pfeats, prev_pts = [], []
    street_name_of = {s["usrn"]: s["name"] for s in streets}
    for E, N, ref in prev:
        sid = f"KS25-{kid:04d}"
        kid += 1
        near = min(streets, key=lambda s: abs((E - s["e0"]) * s["dy"] - (N - s["n0"]) * s["dx"]))
        sname = near["name"].replace("St Olave's", "St Olaves")
        p = {"survey_id": sid, "street": sname, "max_upstand_mm": prng2.choice([0, 2, 3, 5, 6, 8, 10, 12, 15, 20]),
             "tactile": prng2.choice(["Y", "Y", "Y", "N", "Partial"]), "surveyed": "2025-%02d-%02d" % (
                 prng2.choice([6, 7]), prng2.randint(1, 28)), "surveyor": "term contractor, contract 25/114"}
        pfeats.append('{ "type": "Feature", "properties": %s, "geometry": { "type": "Point", "coordinates": '
                      '[ %.2f, %.2f ] } }' % (json.dumps(p, separators=(", ", ": ")), E, N))
        prev_pts.append((sid, round(E, 2), round(N, 2), ref))
    wfile(os.path.join(K, "previous", "kerb_survey_2025.geojson"),
          '{\n"type": "FeatureCollection",\n"name": "kerb_survey_2025",\n'
          '"crs": { "type": "name", "properties": { "name": "urn:ogc:def:crs:EPSG::27700" } },\n'
          '"features": [\n' + ",\n".join(pfeats) + "\n]\n}\n")

    # ---------------------------------------------------------------- programme files (S9), handover (S10)
    sites = []
    srng = random.Random(909)
    site_defs = [("Alder Vale Primary School", "school", "DK-0203", 95), ("St Olave's CE Primary", "school",
                 "DK-0247", 60), ("Hythe Green Medical Centre", "GP surgery", "DK-0255", 120),
                 ("Larchfield Care Home", "care home", "DK-0277", 140), ("Southmere Library", "library",
                 "DK-0236", 230), ("Bexwell Road Health Centre", "GP surgery", "DK-0213", 162)]
    for name, kind, ref, d in site_defs:
        allc = {}
        for lst in (wk12, wk13a, wk13b, wk14, wk15a, wk15b, first, sync_new, sync_b):
            for r in lst:
                allc.setdefault(r["ref"], r.get("centre"))
        c = allc[ref]
        ang = srng.uniform(0, 2 * math.pi)
        sites.append((name, kind, round(c[0] + d * math.cos(ang), 1), round(c[1] + d * math.sin(ang), 1)))
    wfile(os.path.join(K, "programme", "sites_2026.csv"),
          "site_name,site_type,easting,northing\n" + "".join(
              f'"{n}",{k},{e:.1f},{nn:.1f}\n' if "'" in n else f"{n},{k},{e:.1f},{nn:.1f}\n" for n, k, e, nn in sites))
    wfile(os.path.join(K, "programme", "repair_programme_2026.md"), PROGRAMME_MD)
    wfile(os.path.join(K, "forms", "kerb_form_valuemaps.csv"), VALUEMAPS)
    wfile(os.path.join(K, "handover", "checklist.md"), CHECKLIST_MD.format(s1=streets[2]["name"],
                                                                            s2=streets[10]["name"]))

    # ---------------------------------------------------------------- check-only inputs
    ctrl = []
    crng = random.Random(4326)
    for ref, (E, N) in (("DK-9001", (521460.0, 168250.0)), ("DK-9002", (546905.0, 186420.0))):
        for side, dE in (("A", -4.1), ("B", 4.1)):
            r = new_rec(crng, ref, {"usrn": streets[0]["usrn"]}, side, (E + dE, N), "T03",
                        datetime(2026, 3, 18, 11, 5, tzinfo=UTC))
            ctrl.append(r)
    rows["control"] = write_geojson_v2(os.path.join(CI, "control_points.geojson"), ctrl)
    shuffled = list(wk13b)
    random.Random(13).shuffle(shuffled)
    rows["wk13_T07_shuffled"] = write_geojson_v1(os.path.join(CI, "survey_wk13_T07_shuffled.geojson"), shuffled)

    # ================================================================ truth
    compute_truth(rows, streets, by_usrn, prev_pts, sites, photo_meta, atts={
        "T03_wk15": atts_T03_15, "T07_wk15": atts_T07_15})
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "truth.json"), "w", encoding="utf-8") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


# ================================================================================================ truth
def approach_line(o):
    return {"E": round(o["E"], 2), "N": round(o["N"], 2), "lon": round(o["lon"], 7), "lat": round(o["lat"], 7),
            "mm": o["mm"], "grid_ref": geo.grid_ref(o["E"], o["N"])}


def score_crossing(cx, street, sites, approx_blank=True):
    """S9 rules (programme/repair_programme_2026.md). Returns (score or None, reasons_unknown, detail)."""
    reasons = []
    if cx["side_conflict"]:
        reasons.append("same side letter twice")
    for side in ("A", "B"):
        ap = cx["sides"].get(side)
        if ap is None:
            reasons.append(f"approach {side} not surveyed")
            continue
        if ap["current"] is None:
            reasons.append(f"approach {side} has no approved measurement")
            continue
        if ap["conflict"]:
            reasons.append(f"approach {side} has conflicting measurements")
            continue
        if ap["current"]["mm"] is None:
            reasons.append(f"approach {side} upstand unknown")
    if reasons:
        return None, reasons, {}
    cur = {s: cx["sides"][s]["current"] for s in ("A", "B")}
    tact = sum(40 if cur[s]["tactile"] == "no" else 20 if cur[s]["tactile"] in ("partial", "damaged") else 0
               for s in "AB")
    worst = max(cur["A"]["mm"], cur["B"]["mm"])
    up = min(50.0, 10 + 2 * (worst - 6)) if worst > 6 else 0.0
    grads = [cur[s]["grad"] for s in "AB" if cur[s]["grad"] is not None]
    gr = 15 if any(g > 100 / 12 + 1e-9 for g in grads) else 0
    base = tact + up + gr
    if base == 0:
        return 0.0, [], {"worst_mm": worst}
    loc = 0
    if street and street["bus_route"] == "Y":
        loc += 10
    if street and street["road_class"] == "A road":
        loc += 10
    mid = midpoint(cx)
    near = [s for s in sites if dist(mid, (s[2], s[3])) <= 150.0]
    if near:
        loc += 15
    worst_side = "A" if cur["A"]["mm"] >= cur["B"]["mm"] else "B"
    approx = worst > 6 and is_approx(cur[worst_side], approx_blank)
    return round(base + loc, 1), [], {"worst_mm": worst, "tactile_pts": tact, "upstand_pts": up, "gradient_pts": gr,
                                      "location_pts": loc, "near_site": [s[0] for s in near], "verify": approx}


def compute_truth(rows, streets, by_usrn, prev_pts, sites, photo_meta, atts):
    # ---------------- s1
    obs, skipped = load([("survey_wk12.geojson", rows["wk12"])])
    refs = sorted({o["ref"] for o in obs} | {s[1] for s in skipped})
    by_ref = {}
    for o in obs:
        by_ref.setdefault(o["ref"], {})[o["side"]] = o
    s1 = {"features": len(rows["wk12"]), "approaches": len(obs), "crossings": len(refs), "skipped": len(skipped),
          "skipped_ref": skipped[0][1], "incomplete": sorted(r for r in refs if len(by_ref.get(r, {})) < 2),
          "unknown_usrn": sorted({o["ref"] for o in obs if o["usrn"] not in by_usrn}), "c": {}}
    for ref in ("DK-0203", "DK-0208", "DK-0216"):
        s1["c"][ref] = {"street": by_usrn[by_ref[ref]["A"]["usrn"]]["name"],
                        "A": approach_line(by_ref[ref]["A"]), "B": approach_line(by_ref[ref]["B"])}
    TRUTH["s1"] = s1

    # ---------------- s2
    obs2, _ = load([("survey_wk13_T03.geojson", rows["wk13_T03"]), ("survey_wk13_T07.geojson", rows["wk13_T07"])])
    over = sorted((o["ref"], o["side"], o["mm"]) for o in obs2 if o["mm"] is not None and o["mm"] > 6.0)
    unknown = sorted((o["ref"], o["side"]) for o in obs2 if o["mm"] is None)
    ap2 = {f'{o["ref"]}_{o["side"]}': {"mm": o["mm"], "typed": o["typed"], "grad": o["grad"]} for o in obs2}
    over_refs = sorted({x[0] for x in over})
    TRUTH["s2"] = {"approaches": len(obs2), "over_count": len(over), "over": [f"{a} {b} {c:g}" for a, b, c in over],
                   "over_refs": over_refs, "unknown": [f"{a} {b}" for a, b in unknown], "ap": ap2,
                   "not_over_refs": sorted({o["ref"] for o in obs2} - set(over_refs))}

    # ---------------- s3
    approx = sorted((o["ref"], o["side"]) for o in obs2 if is_approx(o, True))
    approx_noblank = sorted((o["ref"], o["side"]) for o in obs2 if is_approx(o, False))
    bng = {}
    for o in obs + obs2:
        bng[f'{o["ref"]}_{o["side"]}'] = approach_line(o)
    ctrl, _ = load([("control_points.geojson", rows["control"])])
    for o in ctrl:
        bng[f'{o["ref"]}_{o["side"]}'] = approach_line(o)
    TRUTH["s3"] = {"approx": [f"{a} {b}" for a, b in approx], "approx_without_blank_rule":
                   [f"{a} {b}" for a, b in approx_noblank], "approx_refs": sorted({a for a, _ in approx}),
                   "measured_refs": sorted({o["ref"] for o in obs2} - {a for a, _ in approx}), "bng": bng,
                   "proj4": geo.PROJ4_27700}

    # ---------------- s4
    obs4, _ = load([("survey_wk14.geojson", rows["wk14"])])
    obs4 = infer_sides(obs4)
    cx4 = reconcile(obs4, approval=False)
    d = {}
    for ref in ("DK-0247", "DK-0250", "DK-0252"):
        cx = cx4[ref]
        d[ref] = {"side_conflict": cx["side_conflict"],
                  "sides": {s: {"mm": ap["records"][0]["mm"], "tactile": ap["records"][0]["tactile"],
                                "surface": ap["records"][0]["surface"], "grad": ap["records"][0]["grad"],
                                "n": len(ap["records"]), "values": [o["mm"] for o in ap["records"]]}
                          for s, ap in cx["sides"].items()}}
    TRUTH["s4"] = {"crossings": len(cx4), "c": d}

    # ---------------- s5
    obs5, sk5 = load([("T03_wk15.gpkg", rows["T03_wk15"]), ("T07_wk15.gpkg", rows["T07_wk15"])])
    ap5 = {f'{o["ref"]}_{o["side"]}': approach_line(o) for o in obs5}
    photos = {}
    for key in ("T03_wk15", "T07_wk15"):
        uu = {p["uuid"]: (p["crossing_ref"], p["side"]) for _, p, _ in rows[key]}
        for a in atts[key]:
            ref, side = uu[a["approach_uuid"]]
            photos.setdefault(ref, []).append(os.path.basename(a["path"]))
    TRUTH["s5"] = {"approaches": len(obs5), "crossings": len({o["ref"] for o in obs5} | {s[1] for s in sk5}),
                   "skipped": [f"{a} {b} {c}" for a, b, c in sk5], "ap": ap5,
                   "photos": {k: sorted(v) for k, v in photos.items()},
                   "photo_count": sum(len(v) for v in photos.values())}

    # ---------------- s6
    sync_sets = [("T03_2026-04-17.gpkg", rows["sync_T03_0417"]), ("T03_2026-04-21.gpkg", rows["sync_T03_0421"]),
                 ("T07_2026-04-22.gpkg", rows["sync_T07_0422"])]
    obs6, _ = load(sync_sets)
    cur6, dups, revised = dedupe(obs6)
    first_obs = min(cur6, key=lambda o: o["observed"])
    last_obs = max(cur6, key=lambda o: o["observed"])
    TRUTH["s6"] = {"rows_read": len(obs6), "approaches": len(cur6), "crossings": len({o["ref"] for o in cur6}),
                   "duplicates_dropped": dups, "revised": [f"{a} {b}" for a, b in sorted(revised)],
                   "DK_0277_B_mm": [o for o in cur6 if (o["ref"], o["side"]) == ("DK-0277", "B")][0]["mm"],
                   "DK_0277_B_was": [o for o in cur6 if (o["ref"], o["side"]) == ("DK-0277", "B")][0]
                   ["history"][0]["mm"], "lost_in_later_sync": "DK-0275",
                   "first_observed": first_obs["observed"], "first_ref": f'{first_obs["ref"]} {first_obs["side"]}',
                   "last_observed": last_obs["observed"], "last_ref": f'{last_obs["ref"]} {last_obs["side"]}'}

    # ---------------- s7 (repeat visits)
    g7 = [("survey_wk12.geojson", rows["wk12"]), ("survey_wk13_T03.geojson", rows["wk13_T03"]),
          ("survey_wk13_T07.geojson", rows["wk13_T07"]), ("survey_wk14.geojson", rows["wk14"]),
          ("T03_wk15.gpkg", rows["T03_wk15"]), ("T07_wk15.gpkg", rows["T07_wk15"])]
    o7, _ = load(g7)
    cx7 = reconcile(infer_sides(dedupe(o7)[0]), approval=False)
    mids = {ref: midpoint(cx) for ref, cx in cx7.items()}
    cands = {ref: sorted((dist(m, (p[1], p[2])), p[0]) for p in prev_pts if dist(m, (p[1], p[2])) <= 5.0)
             for ref, m in mids.items()}
    near_all = {ref: min(dist(m, (p[1], p[2])) for p in prev_pts) for ref, m in mids.items()}
    for ref, dd in near_all.items():
        if abs(dd - 5.0) < 0.35:
            raise SystemExit(f"s7 boundary too close for {ref}: {dd}")
    matched, review_multi, new = {}, [], []
    for ref, cs in sorted(cands.items()):
        if not cs:
            new.append(ref)
        elif len(cs) > 1:
            review_multi.append(ref)
        else:
            matched[ref] = cs[0][1]
    claim = {}
    for ref, sid in matched.items():
        claim.setdefault(sid, []).append(ref)
    review_shared = sorted(r for sid, rs in claim.items() if len(rs) > 1 for r in rs)
    matched_final = {r: s for r, s in matched.items() if r not in review_shared}
    used = set(matched_final.values()) | {c[1] for r in review_multi for c in cands[r]} | \
        {matched[r] for r in review_shared}
    not_revisited = sorted(p[0] for p in prev_pts if p[0] not in used)
    TRUTH["s7"] = {"crossings": len(mids), "matched_naive": len(matched), "matched": len(matched_final),
                   "new": len(new), "new_refs": new, "review_two_candidates": review_multi,
                   "review_shared": review_shared, "review": sorted(review_multi + review_shared),
                   "not_revisited": len(not_revisited), "previous_points": len(prev_pts),
                   "pairs": {r: s for r, s in matched_final.items() if r in ("DK-0229", "DK-0203", "DK-0247")},
                   "DK_0229_dist": round(cands["DK-0229"][0][0], 2), "DK_0262_nearest": round(near_all["DK-0262"], 2)}

    # ---------------- s8 (contradictions, photos)
    g8 = [("T03_wk15.gpkg", rows["T03_wk15"]), ("T07_wk15.gpkg", rows["T07_wk15"]),
          ("T03_wk17.gpkg", rows["T03_wk17"]), ("T07_wk17.gpkg", rows["T07_wk17"])]
    o8, _ = load(g8)
    cx8 = reconcile(infer_sides(dedupe(o8)[0]), approval=True)
    conflicts, current = [], {}
    for ref, cx in cx8.items():
        for side, ap in cx["sides"].items():
            if ap["conflict"]:
                conflicts.append({"ap": f"{ref} {side}", "values": [o["mm"] for o in ap["approved"]],
                                  "who": [o["surveyor"] for o in ap["approved"]],
                                  "when": [o["observed"] for o in ap["approved"]]})
            elif ap["current"] is not None:
                current[f"{ref}_{side}"] = ap["current"]["mm"]
    exported = sorted(os.path.basename(n) for n, m in photo_meta.items()
                      if m["status"] == "approved" and m["boxes"])
    TRUTH["s8"] = {"conflicts": conflicts, "conflict_refs": sorted({c["ap"].split()[0] for c in conflicts}),
                   "current": current, "redact": {os.path.basename(n): {"ref": m["ref"], "side": m["side"],
                                                                         "status": m["status"], "boxes": m["boxes"]}
                                                   for n, m in photo_meta.items() if m["boxes"]},
                   "exported_with_boxes": exported,
                   "not_exported": sorted(os.path.basename(n) for n, m in photo_meta.items()
                                          if m["status"] != "approved")}

    # ---------------- s9 (priority list) over every file
    allsets = g7 + sync_sets + [("T03_wk17.gpkg", rows["T03_wk17"]), ("T07_wk17.gpkg", rows["T07_wk17"])]
    o9, _ = load(allsets)
    cx9 = reconcile(infer_sides(dedupe(o9)[0]), approval=True)
    ranked, unknown, zero = [], {}, []
    for ref, cx in cx9.items():
        st = by_usrn.get(cx["usrn"])
        sc, reasons, det = score_crossing(cx, st, sites)
        if sc is None:
            unknown[ref] = reasons
        elif sc == 0:
            zero.append(ref)
        else:
            ranked.append((sc, det["worst_mm"], ref, det))
    ranked.sort(key=lambda x: (-x[0], -x[1], x[2]))
    TRUTH["s9"] = {"crossings": len(cx9), "ranked": len(ranked), "unknown_count": len(unknown),
                   "no_works": len(zero), "order": [r[2] for r in ranked],
                   "scores": {r[2]: r[0] for r in ranked}, "detail": {r[2]: r[3] for r in ranked[:12]},
                   "unknown": unknown, "top": ranked[0][2], "top_score": ranked[0][0],
                   "verify": sorted(r[2] for r in ranked if r[3]["verify"])}
    for ref in ("DK-0247", "DK-0277", "DK-0255", "DK-0212", "DK-0250", "DK-0263", "DK-0224", "DK-0238"):
        if ref in TRUTH["s9"]["scores"]:
            TRUTH["s9"].setdefault("watch", {})[ref] = TRUTH["s9"]["scores"][ref]

    # ---------------- s10 (pack of the two reviewed streets)
    names = (streets[2]["name"], streets[10]["name"])
    usrns = {streets[2]["usrn"], streets[10]["usrn"]}
    pack = {ref: cx for ref, cx in cx9.items() if cx["usrn"] in usrns}
    recs = sum(len(ap["records"]) for cx in pack.values() for ap in cx["sides"].values())
    TRUTH["s10"] = {"streets": list(names), "crossings": len(pack), "records": recs, "refs": sorted(pack),
                    "unresolved": sorted(r for r in pack if r in unknown), "outside_example": "DK-0247"}


# ================================================================================================ fixed texts
PROGRAMME_MD = """# Dropped kerb repair programme 2026/27: how crossings are scored

From the programme manager, agreed at the highways board in February. This is our own scoring for ranking the
works list; it is not a statement of national guidance.

Only approved measurements count. Weeks 12 to 14 were collected before the approval field existed: treat those
records as approved.

## Points per crossing

1. Tactile paving: 40 points for each approach with no tactile paving, 20 points for each approach where it is
   partial or damaged.
2. Upstand: take the higher of the two approaches. Above 6 mm: 10 points plus 2 points for every mm above 6,
   at most 50 points.
3. Gradient: 15 points if either approach is steeper than 1:12 (more than 8.33 %).

Location points are added only to a crossing that scored something above:

4. +10 if the street is on a bus route, +10 if it is an A road (streets.csv).
5. +15 if the crossing is within 150 m of a site in sites_2026.csv (once, however many sites are near).

A crossing with 0 points is not on the list.

## Not ranked: list separately, with every reason that applies

- an approach was not surveyed (only one side)
- an approach has no approved measurement
- an approach has an unknown upstand
- an approach has conflicting approved measurements that nobody has resolved
- both approaches carry the same side letter

## Other

- An approximate upstand (estimated from a photo or by eye) is scored as it is, but the crossing is marked
  "verify on site" when that value decides the upstand points.
- Ties: the higher upstand first, then the crossing reference.
"""

VALUEMAPS = """field,code,label,form_version
side,A,Approach A (first kerb in the direction of the street's USRN),v1 v2 v3
side,B,Approach B (opposite kerb),v1 v2 v3
tactile,yes,Tactile paving present and complete,v1 v2 v3
tactile,no,No tactile paving,v1 v2 v3
tactile,partial,Tactile paving present but too short or one side only,v1 v2 v3
tactile,damaged,Tactile paving present but broken or missing slabs,v1 v2 v3
surface,asphalt,Asphalt,v1 v2 v3
surface,block_paving,Block paving,v1 v2 v3
surface,concrete_flags,Concrete flags,v1 v2 v3
surface,asphalt_cracked,"Asphalt, cracked or patched",v1 v2 v3
confidence,M,Measured with the kerb gauge,v2 v3
confidence,P,Estimated from a photo,v2 v3
confidence,V,Visual estimate on site,v2 v3
review_status,draft,Saved on the tablet, not reviewed,v3
review_status,approved,Approved by the field team lead,v3
review_status,rejected,Rejected by the field team lead,v3
"""

CHECKLIST_MD = """# Handover checklist (field team lead)

Reviewed and signed off this round:

- [x] {s1}
- [x] {s2}

For the GIS officer:

- [ ] Survey pack for the two reviewed streets, to go to the term contractor
- [ ] Unresolved corners stay unresolved in the pack (do not drop them, do not guess values)
- [ ] Photos in the pack are the redacted copies only
- [ ] Note for whoever runs kerbside next: where the files come from and what to run
"""


if __name__ == "__main__":
    build()
    print("ok", json.dumps({k: (v if not isinstance(v, (dict, list)) else len(v)) for k, v in TRUTH["s9"].items()
                            if k in ("ranked", "unknown_count", "top", "top_score", "crossings")}))
