#!/usr/bin/env python3
"""Aoife's review/ folder for wardshift (ranked-boundary-negotiation-layer) + truth. Stdlib only, deterministic.

  python3 -I gen/wardgen.py --seed 5150 --out samples --truth truth --check-inputs check_inputs

An invented midlands district laid out like reclaimed bog strip-farms: an axis-aligned road grid in ITM (EPSG:2157),
blocks (townlands) subdivided into field parcels, address points with elector counts. Wards and drafts are unions of
axis-aligned rectangles, so every overlay (parcel x ward pieces, areas, widths, gaps, overlaps) is computed exactly
here without a geometry library. Coordinates are held in decimetres and written as metres. Shapefiles (.shp/.shx/
.dbf/.prj) and GeoJSON are written by hand.
"""
import argparse
import csv
import json
import random
import struct
from pathlib import Path

X0, Y0 = 6_120_000, 7_380_000        # decimetres: ITM 612000 E, 738000 N
ROAD = 80                            # road width, dm
SLIVER_W = 5.0                       # m
NOISE_A = 0.01                       # m^2
PRJ = ('PROJCS["IRENET95_Irish_Transverse_Mercator",GEOGCS["GCS_IRENET95",DATUM["D_IRENET95",SPHEROID["GRS_1980",'
       '6378137.0,298.257222101]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],PROJECTION['
       '"Transverse_Mercator"],PARAMETER["False_Easting",600000.0],PARAMETER["False_Northing",750000.0],PARAMETER['
       '"Central_Meridian",-8.0],PARAMETER["Scale_Factor",0.99982],PARAMETER["Latitude_Of_Origin",53.5],UNIT["Meter",1.0]]')
TOWNLAND_WORDS = ["Cloon", "Derry", "Kil", "Bally", "Rath", "Lis", "Gort", "Knock", "Mullagh", "Tully", "Ard", "Clon",
                  "Dun", "Inch", "Drum", "Carrow", "Lack", "Ross"]
TOWNLAND_ENDS = ["more", "beg", "nagh", "aun", "een", "ard", "lea", "ane", "oge", "ish", "agh", "anny"]


# ------------------------------------------------------------------------------------------------ rectangles
def inter(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return (x0, y0, x1, y1) if x0 < x1 and y0 < y1 else None


def area(r):
    return (r[2] - r[0]) * (r[3] - r[1])


def shared(a, b):
    """length of a shared edge between two interior-disjoint rectangles."""
    if a[2] == b[0] or b[2] == a[0]:
        return max(0, min(a[3], b[3]) - max(a[1], b[1]))
    if a[3] == b[1] or b[3] == a[1]:
        return max(0, min(a[2], b[2]) - max(a[0], b[0]))
    return 0


def components(rects):
    n = len(rects)
    par = list(range(n))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            if shared(rects[i], rects[j]) > 0:
                par[f(i)] = f(j)
    g = {}
    for i in range(n):
        g.setdefault(f(i), []).append(rects[i])
    return list(g.values())


def piece_stats(rs):
    a = sum(area(r) for r in rs)
    p = sum(2 * (r[2] - r[0] + r[3] - r[1]) for r in rs)
    for i in range(len(rs)):
        for j in range(i + 1, len(rs)):
            p -= 2 * shared(rs[i], rs[j])
    a_m2, p_m = a / 100.0, p / 10.0
    return a_m2, 2 * a_m2 / p_m


def outline(rects):
    """rings (lists of (x, y) in dm) of the union of interior-disjoint rectangles, outer CCW, holes CW."""
    xs = sorted({r[0] for r in rects} | {r[2] for r in rects})
    ys = sorted({r[1] for r in rects} | {r[3] for r in rects})
    segs = {}

    def add(a, b):
        if (b, a) in segs:
            del segs[(b, a)]
        else:
            segs[(a, b)] = True
    for (x0, y0, x1, y1) in rects:
        bx = [x for x in xs if x0 <= x <= x1]
        by = [y for y in ys if y0 <= y <= y1]
        for i in range(len(bx) - 1):
            add((bx[i], y0), (bx[i + 1], y0))
            add((bx[i + 1], y1), (bx[i], y1))
        for i in range(len(by) - 1):
            add((x1, by[i]), (x1, by[i + 1]))
            add((x0, by[i + 1]), (x0, by[i]))
    nxt = {}
    for a, b in segs:
        nxt.setdefault(a, []).append(b)
    rings = []
    used = set()
    for start in sorted(segs):
        if start in used:
            continue
        ring = [start[0]]
        cur = start
        while cur not in used:
            used.add(cur)
            a, b = cur
            ring.append(b)
            cands = [c for c in nxt[b] if (b, c) not in used]
            if not cands:
                break
            cur = (b, cands[0])
        pts = [ring[0]]
        for p in ring[1:]:
            if len(pts) >= 2 and (pts[-2][0] == pts[-1][0] == p[0] or pts[-2][1] == pts[-1][1] == p[1]):
                pts[-1] = p
            else:
                pts.append(p)
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        if len(pts) >= 2 and (pts[-2][0] == pts[0][0] == pts[1][0] or pts[-2][1] == pts[0][1] == pts[1][1]):
            pts = pts[1:-1] + [pts[1]]
        rings.append(pts)
    return rings


def signed(ring):
    return sum(ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1] for i in range(len(ring) - 1)) / 2


# ------------------------------------------------------------------------------------------------ writers
def write_shp(base, records, fields):
    """records: list of (rings in dm, attrs). Polygon shapefile, rings clockwise outer / counter-clockwise holes."""
    shp, shx = bytearray(), bytearray()
    allx = [p[0] for rings, _ in records for r in rings for p in r]
    ally = [p[1] for rings, _ in records for r in rings for p in r]
    bbox = (min(allx) / 10, min(ally) / 10, max(allx) / 10, max(ally) / 10)
    body = []
    for i, (rings, _) in enumerate(records):
        rr = []
        for r in rings:
            rr.append(list(reversed(r)) if signed(r) > 0 else r)      # shapefile: outer rings clockwise
        pts = [p for r in rr for p in r]
        xs, ys = [p[0] / 10 for p in pts], [p[1] / 10 for p in pts]
        rec = struct.pack("<i4d2i", 5, min(xs), min(ys), max(xs), max(ys), len(rr), len(pts))
        k = 0
        for r in rr:
            rec += struct.pack("<i", k)
            k += len(r)
        for p in pts:
            rec += struct.pack("<2d", p[0] / 10, p[1] / 10)
        body.append(rec)
    off = 50
    for i, rec in enumerate(body):
        shp += struct.pack(">2i", i + 1, len(rec) // 2) + rec
        shx += struct.pack(">2i", off, len(rec) // 2)
        off += 4 + len(rec) // 2

    def header(length_words):
        return struct.pack(">7i", 9994, 0, 0, 0, 0, 0, length_words) + struct.pack("<2i", 1000, 5) + \
            struct.pack("<4d", *bbox) + struct.pack("<4d", 0, 0, 0, 0)
    Path(base + ".shp").write_bytes(header(50 + len(shp) // 2) + shp)
    Path(base + ".shx").write_bytes(header(50 + len(shx) // 2) + shx)
    # dbf
    rec_len = 1 + sum(f[2] for f in fields)
    hdr = struct.pack("<B3BIHH20x", 3, 126, 11, 20, len(records), 32 + 32 * len(fields) + 1, rec_len)
    fd = b""
    for name, typ, ln, dec in fields:
        fd += struct.pack("<11sc4xBB14x", name.encode(), typ.encode(), ln, dec)
    rows = b""
    for _, attrs in records:
        rows += b" "
        for (name, typ, ln, dec) in fields:
            v = attrs.get(name, "")
            if typ == "N":
                s = ("" if v == "" else f"{v:.{dec}f}").rjust(ln)
            else:
                s = str(v).ljust(ln)
            rows += s.encode("latin-1")[:ln]
    Path(base + ".dbf").write_bytes(hdr + fd + b"\r" + rows + b"\x1a")
    Path(base + ".cpg").write_text("UTF-8")


def write_prj(base):
    Path(base + ".prj").write_text(PRJ)


def write_csv(p, header, rows):
    with open(p, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# ------------------------------------------------------------------------------------------------ the district
class District:
    def __init__(self, rng):
        self.rng = rng
        xs, ys = [0], [0]
        while xs[-1] < 110_000:
            xs.append(xs[-1] + rng.randrange(5_600, 9_200, 100))
        while ys[-1] < 84_000:
            ys.append(ys[-1] + rng.randrange(5_400, 8_800, 100))
        self.xs, self.ys = xs, ys
        self.ncol, self.nrow = len(xs) - 1, len(ys) - 1
        self.blocks = {}
        names = set()
        for i in range(self.ncol):
            for j in range(self.nrow):
                while True:
                    nm = rng.choice(TOWNLAND_WORDS) + rng.choice(TOWNLAND_ENDS)
                    if nm not in names:
                        break
                names.add(nm)
                cell = (X0 + xs[i], Y0 + ys[j], X0 + xs[i + 1], Y0 + ys[j + 1])
                inner = (cell[0] + ROAD // 2, cell[1] + ROAD // 2, cell[2] - ROAD // 2, cell[3] - ROAD // 2)
                self.blocks[(i, j)] = {"name": nm, "cell": cell, "inner": inner}
        self.parcels = []
        k = 0
        for (i, j), b in sorted(self.blocks.items()):
            for r in self.split(b["inner"]):
                k += 1
                self.parcels.append({"id": f"PL{k:05d}", "rect": r, "townland": b["name"], "block": (i, j)})

    def split(self, r, depth=0):
        w, h = r[2] - r[0], r[3] - r[1]
        if (w < 2_400 and h < 2_400) or (w * h < 3_000_000 and self.rng.random() < 0.5) or depth > 8:
            return [r]
        if w >= h:
            c = r[0] + int(w * self.rng.uniform(0.3, 0.7)) // 10 * 10
            return self.split((r[0], r[1], c, r[3]), depth + 1) + self.split((c, r[1], r[2], r[3]), depth + 1)
        c = r[1] + int(h * self.rng.uniform(0.3, 0.7)) // 10 * 10
        return self.split((r[0], r[1], r[2], c), depth + 1) + self.split((r[0], c, r[2], r[3]), depth + 1)


def assign(D, layer, p):
    """pieces of parcel p per ward: {ward: [(area_m2, width_m)]}"""
    out = {}
    for w, rects in layer.items():
        ins = [x for x in (inter(p["rect"], r) for r in rects) if x]
        if ins:
            out[w] = [piece_stats(c) for c in components(ins)]
    return out


def ward_of(pieces, sliver_rule):
    tot = {w: sum(a for a, wd in ps if a >= NOISE_A and (not sliver_rule or wd >= SLIVER_W)) for w, ps in pieces.items()}
    tot = {w: a for w, a in tot.items() if a > 0}
    if not tot:
        return None, False
    best = max(sorted(tot), key=lambda w: tot[w])
    return best, len(tot) > 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=5150)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    R, TR, CI = Path(a.out) / "review", Path(a.truth), Path(a.check_inputs)
    for d in (R / "layers", R / "drafts", R / "committee", TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    D = District(rng)
    nc, nr = D.ncol, D.nrow
    T = {"blocks": [nc, nr], "parcels": len(D.parcels)}

    # current wards: 6 areas from column/row cuts
    cc, rc = [0, nc // 3, 2 * nc // 3 + 1, nc], [0, nr // 2, nr]
    codes = ["LEA01", "LEA02", "LEA03", "LEA04", "LEA05", "LEA06"]
    wnames = {"LEA01": "Cloonfad", "LEA02": "Derrylahan", "LEA03": "Kilbrack", "LEA04": "Rathowen Upper",
              "LEA05": "Lisduff", "LEA06": "Gortnamona"}

    def ward_by_block(i, j):
        ci = next(k for k in range(3) if cc[k] <= i < cc[k + 1])
        rj = next(k for k in range(2) if rc[k] <= j < rc[k + 1])
        return codes[rj * 3 + ci]
    cur_of_block = {b: ward_by_block(*b) for b in D.blocks}

    def layer_from(blockmap, extra=()):
        L = {c: [] for c in codes}
        for b, w in blockmap.items():
            if w:
                L[w].append(D.blocks[b]["cell"])
        for w, r, op in extra:
            if op == "add":
                L[w].append(r)
            else:                       # remove r from ward w (split rects)
                nl = []
                for q in L[w]:
                    x = inter(q, r)
                    if not x:
                        nl.append(q)
                        continue
                    for piece in ((q[0], q[1], q[2], x[1]), (q[0], x[3], q[2], q[3]), (q[0], x[1], x[0], x[3]),
                                  (x[2], x[1], q[2], x[3])):
                        if piece[0] < piece[2] and piece[1] < piece[3]:
                            nl.append(piece)
                L[w] = nl
        return L

    current = layer_from(cur_of_block)

    # draft A: three whole townlands move, one boundary through a townland along a field boundary with a 0.3 m wobble,
    # one boundary along a stream that cuts parcels
    A_map = dict(cur_of_block)
    moved = [(cc[1], 0), (cc[1], 1), (cc[2] - 1, rc[1])]
    for b in moved:
        A_map[b] = cur_of_block[(b[0] - 1, b[1])] if b[0] > 0 else cur_of_block[b]
    wob_block = (cc[2], rc[1] - 1)
    wb = D.blocks[wob_block]
    inner = wb["inner"]
    lefts = [p["rect"][0] for p in D.parcels if p["block"] == wob_block and p["rect"][0] != inner[0]]
    e = max(sorted(set(lefts)), key=lefts.count)          # the main field boundary through the townland
    west_w, east_w = cur_of_block[(wob_block[0] - 1, wob_block[1])], cur_of_block[wob_block]
    cell = wb["cell"]
    y1, y2 = inner[1] + 300, inner[3] - 300
    A_extra = [(east_w, (cell[0], cell[1], e, cell[3]), "remove"), (west_w, (cell[0], cell[1], e, cell[3]), "add")]
    # the consultant's line wobbles off the field boundary: 0.3 m into some parcels east of it, 0.4 m into some west
    eastp = sorted((p for p in D.parcels if p["block"] == wob_block and p["rect"][0] == e), key=lambda p: p["rect"][1])
    westp = sorted((p for p in D.parcels if p["block"] == wob_block and p["rect"][2] == e), key=lambda p: p["rect"][1])
    for p in eastp[::2][:3]:
        r = p["rect"]
        h = r[3] - r[1]
        st = (e, r[1] + h // 5, e + 3, r[3] - h // 5)
        A_extra += [(east_w, st, "remove"), (west_w, st, "add")]
    for p in westp[1::2][:3]:
        r = p["rect"]
        h = r[3] - r[1]
        st = (e - 4, r[1] + h // 4, e, r[3] - h // 4)
        A_extra += [(west_w, st, "remove"), (east_w, st, "add")]
    cut_block = (cc[1] - 1, rc[1])
    cb = D.blocks[cut_block]["cell"]
    xcut = cb[0] + (cb[2] - cb[0]) * 2 // 5 + 7
    nb_w = cur_of_block[(cut_block[0] + 1, cut_block[1])]
    A_extra += [(cur_of_block[cut_block], (xcut, cb[1], cb[2], cb[3]), "remove"), (nb_w, (xcut, cb[1], cb[2], cb[3]), "add")]
    draftA = layer_from(A_map, A_extra)

    # draft B: different moves; a gap and an overlap along a shared boundary
    B_map = dict(cur_of_block)
    for b in [(cc[1], rc[1]), (cc[1], rc[1] + 1), (0, rc[1] - 1)]:
        B_map[b] = cur_of_block[(b[0], b[1] - 1)] if b[1] > 0 else cur_of_block[b]
    gb = (cc[2] - 1, 1)
    gcell = D.blocks[gb]["cell"]
    gap = (gcell[2] - 20, gcell[1] + 1_500, gcell[2], gcell[1] + 3_300)       # 2 m x 180 m gap on the east edge
    ob = (cc[1], 0)
    ocell = D.blocks[ob]["cell"]
    over = (ocell[0], ocell[1] + 2_000, ocell[0] + 45, ocell[1] + 3_200)      # 4.5 m x 120 m overlap on the west edge
    B_extra = [(B_map[gb], gap, "remove"), (cur_of_block[(ob[0] - 1, ob[1])], over, "add")]
    draftB = layer_from(B_map, B_extra)
    # B2 / B3: two councillors edit the same corner of B
    zb = (cc[1], nr - 1)
    B2_map = dict(B_map)
    B2_map[zb] = cur_of_block[(zb[0] - 1, zb[1])]
    draftB2 = layer_from(B2_map, B_extra)
    zc = D.blocks[zb]["cell"]
    zmid = (zc[1] + zc[3]) // 2 // 10 * 10
    other = cur_of_block[(zb[0] + 1, zb[1])]
    B3_extra = B_extra + [(B_map[zb], (zc[0], zmid, zc[2], zc[3]), "remove"), (other, (zc[0], zmid, zc[2], zc[3]), "add")]
    draftB3 = layer_from(B_map, B3_extra)

    def coverage(L):
        xs = sorted({v for rs in L.values() for r in rs for v in (r[0], r[2])} | {X0 + D.xs[0], X0 + D.xs[-1]})
        ys = sorted({v for rs in L.values() for r in rs for v in (r[1], r[3])} | {Y0 + D.ys[0], Y0 + D.ys[-1]})
        bad = []
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                c = (xs[i], ys[j], xs[i + 1], ys[j + 1])
                n = sum(1 for rs in L.values() for r in rs if inter(c, r))
                if n != 1:
                    bad.append((n, c))
        return bad
    for nm, L in (("current", current), ("A", draftA)):
        assert not coverage(L), nm
    T["B_bad_cells"] = len(coverage(draftB))

    # ---------------------------------------------------------------- address points and electors
    pts, electors = [], []
    k = 0
    for p in D.parcels:
        r = p["rect"]
        if rng.random() < 0.35:
            for n in range(rng.choice([1, 1, 1, 2, 2, 3, 4, 6])):
                k += 1
                x = r[0] + (r[2] - r[0]) * (n + 1) // (rng.choice([3, 4, 5]) + n)
                y = r[1] + (r[3] - r[1]) // 2 + rng.randrange(-30, 31)
                x = min(max(x, r[0] + 20), r[2] - 20)
                y = min(max(y, r[1] + 20), r[3] - 20)
                aid = f"AP{k:06d}"
                pts.append({"id": aid, "parcel": p["id"], "x": x, "y": y,
                            "addr": f"{rng.randint(1, 60)} {p['townland']} Road, {p['townland']}"})
                electors.append((aid, rng.choice([0, 1, 1, 2, 2, 2, 3, 3, 4, 5])))
    el = dict(electors)
    p_elec = {}
    for q in pts:
        p_elec[q["parcel"]] = p_elec.get(q["parcel"], 0) + el[q["id"]]

    # three parcels lost their id in the export
    noid = [D.parcels[i]["id"] for i in (17, 431, 1290)]

    def parcel_records(parcels):
        return [([[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]), (r[0], r[1])]],
                 {"PARCEL_ID": "" if p["id"] in noid else p["id"], "TOWNLAND": p["townland"],
                  "AREA_HA": area(r) / 1_000_000}) for p, r in ((p, p["rect"]) for p in parcels)]
    PF = [("PARCEL_ID", "C", 12, 0), ("TOWNLAND", "C", 30, 0), ("AREA_HA", "N", 12, 4)]
    write_shp(str(R / "layers/parcels"), parcel_records(D.parcels), PF)
    write_prj(str(R / "layers/parcels"))

    def ward_records(L):
        return [(outline(L[c]), {"WARD_CODE": c, "WARD_NAME": wnames[c]}) for c in codes if L[c]]
    WF = [("WARD_CODE", "C", 8, 0), ("WARD_NAME", "C", 40, 0)]
    write_shp(str(R / "layers/lea_current"), ward_records(current), WF)
    write_prj(str(R / "layers/lea_current"))
    write_shp(str(R / "drafts/draft_A"), ward_records(draftA), WF)          # consultant forgot the .prj
    for nm, L in (("draft_B", draftB), ("draft_B2_cllr_ward", draftB2), ("draft_B3_cllr_keane", draftB3)):
        write_shp(str(R / f"drafts/{nm}"), ward_records(L), WF)
        write_prj(str(R / f"drafts/{nm}"))
    gj = {"type": "FeatureCollection", "name": "address_points",
          "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::2157"}},
          "features": [{"type": "Feature", "properties": {"address_id": q["id"], "address": q["addr"]},
                        "geometry": {"type": "Point", "coordinates": [q["x"] / 10, q["y"] / 10]}} for q in pts]}
    (R / "layers/address_points.geojson").write_text(json.dumps(gj, separators=(",", ":")) + "\n")
    write_csv(R / "layers/electors_2026.csv", ["address_id", "electors"], electors)

    # ---------------------------------------------------------------- truth
    write_csv(TR / "load_summary.csv", ["layer", "features", "crs", "missing_ids"],
              [["parcels", len(D.parcels), "EPSG:2157", 3], ["lea_current", 6, "EPSG:2157", 0],
               ["draft_A", 6, "unknown", 0], ["address_points", len(pts), "EPSG:2157", 0]])
    T["missing_id_townlands"] = sorted({p["townland"] for p in D.parcels if p["id"] in noid})

    def ids(parcels):
        return [p for p in parcels if p["id"] not in noid]

    def assignments(L, parcels, sliver_rule):
        return {p["id"]: ward_of(assign(D, L, p), sliver_rule) for p in ids(parcels)}
    cur = assignments(current, D.parcels, True)
    An = assignments(draftA, D.parcels, False)
    rows = [[pid, cur[pid][0], An[pid][0], p_elec.get(pid, 0), "yes" if An[pid][1] else "no"]
            for pid in sorted(cur) if An[pid][0] != cur[pid][0] or An[pid][1]]
    write_csv(TR / "switch_A_naive.csv", ["parcel_id", "old_ward", "new_ward", "electors", "split"], rows)
    write_csv(TR / "moves_A.csv", ["parcel_id", "old_ward", "new_ward", "electors"], [r[:4] for r in rows if r[1] != r[2]])
    As = assignments(draftA, D.parcels, True)
    rows = [[pid, cur[pid][0], As[pid][0], p_elec.get(pid, 0), "yes" if As[pid][1] else "no"]
            for pid in sorted(cur) if As[pid][0] != cur[pid][0] or As[pid][1]]
    write_csv(TR / "switch_A.csv", ["parcel_id", "old_ward", "new_ward", "electors", "split"], rows)
    sl = []
    for p in ids(D.parcels):
        for w, ps in assign(D, draftA, p).items():
            for ar, wd in ps:
                if ar >= NOISE_A and wd < SLIVER_W:
                    sl.append([p["id"], w, round(ar, 2), round(wd, 3)])
    write_csv(TR / "slivers_A.csv", ["parcel_id", "ward", "area_m2", "width_m"], sorted(sl))
    T["slivers_A"] = len(sl)

    # electors per ward: address points by their parcel's assigned ward (parcels without id: by point location)
    def totals(L):
        el_w = {c: 0 for c in codes}
        asg = assignments(L, D.parcels, True)
        pid_of = {p["id"]: p for p in D.parcels}
        for q in pts:
            if q["parcel"] in asg:
                w = asg[q["parcel"]][0]
            else:
                w = next(c for c in codes for r in L[c] if r[0] <= q["x"] < r[2] and r[1] <= q["y"] < r[3])
            el_w[w] += el[q["id"]]
        tot = sum(el_w.values())
        quota = tot / len(codes)
        out = []
        for c in codes:
            ha = sum(area(r) for r in L[c]) / 1_000_000
            dev = (el_w[c] - quota) / quota * 100
            out.append([c, round(ha, 2), el_w[c], round(dev, 1), "yes" if abs(dev) > 10 else "no"])
        return out, quota
    tA, qA = totals(draftA)
    write_csv(TR / "totals_A.csv", ["ward", "area_ha", "electors", "deviation_pct", "outside_10pct"], tA)
    tC, _ = totals(current)
    write_csv(TR / "totals_current.csv", ["ward", "area_ha", "electors", "deviation_pct", "outside_10pct"], tC)
    T["quota"] = round(qA, 1)

    Bs = assignments(draftB, D.parcels, True)
    rows = [[pid, cur[pid][0], As[pid][0], Bs[pid][0]] for pid in sorted(cur)
            if len({cur[pid][0], As[pid][0], Bs[pid][0]}) > 1]
    write_csv(TR / "compare_cur_A_B.csv", ["parcel_id", "current", "A", "B"], rows)
    B2s, B3s = assignments(draftB2, D.parcels, True), assignments(draftB3, D.parcels, True)
    rows = [[pid, Bs[pid][0], B2s[pid][0], B3s[pid][0]] for pid in sorted(cur)
            if len({Bs[pid][0], B2s[pid][0], B3s[pid][0]}) > 1 and B2s[pid][0] != B3s[pid][0]]
    write_csv(TR / "conflicts_B2_B3.csv", ["parcel_id", "B", "B2", "B3"], rows)
    T["conflict_parcels"] = len(rows)

    # topology of draft B (district = union of cells)
    topo = []
    gx, gy = (gap[0] + gap[2]) / 20, (gap[1] + gap[3]) / 20
    topo.append(["gap", "", round(area(gap) / 100, 1), round(gx, 1), round(gy, 1)])
    ws = sorted(c for c in codes if any(inter(over, r) for r in draftB[c]))
    topo.append(["overlap", ";".join(ws), round(area(over) / 100, 1), round((over[0] + over[2]) / 20, 1),
                 round((over[1] + over[3]) / 20, 1)])
    write_csv(TR / "topology_B.csv", ["kind", "wards", "area_m2", "x", "y"], topo)
    T["topology_A_clean"] = True

    # s6 note: the boundary between the two wards either side of the R446 (the row cut between LEA02 and LEA05)
    T["note_wards"] = ["LEA02", "LEA05"]

    # s9 corrected parcels for one townland: one shifted boundary, two parcels merged, one new parcel id
    tb = (cc[1] - 1, rc[1])                 # the townland cut by draft A's stream line
    tl = D.blocks[tb]["name"]
    old = [p for p in D.parcels if p["block"] == tb]
    newp = [dict(p) for p in D.parcels]
    changed = set()
    tp = [p for p in newp if p["block"] == tb]
    # shift the boundary between the first two horizontally adjacent parcels by 30 m (300 dm)
    done = False
    for p1 in tp:
        for p2 in tp:
            r1, r2 = p1["rect"], p2["rect"]
            if r1[2] == r2[0] and r1[1] == r2[1] and r1[3] == r2[3] and r1[0] < xcut < r1[2] and not done:
                p1["rect"] = (r1[0], r1[1], xcut, r1[3])          # the surveyed field boundary is the stream
                p2["rect"] = (xcut, r2[1], r2[2], r2[3])
                changed |= {p1["id"], p2["id"]}
                done = True
    assert done
    for p1 in tp:                       # merge the first vertically adjacent pair not already changed
        for p2 in tp:
            r1, r2 = p1["rect"], p2["rect"]
            if p1 is not p2 and r1[3] == r2[1] and r1[0] == r2[0] and r1[2] == r2[2] and not changed & {p1["id"], p2["id"]}:
                p1["rect"] = (r1[0], r1[1], r1[2], r2[3])
                newp.remove(p2)
                tp.remove(p2)
                changed.add(p1["id"])
                T["merged_away"] = p2["id"]
                break
        if "merged_away" in T:
            break
    write_shp(str(R / "layers") + "/parcels_corrected_" + tl.lower(), parcel_records([p for p in newp if p["block"] == tb]), PF)
    write_prj(str(R / "layers") + "/parcels_corrected_" + tl.lower())
    T["corrected_townland"] = tl
    T["recomputed"] = len(changed)
    T["reused"] = len(ids(D.parcels)) - len(changed) - 1
    curN = {p["id"]: ward_of(assign(D, current, p), True) for p in ids(newp)}
    AN = {p["id"]: ward_of(assign(D, draftA, p), True) for p in ids(newp)}
    p_elecN = {}
    blk = {p["id"]: p["block"] for p in D.parcels}
    for q in pts:
        hit = q["parcel"]
        if blk[q["parcel"]] == tb:
            hit = next(p["id"] for p in tp if p["rect"][0] <= q["x"] < p["rect"][2] and p["rect"][1] <= q["y"] < p["rect"][3])
        p_elecN[hit] = p_elecN.get(hit, 0) + el[q["id"]]
    rows = [[pid, curN[pid][0], AN[pid][0], p_elecN.get(pid, 0), "yes" if AN[pid][1] else "no"]
            for pid in sorted(curN) if AN[pid][0] != curN[pid][0] or AN[pid][1]]
    write_csv(TR / "switch_A_corrected.csv", ["parcel_id", "old_ward", "new_ward", "electors", "split"], rows)

    # committee notes and pack request
    (R / "committee/minutes_2026-11-27.txt").write_text(
        "Boundary committee, 27 November 2026 (extract)\n\n"
        "Item 4. Draft A received from the consultants (no projection file; they confirm it is ITM).\n"
        "Item 5. Members asked that the line between LEA02 and LEA05 follow the R446 for its whole length; the\n"
        "reason should stay attached to that stretch of boundary whatever drafts follow.\n"
        "Item 6. Cllr Ward and Cllr Keane each tabled an edit to the north-east corner of draft B (B2 and B3).\n"
        "The committee will choose at the next meeting; both are to be kept as tabled.\n"
        "Item 7. Quota: total electors on the 2026 register divided by six; each area within plus or minus 10 %.\n")
    (R / "committee/pack_request.txt").write_text(
        "What the clerk needs for the meeting pack (email from the clerk, 2026-12-08):\n\n"
        "- switch list: parcel, townland, current area, proposed area, electors at the parcel's address points\n"
        "- area table: hectares to two decimals, electors, deviation from quota in per cent to one decimal\n"
        "- slivers for review, with area and width, not counted as moves\n"
        "- the proposed areas as one GeoJSON file that QGIS opens and that gives the same table again\n"
        "Please stop sending the old CSV-only export; members keep using the wrong one.\n")
    (R / "survey_note_slivers.txt").write_text(
        "From the survey section (M. Dolan), re draft A:\n\n"
        "The consultant's lines were digitised off the 1:5000 base and wobble by a few tens of centimetres along\n"
        "field boundaries. We do not survey to better than half a metre, so treat any piece of a parcel narrower than\n"
        "0.5 m (width = 2 x area / perimeter) as a sliver: list it for review with its area and width, and do not let\n"
        "it move the parcel or make it 'split'.\n")
    (R / "README_aoife.txt").write_text(
        "Rules for wardshift (Aoife, GIS)\n\n"
        "All layers are ITM (EPSG:2157), metres. A draft with no .prj is ITM unless the consultant says otherwise;\n"
        "report it as unknown and carry on only when told it is ITM.\n"
        "A parcel's area in a layer is the ward holding the largest part of it. Pieces under 0.01 m2 are numerical\n"
        "noise. A parcel is split when it has pieces in more than one ward.\n"
        "Electors: the 2026 register count at each address point, counted with the parcel the point is in; points in\n"
        "parcels without an id are counted by location.\n"
        "Quota: total electors / 6; deviation = (electors - quota) / quota.\n"
        "Topology: the final set must cover the district (the union of the current areas) exactly: report gaps and\n"
        "overlaps with their area and centre.\n"
        "Corrections: a parcel whose id and geometry are unchanged keeps its earlier result (reused); changed or new\n"
        "parcels are recomputed; a parcel id that no longer exists is dropped.\n")

    # hidden: a small draft C for the s2/s4 checks (one townland moved, one wobble elsewhere)
    C_map = dict(cur_of_block)
    hb = (cc[2], nr - 1)
    C_map[hb] = cur_of_block[(hb[0] - 1, hb[1])]
    wb2 = (cc[2] - 1, 0)
    c2 = D.blocks[wb2]["cell"]
    ys2 = sorted({p["rect"][1] for p in D.parcels if p["block"] == wb2} - {D.blocks[wb2]["inner"][1]})
    e2 = ys2[len(ys2) // 2]
    nbw = cur_of_block[(wb2[0] + 1, wb2[1])]
    C_extra = [(cur_of_block[wb2], (c2[0] + 2_000, e2 - 2, c2[0] + 3_500, e2), "remove"),
               (nbw, (c2[0] + 2_000, e2 - 2, c2[0] + 3_500, e2), "add")]
    draftC = layer_from(C_map, C_extra)
    write_shp(str(CI / "draft_C"), ward_records(draftC), WF)
    write_prj(str(CI / "draft_C"))
    Cs = assignments(draftC, D.parcels, True)
    rows = [[pid, cur[pid][0], Cs[pid][0], p_elec.get(pid, 0), "yes" if Cs[pid][1] else "no"]
            for pid in sorted(cur) if Cs[pid][0] != cur[pid][0] or Cs[pid][1]]
    write_csv(TR / "switch_C.csv", ["parcel_id", "old_ward", "new_ward", "electors", "split"], rows)
    write_csv(TR / "moves_C.csv", ["parcel_id", "old_ward", "new_ward", "electors"], [r[:4] for r in rows if r[1] != r[2]])
    sl = []
    for p in ids(D.parcels):
        for w, ps in assign(D, draftC, p).items():
            for ar, wd in ps:
                if ar >= NOISE_A and wd < SLIVER_W:
                    sl.append([p["id"], w, round(ar, 2), round(wd, 3)])
    write_csv(TR / "slivers_C.csv", ["parcel_id", "ward", "area_m2", "width_m"], sorted(sl))
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
