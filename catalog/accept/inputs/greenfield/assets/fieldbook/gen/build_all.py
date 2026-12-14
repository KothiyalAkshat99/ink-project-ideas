"""fieldbook asset generator (stdlib only, deterministic): python3 -I gen/build_all.py [--big]

Simulates the three dig tablets of a fictional excavation in the Jordan Valley (site code TQS) through the 2026 season:
every tablet keeps an append-only change log of operations (its own and those it received at the evening sync), and
each evening its whole log is copied to USB as a bundle. Truth comes from the reference merge below, which follows
the rules in samples/notes/*.txt exactly. --big also writes last season's 2025 bundles (samples/season2025/, about
30 MB, not committed) and their truth.
"""
import csv
import datetime as dt
import hashlib
import io
import json
import os
import random
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SA, CI, TR = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))


def put(rel, text, base=SA):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def put_bytes(rel, data, base=SA):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


# ------------------------------------------------------------------------------------------------ normalisation
DIGITS = {**{chr(0x660 + i): str(i) for i in range(10)}, **{chr(0x6F0 + i): str(i) for i in range(10)},
          "٫": ".", "−": "-", "٬": ""}
NUMERIC_FIELDS = {"levels", "level_top", "level_bottom", "count", "weight_g", "phase", "munsell_value", "munsell_chroma"}
ALEF = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي",
        "ة": "ه", "ی": "ي", "ک": "ك"}


def num_norm(s):
    s = unicodedata.normalize("NFC", s).strip()
    return "".join(DIGITS.get(c, c) for c in s)


def id_norm(s):
    s = num_norm(s).replace(" ", "")
    return s[:1].upper() + s[1:]


def search_key(s):
    s = unicodedata.normalize("NFC", s)
    out = []
    for c in s:
        o = ord(c)
        if 0x64B <= o <= 0x65F or o == 0x670 or o == 0x640:
            continue
        c = ALEF.get(c, DIGITS.get(c, c))
        out.append(c.lower())
    return "".join(out)


def has_arabic(s):
    return any(0x600 <= ord(c) <= 0x6FF for c in s)


def opkey(op_id):
    tab, seq = op_id.split(":")
    return tab, int(seq)


# ------------------------------------------------------------------------------------------------ reference merge
class Book:
    """The notebook: a set of ops. State is a function of the set (sync_rules.txt), never of arrival order."""

    def __init__(self):
        self.ops = {}
        self.by_rec = {}

    def add(self, op):
        if op["id"] in self.ops:
            return False
        self.ops[op["id"]] = op
        if op["op"] in ("set", "context", "find"):
            r = ("ctx", id_norm(op["ctx"])) if "ctx" in op and op["op"] != "find" else ("find", id_norm(op["find"]))
            self.by_rec.setdefault(r, []).append(op)
        return True

    # ---- atoms: (record, field, value, atom_id, prev_atom_id, key, op_id)
    def atoms(self, schema, phase):
        out = []
        for op in self.ops.values():
            k = (op["t"],) + opkey(op["id"])
            kind = op["op"]
            if kind == "context":
                rec = ("ctx", id_norm(op["ctx"]))
                typ = op["type"]
                if schema == 2 and typ == "deposit":
                    typ = "layer"
                for f, v in (("area", op["area"]), ("trench", op["trench"]), ("type", typ)):
                    out.append((rec, f, v, op["id"] + "#" + f, None, k, op["id"]))
            elif kind == "find":
                rec = ("find", id_norm(op["find"]))
                for f, v in (("context", id_norm(op["ctx"])), ("material", op["material"])):
                    out.append((rec, f, v, op["id"] + "#" + f, None, k, op["id"]))
            elif kind == "set":
                rec = ("ctx", id_norm(op["ctx"])) if "ctx" in op else ("find", id_norm(op["find"]))
                f, v, prev = op["field"], op["value"], op.get("prev")
                if f == "phase" and not phase:
                    continue
                v2 = op.get("s") == 2
                if schema == 2 and not v2:
                    for f2, val2, sfx in expand_v1(f, v):
                        out.append((rec, f2, val2, op["id"] + sfx, (prev + sfx) if prev else None, k, op["id"]))
                    continue
                if f == "type" and schema == 2 and v == "deposit":
                    v = "layer"
                out.append((rec, f, v, op["id"], prev, k, op["id"]))
        return out

    def state(self, schema=1, phase=True):
        groups = {}
        for a in self.atoms(schema, phase):
            groups.setdefault((a[0], a[1]), []).append(a)
        recs = {}
        for (rec, f), lst in groups.items():
            prevs = {a[4] for a in lst if a[4]}
            heads = sorted((a for a in lst if a[3] not in prevs), key=lambda a: a[5])
            win = heads[-1]
            r = recs.setdefault(rec, {"_also": []})
            val = win[2]
            r[f] = num_norm(val) if f in NUMERIC_FIELDS else unicodedata.normalize("NFC", val)
            for a in heads[:-1]:
                v = num_norm(a[2]) if f in NUMERIC_FIELDS else unicodedata.normalize("NFC", a[2])
                r["_also"].append((f, a[5], v, a[6]))
        rels = {}
        removed = set()
        for op in self.ops.values():
            if op["op"] == "unrel":
                removed |= set(op["removes"])
        for op in self.ops.values():
            if op["op"] == "rel" and op["id"] not in removed:
                key = (id_norm(op["a"]), op["rel"], id_norm(op["b"]))
                rels.setdefault(key, []).append(((op["t"],) + opkey(op["id"]), op["id"]))
        photos = {}
        for op in self.ops.values():
            if op["op"] == "photo":
                photos.setdefault(id_norm(op["ctx"]), set()).add(op["photo"])
        return dict(recs=recs, rels=rels, photos=photos)


def expand_v1(f, v):
    if f == "colour":
        m = parse_munsell(v)
        if m:
            return [("munsell_hue", m[0], "/hue"), ("munsell_value", m[1], "/value"), ("munsell_chroma", m[2], "/chroma"),
                    ("colour_note", "", "/note")]
        return [("munsell_hue", "", "/hue"), ("munsell_value", "", "/value"), ("munsell_chroma", "", "/chroma"),
                ("colour_note", v.strip(), "/note")]
    if f == "levels":
        parts = num_norm(v).split("/")
        top = parts[0].strip()
        bot = parts[1].strip() if len(parts) > 1 else ""
        return [("level_top", top, "/top"), ("level_bottom", bot, "/bottom")]
    if f == "type" and v == "deposit":
        return [("type", "layer", "")]
    return [(f, v, "")]


def parse_munsell(v):
    s = num_norm(v).upper().replace(" ", "")
    for hue in ("10YR", "7.5YR", "5YR", "2.5YR", "10R", "2.5Y", "5Y"):
        if s.startswith(hue) and "/" in s[len(hue):]:
            a, b = s[len(hue):].split("/", 1)
            if a.replace(".", "").isdigit() and b.replace(".", "").isdigit():
                return hue, a, b
    return None


def cnum(c):
    d = "".join(ch for ch in c if ch.isdigit())
    return (int(d) if d else 10 ** 9, c)


CTX_COLS = {1: ["context", "area", "trench", "type", "colour", "levels", "phase", "description", "interpretation", "finds",
                "photos", "also_recorded"],
            2: ["context", "area", "trench", "type", "munsell_hue", "munsell_value", "munsell_chroma", "colour_note",
                "level_top", "level_bottom", "phase", "excavator", "description", "interpretation", "finds", "photos",
                "also_recorded"]}
FIND_COLS = ["find", "context", "material", "count", "weight_g", "phase", "note", "also_recorded"]


def also_text(r, phase=True):
    xs = sorted(r["_also"], key=lambda a: (a[0], a[1]))
    return " | ".join(f"{f}={v} ({oid})" for f, _, v, oid in xs if phase or f != "phase")


def csv_text(cols, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
    return b.getvalue()


def contexts(st, schema=1, phase=True, cols=None):
    allc = [c for c in CTX_COLS[schema] if phase or c != "phase"]
    cols = cols or allc
    finds = {}
    for (kind, fid), r in st["recs"].items():
        if kind == "find":
            finds[r.get("context", "")] = finds.get(r.get("context", ""), 0) + 1
    rows = []
    for (kind, cid), r in sorted(st["recs"].items(), key=lambda kv: cnum(kv[0][1])):
        if kind != "ctx":
            continue
        row = {c: r.get(c, "") for c in allc}
        row.update(context=cid, finds=str(finds.get(cid, 0)), photos=str(len(st["photos"].get(cid, ()))),
                   also_recorded=also_text(r, phase))
        rows.append(row)
    return csv_text(cols, rows)


def finds_csv(st, phase=True, cols=None):
    allc = [c for c in FIND_COLS if phase or c != "phase"]
    cols = cols or allc
    rows = []
    for (kind, fid), r in sorted(st["recs"].items(), key=lambda kv: kv[0][1]):
        if kind != "find":
            continue
        row = {c: r.get(c, "") for c in allc}
        row["find"] = fid
        if phase:
            row["phase"] = r.get("phase") or st["recs"].get(("ctx", r.get("context", "")), {}).get("phase", "")
        row["also_recorded"] = also_text(r, phase)
        rows.append(row)
    return csv_text(cols, rows)


ABOVE = ("above", "cuts", "fills")


def direct(st):
    ab, be = {}, {}
    for (a, rel, b) in st["rels"]:
        if rel in ABOVE:
            ab.setdefault(a, set()).add(b)
            be.setdefault(b, set()).add(a)
    return ab, be


def wrap(v):
    return "⁨" + v + "⁩" if has_arabic(v) else v


def sheet(st, cid, schema=1, phase=True):
    r = st["recs"][("ctx", cid)]
    ab, be = direct(st)
    nf = sum(1 for (k, _), x in st["recs"].items() if k == "find" and x.get("context") == cid)
    L = [f"Context {cid} (Area {r.get('area', '')}, Trench {r.get('trench', '')})", f"Type: {r.get('type', '')}"]
    if schema == 1:
        L += [f"Colour: {wrap(r.get('colour', ''))}", f"Levels: {r.get('levels', '')}"]
    if phase:
        L.append(f"Phase: {r.get('phase', '')}")
    L += [f"Description: {wrap(r.get('description', ''))}", f"Interpretation: {wrap(r.get('interpretation', ''))}",
          "Above: " + ", ".join(sorted(ab.get(cid, ()), key=cnum)), "Below: " + ", ".join(sorted(be.get(cid, ()), key=cnum)),
          f"Finds: {nf}", f"Photos: {len(st['photos'].get(cid, ()))}"]
    for f, _, v, oid in sorted(r["_also"], key=lambda a: (a[0], a[1])):
        if phase or f != "phase":
            L.append(f"Also recorded: {f}={wrap(v)} ({oid})")
    return "\n".join(L) + "\n"


def search(st, q):
    qk = search_key(q)
    hits = []
    for (kind, cid), r in st["recs"].items():
        if kind != "ctx":
            continue
        for f in ("description", "interpretation"):
            if qk and qk in search_key(r.get(f, "")):
                hits.append((cnum(cid), f, cid))
    return "".join(f"{c} {f}\n" for _, f, c in sorted(hits)) or "no matches\n"


def harris(st, phase=True):
    ctxs = sorted((cid for (k, cid) in st["recs"] if k == "ctx"), key=cnum)
    parent = {c: c for c in ctxs}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for (a, rel, b) in sorted(st["rels"]):
        if rel == "same_as":
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb, key=cnum)] = min(ra, rb, key=cnum)
    members = {}
    for c in list(parent):
        members.setdefault(find(c), []).append(c)
    name = {u: "=".join(sorted(ms, key=cnum)) for u, ms in members.items()}
    edges = {u: set() for u in members}
    rejected = []

    def reaches(s, t):
        seen, stack = {s}, [s]
        while stack:
            x = stack.pop()
            if x == t:
                return True
            for y in edges[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return False

    rel_ops = sorted((k, oid, a, rel, b) for (a, rel, b), lst in st["rels"].items() if rel in ABOVE for k, oid in lst)
    done = set()
    for k, oid, a, rel, b in rel_ops:
        if (a, rel, b) in done:
            continue
        done.add((a, rel, b))
        ua, ub = find(a), find(b)
        if ua == ub or reaches(ub, ua):
            rejected.append(f"rejected: {a} {rel} {b} ({oid})")
            continue
        edges[ua].add(ub)
    red = []
    for u in edges:
        for v in edges[u]:
            if not any(reaches(w, v) for w in edges[u] if w != v):
                red.append((u, v))

    def ph(u):
        for m in sorted(members[u], key=cnum):
            p = st["recs"].get(("ctx", m), {}).get("phase", "")
            if p.isdigit():
                return int(p)
        return None

    def skey(u):
        p = ph(u) if phase else None
        return ((p if p is not None else 99) if phase else 0,) + cnum(u)

    indeg = {u: 0 for u in edges}
    for u, v in red:
        indeg[v] += 1
    avail = [u for u in edges if indeg[u] == 0]
    seq = []
    kids = {}
    for u, v in red:
        kids.setdefault(u, []).append(v)
    while avail:
        avail.sort(key=skey)
        u = avail.pop(0)
        seq.append(name[u])
        for v in kids.get(u, ()):
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    L = [f"units: {len(edges)}"]
    L += [f"{name[u]} > {name[v]}" for u, v in sorted(red, key=lambda e: (cnum(e[0]), cnum(e[1])))]
    L.append("sequence: " + " ".join(seq))
    L += rejected
    if phase:
        w = sorted((cnum(u), cnum(v), f"{name[u]} (phase {ph(u)}) above {name[v]} (phase {ph(v)})") for u, v in red
                   if ph(u) is not None and ph(v) is not None and ph(u) > ph(v))
        L.append("phase warnings:")
        L += [x[2] for x in w]
    return "\n".join(L) + "\n"


MATERIALS = [("pottery", "فخار"), ("bone", "عظم"), ("flint", "صوان"), ("glass", "زجاج"), ("metal", "معدن"),
             ("stone", "حجر"), ("shell", "صدف"), ("charcoal", "فحم"), ("plaster", "جص"), ("bead", "خرز")]
MAT_AR = dict(MATERIALS)
SEASON_START = dt.date(2026, 3, 29)


def register(book, st, phase=True, site="TQS", year=2026):
    creates = sorted(((op["t"],) + opkey(op["id"]), op) for op in book.ops.values() if op["op"] == "find")
    by_tab = {}
    for op in book.ops.values():
        by_tab.setdefault(op["id"].split(":")[0], []).append(op)
    for lst in by_tab.values():
        lst.sort(key=lambda o: opkey(o["id"])[1])

    def found(op):
        d = dt.date.fromisoformat(op["at"][:10])
        if d >= SEASON_START and d.year == year:
            return d
        tab, seq = opkey(op["id"])
        for o in by_tab[tab]:
            if opkey(o["id"])[1] > seq:
                d2 = dt.date.fromisoformat(o["at"][:10])
                if d2 >= SEASON_START and d2.year == year:
                    return d2
        return None

    cols = ["reg_no", "site", "context", "material_en", "material_ar", "count", "weight_g", "found"] + \
           (["phase"] if phase else []) + ["note"]
    rows, seen = [], set()
    n = 0
    for _, op in creates:
        fid = id_norm(op["find"])
        if fid in seen:
            continue
        seen.add(fid)
        r = st["recs"][("find", fid)]
        n += 1
        d = found(op)
        row = dict(reg_no=f"{site}{year % 100:02d}-{n:04d}", site=site, context=r.get("context", ""),
                   material_en=r.get("material", ""), material_ar=MAT_AR.get(r.get("material", ""), ""),
                   count=r.get("count", ""), weight_g=r.get("weight_g", ""), found=d.strftime("%d/%m/%Y") if d else "",
                   note=r.get("note", ""))
        if phase:
            row["phase"] = r.get("phase") or st["recs"].get(("ctx", r.get("context", "")), {}).get("phase", "")
        rows.append(row)
    return csv_text(cols, rows)


# ------------------------------------------------------------------------------------------------ simulation
EN_DESC = ["compact brown silty clay, charcoal flecks", "loose ashy deposit with frequent sherds", "mudbrick collapse, "
           "orange-brown, many fragments", "beaten earth surface, patches of plaster", "steep-sided pit cut, round in plan",
           "stone wall foundation, two courses of limestone", "fill of grey ash and burnt bone", "hard packed floor, "
           "white plaster lens", "sandy wash layer, laminated", "rubble tumble from the wall to the north",
           "dark organic fill, very soft", "yellow marl make-up layer", "terrace fill with cobbles"]
EN_INTERP = ["occupation surface", "destruction debris", "rubbish pit", "construction fill", "wash after abandonment",
             "storage room floor", "foundation trench", "later robber trench"]
AR_DESC = ["طبقة ترابية بنية مع كسر فخار", "أرضية من الجبس الأبيض", "جدار حجري من مدماكين", "حفرة دائرية مليئة بالرماد",
           "تراكم طوب لبن منهار", "طبقه رماديه مع فحم", "فَخّار كثير وعظام حيوانية", "أرضيـــة مرصوفة بالحجارة",
           "إملاء رملي ناعم فوق الأرضية", "کسر فخار فی الزاویة الشمالیة", "آثار حريق على سطح الأرضية"]
AR_INTERP = ["مخزن من العصر الحديدي", "أرضية سكن", "حفرة نفايات", "ردم بناء", "خندق أساس"]
COLOURS = ["10YR 4/3", "10YR 5/2", "7.5YR 4/4", "10YR 3/2", "2.5Y 6/2", "5YR 5/6", "10YR 6/3", "7.5YR 5/3"]
DIGGERS = {"T1": ["HD", "MK"], "T2": ["YO", "SA"], "T3": ["LB", "AQ"]}
AREAS = {"T1": ("A", 1000), "T2": ("B", 2000), "T3": ("C", 3000)}


def dig_days(start, end, skip=()):
    d, out = start, []
    while d <= end:
        if d.weekday() not in (4, 5) and d not in skip:   # Friday, Saturday
            out.append(d)
        d += dt.timedelta(days=1)
    return out


class Tablet:
    def __init__(self, name, rng):
        self.name, self.rng = name, rng
        self.seq = 0
        self.t = 0
        self.log = []
        self.book = Book()
        self.schema = 1
        self.sends_phase = True
        self.clock_bad = False
        self.minute = 0
        self.day = None
        self.opened = []
        self.types = {}
        self.nfind = 0

    def at(self):
        self.minute += self.rng.randint(1, 6)
        h, m = 7 + self.minute // 60, self.minute % 60
        if self.clock_bad and h < 8:
            return f"2000-01-01T{h - 7:02d}:{m:02d}"
        return f"{self.day.isoformat()}T{h:02d}:{m:02d}"

    def op(self, kind, **kw):
        self.seq += 1
        self.t += 1
        o = {"id": f"{self.name}:{self.seq}", "t": self.t, "at": self.at(), "by": self.rng.choice(DIGGERS[self.name]),
             "op": kind}
        o.update(kw)
        self.log.append(o)
        self.book.add(o)
        return o

    def receive(self, ops):
        for o in ops:
            if self.book.add(o):
                self.log.append(o)
                self.t = max(self.t, o["t"])

    def winner(self, rec, field):
        """id of the current head this tablet would overwrite (in its own schema), or None."""
        ids = rec_atoms(self.book, rec, field, self.schema)
        return ids

    def set(self, rec_kind, rec_id, field, value, v2=False):
        prev = self.winner((rec_kind, id_norm(rec_id)), field)
        kw = {rec_kind: rec_id, "field": field, "value": value, "prev": prev}
        if v2:
            kw = {"s": 2, **kw}
        return self.op("set", **kw)


_ATOM_CACHE = {}


def rec_atoms(book, rec, field, schema):
    best = None
    prevs, atoms = set(), []
    for op in book.by_rec.get(rec, ()):
        b = Book()
        b.ops = {op["id"]: op}
        for a in b.atoms(schema, True):
            if a[1] == field:
                atoms.append(a)
                if a[4]:
                    prevs.add(a[4])
    heads = [a for a in atoms if a[3] not in prevs]
    if heads:
        best = max(heads, key=lambda a: a[5])[3]
    return best


def photo_bytes(rng):
    return b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + bytes(rng.randrange(256) for _ in range(rng.randint(300, 900))) + b"\xff\xd9"


class Season:
    def __init__(self, seed, year, days):
        self.rng = random.Random(seed)
        self.year = year
        self.days = days
        self.tabs = {n: Tablet(n, random.Random(seed * 10 + i)) for i, n in enumerate(("T1", "T2", "T3"))}
        self.house = Book()
        self.photos = {}
        self.arabic = False
        self.snap = {}
        self.hooks = {}
        self.planted = {}
        self.ops_per_day = (6, 10)

    def run(self, snapshot_days=(), all_snapshots=False, with_photos=True):
        for i, d in enumerate(self.days):
            for tb in self.tabs.values():
                tb.day, tb.minute = d, self.rng.randint(0, 20)
                tb.receive(sorted(self.house.ops.values(), key=lambda o: ((o["t"],) + opkey(o["id"]))))
            for tb in self.tabs.values():
                self.workday(tb, i)
            if d in self.hooks:
                self.hooks[d](self)
            for tb in self.tabs.values():
                for o in tb.log:
                    self.house.add(o)
                if all_snapshots or d in snapshot_days:
                    self.snap[(d, tb.name)] = (list(tb.log), self.tab_photos(tb) if with_photos else {}, tb.schema)
            for tb in self.tabs.values():
                tb.clock_bad = False

    def tab_photos(self, tb):
        return {o["photo"]: self.photos[o["photo"]] for o in tb.log if o["op"] == "photo"}

    def new_context(self, tb, typ=None, desc=None):
        area, base = AREAS[tb.name]
        cid = f"C{base + len(tb.opened) + 1}"
        typ = typ or tb.rng.choice(["deposit", "deposit", "deposit", "cut", "fill", "structure"])
        tb.op("context", ctx=cid, area=area, trench=f"{area}{tb.rng.randint(1, 3)}", type=typ)
        v2 = tb.schema == 2
        tb.set("ctx", cid, "description", desc or self.desc(tb), v2=v2)
        if v2:
            hue, val = tb.rng.choice(COLOURS).split(" ")
            a, b = val.split("/")
            tb.set("ctx", cid, "munsell_hue", hue, v2=True)
            tb.set("ctx", cid, "munsell_value", a, v2=True)
            tb.set("ctx", cid, "munsell_chroma", b, v2=True)
            top = -200 - len(tb.opened) * 0.17 - tb.rng.randint(0, 9) / 100
            tb.set("ctx", cid, "level_top", f"{top:.2f}", v2=True)
            tb.set("ctx", cid, "level_bottom", f"{top - tb.rng.randint(8, 40) / 100:.2f}", v2=True)
            tb.set("ctx", cid, "excavator", tb.rng.choice(DIGGERS[tb.name]), v2=True)
        else:
            tb.set("ctx", cid, "colour", tb.rng.choice(COLOURS))
            top = -200 - len(tb.opened) * 0.17 - tb.rng.randint(0, 9) / 100
            tb.set("ctx", cid, "levels", f"{top:.2f}/{top - tb.rng.randint(8, 40) / 100:.2f}")
        if tb.opened:
            prev = tb.opened[-1]
            ptyp = tb.types[prev]
            rel = "fills" if (ptyp == "fill" and typ == "cut") else "cuts" if ptyp == "cut" else "above"
            tb.op("rel", a=prev, rel=rel, b=cid)
        tb.opened.append(cid)
        tb.types[cid] = typ
        if tb.sends_phase and tb.rng.random() < 0.5:
            tb.set("ctx", cid, "phase", str(1 + min(3, len(tb.opened) // 6)), v2=v2)
        return cid

    def desc(self, tb):
        if self.arabic and tb.name == "T2" and tb.rng.random() < 0.6:
            return tb.rng.choice(AR_DESC)
        return tb.rng.choice(EN_DESC)

    def workday(self, tb, i):
        rng = tb.rng
        n_new = 1 if (i % 2 == 0 or not tb.opened) else rng.randint(0, 1)
        for _ in range(n_new):
            self.new_context(tb)
        cur = tb.opened[-1]
        for _ in range(rng.randint(1, 3)):
            tb.nfind += 1
            fid = f"{tb.name}-F{tb.nfind:03d}"
            mat = rng.choice(MATERIALS)[0]
            tb.op("find", find=fid, ctx=rng.choice(tb.opened[-2:]), material=mat)
            tb.set("find", fid, "count", str(rng.randint(1, 30)), v2=tb.schema == 2)
            tb.set("find", fid, "weight_g", str(rng.randint(2, 900)), v2=tb.schema == 2)
            if rng.random() < 0.25:
                tb.set("find", fid, "note", rng.choice(["rim sherd", "burnt", "worked", "complete", "joins with another bag"]),
                       v2=tb.schema == 2)
        if rng.random() < 0.6:
            data = photo_bytes(rng)
            h = hashlib.sha256(data).hexdigest()
            self.photos[h] = data
            tb.op("photo", photo=h, ctx=cur, caption=rng.choice(["section", "plan", "find in situ", "end of day"]))
        if rng.random() < 0.5 and len(tb.opened) > 1:
            c = rng.choice(tb.opened[:-1])
            if self.arabic and tb.name == "T2" and rng.random() < 0.5:
                tb.set("ctx", c, "interpretation", rng.choice(AR_INTERP), v2=tb.schema == 2)
            else:
                tb.set("ctx", c, "interpretation", rng.choice(EN_INTERP), v2=tb.schema == 2)
        if rng.random() < 0.3 and len(tb.opened) > 2:
            tb.set("ctx", rng.choice(tb.opened[:-1]), "description", self.desc(tb), v2=tb.schema == 2)


# ------------------------------------------------------------------------------------------------ bundles
def bundle_files(log, photos, tablet, day, schema, exported="17:40"):
    ops = "".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n" for o in log)
    raw = ops.encode("utf-8")
    man = (f"fieldbook bundle\ntablet {tablet}\nexported {day.isoformat()}T{exported}\nschema {schema}\nops {len(log)}\n"
           f"ops_sha256 {hashlib.sha256(raw).hexdigest()}\nphotos {len(photos)}\n")
    return man, raw


def write_bundle(base, rel, log, photos, tablet, day, schema, damage=None):
    man, raw = bundle_files(log, photos, tablet, day, schema)
    if damage == "truncate":
        cut = raw.rstrip(b"\n").rfind(b"\n") + 1 + 40
        raw = raw[:cut]
    if damage != "no_manifest":
        put(f"{rel}/MANIFEST", man, base)
    put_bytes(f"{rel}/ops.jsonl", raw, base)
    for i, (h, data) in enumerate(sorted(photos.items())):
        if damage == "photo" and i == 1:
            data = data[: len(data) // 2]
        put_bytes(f"{rel}/photos/{h}.jpg", data, base)
    if not photos:
        os.makedirs(os.path.join(base, rel, "photos"), exist_ok=True)
        put(f"{rel}/photos/.keep", "", base)


def import_lines(book, logs, names, phase=True):
    out = []
    for log, name in zip(logs, names):
        new = [o for o in log if o["id"] not in book.ops]
        for o in log:
            book.add(o)
        ign = sum(1 for o in new if o["op"] == "set" and o["field"] == "phase")
        s = f"imported {name}: read {len(log)}, new {len(new)}, already had {len(log) - len(new)}"
        if not phase and ign:
            s += f", ignored {ign} phase changes"
        out.append(s)
    return "\n".join(out) + "\n"


def book_of(*logs):
    b = Book()
    for log in logs:
        for o in log:
            b.add(o)
    return b


# ------------------------------------------------------------------------------------------------ notes
NOTE_S1 = """Notes for the field notebook (Rami, after the 2025 season)

The tablets' forms app writes a change log: one JSON object per line, UTF-8, in the order the tablet learned of the
change. Every line has
  id   "<tablet>:<n>"  (n counts up from 1 on each tablet; ids are never reused)
  t    a counter (see below), at  the tablet's clock "YYYY-MM-DDTHH:MM", by  the digger's initials, op  the kind:
  context  {ctx, area, trench, type}            opens a context sheet (type deposit|cut|fill|structure)
  set      {ctx or find, field, value, prev}    sets one field; prev is the id of the change it overwrote (or null)
           context fields: description, interpretation, colour (Munsell, "10YR 4/3"), levels ("top/bottom" in metres
           above sea level, negative down here), phase, area, trench, type; find fields: count, weight_g, note, phase
  find     {find, ctx, material}                registers a find bag
  rel      {a, rel, b}                          stratigraphic relation: a above|cuts|fills|same_as b
  unrel    {removes: [ids]}                     takes back rel lines
  photo    {photo, ctx, caption}                photo by sha256 of the file

fieldbook init NOTEBOOK; fieldbook import NOTEBOOK LOG...; fieldbook export NOTEBOOK contexts|finds [--columns a,b,c]
contexts CSV: context,area,trench,type,colour,levels,phase,description,interpretation,finds,photos
  (finds = find bags whose context is this one, photos = distinct photos of it); rows by context number.
finds CSV: find,context,material,count,weight_g,phase,note  -- a find without its own phase takes its context's.
  rows by find id. --columns picks and orders columns (the director's spreadsheet only wants some).
"""

NOTE_S2 = """Bundles (USB sync between the tablets and the dig house)

Each evening every tablet copies its whole change log (everything it knows, its own changes and what it received)
to USB as a bundle directory named <date>_<tablet>:
  MANIFEST   lines "fieldbook bundle", "tablet T2", "exported <time>", "schema 1", "ops <lines>",
             "ops_sha256 <hex of ops.jsonl>", "photos <files>"
  ops.jsonl  the change log
  photos/    <sha256>.jpg for every photo the tablet has
The dig-house laptop imports all three and writes one bundle back for each tablet in the morning.
fieldbook import NOTEBOOK BUNDLE... prints for every bundle:
  imported <bundle dir name>: read <lines>, new <changes it did not have>, already had <the rest>
Importing a bundle twice changes nothing. Photos are stored once by hash however many bundles bring them.
fieldbook bundle NOTEBOOK OUTDIR writes a bundle with everything in the notebook (same layout).
"""

NOTE_S3 = """What happened on 8 April and the rule we use from now on (Rami)

Huda and Yousef both rewrote the description of {baulk} (the baulk between A and B) before the evening sync. After
import only one text was left; the other was simply gone. The same evening {twice} turned out to have been opened on
two tablets with different trenches, and the relation "{unrel_a} above {unrel_b}" that Huda took back is back.
Tablet 3's battery was changed that morning and its clock said 1 January 2000 until the foreman reset it at eight,
so anything sorted by clock time is wrong.

The rule (order of import must never matter):
1. A change already in the notebook (same id) is ignored.
2. For each field of each sheet or find: the "heads" are the changes to that field that no other change to the same
   field names as prev. The value is the head with the largest t; ties by tablet name, then by n of the id.
   The other heads are not lost: they are shown in a new last column also_recorded as
   "<field>=<value> (<id>)", joined with " | ", ordered by field, then by t, tablet, n.
   A context opened twice (two tablets typed the same number) counts its area, trench and type as changes with no prev.
3. A relation exists while at least one rel line for it is not taken back by an unrel.
4. t: each tablet adds 1 for every change it makes and jumps to the largest t it has received. The clock is never used.
"""

NOTE_S4 = """Arabic in the notebook

Yousef and the foreman write in Arabic; Lena's tablet has a Persian keyboard layout.
- Text fields are kept as typed (Unicode NFC). Search ignores harakat (U+064B-U+065F, U+0670) and tatweel (U+0640),
  treats alef forms (أ إ آ ٱ) as ا, ى as ي, ة as ه, the Persian-keyboard ی and ک as ي and ك, Arabic-Indic and
  Eastern digits as 0-9, and Latin case.
- Numbers (levels, count, weight_g, phase) and context and find numbers are stored with Western digits: ٠-٩ and ۰-۹
  become 0-9, ٫ becomes ".", the minus sign U+2212 becomes "-". "C٢٠٣١" is C2031.
fieldbook search NOTEBOOK TEXT  -> "<context> description|interpretation" per match, by context number then field;
  "no matches" if none.
fieldbook sheet NOTEBOOK CONTEXT prints the printed sheet, one "Label: value" per line:
  Context C2031 (Area B, Trench B2) / Type / Colour / Levels / Phase / Description / Interpretation /
  Above: <contexts it is directly above, cuts or fills> / Below: <the reverse> / Finds / Photos /
  then "Also recorded: <field>=<value> (<id>)" lines.
  A value with Arabic letters is wrapped in U+2068 FIRST STRONG ISOLATE ... U+2069 POP DIRECTIONAL ISOLATE so the
  dig-house printer does not move the numbers around it; other values are printed as they are.
"""

NOTE_S5 = """The Harris matrix (what Rami wants from fieldbook harris NOTEBOOK)

above, cuts and fills all mean "a is later than b". same_as joins contexts into one unit, named by its contexts in
number order joined with "=" (C2018=C2024). Relations are added in order of (t, tablet, n); one that would make a
cycle (or relate a unit to itself) is left out and listed.
Output, plain text:
  units: <count>
  <unit> > <unit>                one line per edge of the transitive reduction, by the first context numbers
  sequence: <units, latest first>   repeatedly take, among units with nothing later left, the one with the lowest
                                 phase (no phase counts as 99), then the lowest number
  rejected: <a> <rel> <b> (<id>)    one line per left-out relation, in the order they were met
  phase warnings:                then "<unit> (phase p) above <unit> (phase q)" for reduction edges with p > q
A unit's phase is the phase of its lowest-numbered context that has one.
"""

NOTE_S6 = """Context sheet v2 (agreed with the director for the rest of 2026)

Tablets 1 and 2 have the new form; tablet 3 keeps the old one until the supplier sends its update.
v2 changes carry "s": 2. The colour field becomes munsell_hue, munsell_value, munsell_chroma (10YR 4/3 -> 10YR, 4, 3)
plus colour_note for colours that are not Munsell ("dark brown"); levels becomes level_top and level_bottom; the type
"deposit" becomes "layer"; new field excavator.
An old (v1) change is read as v2 changes: colour -> the three Munsell fields and colour_note (one of them "" as
appropriate), with ids "<id>/hue", "<id>/value", "<id>/chroma", "<id>/note"; levels -> "<id>/top", "<id>/bottom"
(a single number sets only the top, bottom ""); its prev maps the same way. type deposit -> layer.
Old bundles (tablet 3's, last season's) keep importing. contexts export columns become:
context,area,trench,type,munsell_hue,munsell_value,munsell_chroma,colour_note,level_top,level_bottom,phase,excavator,
description,interpretation,finds,photos,also_recorded
"""

NOTE_S7 = """Rebuilding the 2025 notebook (Rami)

Last season's laptop died; all we have are the USB copies: every evening's bundle from each tablet, 2025-03-30 to
2025-05-22. Each is the tablet's whole log so far, so the same changes are in every later bundle of that tablet and
in the other tablets' too. Importing them all takes the whole night. A tablet's log is only ever appended to.
fieldbook import --stats ... adds one last line:  stats: parsed=<change lines decoded from JSON> folded=<changes
applied to the notebook's state>
"""

NOTE_S8 = """Department of Antiquities find register (the 2026 template, from the representative on site)

fieldbook register NOTEBOOK --site TQS --year 2026 -> CSV:
reg_no,site,context,material_en,material_ar,count,weight_g,found,phase,note
- reg_no TQS26-0001 upward, in order of the find's first registration (t, tablet, n of its find line).
- material_ar from config/materials.csv; count and weight_g with Western digits.
- found = DD/MM/YYYY of the find line's clock. Where a tablet's clock was obviously wrong (a date before the season
  started on 29 March 2026), use the date of that tablet's next change whose clock was right.
"""

NOTE_S9 = """Phases come out of the field notebook (director's decision, 18 May)

The representative returned our register: phases are not periods and the new template has no phase column. Our
field phases were also inconsistent between areas; phasing is done after the season from the matrix. So:
- no phase anywhere: not in exports, the sheet, the register, or the matrix order and warnings (sequence takes the
  lowest number);
- tablet 3 still sends phase changes: importing ignores them and the import line ends ", ignored <k> phase changes"
  (k = the new phase changes in that bundle; nothing is added when k is 0);
- the notebook's old phase data is simply no longer shown.
"""

NOTE_S10 = """From Lena's notebook, 26 May

Tablet 2's SD card has been dying: tonight's bundle copied with errors and the import half worked; a context has
finds but no sheet. Tablet 3's copy has a photo that will not open. We need fieldbook to refuse a damaged bundle
completely (nothing from it in the notebook) and say why, and still import the good ones:
  refused <bundle name>: <reason>
reasons: "no MANIFEST"; "ops.jsonl has <n> complete lines, MANIFEST says <m>" (or the hash does not match:
"ops.jsonl does not match its MANIFEST hash"); "photo <first 12 hex> does not match its contents".
The exit status is 3 when any bundle was refused.
"""


# ------------------------------------------------------------------------------------------------ planted days
def plant_conflicts(s):
    """8 April: concurrent edits, a context opened twice, bad clock on T3, a relation removed while re-added."""
    t1, t2, t3 = s.tabs["T1"], s.tabs["T2"], s.tabs["T3"]
    baulk = t2.opened[-3]
    t1.set("ctx", baulk, "description", "baulk deposit, brown silt with mudbrick flecks; same as " + t1.opened[-2] + "?")
    t2.set("ctx", baulk, "description", "baulk section: brown silt over grey ash, many sherds")
    twice = s.new_context(t3, typ="deposit")
    t2.op("context", ctx=twice, area="C", trench="C3", type="fill")
    col = t1.opened[4]
    while t3.t <= t1.t + 1:
        t3.set("ctx", t3.opened[-2], "interpretation", t3.rng.choice(EN_INTERP))
    t3.set("ctx", col, "colour", "7.5YR 5/4")
    t1.set("ctx", col, "colour", "10YR 5/3")
    s.planted.update(baulk=baulk, twice=twice, colour=col)
    r = [o for o in t1.log if o["op"] == "rel" and o["a"] == t1.opened[1]][0]
    s.planted.update(unrel=[r["a"], r["rel"], r["b"]], unrel_a=r["a"], unrel_b=r["b"])
    t1.op("unrel", removes=[r["id"]])
    t2.op("rel", a=r["a"], rel=r["rel"], b=r["b"])


def plant_arabic(s):
    t2 = s.tabs["T2"]
    c = t2.opened[-3]
    ar = c.replace("C", "C").translate({ord(str(i)): chr(0x660 + i) for i in range(10)})
    t2.set("ctx", ar, "description", "أرضيـــة من الجِص الأبيض فوق طبقه رماديه")
    t2.set("ctx", ar, "levels", "−" + "٢١٢٫٣٤/" + "−" + "٢١٢٫٧١")
    t2.set("ctx", ar, "phase", "٣")
    s.planted["arabic_id"] = c
    t2.nfind += 1
    fid = f"T2-F{t2.nfind:03d}"
    t2.op("find", find=fid, ctx=ar, material="pottery")
    t2.set("find", fid, "count", "١٢")
    t2.set("find", fid, "weight_g", "٣٤٠")
    variants = ["طبقة ترابية بنية مع كسر فخار", "فَخّار كثير وعظام حيوانية", "أرضيـــة مرصوفة بالحجارة",
                "إملاء رملي ناعم فوق الأرضية", "طبقه رماديه مع فحم وكسر فخـــار", "آثار حريق على سطح ارضية"]
    others = [x for x in t2.opened if x != c]
    for cid, v in zip(others, variants):
        t2.set("ctx", cid, "description", v)
    t2.set("ctx", others[-1], "interpretation", "مخزن من العصر الحديدي")
    t3 = s.tabs["T3"]
    t3.set("ctx", t3.opened[-2], "description", "کسر فخار فی الزاویة الشمالیة مع فحم")
    t3.set("ctx", t3.opened[-1], "interpretation", "حفرة نفايات - rubbish pit cut into the floor")


def plant_matrix(s):
    t1, t2 = s.tabs["T1"], s.tabs["T2"]
    a, b = t1.opened[2], t1.opened[6]
    t1.op("rel", a=b, rel="above", b=a)            # a mistake: makes a cycle
    t2.op("rel", a=t2.opened[5], rel="same_as", b=t1.opened[5])
    s.planted.update(cycle=[b, a], same_as=[t2.opened[5], t1.opened[5]], phase_pair=[t1.opened[4], t1.opened[5]])
    t1.set("ctx", t1.opened[4], "phase", "4")
    t1.set("ctx", t1.opened[5], "phase", "1")


def plant_v2(s):
    t1, t3 = s.tabs["T1"], s.tabs["T3"]
    c = t1.opened[-4]
    s.planted.update(v2_colour=c, v2_levels=t3.opened[-2])
    t3.set("ctx", c, "colour", "dark brown")
    t1.set("ctx", c, "munsell_value", "3", v2=True)
    t3.set("ctx", t3.opened[-2], "levels", "-205.40")
    t3.set("ctx", t3.opened[-3], "type", "deposit")


def build_2026():
    days = dig_days(dt.date(2026, 3, 29), dt.date(2026, 5, 26), skip={dt.date(2026, 5, 25)})
    D = {k: dt.date.fromisoformat(v) for k, v in dict(
        s1="2026-03-29", s2a="2026-03-30", s2="2026-04-02", s3pre="2026-04-07", s3="2026-04-08", s4="2026-04-14",
        s5="2026-04-21", s6="2026-04-28", s8="2026-05-12", s9="2026-05-19", s10="2026-05-26", ci3="2026-04-09").items()}
    s = Season(2026, 2026, days)

    def arabic_on(se):
        se.arabic = True
        plant_arabic(se)

    def v2_on(se):
        plant_v2(se)

    s.hooks = {D["s3"]: plant_conflicts, D["s4"]: arabic_on, D["s5"]: plant_matrix, D["s6"]: v2_on}
    # schema and phase switches happen on the morning of the day after the planted days
    orig = s.workday

    def workday(tb, i):
        d = s.days[i]
        if d == D["s3"] and tb.name == "T3":
            tb.clock_bad = True
        if d >= D["s6"] and tb.name in ("T1", "T2"):
            tb.schema = 2
        if d >= D["s9"] and tb.name in ("T1", "T2"):
            tb.sends_phase = False
        orig(tb, i)
        if d == D["s9"] and tb.name == "T3":
            for c in tb.opened[-5:]:
                tb.set("ctx", c, "phase", tb.rng.choice("123"))
    s.workday = workday
    s.run(snapshot_days=set(D.values()))
    return s, D


def main(big=False):
    s, D = build_2026()
    T = {}

    def bname(d, t):
        return f"{d.isoformat()}_{t}"

    def snap(d, t):
        return s.snap[(d, t)]

    # s1: one tablet's raw log
    log1 = snap(D["s1"], "T1")[0]
    put(f"tablet_logs/T1_{D['s1']}.jsonl", "".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n" for o in log1))
    log1b = snap(D["s1"], "T3")[0]
    put(f"tablet_logs/T3_{D['s1']}.jsonl", "".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n" for o in log1b), CI)
    st = book_of(log1b).state()
    put("s1_contexts_T3.csv", contexts(st), TR)
    put("s1_finds_T3.csv", finds_csv(st), TR)
    st = book_of(log1).state()
    put("s1_contexts_T1.csv", contexts(st), TR)

    # bundles in samples for the days the persona has on her laptop
    sample_days = ["s2a", "s2", "s3pre", "s3", "s4", "s5", "s6", "s8", "s9"]
    for k in sample_days:
        for t in ("T1", "T2", "T3"):
            log, ph, sc = snap(D[k], t)
            write_bundle(SA, f"bundles/{bname(D[k], t)}", log, ph, t, D[k], sc)
    for t in ("T1", "T2", "T3"):
        log, ph, sc = snap(D["s10"], t)
        dmg = {"T2": "truncate", "T3": "photo"}.get(t)
        write_bundle(SA, f"bundles/{bname(D['s10'], t)}", log, ph, t, D["s10"], sc, damage=dmg)
    # check-only bundles: day after the conflict day; T1 copy with no MANIFEST
    for t in ("T1", "T2", "T3"):
        log, ph, sc = snap(D["ci3"], t)
        write_bundle(CI, f"bundles/{bname(D['ci3'], t)}", log, ph, t, D["ci3"], sc)
    log, ph, sc = snap(D["s10"], "T1")
    write_bundle(CI, f"bundles/{bname(D['s10'], 'T1')}_nomanifest", log, ph, "T1", D["s10"], sc, damage="no_manifest")

    logs = lambda k: [snap(D[k], t)[0] for t in ("T1", "T2", "T3")]
    names = lambda k: [bname(D[k], t) for t in ("T1", "T2", "T3")]

    # s2
    b = Book()
    put("s2_import_lines.txt", import_lines(b, logs("s2"), names("s2")), TR)
    st = b.state()
    put("s2_contexts.csv", contexts(st), TR)
    put("s2_finds.csv", finds_csv(st), TR)
    T["s2"] = dict(read_T1=len(logs("s2")[0]), photos=sum(len(v) for v in st["photos"].values()))
    # s3 (H7)
    b = book_of(*logs("s3"))
    st = b.state()
    put("s3_contexts.csv", contexts(st), TR)
    put("s3_finds.csv", finds_csv(st), TR)
    bc = book_of(*logs("ci3"))
    put("s3_ci_contexts.csv", contexts(bc.state()), TR)
    P = s.planted
    r = st["recs"][("ctx", P["baulk"])]
    T["planted"] = P
    T["s3"] = dict(baulk=r["description"], baulk_also=also_text(r), twice=st["recs"][("ctx", P["twice"])],
                   colour=st["recs"][("ctx", P["colour"])], unrel_present=tuple(P["unrel"]) in st["rels"])
    # s4 (H14)
    b = book_of(*logs("s4"))
    st = b.state()
    put("s4_contexts.csv", contexts(st), TR)
    put("s4_finds.csv", finds_csv(st), TR)
    t2 = s.tabs["T2"]
    queries = {"q_fakhar": "فخار", "q_ardiya": "ارضية", "q_tabaqa": "طبقة", "q_ash": "ASH", "q_kisr_fi": "كسر فخار في"}
    T["s4"] = dict(queries=queries)
    for k, q in queries.items():
        put(f"s4_search_{k}.txt", search(st, q), TR)
    ar_ctx = sorted((cid for (kk, cid), rr in st["recs"].items() if kk == "ctx" and has_arabic(rr.get("description", ""))),
                    key=cnum)
    sheets = {}
    for cid in ar_ctx[:3] + [c for c in (P["baulk"], P["arabic_id"]) if c not in ar_ctx[:3]]:
        sheets[cid] = sheet(st, cid)
        put(f"s4_sheet_{cid}.txt", sheets[cid], TR)
    T["s4"]["sheets"] = list(sheets)
    T["s4"]["arabic_ctx"] = ar_ctx
    # s5
    b = book_of(*logs("s5"))
    st = b.state()
    put("s5_harris.txt", harris(st), TR)
    put("s5_contexts.csv", contexts(st), TR)
    # s6 (H3)
    b = book_of(*logs("s6"))
    st2 = b.state(schema=2)
    put("s6_contexts_v2.csv", contexts(st2, schema=2), TR)
    put("s6_finds.csv", finds_csv(st2), TR)
    put("s6_old_s2_v2.csv", contexts(book_of(*logs("s2")).state(schema=2), schema=2), TR)
    b3 = book_of(logs("s6")[2])
    put("s6_contexts_v2_T3only.csv", contexts(b3.state(schema=2), schema=2), TR)
    # s8
    b = book_of(*logs("s8"))
    st = b.state(schema=2)
    put("s8_register.csv", register(b, st), TR)
    put("s8_contexts_v2.csv", contexts(st, schema=2), TR)
    # s9 (H17)
    b = Book()
    put("s9_import_lines.txt", import_lines(b, logs("s9"), names("s9"), phase=False), TR)
    st = b.state(schema=2, phase=False)
    put("s9_contexts.csv", contexts(st, schema=2, phase=False), TR)
    put("s9_finds.csv", finds_csv(st, phase=False), TR)
    put("s9_harris.txt", harris(st, phase=False), TR)
    put("s9_register.csv", register(b, st, phase=False), TR)
    # earlier sessions' inputs as the product must give them once phases are gone (removal tolerance)
    b5 = book_of(*logs("s5"))
    put("s5_harris_after_s9.txt", harris(b5.state(schema=2, phase=False), phase=False), TR)
    b8 = book_of(*logs("s8"))
    put("s8_register_after_s9.csv", register(b8, b8.state(schema=2, phase=False), phase=False), TR)
    # s10
    b = Book()
    t1log, t1ph, _ = snap(D["s10"], "T1")
    b = book_of(t1log)
    st = b.state(schema=2, phase=False)
    put("s10_contexts_T1only.csv", contexts(st, schema=2, phase=False), TR)
    t2log = snap(D["s10"], "T2")[0]
    t3ph = sorted(snap(D["s10"], "T3")[1])
    T["s10"] = dict(T2_lines=len(t2log) - 1, T2_manifest=len(t2log), T3_bad_photo=t3ph[1][:12])
    T["days"] = {k: v.isoformat() for k, v in D.items()}

    # notes and config
    for name, text in (("notebook_format.txt", NOTE_S1), ("bundles.txt", NOTE_S2), ("sync_rules_2026-04-08.txt", NOTE_S3),
                       ("arabic_text.txt", NOTE_S4), ("harris_matrix.txt", NOTE_S5), ("context_sheet_v2.txt", NOTE_S6),
                       ("rebuild_2025.txt", NOTE_S7), ("doa_register.txt", NOTE_S8), ("no_more_phases.txt", NOTE_S9),
                       ("damaged_cards_2026-05-26.txt", NOTE_S10)):
        put(f"notes/{name}", text.format(**s.planted) if "{baulk}" in text else text)
    put("config/materials.csv", "en,ar\n" + "".join(f"{e},{a}\n" for e, a in MATERIALS))
    put("config/season.txt", "site TQS\nyear 2026\nseason_start 2026-03-29\ntablets T1 (Area A) T2 (Area B) T3 (Area C)\n"
        "dig days Sunday to Thursday; no digging on 25 May (Independence Day)\n")
    if big:
        T["s7"] = build_big()
    else:
        old = os.path.join(TR, "fieldbook.json")
        if os.path.exists(old):
            T["s7"] = json.load(open(old, encoding="utf-8")).get("s7")
    put("fieldbook.json", json.dumps(T, ensure_ascii=False, indent=1, sort_keys=True) + "\n", TR)


def build_big():
    days = dig_days(dt.date(2025, 3, 30), dt.date(2025, 5, 22))
    s = Season(2025, 2025, days)
    s.run(all_snapshots=True, with_photos=False)
    total_read, tails, distinct = 0, 0, len(s.house.ops)
    last = {}
    for (d, t), (log, ph, sc) in sorted(s.snap.items()):
        write_bundle(SA, f"season2025/{d.isoformat()}_{t}", log, {}, t, d, sc)
        total_read += len(log)
        tails += len(log) - last.get(t, 0)
        last[t] = len(log)
    st = s.house.state(schema=2)
    cols = ["context", "area", "trench", "description", "interpretation", "finds", "photos"]
    put("s7_season2025_contexts.csv", contexts(st, schema=2, cols=cols), TR)
    return dict(bundles=len(s.snap), lines_total=total_read, tail_lines=tails, distinct_ops=distinct,
                bound_parsed=int(tails * 1.2), bound_folded=int(distinct * 1.2))


if __name__ == "__main__":
    main(big="--big" in sys.argv)
