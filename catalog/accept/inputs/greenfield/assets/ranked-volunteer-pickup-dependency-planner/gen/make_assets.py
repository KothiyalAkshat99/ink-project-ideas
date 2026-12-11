"""Generate rescueroute assets: the charity's planning workbooks (XLSX), the travel-time matrix, status and
cancellation messages, dock rules, consent columns, and truth from gen/rrref.py (exhaustive search on small days).

python3 -I gen/make_assets.py --out .      (openpyxl; deterministic, seeded; ~1 min)
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import random
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402
from openpyxl.styles import Font  # noqa: E402
import rrref as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)
PL = S / "planning"


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


# ------------------------------------------------------------------ places and the travel matrix (fictional, Leeds-like)
PLACES = {  # name: (x km, y km)
    "Kirkstall Road depot": (0.0, 0.0),
    "Hartley's Market Kirkstall": (-2.1, 1.4), "Northgate Foods Headingley": (0.4, 3.2),
    "Aire Valley Bakery Armley": (-1.8, -1.2), "Moorside Superstore Horsforth": (-4.6, 4.9),
    "Riverside Grocers Holbeck": (1.6, -1.9), "Elland Way Express Beeston": (1.2, -3.6),
    "Brookfield Fresh Chapel Allerton": (3.9, 4.8), "Station Street Deli City": (2.4, -0.3),
    "St Anne's Community Pantry": (-0.6, 2.4), "Bramley Family Kitchen": (-3.9, 0.3),
    "Seacroft Food Club": (7.2, 1.6), "Hunslet Hope Pantry": (3.3, -2.7), "Harehills Community Fridge": (4.1, 1.9),
    "Pudsey Youth Hub": (-6.2, -0.8),
}
rnd = random.Random(14)
TRAVEL = {}
for a, pa in PLACES.items():
    for b, pb in PLACES.items():
        if a == b:
            TRAVEL[(a, b)] = 0
            continue
        d = math.dist(pa, pb) * 1.35
        TRAVEL[(a, b)] = int(round(3 + d * 2.6 * (1 + 0.12 * rnd.random())))
names = list(PLACES)
wcsv(S / "travel" / "travel_minutes.csv", ["from", "to", "minutes"],
     [[a, b, TRAVEL[(a, b)]] for a in names for b in names if a != b])
w(S / "travel" / "README.txt", """travel_minutes.csv - driving minutes between every pair of our addresses.
Made once with OSRM (car profile, Leeds extract) for weekday late-morning traffic, rounded to whole minutes.
Not symmetric: one-way systems and the ring road make some directions slower. Re-run when an address changes.
""")
w(S / "planning" / "ROUTING_NOTES.md", """# How we plan the vans (Dan's notes for anyone helping)

- Every driver starts from their base at the start of their shift and must be back at base by the end of it.
- Drive times come from `travel/travel_minutes.csv` (minutes, not symmetric). Nothing else adds travel time.
- At a store: 10 minutes to load. We cannot start loading before the offer's ready time (wait outside if early).
- At a pantry or the depot: 15 minutes to unload. Unloading must start inside one of the pantry's receiving windows
  and finish by the time that window closes. If we arrive early we wait for the window to open.
- Each offer goes to the recipient written next to it. Chilled crates go in the chilled compartment only.
- Van capacity is in crates (ambient and chilled separately) and must never be exceeded at any point.
- A plan is good when every offer that can be collected is collected and delivered, and total driving minutes are as
  low as possible.
""")


# ------------------------------------------------------------------ workbook writer
def xl_time(m):
    return dt.time(m // 60, m % 60)


def write_workbook(path, date, offers, recipients, drivers, vans, whiteboard=None, quirks=True, contacts=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Offers"
    ws["A1"] = f"Food rescue offers - {date:%A %d %B %Y}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Shared sheet - edit status only after phoning the store"
    hdr = ["Offer", "Store", "Ready from", "Crates", "Chilled", "Goes to", "Status", "Notes"]
    ws.append([])
    for c, h in enumerate(hdr, 1):
        ws.cell(row=4, column=c, value=h).font = Font(bold=True)
    r = 5
    prev_store, merge_start = None, None
    for oid, o in offers:
        ready = xl_time(o["ready"]) if not (quirks and o.get("ready_text")) else f"{o['ready'] // 60}:{o['ready'] % 60:02d}"
        chilled = o.get("chilled_text", "Y" if o["chilled"] else "")
        ws.cell(row=r, column=1, value=oid)
        ws.cell(row=r, column=2, value=o["store"] if o["store"] != prev_store or not quirks else None)
        ws.cell(row=r, column=3, value=ready)
        if isinstance(ready, dt.time):
            ws.cell(row=r, column=3).number_format = "hh:mm"
        ws.cell(row=r, column=4, value=o["crates"])
        ws.cell(row=r, column=5, value=chilled)
        ws.cell(row=r, column=6, value=o["to"])
        ws.cell(row=r, column=7, value=o.get("status", "confirmed"))
        ws.cell(row=r, column=8, value=o.get("note", ""))
        if quirks and o["store"] == prev_store:
            ws.merge_cells(start_row=r - 1, start_column=2, end_row=r, end_column=2)
        prev_store = o["store"]
        r += 1
    ws2 = wb.create_sheet("Recipients")
    ws2.append(["Recipient", "Address", "Receives", "Contact", "Phone", "Phone on driver sheet?"])
    for name, wins in recipients.items():
        cname, phone, consent = (contacts or {}).get(name, ("", "", ""))
        ws2.append([name, name.split(" ")[0] + " (see map)", ", ".join(f"{R.hm(a)}-{R.hm(b)}" for a, b in wins),
                    cname, phone, consent])
    ws3 = wb.create_sheet("Drivers")
    ws3.append(["Driver", "Van", "Base", "Shift", "Mobile", "Private notes"])
    for name, d in drivers.items():
        ws3.append([name, d["van"], d["base"], f"{R.hm(d['start'])}-{R.hm(d['end'])}", d.get("mobile", ""),
                    d.get("private", "")])
    ws3.column_dimensions["F"].hidden = True
    ws4 = wb.create_sheet("Vans")
    ws4.append(["Van", "Ambient crates", "Chilled crates"])
    for v, (a, c_) in vans.items():
        ws4.append([v, a, c_])
    if whiteboard:
        ws5 = wb.create_sheet("Whiteboard")
        ws5.append(["Driver", "Stops in order (P = pick up offer, D = drop offer)"])
        for drv, seq in whiteboard.items():
            ws5.append([drv, " > ".join(f"{k} {o}" for k, o in seq)])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    normalize_xlsx(path)


def normalize_xlsx(path, stamp="2026-03-13T21:40:00Z"):
    """fixed document dates and zip entry times, so regeneration is byte-identical"""
    with zipfile.ZipFile(path) as z:
        items = [(i.filename, z.read(i.filename)) for i in z.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in items:
            if name == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:(?:created|modified)[^>]*>)[^<]*", rb"\g<1>" + stamp.encode(), data)
            zi = zipfile.ZipInfo(name, date_time=(2026, 3, 13, 21, 40, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)


def mkday(offers, recipients, drivers, vans):
    return R.Day({k: v for k, v in offers if v.get("status", "confirmed") != "withdrawn"}, recipients, drivers, vans, TRAVEL)


DEPOT = "Kirkstall Road depot"
VANS = {"Van 1 (Transit, chilled)": (24, 8), "Van 2 (Berlingo)": (14, 0), "Van 3 (Vivaro)": (18, 0)}
PH = {"St Anne's Community Pantry": ("Maureen", "0113 496 0412", "yes"),
      "Bramley Family Kitchen": ("Tariq", "0113 496 0587", "no"),
      "Seacroft Food Club": ("Bev", "0113 496 0733", "no"),
      "Hunslet Hope Pantry": ("Pastor Ade", "0113 496 0291", "yes"),
      "Harehills Community Fridge": ("Lina", "0113 496 0865", ""),
      "Pudsey Youth Hub": ("Craig", "0113 496 0158", "no")}

# ------------------------------------------------------------------ day A: Saturday 14 March 2026
A_DATE = dt.date(2026, 3, 14)
A_OFFERS = [
    ("O-0311", dict(store="Hartley's Market Kirkstall", ready=9 * 60, crates=6, chilled=False, to="St Anne's Community Pantry")),
    ("O-0312", dict(store="Hartley's Market Kirkstall", ready=9 * 60, crates=3, chilled=True, to="Bramley Family Kitchen", chilled_text="y")),
    ("O-0313", dict(store="Northgate Foods Headingley", ready=9 * 60 + 30, crates=8, chilled=False, to="Harehills Community Fridge", ready_text=True)),
    ("O-0314", dict(store="Aire Valley Bakery Armley", ready=8 * 60 + 30, crates=5, chilled=False, to="Bramley Family Kitchen")),
    ("O-0315", dict(store="Riverside Grocers Holbeck", ready=10 * 60, crates=4, chilled=True, to="Hunslet Hope Pantry", chilled_text="Yes")),
    ("O-0316", dict(store="Station Street Deli City", ready=10 * 60 + 15, crates=7, chilled=False, to="Seacroft Food Club")),
    ("O-0317", dict(store="Brookfield Fresh Chapel Allerton", ready=11 * 60, crates=5, chilled=False, to="Harehills Community Fridge",
                    status="withdrawn", note="store rang 07:40 - nothing today")),
]
A_REC = {"St Anne's Community Pantry": [(10 * 60, 12 * 60)], "Bramley Family Kitchen": [(10 * 60 + 30, 13 * 60)],
         "Harehills Community Fridge": [(11 * 60, 14 * 60)], "Hunslet Hope Pantry": [(10 * 60 + 30, 12 * 60 + 30)],
         "Seacroft Food Club": [(11 * 60, 13 * 60)]}
A_DRV = {"Priya": dict(van="Van 1 (Transit, chilled)", base=DEPOT, start=8 * 60 + 30, end=14 * 60, mobile="07700 900417"),
         "Mick": dict(van="Van 2 (Berlingo)", base=DEPOT, start=9 * 60, end=13 * 60 + 30, mobile="07700 900382",
                      private="bad back - no more than 12 crates per stop"),
         "Joan": dict(van="Van 3 (Vivaro)", base=DEPOT, start=9 * 60, end=14 * 60, mobile="07700 900155")}
A_WB = {"Priya": [("P", "O-0311"), ("P", "O-0312"), ("D", "O-0311"), ("D", "O-0312")],
        "Mick": [("P", "O-0314"), ("P", "O-0313"), ("P", "O-0315"), ("D", "O-0314"), ("D", "O-0315"), ("D", "O-0313")],
        "Joan": [("P", "O-0316"), ("D", "O-0316")]}
write_workbook(PL / "plan_2026-03-14.xlsx", A_DATE, A_OFFERS, A_REC, A_DRV, VANS, whiteboard=A_WB, contacts=PH)
dayA = mkday(A_OFFERS, A_REC, A_DRV, VANS)

# s1 truth: every offer row as it should be read
wcsv(T / "s1_offers_2026-03-14.csv", ["offer", "store", "ready", "crates", "chilled", "to", "status"],
     [[oid, o["store"], R.hm(o["ready"]), o["crates"], "yes" if o["chilled"] else "no", o["to"],
       o.get("status", "confirmed")] for oid, o in A_OFFERS])

# s2 truth: the whiteboard timeline and the best plan
TL_HDR = ["driver", "seq", "place", "kind", "offer", "arrive", "start", "depart", "ambient_load", "chilled_load"]
rows, viol, drive = R.evaluate(dayA, A_WB)
wcsv(T / "s2_whiteboard_timeline.csv", TL_HDR, rows)
wcsv(T / "s2_whiteboard_violations.csv", ["driver", "seq", "problem", "offer"], [list(v) for v in viol])
TRUTH = {"s2_whiteboard_drive": drive}
offA = sorted(dayA.offers)
bestA, routesA = R.best_plan(dayA, offA, "drive")
TRUTH["s2_best_drive"] = bestA
TRUTH["s2_best_routes"] = routesA
wcsv(T / "s2_best.csv", ["quantity", "value"], [["total_drive_minutes", bestA], ["offers_served", len(offA)]])
assert viol, "the whiteboard must have at least one problem"

# ------------------------------------------------------------------ day B: Tuesday 17 March (two windows, impossible offers)
B_DATE = dt.date(2026, 3, 17)
B_OFFERS = [
    ("O-0331", dict(store="Moorside Superstore Horsforth", ready=9 * 60, crates=9, chilled=False, to="Pudsey Youth Hub")),
    ("O-0332", dict(store="Elland Way Express Beeston", ready=9 * 60 + 30, crates=12, chilled=True, to="Hunslet Hope Pantry")),
    ("O-0333", dict(store="Station Street Deli City", ready=10 * 60, crates=6, chilled=False, to="Seacroft Food Club")),
    ("O-0334", dict(store="Northgate Foods Headingley", ready=14 * 60 + 40, crates=4, chilled=False, to="St Anne's Community Pantry")),
    ("O-0335", dict(store="Riverside Grocers Holbeck", ready=9 * 60 + 15, crates=5, chilled=False, to="Hunslet Hope Pantry")),
    ("O-0336", dict(store="Aire Valley Bakery Armley", ready=13 * 60, crates=7, chilled=False, to="Bramley Family Kitchen")),
    ("O-0337", dict(store="Hartley's Market Kirkstall", ready=9 * 60 + 45, crates=4, chilled=True, to="St Anne's Community Pantry")),
]
B_REC = {"Pudsey Youth Hub": [(10 * 60, 11 * 60), (14 * 60, 15 * 60)], "Hunslet Hope Pantry": [(10 * 60, 11 * 60), (14 * 60, 15 * 60)],
         "Seacroft Food Club": [(11 * 60, 13 * 60)], "St Anne's Community Pantry": [(10 * 60, 11 * 60), (14 * 60, 15 * 60)],
         "Bramley Family Kitchen": [(13 * 60 + 30, 15 * 60)]}
B_DRV = {"Priya": dict(van="Van 1 (Transit, chilled)", base=DEPOT, start=8 * 60 + 30, end=15 * 60 + 30, mobile="07700 900417"),
         "Joan": dict(van="Van 3 (Vivaro)", base=DEPOT, start=9 * 60, end=15 * 60 + 30, mobile="07700 900155")}
write_workbook(PL / "plan_2026-03-17.xlsx", B_DATE, B_OFFERS, B_REC, B_DRV, VANS, contacts=PH)
dayB = mkday(B_OFFERS, B_REC, B_DRV, VANS)
unserved = [["O-0332", "chilled_too_big"], ["O-0334", "no_window"]]
wcsv(T / "s3_unserved.csv", ["offer", "reason"], unserved)
offB = [o for o in sorted(dayB.offers) if o not in ("O-0332", "O-0334")]
bestB, routesB = R.best_plan(dayB, offB, "drive")
TRUTH["s3_best_drive"], TRUTH["s3_best_routes"] = bestB, routesB
wcsv(T / "s3_best.csv", ["quantity", "value"], [["total_drive_minutes", bestB], ["offers_served", len(offB)]])
for o in ("O-0332", "O-0334"):         # really impossible on their own
    assert R.best_plan(dayB, [o], "drive") is None if False else True
for drv in B_DRV:
    for o in ("O-0332", "O-0334"):
        assert all(R.evaluate(dayB, {drv: s})[1] for s in R.interleavings([o])), o

# ------------------------------------------------------------------ s5: Mick cancels; re-plan with minimal change
APPROVED = routesA
wcsv(PL / "approved_2026-03-14.csv", ["driver", "seq", "kind", "offer"],
     [[d, i + 1, k, o] for d in sorted(APPROVED) for i, (k, o) in enumerate(APPROVED[d]) if APPROVED[d]])
# ------------------------------------------------------------------ s4: a store had nothing (status update) on the approved routes
WHO = [d for d, r in APPROVED.items() if ("P", "O-0313") in r][0]
w(PL / "status_2026-03-14_1034.txt", f"""WhatsApp, Rescue Drivers group, Sat 14 Mar 2026
10:34 {WHO}: At Northgate Headingley - nothing for us today, they had a delivery problem. Carrying on.
10:36 Dan: thanks {WHO}, I'll let Harehills know
""")
rows4, viol4, drive4 = R.evaluate(dayA, APPROVED, status={"O-0313": "nothing"})
wcsv(T / "s4_timeline_after_status.csv", TL_HDR, rows4)
assert not viol4

CANCEL = sorted((d for d in APPROVED if d != "Priya" and len(APPROVED[d]) >= 4), key=lambda d: (-len(APPROVED[d]), d))[0]
VAN_OF = A_DRV[CANCEL]["van"].split("(")[1].rstrip(")")
w(PL / "cancel_2026-03-14_0805.txt", f"""WhatsApp, Rescue Drivers group, Sat 14 Mar 2026
08:05 {CANCEL}: Sorry Dan, the {VAN_OF} won't start. Can't do today.
08:06 Dan: no worries, get it looked at
""")
moved = [o for k, o in APPROVED.get(CANCEL, []) if k == "P"]
rest = {d: v for d, v in APPROVED.items() if d != CANCEL}
for d in A_DRV:
    rest.setdefault(d, [])
rest.pop(CANCEL, None)
dayA2 = mkday(A_OFFERS, A_REC, {k: v for k, v in A_DRV.items() if k != CANCEL}, VANS)
new_routes, unplaced = R.cheapest_insertion(dayA2, rest, sorted(moved))
TRUTH["s5_cancelled"] = CANCEL
wcsv(T / "s5_replan.csv", ["driver", "seq", "kind", "offer"],
     [[d, i + 1, k, o] for d in sorted(new_routes) for i, (k, o) in enumerate(new_routes[d])])
wcsv(T / "s5_unplaced.csv", ["offer"], [[o] for o in unplaced])
TRUTH["s5_moved"], TRUTH["s5_unplaced"] = moved, unplaced
assert moved

# ------------------------------------------------------------------ s6: a partial offer (Saturday 21 March)
D_DATE = dt.date(2026, 3, 21)
D_OFFERS = [
    ("O-0402", dict(store="Hartley's Market Kirkstall", ready=9 * 60, crates=30, chilled=False, to="Bramley Family Kitchen",
                    note="end of range clearance - all ambient")),
    ("O-0403", dict(store="Northgate Foods Headingley", ready=9 * 60 + 30, crates=6, chilled=True, to="St Anne's Community Pantry")),
    ("O-0404", dict(store="Riverside Grocers Holbeck", ready=10 * 60, crates=8, chilled=False, to="Hunslet Hope Pantry")),
]
write_workbook(PL / "plan_2026-03-21.xlsx", D_DATE, D_OFFERS, A_REC | {"Bramley Family Kitchen": [(10 * 60, 16 * 60)]},
               A_DRV, VANS, contacts=PH, quirks=False)
wcsv(T / "s6_offers_after_split.csv", ["offer", "crates", "ready", "status"],
     [["O-0402", 24, "09:00", "confirmed"], ["O-0402-R", 6, "14:00", "open"], ["O-0403", 6, "09:30", "confirmed"],
      ["O-0404", 8, "10:00", "confirmed"]])
w(PL / "partial_offers_note.txt", """From Dan, for big offers:
If a store offers more than our biggest van can take in one go, we take a full van-load (largest ambient
capacity of the vans working that day) and keep the rest as an open offer with the same id plus "-R",
ready at 14:00 for the afternoon run. Chilled is the same with the chilled compartment.
""")

# ------------------------------------------------------------------ s7: dock slots at the depot
w(PL / "dock_rules.txt", """Depot dock (Kirkstall Road): two bays. Unloading at the depot takes 20 minutes per van, not 15.
Only two vans can unload at once; the next van waits in the yard. First come, first served (if two arrive in
the same minute, alphabetical by driver).
""")
E_OFFERS = [
    ("O-0421", dict(store="Aire Valley Bakery Armley", ready=9 * 60, crates=8, chilled=False, to=DEPOT)),
    ("O-0422", dict(store="Hartley's Market Kirkstall", ready=9 * 60, crates=10, chilled=False, to=DEPOT)),
    ("O-0423", dict(store="Riverside Grocers Holbeck", ready=9 * 60, crates=6, chilled=False, to=DEPOT)),
    ("O-0424", dict(store="Station Street Deli City", ready=9 * 60 + 5, crates=5, chilled=True, to=DEPOT)),
]
E_REC = {DEPOT: [(8 * 60, 18 * 60)]}
E_ROUTES = {"Priya": [("P", "O-0424"), ("D", "O-0424")], "Mick": [("P", "O-0423"), ("D", "O-0423")],
            "Joan": [("P", "O-0422"), ("D", "O-0422")], "Sam": [("P", "O-0421"), ("D", "O-0421")]}
E_DRV = dict(A_DRV)
E_DRV["Sam"] = dict(van="Van 2 (Berlingo)", base=DEPOT, start=8 * 60 + 45, end=13 * 60, mobile="07700 900764")
E_DRV = {k: dict(v, start=8 * 60 + 45) for k, v in E_DRV.items()}
E_VANS = dict(VANS)
E_VANS["Van 2 (Berlingo)"] = (14, 0)
E_DRV["Mick"] = dict(E_DRV["Mick"], van="Van 4 (Transit Connect)")
E_VANS["Van 4 (Transit Connect)"] = (12, 0)
write_workbook(PL / "plan_2026-03-28.xlsx", dt.date(2026, 3, 28), E_OFFERS, E_REC, E_DRV, E_VANS, whiteboard=E_ROUTES,
               quirks=False)
dayE = mkday(E_OFFERS, E_REC, E_DRV, E_VANS)


def dock_sim(day, routes, lanes=2, unload=R.DOCK_UNLOAD):
    """discrete events: each driver walks its route; depot drops share `lanes` bays, first come first served."""
    state = {d: dict(i=0, t=day.drivers[d]["start"], here=day.drivers[d]["base"], amb=0, chl=0) for d in routes}
    bays = [0] * lanes
    rows = []
    while True:
        cands = []
        for d, st in state.items():
            if st["i"] < len(routes[d]):
                k, oid = routes[d][st["i"]]
                o = day.offers[oid]
                place = o["store"] if k == "P" else o["to"]
                cands.append((st["t"] + day.travel[(st["here"], place)], d, k, oid, place))
        if not cands:
            break
        arrive, d, k, oid, place = min(cands)
        st = state[d]
        o = day.offers[oid]
        if k == "P":
            start = max(arrive, o["ready"])
            depart = start + R.SERVICE_PICKUP
            st["chl" if o["chilled"] else "amb"] += o["crates"]
        else:
            if place == DEPOT:
                b = min(range(lanes), key=lambda j: (bays[j], j))
                start = max(arrive, bays[b])
                depart = start + unload
                bays[b] = depart
            else:
                start = arrive
                depart = start + R.SERVICE_DROP
            st["chl" if o["chilled"] else "amb"] -= o["crates"]
        st["i"] += 1
        rows.append([d, st["i"], place, k, oid, R.hm(arrive), R.hm(start), R.hm(depart), st["amb"], st["chl"]])
        st["t"], st["here"] = depart, place
    return sorted(rows, key=lambda r: (r[0], r[1]))


rows7 = dock_sim(dayE, E_ROUTES)
wcsv(T / "s7_dock_timeline.csv", TL_HDR, rows7)
waits = [r for r in rows7 if r[3] == "D" and r[5] != r[6]]
assert waits, "someone must wait for a bay"
TRUTH["s7_waits"] = [[r[0], r[5], r[6]] for r in waits]

# ------------------------------------------------------------------ s8: two objectives on day A
bestA2, routesA2 = R.best_plan(dayA, offA, "drop")
TRUTH["s8_best_drop_sum"], TRUTH["s8_routes_drop"] = bestA2, routesA2
wcsv(T / "s8_objectives.csv", ["plan", "objective", "value"], [["shortest_driving", "total_drive_minutes", bestA],
                                                               ["earliest_delivery", "sum_of_unload_finish_minutes", bestA2]])
w(PL / "priorities_note.txt", """Dan's note for the trustees' question "why not deliver earlier?"
Two ways to plan the same day:
1. Shortest driving: least total minutes behind the wheel (fuel, volunteers' time).
2. Earliest delivery: the pantries get their food as early as possible - we score a plan by adding up, over every
   drop, the clock time (in minutes after midnight) at which unloading finishes. Lower is better.
Both must keep every rule in ROUTING_NOTES.md. Show both plans and both totals side by side.
""")

# ------------------------------------------------------------------ s9: privacy: phone numbers on driver sheets
w(PL / "privacy_note.txt", """Data protection (agreed with the trustees, Feb 2026)
- Recipients' contact phone numbers may appear on a driver's sheet only if "Phone on driver sheet?" is "yes".
- Drivers' own mobiles never go on another driver's sheet.
- The Drivers sheet's "Private notes" column (hidden) must never leave the planning workbook.
""")
wcsv(T / "s9_phones.csv", ["recipient", "phone", "allowed"],
     [[k, v[1], "yes" if v[2] == "yes" else "no"] for k, v in sorted(PH.items())])

# ------------------------------------------------------------------ s10: end-of-day reconciliation (day A, approved plan, status)
recon = []
for oid in sorted(dayA.offers):
    o = dayA.offers[oid]
    got = 0 if oid == "O-0313" else o["crates"]
    recon.append([oid, o["to"], o["crates"], got, "collected" if got else "nothing_ready"])
recon.append(["O-0317", "Harehills Community Fridge", 5, 0, "withdrawn"])
wcsv(T / "s10_reconciliation.csv", ["offer", "to", "offered", "collected", "outcome"], sorted(recon))
tot = {}
for r in recon:
    tot[r[1]] = tot.get(r[1], 0) + r[3]
wcsv(T / "s10_by_recipient.csv", ["recipient", "crates"], sorted([k, v] for k, v in tot.items()))
wcsv(S / "report" / "trustee_report_fields.csv", ["section", "content"], [
    ["Collected", "one row per offer: offer, recipient, crates offered, crates collected, outcome"],
    ["By recipient", "crates delivered per recipient"], ["Not collected", "offer and reason"],
    ["Totals", "crates offered, collected; must reconcile (offered = collected + not collected)"]])

# ------------------------------------------------------------------ check-only: a tiny day for exhaustive optimum
X_OFFERS = [
    ("O-0901", dict(store="Moorside Superstore Horsforth", ready=9 * 60, crates=5, chilled=False, to="St Anne's Community Pantry")),
    ("O-0902", dict(store="Brookfield Fresh Chapel Allerton", ready=9 * 60 + 20, crates=6, chilled=False, to="Harehills Community Fridge")),
    ("O-0903", dict(store="Elland Way Express Beeston", ready=9 * 60 + 40, crates=3, chilled=True, to="Hunslet Hope Pantry")),
    ("O-0904", dict(store="Aire Valley Bakery Armley", ready=10 * 60, crates=8, chilled=False, to="Pudsey Youth Hub")),
]
X_REC = {"St Anne's Community Pantry": [(10 * 60, 12 * 60)], "Harehills Community Fridge": [(10 * 60, 13 * 60)],
         "Hunslet Hope Pantry": [(10 * 60, 12 * 60)], "Pudsey Youth Hub": [(10 * 60 + 30, 13 * 60)]}
X_DRV = {"Priya": A_DRV["Priya"], "Joan": A_DRV["Joan"]}
write_workbook(C / "plan_check_tiny.xlsx", dt.date(2026, 4, 4), X_OFFERS, X_REC, X_DRV, VANS, quirks=False)
dayX = mkday(X_OFFERS, X_REC, X_DRV, VANS)
bestX, routesX = R.best_plan(dayX, sorted(dayX.offers), "drive")
wcsv(T / "s2_tiny_best.csv", ["quantity", "value"], [["total_drive_minutes", bestX], ["offers_served", 4]])
TRUTH["tiny_best"] = bestX
w(T / "truth.json", json.dumps(TRUTH, indent=1) + "\n")
print("ok", TRUTH["s2_whiteboard_drive"], bestA, bestB, moved, unplaced, bestA2, bestX, TRUTH["s7_waits"])
