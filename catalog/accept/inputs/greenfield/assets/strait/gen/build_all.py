#!/usr/bin/env python3
"""Build every strait fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Standard library only (Python 3.9+ for zoneinfo; needs the system tz database for Europe/Istanbul).

  python3 -I gen/build_all.py      notes, scenarios, the day / daylight / January / 2025 arrival lists and the truth
                                   (about 45 s: the reference simulator runs a whole year of traffic)

Real material: the Europe/Istanbul zone and the EU rules from the IANA tz database 2025b (public domain,
gen/tz/). Everything else (ships, rates, currents, pools, closures, the faculty group, its people) is generated or
written for the card; the current table is a plausible schematic of the Bosphorus surface current, not measured data.

The reference simulator below is the definition the checks use: it steps minute by minute, which is slow but leaves
no room for interpretation. The product is expected to be event-driven and give the same starts and exits.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
S, T, C, G = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs", ROOT / "gen"
IST = ZoneInfo("Europe/Istanbul")
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
LAT, LON = 41.10, 29.06


def w(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


# ------------------------------------------------------------------ time
def to_min(dt):
    return int((dt - EPOCH).total_seconds() // 60)


def from_min(m):
    return EPOCH + timedelta(minutes=m)


def local(m):
    return from_min(m).astimezone(IST)


def iso(m):
    d = local(m)
    off = d.utcoffset()
    sign = "+" if off >= timedelta(0) else "-"
    hh, mm = divmod(abs(int(off.total_seconds())) // 60, 60)
    return d.strftime("%Y-%m-%dT%H:%M") + f"{sign}{hh:02d}:{mm:02d}"


def parse_iso(s):
    return to_min(datetime.fromisoformat(s.replace("Z", "+00:00")))


# ------------------------------------------------------------------ NOAA sunrise / sunset (notes/gun_isigi.md)
def solar(d):
    """sunrise and sunset of local date d as UTC minutes since the epoch (floats)."""
    day0 = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
    jd = 2440587.5 + (day0 - EPOCH).days + 0.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    rm = math.radians(m)
    c = (math.sin(rm) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * rm) * (0.019993 - 0.000101 * t)
         + math.sin(3 * rm) * 0.000289)
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    lam = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lam)))
    y = math.tan(math.radians(eps / 2)) ** 2
    rl0 = math.radians(l0)
    eqt = 4 * math.degrees(y * math.sin(2 * rl0) - 2 * e * math.sin(rm) + 4 * e * y * math.sin(rm) * math.cos(2 * rl0)
                           - 0.5 * y * y * math.sin(4 * rl0) - 1.25 * e * e * math.sin(2 * rm))
    lat = math.radians(LAT)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(lat) * math.cos(decl))
                                - math.tan(lat) * math.tan(decl)))
    noon = 720 - 4 * LON - eqt
    base = (day0 - EPOCH).total_seconds() / 60
    return base + noon - 4 * ha, base + noon + 4 * ha


_SUN = {}


def window(d):
    if d not in _SUN:
        rise, sset = solar(d)
        for v in (rise, sset):
            frac = v - math.floor(v)
            assert 1e-5 < frac < 1 - 1e-5, (d, v)    # 0.6 ms away from a minute boundary: rounding is unambiguous
        _SUN[d] = (math.ceil(rise), math.floor(sset))
    return _SUN[d]


# ------------------------------------------------------------------ strait geometry and currents
SECTIONS = [("Ahırkapı–Kızkulesi", 2.5), ("Kızkulesi–Bebek", 4.0), ("Bebek–Kandilli", 1.5),
            ("Kandilli–Yeniköy", 3.5), ("Yeniköy–Rumeli Feneri", 5.5)]
BASE_CURRENT = [1.4, 2.0, 3.6, 2.4, 1.1]
MONTH_FACTOR = [0.95, 1.0, 1.1, 1.2, 1.3, 1.25, 1.1, 0.95, 0.85, 0.8, 0.85, 0.9]
CURRENT = [[round(b * f, 1) for b in BASE_CURRENT] for f in MONTH_FACTOR]   # knots, southward positive


def transit(ship, start):
    month = local(start).month
    total = 0.0
    for (_, length), cur in zip(SECTIONS, CURRENT[month - 1]):
        sog = ship["speed"] + cur if ship["entrance"] == "N" else ship["speed"] - cur
        assert sog >= 2.0, (ship["id"], month)
        total += length / sog
    v = 60 * total
    frac = v - math.floor(v)
    assert frac > 1e-6, (ship["id"], v)
    return math.ceil(v)


# ------------------------------------------------------------------ reference simulator
def simulate(ships, sc, closures=()):
    """ships: list of dicts; sc: scenario dict. Returns {id: (start, exit, pilot_station or '', tug 0/1)}."""
    large = sc["large_loa_m"]
    sep = sc["separation_min"]
    pilots = None
    if sc.get("pilots"):
        pilots = {"N": [0] * sc["pilots"]["north"], "S": [0] * sc["pilots"]["south"]}
    tugs = [0] * sc["tugs"]["count"] if sc.get("tugs") else None
    prio = sc.get("passenger_priority", False)
    order = sorted(ships, key=lambda s: (s["arrival"], s["id"]))
    i, waiting, res = 0, [], {}
    last_start = {"N": -10 ** 9, "S": -10 ** 9}
    in_strait = []          # (exit, direction) of restricted ships
    t = order[0]["arrival"]
    dirty = False
    while i < len(order) or waiting:
        if not waiting and i < len(order) and order[i]["arrival"] > t:
            t = order[i]["arrival"]
        while i < len(order) and order[i]["arrival"] <= t:
            waiting.append(order[i]); i += 1; dirty = True
        if dirty:
            waiting.sort(key=lambda s: (0 if prio and s["type"] == "passenger" else 1, s["arrival"], s["id"]))
            dirty = False
        if any(a <= t < b for a, b in closures):
            t += 1
            continue
        in_strait = [x for x in in_strait if x[0] > t]
        started = []
        for s in waiting:
            d = s["entrance"]
            if t < last_start[d] + sep:
                continue
            restricted = s["loa"] >= large or s["dangerous"]
            if restricted and any(x[1] != d for x in in_strait):
                continue
            tt = transit(s, t)
            if s["dangerous"] and sc.get("daylight"):
                rise, sset = window(local(t).date())
                if t < rise or t + tt > sset:
                    continue
            if pilots is not None and s["loa"] >= sc["pilots"]["loa_m"]:
                free = [k for k, v in enumerate(pilots[d]) if v <= t]
                if not free:
                    continue
            if tugs is not None and (s["loa"] >= sc["tugs"]["loa_m"] or s["dangerous"]):
                tfree = [k for k, v in enumerate(tugs) if v <= t]
                if not tfree:
                    continue
            ex = t + tt
            ps, tg = "", 0
            if pilots is not None and s["loa"] >= sc["pilots"]["loa_m"]:
                pilots[d][free[0]] = ex + sc["pilots"]["return_min"]
                ps = d
            if tugs is not None and (s["loa"] >= sc["tugs"]["loa_m"] or s["dangerous"]):
                tugs[tfree[0]] = ex + sc["tugs"]["return_min"]
                tg = 1
            last_start[d] = t
            if restricted:
                in_strait.append((ex, d))
            res[s["id"]] = (t, ex, ps, tg)
            started.append(s["id"])
        if started:
            waiting = [s for s in waiting if s["id"] not in started]
        t += 1
    return res


# ------------------------------------------------------------------ traffic generation
TYPES = [("cargo", 0.34), ("bulk", 0.2), ("container", 0.16), ("tanker", 0.22), ("passenger", 0.04), ("lng", 0.04)]
NAMES_A = ["Kaptan", "Deniz", "Mavi", "Yıldız", "Poyraz", "Lodos", "Karadeniz", "Marmara", "İnci", "Şahin", "Gökçe",
           "Ayışığı", "Boğaziçi", "Anadolu", "Rumeli", "Kuzey", "Güney", "Kıyı", "Dalga", "Martı"]
NAMES_B = ["Yolcu", "Pınar", "Hanım", "Bey", "Star", "Spirit", "Trader", "Pioneer", "Ece", "Işık", "Ufuk", "Çınar"]


def make_ship(rng, sid, arrival, dangerous_share=None):
    r, acc = rng.random(), 0
    for typ, p in TYPES:
        acc += p
        if r < acc:
            break
    if typ == "passenger":
        loa = rng.choice([180.0, 210.5, 236.0, 294.0, 312.0])
    elif typ == "lng":
        loa = rng.choice([216.0, 239.5, 288.0])
    else:
        loa = round(min(330.0, max(60.0, rng.lognormvariate(math.log(140), 0.42))), 1)
        if rng.random() < 0.04:
            loa = rng.choice([199.5, 199.8, 149.6, 249.9])    # just under a threshold
    dangerous = typ == "lng" or (typ == "tanker" and rng.random() < 0.4)
    if dangerous_share is not None:
        dangerous = rng.random() < dangerous_share
    speed = round(rng.uniform(8.5, 14.5) if typ != "passenger" else rng.uniform(13.0, 17.5), 1)
    name = f"{rng.choice(NAMES_A)} {rng.choice(NAMES_B)}"
    if rng.random() < 0.3:
        name = name.upper().replace("i", "İ")
    return {"id": sid, "name": name, "arrival": arrival, "entrance": rng.choice("NS"), "loa": loa, "speed": speed,
            "dangerous": dangerous, "type": "tanker" if typ == "lng" else typ, "lng": typ == "lng"}


def fix_transits(ship):
    # make sure no month gives a transit time within 1e-4 minutes of a whole minute
    for _ in range(20):
        ok = True
        for month in range(1, 13):
            total = sum(length / (ship["speed"] + cur if ship["entrance"] == "N" else ship["speed"] - cur)
                        for (_, length), cur in zip(SECTIONS, CURRENT[month - 1]))
            v = 60 * total
            if v - math.floor(v) < 1e-4 or math.ceil(v) - v < 1e-4:
                ok = False
        if ok:
            return ship
        ship["speed"] = round(ship["speed"] + 0.1, 1)
    raise AssertionError(ship)


def traffic(rng, start_local, days, per_day, prefix, dangerous_share=None):
    ships = []
    t0 = to_min(start_local)
    n = 0
    for day in range(days):
        k = per_day if isinstance(per_day, int) else per_day(rng)
        mins = sorted(rng.randrange(0, 1440) for _ in range(k))
        for m in mins:
            n += 1
            # day boundaries are local midnights: walk by local dates so DST days have 23/25 hours
            dloc = (start_local + timedelta(days=day)).replace(tzinfo=None)
            base = to_min(datetime(dloc.year, dloc.month, dloc.day, tzinfo=IST))
            arr = base + m * (to_min(datetime(dloc.year, dloc.month, dloc.day, tzinfo=IST) + timedelta(days=1)) - base) // 1440
            ships.append(fix_transits(make_ship(rng, f"{prefix}{n:05d}", arr, dangerous_share)))
    return ships


def arrivals_csv(ships):
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["ship_id", "name", "arrival", "entrance", "loa_m", "speed_kn", "cargo", "type"])
    for s in sorted(ships, key=lambda s: (s["arrival"], s["id"])):
        wr.writerow([s["id"], s["name"], iso(s["arrival"]), s["entrance"], f"{s['loa']:.1f}", f"{s['speed']:.1f}",
                     "dangerous" if s["dangerous"] else "general", s["type"]])
    return out.getvalue()


IMDG_DANGEROUS = ["1.1", "2.1", "2.3", "3", "4.1", "5.1", "6.1", "8"]
IMDG_NOT = ["2.2", "9"]


def arrivals_v2(ships, rng):
    out = io.StringIO()
    wr = csv.writer(out, delimiter=";", lineterminator="\r\n")
    wr.writerow(["IMO_OR_REF", "VESSEL_NAME", "ETA_UTC", "DIRECTION", "LOA_DM", "SPEED_KN", "IMDG_CLASS", "SHIP_TYPE"])
    for s in sorted(ships, key=lambda s: (s["arrival"], s["id"])):
        if s["dangerous"]:
            imdg = "2.1" if s["lng"] else rng.choice(IMDG_DANGEROUS)
        else:
            imdg = rng.choice(IMDG_NOT) if rng.random() < 0.12 else ""
        typ = {"cargo": "GENERAL CARGO", "bulk": "BULK CARRIER", "container": "CONTAINER", "tanker": "TANKER",
               "passenger": "PASSENGER"}[s["type"]]
        if s["lng"]:
            typ = "LNG TANKER"
        eta = from_min(s["arrival"]).strftime("%Y-%m-%dT%H:%MZ")
        wr.writerow([s["id"], s["name"], eta, "SOUTHBOUND" if s["entrance"] == "N" else "NORTHBOUND",
                     str(int(round(s["loa"] * 10))), f"{s['speed']:.1f}", imdg, typ])
    return out.getvalue()


# ------------------------------------------------------------------ outputs of the reference
def ship_rows(ships, res):
    rows = ["ship_id,start,exit,wait_min"]
    for s in sorted(ships, key=lambda s: s["id"]):
        a, b, _, _ = res[s["id"]]
        rows.append(f"{s['id']},{iso(a)},{iso(b)},{a - s['arrival']}")
    return "\n".join(rows) + "\n"


def summary(ships, res, large):
    def grp(f):
        ws = [res[s["id"]][0] - s["arrival"] for s in ships if f(s)]
        return {"ships": len(ws), "mean_wait_min": round(sum(ws) / len(ws), 4) if ws else 0.0, "max_wait_min": max(ws) if ws else 0}
    return {"all": grp(lambda s: True),
            "southbound": grp(lambda s: s["entrance"] == "N"), "northbound": grp(lambda s: s["entrance"] == "S"),
            "restricted": grp(lambda s: s["loa"] >= large or s["dangerous"]),
            "dangerous": grp(lambda s: s["dangerous"]),
            "other": grp(lambda s: not (s["loa"] >= large or s["dangerous"]))}


def summary_csv(sm, groups=("all", "southbound", "northbound", "restricted", "dangerous", "other")):
    rows = ["group,ships,mean_wait_min,max_wait_min"]
    for g in groups:
        v = sm[g]
        rows.append(f"{g},{v['ships']},{v['mean_wait_min']:.2f},{v['max_wait_min']}")
    return "\n".join(rows) + "\n"


def year_end(ships, res, year):
    mid = to_min(datetime(year + 1, 1, 1, tzinfo=IST))
    carried = [s for s in ships if s["arrival"] < mid <= res[s["id"]][0]]
    started = sum(1 for s in ships if local(res[s["id"]][0]).year == year)
    return {"year": year, "started": started, "carried_over": len(carried),
            "carried_wait_min": sum(mid - s["arrival"] for s in carried), "carried_ids": sorted(s["id"] for s in carried)}


# ------------------------------------------------------------------ text fixtures
def ini(sc):
    out = ["; strait scenario", "[strait]", f"separation_min = {sc['separation_min']}", f"large_loa_m = {sc['large_loa_m']}"]
    if "passenger_priority" in sc:
        out.append(f"passenger_priority = {'yes' if sc['passenger_priority'] else 'no'}")
    if sc.get("daylight"):
        out += ["", "[rules]", "daylight_dangerous = yes"]
    if sc.get("pilots"):
        p = sc["pilots"]
        out += ["", "[pilots]", f"north = {p['north']}", f"south = {p['south']}", f"loa_m = {p['loa_m']}", f"return_min = {p['return_min']}"]
    if sc.get("tugs"):
        g = sc["tugs"]
        out += ["", "[tugs]", f"count = {g['count']}", f"loa_m = {g['loa_m']}", f"return_min = {g['return_min']}"]
    return "\n".join(out) + "\n"


RULES_V1 = """# Transit rules for the simulator (Elif, March 2025; from the 1998 Turkish Straits traffic regulation as the
# group models it, and the faculty's current table)

Time
- Arrival lists give local time with its UTC offset (ISO 8601). Work in whole minutes.
- Every output time is Istanbul local time with its offset, minute precision.

The strait
- Five sections from south (Ahırkapı) to north (Rumeli Feneri), lengths in data/bogaz_kesimleri.csv, 17.0 nm.
- Surface current per section and month in data/akinti_aylik.csv, knots, positive = flowing south.
- Ships entering at N (Black Sea side) go south: speed over ground = speed through water + current.
  Ships entering at S (Marmara side) go north: speed over ground = speed through water - current.
- Transit time = sum over sections of length / speed over ground, in minutes, rounded UP to a whole minute,
  with the current of the month (Istanbul local) in which the ship starts.

When a waiting ship may start at minute t
1. it has arrived (arrival <= t);
2. separation: at least separation_min minutes since the last start in its own direction;
3. one-way: a restricted ship (loa_m >= large_loa_m, or dangerous cargo) may not start while a restricted ship of
   the opposite direction is in the strait (started at or before t and exit after t);
4. (more rules come later: pilots, tugs, daylight.)

Dispatch
- At every minute, go through the waiting ships in order of arrival time, then ship_id, and start every ship whose
  conditions hold, one after the other (a start counts for the ships after it in the same minute).
- A ship that cannot start does not hold up the ships behind it.
- A ship that starts at t is in the strait from t until t + transit time (its exit).
- A ship that would make less than 2 knots over ground in any section cannot transit: report it and leave it out
  of the run (it never starts).

Output: per ship start, exit and wait (start - arrival, minutes); summary per group: all, southbound, northbound,
restricted, dangerous, other: ships, mean and max wait.
"""

PILOTS_NOTE = """# Pilots and tugs (Elif, after the meeting with the pilots' association, April 2025)

Pilots
- Two pilot stations: north (Rumeli Feneri) and south (Ahırkapı). Pool sizes in the scenario ([pilots] north/south).
- A ship of loa_m >= [pilots] loa_m needs a pilot from the station at its entrance. Without a free pilot it waits.
- The pilot leaves the ship at the other end and drives back: free again at their own station return_min minutes
  after the ship's exit.

Tugs
- One tug pool ([tugs] count). A ship of loa_m >= [tugs] loa_m, or with dangerous cargo, needs one escort tug.
- The tug is free again return_min minutes after the ship's exit (it returns to the pool, wherever that is).

Pool sizes and times are in senaryolar/kilavuzlu.ini. Both are extra conditions for a start (rule 4 and 5).
A scenario without a [pilots] or [tugs] section does not model them (senaryolar/temel.ini keeps its results).
"""

MEETING = """Toplantı notu / meeting note, 2 April 2025 (Elif)
Present: Elif, Prof. Demir, Burak (PhD), two people from the passenger terminal operator.
- The terminal operator says cruise ships are "always" let through first. Prof. Demir wants that in the model so we
  can show its effect: passenger ships (type passenger) go first in the dispatch order (before arrival time), as an
  option passenger_priority = yes in [strait] (off when absent). Scenario senaryolar/kilavuzlu_yolcu.ini has it on.
- Burak will check the regulation text for it.
"""

DAYLIGHT_NOTE = """# Daylight rule for dangerous cargo (Elif, May 2025)

A ship with dangerous cargo may start only in daylight and must be out of the strait before dark, on the same local
(Europe/Istanbul) calendar day:  sunrise <= start  and  start + transit <= sunset.

Switched on per scenario: [rules] daylight_dangerous = yes (absent means off, so the older scenarios keep their
results). The scenarios from now on have it.

Sunrise and sunset: the NOAA solar calculator formulas, evaluated once per local date D at 12:00 UTC of D, at
latitude 41.10 N, longitude 29.06 E (Kandilli), zenith 90.833 degrees:
  JD = Julian day of D 12:00 UTC;  T = (JD - 2451545) / 36525
  L0 = 280.46646 + T(36000.76983 + 0.0003032 T)  (mod 360);  M = 357.52911 + T(35999.05029 - 0.0001537 T)
  e = 0.016708634 - T(0.000042037 + 0.0000001267 T)
  C = sin(M)(1.914602 - T(0.004817 + 0.000014 T)) + sin(2M)(0.019993 - 0.000101 T) + sin(3M) 0.000289
  lambda = L0 + C - 0.00569 - 0.00478 sin(125.04 - 1934.136 T)
  eps = 23 + (26 + (21.448 - T(46.815 + T(0.00059 - 0.001813 T)))/60)/60 + 0.00256 cos(125.04 - 1934.136 T)
  decl = asin(sin(eps) sin(lambda));  y = tan(eps/2)^2
  EqT (minutes) = 4 deg(y sin 2L0 - 2e sin M + 4ey sin M cos 2L0 - y^2/2 sin 4L0 - 5/4 e^2 sin 2M)
  HA = acos(cos(90.833) / (cos(lat) cos(decl)) - tan(lat) tan(decl))   (degrees)
  sunrise = 720 - 4 (lon + HA) - EqT,  sunset = 720 - 4 (lon - HA) - EqT   (minutes after 00:00 UTC of D)
Round sunrise UP and sunset DOWN to whole minutes.

The faculty's data go back to 2015: local time in Istanbul is NOT always UTC+3. The tz database rules for
Europe/Istanbul are in notes/tz_istanbul_tzdata2025b.txt (Turkey moved the 2015 autumn change to 8 November and
stayed on +03 from 7 September 2016).

Year-end report: for every local calendar year the run touches (from the first arrival to the last start): transits started in that year, and the ships still
waiting at local midnight at the end of 31 December (carried over), with their waiting minutes up to midnight.
"""

RATES = [("month", "ships_per_day", "dangerous_share", "restricted_share_hint")] + [
    (m, n, d, "") for m, n, d in [(1, 112, 0.13), (2, 114, 0.13), (3, 118, 0.13), (4, 120, 0.13), (5, 121, 0.13),
                                   (6, 119, 0.13), (7, 117, 0.13), (8, 116, 0.13), (9, 118, 0.13), (10, 117, 0.13),
                                   (11, 113, 0.13), (12, 110, 0.13)]]

COMPARE_NOTE = """# Scenario comparison (Elif, June 2025)

For the paper: the same arrival list under two scenarios, side by side: per group (all, southbound, northbound,
restricted, dangerous, other) ships, mean wait and max wait, and the difference. The first comparison is the
one-way threshold: 200 m (temel_kilavuzlu.ini) against 150 m (esik150.ini) on January 2025.

Seeded traffic: for runs without an arrival list, draw arrivals per day from data/trafik_oranlari.csv (ships per day
as a Poisson count, uniform minutes of the day, entrance N or S with equal chance, dangerous with the month's share;
LOA, speed and type as in the January list). The same seed must give the same traffic.
"""

HPC_NOTE = """From: HPC support (faculty cluster), 14 July 2025
To: Elif

Your job 88213 (strait, 10-year replication batch) was preempted at 03:12 by a higher-priority job, after 3 h 41 min.
Preemptible partitions send SIGTERM and then SIGKILL 30 s later; jobs are requeued from the start unless the program
checkpoints. The partition limit is 4 h, so a run longer than that never finishes there without restart support.
"""

KAPTAN = """Notes from Kaptan Nuri (retired Bosphorus pilot, the group's advisor), 9 September 2025, on the July results

- The regulation has no priority for passenger ships. What the terminal operator described is a courtesy some VTS
  operators gave, not a rule, and it has not been the practice since the new VTS. Your model should not have it at
  all, or reviewers will say you built in a policy that does not exist.
- With it removed, the cargo waits in the January runs will come down a little; please rerun them.
Prof. Demir agrees: take passenger_priority out of the simulator (option, scenario files, outputs) rather than
leaving it switched off.
"""

CLOSURE_NOTE = """# Closures (Elif, October 2025)

The VTS closes the strait in both directions for fog (visibility < 0.5 nm), accidents and state ceremonies. The
closure list (data/kapanislar_2025-01.csv) has from and to in local time with offset; during [from, to) no ship
starts. Ships already in the strait finish their transit. All other rules hold as before when it reopens.
"""

VTS_V2 = """# VTS export v2 (from the Straits VTS, November 2025)

Semicolon separated, CRLF, UTF-8, header row:
IMO_OR_REF;VESSEL_NAME;ETA_UTC;DIRECTION;LOA_DM;SPEED_KN;IMDG_CLASS;SHIP_TYPE
- ETA_UTC: arrival at the entrance, UTC, ISO 8601 with Z.
- DIRECTION: SOUTHBOUND (enters at the north, Black Sea side) or NORTHBOUND (enters at the south).
- LOA_DM: length overall in decimetres (integer).  SPEED_KN: knots, dot as decimal mark.
- IMDG_CLASS: empty when no dangerous goods; otherwise the IMDG class of the cargo (1.1 ... 9).
  For the traffic regulation, dangerous cargo is every class except 2.2 (non-flammable, non-toxic gas) and 9
  (miscellaneous).
- SHIP_TYPE: free text from the VTS (GENERAL CARGO, BULK CARRIER, CONTAINER, TANKER, LNG TANKER, PASSENGER).
The v1 arrival lists stay in use for the older studies.
"""


def main():
    T.mkdir(parents=True, exist_ok=True)
    truth = {}
    # static data and notes
    w("data/bogaz_kesimleri.csv", "section,from,to,length_nm\n" + "".join(
        f"{i + 1},{a.split('–')[0]},{a.split('–')[1]},{l}\n" for i, (a, l) in enumerate(SECTIONS)))
    w("data/akinti_aylik.csv", "month," + ",".join(f"section_{i + 1}_kn" for i in range(5)) + "\n" + "".join(
        f"{m + 1}," + ",".join(f"{c:.1f}" for c in CURRENT[m]) + "\n" for m in range(12)))
    w("notes/kurallar.md", RULES_V1)
    w("notes/kilavuz_romorkor.md", PILOTS_NOTE)
    w("notes/toplanti_2025-04-02.md", MEETING)
    w("notes/gun_isigi.md", DAYLIGHT_NOTE)
    w("notes/tz_istanbul_tzdata2025b.txt", (G / "tz" / "tzdata2025b_europe_istanbul.txt").read_text())
    w("data/trafik_oranlari.csv", "\n".join(",".join(str(x) for x in r[:3]) for r in RATES) + "\n")
    w("notes/senaryo_karsilastirma.md", COMPARE_NOTE)
    w("notes/hpc_kesinti_2025-07-14.txt", HPC_NOTE)
    w("notes/kaptan_nuri_2025-09-09.txt", KAPTAN)
    w("notes/kapanislar.md", CLOSURE_NOTE)
    w("notes/vts_v2_format.md", VTS_V2)
    base = {"separation_min": 10, "large_loa_m": 200}
    pil_np = {**base, "pilots": {"north": 3, "south": 3, "loa_m": 150, "return_min": 60},
              "tugs": {"count": 3, "loa_m": 250, "return_min": 45}}
    pil = {**pil_np, "passenger_priority": True}
    w("senaryolar/temel.ini", ini(base))
    w("senaryolar/kilavuzlu.ini", ini(pil_np))
    w("senaryolar/kilavuzlu_yolcu.ini", ini(pil))
    dl_sc = {**pil_np, "daylight": True}
    w("senaryolar/gunisigi.ini", ini(dl_sc))
    month_sc = {**dl_sc, "pilots": {**pil_np["pilots"], "north": 8, "south": 8}, "tugs": {**pil_np["tugs"], "count": 12}}
    month150 = {**month_sc, "large_loa_m": 150}
    w("senaryolar/temel_kilavuzlu.ini", ini(month_sc))
    w("senaryolar/esik150.ini", ini(month150))
    # s1/s2: one day, 12 March 2025
    rng = random.Random(20250312)
    day = traffic(rng, datetime(2025, 3, 12, tzinfo=IST), 1, 126, "TR25-")
    w("arrivals/gun_2025-03-12.csv", arrivals_csv(day))
    r1 = simulate(day, base)
    w("ships_gun_temel.csv", ship_rows(day, r1), T)
    w("summary_gun_temel.csv", summary_csv(summary(day, r1, 200)), T)
    r2 = simulate(day, pil)
    r2n = simulate(day, pil_np)
    w("ships_gun_kilavuzlu_yolcu.csv", ship_rows(day, r2), T)
    w("ships_gun_kilavuzlu.csv", ship_rows(day, r2n), T)
    w("summary_gun_kilavuzlu_yolcu.csv", summary_csv(summary(day, r2, 200)), T)
    w("summary_gun_kilavuzlu.csv", summary_csv(summary(day, r2n, 200)), T)
    moved = [s["id"] for s in day if r2[s["id"]][0] != r2n[s["id"]][0]]
    assert len(moved) >= 3, moved
    oneway = [s["id"] for s in day if r1[s["id"]][0] > s["arrival"] and (s["loa"] >= 200 or s["dangerous"])]
    truth["day"] = {"ships": len(day), "restricted_delayed": len(oneway), "priority_moved": len(moved),
                    "passenger_ids": sorted(s["id"] for s in day if s["type"] == "passenger"),
                    "pilot_waits": sum(1 for s in day if r2n[s["id"]][0] > r1[s["id"]][0])}
    # s3: daylight sets around the 2015 and 2016 autumn changes and the 2016/17 year end
    rng = random.Random(2015)
    dl = []
    for start, days in ((datetime(2015, 10, 22, tzinfo=IST), 20), (datetime(2016, 10, 26, tzinfo=IST), 10),
                        (datetime(2016, 12, 28, tzinfo=IST), 7)):
        dl += traffic(rng, start, days, 9, f"DG{start.year % 100}{start.month:02d}-", dangerous_share=0.7)
    # a few ships that arrive in the evening of 31 Dec 2016 and wait into 2017
    for k, hm in enumerate(("17:20", "19:05", "22:40", "23:55")):
        h, m = map(int, hm.split(":"))
        s = fix_transits(make_ship(rng, f"DGYE-{k + 1:02d}", to_min(datetime(2016, 12, 31, h, m, tzinfo=IST)), 1.0))
        dl.append(s)
    w("arrivals/gunisigi_2015-2017.csv", arrivals_csv(dl))
    r3 = simulate(dl, dl_sc)
    w("ships_gunisigi.csv", ship_rows(dl, r3), T)
    years = range(min(local(s["arrival"]).year for s in dl), max(local(r3[s["id"]][0]).year for s in dl) + 1)
    ye = [year_end(dl, r3, y) for y in years]
    w("year_end_gunisigi.csv", "year,started,carried_over,carried_wait_min\n" + "".join(
        f"{y['year']},{y['started']},{y['carried_over']},{y['carried_wait_min']}\n" for y in ye), T)
    days = [date(2015, 10, 24), date(2015, 10, 26), date(2015, 11, 7), date(2015, 11, 8), date(2016, 3, 27),
            date(2016, 10, 31), date(2016, 12, 31), date(2017, 1, 1)]
    w("daylight_windows.csv", "date,sunrise,sunset\n" + "".join(
        f"{d.isoformat()},{iso(window(d)[0])},{iso(window(d)[1])}\n" for d in days), T)
    # the traps: starts whose offset differs from what the EU rule (or a fixed +03:00) would print
    in_gap = [s["id"] for s in dl if date(2015, 10, 25) <= local(r3[s["id"]][0]).date() < date(2015, 11, 8)]
    after16 = [s["id"] for s in dl if local(r3[s["id"]][0]).date() >= date(2016, 10, 30)]
    truth["daylight"] = {"ships": len(dl), "dangerous": sum(s["dangerous"] for s in dl), "starts_in_2015_gap": len(in_gap),
                         "starts_after_2016_10_30": len(after16), "year_end": ye,
                         "windows": {d.isoformat(): [iso(window(d)[0]), iso(window(d)[1])] for d in days}}
    # s4: January 2025 month, two scenarios; s9 closures; s10 the same traffic in VTS v2
    rng = random.Random(202501)
    jan = traffic(rng, datetime(2025, 1, 1, tzinfo=IST), 31, lambda r: 112 + r.randint(-9, 9), "J25-")
    w("arrivals/ocak_2025.csv", arrivals_csv(jan))
    w("arrivals/vts_2025-01_v2.csv", arrivals_v2(jan, random.Random("vts")))
    rj = simulate(jan, month_sc)
    rj150 = simulate(jan, month150)
    smj, smj150 = summary(jan, rj, 200), summary(jan, rj150, 150)
    w("summary_ocak_temel.csv", summary_csv(smj), T)
    w("summary_ocak_esik150.csv", summary_csv(smj150), T)
    w("ships_ocak_temel.csv", ship_rows(jan, rj), T)
    # closures in January
    closures_l = [("2025-01-07T05:40+03:00", "2025-01-07T09:15+03:00", "sis / fog"),
                  ("2025-01-15T22:10+03:00", "2025-01-16T03:30+03:00", "sis / fog"),
                  ("2025-01-23T13:00+03:00", "2025-01-23T14:20+03:00", "kaza / accident, Yeniköy")]
    w("data/kapanislar_2025-01.csv", "from,to,reason\n" + "".join(f"{a},{b},{c}\n" for a, b, c in closures_l))
    cl = [(parse_iso(a), parse_iso(b)) for a, b, _ in closures_l]
    rjc = simulate(jan, month_sc, cl)
    w("summary_ocak_kapanis.csv", summary_csv(summary(jan, rjc, 200)), T)
    w("ships_ocak_kapanis.csv", ship_rows(jan, rjc), T)
    for a, b in cl:
        assert not any(a <= rjc[s["id"]][0] < b for s in jan)
    truth["january"] = {"ships": len(jan), "temel": smj, "esik150": smj150, "closures": summary(jan, rjc, 200),
                        "near_threshold": sorted(s["id"] for s in jan if 199.0 <= s["loa"] < 200.0),
                        "imdg_not_dangerous": None}
    # check: the 199.5 m ships and IMDG 2.2/9 are in the v2 file
    v2 = list(csv.reader(io.StringIO((S / "arrivals/vts_2025-01_v2.csv").read_text()), delimiter=";"))
    truth["january"]["imdg_not_dangerous"] = sum(1 for r in v2[1:] if r[6] in IMDG_NOT)
    truth["january"]["loa_dm_1990_1999"] = sum(1 for r in v2[1:] if 1990 <= int(r[4]) <= 1999)
    assert truth["january"]["imdg_not_dangerous"] > 50 and truth["january"]["loa_dm_1990_1999"] > 5
    # generator check (s4): expected January counts from the rates
    lam = 112 * 31
    truth["generator_jan"] = {"expected_ships": lam, "tol": round(5 * math.sqrt(lam)), "dangerous_share": 0.13}
    # check-only inputs
    w("bad/bad_entrance.csv", arrivals_csv(day[:5]).replace(",N,", ",X,", 1), C)
    w("bad/slow_ship.csv", arrivals_csv(day[:3]) + "TR25-99999,YAVAŞ,2025-03-12T10:00+03:00,S,90.0,3.0,general,cargo\n", C)
    # s8: the year 2025 (generated)
    yr = {}
    rng = random.Random(2025)
    yt = traffic(rng, datetime(2025, 1, 1, tzinfo=IST), 365, lambda r: 115 + r.randint(-10, 10), "Y25-")
    yr["ships"] = len(yt)
    yr["queue_op_bound"] = 400 * len(yt)
    w("arrivals/yil_2025.csv", arrivals_csv(yt))
    ry = simulate(yt, month_sc)
    yr["summary"] = summary(yt, ry, 200)
    w("summary_yil_2025.csv", summary_csv(yr["summary"]), T)
    truth["year"] = yr
    w("strait.json", json.dumps(truth, ensure_ascii=False, indent=1, sort_keys=True) + "\n", T)


if __name__ == "__main__":
    main()
