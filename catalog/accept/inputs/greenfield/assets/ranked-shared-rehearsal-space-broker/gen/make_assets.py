"""Generate roomswap assets: rooms.toml, weekly iCalendar exports from the conservatory's booking system, request and
waitlist files, an access notice, two exports differing by a maintenance window, and truth from the reference rules
below (the same rules Tomasz states in samples/rooms/BOOKING_RULES.md).

python3 -I gen/make_assets.py --out .      (stdlib only; deterministic)
"""
import argparse
import csv
import datetime as dt
import json
import random
from pathlib import Path
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)
LON = ZoneInfo("Europe/London")
UTC = dt.timezone.utc


def w(path, text, nl="\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace("\n", nl))


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


# ------------------------------------------------------------------ rooms
ROOMS = {
    "R1": dict(name="Recital Hall", floor=0, capacity=60, noise="hall", reset=45, walls=[],
               equipment=[("piano", "Steinway D concert grand"), ("pa", "Yamaha QL1 desk + 2 x DXR12")]),
    "R2": dict(name="Room 2 (Chamber)", floor=0, capacity=10, noise="quiet", reset=10, walls=["R3"],
               equipment=[("piano", "Yamaha C3 grand"), ("stands", "10 music stands")]),
    "R3": dict(name="Room 3 (Percussion)", floor=0, capacity=8, noise="loud", reset=15, walls=["R2", "R4"],
               equipment=[("drumkit", "Gretsch Catalina kit"), ("timpani", "4 x Adams timpani")]),
    "R4": dict(name="Room 4 (Harp)", floor=0, capacity=4, noise="quiet", reset=10, walls=["R3"],
               equipment=[("harp", "Salvi Diana pedal harp"), ("piano", "Kawai K-300 upright")]),
    "R5": dict(name="Room 5 (Jazz)", floor=2, capacity=8, noise="loud", reset=10, walls=["R6"],
               equipment=[("drumkit", "Yamaha Stage Custom kit"), ("pa", "Bose L1 Pro16"), ("keyboard", "Nord Stage 4")]),
    "R6": dict(name="Room 6 (Practice)", floor=2, capacity=3, noise="quiet", reset=5, walls=["R5"],
               equipment=[("keyboard", "Roland FP-90X digital piano")]),
}
LOUD = ["Percussion", "Brass", "Amplified"]
toml = ['# Rooms for roomswap - kept by T. Wierzba (IT). Room ids are what the booking system calls X-RBS-ROOM.',
        '# equipment kinds: piano, keyboard (digital/stage pianos are NOT pianos for teaching), harp, drumkit,',
        '# timpani, pa, stands.', '',
        '[noise]', f'loud_categories = {json.dumps(LOUD)}',
        '# a loud booking may not run while a room sharing a wall with it is booked', '']
for rid, r in ROOMS.items():
    toml += ['[[room]]', f'id = "{rid}"', f'name = "{r["name"]}"', f'floor = {r["floor"]}', f'capacity = {r["capacity"]}',
             f'noise_class = "{r["noise"]}"', f'reset_minutes = {r["reset"]}', f'shares_wall_with = {json.dumps(r["walls"])}']
    for kind, model in r["equipment"]:
        toml += ['  [[room.equipment]]', f'  kind = "{kind}"', f'  model = "{model}"']
    toml.append('')
w(S / "rooms" / "rooms.toml", "\n".join(toml))
w(S / "rooms" / "BOOKING_RULES.md", """# Room rules the booking system does not know (Tomasz, from the coordinators)

1. Rooms need their reset time after every booking before the next one starts (`reset_minutes` in rooms.toml);
   the Recital Hall needs 45 minutes after anything.
2. A booking is *loud* if its CATEGORIES contain one of `loud_categories`. A loud booking may not overlap in time
   with any booking in a room that shares a wall with its room.
3. A request fits a room when the room has every equipment kind asked for and enough capacity for the group.
4. When several rooms fit, take the smallest room (capacity) that fits; if equal, the lowest room id.
5. TENTATIVE events are holds: they block the room like bookings but count separately. CANCELLED events block nothing.
6. Times in the exports are Europe/London unless they end in Z (UTC).
""")


# ------------------------------------------------------------------ iCalendar writer (booking system style)
def fold(line):
    b = line.encode("utf-8")
    out = []
    while len(b) > 75:
        cut = 75 if not out else 74
        while (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut].decode())
        b = b[cut:]
    out.append(b.decode())
    return "\r\n ".join(out)


def esc(s):
    return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")


VTZ = """BEGIN:VTIMEZONE
TZID:Europe/London
BEGIN:DAYLIGHT
TZOFFSETFROM:+0000
TZOFFSETTO:+0100
TZNAME:BST
DTSTART:19700329T010000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:+0100
TZOFFSETTO:+0000
TZNAME:GMT
DTSTART:19701025T020000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
END:STANDARD
END:VTIMEZONE"""


class Ev:
    def __init__(self, uid, room, start, mins, group, size, cats=(), status="CONFIRMED", utc=False, access=""):
        self.uid, self.room, self.start, self.end = uid, room, start, start + dt.timedelta(minutes=mins)
        self.group, self.size, self.cats, self.status, self.utc, self.access = group, size, list(cats), status, utc, access

    @property
    def loud(self):
        return any(c in LOUD for c in self.cats)

    def ics(self):
        def t(x):
            if self.utc:
                return ":" + x.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")
            return ";TZID=Europe/London:" + x.strftime("%Y%m%dT%H%M%S")
        lines = ["BEGIN:VEVENT", f"UID:{self.uid}", "DTSTAMP:20251001T080000Z", "DTSTART" + t(self.start),
                 "DTEND" + t(self.end), f"SUMMARY:{esc(self.group)}", f"LOCATION:{esc(ROOMS[self.room]['name'])}",
                 f"X-RBS-ROOM:{self.room}", f"X-RBS-ATTENDEES:{self.size}"]
        if self.cats:
            lines.append("CATEGORIES:" + ",".join(esc(c) for c in self.cats))
        if self.access:
            lines.append(f"X-RBS-ACCESS:{self.access}")
        lines.append(f"STATUS:{self.status}")
        lines.append(f"DESCRIPTION:{esc('Booked via RBS by ' + self.group + ' - contact the coordinator for changes, room keys at porters lodge')}")
        lines.append("END:VEVENT")
        return [fold(l) for l in lines]


def write_ics(path, events, name, method=None):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Conservatory RBS//Room Booking 7.4//EN", "CALSCALE:GREGORIAN",
             f"X-WR-CALNAME:{name}"]
    if method:
        lines.append(f"METHOD:{method}")
    lines += VTZ.split("\n")
    for e in events:
        lines += e.ics()
    lines.append("END:VCALENDAR")
    w(path, "\r\n".join(lines) + "\r\n")


def L(y, m, d, hh, mm=0):
    return dt.datetime(y, m, d, hh, mm, tzinfo=LON)


# ------------------------------------------------------------------ reference rules
def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


def blocking(events):
    return [e for e in events if e.status in ("CONFIRMED", "TENTATIVE")]


def clashes(events):
    ev = sorted(blocking(events), key=lambda e: (e.start, e.uid))
    out = []
    for i, a in enumerate(ev):
        for b in ev[i + 1:]:
            if a.room == b.room:
                if overlaps(a.start, a.end, b.start, b.end):
                    out.append((a.uid, b.uid, "overlap"))
                else:
                    first, second = (a, b) if a.start <= b.start else (b, a)
                    if second.start < first.end + dt.timedelta(minutes=ROOMS[first.room]["reset"]):
                        out.append((first.uid, second.uid, "reset"))
            elif (b.room in ROOMS[a.room]["walls"]) and (a.loud or b.loud) and overlaps(a.start, a.end, b.start, b.end):
                out.append((a.uid, b.uid, "shared_wall"))
    return sorted(out)


def fits(rid, needs, size, step_free=False):
    r = ROOMS[rid]
    kinds = {k for k, _ in r["equipment"]}
    return set(needs) <= kinds and r["capacity"] >= size and (not step_free or r["floor"] == 0)


def free(rid, start, end, events, loud, full_rules=True):
    reset = dt.timedelta(minutes=ROOMS[rid]["reset"])
    for e in blocking(events):
        if e.room == rid:
            if overlaps(start, end, e.start, e.end):
                return False
            if full_rules and (e.start < end + reset and e.end + reset > start):
                return False
        elif full_rules and e.room in ROOMS[rid]["walls"] and (loud or e.loud) and overlaps(start, end, e.start, e.end):
            return False
    return True


def allocate(req, events, full_rules=True, step_free=False):
    cands = [rid for rid in ROOMS if fits(rid, req["needs"], req["size"], step_free)
             and free(rid, req["start"], req["end"], events, req["loud"], full_rules)]
    cands.sort(key=lambda r: (ROOMS[r]["capacity"], r))
    return cands[0] if cands else ""


rnd = random.Random(41)
GROUPS = ["Brass Ensemble", "Jazz Combo A", "String Quartet (Ardent)", "Percussion Ensemble", "Harp class",
          "Piano trio", "Choir sectional (tenors)", "Big Band", "Wind quintet", "Composition seminar",
          "Opera repetiteur", "Guitar ensemble", "Folk fiddle group", "Early music consort"]
CATS = {"Brass Ensemble": ["Brass"], "Jazz Combo A": ["Amplified", "Jazz"], "Percussion Ensemble": ["Percussion"],
        "Big Band": ["Brass", "Amplified"], "String Quartet (Ardent)": ["Chamber"], "Harp class": ["Teaching"],
        "Piano trio": ["Chamber"], "Choir sectional (tenors)": ["Vocal"], "Wind quintet": ["Chamber"],
        "Composition seminar": ["Teaching"], "Opera repetiteur": ["Vocal", "Teaching"], "Guitar ensemble": ["Chamber"],
        "Folk fiddle group": ["Chamber"], "Early music consort": ["Chamber"]}
ROOM_OF = {"Brass Ensemble": "R1", "Jazz Combo A": "R5", "Percussion Ensemble": "R3", "Big Band": "R1",
           "String Quartet (Ardent)": "R2", "Harp class": "R4", "Piano trio": "R2", "Choir sectional (tenors)": "R1",
           "Wind quintet": "R2", "Composition seminar": "R6", "Opera repetiteur": "R4", "Guitar ensemble": "R6",
           "Folk fiddle group": "R2", "Early music consort": "R2"}
SIZE = {"Brass Ensemble": 12, "Jazz Combo A": 5, "Percussion Ensemble": 6, "Big Band": 18, "String Quartet (Ardent)": 4,
        "Harp class": 2, "Piano trio": 3, "Choir sectional (tenors)": 9, "Wind quintet": 5, "Composition seminar": 3,
        "Opera repetiteur": 2, "Guitar ensemble": 3, "Folk fiddle group": 4, "Early music consort": 5}


def clean_week(monday, seed, prefix):
    """a week that keeps every rule: bookings placed greedily, rule-checked"""
    r = random.Random(seed)
    evs = []
    n = 0
    for day in range(5):
        for g in r.sample(GROUPS, 9):
            for _ in range(20):
                hh = r.choice([9, 10, 11, 12, 13, 14, 15, 16, 17])
                mm = r.choice([0, 30])
                mins = r.choice([60, 90, 120])
                st = dt.datetime.combine(monday + dt.timedelta(days=day), dt.time(hh, mm), tzinfo=LON)
                e = Ev(f"{prefix}-{n:04d}@rbs.conservatoire.example", ROOM_OF[g], st, mins, g, SIZE[g], CATS[g])
                if free(e.room, e.start, e.end, evs, e.loud):
                    evs.append(e)
                    n += 1
                    break
    assert not clashes(evs)
    return evs


TRUTH = {}
# s1: filter truth
def rooms_matching(needs, quiet):
    return sorted(rid for rid in ROOMS if fits(rid, needs, 0) and (not quiet or ROOMS[rid]["noise"] == "quiet"))


wcsv(T / "s1_piano_quiet.csv", ["room"], [[r] for r in rooms_matching(["piano"], True)])
wcsv(T / "s1_drumkit.csv", ["room"], [[r] for r in rooms_matching(["drumkit"], False)])
wcsv(T / "s1_pa_piano.csv", ["room"], [[r] for r in rooms_matching(["pa", "piano"], False)])

# s2: week 41 export + requests
W41 = dt.date(2025, 10, 6)
wk41 = clean_week(W41, 41, "w41")
utc_ev = Ev("w41-utc-0001@rbs.conservatoire.example", "R2", L(2025, 10, 7, 13, 0), 60, "Masterclass, visiting artist", 8,
            ["Chamber"], utc=True)        # 13:00Z = 14:00 local
wk41 = [e for e in wk41 if not (e.room == "R2" and overlaps(e.start, e.end, L(2025, 10, 7, 13, 50), L(2025, 10, 7, 15, 10)))]
wk41.append(utc_ev)
assert not clashes(wk41)
write_ics(S / "exports" / "week41.ics", wk41, "Room bookings w/c 6 Oct 2025")
REQ2 = [  # id, group, needs, size, day, start, minutes, loud
    ("Q1", "Chamber group (Lindqvist)", ["piano"], 3, W41 + dt.timedelta(days=1), dt.time(14, 0), 30, False),
    ("Q2", "Harp + flute duo", ["harp"], 2, W41 + dt.timedelta(days=2), dt.time(18, 30), 60, False),
    ("Q3", "Drum lesson", ["drumkit"], 2, W41 + dt.timedelta(days=0), dt.time(18, 0), 60, True),
    ("Q4", "Song recital run", ["piano", "pa"], 30, W41 + dt.timedelta(days=3), dt.time(18, 15), 90, False),
    ("Q5", "Viola practice", [], 1, W41 + dt.timedelta(days=4), dt.time(18, 30), 45, False),
]
rows_req = []
ev_s2 = list(wk41)
alloc2 = []
for qid, g, needs, size, day, t0, mins, loud in REQ2:
    st = dt.datetime.combine(day, t0, tzinfo=LON)
    req = dict(needs=needs, size=size, start=st, end=st + dt.timedelta(minutes=mins), loud=loud)
    rid = allocate(req, ev_s2, full_rules=False)
    rid_full = allocate(req, ev_s2, full_rules=True)
    assert rid == rid_full, (qid, rid, rid_full)
    alloc2.append([qid, rid])
    if rid:
        ev_s2.append(Ev(f"{qid}@roomswap", rid, st, mins, g, size, ["Amplified"] if loud else []))
    rows_req.append([qid, g, " ".join(needs), size, day.isoformat(), t0.strftime("%H:%M"), mins, "yes" if loud else "no"])
wcsv(S / "requests" / "requests_week41.csv", ["id", "group", "needs", "size", "date", "start", "minutes", "loud"], rows_req)
wcsv(T / "s2_allocations.csv", ["request", "room"], alloc2)
TRUTH["s2_utc_event_local"] = "2025-10-07 14:00"
# the Q1 request: Tuesday 14:00 chamber; the R2 room is taken by the UTC-time masterclass, so R4 (upright) wins
assert alloc2[0][1] == "R4", alloc2

# s3: week 42 with planted clashes
W42 = dt.date(2025, 10, 13)
wk42 = clean_week(W42, 42, "w42")
plant = [
    Ev("w42-x001@rbs.conservatoire.example", "R1", L(2025, 10, 14, 9, 0), 120, "Symphony Orchestra (sectional)", 40, ["Brass"]),
    Ev("w42-x002@rbs.conservatoire.example", "R1", L(2025, 10, 14, 11, 20), 60, "Choir sectional (tenors)", 9, ["Vocal"]),
    Ev("w42-x003@rbs.conservatoire.example", "R3", L(2025, 10, 15, 10, 0), 90, "Percussion Ensemble", 6, ["Percussion"]),
    Ev("w42-x004@rbs.conservatoire.example", "R4", L(2025, 10, 15, 11, 0), 60, "Harp class", 2, ["Teaching"]),
    Ev("w42-x005@rbs.conservatoire.example", "R6", L(2025, 10, 16, 13, 0), 60, "Composition seminar", 3, ["Teaching"]),
    Ev("w42-x006@rbs.conservatoire.example", "R6", L(2025, 10, 16, 13, 30), 60, "Guitar ensemble", 3, ["Chamber"]),
    Ev("w42-x007@rbs.conservatoire.example", "R2", L(2025, 10, 17, 9, 0), 60, "Piano trio", 3, ["Chamber"]),
    Ev("w42-x008@rbs.conservatoire.example", "R2", L(2025, 10, 17, 10, 5), 60, "Wind quintet", 5, ["Chamber"]),
]
for p in plant:   # clear the clean week around the planted ones so only the planted clashes exist
    wk42 = [e for e in wk42 if not (e.room in [p.room] + ROOMS[p.room]["walls"] and
                                    overlaps(e.start - dt.timedelta(hours=1), e.end + dt.timedelta(hours=1), p.start, p.end))]
wk42 += plant
cl42 = clashes(wk42)
wcsv(T / "s3_clashes_week42.csv", ["first", "second", "reason"], [list(c) for c in cl42])
assert sorted(c[2] for c in cl42) == ["overlap", "reset", "reset", "shared_wall"], cl42
write_ics(S / "exports" / "week42.ics", sorted(wk42, key=lambda e: (e.start, e.uid)), "Room bookings w/c 13 Oct 2025")

# s4: holds (TENTATIVE) and a cancelled event in week 43
W43 = dt.date(2025, 10, 20)
wk43 = clean_week(W43, 43, "w43")
r4 = random.Random(4)
for e in r4.sample(wk43, 7):
    e.status = "TENTATIVE"
canc = r4.choice([e for e in wk43 if e.status == "CONFIRMED"])
canc.status = "CANCELLED"
write_ics(S / "exports" / "week43.ics", wk43, "Room bookings w/c 20 Oct 2025")
cap = {}
for e in wk43:
    if e.status == "CANCELLED":
        continue
    c = cap.setdefault(e.room, [0, 0])
    c[0 if e.status == "CONFIRMED" else 1] += int((e.end - e.start).total_seconds() // 60)
wcsv(T / "s4_capacity_week43.csv", ["room", "confirmed_minutes", "held_minutes"],
     [[r, cap.get(r, [0, 0])[0], cap.get(r, [0, 0])[1]] for r in sorted(ROOMS)])
hold = sorted(e.uid for e in wk43 if e.status == "TENTATIVE")[0]
TRUTH["s4_hold_to_confirm"] = hold
TRUTH["s4_cancelled"] = canc.uid
wcsv(T / "s4_hold.csv", ["uid", "status"], [[hold, "CONFIRMED"]])

# s5: swaps: brass wants the hall but jazz combo has it
SW_DAY = W43 + dt.timedelta(days=3)


def swap_ok(a, b, events):
    """a and b exchange rooms; both must fit and the week must have no clash involving them"""
    if not (fits(b.room, NEEDS.get(a.group, []), a.size) and fits(a.room, NEEDS.get(b.group, []), b.size)):
        return False
    a2 = Ev(a.uid, b.room, a.start, int((a.end - a.start).total_seconds() // 60), a.group, a.size, a.cats, a.status)
    b2 = Ev(b.uid, a.room, b.start, int((b.end - b.start).total_seconds() // 60), b.group, b.size, b.cats, b.status)
    rest = [e for e in events if e.uid not in (a.uid, b.uid)] + [a2, b2]
    return not [c for c in clashes(rest) if a.uid in c[:2] or b.uid in c[:2]]


NEEDS = {"Brass Ensemble": ["stands"], "Jazz Combo A": ["drumkit"], "Big Band": ["pa"], "Percussion Ensemble": ["timpani"],
         "Harp class": ["harp"], "Piano trio": ["piano"], "String Quartet (Ardent)": ["stands"], "Wind quintet": ["stands"],
         "Choir sectional (tenors)": ["piano"], "Composition seminar": [], "Opera repetiteur": ["piano"],
         "Guitar ensemble": [], "Folk fiddle group": [], "Early music consort": []}
wcsv(S / "rooms" / "group_needs.csv", ["group", "needs"], [[g, " ".join(n)] for g, n in NEEDS.items()])
wk43s = [e for e in wk43 if e.status != "CANCELLED"]
brass = Ev("w43-brass-req@rbs.conservatoire.example", "R2", dt.datetime.combine(SW_DAY, dt.time(15, 0), tzinfo=LON), 90,
           "Brass Ensemble", 9, ["Brass"])
for e in list(wk43s):     # make room for the brass booking in R2 on that afternoon
    if e.room in ("R2", "R3", "R1") and overlaps(e.start - dt.timedelta(minutes=60), e.end + dt.timedelta(minutes=60), brass.start, brass.end):
        wk43s.remove(e)
jazz_hall = Ev("w43-jazz-hall@rbs.conservatoire.example", "R1", dt.datetime.combine(SW_DAY, dt.time(15, 0), tzinfo=LON), 90,
               "Big Band", 16, ["Brass", "Amplified"])
quartet = Ev("w43-quartet-hall@rbs.conservatoire.example", "R1", dt.datetime.combine(SW_DAY, dt.time(10, 0), tzinfo=LON), 60,
             "String Quartet (Ardent)", 4, ["Chamber"])
wk43s = [e for e in wk43s if not (e.room == "R1" and e.start.date() == SW_DAY)] + [brass, jazz_hall, quartet]
write_ics(S / "exports" / "week43_thursday.ics", sorted([e for e in wk43s if e.start.date() == SW_DAY],
                                                         key=lambda e: (e.start, e.uid)), "Room bookings Thu 23 Oct 2025")
day_ev = [e for e in wk43s if e.start.date() == SW_DAY]
sw = sorted(e.uid for e in day_ev if e.uid != brass.uid and swap_ok(brass, e, day_ev))
wcsv(T / "s5_swaps_brass.csv", ["uid"], [[u] for u in sw])
TRUTH["s5_brass"] = brass.uid
q_sw = sorted(e.uid for e in day_ev if e.uid != quartet.uid and swap_ok(quartet, e, day_ev))
wcsv(T / "s5_swaps_quartet.csv", ["uid"], [[u] for u in q_sw])

# s6: cancellations and the waitlist (week 44, after the clocks change)
W44 = dt.date(2025, 10, 27)
wk44 = clean_week(W44, 44, "w44")
victims = sorted([e for e in wk44 if e.room in ("R2", "R4") and e.start.hour >= 10], key=lambda e: e.start)[:2]
write_ics(S / "exports" / "week44.ics", wk44, "Room bookings w/c 27 Oct 2025")
write_ics(S / "exports" / "week44_cancel.ics",
          [Ev(v.uid, v.room, v.start, int((v.end - v.start).total_seconds() // 60), v.group, v.size, v.cats, "CANCELLED")
           for v in victims], "Cancellations", method="CANCEL")
WL = []
for i, v in enumerate(victims):
    WL.append([f"W{i * 3 + 1}", "Cello masterclass prep", "piano", 3, v.start.date().isoformat(),
               (v.start + dt.timedelta(minutes=30)).strftime("%H:%M"), 45])
    WL.append([f"W{i * 3 + 2}", "Sextet read-through", "piano", 6, v.start.date().isoformat(), v.start.strftime("%H:%M"), 60])
    WL.append([f"W{i * 3 + 3}", "Accompanist rehearsal", "piano", 2, v.start.date().isoformat(), v.start.strftime("%H:%M"),
               int((v.end - v.start).total_seconds() // 60)])
wcsv(S / "requests" / "waitlist.csv", ["id", "group", "needs", "size", "date", "start", "minutes"], WL)
ev6 = [e for e in wk44 if e.uid not in {v.uid for v in victims}]
offers = []
for v in victims:     # the freed slot is offered to the waitlist in order; the first request that fits takes it
    for wid, g, needs, size, d, t0, mins in WL:
        if wid in [o[1] for o in offers]:
            continue
        st = dt.datetime.combine(dt.date.fromisoformat(d), dt.time.fromisoformat(t0), tzinfo=LON)
        en = st + dt.timedelta(minutes=mins)
        if st >= v.start and en <= v.end and fits(v.room, needs.split(), size) and free(v.room, st, en, ev6, False):
            offers.append([v.uid, wid, v.room])
            ev6.append(Ev(wid, v.room, st, mins, g, size))
            break
    else:
        offers.append([v.uid, "", v.room])
wcsv(T / "s6_reoffers.csv", ["freed_uid", "waitlist_id", "room"], offers)

# s7: access notice: lift to floor 2 out; step-free groups only on floor 0
w(S / "notices" / "access-notice.toml", """# Facilities notice FN-2025-118
title = "Lift B out of service"
from = 2025-10-27T07:00:00
to = 2025-10-31T22:00:00
floors_without_step_free_access = [2]
""")
STEP_FREE = ["Composition seminar", "Guitar ensemble"]
wcsv(S / "requests" / "access_needs.csv", ["group", "needs_step_free"], [[g, "yes" if g in STEP_FREE else "no"] for g in GROUPS])
bad = sorted([e for e in wk44 if e.group in STEP_FREE and ROOMS[e.room]["floor"] == 2 and e.status == "CONFIRMED"],
             key=lambda e: (e.start, e.uid))
ev7 = [e for e in wk44 if e not in bad]
moves = []
for e in bad:
    req = dict(needs=NEEDS[e.group], size=e.size, start=e.start, end=e.end, loud=e.loud)
    rid = allocate(req, ev7, step_free=True)
    moves.append([e.uid, e.room, rid])
    if rid:
        ev7.append(Ev(e.uid, rid, e.start, int((e.end - e.start).total_seconds() // 60), e.group, e.size, e.cats))
wcsv(T / "s7_access_moves.csv", ["uid", "from_room", "to_room"], moves)
assert moves and any(m[2] for m in moves)

# s9: maintenance window diff between two exports of week 45
W45 = dt.date(2025, 11, 3)
wk45 = clean_week(W45, 45, "w45")
write_ics(S / "exports" / "week45_v1.ics", wk45, "Room bookings w/c 3 Nov 2025")
tune = [Ev("fac-tuning-0001@rbs.conservatoire.example", "R2", L(2025, 11, 5, 9, 0), 180, "Facilities: piano tuning", 1,
           ["Maintenance"]),
        Ev("fac-tuning-0002@rbs.conservatoire.example", "R1", L(2025, 11, 5, 13, 0), 150, "Facilities: piano tuning", 1,
           ["Maintenance"])]
write_ics(S / "exports" / "week45_v2.ics", wk45 + tune, "Room bookings w/c 3 Nov 2025")
aff = []
for t in tune:
    for e in wk45:
        if e.room == t.room and (overlaps(e.start, e.end, t.start, t.end) or
                                 (t.end <= e.start < t.end + dt.timedelta(minutes=ROOMS[t.room]["reset"])) or
                                 (e.end <= t.start < e.end + dt.timedelta(minutes=ROOMS[e.room]["reset"]))):
            aff.append([e.uid, e.group, t.uid])
aff.sort()
wcsv(T / "s9_affected.csv", ["uid", "group", "by"], aff)
assert len(aff) >= 2, aff

# s10: export of the confirmed week 43 per room (holds and cancellations excluded)
exp = sorted([[e.room, e.uid] for e in wk43 if e.status == "CONFIRMED"])
wcsv(T / "s10_export_week43.csv", ["room", "uid"], exp)

# check-only: a week with one hidden reset clash in UTC times, for validation
X = clean_week(dt.date(2025, 11, 10), 46, "w46")
x1 = Ev("w46-x1@rbs.conservatoire.example", "R4", L(2025, 11, 12, 14, 0), 60, "Harp class", 2, ["Teaching"], utc=True)
x2 = Ev("w46-x2@rbs.conservatoire.example", "R4", L(2025, 11, 12, 15, 5), 60, "Opera repetiteur", 2, ["Vocal"])
X = [e for e in X if not (e.room in ("R4", "R3") and overlaps(e.start - dt.timedelta(hours=1), e.end + dt.timedelta(hours=1), x1.start, x2.end))]
X += [x1, x2]
write_ics(C / "week46_check.ics", X, "Room bookings w/c 10 Nov 2025")
wcsv(T / "s3_clashes_week46.csv", ["first", "second", "reason"], [list(c) for c in clashes(X)])
assert [c[2] for c in clashes(X)] == ["reset"]
w(T / "truth.json", json.dumps(TRUTH, indent=1) + "\n")
print("ok", alloc2, cl42, sw, q_sw, offers, moves, aff)
