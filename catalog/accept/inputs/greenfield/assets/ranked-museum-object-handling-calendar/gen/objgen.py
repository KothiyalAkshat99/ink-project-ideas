#!/usr/bin/env python3
"""Generator for objmove (ranked-museum-object-handling-calendar): Elif's install/ folder + QA truth.

Stdlib only, deterministic (fixed seed 1018 for the object list). Usage:
    python3 -I gen/objgen.py --out samples --truth truth --check-inputs check_inputs
The QA reference scheduler below implements the rules stated in the idea file, which make every plan unique:
  * calendar: weekdays 08:00-16:30 in 30-minute slots (s2); from s3 no Friday afternoon (Friday 08:00-12:00);
    a task never runs over the end of a working day; conditioning (48 h) runs on calendar time;
  * s2 earliest starts: prerequisites only, unlimited crews;
  * s3 serial rule: take tasks in order of (s2 earliest start, task id); each gets the first time from then on at
    which all its prerequisites are done and the crews (A before B) and kit it needs are free for its whole duration;
  * s7 orders: the same placement, but the next task is the eligible one (prerequisites placed) with the smallest
    policy key.
"""
import argparse, csv, datetime as dt, heapq, io, json, random
from pathlib import Path

SEED = 1018
DAY0 = dt.date(2027, 10, 4)          # Monday, first install day
DEADLINE = dt.datetime(2027, 10, 15, 12, 0)   # last working moment before the 18 October opening
SLOT = 30
COND_H = 48

# ------------------------------------------------------------------------------------------------ objects
TEXT_NAMES = ["Kilim, Uşak region", "Kilim fragment, Konya", "Çatma cushion cover", "Embroidered towel (peşkir)",
              "Bindallı wedding dress", "Cicim saddle bag", "Prayer rug, Ladik", "Yastık (cushion face), Kırşehir",
              "Embroidered napkin (yağlık)", "Kaftan, silk lampas", "Sofra cloth", "Tent hanging, appliqué",
              "Child's entari", "Cuval (storage bag), Aydın", "Woven belt (kuşak)", "Felt rug (keçe), Balıkesir",
              "Headscarf (yemeni), Tire", "Bohça wrapping cloth", "Velvet çatma panel", "Kilim, Aydın Yörük",
              "Embroidered cover, Bursa", "Silk scarf, Bursa"]
CER_NAMES = ["İznik tile panel (4 tiles)", "İznik dish, saz style", "Kütahya ewer", "Çanakkale jug",
             "Tile, Tekfur Sarayı type", "Bowl, Miletus ware", "Kütahya coffee cup and saucer", "Çanakkale figural flask",
             "İznik mosque lamp fragment", "Sgraffito bowl", "Tile border section", "Water jar (testi)"]
MET_NAMES = ["Copper tray (sini)", "Brass censer", "Tinned copper bowl (tas)", "Copper ewer and basin",
             "Brass candlestick pair", "Copper cauldron (kazan)", "Brass coffee grinder", "Silver belt buckle"]
LOAN_NAMES = ["Kilim, Malatya (loan)", "Saddle cover (loan)", "Loom frame with warp (loan)", "Embroidered sash (loan)"]

CASES = {  # case -> (gallery, conditioning needed, kind)
    "CASE-01": ("G1", True), "CASE-02": ("G1", True), "CASE-03": ("G1", True), "CASE-04": ("G1", True),
    "CASE-05": ("G2", False), "CASE-06": ("G2", False), "CASE-07": ("G2", False), "CASE-08": ("G2", False),
    "PLAT-1": ("G1", False),   # open platform for the big pieces
}


def objects():
    rng = random.Random(SEED)
    out = []
    years = list(range(1952, 2019))
    used = set()

    def acc():
        while True:
            a = f"{rng.choice(years)}.{rng.randint(3, 180)}"
            if rng.random() < 0.2:
                a += f".{rng.randint(1, 4)}"
            if a not in used:
                used.add(a); return a
    tex_cases = ["CASE-01", "CASE-02", "CASE-03", "CASE-04"]
    for i, n in enumerate(TEXT_NAMES):
        h = rng.randint(40, 210); w = rng.randint(30, 160); d = rng.randint(2, 8)
        kg = round(rng.uniform(0.4, 9.0), 1)
        case = tex_cases[i % 4]
        out.append(dict(acc=acc(), name=n, kind="textile", h=h, w=w, d=d, kg=kg, case=case,
                        loc=rng.choice(["ST-B1-R0" + str(rng.randint(1, 9)), "ST-B2-R1" + str(rng.randint(0, 9))]),
                        notes="flat, two people, cotton gloves" if h > 120 else "rolled on tube"))
    for n in CER_NAMES:
        out.append(dict(acc=acc(), name=n, kind="ceramic", h=rng.randint(8, 60), w=rng.randint(10, 60),
                        d=rng.randint(8, 40), kg=round(rng.uniform(0.3, 14.0), 1),
                        case=rng.choice(["CASE-05", "CASE-06"]), loc="ST-G-S" + str(rng.randint(1, 6)),
                        notes="nitrile gloves, two hands under"))
    for n in MET_NAMES:
        out.append(dict(acc=acc(), name=n, kind="metal", h=rng.randint(10, 80), w=rng.randint(20, 90),
                        d=rng.randint(10, 60), kg=round(rng.uniform(1.0, 30.0), 1),
                        case=rng.choice(["CASE-07", "CASE-08"]), loc="ST-G-S" + str(rng.randint(7, 9)),
                        notes="nitrile gloves"))
    for i, n in enumerate(LOAN_NAMES):
        out.append(dict(acc=f"L2027.{i + 1}", name=n, kind="textile", h=rng.randint(60, 150), w=rng.randint(40, 120),
                        d=rng.randint(2, 6), kg=round(rng.uniform(1.0, 6.0), 1), case="CASE-04",
                        loc="IN TRANSIT (crate CR-07)", notes="lender's courier present for unpacking"))
    # planted specials
    big = next(o for o in out if o["name"].startswith("Copper cauldron"))
    big.update(h=96, w=118, d=118, kg=212.0, case="PLAT-1", notes="gantry; four people")
    tent = next(o for o in out if o["name"].startswith("Tent hanging"))
    tent.update(h=252, w=62, d=62, kg=38.0, case="PLAT-1", loc="ST-B2-R17", notes="rolled on 2.5 m tube in crate")
    loom = next(o for o in out if o["name"].startswith("Loom frame"))
    loom.update(h=231, w=140, d=92, kg=184.0, case="PLAT-1", notes="gantry; lender's courier present")
    for o in out:
        if o["kind"] == "ceramic" and o["name"].startswith(("Bowl", "Sgraffito")):
            o["h"] = min(o["h"], o["w"] // 2 + 4); o["d"] = o["w"]   # bowls: diameter x height
    out[5]["acc"] = "1987.114"   # the cicim saddle bag the insurer asks about in s9
    panel = next(o for o in out if o["name"].startswith("İznik tile panel"))
    panel.update(h=52, w=52, d=6, kg=31.5, case="CASE-05")
    return out


MISSING_DIMS = 2   # the two textiles whose dimensions are empty in the export


def export_rows(objs):
    rows = []
    for i, o in enumerate(objs):
        if o["kind"] == "textile" and i in (3, 17):
            dims = ""
        elif o["kind"] == "ceramic" and o["name"].startswith(("Bowl", "Sgraffito")):
            dims = f"diam. {o['w']} cm; h. {o['h']} cm"
        elif o["name"].startswith("Brass candlestick"):
            dims = f"H {o['h'] * 10} mm x W {o['w'] * 10} mm x D {o['d'] * 10} mm"
        elif o["kind"] == "textile":
            dims = f"{o['h']} x {o['w']} cm"
        else:
            dims = f"H {o['h']} x W {o['w']} x D {o['d']} cm"
        acc = o["acc"] + (" " if o["name"].startswith("Sofra") else "")   # trailing space in the CMS
        rows.append([acc, o["name"], o["kind"], dims, str(o["kg"]).replace(".", ","), o["loc"], o["notes"],
                     o["case"]])
    return rows


# ------------------------------------------------------------------------------------------------ calendar
def day_block(day, fri_pm):
    if day.weekday() >= 5:
        return None
    end = dt.time(16, 30) if (day.weekday() != 4 or fri_pm) else dt.time(12, 0)
    return dt.datetime.combine(day, dt.time(8, 0)), dt.datetime.combine(day, end)


def next_start(t, slots, fri_pm):
    """first start >= t on the 30-minute grid where `slots` fit inside one working day."""
    dur = dt.timedelta(minutes=SLOT * slots)
    day = t.date()
    while True:
        blk = day_block(day, fri_pm)
        if blk:
            s = max(t, blk[0])
            m = (s - blk[0]).total_seconds() / 60
            if m % SLOT:
                s = blk[0] + dt.timedelta(minutes=SLOT * (int(m // SLOT) + 1))
            if s + dur <= blk[1]:
                return s
        day += dt.timedelta(days=1)


def fmt(t):
    return t.strftime("%Y-%m-%d %H:%M")


# ------------------------------------------------------------------------------------------------ tasks
ARRIVAL = dt.datetime(2027, 10, 7, 8, 0)
LATE_ARRIVAL = dt.datetime(2027, 10, 11, 8, 0)


def tasks(objs, arrival=ARRIVAL, routes=None):
    """task id -> dict(dur slots, crews, kit set, preds [(id, lag_hours)], release, obj)."""
    T = {}
    T["PL-G1"] = dict(dur=6, crews=1, kit=set(), preds=[], release=None, obj=None, kind=0, gallery="G1")
    T["PL-G2"] = dict(dur=4, crews=1, kit=set(), preds=[], release=None, obj=None, kind=0, gallery="G2")
    for c, (g, cond) in CASES.items():
        if c.startswith("CASE"):
            T["INST-" + c] = dict(dur=3, crews=2, kit={"gantry"}, preds=[("PL-" + g, 0)], release=None, obj=None,
                                  kind=1, gallery=g)
    T["UNPACK-CR07"] = dict(dur=2, crews=1, kit=set(), preds=[], release=arrival, obj=None, kind=1, gallery="G1")
    for o in objs:
        a = o["acc"]
        heavy = o["kg"] > 150
        kitA = set()
        if routes is None:
            if o["loc"].startswith("ST-B"):
                kitA.add("art_lift")
        else:
            r = routes.get(a)
            if r is None:
                continue          # no route: not scheduled
            kitA |= r[0]
        predsA = [("UNPACK-CR07", 0)] if a.startswith("L2027") else []
        T[f"MV-{a}-A"] = dict(dur=1 + (o["kg"] > 50) + (2 if heavy else 0), crews=2 if heavy else 1, kit=kitA,
                              preds=predsA, release=None, obj=a, kind=2, gallery=CASES[o["case"]][0])
        c = o["case"]
        predsB = [(f"MV-{a}-A", 0)]
        if c.startswith("CASE"):
            predsB.append(("INST-" + c, COND_H if CASES[c][1] else 0))
        else:
            predsB.append(("PL-G1", 0))
        kitB = {"gantry"} if heavy else set()
        if routes is not None:
            kitB |= routes.get(a + "#B", (set(),))[0]
        T[f"MV-{a}-B"] = dict(dur={"textile": 4, "ceramic": 1, "metal": 2}[o["kind"]] + (2 if heavy else 0),
                              crews=2 if heavy else 1, kit=kitB, preds=predsB, release=None, obj=a, kind=2,
                              gallery=CASES[c][0], case=c)
    for g in ("G1", "G2"):
        T["LIGHT-" + g] = dict(dur=12, crews=1, kit=set(), obj=None, kind=3, gallery=g, release=None,
                               preds=[(k, 0) for k, v in T.items() if k.endswith("-B") and v["gallery"] == g])
    return T


def release_of(T, tid, ends, fri_pm):
    t = dt.datetime.combine(DAY0, dt.time(8, 0))
    if T[tid]["release"]:
        t = max(t, T[tid]["release"])
    binding = None
    for p, lag in T[tid]["preds"]:
        if p not in ends:
            continue
        r = ends[p] + dt.timedelta(hours=lag)
        if r > t or (r == t and binding is not None and p < binding):
            t, binding = r, p
    return t, binding


def topo(T):
    indeg = {k: 0 for k in T}
    succ = {k: [] for k in T}
    for k, v in T.items():
        for p, _ in v["preds"]:
            if p in T:
                indeg[k] += 1; succ[p].append(k)
    q = sorted(k for k, d in indeg.items() if d == 0)
    out = []
    while q:
        k = q.pop(0); out.append(k)
        for s in succ[k]:
            indeg[s] -= 1
            if indeg[s] == 0:
                q.append(s); q.sort()
    if len(out) != len(T):
        raise ValueError("cycle")
    return out


def earliest(T, fri_pm=False):
    es, ef, bind = {}, {}, {}
    for k in topo(T):
        r, b = release_of(T, k, ef, fri_pm)
        es[k] = next_start(r, T[k]["dur"], fri_pm)
        ef[k] = es[k] + dt.timedelta(minutes=SLOT * T[k]["dur"])
        bind[k] = b
    return es, ef, bind


def critical_path(T, es, ef, bind):
    last = max(ef, key=lambda k: (ef[k], k))
    path = [last]
    while bind[path[-1]]:
        path.append(bind[path[-1]])
    return list(reversed(path))


def schedule(T, order_key=None, fixed=None, fri_pm=False):
    """serial placement. order_key None = (s2 earliest start, id); else eligible-list with that key."""
    fixed = fixed or {}
    es, _, _ = earliest(T, fri_pm=True)   # order uses s2 earliest starts (s2 calendar has Friday afternoons)
    busy = {"A": [], "B": [], "art_lift": [], "gantry": []}
    plan, ends = {}, {}

    def free(res, s, e):
        return all(e <= a or s >= b for a, b in busy[res])

    def put(k, s, crews):
        e = s + dt.timedelta(minutes=SLOT * T[k]["dur"])
        for r in list(crews) + sorted(T[k]["kit"]):
            busy[r].append((s, e))
        plan[k] = (s, e, "+".join(crews)); ends[k] = e

    for k, (s, crews) in fixed.items():
        put(k, s, crews)

    def place(k):
        t, _ = release_of(T, k, ends, fri_pm)
        while True:
            s = next_start(t, T[k]["dur"], fri_pm)
            e = s + dt.timedelta(minutes=SLOT * T[k]["dur"])
            crews = [c for c in "AB" if free(c, s, e)][:T[k]["crews"]]
            if len(crews) == T[k]["crews"] and all(free(r, s, e) for r in T[k]["kit"]):
                put(k, s, crews); return
            t = s + dt.timedelta(minutes=SLOT)

    todo = [k for k in T if k not in fixed]
    if order_key is None:
        for k in sorted(todo, key=lambda k: (es[k], k)):
            place(k)
    else:
        left = set(todo)
        while left:
            elig = [k for k in left if all(p in plan or p not in T for p, _ in T[k]["preds"])]
            k = min(elig, key=order_key)
            place(k); left.remove(k)
    return plan


def plan_csv(plan):
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
    w.writerow(["task", "start", "end", "crew"])
    for k in sorted(plan):
        s, e, c = plan[k]
        w.writerow([k, fmt(s), fmt(e), c])
    return b.getvalue()


def working_hours_between(a, b, fri_pm=False):
    """working hours from a to b (b > a), counting only working blocks."""
    if b <= a:
        return 0.0
    tot, day = 0.0, a.date()
    while day <= b.date():
        blk = day_block(day, fri_pm)
        if blk:
            s, e = max(a, blk[0]), min(b, blk[1])
            if e > s:
                tot += (e - s).total_seconds() / 3600
        day += dt.timedelta(days=1)
    return tot


# ------------------------------------------------------------------------------------------------ building (s5)
NODES = ["ST-B1", "ST-B2", "B-CORR", "LIFT-B", "PLIFT-B", "ST-G", "G0-CORR", "LIFT-0", "PLIFT-0", "DOCK", "YARD",
         "G2", "F1-CORR", "LIFT-1", "PLIFT-1", "TS-1", "G1"]
# a, b, metres, width cm, height cm, max kg (None = no limit), name, open
EDGES = [
    ("ST-B1", "B-CORR", 12, 120, 220, None, "store B1 door", True),
    ("ST-B2", "B-CORR", 20, 160, 260, None, "store B2 double door", True),
    ("B-CORR", "LIFT-B", 8, 180, 260, None, "basement corridor to art lift", True),
    ("B-CORR", "PLIFT-B", 5, 110, 210, None, "basement corridor to passenger lift", True),
    ("LIFT-B", "LIFT-0", 6, 160, 240, 1500, "art lift", True),
    ("LIFT-0", "LIFT-1", 6, 160, 240, 1500, "art lift", True),
    ("PLIFT-B", "PLIFT-0", 4, 100, 205, 630, "passenger lift", True),
    ("PLIFT-0", "PLIFT-1", 4, 100, 205, 630, "passenger lift", True),
    ("ST-G", "G0-CORR", 10, 140, 230, None, "ground store door", True),
    ("G0-CORR", "LIFT-0", 15, 180, 260, None, "ground corridor to art lift", True),
    ("G0-CORR", "PLIFT-0", 9, 110, 210, None, "ground corridor to passenger lift", True),
    ("G0-CORR", "G2", 18, 120, 215, None, "west arch into gallery 2", True),
    ("DOCK", "G0-CORR", 14, 300, 320, None, "east door (closed for works 2027)", False),
    ("DOCK", "YARD", 25, 400, 400, None, "loading yard", True),
    ("YARD", "G0-CORR", 30, 120, 220, None, "west service door", True),
    ("LIFT-1", "F1-CORR", 10, 180, 260, None, "first floor landing", True),
    ("PLIFT-1", "F1-CORR", 6, 110, 210, None, "first floor landing", True),
    ("F1-CORR", "TS-1", 7, 150, 240, None, "temporary store door", True),
    ("F1-CORR", "G1", 16, 240, 300, None, "gallery 1 doors", True),
]
ART_LIFT_EDGES = {("LIFT-B", "LIFT-0"), ("LIFT-0", "LIFT-1")}


def store_node(loc):
    if loc.startswith("ST-B1"):
        return "ST-B1"
    if loc.startswith("ST-B2"):
        return "ST-B2"
    if loc.startswith("ST-G"):
        return "ST-G"
    return "DOCK"


def route(o, src, dst):
    """shortest metres over open edges the object fits; ties broken by node path order."""
    if o is None:
        return None
    h, w, d, kg = o["h"], o["w"], o["d"], o["kg"]
    adj = {n: [] for n in NODES}
    for a, b, m, ew, eh, ekg, name, ok in EDGES:
        if not ok or h > eh or min(w, d) > ew or (ekg is not None and kg > ekg):
            continue
        adj[a].append((b, m)); adj[b].append((a, m))
    pq = [(0, [src])]
    seen = {}
    while pq:
        dist, path = heapq.heappop(pq)
        n = path[-1]
        if n in seen:
            continue
        seen[n] = (dist, path)
        if n == dst:
            return dist, path
        for b, m in adj[n]:
            if b not in seen:
                heapq.heappush(pq, (dist + m, path + [b]))
    return None


def uses_art_lift(path):
    return any((a, b) in ART_LIFT_EDGES or (b, a) in ART_LIFT_EDGES for a, b in zip(path, path[1:]))


# ------------------------------------------------------------------------------------------------ writers
def write(p, text, crlf=False, bom=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    data = text.replace("\n", "\r\n") if crlf else text
    p.write_bytes((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))


def csv_text(rows, header, delim=","):
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n", delimiter=delim)
    w.writerow(header); w.writerows(rows)
    return b.getvalue()


def tasks_toml(T_all, with_cycle=False):
    L = ["# Install tasks for 'Anatolian Textiles' (G1 + G2), agreed at the install meeting 2027-09-08.",
         "# Durations in minutes. Every object goes store -> TS-1 (condition check) -> its case (policy CP-04).",
         "", "[calendar]", 'first_day = "2027-09-27"', 'working_hours = "08:00-16:30"', "slot_minutes = 30",
         'opening = "2027-10-18"', "", "[rules]",
         "textile_case_conditioning_hours = 48   # case closed and running before textiles go in",
         'object_route = "store -> TS-1 -> case"', ""]
    for c, (g, cond) in CASES.items():
        L += [f"[cases.{c}]", f'gallery = "{g}"', f"textile_conditioning = {'true' if cond else 'false'}",
              f'on_plinths = "PL-{g}"' if c.startswith("CASE") else 'on_plinths = "PL-G1"', ""]
    for k in ("PL-G1", "PL-G2", "UNPACK-CR07") + tuple(f"INST-{c}" for c in CASES if c.startswith("CASE")) + ("LIGHT-G1", "LIGHT-G2"):
        v = T_all[k]
        L.append(f'[tasks."{k}"]')
        L.append(f"minutes = {v['dur'] * SLOT}")
        L.append(f"crews = {v['crews']}")
        if v["kit"]:
            L.append(f"kit = [{', '.join(repr(x).replace(chr(39), chr(34)) for x in sorted(v['kit']))}]")
        if k == "UNPACK-CR07":
            L.append('after_arrival = "crate CR-07"')
        if k.startswith("INST-"):
            L.append(f'after = ["PL-{CASES[k[5:]][0]}"]')
        if k.startswith("LIGHT-"):
            L.append(f'after = "all objects in {k[6:]} installed"')
        if with_cycle and k == "PL-G2":
            L.append('after = ["LIGHT-G2"]   # Ahmet: plinths re-painted after the lighting focus')
        L.append("")
    L += ["[object_moves]", "# minutes per leg; heavy = over 150 kg: both crews and the gantry for the case leg",
          "to_ts1_minutes = 30", "to_ts1_extra_over_50kg = 30", "to_case_minutes = { textile = 120, ceramic = 30, metal = 60 }",
          "heavy_extra_minutes = 60", "basement_stores_need = \"art_lift\"   # until the route graph exists", ""]
    return "\n".join(L) + "\n"


CREWS_TOML = """# Crews and kit for the install (from the technical manager, 2027-09-20)
[crews.A]
lead = "Burak Yıldız"
members = ["Burak Yıldız", "Deniz Aksoy"]

[crews.B]
lead = "Ayşe Kaya"
members = ["Ayşe Kaya", "Mert Şahin"]

[kit.art_lift]
note = "one art lift, basement - ground - first; 1500 kg; cabin door 160 cm wide, 240 cm high"

[kit.gantry]
note = "one 2 t gantry; case glazing and anything over 150 kg"

[rules]
working_hours = "08:00-16:30"
friday = "no moves after 12:00 (building closes to contractors)"
two_crews_for = "anything over 150 kg"
"""


def building_toml():
    L = ["# Building route graph for object moves (measured by Elif from the CAD plan, 2027-09).",
         "# Widths and heights are clear openings in cm. A lift edge has a load limit.", ""]
    for a, b, m, ew, eh, ekg, name, ok in EDGES:
        L += ["[[edge]]", f'from = "{a}"', f'to = "{b}"', f"metres = {m}", f"width_cm = {ew}", f"height_cm = {eh}"]
        if ekg is not None:
            L.append(f"max_kg = {ekg}")
        L.append(f'name = "{name}"')
        if not ok:
            L.append("closed = true   # works on the east entrance, until 2027-11-30")
        L.append("")
    L += ["[locations]", '"ST-B1" = "basement store B1 (textiles)"', '"ST-B2" = "basement store B2 (textiles, large)"',
          '"ST-G" = "ground store (ceramics, metal)"', '"DOCK" = "loading dock (lenders\' crates)"',
          '"TS-1" = "temporary store / condition-check room, first floor"', '"G1" = "gallery 1, first floor"',
          '"G2" = "gallery 2, ground floor"', ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, Tdir, C = Path(o.out) / "install", Path(o.truth), Path(o.check_inputs)
    Tdir.mkdir(parents=True, exist_ok=True)
    objs = objects()
    by_acc = {x["acc"]: x for x in objs}
    rows = export_rows(objs)
    hdr = ["object_number", "object_name", "material_group", "dimension", "weight_kg", "current_location",
           "handling_notes", "exhibition_location"]
    write(S / "cms-export.csv", csv_text(rows, hdr), crlf=True, bom=True)
    rng = random.Random(SEED + 1)
    shuffled = rows[:]; rng.shuffle(shuffled)
    write(C / "cms-export-reordered.csv", csv_text(shuffled, hdr), crlf=True, bom=True)

    def tw(name, obj):
        (Tdir / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")

    # ---- s1
    missing = [r[0].strip() for r in rows if not r[3]]
    dims = {"2004.31": None}
    s1 = dict(object_count=len(objs), move_ids=sorted([f"MV-{x['acc']}-A" for x in objs] + [f"MV-{x['acc']}-B" for x in objs]),
              missing_dimensions=missing,
              dims_cm={x["acc"]: [x["h"], x["w"], x["d"]] for x in objs},
              candlestick=[x["acc"] for x in objs if x["name"].startswith("Brass candlestick")][0],
              sofra=[x["acc"] for x in objs if x["name"].startswith("Sofra")][0],
              moves_to_case={x["acc"]: x["case"] for x in objs})
    tw("s1_moves.json", s1)
    (Tdir / "s1_moves.csv").write_text(csv_text(
        sorted([[f"MV-{x['acc']}-A", x["acc"], x["loc"], "TS-1"] for x in objs] +
               [[f"MV-{x['acc']}-B", x["acc"], "TS-1", x["case"]] for x in objs]), ["move", "object", "from", "to"]))

    # ---- s2
    T = tasks(objs)
    write(S / "install-tasks.toml", tasks_toml(T))
    write(C / "install-tasks-cycle.toml", tasks_toml(T, with_cycle=True))
    es, ef, bind = earliest(T, fri_pm=True)
    tw("s2_earliest.json", dict(earliest_start={k: fmt(v) for k, v in sorted(es.items())},
                                earliest_finish={k: fmt(v) for k, v in sorted(ef.items())}))
    (Tdir / "s2_earliest.csv").write_text(csv_text([[k, fmt(es[k]), fmt(ef[k])] for k in sorted(es)],
                                                   ["task", "earliest_start", "earliest_finish"]))
    # ---- s3
    write(S / "crews.toml", CREWS_TOML)
    p3 = schedule(T)
    (Tdir / "s3_plan.csv").write_text(plan_csv(p3))
    fin3 = max(e for s, e, c in p3.values())
    tw("s3_plan.json", dict(finish=fmt(fin3), tasks=len(p3),
                            friday_pm=[k for k, (s, e, c) in p3.items() if s.weekday() == 4 and e.time() > dt.time(12, 0)]))
    # ---- s4
    es4, ef4, bind4 = earliest(T, fri_pm=False)
    cp = critical_path(T, es4, ef4, bind4)
    late_h = working_hours_between(DEADLINE, fin3)
    tw("s4_deadline.json", dict(deadline=fmt(DEADLINE), finish=fmt(fin3), fits=fin3 <= DEADLINE,
                                late_working_hours=late_h, critical_path=cp,
                                dag_finish=fmt(max(ef4.values()))))
    # ---- s5 routes
    write(S / "building.toml", building_toml())
    routes, noroute, rinfo, why = {}, [], {}, {}
    for x in objs:
        if x["acc"] in missing:
            noroute.append(x["acc"]); why[x["acc"]] = "no dimensions"; continue
        r1 = route(x, store_node(x["loc"]), "TS-1")
        g = CASES[x["case"]][0]
        r2 = route(x, "TS-1", g)
        if r1 is None or r2 is None:
            noroute.append(x["acc"]); why[x["acc"]] = "too big for every route"; continue
        routes[x["acc"]] = ({"art_lift"} if uses_art_lift(r1[1]) else set(),)
        routes[x["acc"] + "#B"] = ({"art_lift"} if uses_art_lift(r2[1]) else set(),)
        rinfo[x["acc"]] = dict(to_ts1=r1[1], to_ts1_m=r1[0], to_case=r2[1], to_case_m=r2[0])
    T5 = tasks(objs, routes=routes)
    p5 = schedule(T5)
    (Tdir / "s5_plan.csv").write_text(plan_csv(p5))
    fin5 = max(e for s, e, c in p5.values())
    tw("s5_routes.json", dict(no_route=sorted(noroute), no_route_reason=why, routes=rinfo, finish=fmt(fin5)))
    # ---- s6 planner move: a one-crew task moved to a later day
    cand = sorted(k for k in p5 if k.endswith("-B") and T5[k]["crews"] == 1 and by_acc[T5[k]["obj"]]["kind"] == "ceramic")
    def try_move(mv):
        s0, e0, c0 = p5[mv]
        target_day = (s0 + dt.timedelta(days=1)).date()
        while target_day.weekday() >= 5:
            target_day += dt.timedelta(days=1)
        # rule: first start on that day where the chosen crew and the task's kit are free and prerequisites done
        fixed = {k: (v[0], v[2].split("+")) for k, v in p5.items() if k != mv}
        busy_crew = [(s, e) for k, (s, e, c) in p5.items() if k != mv and "B" in c.split("+")]
        busy_kit = {r: [(p5[k][0], p5[k][1]) for k in p5 if k != mv and r in T5[k]["kit"]] for r in ("art_lift", "gantry")}
        rel, _ = release_of(T5, mv, {k: v[1] for k, v in p5.items()}, False)
        t = max(rel, dt.datetime.combine(target_day, dt.time(8, 0)))
        new = None
        while t.date() == target_day:
            s = next_start(t, T5[mv]["dur"], False)
            if s.date() != target_day:
                break
            e = s + dt.timedelta(minutes=SLOT * T5[mv]["dur"])
            if all(e <= a or s >= b for a, b in busy_crew) and all(
                    all(e <= a or s >= b for a, b in busy_kit[r]) for r in T5[mv]["kit"]):
                new = (s, e, "B"); break
            t = s + dt.timedelta(minutes=SLOT)
        succ_ok = new is not None and all(new[1] <= p5[k][0] for k, v in T5.items() if any(p == mv for p, _ in v["preds"]))
        return (s0, c0, target_day, new) if succ_ok else None

    for mv in cand:
        got = try_move(mv)
        if got:
            s0, c0, target_day, new = got
            break
    p6 = dict(p5); p6[mv] = new
    (Tdir / "s6_moved_plan.csv").write_text(plan_csv(p6))
    bad = sorted(k for k in p5 if k.endswith("-B") and by_acc[T5[k]["obj"]]["kind"] == "textile")[0]
    bad_pred = f"MV-{T5[bad]['obj']}-A"
    tw("s6_planner.json", dict(move=mv, from_=fmt(s0), from_crew=c0, to_day=str(target_day), to_crew="B",
                               new_start=fmt(new[0]), new_end=fmt(new[1]),
                               refused_task=bad, refused_day=str(p5[bad_pred][0].date()),
                               refused_because=[p for p, _ in T5[bad]["preds"]],
                               day_view=str(p5[mv][0].date()),
                               day_tasks=sorted(k for k, v in p5.items() if v[0].date() == p5[mv][0].date())))
    # ---- s7 orders
    kind_of = lambda k: T5[k]["kind"]
    big = lambda k: (kind_of(k), -(by_acc[T5[k]["obj"]]["kg"] if T5[k]["obj"] else 0), k)
    gal = lambda k: (kind_of(k), T5[k]["gallery"], T5[k].get("case", ""), k)
    res7 = {}
    for name, key in (("big-first", big), ("by-gallery", gal)):
        p = schedule(T5, order_key=key)
        (Tdir / f"s7_plan_{name}.csv").write_text(plan_csv(p))
        dwell = {}
        for x in objs:
            a = x["acc"]
            if x["kind"] == "textile" and f"MV-{a}-B" in p:
                dwell[a] = round((p[f"MV-{a}-B"][0] - p[f"MV-{a}-A"][1]).total_seconds() / 3600, 1)
        res7[name] = dict(finish=fmt(max(e for s, e, c in p.values())), textile_dwell_hours=dwell,
                          total_dwell_hours=round(sum(dwell.values()), 1),
                          longest=max(dwell, key=lambda a: (dwell[a], a)), longest_hours=max(dwell.values()))
    tw("s7_compare.json", res7)
    # ---- s8 late crate: confirmed = everything starting before 2027-10-01 + all case installs
    write(S / "lender-email-2027-10-05.txt", LENDER_EMAIL)
    conf_cut = dt.datetime(2027, 10, 8, 0, 0)
    confirmed = sorted(k for k, v in p5.items() if v[0] < conf_cut or k.startswith("INST-"))
    write(S / "confirmed-bookings.csv", csv_text([[k, fmt(p5[k][0]), p5[k][2], "Elif D. 2027-10-05"] for k in confirmed],
                                                 ["task", "start", "crew", "confirmed_by"]))
    T8 = tasks(objs, arrival=LATE_ARRIVAL, routes=routes)
    fixed8 = {k: (p5[k][0], p5[k][2].split("+")) for k in confirmed}
    p8 = schedule(T8, fixed=fixed8)
    (Tdir / "s8_replan.csv").write_text(plan_csv(p8))
    changed = sorted(k for k in p8 if p8[k][:2] != p5[k][:2] or p8[k][2] != p5[k][2])
    tw("s8_replan.json", dict(confirmed_count=len(confirmed), changed=changed, changed_count=len(changed),
                              finish=fmt(max(e for s, e, c in p8.values())),
                              loans_A=[fmt(p8[f"MV-L2027.{i}-A"][0]) for i in (1, 2, 4)]))
    # ---- s9 where was it: scan log built from the s8 plan with planted faults
    focus = "1987.114" if "1987.114" in by_acc else None
    tex = [x["acc"] for x in objs if x["kind"] == "textile" and not x["acc"].startswith("L")]
    if focus is None:
        focus = tex[5]
    scans, gaps = [], []
    loc_of = lambda a, leg: {"A": "TS-1", "B": by_acc[a]["case"]}[leg]
    devices = ["TC21-03", "TC21-05"]
    for x in objs:
        a = x["acc"]
        if f"MV-{a}-A" not in p8:
            continue
        scans.append([fmt(dt.datetime.combine(DAY0, dt.time(7, 45))), a, x["loc"], devices[0], "stocktake"])
        for leg in "AB":
            k = f"MV-{a}-{leg}"
            e = p8[k][1]
            when = e + dt.timedelta(minutes=5)
            note = ""
            if a == focus and leg == "A":
                when = e + dt.timedelta(hours=3, minutes=10); note = "scanned at end of shift"
                gaps.append(dict(object=a, task=k, kind="late scan", planned_end=fmt(e), scanned=fmt(when)))
            if a == tex[2] and leg == "B":
                gaps.append(dict(object=a, task=k, kind="no scan", planned_end=fmt(e)))
                continue
            scans.append([fmt(when), a, loc_of(a, leg), devices[leg == "B"], note])
    wrong = tex[7]
    w_end = p8[f"MV-{wrong}-A"][1]
    scans.append([fmt(w_end + dt.timedelta(minutes=40)), wrong, "G2", devices[1], ""])
    gaps.append(dict(object=wrong, kind="unexpected location", scanned=fmt(w_end + dt.timedelta(minutes=40)),
                     location="G2", planned="TS-1"))
    scans.sort()
    write(S / "scanner-log-2027-10.csv", csv_text(scans, ["timestamp", "object_number", "location_barcode", "device",
                                                         "note"]))
    fA, fB = p8[f"MV-{focus}-A"], p8[f"MV-{focus}-B"]
    q = {
        fmt(fA[0] - dt.timedelta(hours=1)): by_acc[focus]["loc"],
        fmt(fA[1] + dt.timedelta(hours=1)): by_acc[focus]["loc"] + " (unconfirmed: planned TS-1, no scan yet)",
        fmt(fA[1] + dt.timedelta(hours=4)): "TS-1",
        fmt(fB[1] + dt.timedelta(hours=2)): by_acc[focus]["case"],
    }
    tw("s9_where.json", dict(object=focus, legs={"A": [fmt(fA[0]), fmt(fA[1])], "B": [fmt(fB[0]), fmt(fB[1])]},
                             answers=q, gaps=gaps, gap_objects=sorted({g["object"] for g in gaps}),
                             no_scan_object=tex[2], wrong_location_object=wrong))
    # ---- s10 sign-offs
    signed = ["CASE-01", "CASE-02", "CASE-05", "CASE-06", "CASE-07", "PLAT-1"]
    write(S / "conservation-signoffs.csv", csv_text(
        [[c, "approved" if c in signed else ("pending" if c != "CASE-08" else "query raised"),
          "Selin Arslan" if c in signed else "", "2027-09-24" if c in signed else ""] for c in CASES],
        ["case", "status", "conservator", "date"]))
    rows10 = []
    for k in sorted(p8):
        s, e, c = p8[k]
        v = T8[k]
        case = v.get("case") or (k[5:] if k.startswith("INST-") else "")
        status = "PROVISIONAL" if case and case not in signed else "APPROVED"
        rows10.append([k, v["obj"] or "", case, c, fmt(s), fmt(e), status])
    (Tdir / "s10_export.csv").write_text(csv_text(rows10, ["task", "object", "case", "crew", "start", "end", "status"]))
    tw("s10_handover.json", dict(provisional=sorted(r[0] for r in rows10 if r[6] == "PROVISIONAL"),
                                 provisional_cases=sorted(c for c in CASES if c not in signed),
                                 provisional_count=sum(1 for r in rows10 if r[6] == "PROVISIONAL")))
    print("tasks", len(T), "s3 finish", fmt(fin3), "late h", late_h, "s5 finish", fmt(fin5), "noroute", noroute,
          "s7", {k: (v["finish"], v["total_dwell_hours"]) for k, v in res7.items()}, "s8 changed", len(changed),
          "focus", focus, "cp", cp)


LENDER_EMAIL = """From: registrar at the lending museum
Date: 05/10/2027 17:42
Subject: CR-07 delayed

Dear Elif,

The truck carrying crate CR-07 (L2027.1 - L2027.4) has been held at customs. It will not reach you on
Thursday 7 October as planned; the new delivery is Monday 11 October, 08:00, at your loading dock; our courier will travel with it and must be
present for unpacking. Sorry for the trouble.

Best regards
"""

if __name__ == "__main__":
    main()
