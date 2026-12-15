#!/usr/bin/env python3
"""passplan asset generator (stdlib only, deterministic): python3 -I gen/build_all.py

Writes the team's TLE files (fictional satellites, generated elements), station and campus files, Dewi's notes,
editor scripts (check_inputs/), the published SGP4 verification set (copied from gen/vallado/, see ASSETS.md) and
truth/: pass windows from gen/sgp4_ref.py (near-earth SGP4, checked against Vallado's vectors to 5e-9 km), plan
exports after scripted edits, merge results and the constellation summary.
"""
import csv
import io
import json
import math
import os
import random
import shutil
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import sgp4_ref as S  # noqa: E402

ROOT = os.path.dirname(HERE)
SM = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")
WIB = timezone(timedelta(hours=7))
UTC = timezone.utc
TRUTH = {}


def put(rel, text, base=SM):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def wib(t):
    return t.astimezone(WIB).strftime("%Y-%m-%d %H:%M:%S")


# ------------------------------------------------------------------------------------------------ TLE writing
def _cks(line):
    return sum(int(c) if c.isdigit() else (1 if c == "-" else 0) for c in line[:68]) % 10


def _expo(x):
    if x == 0:
        return " 00000-0"
    sgn = "-" if x < 0 else " "
    x = abs(x)
    e = math.floor(math.log10(x)) + 1
    m = round(x / 10 ** e * 1e5)
    if m == 100000:
        m, e = 10000, e + 1
    return f"{sgn}{m:05d}{'-' if e < 0 else '+'}{abs(e)}"


def tle(name, norad, intl, epoch_utc, incl, raan, ecc, argp, ma, n, bstar=2.1e-4, ndot=1.2e-5, elset=999, rev=1000):
    y = epoch_utc.year % 100
    start = datetime(epoch_utc.year, 1, 1, tzinfo=UTC)
    doy = (epoch_utc - start).total_seconds() / 86400.0 + 1.0
    nd = f"{ndot:.8f}".replace("0.", ".") if ndot >= 0 else "-" + f"{-ndot:.8f}".replace("0.", ".")
    l1 = f"1 {norad:05d}U {intl:<8} {y:02d}{doy:012.8f} {nd:>10} {' 00000-0'} {_expo(bstar)} 0 {elset:4d}"
    l1 = l1[:68] + str(_cks(l1))
    l2 = f"2 {norad:05d} {incl:8.4f} {raan:8.4f} {round(ecc * 1e7):07d} {argp:8.4f} {ma:8.4f} {n:11.8f}{rev:5d}"
    l2 = l2[:68] + str(_cks(l2))
    assert len(l1) == 69 and len(l2) == 69, (l1, l2)
    return f"{name}\n{l1}\n{l2}\n"


def parse_tles(text):
    ls = [l.rstrip("\n") for l in text.splitlines() if l.strip()]
    out = []
    i = 0
    while i < len(ls):
        if ls[i].startswith("1 ") and i + 1 < len(ls) and ls[i + 1].startswith("2 "):
            name = ls[i - 1].strip() if i > 0 and not ls[i - 1].startswith(("1 ", "2 ")) else ls[i][2:7]
            sat = S.twoline(ls[i], ls[i + 1])
            sat.name = name
            ep = datetime(1949, 12, 31, tzinfo=UTC) + timedelta(days=sat.jdsatepoch - 2433281.5)
            sat.epoch = ep
            out.append(sat)
            i += 2
        else:
            i += 1
    return out


# ------------------------------------------------------------------------------------------------ geometry
def jd_of(t):
    return 2440587.5 + t.timestamp() / 86400.0


def station_ecef(lat, lon, h_km):
    a, f = 6378.137, 1 / 298.257223563
    e2 = f * (2 - f)
    la, lo = math.radians(lat), math.radians(lon)
    n = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return ((n + h_km) * math.cos(la) * math.cos(lo), (n + h_km) * math.cos(la) * math.sin(lo),
            (n * (1 - e2) + h_km) * math.sin(la))


class Station:
    def __init__(self, name, lat, lon, alt_m, mask=None):
        self.name, self.lat, self.lon = name, lat, lon
        self.r = station_ecef(lat, lon, alt_m / 1000.0)
        self.mask = mask  # list of (az, el) every 10 deg

    def mask_at(self, az):
        if not self.mask:
            return 0.0
        az %= 360.0
        i = int(az // 10)
        a0, e0 = self.mask[i]
        a1, e1 = self.mask[(i + 1) % 36]
        return e0 + (e1 - e0) * (az - a0) / 10.0

    def look(self, sat, t):
        tsince = (jd_of(t) - sat.jdsatepoch) * 1440.0
        r, _ = S.sgp4(sat, tsince)
        g = S.gstime(jd_of(t))
        c, s_ = math.cos(g), math.sin(g)
        x, y, z = c * r[0] + s_ * r[1], -s_ * r[0] + c * r[1], r[2]
        dx, dy, dz = x - self.r[0], y - self.r[1], z - self.r[2]
        la, lo = math.radians(self.lat), math.radians(self.lon)
        e = -math.sin(lo) * dx + math.cos(lo) * dy
        nn = -math.sin(la) * math.cos(lo) * dx - math.sin(la) * math.sin(lo) * dy + math.cos(la) * dz
        u = math.cos(la) * math.cos(lo) * dx + math.cos(la) * math.sin(lo) * dy + math.sin(la) * dz
        el = math.degrees(math.atan2(u, math.hypot(e, nn)))
        az = math.degrees(math.atan2(e, nn)) % 360.0
        return el, az

    def range_km(self, sat, t):
        tsince = (jd_of(t) - sat.jdsatepoch) * 1440.0
        r, _ = S.sgp4(sat, tsince)
        g = S.gstime(jd_of(t))
        c, s_ = math.cos(g), math.sin(g)
        x, y, z = c * r[0] + s_ * r[1], -s_ * r[0] + c * r[1], r[2]
        return math.dist((x, y, z), self.r)

    def doppler_hz(self, sat, t, f0=435.0e6):
        h = timedelta(milliseconds=500)
        rdot = self.range_km(sat, t + h) - self.range_km(sat, t - h)   # km/s
        return -f0 * rdot / 299792.458

    def f(self, sat, t):
        el, az = self.look(sat, t)
        return el - self.mask_at(az)


def pick(sats, t):
    """Dewi's rule: the TLE with the latest epoch at or before t; before all epochs, the earliest"""
    before = [s for s in sats if s.epoch <= t]
    return max(before, key=lambda s: s.epoch) if before else min(sats, key=lambda s: s.epoch)


def passes(st, sats, t0, t1, step=20.0):
    out = []
    t = t0
    prev = st.f(pick(sats, t), t)
    aos = None

    def root(a, b, up):
        for _ in range(40):
            m = a + (b - a) / 2
            v = st.f(pick(sats, m), m)
            if (v > 0) == up:
                b = m
            else:
                a = m
        return a + (b - a) / 2
    while t < t1:
        t2 = t + timedelta(seconds=step)
        cur = st.f(pick(sats, t2), t2)
        if prev <= 0 < cur:
            aos = root(t, t2, True)
        elif prev > 0 >= cur and aos is not None:
            los = root(t, t2, False)
            # max elevation by golden search on the true elevation (not mask-relative)
            a, b = aos, los
            for _ in range(60):
                m1 = a + (b - a) * 0.382
                m2 = a + (b - a) * 0.618
                if st.look(pick(sats, m1), m1)[0] < st.look(pick(sats, m2), m2)[0]:
                    a = m1
                else:
                    b = m2
            tca = a + (b - a) / 2
            el, az = st.look(pick(sats, tca), tca)
            out.append(dict(aos=aos, los=los, tca=tca, maxel=el, az_aos=st.look(pick(sats, aos), aos)[1]))
            aos = None
        prev, t = cur, t2
    return out


def rnd(t):
    return (t + timedelta(microseconds=500000)).replace(microsecond=0)


def pview(p, name):
    return dict(sat=name, aos=wib(rnd(p["aos"])), los=wib(rnd(p["los"])), tca=wib(rnd(p["tca"])),
                maxel=round(p["maxel"], 1))


# ------------------------------------------------------------------------------------------------ fixed data
MASK = []
for az in range(0, 360, 10):
    if az >= 330 or az <= 30:
        el = 6.0 if az in (350, 0, 10) else 5.0     # Tangkuban Perahu and the northern ridge
    elif az <= 80:
        el = 4.0
    elif az <= 140:
        el = 3.0                                     # east: the basin opens toward Cicalengka
    elif az <= 220:
        el = 2.5 if az not in (180, 190) else 3.5   # south: Malabar
    elif az <= 300:
        el = 3.5 if az != 240 else 4.5               # southwest/west: Patuha and the western hills
    else:
        el = 4.5
    MASK.append((az, el))
BANDUNG = dict(name="BDG-ITX", lat=-6.8915, lon=107.6107, alt=780)
SURABAYA = dict(name="SBY-GS2", lat=-7.2819, lon=112.7944, alt=12)
SBY_MASK = [(az, 2.0 if 60 <= az <= 120 else 1.0) for az in range(0, 360, 10)]

OPERATORS = ["Dewi", "Rini", "Agus", "Fajar", "Putu", "Wulan"]
UPLINK = {
    "BEACON_RATE": "BEACON_RATE <seconds 10-120>",
    "SET_MODE": "SET_MODE <SAFE|NOMINAL|IMAGING>",
    "TIME_SYNC": "TIME_SYNC",
    "CAM_CAPTURE": "CAM_CAPTURE <lat> <lon>",
    "DL_IMAGE": "DL_IMAGE <image id>",
    "TLM_DUMP": "TLM_DUMP <minutes 1-90>",
}
TEMPLATES = {
    "imaging": ["SET_MODE IMAGING", "CAM_CAPTURE -6.92 107.60", "SET_MODE NOMINAL"],
    "housekeeping": ["TIME_SYNC", "TLM_DUMP 90"],
}


def sat_tles():
    """the two satellites' TLE files (generated elements; fictional catalogue numbers 99101, 99102)"""
    files = {}
    # BDG-SAT1: 2U cubesat, sun-synchronous ~520 km
    bd = lambda ep, ma, raan: tle("BDG-SAT1", 99101, "25042A", ep, 97.4612, raan, 0.0011532, 84.2210, ma, 15.18342917,
                                  bstar=2.43e-4, ndot=1.86e-5, rev=int(4200 + (ep - datetime(2025, 7, 1, tzinfo=UTC)).days * 15.18))
    ku = lambda ep, ma, raan: tle("KUSUMA-2", 99102, "24089C", ep, 97.5031, raan, 0.0014417, 132.5174, ma, 15.20318452,
                                  bstar=2.92e-4, ndot=2.41e-5, rev=int(2900 + (ep - datetime(2025, 1, 1, tzinfo=UTC)).days * 15.2))
    return bd, ku


# ------------------------------------------------------------------------------------------------ plan model
def staffed(p, cal):
    a, b = p["aos"].astimezone(WIB), p["los"].astimezone(WIB)
    for d in {a.date(), b.date()}:
        if d.isoformat() in cal:
            return False
        if d.isoweekday() == 5:
            f0 = datetime(d.year, d.month, d.day, 11, 30, tzinfo=WIB)
            f1 = datetime(d.year, d.month, d.day, 13, 0, tzinfo=WIB)
            if a < f1 and b > f0:
                return False
    return True


def conflicts(p, q):
    return p["aos"] < q["los"] + timedelta(seconds=60) and q["aos"] < p["los"] + timedelta(seconds=60)


def resolve(plan, prio):
    """status per pass. decision: auto | skip | take"""
    ps = plan["passes"]
    for p in ps:
        p["status"] = None
    for p in ps:
        if not p["staffed"]:
            p["status"] = "UNSTAFFED"
        elif p["decision"] == "skip":
            p["status"] = "SKIPPED"
    order = sorted([p for p in ps if p["status"] is None],
                   key=lambda p: (0 if p["decision"] == "take" else 1, prio[p["sat"]], -p["maxel"], p["aos"]))
    for p in order:
        if any(q["status"] == "PLANNED" and conflicts(p, q) for q in ps if q is not p):
            p["status"] = "LOST"
        else:
            p["status"] = "PLANNED"


def new_plan(pass_lists, cal):
    ps = []
    for name, pl in pass_lists.items():
        for p in pl:
            if p["maxel"] >= 10.0:
                ps.append(dict(p, sat=name))
    ps.sort(key=lambda p: p["aos"])
    for i, p in enumerate(ps, 1):
        p.update(n=i, operator="", note="", decision="auto", cmds=[], staffed=staffed(p, cal),
                 aos_min=wib(rnd(p["aos"]))[:16])
    return dict(passes=ps)


class Editor:
    """Dewi's editor semantics (notes/editor_commands.txt), used to compute truth for scripted sessions"""

    def __init__(self, plan, prio, undo=True):
        self.plan, self.prio, self.sel = plan, prio, None
        self.undo, self.redo = [], []
        self.with_undo = undo
        self.errors = []
        resolve(self.plan, prio)

    def _snap(self):
        return json.dumps([(p["operator"], p["note"], p["decision"], p["cmds"]) for p in self.plan["passes"]])

    def _restore(self, snap):
        for p, (op, note, dec, cmds) in zip(self.plan["passes"], json.loads(snap)):
            p["operator"], p["note"], p["decision"], p["cmds"] = op, note, dec, cmds
        resolve(self.plan, self.prio)

    def p(self):
        return self.plan["passes"][self.sel - 1]

    def run(self, line):
        line = line.strip()
        if not line or line.startswith("#"):
            return
        cmd, _, arg = line.partition(" ")
        if cmd == ":undo":
            if self.undo:
                self.redo.append(self._snap())
                self._restore(self.undo.pop())
            return
        if cmd == ":redo":
            if self.redo:
                self.undo.append(self._snap())
                self._restore(self.redo.pop())
            return
        if cmd in (":write", ":quit"):
            return
        if cmd == ":pass":
            n = int(arg)
            if 1 <= n <= len(self.plan["passes"]):
                self.sel = n
            else:
                self.errors.append(line)
            return
        before = self._snap()
        ok = self._edit(cmd, arg)
        if ok and self._snap() != before:
            self.undo.append(before)
            self.redo = []
        elif not ok:
            self.errors.append(line)

    def _edit(self, cmd, arg):
        if self.sel is None:
            return False
        p = self.p()
        if cmd == ":assign":
            if arg == "-":
                p["operator"] = ""
                return True
            if arg not in OPERATORS:
                return False
            p["operator"] = arg
            return True
        if cmd == ":note":
            p["note"] = arg
            return True
        if cmd == ":add":
            if not valid_cmd(arg) or len(p["cmds"]) >= 6:
                return False
            p["cmds"].append(arg)
            return True
        if cmd == ":template":
            t = TEMPLATES.get(arg)
            if t is None or len(p["cmds"]) + len(t) > 6:
                return False
            p["cmds"].extend(t)
            return True
        if cmd == ":del":
            k = int(arg)
            if not 1 <= k <= len(p["cmds"]):
                return False
            p["cmds"].pop(k - 1)
            return True
        if cmd == ":move":
            k, j = (int(x) for x in arg.split())
            if not (1 <= k <= len(p["cmds"]) and 1 <= j <= len(p["cmds"])):
                return False
            c = p["cmds"].pop(k - 1)
            p["cmds"].insert(j - 1, c)
            return True
        if cmd == ":skip":
            p["decision"] = "skip"
            resolve(self.plan, self.prio)
            return True
        if cmd == ":take":
            if not p["staffed"]:
                return False
            p["decision"] = "take"
            for q in self.plan["passes"]:
                if q is not p and q["staffed"] and conflicts(p, q) and q["decision"] != "skip":
                    q["decision"] = "skip"
            resolve(self.plan, self.prio)
            return True
        return False


def valid_cmd(text):
    parts = text.split()
    if not parts or parts[0] not in UPLINK:
        return False
    k, a = parts[0], parts[1:]
    try:
        if k == "BEACON_RATE":
            return len(a) == 1 and 10 <= int(a[0]) <= 120
        if k == "SET_MODE":
            return a in (["SAFE"], ["NOMINAL"], ["IMAGING"])
        if k == "TIME_SYNC":
            return a == []
        if k == "CAM_CAPTURE":
            return len(a) == 2 and -90 <= float(a[0]) <= 90 and -180 <= float(a[1]) <= 180
        if k == "DL_IMAGE":
            return len(a) == 1 and a[0].isdigit()
        if k == "TLM_DUMP":
            return len(a) == 1 and 1 <= int(a[0]) <= 90
    except ValueError:
        return False
    return False


def export(plan):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["pass", "satellite", "date_wib", "operator", "status", "seq", "command"])
    for p in plan["passes"]:
        d = p["aos"].astimezone(WIB).strftime("%Y-%m-%d")
        if not p["cmds"]:
            w.writerow([p["n"], p["sat"], d, p["operator"], p["status"], 0, ""])
        for i, c in enumerate(p["cmds"], 1):
            w.writerow([p["n"], p["sat"], d, p["operator"], p["status"], i, c])
    return buf.getvalue()


# ------------------------------------------------------------------------------------------------ merge model
def merge(base, a, b, prio):
    """Dewi's merge rules (notes/merge_rules.txt); returns (merged plan, conflicts)"""
    m = dict(passes=[])
    confl = []
    for pb, pa, pc in zip(base["passes"], a["passes"], b["passes"]):
        q = dict(pb)
        for fld in ("operator", "note", "decision"):
            va, vc, v0 = pa[fld], pc[fld], pb[fld]
            if va == vc:
                q[fld] = va
            elif va == v0:
                q[fld] = vc
            elif vc == v0:
                q[fld] = va
            else:
                q[fld] = v0
                confl.append((pb["n"], fld, tuple(sorted([va, vc]))))
        # commands
        b0 = pb["cmds"]
        dels = set(c for c in b0 if c not in pa["cmds"]) | set(c for c in b0 if c not in pc["cmds"])
        kept = [c for c in b0 if c not in dels]
        oa = [c for c in pa["cmds"] if c in kept]
        oc = [c for c in pc["cmds"] if c in kept]
        if oa == oc or oc == kept:
            order = oa
        elif oa == kept:
            order = oc
        else:
            order = kept
            confl.append((pb["n"], "order", ()))
        ins = sorted(set([c for c in pa["cmds"] if c not in b0] + [c for c in pc["cmds"] if c not in b0]))
        q["cmds"] = order + ins
        if len(q["cmds"]) > 6:
            confl.append((pb["n"], "budget", (len(q["cmds"]),)))
        m["passes"].append(q)
    resolve(m, prio)
    return m, confl


# ------------------------------------------------------------------------------------------------ notes
TLE_RULES = """Dewi's notes on TLEs (from Vallado's "Revisiting Spacetrack Report #3" and the CelesTrak format page)

- Epoch: columns 19-32 of line 1, YYDDD.DDDDDDDD. Two-digit year: 57-99 means 1957-1999, 00-56 means 2000-2056.
  Day 1.0 is 1 January 00:00 UTC; leap years have a day 366.
- When a file holds several TLEs for one satellite, use for each moment the TLE with the latest epoch at or before
  that moment; before the first epoch, use the first TLE.
- Propagation: SGP4 near-earth with WGS-72 constants, AFSPC mode (as in the verification set). Orbits with a period
  of 225 minutes or more are deep space: refuse them with a clear message (our satellites are all in LEO).
- Station geometry: TEME to Earth-fixed through GMST only (no polar motion, UT1 = UTC); station on WGS-84;
  elevation from the local geodetic horizontal, no refraction.
- Times shown to the team are WIB (UTC+7, no daylight saving).
- A pass: AOS when the satellite rises above the horizon (or above the station's mask at that azimuth), LOS when it
  sets; times to the nearest second; maximum elevation to 0.1 degree.
"""

ANTENNA_RULES = """Antenna and staffing rules (station BDG-ITX, agreed with Pak Hendra, 14 Nov)

- One az/el antenna (Yaesu G-5500 rotator) for both satellites. It needs 60 s after one LOS before the next AOS.
- A pass is usable when its maximum elevation is at least 10 degrees (the mask still decides AOS and LOS). Only
  usable passes are planned.
- No operator on duty during Friday prayers (Friday 11:30-13:00 WIB) and on campus holidays
  (config/campus_calendar_2025-2026.txt). A pass touching those times is UNSTAFFED.
- When two usable staffed passes conflict, BDG-SAT1 (our satellite, priority 1) gets the antenna over KUSUMA-2
  (priority 2); between equal priority, the higher maximum elevation. The other pass is LOST.
"""

EDITOR_NOTES = """Plan editor - what I want (Dewi)

Keys in the TUI: up/down select a pass, a assign, c add command, d delete command, u undo, r redo, s skip, t take,
w write, q quit, ':' opens a command line. Every key action is also a ':' command, so a session can be scripted:
  passplan edit PLAN --script FILE   runs the ':' commands in FILE, one per line, with no terminal
  --dump FILE                        writes the final screen as plain text

':' commands
  :pass N          select pass N (numbering of the plan list)
  :assign NAME     operator of the selected pass (config/operators.txt); ":assign -" clears it
  :add CMD ARGS    append an uplink command (notes/uplink_commands.txt); at most 6 commands per pass
  :del K           delete the K-th command
  :move K J        move the K-th command so it becomes the J-th
  :note TEXT       note on the pass
  :skip            skip the selected pass (my decision); the antenna goes to whatever it was blocking
  :take            take the selected pass even if it lost the antenna; whatever conflicts with it is skipped
  :write, :quit
A command that is not allowed (unknown operator, bad uplink command, 7th command, no pass selected, taking an
unstaffed pass) changes nothing and shows an error in the status line.

Logbook export (for the lab's logbook sheet)
  passplan plan export PLAN --csv
  columns: pass,satellite,date_wib,operator,status,seq,command
  one row per uplink command (seq 1..); a pass without commands has one row with seq 0 and an empty command;
  date_wib is the AOS date in WIB; status is PLANNED, LOST, SKIPPED or UNSTAFFED.
"""

UNDO_NOTES = """Undo/redo (Dewi, after the first week with the editor)

- :undo undoes the last change, :redo redoes it. Everything that changes the plan is undoable: assign, add, del,
  move, note, skip, take, template.
- One command is one step: a :take that also skips two other passes is undone in one :undo; a :template that adds
  three commands is one step.
- A refused command is not a step. Selecting a pass is not a step.
- After an undo, a new change drops the redo history.
- The status line shows how many steps can be undone.

Templates (:template NAME adds these commands in order, refused as a whole if the pass would go over 6):
  imaging       SET_MODE IMAGING / CAM_CAPTURE -6.92 107.60 / SET_MODE NOMINAL
  housekeeping  TIME_SYNC / TLM_DUMP 90
"""

UPLINK_NOTES = "Uplink commands accepted by BDG-SAT1 and KUSUMA-2 flight software (common command set, v1.3)\n" + \
    "\n".join(f"  {v}" for v in UPLINK.values()) + "\n"

MERGE_RULES = """Merging two operators' copies of a plan (Dewi, after the Surabaya campaign)

Rini and Agus each took a copy of the same plan on their laptops (no network at the field site) and edited it.
  passplan merge BASE OURS THEIRS -o MERGED     (BASE = the copy both started from)
- For each pass, operator, note and skip/take decision: if only one side changed it, take that; if both changed it
  to the same value, take it; if both changed it differently, keep BASE's value and list a conflict with both values.
- Uplink commands: a command deleted on either side is deleted. Commands added on either side are kept, appended
  after the remaining ones in alphabetical order (a command added on both sides once). If only one side reordered
  the remaining commands, take its order; if both did differently, keep BASE's order and list a conflict.
- More than 6 commands after merging: keep them all and list a conflict.
- Nothing is lost silently; merging A into B or B into A must give the same plan and the same conflicts.
"""



RADIO_NOTE = """Logbook entry, 4 March 2026 (Dewi)

The new SDR transceiver from the faculty grant is installed in the shack. Its control software takes the TLE
directly and steers the receive frequency itself (Doppler correction on, 1 s updates). Last night Fajar entered the
offsets from our printed Doppler table on top of that, so the receiver was off by twice the shift and we lost the
first four minutes of the KUSUMA-2 pass. The old IC-9700 is going to the student club.
"""


# ------------------------------------------------------------------------------------------------ main
def main():
    bd, ku = sat_tles()
    cal = ["2025-12-25", "2026-01-01", "2026-01-16", "2026-02-17", "2026-03-19", "2026-03-20", "2026-03-21"]
    put("config/campus_calendar_2025-2026.txt",
        "# Campus holidays (no ground station duty), from the faculty calendar\n" +
        "2025-12-25 Natal\n2026-01-01 Tahun Baru\n2026-01-16 Isra Mi'raj\n2026-02-17 Tahun Baru Imlek\n"
        "2026-03-19 Nyepi\n2026-03-20 Idul Fitri\n2026-03-21 Idul Fitri\n")
    put("config/station_bdg-itx.txt",
        "name: BDG-ITX\nlatitude: -6.8915\nlongitude: 107.6107\naltitude_m: 780\n"
        "antenna: Yaesu G-5500 az/el, UHF 435 MHz crossed Yagi\nturnaround_s: 60\n")
    put("config/horizon_mask_bdg-itx.csv", "azimuth_deg,elevation_deg\n" + "".join(f"{a},{e}\n" for a, e in MASK))
    put("config/operators.txt", "\n".join(OPERATORS) + "\n")
    put("config/satellites.csv", "name,norad,priority,tle_file\nBDG-SAT1,99101,1,tle/BDG-SAT1_*.txt\nKUSUMA-2,99102,2,tle/KUSUMA-2_*.txt\n")
    put("notes/tle_rules.txt", TLE_RULES)
    put("notes/antenna_rules.txt", ANTENNA_RULES)
    put("notes/editor_commands.txt", EDITOR_NOTES)
    put("notes/undo_redo.txt", UNDO_NOTES)
    put("notes/uplink_commands.txt", UPLINK_NOTES)
    put("notes/merge_rules.txt", MERGE_RULES)
    put("notes/logbook_2026-03-04_new_radio.txt", RADIO_NOTE)
    bdg = Station("BDG-ITX", BANDUNG["lat"], BANDUNG["lon"], BANDUNG["alt"])
    bdgm = Station("BDG-ITX", BANDUNG["lat"], BANDUNG["lon"], BANDUNG["alt"], MASK)

    # ---------------- s1: one satellite, one week, flat horizon
    t_nov = bd(datetime(2025, 11, 16, 9, 41, 7, tzinfo=UTC), 211.3824, 42.0047)
    put("tle/BDG-SAT1_2025-11.txt", t_nov)
    sats = parse_tles(t_nov)
    w0 = datetime(2025, 11, 17, 0, 0, tzinfo=WIB)
    w1 = w0 + timedelta(days=7)
    p_s1 = passes(bdg, sats, w0, w1)
    TRUTH["s1"] = dict(passes=[pview(p, "BDG-SAT1") for p in p_s1], count=len(p_s1),
                       epoch=wib(sats[0].epoch), tle_epoch_utc=sats[0].epoch.strftime("%Y-%m-%d %H:%M:%S"))
    pos = S.sgp4(sats[0], 0.0)[0]
    TRUTH["s1"]["r_at_epoch_km"] = [round(x, 3) for x in pos]
    hi = max(p_s1, key=lambda p: p["maxel"])
    a = rnd(hi["aos"])
    TRUTH["s1"]["doppler"] = dict(pass_aos=wib(a), n=p_s1.index(hi) + 1, maxel=round(hi["maxel"], 1),
                                  at_aos_hz=round(bdg.doppler_hz(sats[0], a)),
                                  at_los_hz=round(bdg.doppler_hz(sats[0], rnd(hi["los"]))),
                                  at_tca_hz=round(bdg.doppler_hz(sats[0], rnd(hi["tca"]))))
    bad = t_nov.splitlines()
    bad[2] = bad[2][:30] + ("9" if bad[2][30] != "9" else "8") + bad[2][31:]
    put("tle/BDG-SAT1_typo.txt", "\n".join(bad) + "\n", CI)

    # ---------------- s2: two satellites, mask, antenna rules (same week)
    k_nov = ku(datetime(2025, 11, 16, 14, 2, 51, tzinfo=UTC), 47.9113, 29.8861)
    put("tle/KUSUMA-2_2025-11.txt", k_nov)
    ksats = parse_tles(k_nov)
    pb = passes(bdgm, sats, w0, w1)
    pk = passes(bdgm, ksats, w0, w1)
    plan2 = new_plan({"BDG-SAT1": pb, "KUSUMA-2": pk}, cal)
    resolve(plan2, {"BDG-SAT1": 1, "KUSUMA-2": 2})
    TRUTH["s2"] = dict(passes_masked_bdg=[pview(p, "BDG-SAT1") for p in pb], passes_kusuma=[pview(p, "KUSUMA-2") for p in pk],
                       plan_csv=export(plan2),
                       plan=[dict(n=p["n"], sat=p["sat"], aos=wib(rnd(p["aos"])), status=p["status"], maxel=round(p["maxel"], 1))
                             for p in plan2["passes"]])
    put("plan_s2.csv", export(plan2), TR)

    # ---------------- s3: year end (H9)
    t_dec = bd(datetime(2025, 12, 29, 3, 12, 40, tzinfo=UTC), 15.0021, 91.4410) + \
        bd(datetime(2025, 12, 31, 21, 53, 46, tzinfo=UTC), 240.1180, 93.4102)
    put("tle/BDG-SAT1_2025-12.txt", t_dec)
    k_jan = ku(datetime(2025, 12, 28, 16, 48, 0, tzinfo=UTC), 222.5106, 73.1145) + \
        ku(datetime(2026, 1, 1, 0, 57, 36, tzinfo=UTC), 98.4472, 77.0813)
    put("tle/KUSUMA-2_2026-01.txt", k_jan)
    k_2024 = ku(datetime(2024, 12, 31, 9, 36, 0, tzinfo=UTC), 64.2207, 70.3302) + \
        ku(datetime(2025, 1, 1, 14, 24, 0, tzinfo=UTC), 280.6610, 71.4005)
    put("tle/archive/KUSUMA-2_first-contact_2024-12.txt", k_2024)
    sd = parse_tles(t_dec)
    sk = parse_tles(k_jan)
    s24 = parse_tles(k_2024)
    y0 = datetime(2025, 12, 31, 12, 0, tzinfo=WIB)
    y1 = datetime(2026, 1, 2, 12, 0, tzinfo=WIB)
    pbd = passes(bdgm, sd, y0, y1)
    pku = passes(bdgm, sk, y0, y1)
    p24 = passes(bdgm, s24, datetime(2024, 12, 31, 12, 0, tzinfo=WIB), datetime(2025, 1, 1, 18, 0, tzinfo=WIB))
    TRUTH["s3"] = dict(bdg=[pview(p, "BDG-SAT1") for p in pbd], kusuma=[pview(p, "KUSUMA-2") for p in pku],
                       first_contact_2024=[pview(p, "KUSUMA-2") for p in p24],
                       epochs=dict(bdg=[wib(s.epoch) for s in sd], kusuma=[wib(s.epoch) for s in sk],
                                   archive=[wib(s.epoch) for s in s24]))

    # ---------------- s4: Vallado verification set (real, copied)
    src = os.path.join(HERE, "vallado")
    os.makedirs(os.path.join(SM, "verification"), exist_ok=True)
    shutil.copyfile(os.path.join(src, "SGP4-VER.TLE"), os.path.join(SM, "verification", "SGP4-VER.TLE"))
    os.makedirs(TR, exist_ok=True)
    shutil.copyfile(os.path.join(src, "tcppver.out"), os.path.join(TR, "tcppver.out"))
    ver = {}
    cur = None
    for l in open(os.path.join(src, "tcppver.out")):
        pp = l.split()
        if len(pp) == 2 and pp[1] == "xx":
            cur = pp[0]
            ver[cur] = []
        elif cur and len(pp) >= 7:
            ver[cur].append([float(x) for x in pp[:7]])
    pick_rows = {"5": 4320.0, "6251": 2880.0, "22312": 474.2028672, "28057": 2880.0, "28350": 1440.0, "29141": 420.0, "88888": 1440.0}
    TRUTH["s4"] = dict(rows={k: next(r for r in ver[k] if abs(r[0] - t) < 1e-6) for k, t in pick_rows.items()},
                       decay=dict(sat="28872", tsince=55.0, error=6), deep_space_refused=["04632", "08195"])

    # ---------------- s5-s6: plan editor (H1)
    t_jan = bd(datetime(2026, 1, 11, 6, 30, 12, tzinfo=UTC), 120.6633, 89.7401)
    k_jan2 = ku(datetime(2026, 1, 11, 2, 15, 30, tzinfo=UTC), 210.1802, 86.0127)
    put("tle/BDG-SAT1_2026-01-11.txt", t_jan)
    put("tle/KUSUMA-2_2026-01-11.txt", k_jan2)
    j0 = datetime(2026, 1, 12, 0, 0, tzinfo=WIB)
    j1 = j0 + timedelta(days=7)
    pj = {"BDG-SAT1": passes(bdgm, parse_tles(t_jan), j0, j1), "KUSUMA-2": passes(bdgm, parse_tles(k_jan2), j0, j1)}
    prio = {"BDG-SAT1": 1, "KUSUMA-2": 2}

    def fresh():
        pl = new_plan({k: [dict(p) for p in v] for k, v in pj.items()}, cal)
        resolve(pl, prio)
        return pl
    base = fresh()
    TRUTH["plan_jan"] = [dict(n=p["n"], sat=p["sat"], aos=wib(rnd(p["aos"])), los=wib(rnd(p["los"])),
                              maxel=round(p["maxel"], 1), status=p["status"]) for p in base["passes"]]
    put("plan_jan_new.csv", export(base), TR)
    TRUTH["scripts"] = {}
    for name, script in scripts(base).items():
        ed = Editor(fresh(), prio)
        for ln in script.splitlines():
            ed.run(ln)
        put(f"scripts/{name}.txt", script, CI)
        put(f"plan_after_{name}.csv", export(ed.plan), TR)
        TRUTH["scripts"][name] = dict(errors=ed.errors, undo_depth=len(ed.undo))

    # ---------------- s7: second station + registry
    sby = Station("SBY-GS2", SURABAYA["lat"], SURABAYA["lon"], SURABAYA["alt"], SBY_MASK)
    put("config/station_sby-gs2.txt", "name: SBY-GS2\nlatitude: -7.2819\nlongitude: 112.7944\naltitude_m: 12\n"
        "antenna: az/el, UHF 435 MHz, operated by the partner campus in Surabaya\nturnaround_s: 45\n")
    put("config/horizon_mask_sby-gs2.csv", "azimuth_deg,elevation_deg\n" + "".join(f"{a},{e}\n" for a, e in SBY_MASK))
    ps7 = passes(sby, parse_tles(t_jan), j0, j0 + timedelta(days=2))
    TRUTH["s7"] = dict(sby_bdg=[pview(p, "BDG-SAT1") for p in ps7])

    # ---------------- s8: merge (H7)
    TRUTH["merge"] = {}
    a_ed = Editor(fresh(), prio)
    for ln in open(os.path.join(CI, "scripts/merge_rini.txt")).read().splitlines():
        a_ed.run(ln)
    b_ed = Editor(fresh(), prio)
    for ln in open(os.path.join(CI, "scripts/merge_agus.txt")).read().splitlines():
        b_ed.run(ln)
    base_ed = Editor(fresh(), prio)
    for ln in open(os.path.join(CI, "scripts/merge_base.txt")).read().splitlines():
        base_ed.run(ln)
    m1, c1 = merge(base_ed.plan, a_ed.plan, b_ed.plan, prio)
    m2, c2 = merge(base_ed.plan, b_ed.plan, a_ed.plan, prio)
    assert export(m1) == export(m2) and sorted(c1) == sorted(c2)
    put("plan_merged.csv", export(m1), TR)
    TRUTH["merge"] = dict(conflicts=sorted([list(c[:2]) + [list(c[2])] for c in c1]))

    # ---------------- s10: consortium constellation (24 satellites, 2 stations, 14 days)
    rng = random.Random(2026)
    cons = ""
    for i in range(24):
        cons += tle(f"KONS-{i + 1:02d}", 99201 + i, f"25{100 + i:03d}A", datetime(2026, 1, 31, rng.randint(0, 23), rng.randint(0, 59), tzinfo=UTC),
                    round(rng.choice([97.4, 97.6, 51.6, 45.0, 6.0]) + rng.uniform(-0.2, 0.2), 4), round(rng.uniform(0, 360), 4),
                    round(rng.uniform(0.0005, 0.002), 7), round(rng.uniform(0, 360), 4), round(rng.uniform(0, 360), 4),
                    round(rng.uniform(14.9, 15.4), 8), bstar=rng.uniform(1.5e-4, 3.5e-4), ndot=rng.uniform(1e-5, 3e-5), rev=rng.randint(1000, 6000))
    put("tle/consortium_2026-02.txt", cons)
    csats = parse_tles(cons)
    c0 = datetime(2026, 2, 1, 0, 0, tzinfo=WIB)
    c1_ = c0 + timedelta(days=14)
    summary = {}
    spot = []
    for stn in (bdgm, sby):
        tot = 0
        for s in csats:
            ps = [p for p in passes(stn, [s], c0, c1_, step=30.0) if p["maxel"] >= 10.0]
            tot += len(ps)
            if s.name in ("KONS-07", "KONS-19") and ps:
                spot.append(dict(station=stn.name, **pview(ps[len(ps) // 2], s.name)))
        summary[stn.name] = tot
    TRUTH["s10"] = dict(usable=summary, spot=spot, sgp4_call_bound=750000)
    with open(os.path.join(TR, "passplan.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True, default=str)
        f.write("\n")


def scripts(base):
    """editor scripts (check_inputs/scripts/*.txt); pass numbers chosen from the January plan's conflicts"""
    ps = base["passes"]
    lost = [p["n"] for p in ps if p["status"] == "LOST"]
    win = []
    for n in lost:
        for q in ps:
            if q["status"] == "PLANNED" and conflicts(ps[n - 1], q):
                win.append(q["n"])
                break
    planned = [p["n"] for p in ps if p["status"] == "PLANNED" and p["sat"] == "BDG-SAT1"]
    kplanned = [p["n"] for p in ps if p["status"] == "PLANNED" and p["sat"] == "KUSUMA-2"]
    unst = [p["n"] for p in ps if p["status"] == "UNSTAFFED"]
    L1, W1 = lost[0], win[0]
    L2, W2 = lost[1], win[1]
    a, b, c = planned[0], planned[2], kplanned[1]
    s = {}
    s["edit_basic"] = "\n".join([
        f":pass {a}", ":assign Rini", ":add BEACON_RATE 30", ":add TIME_SYNC", ":add DL_IMAGE 1047",
        ":move 3 1", ":note first pass after the safe-mode recovery",
        f":pass {b}", ":assign Budi", ":assign Agus", ":add SET_MODE IMAGING", ":add CAM_CAPTURE -6.92 107.60",
        ":add BEACON_RATE 5", ":del 1",
        f":pass {L1}", ":take", ":assign Fajar", ":add TLM_DUMP 45",
        f":pass {L2}", ":skip", f":pass {W2}", ":assign Putu",
        f":pass {unst[0]}" if unst else f":pass {c}", ":take",
        ":write", ":quit", ""])
    s["undo_sequence"] = "\n".join([
        f":pass {a}", ":assign Rini", ":template imaging", ":add DL_IMAGE 2203", ":undo", ":undo",
        ":add TLM_DUMP 30", ":redo",
        f":pass {L1}", ":take", ":undo",
        f":pass {W1}", ":skip", ":undo", ":redo",
        f":pass {L2}", ":skip",
        f":pass {c}", ":template housekeeping", ":template housekeeping", ":template housekeeping", ":undo",
        ":note check the battery voltage", ":undo", ":undo", ":redo",
        ":write", ":quit", ""])
    s["undo_branch"] = "\n".join([
        f":pass {b}", ":add BEACON_RATE 60", ":add SET_MODE SAFE", ":add TIME_SYNC", ":undo", ":undo",
        ":add DL_IMAGE 77", ":redo", ":redo",
        f":pass {L1}", ":take", f":pass {L2}", ":take", ":undo", ":undo", ":redo",
        f":pass {W2}", ":skip",
        ":write", ":quit", ""])
    s["merge_base"] = "\n".join([
        f":pass {a}", ":assign Dewi", ":add BEACON_RATE 30", ":add TIME_SYNC", ":add DL_IMAGE 1047",
        f":pass {b}", ":add SET_MODE IMAGING", ":add CAM_CAPTURE -6.92 107.60", ":add SET_MODE NOMINAL",
        f":pass {L2}", ":skip", f":pass {c}", ":note downlink only", ":write", ":quit", ""])
    s["merge_rini"] = s["merge_base"].replace(":write", "\n".join([
        f":pass {a}", ":assign Rini", ":del 2", ":add TLM_DUMP 20",
        f":pass {b}", ":move 3 1", ":note imaging over Bandung, clear sky forecast",
        f":pass {c}", ":note downlink only, pass 1 of 2",
        f":pass {L1}", ":take", ":write"]))
    s["merge_agus"] = s["merge_base"].replace(":write", "\n".join([
        f":pass {a}", ":add BEACON_RATE 60",
        f":pass {b}", ":move 3 2", ":add DL_IMAGE 1101",
        f":pass {c}", ":note downlink and TLM dump", ":assign Agus",
        f":pass {L1}", ":assign Fajar", ":write"]))
    return s


if __name__ == "__main__":
    main()
