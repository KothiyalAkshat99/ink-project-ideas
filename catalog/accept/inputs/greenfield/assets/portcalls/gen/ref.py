"""Reference port-call calculation for portcalls (truth only; the product is written in Rust).

Rules are the persona's, quoted in the idea file's session intents:
- cleaning: SOG 102.3 means "not available" (row dropped), rows with the same MMSI and timestamp keep the first,
  positions sorted by time per vessel; cargo and tanker types only (AIS ship type 70-89);
- a visit is a maximal run of consecutive cleaned positions inside the same berth or anchorage polygon;
- s2: a visit is a stay if any position in it has SOG below 0.5 kn;
- s4 (fix): a stay must also last at least 30 minutes (first to last position), and a position that implies more than
  40 kn from the previous kept position is dropped as a jump;
- a port call starts at the arrival at an anchorage stay followed by a berth stay (or directly at the berth stay) and
  ends at the departure from the last berth stay before the vessel is next seen outside the port polygons for more than
  2 hours or at an anchorage; berth-to-berth shifts stay in the same call;
- wait = first berth arrival - anchorage arrival; dwell = sum of berth stay durations;
- calls whose first stay begins at the vessel's first position in the data, or whose last stay ends at its last
  position, are open (no wait/dwell reported for the open side).
"""
import csv, glob, io, json, math, zipfile
from datetime import datetime, timedelta


def parse_ts(s):
    return datetime.fromisoformat(s)


def hav(a, b, c, d):
    p = math.radians
    x = math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(x))


def load_rows(paths):
    for path in paths:
        if path.endswith(".zip"):
            z = zipfile.ZipFile(path)
            for n in z.namelist():
                with z.open(n) as f:
                    yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))
        else:
            with open(path, newline="") as f:
                yield from csv.DictReader(f)


def tracks(rows, stats=None):
    st = stats if stats is not None else {}
    T, info = {}, {}
    for r in rows:
        try:
            vt = int(float(r["VesselType"])) if r["VesselType"] else -1
        except ValueError:
            vt = -1
        if not 70 <= vt <= 89:
            st["not_cargo_tanker"] = st.get("not_cargo_tanker", 0) + 1
            continue
        try:
            sog = float(r["SOG"])
            la, lo = float(r["LAT"]), float(r["LON"])
        except ValueError:
            st["unparseable"] = st.get("unparseable", 0) + 1
            continue
        if sog >= 102.3:
            st["sog_not_available"] = st.get("sog_not_available", 0) + 1
            continue
        if not (-90 <= la <= 90 and -180 <= lo <= 180):
            st["bad_position"] = st.get("bad_position", 0) + 1
            continue
        T.setdefault(r["MMSI"], {})
        ts = parse_ts(r["BaseDateTime"])
        if ts in T[r["MMSI"]]:
            st["duplicate"] = st.get("duplicate", 0) + 1
            continue
        T[r["MMSI"]][ts] = (ts, la, lo, sog)
        info[r["MMSI"]] = r["VesselName"]
    out = {m: sorted(v.values()) for m, v in T.items()}
    st["positions"] = sum(len(v) for v in out.values())
    st["vessels"] = len(out)
    return out, info


def drop_jumps(pts, kn=40.0):
    keep, n = [], 0
    for p in pts:
        if keep:
            q = keep[-1]
            dt = (p[0] - q[0]).total_seconds()
            if dt <= 0 or hav(q[1], q[2], p[1], p[2]) / dt * 1.943844 > kn:
                n += 1
                continue
        keep.append(p)
    return keep, n


class Zones:
    def __init__(self, features, day=None):
        self.z, self.replaces = [], {}
        for f in features:
            pr = f["properties"]
            if day is not None:
                if pr.get("valid_from") and day < pr["valid_from"]:
                    continue
                if pr.get("valid_to") and day > pr["valid_to"]:
                    continue
            ring = f["geometry"]["coordinates"][0]
            self.z.append((pr["id"], pr["kind"], ring))
            if pr.get("replaces"):
                self.replaces[pr["id"]] = pr["replaces"]

    def at(self, la, lo):
        for zid, kind, ring in self.z:
            if inside(ring, lo, la):
                return zid, kind
        return None, None


def inside(ring, x, y):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def stays(pts, zones_for, min_minutes=0):
    """visits -> stays: list of (zone, kind, start, end, open_start, open_end)."""
    runs = []
    cur = None
    for i, p in enumerate(pts):
        zs = zones_for(p[0])
        zid, kind = zs.at(p[1], p[2])
        if cur and (zid == cur["zone"] or (zid and zs.replaces.get(zid) == cur["zone"])):
            cur["pts"].append(p)
            continue
        if cur:
            runs.append(cur)
        cur = {"zone": zid, "kind": kind, "pts": [p], "i0": i} if zid else None
    if cur:
        runs.append(cur)
    out = []
    for r in runs:
        ps = r["pts"]
        if not any(p[3] < 0.5 for p in ps):
            continue
        if (ps[-1][0] - ps[0][0]).total_seconds() < min_minutes * 60:
            continue
        out.append({"zone": r["zone"], "kind": r["kind"], "start": ps[0][0], "end": ps[-1][0],
                    "open_start": ps[0] is pts[0], "open_end": ps[-1] is pts[-1]})
    return out


def calls(mmsi, name, st):
    res, cur, anch = [], None, None
    for s in st:
        if s["kind"] == "anchorage":
            if cur:
                res.append(cur)
                cur = None
            anch = s
            continue
        if cur and (s["start"] - cur["berths"][-1]["end"]) <= timedelta(hours=2):
            cur["berths"].append(s)
            continue
        if cur:
            res.append(cur)
        cur = {"mmsi": mmsi, "name": name, "anchorage": anch, "berths": [s]}
        anch = None
    if cur:
        res.append(cur)
    out = []
    for c in res:
        b0, b1, a = c["berths"][0], c["berths"][-1], c["anchorage"]
        rec = {"mmsi": c["mmsi"], "name": c["name"], "berths": [b["zone"] for b in c["berths"]],
               "berth_arrival": None if b0["open_start"] else b0["start"].isoformat(),
               "berth_departure": None if b1["open_end"] else b1["end"].isoformat(),
               "anchorage": a["zone"] if a else None,
               "anchorage_arrival": (None if a["open_start"] else a["start"].isoformat()) if a else None}
        rec["wait_hours"] = round((b0["start"] - a["start"]).total_seconds() / 3600, 2) if a and not a["open_start"] and not b0["open_start"] else None
        rec["dwell_hours"] = (round(sum((b["end"] - b["start"]).total_seconds() for b in c["berths"]) / 3600, 2)
                              if not b0["open_start"] and not b1["open_end"] else None)
        rec["open"] = bool(b0["open_start"] or b1["open_end"])
        out.append(rec)
    return out


def register(paths, features, min_minutes=0, jumps=False, versioned=False, stats=None):
    T, info = tracks(load_rows(paths), stats)
    cache = {}

    def zones_for(ts):
        if not versioned:
            return cache.setdefault(None, Zones(features))
        day = ts.date().isoformat()
        if day not in cache:
            cache[day] = Zones(features, day)
        return cache[day]

    allcalls, nj, allstays = [], 0, {}
    for m in sorted(T):
        pts = T[m]
        if jumps:
            pts, k = drop_jumps(pts)
            nj += k
        st = stays(pts, zones_for, min_minutes)
        allstays[m] = st
        allcalls += calls(m, info[m], st)
    if stats is not None:
        stats["jumps_dropped"] = nj
    return allcalls, allstays


def occupancy(allstays):
    per = {}
    for m, st in allstays.items():
        for s in st:
            if s["kind"] != "berth":
                continue
            per.setdefault(s["zone"], []).append((s["start"], s["end"]))
    occ = {}
    for z, iv in per.items():
        iv.sort()
        merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        for a, b in merged:
            t = a
            while t < b:
                dend = datetime(t.year, t.month, t.day) + timedelta(days=1)
                e = min(b, dend)
                k = t.date().isoformat()
                occ.setdefault(z, {}).setdefault(k, 0.0)
                occ[z][k] += (e - t).total_seconds() / 3600
                t = e
    return {z: {k: round(v, 2) for k, v in d.items()} for z, d in occ.items()}
