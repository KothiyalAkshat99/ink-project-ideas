"""Small stdlib geometry helpers for the accumulate generator: rectangle clipping, an indexed even-odd point-in-polygon
test, distances in metres (haversine, R = 6371.0088 km) and a minimal shapefile/dbf reader for TIGER zips."""
import io, math, struct, zipfile

R_KM = 6371.0088


def rings_of(geom):
    if not geom:
        return []
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return list(geom["coordinates"])          # list of polygons, each a list of rings


def clip_ring(ring, box):
    """Sutherland-Hodgman against an axis-aligned box (x0, y0, x1, y1); coordinates rounded to 6 decimals."""
    x0, y0, x1, y1 = box

    def clip(pts, inside, inter):
        out = []
        n = len(pts)
        for i in range(n):
            cur, prev = pts[i], pts[i - 1]
            ci, pi = inside(cur), inside(prev)
            if ci:
                if not pi:
                    out.append(inter(prev, cur))
                out.append(cur)
            elif pi:
                out.append(inter(prev, cur))
        return out

    def ix(xc):
        return lambda a, b: (xc, a[1] + (b[1] - a[1]) * (xc - a[0]) / (b[0] - a[0]))

    def iy(yc):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]), yc)

    pts = [tuple(p) for p in ring[:-1]] if ring and ring[0] == ring[-1] else [tuple(p) for p in ring]
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not pts:
            break
        pts = clip(pts, inside, inter)
    pts = [(round(x, 6), round(y, 6)) for x, y in pts]
    ded = []
    for p in pts:
        if not ded or ded[-1] != p:
            ded.append(p)
    if len(ded) > 1 and ded[0] == ded[-1]:
        ded.pop()
    if len(ded) < 3:
        return None
    return [list(p) for p in ded] + [list(ded[0])]


def clip_geom(geom, box):
    polys = []
    for poly in rings_of(geom):
        shell = clip_ring(poly[0], box)
        if not shell:
            continue
        holes = [h for h in (clip_ring(r, box) for r in poly[1:]) if h]
        polys.append([shell] + holes)
    if not polys:
        return None
    return {"type": "Polygon", "coordinates": polys[0]} if len(polys) == 1 else {"type": "MultiPolygon", "coordinates": polys}


class Index:
    """Even-odd point-in-polygon over many features, edges bucketed by latitude rows."""

    def __init__(self, feats, rows=400):
        self.feats = feats
        ys = [p[1] for f in feats for poly in rings_of(f["geometry"]) for r in poly for p in r]
        self.y0, self.y1 = min(ys), max(ys)
        self.n = rows
        self.h = (self.y1 - self.y0) / rows or 1
        self.edges = []          # per feature: dict row -> list of edges
        self.bbox = []
        for f in feats:
            d = {}
            xs, yy = [], []
            for poly in rings_of(f["geometry"]):
                for r in poly:
                    for a, b in zip(r, r[1:]):
                        lo, hi = min(a[1], b[1]), max(a[1], b[1])
                        for k in range(self._row(lo), self._row(hi) + 1):
                            d.setdefault(k, []).append((a[0], a[1], b[0], b[1]))
                        xs += [a[0]]
                        yy += [a[1]]
            self.edges.append(d)
            self.bbox.append((min(xs), min(yy), max(xs), max(yy)) if xs else None)

    def _row(self, y):
        return max(0, min(self.n - 1, int((y - self.y0) / self.h)))

    def contains(self, i, x, y):
        bb = self.bbox[i]
        if not bb or not (bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3]):
            return False
        c = False
        for ax, ay, bx, by in self.edges[i].get(self._row(y), ()):
            if (ay > y) != (by > y):
                xi = ax + (y - ay) * (bx - ax) / (by - ay)
                if xi > x:
                    c = not c
        return c

    def hits(self, x, y):
        return [i for i in range(len(self.feats)) if self.contains(i, x, y)]

    def near_edge(self, i, x, y, tol):
        """True when (x, y) is within tol degrees of any edge of feature i (cheap, row-local)."""
        for k in (self._row(y - tol), self._row(y), self._row(y + tol)):
            for ax, ay, bx, by in self.edges[i].get(k, ()):
                if seg_dist_deg(x, y, ax, ay, bx, by) < tol:
                    return True
        return False


def seg_dist_deg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(a))


def dist_to_polyline_km(lat, lon, line, steps=400):
    """Distance from a point to a lat/lon polyline: haversine to the closest of densified points (steps per segment)."""
    best = 1e18
    for (la1, lo1), (la2, lo2) in zip(line, line[1:]):
        for k in range(steps + 1):
            t = k / steps
            best = min(best, haversine_km(lat, lon, la1 + (la2 - la1) * t, lo1 + (lo2 - lo1) * t))
    return best


def read_shp_zip(path, stem):
    """Polygons (type 5) and dbf records from a TIGER/cartographic boundary zip."""
    z = zipfile.ZipFile(path)
    shp = z.read(stem + ".shp")
    dbf = z.read(stem + ".dbf")
    # dbf
    nrec, hlen, rlen = struct.unpack("<IHH", dbf[4:12])
    fields, off = [], 32
    while dbf[off] != 0x0D:
        name = dbf[off:off + 11].split(b"\0")[0].decode()
        fields.append((name, dbf[off + 16]))
        off += 32
    recs = []
    for k in range(nrec):
        r = dbf[hlen + k * rlen + 1: hlen + (k + 1) * rlen]
        o, rec = 0, {}
        for name, ln in fields:
            rec[name] = r[o:o + ln].decode("latin-1").strip()
            o += ln
        recs.append(rec)
    # shp
    geoms, off = [], 100
    while off < len(shp):
        _, clen = struct.unpack(">ii", shp[off:off + 8])
        body = shp[off + 8: off + 8 + clen * 2]
        off += 8 + clen * 2
        st = struct.unpack("<i", body[:4])[0]
        if st != 5:
            geoms.append(None)
            continue
        nparts, npts = struct.unpack("<ii", body[36:44])
        parts = list(struct.unpack(f"<{nparts}i", body[44:44 + 4 * nparts]))
        pts = struct.unpack(f"<{2 * npts}d", body[44 + 4 * nparts: 44 + 4 * nparts + 16 * npts])
        xy = [(pts[2 * i], pts[2 * i + 1]) for i in range(npts)]
        rings = [xy[a:b] for a, b in zip(parts, parts[1:] + [npts])]
        geoms.append(rings)
    return list(zip(recs, geoms))


def ring_area(r):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) / 2


def shp_rings_to_geojson(rings):
    """Shapefile rings (outer clockwise, holes counter-clockwise) to a GeoJSON (Multi)Polygon, 6 decimals."""
    polys = []
    for r in rings:
        rr = [[round(x, 6), round(y, 6)] for x, y in r]
        if ring_area(r) < 0:          # clockwise in shapefile terms = outer ring
            polys.append([rr])
        elif polys:
            polys[-1].append(rr)
    return {"type": "Polygon", "coordinates": polys[0]} if len(polys) == 1 else {"type": "MultiPolygon", "coordinates": polys}
