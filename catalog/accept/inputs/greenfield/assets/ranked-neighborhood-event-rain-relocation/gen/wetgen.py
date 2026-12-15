#!/usr/bin/env python3
"""Generator for wetplan (ranked-neighborhood-event-rain-relocation): Dev's fest/ folder + QA truth.

Stdlib only, deterministic (no randomness beyond a fixed seed for the rota). Usage:
    python3 -I gen/wetgen.py --out samples --truth truth --check-inputs check_inputs
The QA reference solver below is exhaustive (depth-first search over the moved activities in start order with a
placed-count bound), so every truth plan is the unique optimum of the rules stated in the idea file:
  1. place as many affected activities as possible;
  2. (s9) then change as few baseline placements as possible;
  3. then, taking activities by (start, id), give each the smallest room that still allows 1-2 (room size =
     the capacity column for its layout, ties by room code).
"""
import argparse, csv, hashlib, io, json, os, random
from pathlib import Path

SEED = 2027

def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)

def fmt(t):
    return f"{t // 60:02d}:{t % 60:02d}"

# ----------------------------------------------------------------------------------------------- the plan (s1)
ZONES = [  # id, name, kind, carry minutes from zone to the centre loading bay, activities allowed at once
    ("main_stage", "Main Lawn stage", "outdoor", 12, 1),
    ("family_lawn", "Family Lawn", "outdoor", 8, 2),
    ("bandstand", "Bandstand", "covered", 6, 1),
    ("walled_garden", "Walled Garden", "outdoor", 10, 1),
    ("market_row", "Market Row (gazebos)", "outdoor", 4, 6),
    ("sports_pitch", "Sports pitch", "outdoor", 15, 2),
    ("centre_foyer", "Community centre foyer", "indoor", 0, 1),
    ("centre_hall", "Community centre Main Hall", "indoor", 0, 1),
]
CONC = {z[0]: z[4] for z in ZONES}
INDOOR_ROOM = {"centre_foyer": "G02", "centre_hall": "G01"}

# id, title, zone, start, end, audience, layout, power, step_free (as Dev typed it), team, stewards needed, kit,
# outdoor_only
A = [
    ("A01", "Opening and Ashgrove Primary choir", "main_stage", "11:00", "11:40", 90, "seated", "32A", "yes", "red", 2, ["PA_MAIN", "RISERS"], False),
    ("A02", "Ashgrove Steel", "main_stage", "11:55", "12:40", 140, "standing", "32A", "no", "red", 3, ["PA_MAIN"], False),
    ("A03", "Dhol Academy drummers", "main_stage", "12:55", "13:35", 120, "standing", "32A", "no", "red", 3, ["PA_MAIN"], False),
    ("A04", "Mayor's welcome and community awards", "main_stage", "13:35", "14:05", 100, "seated", "32A", "yes", "red", 2, ["PA_MAIN", "RISERS"], False),
    ("A05", "Hollow Oak Community Choir", "main_stage", "14:20", "15:00", 110, "seated", "32A", "yes", "red", 2, ["PA_MAIN", "RISERS"], False),
    ("A06", "Tribute band: The Northern Lines", "main_stage", "15:20", "16:20", 180, "standing", "32A", "no", "red", 4, ["PA_MAIN"], False),
    ("A07", "Silent disco (headphones)", "main_stage", "16:40", "17:40", 60, "standing", "13A", "no", "red", 2, [], False),
    ("A08", "Headline: Brass Against the Grain", "main_stage", "18:00", "19:00", 200, "standing", "32A", "no", "red", 4, ["PA_MAIN"], False),
    ("A09", "Storytelling tent", "family_lawn", "11:00", "12:00", 30, "seated", "none", "no", "family", 1, [], False),
    ("A10", "Paper lantern workshop", "family_lawn", "11:30", "13:00", 24, "seated", "none", "no", "family", 2, [], False),
    ("A11", "Baby sensory session", "family_lawn", "12:15", "13:00", 16, "floor", "13A", "yes", "family", 1, ["BUBBLE_KIT"], False),
    ("A12", "Puppet show: The Fox Who Lost His Hat", "family_lawn", "13:15", "14:00", 40, "seated", "13A", "yes", "family", 1, ["PA_FAMILY"], False),
    ("A13", "Face painting", "family_lawn", "14:00", "16:30", 12, "seated", "none", "no", "family", 1, [], False),
    ("A14", "Junior karaoke", "family_lawn", "15:00", "16:00", 35, "standing", "13A", "no", "family", 2, ["PA_FAMILY"], False),
    ("A15", "Ukulele club open session", "bandstand", "11:30", "12:30", 30, "seated", "13A", "no", "blue", 1, ["PA_SMALL"], False),
    ("A16", "Dementia-friendly singalong", "bandstand", "12:45", "13:30", 25, "seated", "13A", "yes", "blue", 2, ["PA_SMALL"], False),
    ("A17", "Jazz trio", "bandstand", "14:00", "15:00", 40, "standing", "13A", "no", "blue", 1, ["PA_SMALL"], False),
    ("A18", "Folk dance display", "bandstand", "15:15", "16:00", 45, "standing", "13A", "no", "blue", 2, ["PA_SMALL"], False),
    ("A19", "Open mic", "bandstand", "16:30", "18:00", 35, "standing", "13A", "no", "blue", 1, ["PA_SMALL"], False),
    ("A20", "Gardening club plant swap", "walled_garden", "11:00", "13:00", 20, "standing", "none", "no", "blue", 1, [], False),
    ("A21", "Tai chi taster", "walled_garden", "12:30", "13:15", 20, "floor", "none", "no", "blue", 1, [], False),
    ("A22", "Seated yoga", "walled_garden", "13:30", "14:15", 18, "floor", "none", "yes", "blue", 1, [], False),
    ("A23", "Poetry readings", "walled_garden", "15:00", "16:00", 25, "seated", "none", "no", "blue", 1, [], False),
    ("A24", "Craft market (14 stalls)", "market_row", "11:00", "17:00", 150, "standing", "13A", "yes", "green", 2, [], False),
    ("A25", "Repair cafe", "market_row", "11:00", "15:00", 20, "seated", "13A", "yes", "green", 1, [], False),
    ("A26", "Food court (6 traders)", "market_row", "11:00", "19:00", 0, "standing", "32A", "no", "green", 1, [], True),
    ("A27", "Library pop-up and book swap", "market_row", "11:00", "16:00", 15, "standing", "none", "yes", "green", 1, [], False),
    ("A28", "Bike doctor", "market_row", "12:00", "16:00", 10, "standing", "none", "no", "green", 1, [], True),
    ("A29", "Dog show", "sports_pitch", "12:00", "14:00", 0, "standing", "none", "no", "green", 2, ["PA_SMALL_2"], True),
    ("A30", "Inflatable assault course", "sports_pitch", "11:00", "17:00", 0, "standing", "13A", "no", "green", 2, [], True),
    ("A31", "Wheelchair basketball taster", "sports_pitch", "14:30", "15:30", 30, "standing", "none", "yes", "green", 2, [], False),
    ("A32", "Tug of war", "sports_pitch", "16:00", "17:00", 0, "standing", "none", "no", "green", 2, ["PA_SMALL_2"], True),
    ("A33", "Local history exhibition", "centre_foyer", "11:00", "19:00", 40, "standing", "13A", "yes", "centre", 1, [], False),
    ("A34", "Seniors' tea dance", "centre_hall", "14:00", "16:00", 90, "seated", "13A", "yes", "centre", 2, [], False),
    ("A35", "Bollywood dance workshop", "family_lawn", "16:30", "17:30", 30, "floor", "13A", "no", "family", 1, ["PA_FAMILY"], False),
    ("A36", "Comedy for kids", "family_lawn", "11:30", "12:15", 30, "seated", "13A", "yes", "family", 1, ["PA_FAMILY"], False),
    ("A37", "Mindfulness walk (meets at the gate)", "walled_garden", "16:30", "17:15", 12, "standing", "none", "no", "blue", 1, [], True),
    ("A38", "Samba band parade", "main_stage", "17:45", "17:55", 0, "standing", "none", "no", "red", 4, [], True),
    ("A39", "First aid demo", "bandstand", "13:30", "14:00", 20, "seated", "none", "yes", "blue", 1, [], False),
    ("A40", "Bandstand: brass quintet", "bandstand", "18:15", "19:00", 40, "standing", "13A", "no", "blue", 1, ["PA_SMALL"], False),
]
# the s1 plan file has two planted double bookings (bandstand A39/A16 overlap 13:30-13:30 is back to back, so
# NOT a clash; walled garden A20/A21 overlap 12:30-13:00 IS one; family lawn A13/A14 15:00-16:00 IS one) and one
# typo'd zone (A28 "market_rwo")
TYPO_ZONE = {"A28": "market_rwo"}

# ----------------------------------------------------------------------------------------------- rooms (s2)
# code, name, floor, seated, standing, power, access, bookings
ROOMS = [
    ("G01", "Main Hall", "Ground", 120, 200, "32A three-phase", "Step-free", []),
    ("G02", "Foyer", "Ground", 0, 60, "13A", "Step-free", []),
    ("G03", "Studio 1", "Ground", 30, 45, "13A", "Step-free", [("10:00", "12:30", "Pilates (regular hire)")]),
    ("G05", "Meeting Room 1", "Ground", 16, 20, "13A", "Step-free", []),
    ("F01", "Studio 2", "First", 32, 40, "13A", "Lift", []),
    ("F02", "Meeting Room 2", "First", 20, 24, "13A", "Lift", [("15:00", "17:00", "Residents' association AGM")]),
    ("F03", "Training Room (mezzanine)", "First", 36, 42, "13A", "Stairs only", []),
    ("LG1", "Youth Room", "Lower ground", 40, 60, "13A", "Stairs only", []),
    ("SH", "Sports Hall", "Ground", 150, 250, "32A three-phase", "Step-free", [("09:00", "13:00", "Five-a-side league")]),
]
FLOOR_EXTRA = {"Ground": 0, "First": 10, "Lower ground": 5}   # minutes from the loading bay to the room

# ----------------------------------------------------------------------------------------------- kit (s4)
# item, description, pieces, heaviest piece kg, crew, home zone, setup minutes
KIT = [
    ("PA_MAIN", "Main stage PA (2 tops, 2 subs, desk)", 6, 38, 4, "main_stage", 25),
    ("RISERS", "Choir risers (3 tiers)", 4, 22, 2, "main_stage", 15),
    ("PA_SMALL", "Small PA (2 powered speakers, mixer)", 4, 14, 1, "bandstand", 10),
    ("PA_SMALL_2", "Second small PA (hired)", 4, 14, 1, "sports_pitch", 10),
    ("PA_FAMILY", "Family Lawn PA (2 powered speakers, radio mics)", 3, 16, 1, "family_lawn", 10),
    ("BUBBLE_KIT", "Baby sensory bubble tubes and mats", 5, 9, 1, "family_lawn", 15),
]
HEAVY_KG = 25          # any piece over this cannot go down/up stairs-only access
CHANGEOVER = 15        # centre rule from s4: 15 minutes between users of a room

# ----------------------------------------------------------------------------------------------- routes (s8)
# node graph of the site; edges: a, b, metres, step_free, note
NODES = ["DROP_BLUE", "GATE_N", "PATH_N", "MAIN_ENT", "RAMP_MAIN", "FOYER", "LIFT_G", "LIFT_F", "CORR_G",
         "EAST_DOOR", "YARD", "CORR_F", "MEZZ_STAIR", "LG_STAIR", "SH_DOOR"]
EDGES = [
    ("DROP_BLUE", "GATE_N", 40, True, "blue badge drop-off to north gate"),
    ("GATE_N", "PATH_N", 120, True, "tarmac path"),
    ("PATH_N", "MAIN_ENT", 15, False, "three steps up to the main doors"),
    ("PATH_N", "RAMP_MAIN", 10, True, "ramp to the main doors (SHUT 2027: works)"),
    ("RAMP_MAIN", "MAIN_ENT", 12, True, "top of ramp"),
    ("MAIN_ENT", "FOYER", 5, True, ""),
    ("FOYER", "LIFT_G", 8, True, "lift is in the foyer"),
    ("LIFT_G", "LIFT_F", 0, True, "passenger lift"),
    ("FOYER", "CORR_G", 6, False, "two steps down into the ground corridor (fire doors)"),
    ("PATH_N", "YARD", 60, True, "service road round the back"),
    ("YARD", "EAST_DOOR", 8, True, "level threshold"),
    ("EAST_DOOR", "CORR_G", 5, True, ""),
    ("CORR_G", "SH_DOOR", 10, True, ""),
    ("CORR_F", "LIFT_F", 6, True, ""),
    ("CORR_F", "MEZZ_STAIR", 4, False, "mezzanine stairs"),
    ("CORR_G", "LG_STAIR", 7, False, "stairs down to youth room"),
    ("YARD", "LG_STAIR", 30, False, "external steps to youth room"),
]
ROOM_NODE = {"G01": "CORR_G", "G02": "FOYER", "G03": "CORR_G", "G05": "CORR_G", "F01": "CORR_F", "F02": "CORR_F",
             "F03": "MEZZ_STAIR", "LG1": "LG_STAIR", "SH": "SH_DOOR"}
ROOM_EXTRA_M = {"G01": 12, "G02": 0, "G03": 20, "G05": 26, "F01": 10, "F02": 18, "F03": 6, "LG1": 9, "SH": 3}
SHUT_2027 = {("PATH_N", "RAMP_MAIN")}

# ----------------------------------------------------------------------------------------------- v2 plan (s9)
V2_CHANGES = {
    "remove": ["A13"],                         # face painter pulled out
    "time": {"A06": ("15:30", "16:30")},       # tribute band asked for a later slot
    "add": [
        ("B01", "Sponsor stage: local talent heats", "sponsor_stage", "12:30", "13:30", 60, "standing", "32A", "no", "red", 2, ["PA_SPONSOR"], False),
        ("B02", "Sponsor stage: DJ set", "sponsor_stage", "16:00", "17:00", 80, "standing", "32A", "no", "red", 2, ["PA_SPONSOR"], False),
    ],
}
V2_KIT = ("PA_SPONSOR", "Sponsor stage PA (supplied by sponsor)", 6, 34, 3, "sponsor_stage", 20)

LOCKS = {"A04": "SH"}   # the Mayor's welcome confirmed in the Sports Hall (s7)
PROFILES = {
    "light": {"closes": ["main_stage", "family_lawn"], "cancel_outdoor_only": False},
    "full": {"closes": ["main_stage", "family_lawn", "bandstand", "walled_garden", "market_row", "sports_pitch",
                        "sponsor_stage"], "cancel_outdoor_only": True},
}


# =============================================================================================== model helpers
def acts_v1():
    out = []
    for r in A:
        out.append(dict(id=r[0], title=r[1], zone=r[2], start=hm(r[3]), end=hm(r[4]), audience=r[5], layout=r[6],
                        power=r[7], step_free=(r[8] == "yes"), team=r[9], needed=r[10], kit=list(r[11]),
                        outdoor_only=r[12]))
    return out


def acts_v2():
    out = [a for a in acts_v1() if a["id"] not in V2_CHANGES["remove"]]
    for a in out:
        if a["id"] in V2_CHANGES["time"]:
            s, e = V2_CHANGES["time"][a["id"]]
            a["start"], a["end"] = hm(s), hm(e)
    for r in V2_CHANGES["add"]:
        out.append(dict(id=r[0], title=r[1], zone=r[2], start=hm(r[3]), end=hm(r[4]), audience=r[5], layout=r[6],
                        power=r[7], step_free=(r[8] == "yes"), team=r[9], needed=r[10], kit=list(r[11]),
                        outdoor_only=r[12]))
    return out


def rooms():
    out = {}
    for code, name, floor, seated, standing, power, access, books in ROOMS:
        out[code] = dict(code=code, name=name, floor=floor, seated=seated, standing=standing,
                         power="32A" if power.startswith("32A") else "13A", access=access,
                         books=[(hm(a), hm(b), n) for a, b, n in books])
    return out


def cap(room, layout):
    return room["standing"] if layout == "standing" else room["seated"]


POWER_RANK = {"none": 0, "13A": 1, "32A": 2}


def step_free_rooms_by_column(R):
    return {c for c, r in R.items() if r["access"] in ("Step-free", "Lift")}


def step_free_rooms_by_routes(R, shut=SHUT_2027):
    adj = {n: [] for n in NODES}
    for a, b, m, sf, _ in EDGES:
        if not sf or (a, b) in shut:
            continue
        adj[a].append((b, m)); adj[b].append((a, m))
    import heapq
    dist = {"DROP_BLUE": 0}
    pq = [(0, "DROP_BLUE")]
    while pq:
        d, n = heapq.heappop(pq)
        if d > dist.get(n, 1e9):
            continue
        for b, m in adj[n]:
            if d + m < dist.get(b, 1e9):
                dist[b] = d + m; heapq.heappush(pq, (d + m, b))
    out = {}
    for c in R:
        node = ROOM_NODE[c]
        if node in dist and node not in ("MEZZ_STAIR", "LG_STAIR"):
            out[c] = dist[node] + ROOM_EXTRA_M[c]
    return out


def all_route_metres(R, shut):
    """Shortest step-free metres to every room (None = no step-free route)."""
    sf = step_free_rooms_by_routes(R, shut)
    return {c: sf.get(c) for c in sorted(R)}


def candidates(a, R, sf_rooms, others_fixed, kit_rules):
    """Rooms an affected activity may use, ignoring other moved activities."""
    out = []
    for c, r in R.items():
        if cap(r, a["layout"]) < max(a["audience"], 1):
            continue
        if POWER_RANK[a["power"]] > POWER_RANK[r["power"]]:
            continue
        if a["step_free"] and c not in sf_rooms:
            continue
        gap = CHANGEOVER if kit_rules else 0
        lead_a = max(gap, setup_min(a) if kit_rules else 0)
        busy = False
        for s, e, _ in r["books"]:
            if not (e <= a["start"] - lead_a or s >= a["end"] + gap):
                busy = True
        for o in others_fixed:
            lead_o = max(gap, setup_min(o) if kit_rules else 0)
            if o["room"] == c and not (o["end"] + lead_a <= a["start"] or a["end"] + lead_o <= o["start"]):
                busy = True
        if busy:
            continue
        if kit_rules and r["access"] == "Stairs only" and any(heavy(k) for k in a["kit"]):
            continue
        out.append(c)
    out.sort(key=lambda c: (cap(R[c], a["layout"]), c))
    return out


KIT_BY_ID = {k[0]: k for k in KIT + [V2_KIT]}


def heavy(item):
    return KIT_BY_ID[item][3] > HEAVY_KG


def setup_min(a):
    return max([KIT_BY_ID[k][6] for k in a["kit"]] or [0])


def loc_minutes(loc, R, zone_carry):
    """minutes from the loading bay to a location (zone or room)."""
    if loc in R:
        return FLOOR_EXTRA[R[loc]["floor"]]
    return zone_carry[loc]


def move_time(l1, l2, R, zone_carry):
    if l1 == l2:
        return 0
    return loc_minutes(l1, R, zone_carry) + loc_minutes(l2, R, zone_carry)


# =============================================================================================== reference solver
def solve(acts, R, profile, kit_rules=False, access="column", locks=None, baseline=None, shut=SHUT_2027):
    zones = {z[0]: z for z in ZONES}
    zone_carry = {z[0]: z[3] for z in ZONES}
    zone_carry["sponsor_stage"] = 9
    P = PROFILES[profile]
    closes = set(P["closes"])
    sf_rooms = step_free_rooms_by_column(R) if access == "column" else set(step_free_rooms_by_routes(R, shut))
    fixed, moved, cancelled = [], [], []
    for a in acts:
        if a["zone"] in INDOOR_ROOM:
            fixed.append(dict(a, room=INDOOR_ROOM[a["zone"]], loc=INDOOR_ROOM[a["zone"]]))
        elif a["zone"] in closes:
            if P["cancel_outdoor_only"] and a["outdoor_only"]:
                cancelled.append(a)
            elif a["outdoor_only"]:
                cancelled.append(a)   # outdoor-only activities in a closed zone cannot move either
            else:
                moved.append(a)
        else:
            fixed.append(dict(a, room=None, loc=a["zone"]))
    moved.sort(key=lambda a: (a["start"], a["id"]))
    locks = locks or {}
    cands = {}
    for a in moved:
        cs = candidates(a, R, sf_rooms, [f for f in fixed if f["room"]], kit_rules)
        if a["id"] in locks:
            if locks[a["id"]] not in cs:
                raise ValueError(f"lock {a['id']} -> {locks[a['id']]} infeasible")
            cs = [locks[a["id"]]]
        cands[a["id"]] = cs
    n = len(moved)
    gap = CHANGEOVER if kit_rules else 0

    def lead(x):   # minutes the room must be empty before x starts
        return max(gap, setup_min(x) if kit_rules else 0)

    def pair_ok(x, y):   # x and y in the same room; kit already standing there needs no new setup
        if x["start"] > y["start"] or (x["start"] == y["start"] and x["id"] > y["id"]):
            x, y = y, x
        new_kit = [KIT_BY_ID[k][6] for k in y["kit"] if k not in x["kit"]] if kit_rules else []
        return y["start"] >= x["end"] + max([gap] + new_kit)

    uses = {}
    for f in fixed:
        for k in f["kit"]:
            uses.setdefault(k, []).append((f["start"], f["end"], f["loc"]))

    def kit_pair(k, u, v):   # u before v (by start)
        if u[2] == v[2]:
            return v[0] >= u[1]
        return u[1] + move_time(u[2], v[2], R, zone_carry) + KIT_BY_ID[k][6] <= v[0]

    def kit_add(a, c):
        if not kit_rules:
            return True
        u = (a["start"], a["end"], c)
        for k in a["kit"]:
            seq = sorted(uses.get(k, []) + [u])
            i = seq.index(u)
            prev = seq[i - 1] if i > 0 else (hm("10:00"), hm("10:00"), KIT_BY_ID[k][5])
            if not kit_pair(k, prev, u):
                return False
            if i + 1 < len(seq) and not kit_pair(k, u, seq[i + 1]):
                return False
        return True

    def push(a, c):
        if kit_rules:
            for k in a["kit"]:
                uses.setdefault(k, []).append((a["start"], a["end"], c))

    def pop(a, c):
        if kit_rules:
            for k in a["kit"]:
                uses[k].remove((a["start"], a["end"], c))

    poss = [1 if cands[a["id"]] else 0 for a in moved]
    rest = [sum(poss[i:]) for i in range(n + 1)]

    def options(i, chosen):
        a = moved[i]
        for c in cands[a["id"]]:
            if all(cb != c or pair_ok(a, b) for b, cb in chosen) and kit_add(a, c):
                yield c
        if a["id"] not in locks:
            yield None

    def change(a, c):
        return 1 if baseline is not None and a["id"] in baseline and baseline[a["id"]] != c else 0

    st = {"maxp": -1, "minc": 10 ** 9, "sol": None}

    def dfs_a(i, chosen):
        if len(chosen) + rest[i] <= st["maxp"]:
            return
        if i == n:
            st["maxp"] = len(chosen); return
        for c in options(i, chosen):
            if c is None:
                dfs_a(i + 1, chosen)
            else:
                chosen.append((moved[i], c)); push(moved[i], c)
                dfs_a(i + 1, chosen)
                pop(moved[i], c); chosen.pop()

    def dfs_b(i, chosen, ch):
        if len(chosen) + rest[i] < st["maxp"] or ch >= st["minc"]:
            return
        if i == n:
            st["minc"] = ch; return
        for c in options(i, chosen):
            if c is None:
                dfs_b(i + 1, chosen, ch + change(moved[i], None))
            else:
                chosen.append((moved[i], c)); push(moved[i], c)
                dfs_b(i + 1, chosen, ch + change(moved[i], c))
                pop(moved[i], c); chosen.pop()

    def dfs_c(i, chosen, ch):
        if len(chosen) + rest[i] < st["maxp"] or ch > st["minc"]:
            return False
        if i == n:
            st["sol"] = list(chosen); return True
        for c in options(i, chosen):
            if c is None:
                if dfs_c(i + 1, chosen, ch + change(moved[i], None)):
                    return True
            else:
                chosen.append((moved[i], c)); push(moved[i], c)
                ok = dfs_c(i + 1, chosen, ch + change(moved[i], c))
                pop(moved[i], c); chosen.pop()
                if ok:
                    return True
        return False

    dfs_a(0, [])
    if baseline is not None:
        dfs_b(0, [], 0)
    else:
        st["minc"] = 0 if baseline is None else st["minc"]
    if baseline is None:
        st["minc"] = 10 ** 9   # no change objective
    dfs_c(0, [], 0)
    best = {"sol": st["sol"], "key": (-st["maxp"], st["minc"] if baseline is not None else 0)}
    m = dict((b["id"], c) for b, c in best["sol"])
    # uniqueness: count solutions with the same (placed, changes) and the same lexicographic vector = identical
    plan = []
    for a in acts:
        if a["id"] in m:
            loc = m[a["id"]]
        elif any(a is x for x in moved):
            loc = "UNPLACED"
        elif any(a is x for x in cancelled):
            loc = "CANCELLED"
        else:
            loc = INDOOR_ROOM.get(a["zone"]) or a["zone"]
        plan.append((a["id"], loc, fmt(a["start"]), fmt(a["end"])))
    unplaced = [a["id"] for a in moved if a["id"] not in m]
    return dict(plan=plan, moved=[a["id"] for a in moved if a["id"] in m], unplaced=unplaced,
                cancelled=[a["id"] for a in cancelled], key=best["key"], cands=cands,
                greedy=greedy(moved, cands, R, gap, kit_rules))


def greedy(moved, cands, R, gap, kit_rules):
    """The naive rule (each activity in start order takes the smallest free room) -- to prove it is worse."""
    chosen = []
    for a in moved:
        for c in cands[a["id"]]:
            if all(not (cb == c and b["start"] < a["end"] + gap and a["start"] < b["end"] + gap) for b, cb in chosen):
                chosen.append((a, c)); break
    return len(chosen)


# =============================================================================================== coverage (s5)
TEAMS_ROTA = {"red": "Stewards - Red", "blue": "Stewards - Blue", "green": "Stewards - Green",
              "family": "Family zone", "centre": "Centre team"}
FIRST = ["Aisha", "Ben", "Chloe", "Daniel", "Ellie", "Faisal", "Grace", "Harry", "Imran", "Jade", "Kwame", "Laura",
         "Mohammed", "Nadia", "Oliver", "Priya", "Quentin", "Rosa", "Sam", "Tomasz", "Uma", "Victor", "Wiktoria",
         "Xavier", "Yusuf", "Zainab", "Ade", "Bronwen", "Ciaran", "Dorota", "Efua", "Gareth", "Hana", "Ioana",
         "Jamal", "Kezia", "Leon", "Maryam", "Niamh", "Owen"]
LAST = ["Ahmed", "Baker", "Chen", "Dlamini", "Evans", "Fernandes", "Gallagher", "Hussain", "Iqbal", "Jones",
        "Kowalski", "Lewis", "Mensah", "Nowak", "O'Brien", "Patel", "Quinn", "Rahman", "Singh", "Taylor", "Usman",
        "Vasquez", "Williams", "Yilmaz", "Zielińska"]
SHIFTS = {  # team -> list of (start, end, count)
    "red": [("10:30", "14:30", 3), ("14:00", "19:15", 4)],
    "blue": [("10:30", "14:00", 4), ("13:30", "19:15", 2)],
    "green": [("10:30", "15:00", 10), ("14:30", "19:15", 9)],
    "family": [("10:30", "14:30", 4), ("14:00", "18:00", 3)],
    "centre": [("10:30", "15:00", 2), ("14:00", "19:15", 3)],
}


def rota_rows():
    rng = random.Random(SEED)
    names = [f"{f} {l}" for f in FIRST for l in LAST]
    rng.shuffle(names)
    rows, i = [], 0
    for team, shifts in SHIFTS.items():
        for s, e, cnt in shifts:
            for _ in range(cnt):
                rows.append([names[i], TEAMS_ROTA[team], "10/07/2027", s, e, "Steward" if team != "family" else "Family zone helper", ""])
                i += 1
    # planted: a duplicate row (rota edit exported twice) for one blue volunteer, with the same shift
    dup = next(r for r in rows if r[1] == TEAMS_ROTA["blue"] and r[3] == "13:30")
    rows.append(list(dup[:6]) + ["re-confirmed 02/07"])
    # planted: one red volunteer typed 2pm / 7.15pm (hand edit), one "Stewards - red " with a trailing space and case
    for r in rows:
        if r[1] == TEAMS_ROTA["red"] and r[3] == "14:00":
            r[3], r[4] = "2pm", "7.15pm"; break
    for r in rows:
        if r[1] == TEAMS_ROTA["red"] and r[3] == "10:30" and r[6] == "":
            r[1] = "Stewards - red "; break
    # planted: a cancelled volunteer (Notes says "CANCELLED - covid") must not count
    for r in rows:
        if r[1] == TEAMS_ROTA["green"] and r[3] == "10:30":
            r[6] = "CANCELLED - covid"; break
    rng.shuffle(rows)
    return rows


def parse_t(s):
    s = s.strip().lower()
    if s.endswith("pm") or s.endswith("am"):
        pm = s.endswith("pm"); s = s[:-2]
        h, m = (s.split(".") + ["0"])[:2] if "." in s else (s.split(":") + ["0"])[:2]
        h = int(h) % 12 + (12 if pm else 0)
        return h * 60 + int(m)
    return hm(s)


def on_shift(rows):
    seen, out = set(), []
    for name, team, _, s, e, _, note in rows:
        if "CANCELLED" in note.upper():
            continue
        t = [k for k, v in TEAMS_ROTA.items() if v.lower() == team.strip().lower()][0]
        key = (name, t, parse_t(s), parse_t(e))
        if key in seen:
            continue
        seen.add(key)
        out.append((t, parse_t(s), parse_t(e)))
    return out


def coverage(acts, plan, rows):
    """Per team, minute ranges where stewards needed > stewards on shift. Each occupied centre room also needs one
    'centre' person on top of the activity's own team (fire marshal rule)."""
    loc = {p[0]: p[1] for p in plan}
    staff = on_shift(rows)
    demand = {}
    for a in acts:
        l = loc[a["id"]]
        if l in ("UNPLACED", "CANCELLED"):
            continue
        demand.setdefault(a["team"], []).append((a["start"], a["end"], a["needed"], a["id"]))
        if l in ROOM_CODES and a["team"] != "centre":
            demand.setdefault("centre", []).append((a["start"], a["end"], 1, a["id"]))
    short = []
    for team in sorted(demand):
        cur = None
        for t in range(hm("11:00"), hm("19:00")):
            need = sum(n for s, e, n, _ in demand[team] if s <= t < e)
            have = sum(1 for tm, s, e in staff if tm == team and s <= t < e)
            gapn = need - have
            if gapn > 0:
                if cur and cur[3] == gapn and cur[2] == t:
                    cur[2] = t + 1
                else:
                    if cur:
                        short.append(cur)
                    cur = [team, t, t + 1, gapn]
            else:
                if cur:
                    short.append(cur); cur = None
        if cur:
            short.append(cur)
    return [dict(team=s[0], start=fmt(s[1]), end=fmt(s[2]), short=s[3]) for s in short]


ROOM_CODES = {r[0] for r in ROOMS}


# =============================================================================================== writers
def yaml_plan(acts, title, version_note, typo=True, sponsor=False):
    L = [f"# {title}", "# Dev's master plan: one entry per activity. Times are 24h on the day.", version_note,
         "event:", "  name: Ashgrove Summer Fair 2027", "  date: 2027-07-10", "  site: Ashgrove Fields and Ashgrove Community Centre",
         "  opens: 11:00", "  closes: 19:00", "", "zones:"]
    for z, name, kind, _, conc in ZONES:
        L.append(f"  {z}:")
        L.append(f"    name: {name}")
        L.append(f"    kind: {kind}")
        L.append(f"    at_once: {conc}")
        if z in INDOOR_ROOM:
            L.append(f"    room: {INDOOR_ROOM[z]}")
    if sponsor:
        L += ["  sponsor_stage:", "    name: Sponsor stage (Family Lawn north end)", "    kind: outdoor", "    at_once: 1"]
    L += ["", "teams:   # plan id -> team name on the rota spreadsheet"]
    for t, name in TEAMS_ROTA.items():
        L.append(f"  {t}: {name}")
    L += ["", "activities:"]
    for a in acts:
        zone = TYPO_ZONE.get(a["id"], a["zone"]) if typo else a["zone"]
        L.append(f"  - id: {a['id']}")
        title_q = a["title"].replace('"', '\\"')
        L.append(f"    title: \"{title_q}\"" if (":" in a["title"] or "'" in a["title"]) else f"    title: {a['title']}")
        L.append(f"    zone: {zone}")
        L.append(f"    start: {fmt(a['start'])}")
        L.append(f"    end: {fmt(a['end'])}")
        L.append(f"    audience: {a['audience']}")
        L.append(f"    layout: {a['layout']}")
        L.append(f"    power: {a['power']}")
        L.append(f"    step_free: {'yes' if a['step_free'] else 'no'}")
        L.append(f"    stewards: {{team: {a['team']}, needed: {a['needed']}}}")
        if a["kit"]:
            L.append(f"    kit: [{', '.join(a['kit'])}]")
        if a["outdoor_only"]:
            L.append("    outdoor_only: true")
    return "\n".join(L) + "\n"


def write(p, text, crlf=False, bom=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    data = text.replace("\n", "\r\n") if crlf else text
    p.write_bytes((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))


def csv_text(rows, header):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def plan_csv(plan):
    return csv_text([list(p) for p in plan], ["activity", "location", "start", "end"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "fest", Path(o.truth), Path(o.check_inputs)
    acts, R = acts_v1(), rooms()

    # ---- s1
    write(S / "festival-2027.yaml", yaml_plan(acts, "Ashgrove Summer Fair 2027 - site plan v7",
                                              "# v7 2027-06-18: market moved to the path, bike doctor added"))
    bad = yaml_plan(acts[:12], "Ashgrove Summer Fair 2027 - draft from the bandstand subgroup", "# draft", typo=False)
    bad = bad.replace("    start: 13:15\n    end: 14:00", "    start: 13:15\n    end: 12:15", 1)
    write(C / "festival-endbeforestart.yaml", bad)
    lines = (S / "festival-2027.yaml").read_text().splitlines()
    typo_line = next(i + 1 for i, l in enumerate(lines) if "market_rwo" in l)
    bad_line = next(i + 1 for i, l in enumerate(bad.splitlines()) if l.strip() == "end: 12:15")
    by_zone = {}
    for a in acts:
        by_zone.setdefault(TYPO_ZONE.get(a["id"], a["zone"]), []).append(a)
    clashes = []   # windows where a zone has more activities than it allows at once
    for z, xs in sorted(by_zone.items()):
        lim = CONC.get(z, 1)
        cur = None
        for t in range(hm("10:00"), hm("19:30")):
            on = sorted(a["id"] for a in xs if a["start"] <= t < a["end"])
            if len(on) > lim:
                if cur and cur[3] == on and cur[2] == t:
                    cur[2] = t + 1
                else:
                    if cur: clashes.append(cur)
                    cur = [z, t, t + 1, on]
            elif cur:
                clashes.append(cur); cur = None
        if cur: clashes.append(cur)
    clashes = [dict(zone=c[0], start=fmt(c[1]), end=fmt(c[2]), activities=c[3]) for c in clashes]
    back_to_back = []
    for z, xs in by_zone.items():
        for a in xs:
            for b in xs:
                if a["end"] == b["start"] and CONC.get(z, 1) == 1:
                    back_to_back.append([z, a["id"], b["id"]])
    s1 = dict(activity_count=len(acts), titles=[a["title"] for a in acts], clashes=clashes,
              back_to_back=back_to_back, typo_zone="market_rwo", typo_line=typo_line, endbeforestart_line=bad_line,
              step_free_no_count=sum(1 for a in acts if not a["step_free"]),
              bandstand_order=[a["id"] for a in sorted(by_zone["bandstand"], key=lambda a: a["start"])])

    # ---- s2 rooms
    rows = []
    for code, name, floor, seated, standing, power, access, books in ROOMS:
        rows.append([code, name, floor, str(seated) if seated else "n/a", str(standing), power, access,
                     "; ".join(f"{a}-{b} {n}" for a, b, n in books)])
    write(S / "centre-rooms.csv", csv_text(rows, ["Room code", "Room", "Floor", "Capacity (seated)",
                                                  "Capacity (standing)", "Power", "Access", "Existing bookings 10/07/2027"]),
          crlf=True, bom=True)
    fixed_rooms = [dict(a, room=INDOOR_ROOM[a["zone"]]) for a in acts if a["zone"] in INDOOR_ROOM]
    sfc = step_free_rooms_by_column(R)
    fits = {a["id"]: candidates(a, R, sfc, fixed_rooms, False) for a in acts if a["zone"] not in INDOOR_ROOM}
    nowhere = sorted(k for k, v in fits.items() if not v and not next(a for a in acts if a["id"] == k)["outdoor_only"])
    s2 = dict(fits=fits, nowhere=nowhere)

    # ---- s3 light rain, same times, no kit rules
    s3 = solve(acts, R, "light")
    # ---- s4 kit
    kit_rows = [[k, d, str(p), str(w), str(c), h, str(s)] for k, d, p, w, c, h, s in KIT]
    write(S / "kit-list.csv", csv_text(kit_rows, ["item", "description", "pieces", "heaviest_piece_kg", "crew",
                                                   "home_zone", "setup_min"]))
    carry_rows = [[z, n, str(c)] for z, n, k, c, _ in ZONES if k != "indoor"]
    carry_rows.append(["sponsor_stage", "Sponsor stage (v8 plan)", "9"])
    carry_rows += [[f"floor:{f}", "inside the centre, from the loading bay", str(m)] for f, m in FLOOR_EXTRA.items()]
    write(S / "carry-times.csv", csv_text(carry_rows, ["from", "where", "minutes_to_loading_bay"]))
    s4 = solve(acts, R, "light", kit_rules=True)
    # ---- s5 rota
    rota = rota_rows()
    write(S / "rota-export.csv", csv_text(rota, ["Name", "Team", "Date", "Start", "End", "Role", "Notes"]), crlf=True)
    s5_light = coverage(acts, s4["plan"], rota)
    s5_dry = coverage(acts, [(a["id"], INDOOR_ROOM.get(a["zone"], a["zone"]), "", "") for a in acts], rota)
    # ---- s6 profiles
    s6_light = s4
    s6_full = solve(acts, R, "full", kit_rules=True)
    # ---- s7 lock: the Mayor's welcome confirmed in the Sports Hall under full closure
    s7_full = solve(acts, R, "full", kit_rules=True, locks=LOCKS)
    lock_bad = {"activity": "A06", "room": "F01"}   # 180 standing into a 40-standing studio
    # ---- s8 routes
    sf_routes = all_route_metres(R, SHUT_2027)
    sf_routes_open = all_route_metres(R, set())
    s8_light = solve(acts, R, "light", kit_rules=True, access="routes")
    s8_full = solve(acts, R, "full", kit_rules=True, access="routes", locks=LOCKS)
    # ---- s9 sponsor
    acts2 = acts_v2()
    confirmed = {p[0]: p[1] for p in s8_full["plan"] if p[1] in ROOM_CODES}
    # Dev's hand edits on the confirmed plan (so the fixture is not a solver output)
    hand = {}
    for aid, alt in (("A23", "F03"), ("A10", "LG1")):
        if aid in confirmed and alt != confirmed[aid]:
            hand[aid] = alt
    confirmed.update(hand)
    conf_rows = [[aid, room, R[room]["name"]] for aid, room in sorted(confirmed.items())]
    write(S / "confirmed-rain-plan-2027-07-02.csv", csv_text(conf_rows, ["activity", "room", "room name"]))
    write(S / "festival-2027-v2.yaml", yaml_plan(acts2, "Ashgrove Summer Fair 2027 - site plan v8 (sponsor stage)",
                                                 "# v8 2027-07-05: sponsor stage added on the Family Lawn, face painting cancelled, tribute band 15:30",
                                                 typo=False, sponsor=True))
    s9_full = solve(acts2, R, "full", kit_rules=True, access="routes", locks=LOCKS, baseline=confirmed)
    s9_fresh = solve(acts2, R, "full", kit_rules=True, access="routes", locks=LOCKS)
    s9_changed = sorted(a for a, room in confirmed.items()
                        if a in dict((p[0], p[1]) for p in s9_full["plan"]) and dict((p[0], p[1]) for p in s9_full["plan"])[a] != room)
    # site notes / routes / profiles notes
    write(S / "site-routes.csv", csv_text([[a, b, str(m), "yes" if sf else "no", n] for a, b, m, sf, n in EDGES],
                                          ["from", "to", "metres", "step_free", "note"]))
    write(S / "site-room-nodes.csv", csv_text([[c, ROOM_NODE[c], str(ROOM_EXTRA_M[c])] for c in sorted(ROOM_NODE)],
                                              ["room", "nearest_node", "metres_from_node"]))
    write(S / "site-notes-2027.txt", SITE_NOTES)
    write(S / "rain-profiles.md", PROFILE_NOTES)
    write(S / "forecast-2027-07-09.txt", FORECAST)

    T.mkdir(parents=True, exist_ok=True)
    def tw(name, obj):
        (T / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")
    tw("s1_plan.json", s1)
    tw("s2_fits.json", s2)
    def sol(s):
        return dict(moved=s["moved"], moved_count=len(s["moved"]), unplaced=s["unplaced"],
                    unplaced_count=len(s["unplaced"]), cancelled=s["cancelled"], greedy_placed=s["greedy"])
    tw("s3_light.json", sol(s3)); (T / "s3_light_plan.csv").write_text(plan_csv(s3["plan"]))
    tw("s4_light_kit.json", sol(s4)); (T / "s4_light_kit_plan.csv").write_text(plan_csv(s4["plan"]))
    tw("s5_coverage.json", dict(light=s5_light, dry=s5_dry,
                                light_teams_short=sorted({x["team"] for x in s5_light})))
    tw("s6_full.json", sol(s6_full)); (T / "s6_full_plan.csv").write_text(plan_csv(s6_full["plan"]))
    tw("s6_compare.json", dict(light=sol(s6_light), full=sol(s6_full)))
    (T / "s6_compare.csv").write_text(csv_text([[l[0], l[1], f[1]] for l, f in zip(s6_light["plan"], s6_full["plan"])],
                                               ["activity", "light", "full"]))
    tw("s7_locked.json", dict(sol(s7_full), lock=LOCKS, bad_lock=lock_bad))
    (T / "s7_locked_plan.csv").write_text(plan_csv(s7_full["plan"]))
    fixed_unreach = sorted(a["id"] for a in acts if a["zone"] in INDOOR_ROOM and a["step_free"]
                           and sf_routes.get(INDOOR_ROOM[a["zone"]]) is None)
    tw("s8_routes.json", dict(fixed_unreachable=fixed_unreach, step_free_metres=sf_routes, step_free_metres_if_ramp_open=sf_routes_open,
                              light=sol(s8_light), full=sol(s8_full)))
    (T / "s8_light_plan.csv").write_text(plan_csv(s8_light["plan"]))
    (T / "s8_full_plan.csv").write_text(plan_csv(s8_full["plan"]))
    tw("s9_sponsor.json", dict(sol(s9_full), changed_vs_confirmed=s9_changed,
                               changed_count=len(s9_changed), fresh_changes=sorted(
                                   a for a, room in confirmed.items()
                                   if dict((p[0], p[1]) for p in s9_fresh["plan"]).get(a) not in (room, None)),
                               hand_edits=hand))
    (T / "s9_sponsor_plan.csv").write_text(plan_csv(s9_full["plan"]))
    s10_cov = coverage(acts2, s9_full["plan"], rota)
    teams = {a["id"]: a["team"] for a in acts2}
    sheets = {}
    for aid, loc, st, en in s9_full["plan"]:
        if loc not in ("UNPLACED", "CANCELLED"):
            sheets.setdefault(teams[aid], []).append(dict(activity=aid, location=loc, start=st, end=en))
    tw("s10_handover.json", dict(unresolved_unplaced=s9_full["unplaced"], cancelled=s9_full["cancelled"],
                                 uncovered=s10_cov, sheets=sheets,
                                 red_ids=[x["activity"] for x in sheets["red"]],
                                 red_lines=[f"{x['activity']} {x['location']} {x['start']}" for x in sheets["red"]]))
    # summary for the generator log
    for name, s in (("s3", s3), ("s4", s4), ("s6full", s6_full), ("s7", s7_full), ("s8l", s8_light),
                    ("s8f", s8_full), ("s9", s9_full)):
        print(name, "placed", len(s["moved"]), "unplaced", s["unplaced"], "greedy", s["greedy"], "key", s["key"][:2])


SITE_NOTES = """Ashgrove Community Centre - access notes for 2027 (from the centre manager, email 2027-05-20)

* The ramp up to the main doors is shut from May to September 2027 for resurfacing works.
  Hoarding round it, no temporary ramp (we asked; the contractor says no).
* Step-free way in this year: service road round the back (yard) and the east door, level threshold,
  into the ground floor corridor. Blue badge drop-off stays at the north gate.
* The foyer and the passenger lift are only reachable through the main doors, or from the ground
  corridor up the two steps by the fire doors.
* Youth Room (lower ground) and the Training Room on the mezzanine have always been stairs only.
* Goods: loading bay is in the yard. Anything over 25 kg a piece does not go on the stairs
  (manual handling policy), and the passenger lift is not for kit.

The site graph I measured off the site plan in QGIS is in site-routes.csv (metres along the path),
room entry points in site-room-nodes.csv. Step-free = no steps, no slopes over 1:12.
"""

PROFILE_NOTES = """# Rain profiles (agreed with the Safety Advisory Group, 2027-06-11)

## light
"Light rain" = the forecast says showers or light rain, wind under 25 mph.
- Main Lawn stage and Family Lawn close (ground protection boards only cover the paths; the lawns
  churn up and the stage roof leaks over the desk).
- Bandstand stays open (it has a roof), Walled Garden stays open, Market Row stays open
  (gazebos are weighted), the sports pitch stays open.
- Anything from a closed area that can go indoors goes into the community centre. Things marked
  outdoor_only in a closed area are cancelled (the samba parade only happens on the lawn).

## full
"Full closure" = heavy rain or thunderstorms, or wind 25 mph and over (gazebos come down at 25).
- Every outdoor area closes, the Bandstand too (lightning: metal roof, open sides).
- Things that can only happen outdoors are cancelled outright, not "unplaced"
  (marked outdoor_only in the plan: dog show, inflatables, tug of war, food court, bike doctor,
  samba parade, the mindfulness walk).
- Everything else that can go indoors goes into the centre.

Same rooms, same times in both profiles. We do not move start times on the day: the programme is
printed and on the website.
"""

FORECAST = """Forecast for west London, issued 09/07/2027 16:00 (copied from the weather app)

Saturday 10 July
Morning: cloudy, light showers developing from 10:00. Max 19C. Wind SW 12 mph, gusts 20 mph.
Afternoon: heavy showers, possibly thundery from 14:00. Gusts 28 mph.
Evening: drier from 18:00.
Chance of precipitation: 60% 11:00, 80% 14:00, 90% 15:00, 40% 18:00.

My note: this is "light" in the morning and "full" from 14:00. Need both plans side by side.
"""

if __name__ == "__main__":
    main()
