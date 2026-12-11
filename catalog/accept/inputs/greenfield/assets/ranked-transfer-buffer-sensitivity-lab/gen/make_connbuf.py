#!/usr/bin/env python3
"""connbuf assets: a fictional western-Norway feeder bus network meeting an hourly rail line.

Writes samples/ (GTFS zips, transfers, AVL + rail actuals, survey counts, option and scenario YAML, GTFS-Realtime
TripUpdates snapshots, pathways feed, the year-long network archive), check_inputs/ and truth/ (reference results
computed from the written files by the house rules). Python 3 stdlib only. Seeded, deterministic.
Usage: python3 -I gen/make_connbuf.py [--skip-year]
"""
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import random
import shutil
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 2207
WINDOW = 900                      # a connection: departure 0..15 min after arrival
DEFAULT_MT = {"VSG": 240, "EIK": 180}  # station default minimum transfer (s); others 180
TZ = dt.timezone(dt.timedelta(hours=2))  # CEST, for 2026-04-14 realtime only


def hhmmss(x):
    return f"{x // 3600:02d}:{x % 3600 // 60:02d}:{x % 60:02d}"


def secs(t):
    h, m, s = map(int, t.split(":"))
    return h * 3600 + m * 60 + s


def rng_for(*key):
    return random.Random("-".join(map(str, (SEED,) + key)))


# ------------------------------------------------------------------ network
RAIL = [("STR", "Strandvik"), ("VSG", "Vossgata"), ("EIK", "Eikeland"), ("SUN", "Sundmo"), ("HOV", "Hovland")]
N_OFF = {"STR": (0, 0), "VSG": (16, 18), "EIK": (35, 36), "SUN": (52, 53), "HOV": (63, 63)}
S_OFF = {"HOV": (0, 0), "SUN": (11, 12), "EIK": (28, 29), "VSG": (45, 47), "STR": (65, 65)}
LAT = {"STR": (61.012, 5.402), "VSG": (61.054, 5.468), "EIK": (61.101, 5.531), "SUN": (61.149, 5.602), "HOV": (61.187, 5.660)}

SMALL_BUS = {
    # route: (station, inbound stop names, inbound arrival minutes past the hour, outbound minutes, hours in, hours out)
    "410": ("VSG", ["Bjørkhaug", "Hamrevegen", "Skeisvingen", "Kyrkjebakken"], [31], [58], range(6, 23), range(6, 24)),
    "412": ("VSG", ["Lien", "Lienskiftet", "Myrvoll", "Torget"], [28, 45], [25, 55], range(6, 23), range(6, 23)),
    "415": ("EIK", ["Nesbø", "Nesbøkrysset", "Hagen skule", "Eikeland sentrum"], [52], [38], range(6, 23), range(6, 23)),
}
BUS_OFF = [0, 6, 13, 20, 26]


def base_tables():
    return {"agency": [], "stops": [], "routes": [], "trips": [], "stop_times": [], "calendar": [], "calendar_dates": []}


def add_rail(tb, service="HVERDAG"):
    for code, name in RAIL:
        lat, lon = LAT[code]
        tb["stops"].append(dict(stop_id=code, stop_name=f"{name} stasjon", stop_lat=lat, stop_lon=lon, location_type=1,
                                parent_station="", platform_code=""))
        for p in (1, 2):
            tb["stops"].append(dict(stop_id=f"{code}:{p}", stop_name=f"{name} stasjon", stop_lat=lat, stop_lon=lon + 0.0004 * p,
                                    location_type=0, parent_station=code, platform_code=str(p)))
    tb["routes"].append(dict(route_id="L4", agency_id="JBV", route_short_name="L4", route_long_name="Strandvik–Hovland",
                             route_type=2))
    for h in range(6, 23):
        tid = f"L4-N-{h:02d}24"
        tb["trips"].append(dict(route_id="L4", service_id=service, trip_id=tid, trip_headsign="Hovland", direction_id=0,
                                trip_short_name=str(1800 + h)))
        for i, (code, _) in enumerate(RAIL):
            a, d = N_OFF[code]
            tb["stop_times"].append(dict(trip_id=tid, arrival_time=hhmmss(h * 3600 + 24 * 60 + a * 60),
                                         departure_time=hhmmss(h * 3600 + 24 * 60 + d * 60), stop_id=f"{code}:1", stop_sequence=i + 1))
    starts = [(h, 5, str(1900 + h)) for h in range(6, 24)] + [(23, 45, "1925")]
    for h, m, no in starts:
        tid = f"L4-S-{h:02d}{m:02d}"
        tb["trips"].append(dict(route_id="L4", service_id=service, trip_id=tid, trip_headsign="Strandvik", direction_id=1,
                                trip_short_name=no))
        for i, (code, _) in enumerate(reversed(RAIL)):
            a, d = S_OFF[code]
            tb["stop_times"].append(dict(trip_id=tid, arrival_time=hhmmss(h * 3600 + m * 60 + a * 60),
                                         departure_time=hhmmss(h * 3600 + m * 60 + d * 60), stop_id=f"{code}:2", stop_sequence=i + 1))


def add_bus(tb, route, station, names, ins, outs, hours_in, hours_out, service, extra_out=(), lat0=None, prefix=None):
    bay = f"{station}:B1"
    if not any(s["stop_id"] == bay for s in tb["stops"]):
        lat, lon = LAT[station]
        nm = dict(RAIL)[station]
        tb["stops"].append(dict(stop_id=bay, stop_name=f"{nm} stasjon", stop_lat=lat - 0.0005, stop_lon=lon, location_type=0,
                                parent_station=station, platform_code="B1"))
    ids = []
    lat, lon = lat0 or LAT[station]
    for k, nm in enumerate(names):
        sid = f"{prefix or route}{k + 1:02d}"
        ids.append(sid)
        tb["stops"].append(dict(stop_id=sid, stop_name=nm, stop_lat=round(lat - 0.01 * (4 - k), 5),
                                stop_lon=round(lon - 0.013 * (4 - k), 5), location_type=0, parent_station="", platform_code=""))
    tb["routes"].append(dict(route_id=route, agency_id="KRB", route_short_name=route,
                             route_long_name=f"{names[0]} – {dict(RAIL)[station]} stasjon", route_type=3))
    for h in hours_in:
        for m in ins:
            arr = h * 3600 + m * 60
            start = arr - BUS_OFF[-1] * 60
            tid = f"{route}-I-{hhmmss(start)[:5].replace(':', '')}"
            tb["trips"].append(dict(route_id=route, service_id=service, trip_id=tid,
                                    trip_headsign=f"{dict(RAIL)[station]} stasjon", direction_id=1, trip_short_name=""))
            for i, sid in enumerate(ids + [bay]):
                t = start + BUS_OFF[i] * 60
                tb["stop_times"].append(dict(trip_id=tid, arrival_time=hhmmss(t), departure_time=hhmmss(t), stop_id=sid,
                                             stop_sequence=i + 1))
    deps = [h * 3600 + m * 60 for h in hours_out for m in outs] + list(extra_out)
    for start in sorted(deps):
        tid = f"{route}-U-{hhmmss(start)[:5].replace(':', '')}"
        tb["trips"].append(dict(route_id=route, service_id=service, trip_id=tid, trip_headsign=names[0], direction_id=0,
                                trip_short_name=""))
        for i, sid in enumerate([bay] + ids[::-1]):
            t = start + BUS_OFF[i] * 60
            tb["stop_times"].append(dict(trip_id=tid, arrival_time=hhmmss(t), departure_time=hhmmss(t), stop_id=sid,
                                         stop_sequence=i + 1))


def small_feed(start="20260302", end="20260626", cancel412=("20260313",), calendar=True):
    tb = base_tables()
    tb["agency"] = [dict(agency_id="KRB", agency_name="Kvamsfjord Rutebil", agency_url="https://kvamsfjord-rutebil.invalid/",
                         agency_timezone="Europe/Oslo", agency_lang="no"),
                    dict(agency_id="JBV", agency_name="Regiontog Vest", agency_url="https://regiontog-vest.invalid/",
                         agency_timezone="Europe/Oslo", agency_lang="no")]
    add_rail(tb)
    for r, (st, names, ins, outs, hi, ho) in SMALL_BUS.items():
        add_bus(tb, r, st, names, ins, outs, hi, ho, "HVERDAG-412" if r == "412" else "HVERDAG",
                extra_out=[24 * 3600 + 40 * 60] if r == "410" else ())
    for sid in ("HVERDAG", "HVERDAG-412"):
        tb["calendar"].append(dict(service_id=sid, monday=1, tuesday=1, wednesday=1, thursday=1, friday=1, saturday=0,
                                   sunday=0, start_date=start, end_date=end))
    for d in cancel412:
        tb["calendar_dates"].append(dict(service_id="HVERDAG-412", date=d, exception_type=2))
    if not calendar:
        cal = tb.pop("calendar")
        tb["calendar_dates"] = []
        for c in cal:
            for d in service_dates(c["start_date"], c["end_date"]):
                if not (c["service_id"] == "HVERDAG-412" and d in cancel412):
                    tb["calendar_dates"].append(dict(service_id=c["service_id"], date=d, exception_type=1))
    return tb


def service_dates(a, b):
    d, e = dt.date(int(a[:4]), int(a[4:6]), int(a[6:])), dt.date(int(b[:4]), int(b[4:6]), int(b[6:]))
    out = []
    while d <= e:
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d += dt.timedelta(days=1)
    return out


COLS = {
    "agency": ["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"],
    "stops": ["stop_id", "stop_name", "stop_lat", "stop_lon", "location_type", "parent_station", "platform_code"],
    "routes": ["route_id", "agency_id", "route_short_name", "route_long_name", "route_type"],
    "trips": ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id", "trip_short_name"],
    "stop_times": ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"],
    "calendar": ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date",
                 "end_date"],
    "calendar_dates": ["service_id", "date", "exception_type"],
    "transfers": ["from_stop_id", "to_stop_id", "transfer_type", "min_transfer_time"],
    "pathways": ["pathway_id", "from_stop_id", "to_stop_id", "pathway_mode", "is_bidirectional", "traversal_time"],
    "feed_info": ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date", "feed_version"],
}


def csv_text(name, rows):
    b = io.StringIO()
    w = csv.DictWriter(b, COLS[name], lineterminator="\r\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def write_zip(path, tb, version):
    path.parent.mkdir(parents=True, exist_ok=True)
    tb = dict(tb)
    tb["feed_info"] = [dict(feed_publisher_name="Kvamsfjord Rutebil", feed_publisher_url="https://kvamsfjord-rutebil.invalid/",
                            feed_lang="no", feed_start_date=min(c["start_date"] for c in tb["calendar"]) if tb.get("calendar")
                            else min(c["date"] for c in tb["calendar_dates"]),
                            feed_end_date=max(c["end_date"] for c in tb["calendar"]) if tb.get("calendar")
                            else max(c["date"] for c in tb["calendar_dates"]), feed_version=version)]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in COLS:
            if name in tb:
                zi = zipfile.ZipInfo(f"{name}.txt", date_time=(2026, 3, 1, 6, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                z.writestr(zi, ("﻿" if name == "stops" else "") + csv_text(name, tb[name]))


# ------------------------------------------------------------------ reading (reference side, from the files)
def read_feed(path):
    tb = {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            txt = z.read(n).decode("utf-8-sig")
            tb[n[:-4]] = list(csv.DictReader(io.StringIO(txt)))
    return tb


class Feed:
    def __init__(self, tb, transfers=None, pathways=None, outage=(), step_free=False):
        self.tb = tb
        self.parent = {s["stop_id"]: (s["parent_station"] or s["stop_id"]) for s in tb["stops"]}
        self.interchange = {s["stop_id"] for s in tb["stops"] if s["location_type"] == "1"}
        self.trip = {t["trip_id"]: t for t in tb["trips"]}
        self.route_type = {r["route_id"]: r["route_type"] for r in tb["routes"]}
        self.st = defaultdict(list)
        for r in tb["stop_times"]:
            self.st[r["trip_id"]].append(r)
        for v in self.st.values():
            v.sort(key=lambda r: int(r["stop_sequence"]))
        self.transfers = {}
        self.flagged = []
        for r in transfers or []:
            self.transfers[(r["from_stop_id"], r["to_stop_id"])] = (int(r["transfer_type"]), int(r["min_transfer_time"] or 0))
        self.paths = None
        if pathways:
            self.paths = defaultdict(list)
            for p in pathways:
                if p["pathway_id"] in outage:
                    continue
                if step_free and p["pathway_mode"] in ("2", "4"):
                    continue
                t = int(p["traversal_time"])
                self.paths[p["from_stop_id"]].append((p["to_stop_id"], t))
                if p["is_bidirectional"] == "1":
                    self.paths[p["to_stop_id"]].append((p["from_stop_id"], t))
        self.dates = self._dates()

    def _dates(self):
        out = defaultdict(set)
        for c in self.tb.get("calendar", []):
            for d in service_dates(c["start_date"], c["end_date"]):
                out[c["service_id"]].add(d)
        for c in self.tb.get("calendar_dates", []):
            (out[c["service_id"]].add if c["exception_type"] == "1" else out[c["service_id"]].discard)(c["date"])
        return out

    def runs(self, trip, date):
        return date in self.dates[self.trip[trip]["service_id"]]

    def path_time(self, a, b):
        if a == b:
            return 0
        import heapq
        dist, h = {a: 0}, [(0, a)]
        while h:
            d, n = heapq.heappop(h)
            if n == b:
                return d
            if d > dist.get(n, 1e18):
                continue
            for m, t in self.paths.get(n, []):
                if d + t < dist.get(m, 1e18):
                    dist[m] = d + t
                    heapq.heappush(h, (d + t, m))
        return None

    def min_transfer(self, station, a, b):
        if self.paths is not None and station == "VSG":
            p = self.path_time(a, b)
            return ("path", None if p is None else p + 60)
        if (a, b) in self.transfers:
            typ, t = self.transfers[(a, b)]
            if typ == 3:
                return ("not possible", None)
            if typ == 2 and t >= 60:
                return ("transfers.txt", t)
            if typ == 2:
                return ("default (transfers.txt value below 60 s)", DEFAULT_MT.get(station, 180))
        return ("default", DEFAULT_MT.get(station, 180))

    def connections(self, shift=None):
        shift = shift or {}
        arr, dep = defaultdict(list), defaultdict(list)
        for tid, rows in self.st.items():
            for i, r in enumerate(rows):
                stn = self.parent[r["stop_id"]]
                if stn not in self.interchange:
                    continue
                if i > 0:
                    arr[stn].append((secs(r["arrival_time"]) + shift.get(tid, 0), tid, r["stop_id"]))
                if i < len(rows) - 1:
                    dep[stn].append((secs(r["departure_time"]) + shift.get(tid, 0), tid, r["stop_id"]))
        out = []
        for stn in sorted(arr):
            for ta, A, sa in sorted(arr[stn]):
                ra = self.trip[A]["route_id"]
                best = {}
                for td, B, sb in dep[stn]:
                    tb = self.trip[B]
                    if tb["route_id"] == ra or not 0 <= td - ta <= WINDOW:
                        continue
                    k = (tb["route_id"], tb["direction_id"])
                    if k not in best or td < best[k][0]:
                        best[k] = (td, B, sb)
                for k in sorted(best):
                    td, B, sb = best[k]
                    src, mt = self.min_transfer(stn, sa, sb)
                    out.append(dict(station=stn, from_trip=A, to_trip=B, from_stop=sa, to_stop=sb, arr=ta, dep=td,
                                    gap=td - ta, min_transfer=mt, source=src,
                                    slack=None if mt is None else td - ta - mt))
        return out


def ckey(c):
    return f"{c['from_trip']}>{c['to_trip']}"


# ------------------------------------------------------------------ simulated operations
def simulate_day(feed, date, incidents=None, rngkey="avl"):
    """Actual arrival/departure (seconds of service day) for every stop of every trip running on date."""
    incidents = incidents or {}
    act = {}
    for tid, rows in sorted(feed.st.items()):
        if not feed.runs(tid, date):
            continue
        rng = rng_for(rngkey, date, tid)
        rail = feed.route_type[feed.trip[tid]["route_id"]] == "2"
        first = feed.parent[rows[0]["stop_id"]] in feed.interchange and not rail
        h = secs(rows[0]["departure_time"]) // 3600
        peak = h in (7, 8, 15, 16)
        if rail:
            d = max(0, rng.gauss(25, 35))
        elif first:
            d = max(0, rng.gauss(8, 20)) + (rng.uniform(120, 300) if rng.random() < 0.05 else 0)
        else:
            d = max(-40, rng.gauss(15, 30))
        out = []
        for i, r in enumerate(rows):
            sa, sd = secs(r["arrival_time"]), secs(r["departure_time"])
            if i > 0:
                inc = rng.gauss(12 if rail else (28 if peak else 14), 22 if rail else (40 if peak else 26))
                d = max(d + inc, -90 if not rail else -20)
            d += incidents.get((tid, i), 0)
            a = round(sa + d)
            if rail:
                dd = max(sd + round(rng.uniform(0, 20)), a + 40 if sd > sa else a)
                d = dd - sd
            else:
                dd = max(a + round(rng.uniform(0, 20)), sd if i == 0 else a)
            out.append((a, dd))
        act[tid] = out
    return act


def stamp(date, x):
    d = dt.datetime.strptime(date, "%Y%m%d") + dt.timedelta(seconds=x)
    return d.strftime("%Y-%m-%dT%H:%M:%S")


def write_avl(path, feed, days, dup=25, gap=0.004):
    """Bus AVL (all bus stops) and returns the per-day actuals of every trip (incl. trains)."""
    rows = []
    for date, act in days:
        for tid in sorted(act):
            if feed.route_type[feed.trip[tid]["route_id"]] == "2":
                continue
            rng = rng_for("avlrow", date, tid)
            veh = 3100 + int(hashlib.md5(f"{tid}{date}".encode()).hexdigest()[:4], 16) % 60
            for i, (r, (a, d)) in enumerate(zip(feed.st[tid], act[tid])):
                blank = rng.random() < gap
                rows.append([f"{date[:4]}-{date[4:6]}-{date[6:]}", str(veh), tid, r["stop_id"], r["stop_sequence"],
                             stamp(date, secs(r["departure_time"])),
                             "" if blank or i == 0 else stamp(date, a),
                             "" if blank or i == len(act[tid]) - 1 else stamp(date, d)])
    rng = rng_for("dups", path.name)
    for k in sorted(rng.sample(range(len(rows)), dup), reverse=True):
        rows.insert(k + 1, list(rows[k]))
    path.parent.mkdir(parents=True, exist_ok=True)
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["operating_day", "vehicle", "trip_id", "stop_id", "stop_sequence", "scheduled", "actual_arrival",
                "actual_departure"])
    w.writerows(rows)
    data = f.getvalue().encode("utf-8")
    path.write_bytes(gzip.compress(data, compresslevel=6, mtime=0) if path.suffix == ".gz" else data)


def clock(x):
    return f"{x // 3600 % 24:02d}:{x % 3600 // 60:02d}:{x % 60:02d}"


def rail_rows(feed, days):
    names = {s["stop_id"]: s["stop_name"].replace(" stasjon", "") for s in feed.tb["stops"]}
    out = []
    for date, act in days:
        for tid in sorted(act):
            t = feed.trip[tid]
            if feed.route_type[t["route_id"]] != "2":
                continue
            for i, (r, (a, d)) in enumerate(zip(feed.st[tid], act[tid])):
                last = i == len(act[tid]) - 1
                out.append([f"{date[:4]}-{date[4:6]}-{date[6:]}", t["trip_short_name"], names[r["stop_id"]],
                            "" if i == 0 else r["arrival_time"][:5] if secs(r["arrival_time"]) < 86400 else clock(secs(r["arrival_time"]))[:5],
                            "" if last else r["departure_time"][:5] if secs(r["departure_time"]) < 86400 else clock(secs(r["departure_time"]))[:5],
                            "" if i == 0 else clock(a), "" if last else clock(d)])
    return out


def write_rail(path, feed, days):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "train", "station", "planned_arr", "planned_dep", "actual_arr", "actual_dep"])
        w.writerows(rail_rows(feed, days))


# reference readers for the actuals (independent of the simulation)
def read_avl(feed, path):
    obs = defaultdict(dict)   # (date, trip) -> {stop_id: (arr, dep)} seconds of service day
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            date = r["operating_day"].replace("-", "")
            base = dt.datetime.strptime(date, "%Y%m%d")

            def s(v):
                return None if not v else int((dt.datetime.strptime(v, "%Y-%m-%dT%H:%M:%S") - base).total_seconds())
            obs[(date, r["trip_id"])][r["stop_id"]] = (s(r["actual_arrival"]), s(r["actual_departure"]))
    return obs


def read_rail(feed, path, obs):
    by_no = {t["trip_short_name"]: t["trip_id"] for t in feed.tb["trips"] if t["trip_short_name"]}
    names = {s["stop_id"]: s["stop_name"].replace(" stasjon", "") for s in feed.tb["stops"]}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tid = by_no[r["train"]]
            date = r["date"].replace("-", "")
            row = next(x for x in feed.st[tid] if names[x["stop_id"]] == r["station"])

            def s(v, planned):
                if not v:
                    return None
                x = secs(v)
                return x + 86400 if x < planned - 43200 else x
            obs[(date, tid)][row["stop_id"]] = (s(r["actual_arr"], secs(row["arrival_time"])),
                                                s(r["actual_dep"], secs(row["departure_time"])))
    return obs


def outcomes(feed, conns, obs, dates, shift=None):
    shift = shift or {}
    res = {}
    for c in conns:
        n = br = 0
        inst = []
        for d in dates:
            if not (feed.runs(c["from_trip"], d) and feed.runs(c["to_trip"], d)):
                continue
            a = obs.get((d, c["from_trip"]), {}).get(c["from_stop"], (None, None))[0]
            b = obs.get((d, c["to_trip"]), {}).get(c["to_stop"], (None, None))[1]
            if a is None or b is None or c["min_transfer"] is None:
                continue
            a += shift.get(c["from_trip"], 0)
            b += shift.get(c["to_trip"], 0)
            n += 1
            broke = b - a < c["min_transfer"]
            br += broke
            inst.append((d, a, b, broke))
        res[ckey(c)] = dict(observed=n, broken=br, instances=inst)
    return res


# ------------------------------------------------------------------ GTFS-Realtime (hand-encoded protobuf wire format)
def varint(n):
    n &= (1 << 64) - 1
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def fld(num, wt, payload):
    key = varint(num << 3 | wt)
    if wt == 0:
        return key + varint(payload)
    return key + varint(len(payload)) + payload


def pb_str(num, s):
    return fld(num, 2, s.encode())


def stop_event(delay=None, time=None, unc=None):
    b = b""
    if delay is not None:
        b += fld(1, 0, delay)
    if time is not None:
        b += fld(2, 0, time)
    if unc is not None:
        b += fld(3, 0, unc)
    return b


def decode(buf):
    """Minimal decoder: returns nested lists of (field, value) with bytes for length-delimited."""
    i, out = 0, []
    while i < len(buf):
        k = 0
        sh = 0
        while True:
            b = buf[i]; i += 1
            k |= (b & 0x7F) << sh; sh += 7
            if b < 0x80:
                break
        num, wt = k >> 3, k & 7
        if wt == 0:
            v = 0; sh = 0
            while True:
                b = buf[i]; i += 1
                v |= (b & 0x7F) << sh; sh += 7
                if b < 0x80:
                    break
            out.append((num, v))
        elif wt == 2:
            ln = 0; sh = 0
            while True:
                b = buf[i]; i += 1
                ln |= (b & 0x7F) << sh; sh += 7
                if b < 0x80:
                    break
            out.append((num, buf[i:i + ln])); i += ln
        else:
            raise ValueError("wire type")
    return out


def signed(v):
    return v - (1 << 64) if v >= 1 << 63 else v


# ------------------------------------------------------------------ house notes
CONNECTIONS_TXT = """Connections at our interchanges (how the planning group counts them), H. Aasland, Feb 2026

- An interchange is a station in stops.txt (location_type 1); the bus bays and platforms are its child stops.
- A planned connection is: a trip arriving at the interchange (not starting there) and the FIRST departure of each
  other route + direction leaving the interchange (not ending there) 0 to 15 minutes later, both inclusive.
  Same route never counts (the train does not connect with itself).
- Minimum transfer time: transfers.txt row for the exact from_stop -> to_stop if there is one; type 3 means not
  possible at all. Otherwise the station default: Vossgata 4 min, Eikeland 3 min, anywhere else 3 min.
  A transfers.txt value under 60 seconds is an export error from the scheduling system: flag it and use the default.
- Slack = departure - arrival - minimum transfer time. Negative slack (or type 3) = impossible as planned.
- Times after midnight stay on the service day: 24:40 is 00:40 the next morning but belongs to the day before.
- A connection breaks on a day when actual departure - actual arrival < minimum transfer time. A day only counts
  if both trips ran that day and both times were recorded. Cancelled service days (calendar_dates) are not breaks.
- Train actuals come from the rail operator's file by train number and station name, clock times only.
"""

MODEL_TXT = """What-if model for buffer options (agreed with the data team)

- Delays replay: a shifted trip keeps the delay it had that day, so actual = recorded actual + shift.
- The connections are the ones today's timetable promises (same arriving trip, same departing trip), even if a
  shift would move them outside the 15-minute window.
- Riders: the survey's average transferring passengers per weekday for that connection; a connection not in the
  survey has 0. When a connection breaks, everyone transferring misses it (no partial misses).
- Passengers lost = sum over observed days of riders on broken connections. Round only when printing (1 decimal).
"""


def write_notes():
    (S / "s2" / "notes").mkdir(parents=True, exist_ok=True)
    (S / "s2" / "notes" / "CONNECTIONS.txt").write_text(CONNECTIONS_TXT, encoding="utf-8")
    (S / "s4" / "notes").mkdir(parents=True, exist_ok=True)
    (S / "s4" / "notes" / "MODEL.txt").write_text(MODEL_TXT, encoding="utf-8")


TRANSFERS = [
    dict(from_stop_id="VSG:B1", to_stop_id="VSG:1", transfer_type=2, min_transfer_time=180),
    dict(from_stop_id="VSG:B1", to_stop_id="VSG:2", transfer_type=2, min_transfer_time=480),
    dict(from_stop_id="VSG:2", to_stop_id="VSG:B1", transfer_type=2, min_transfer_time=0),
    dict(from_stop_id="EIK:2", to_stop_id="EIK:B1", transfer_type=2, min_transfer_time=240),
    dict(from_stop_id="EIK:B1", to_stop_id="EIK:1", transfer_type=2, min_transfer_time=120),
    dict(from_stop_id="EIK:B1", to_stop_id="EIK:2", transfer_type=3, min_transfer_time=""),
]

PATHWAYS = [
    ("VSG-P-01", "VSG:B1", "VSG:N1", 1, 1, 45), ("VSG-P-02", "VSG:N1", "VSG:1", 1, 1, 40),
    ("VSG-P-03", "VSG:N1", "VSG:FB", 2, 1, 30), ("VSG-P-04", "VSG:FB", "VSG:2", 2, 1, 30),
    ("VSG-P-L1", "VSG:N1", "VSG:FB", 5, 1, 50), ("VSG-P-L2", "VSG:FB", "VSG:2", 5, 1, 50),
    ("VSG-P-05", "VSG:2", "VSG:E1", 7, 0, 20), ("VSG-P-06", "VSG:E1", "VSG:B1", 1, 1, 180),
    ("VSG-P-07", "VSG:B1", "VSG:U1", 1, 1, 260), ("VSG-P-08", "VSG:U1", "VSG:2", 1, 1, 150),
]


def fmt_conn(c):
    return dict(key=ckey(c), station=c["station"], arr=hhmmss(c["arr"]), dep=hhmmss(c["dep"]), gap_s=c["gap"],
                min_transfer_s=c["min_transfer"], source=c["source"], slack_s=c["slack"])


# ------------------------------------------------------------------ sessions
def main():
    skip_year = "--skip-year" in sys.argv
    for d in (S, T, C):
        if d.exists():
            if d == S and skip_year:
                for sub in d.iterdir():
                    if sub.name != "s9":
                        shutil.rmtree(sub)
                continue
            if d == T and skip_year and (T / "s9.json").exists():
                keep = (T / "s9.json").read_bytes()
                shutil.rmtree(d)
                T.mkdir(parents=True)
                (T / "s9.json").write_bytes(keep)
                continue
            shutil.rmtree(d)
    T.mkdir(parents=True, exist_ok=True)
    C.mkdir(parents=True)
    write_notes()
    truth = {}

    # s1 feed
    feed_path = S / "s1" / "gtfs" / "rutedata-2026-vaar.zip"
    write_zip(feed_path, small_feed(), "2026-03-01 export")
    feed = Feed(read_feed(feed_path))
    conns1 = feed.connections()
    trip = "410-I-0705"
    t1 = dict(trips=len(feed.trip), routes=len(feed.tb["routes"]), stops=len(feed.tb["stops"]),
              itinerary_410_0742=dict(bus=trip, bus_dep="07:05", bus_arr_vossgata="07:31", train="L4-N-0724",
                                      train_no="1807", train_dep_vossgata="07:42", train_arr_hovland="08:27",
                                      transfer_min=11),
              night_bus="410-U-2440", night_bus_dep="24:40:00", last_train_vossgata_arr="24:30:00",
              service_days_march=len([d for d in feed.dates["HVERDAG"] if d.startswith("202603")]),
              service_days_412_march=len([d for d in feed.dates["HVERDAG-412"] if d.startswith("202603")]))
    truth["s1"] = t1
    write_zip(C / "feed_calendar_dates_only.zip", small_feed(calendar=False), "2026-03-01 export (dates only)")

    # s2 transfers
    (S / "s2" / "gtfs").mkdir(parents=True, exist_ok=True)
    (S / "s2" / "gtfs" / "transfers.txt").write_text(csv_text("transfers", TRANSFERS), encoding="utf-8")
    feed2 = Feed(read_feed(feed_path), transfers=list(csv.DictReader(io.StringIO(csv_text("transfers", TRANSFERS)))))
    conns = feed2.connections()
    per_day = len(conns)
    imp = sorted({(c["station"], c["from_trip"].split("-")[0], c["from_trip"].split("-")[1], c["to_trip"].split("-")[0],
                   c["to_trip"].split("-")[1]) for c in conns if c["slack"] is None or c["slack"] < 0})
    by_pattern = defaultdict(set)
    for c in conns:
        pat = f"{c['station']} {c['from_trip'].rsplit('-', 1)[0]} -> {c['to_trip'].rsplit('-', 1)[0]}"
        by_pattern[pat].add((c["gap"], c["min_transfer"], c["slack"], c["source"]))
    truth["s2"] = dict(connections=per_day, impossible=[" ".join(x) for x in imp],
                       impossible_count=sum(1 for c in conns if c["slack"] is None or c["slack"] < 0),
                       flagged_transfer_rows=["VSG:2 -> VSG:B1 (0 s)"],
                       patterns={k: sorted(v, key=str) for k, v in sorted(by_pattern.items())},
                       sample={ckey(c): fmt_conn(c) for c in conns if c["from_trip"] in
                               ("410-I-0705", "412-I-0702", "412-I-0719", "L4-S-0705", "L4-S-2345", "415-I-0726", "L4-S-0605", "L4-N-0624")})

    # s3 actuals: March 2026 weekdays
    dates = [d for d in service_dates("20260302", "20260327")]
    incidents = {}
    days = []
    for d in dates:
        inc = {}
        if d == "20260310":
            inc = {("L4-N-0724", 1): 1080, ("L4-N-0824", 1): 840}
        if d == "20260319":
            inc = {("L4-S-2345", 3): 1320}
        days.append((d, simulate_day(feed, d, inc)))
    write_avl(S / "s3" / "avl" / "avl-2026-03.csv", feed, days)
    write_rail(S / "s3" / "rail" / "togdata-2026-03.csv", feed, days)
    obs = read_avl(feed2, S / "s3" / "avl" / "avl-2026-03.csv")
    obs = read_rail(feed2, S / "s3" / "rail" / "togdata-2026-03.csv", obs)
    res = outcomes(feed2, conns, obs, dates)
    rates = {k: dict(observed=v["observed"], broken=v["broken"]) for k, v in res.items()}
    pat_rates = defaultdict(lambda: [0, 0])
    for c in conns:
        p = f"{c['station']} {c['from_trip'].rsplit('-', 1)[0]} -> {c['to_trip'].rsplit('-', 1)[0]}"
        pat_rates[p][0] += res[ckey(c)]["observed"]
        pat_rates[p][1] += res[ckey(c)]["broken"]
    possible = [c for c in conns if c["slack"] is not None and c["slack"] >= 0]
    worst = sorted(possible, key=lambda c: (-res[ckey(c)]["broken"] / max(1, res[ckey(c)]["observed"]), ckey(c)))[:5]
    truth["s3"] = dict(days=len(dates), observed_total=sum(v["observed"] for v in res.values()),
                       broken_total=sum(v["broken"] for k, v in res.items()
                                        if next(c for c in conns if ckey(c) == k)["slack"] is not None
                                        and next(c for c in conns if ckey(c) == k)["slack"] >= 0),
                       per_pattern={k: dict(observed=v[0], broken=v[1], rate=round(v[1] / max(1, v[0]), 3))
                                    for k, v in sorted(pat_rates.items())},
                       worst5=[dict(key=ckey(c), broken=res[ckey(c)]["broken"], observed=res[ckey(c)]["observed"])
                               for c in worst],
                       spot={k: rates[k] for k in ("L4-S-0705>412-U-0755", "410-I-0705>L4-N-0724", "L4-N-0724>412-U-0755",
                                                   "L4-S-1405>415-U-1438", "L4-S-2345>410-U-2440", "412-I-0702>L4-N-0724", "412-I-0719>L4-S-0705")},
                       cancelled_412="2026-03-13", duplicate_rows=25)
    # count blank rows straight from the file
    with open(S / "s3" / "avl" / "avl-2026-03.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    truth["s3"]["avl_rows"] = len(rows)
    truth["s3"]["blank_rows"] = sum(1 for r in rows if not r["actual_arrival"] and not r["actual_departure"])

    # s4 survey + options
    srng = rng_for("survey")
    survey = []
    riders = {}
    for c in conns:
        if c["slack"] is None or c["slack"] < 0:
            continue
        A, B = feed.trip[c["from_trip"]], feed.trip[c["to_trip"]]
        rail_a, rail_b = A["route_id"] == "L4", B["route_id"] == "L4"
        h = c["arr"] // 3600
        base = 6 if (rail_a or rail_b) else 1.5
        base *= 1.8 if h in (6, 7, 15, 16) else 0.5 if h >= 20 else 1
        v = round(max(0.2, srng.gauss(base, base * 0.35)), 1)
        riders[ckey(c)] = v
        survey.append(dict(from_trip_id=c["from_trip"], to_route_id=B["route_id"], to_direction_id=B["direction_id"],
                           avg_transferring=f"{v:.1f}", surveyed_days=srng.randint(6, 10)))
    (S / "s4" / "survey").mkdir(parents=True, exist_ok=True)
    with open(S / "s4" / "survey" / "overgang-telling-2026-02.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(survey[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(survey)
    (S / "s4" / "options").mkdir(parents=True, exist_ok=True)
    (S / "s4" / "options" / "a-415-hold.yaml").write_text(
        "name: hold the 415 outbound at Eikeland two minutes for the southbound train\n# every outbound 415 trip, all stops\n"
        "shift:\n  - route: \"415\"\n    direction: 0\n    minutes: 2\n", encoding="utf-8")
    (S / "s4" / "options" / "b-412-hold.yaml").write_text(
        "name: hold the 412 outbound two minutes for the southbound train\nshift:\n  - route: \"412\"\n"
        "    direction: 0\n    minutes: 2\n", encoding="utf-8")

    def shift_for(route, direction, minutes):
        return {t: minutes * 60 for t, x in feed.trip.items() if x["route_id"] == route and x["direction_id"] == str(direction)}

    def lost(shift):
        r = outcomes(feed2, possible, obs, dates, shift)
        tot = sum(riders.get(k, 0) * v["broken"] for k, v in r.items())
        return round(tot, 1), sum(v["broken"] for v in r.values()), r
    base_lost, base_br, _ = lost({})
    a_lost, a_br, ra = lost(shift_for("415", 0, 2))
    b_lost, b_br, rb = lost(shift_for("412", 0, 2))
    truth["s4"] = dict(baseline=dict(lost=base_lost, broken=base_br), a_415_hold=dict(lost=a_lost, broken=a_br),
                       b_412_hold=dict(lost=b_lost, broken=b_br), better="b" if b_lost < a_lost else "a",
                       a_unchanged_412=all(ra[k]["broken"] == res[k]["broken"] for k in ra if "412-U" in k),
                       riders_sample={k: riders[k] for k in ("L4-S-0705>412-U-0755", "410-I-0705>L4-N-0724")})

    # s5 rebooking
    reb = []
    by_rd = defaultdict(list)
    for tid, t in feed.trip.items():
        by_rd[(t["route_id"], t["direction_id"])].append(tid)
    for c in possible:
        B = feed.trip[c["to_trip"]]
        for d, a, b, broke in res[ckey(c)]["instances"]:
            if not broke:
                continue
            nxt = None
            for t2 in sorted(by_rd[(B["route_id"], B["direction_id"])],
                             key=lambda t: secs(next(r for r in feed.st[t] if feed.parent[r["stop_id"]] == c["station"])["departure_time"])
                             if any(feed.parent[r["stop_id"]] == c["station"] for r in feed.st[t][:-1]) else 10 ** 9):
                rows2 = feed.st[t2][:-1]
                r2 = next((r for r in rows2 if feed.parent[r["stop_id"]] == c["station"]), None)
                if r2 is None or not feed2.runs(t2, d):
                    continue
                sd = secs(r2["departure_time"])
                if sd <= c["dep"]:
                    continue
                _, mt = feed2.min_transfer(c["station"], c["from_stop"], r2["stop_id"])
                if mt is None:
                    continue
                o = obs.get((d, t2), {}).get(r2["stop_id"], (None, None))[1]
                actual = o if o is not None else sd
                if actual - a >= mt:
                    nxt = (t2, sd)
                    break
            reb.append(dict(date=d, key=ckey(c), next=nxt[0] if nxt else None,
                            delay_min=None if not nxt else (nxt[1] - c["dep"]) // 60))
    delays = sorted(x["delay_min"] for x in reb if x["delay_min"] is not None)

    def q(p):
        import math
        return delays[max(0, math.ceil(p * len(delays)) - 1)]
    noalt = [x for x in reb if x["next"] is None]
    truth["s5"] = dict(broken_instances=len(reb), no_alternative=len(noalt),
                       no_alternative_list=[f"{x['date']} {x['key']}" for x in noalt],
                       p50_min=q(0.5), p90_min=q(0.9),
                       sample=[x for x in reb if x["key"] in ("L4-S-0705>412-U-0755", "L4-N-0724>412-U-0755")][:6])

    # s6 realtime snapshots 2026-04-14 06:30-09:00 CEST
    rt_date = "20260414"
    feed_rt = Feed(read_feed(feed_path), transfers=feed2.tb and list(csv.DictReader(io.StringIO(csv_text("transfers", TRANSFERS)))))
    act = simulate_day(feed_rt, rt_date, {("L4-N-0724", 1): 420}, rngkey="rt")
    base_epoch = int(dt.datetime(2026, 4, 14, tzinfo=TZ).timestamp())
    rtdir = S / "s6" / "rt" / "2026-04-14"
    rtdir.mkdir(parents=True, exist_ok=True)
    snaps = []
    delay_only = {t for t in sorted(act) if not t.startswith("L4") and rng_for("donly", t).random() < 0.25}
    for k in range(301):
        tloc = 6 * 3600 + 30 * 60 + 30 * k
        ents = b""
        for tid in sorted(act):
            rows = feed_rt.st[tid]
            st0, st1 = secs(rows[0]["departure_time"]), secs(rows[-1]["arrival_time"])
            if not (st0 - 1800 <= tloc <= st1 + 300):
                continue
            stus = b""
            for i, (r, (a, d)) in enumerate(zip(rows, act[tid])):
                if (d if i < len(rows) - 1 else a) <= tloc:
                    continue

                def pred(x, kind):
                    rr = rng_for("rtp", tid, i, kind, k)
                    sig = 15 + 0.05 * max(0, x - tloc)
                    return round(x + rr.gauss(0, sig)), round(1.5 * sig)
                pa, ua = pred(a, "a")
                pd, ud = pred(d, "d")
                pd = max(pd, pa) if 0 < i < len(rows) - 1 else pd
                sa, sd = secs(r["arrival_time"]), secs(r["departure_time"])
                if tid in delay_only:
                    arr_ev = stop_event(delay=pa - sa, unc=ua) if i > 0 else b""
                    dep_ev = stop_event(delay=pd - sd, unc=ud) if i < len(rows) - 1 else b""
                else:
                    arr_ev = stop_event(time=base_epoch + pa, unc=ua) if i > 0 else b""
                    dep_ev = stop_event(time=base_epoch + pd, unc=ud) if i < len(rows) - 1 else b""
                stu = fld(1, 0, int(r["stop_sequence"]))
                if arr_ev:
                    stu += fld(2, 2, arr_ev)
                if dep_ev:
                    stu += fld(3, 2, dep_ev)
                stu += pb_str(4, r["stop_id"])
                stus += fld(2, 2, stu)
            if not stus:
                continue
            td = pb_str(1, tid) + pb_str(3, rt_date) + pb_str(5, feed_rt.trip[tid]["route_id"])
            tu = fld(1, 2, td) + stus + fld(4, 0, base_epoch + tloc - 5)
            ents += fld(2, 2, pb_str(1, f"tu-{tid}") + fld(3, 2, tu))
        hdr = fld(1, 2, pb_str(1, "2.0") + fld(2, 0, 0) + fld(3, 0, base_epoch + tloc))
        data = hdr + ents
        name = f"tripupdates-{base_epoch + tloc}.pb"
        (rtdir / name).write_bytes(data)
        snaps.append(name)
    # a stalled feed: the 07:15:00 snapshot was re-sent under the next three names
    for j in (1, 2, 3):
        src = rtdir / f"tripupdates-{base_epoch + 7 * 3600 + 15 * 60}.pb"
        shutil.copyfile(src, rtdir / f"tripupdates-{base_epoch + 7 * 3600 + 15 * 60 + 30 * j}.pb")
    # reference: decode the written files
    conns_rt = feed_rt.connections()
    first = {}
    for name in sorted(p.name for p in rtdir.iterdir()):
        msg = decode((rtdir / name).read_bytes())
        hdr = dict(decode(next(v for f, v in msg if f == 1)))
        tsnap = hdr[3] - base_epoch
        pred = {}
        for f, v in msg:
            if f != 2:
                continue
            ent = decode(v)
            tu = decode(next(x for g, x in ent if g == 3))
            tdsc = dict(decode(next(x for g, x in tu if g == 1)))
            tid = tdsc[1].decode()
            for g, x in tu:
                if g != 2:
                    continue
                stu = decode(x)
                sid = next(y for h, y in stu if h == 4).decode()
                row = next(r for r in feed_rt.st[tid] if r["stop_id"] == sid)
                for h, ev, sched in ((2, "arr", secs(row["arrival_time"])), (3, "dep", secs(row["departure_time"]))):
                    e = next((y for hh, y in stu if hh == h), None)
                    if e is None:
                        continue
                    e = dict(decode(e))
                    val = (e[2] - base_epoch) if 2 in e else sched + signed(e[1])
                    pred[(tid, sid, ev)] = (val, e.get(3, 0))
        for c in conns_rt:
            a = pred.get((c["from_trip"], c["from_stop"], "arr"))
            b = pred.get((c["to_trip"], c["to_stop"], "dep"))
            if not a or not b or c["min_transfer"] is None:
                continue
            k = ckey(c)
            if b[0] - a[0] < c["min_transfer"] and (k, "breaking") not in first:
                first[(k, "breaking")] = tsnap
            if (b[0] - b[1]) - (a[0] + a[1]) < c["min_transfer"] and (k, "at risk") not in first:
                first[(k, "at risk")] = tsnap
    actual_break = {}
    for c in conns_rt:
        if c["from_trip"] in act and c["to_trip"] in act and c["min_transfer"] is not None:
            ia = [r["stop_id"] for r in feed_rt.st[c["from_trip"]]].index(c["from_stop"])
            ib = [r["stop_id"] for r in feed_rt.st[c["to_trip"]]].index(c["to_stop"])
            actual_break[ckey(c)] = act[c["to_trip"]][ib][1] - act[c["from_trip"]][ia][0] < c["min_transfer"]
    in_window = [c for c in conns_rt if 6 * 3600 + 40 * 60 <= c["arr"] <= 9 * 3600 and c["min_transfer"] is not None
                 and (c["slack"] or 0) >= 0]
    truth["s6"] = dict(snapshot_files=len(list(rtdir.iterdir())), distinct_snapshots=298, stalled_copies=3,
                       delay_only_trips=sorted(delay_only)[:8],
                       connections_in_window=len(in_window),
                       first_breaking={ckey(c): hhmmss(first[(ckey(c), "breaking")]) for c in in_window
                                       if (ckey(c), "breaking") in first},
                       first_at_risk={ckey(c): hhmmss(first[(ckey(c), "at risk")]) for c in in_window
                                      if (ckey(c), "at risk") in first},
                       actually_broke=sorted(ckey(c) for c in in_window if actual_break.get(ckey(c))),
                       never_flagged=sorted(ckey(c) for c in in_window if (ckey(c), "at risk") not in first))
    (S / "s6" / "notes").mkdir(parents=True, exist_ok=True)
    (S / "s6" / "notes" / "gtfs-rt-fields.txt").write_text(GTFS_RT_NOTE, encoding="utf-8")

    # s7 pathways feed
    tb7 = small_feed()
    for nid, nm, lt in (("VSG:N1", "Vossgata stasjon, hall", 3), ("VSG:FB", "Vossgata stasjon, gangbru", 3),
                        ("VSG:E1", "Vossgata stasjon, utgang Strandgata", 2), ("VSG:U1", "Vossgata stasjon, undergang", 3)):
        tb7["stops"].append(dict(stop_id=nid, stop_name=nm, stop_lat=61.054, stop_lon=5.468, location_type=lt,
                                 parent_station="VSG", platform_code=""))
    tb7["transfers"] = TRANSFERS
    tb7["pathways"] = [dict(zip(COLS["pathways"], p)) for p in PATHWAYS]
    p7 = S / "s7" / "gtfs" / "rutedata-2026-04.zip"
    write_zip(p7, tb7, "2026-04-02 export")
    (S / "s7" / "notes").mkdir(parents=True, exist_ok=True)
    (S / "s7" / "notes" / "vossgata-heis-ute.txt").write_text(OUTAGE_NOTE, encoding="utf-8")
    raw7 = read_feed(p7)
    f_norm = Feed(raw7, transfers=raw7["transfers"], pathways=raw7["pathways"])
    f_sf = Feed(raw7, transfers=raw7["transfers"], pathways=raw7["pathways"], step_free=True)
    f_sfo = Feed(raw7, transfers=raw7["transfers"], pathways=raw7["pathways"], outage={"VSG-P-L2"}, step_free=True)
    pairs = {}
    for a, b in (("VSG:B1", "VSG:1"), ("VSG:B1", "VSG:2"), ("VSG:2", "VSG:B1"), ("VSG:1", "VSG:B1"), ("VSG:B1", "VSG:B1")):
        pairs[f"{a}->{b}"] = dict(walk_s=f_norm.path_time(a, b), step_free_s=f_sf.path_time(a, b),
                                  step_free_outage_s=f_sfo.path_time(a, b))
    cn = {ckey(c): c for c in f_norm.connections() if c["station"] == "VSG"}
    co = {ckey(c): c for c in f_sfo.connections() if c["station"] == "VSG"}
    pats = defaultdict(set)
    for k, c in cn.items():
        p = f"{c['from_trip'].rsplit('-', 1)[0]} -> {c['to_trip'].rsplit('-', 1)[0]}"
        pats[p].add((c["min_transfer"], c["slack"], co[k]["min_transfer"], co[k]["slack"]))
    truth["s7"] = dict(paths=pairs, vossgata_connections=len(cn),
                       impossible_step_free_outage=sorted(k for k, c in co.items() if c["slack"] is None or c["slack"] < 0),
                       impossible_normal=sorted(k for k, c in cn.items() if c["slack"] is None or c["slack"] < 0),
                       patterns={p: [dict(min_transfer_s=v[0], slack_s=v[1], step_free_outage_min_transfer_s=v[2],
                                          step_free_outage_slack_s=v[3]) for v in sorted(vs)] for p, vs in sorted(pats.items())},
                       eikeland_unchanged=True)

    # s8 scenarios
    (S / "s8" / "scenarios").mkdir(parents=True, exist_ok=True)
    (S / "s8" / "scenarios" / "hold-412.yaml").write_text(
        "# paired what-if: only the 412 hold differs between the two runs\nname: hold 412 outbound +2 min\n"
        "feed: gtfs/rutedata-2026-vaar.zip\ntransfers: gtfs/transfers.txt\navl: avl/avl-2026-03.csv\n"
        "rail: rail/togdata-2026-03.csv\nsurvey: survey/overgang-telling-2026-02.csv\n"
        "delays:\n  method: bootstrap-days   # draw whole recorded days, with replacement\n  draws: 2000\n  seed: 4421\n"
        "before: {}\nafter:\n  shift:\n    - route: \"412\"\n      direction: 0\n      minutes: 2\n", encoding="utf-8")
    (S / "s8" / "scenarios" / "replay-415.yaml").write_text(
        "name: 415 outbound +2 min, replay of March\nfeed: gtfs/rutedata-2026-vaar.zip\ntransfers: gtfs/transfers.txt\n"
        "avl: avl/avl-2026-03.csv\nrail: rail/togdata-2026-03.csv\nsurvey: survey/overgang-telling-2026-02.csv\n"
        "delays:\n  method: replay\nbefore: {}\nafter:\n  shift:\n    - route: \"415\"\n      direction: 0\n      minutes: 2\n",
        encoding="utf-8")
    sh412 = shift_for("412", 0, 2)
    changed = sorted(ckey(c) for c in possible if c["from_trip"] in sh412 or c["to_trip"] in sh412)
    truth["s8"] = dict(replay_415=dict(before_lost=base_lost, after_lost=a_lost),
                       hold_412_changed_connections=len(changed),
                       hold_412_unchanged_connections=len(possible) - len(changed),
                       expected_rate_before={k: round(res[k]["broken"] / max(1, res[k]["observed"]), 3)
                                             for k in ("L4-S-0705>412-U-0755", "L4-S-1605>412-U-1655")},
                       expected_rate_after={k: round(rb[k]["broken"] / max(1, rb[k]["observed"]), 3)
                                            for k in ("L4-S-0705>412-U-0755", "L4-S-1605>412-U-1655")})

    # s9 the network year
    year(skip_year)

    # s10 nothing new; decision note facts
    truth["s10"] = dict(feed_sha256=hashlib.sha256(feed_path.read_bytes()).hexdigest(),
                        avl_sha256=hashlib.sha256((S / "s3" / "avl" / "avl-2026-03.csv").read_bytes()).hexdigest(),
                        chosen="b-412-hold" if b_lost < a_lost else "a-415-hold", before_lost=base_lost,
                        after_lost=min(a_lost, b_lost))

    # check inputs: an AVL file with garbage lines
    lines = (S / "s3" / "avl" / "avl-2026-03.csv").read_text(encoding="utf-8").splitlines()[:400]
    lines[57] = "2026-03-02,31,410-I-0705"
    lines[120] = "garbage;;;"
    lines[200] = lines[200].replace("T", " ", 1) if "T" in lines[200] else lines[200]
    (C / "avl_bad_rows.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for k, v in truth.items():
        if k == "s9" and skip_year:
            continue
        (T / f"{k}.json").write_text(json.dumps(v, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")


GTFS_RT_NOTE = """GTFS-Realtime TripUpdates as our AVL vendor sends them (field numbers from the GTFS-Realtime reference)

FeedMessage:  1 header (FeedHeader), 2 entity (FeedEntity, repeated)
FeedHeader:   1 gtfs_realtime_version (string), 2 incrementality (enum, 0 = FULL_DATASET), 3 timestamp (uint64, POSIX s)
FeedEntity:   1 id (string), 3 trip_update (TripUpdate)
TripUpdate:   1 trip (TripDescriptor), 2 stop_time_update (repeated), 4 timestamp (uint64)
TripDescriptor: 1 trip_id, 3 start_date (YYYYMMDD), 5 route_id
StopTimeUpdate: 1 stop_sequence (uint32), 2 arrival (StopTimeEvent), 3 departure (StopTimeEvent), 4 stop_id
StopTimeEvent:  1 delay (int32, s against the schedule), 2 time (int64, POSIX s), 3 uncertainty (int32, s)

Vendor notes: some bus trips only send delay, not time. Snapshots are every 30 s; when the feed stalls the
vendor re-sends the last snapshot under new file names (same header timestamp). Times are UTC epoch seconds;
we plan in Norwegian local time (CEST in April, UTC+2).
"""

OUTAGE_NOTE = """Lift outage, Vossgata stasjon (from the station manager, 2 April 2026)

The lift between the footbridge and platform 2 (pathway VSG-P-L2) is out of service from 20 April to 15 May
2026. Stairs are not affected. Step-free passengers to and from platform 2 must use the exit gate to Strandgata
(one-way, out of the platform only) or the underpass ramp.

Our rule: transfer time at Vossgata = walking time along the shortest path in pathways.txt + 60 s, for
everybody, and separately for step-free passengers (no stairs, no escalators). Pathways replace transfers.txt
and the station default at Vossgata; the other interchanges stay as they are.
"""


# ------------------------------------------------------------------ s9: 60 routes, a year
NAMES = ["Aldal", "Botnen", "Dalsbø", "Eide", "Fossen", "Grov", "Haugen", "Ilstad", "Jordal", "Kleiva", "Lunde", "Moen",
         "Nordbø", "Øvreli", "Rabben", "Sele", "Teigen", "Ulvik", "Vikane", "Ytreland", "Åsen", "Bakke", "Djupvik",
         "Espeland", "Flaten", "Gjerde", "Holmen", "Kvåle", "Lia", "Myklebust", "Nes", "Ospeli", "Rød", "Skår", "Tveit",
         "Urheim", "Vang", "Bø", "Hjelle", "Lotsberg", "Mæland", "Norheim", "Raunholm", "Steine", "Tjønn", "Vatne",
         "Bjelland", "Furnes", "Hamre", "Kalvik", "Langeland", "Mo", "Opsal", "Revheim", "Sandal", "Tufte"]
HOLIDAYS = ["20250417", "20250418", "20250421", "20250501", "20250529", "20250609", "20251225", "20251226", "20260101"]


def big_feed():
    tb = small_feed(start="20250401", end="20260331", cancel412=())
    tb["calendar_dates"] = [dict(service_id=s, date=d, exception_type=2) for s in ("HVERDAG", "HVERDAG-412") for d in HOLIDAYS]
    rng = rng_for("net")
    stations = ["STR", "VSG", "EIK", "SUN", "HOV"]
    for k, nm in enumerate(NAMES):
        route = str(420 + k)
        st = stations[k % 5]
        n_off = N_OFF[st][1]
        s_off = S_OFF[st][0]
        dep_n = (24 + n_off) % 60
        arr_s = (5 + s_off) % 60
        ins = [(dep_n - rng.randint(6, 14)) % 60]
        outs = [(arr_s + rng.randint(4, 12)) % 60]
        if k % 3 == 0:
            ins.append((ins[0] + 30) % 60)
            outs.append((outs[0] + 30) % 60)
        names = [nm, f"{nm}krysset", f"{nm} skule", f"{nm} sentrum"]
        add_bus(tb, route, st, names, ins, outs, range(6, 22), range(6, 22), "HVERDAG",
                lat0=(LAT[st][0] + 0.02 * (k % 7 - 3), LAT[st][1] + 0.03 * (k % 5 - 2)), prefix=f"R{route}-")
    return tb


def year(skip):
    tb = big_feed()
    p = S / "s9" / "gtfs" / "rutedata-2025-2026-hele-nettet.zip"
    t9 = {}
    if skip and (T / "s9.json").exists():
        return
    shutil.rmtree(S / "s9", ignore_errors=True)
    write_zip(p, tb, "2025-04-01 export, whole network")
    raw = read_feed(p)
    tr = list(csv.DictReader(io.StringIO(csv_text("transfers", TRANSFERS))))
    feed = Feed(raw, transfers=tr)
    conns = [c for c in feed.connections() if c["slack"] is not None and c["slack"] >= 0]
    dates = sorted(set().union(*feed.dates.values()))
    avl_dir = S / "s9" / "avl"
    rail_days = []
    tot = defaultdict(lambda: [0, 0])
    for d in dates:
        inc = {}
        r = rng_for("inc", d)
        if r.random() < 0.06:   # incident days on the railway
            h = r.randint(6, 21)
            t = f"L4-N-{h:02d}24" if r.random() < 0.5 else f"L4-S-{h:02d}05"
            inc = {(t, 1): r.randint(600, 1800)}
        act = simulate_day(feed, d, inc, rngkey="year")
        write_avl(avl_dir / f"avl-{d[:4]}-{d[4:6]}-{d[6:]}.csv.gz", feed, [(d, act)], dup=3)
        rail_days.append((d, {k: v for k, v in act.items() if k.startswith("L4")}))
    write_rail(S / "s9" / "rail" / "togdata-2025-04_2026-03.csv", feed, rail_days)
    # reference: re-read everything from the files
    obs = {}
    for f in sorted(avl_dir.iterdir()):
        obs.update(read_avl(feed, f))
    obs = read_rail(feed, S / "s9" / "rail" / "togdata-2025-04_2026-03.csv", defaultdict(dict, obs))
    res = outcomes(feed, conns, obs, dates)
    for c in conns:
        tot[c["station"]][0] += res[ckey(c)]["observed"]
        tot[c["station"]][1] += res[ckey(c)]["broken"]
    worst = sorted(conns, key=lambda c: (-res[ckey(c)]["broken"], ckey(c)))[:10]
    t9 = dict(routes=len(raw["routes"]), trips=len(raw["trips"]), service_days=len(dates), holidays=HOLIDAYS,
              connections_per_day=len(feed.connections()), possible_per_day=len(conns),
              observed_total=sum(v[0] for v in tot.values()), broken_total=sum(v[1] for v in tot.values()),
              per_station={k: dict(observed=v[0], broken=v[1]) for k, v in sorted(tot.items())},
              worst10=[dict(key=ckey(c), broken=res[ckey(c)]["broken"], observed=res[ckey(c)]["observed"]) for c in worst],
              spot={k: dict(observed=res[k]["observed"], broken=res[k]["broken"]) for k in
                    ("L4-S-0705>412-U-0755", "410-I-0705>L4-N-0724", "L4-S-2345>410-U-2440") if k in res},
              avl_files=len(list(avl_dir.iterdir())))
    (T / "s9.json").write_text(json.dumps(t9, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
