#!/usr/bin/env python3
"""Build every labelspool fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Standard library only. Run: python3 -I gen/build_all.py (a few seconds).

Everything is generated or written for the card: the hospital, its wards, printers, orders, patients (random
combinations of common Peruvian given names and surnames), the rules and every note. The reference implementation
below is the notes in code: render(), route(), dispatch(), simulate(), the v1/v2 control replies, trace() and the
reprint audit; every truth file comes from it.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
LIMA = timezone(timedelta(hours=-5))
M64 = (1 << 64) - 1


def w(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


def csv_text(rows):
    b = io.StringIO()
    cw = csv.writer(b, lineterminator="\n")
    cw.writerows(rows)
    return b.getvalue()


# ------------------------------------------------------------------ catalogue and rules
# tube: (code, order-of-draw rank, label text)
TUBES = {"HEMOC": (1, "HEMOCULTIVO"), "CELESTE": (2, "CELESTE CITRATO"), "AMARILLO": (3, "AMARILLO GEL"),
         "VERDE": (4, "VERDE HEPARINA"), "LILA": (5, "LILA EDTA"), "GRIS": (6, "GRIS FLUORURO"),
         "ORINA": (7, "FRASCO ORINA"), "HECES": (8, "FRASCO HECES")}
TESTS = [  # code, name, short, tube, section
    ("H001", "Hemograma completo", "HEMOGRAMA", "LILA", "HEMA"), ("H002", "Hemoglobina glicada", "HBA1C", "LILA", "HEMA"),
    ("H003", "Grupo y factor", "GRUPO RH", "LILA", "BANCO"), ("H004", "Velocidad de sedimentacion", "VSG", "LILA", "HEMA"),
    ("C001", "Tiempo de protrombina", "TP INR", "CELESTE", "COAG"), ("C002", "TTPa", "TTPA", "CELESTE", "COAG"),
    ("C003", "Fibrinogeno", "FIBRINOG", "CELESTE", "COAG"), ("C004", "Dimero D", "DIMERO D", "CELESTE", "COAG"),
    ("B001", "Glucosa", "GLU", "AMARILLO", "BIOQ"), ("B002", "Urea", "UREA", "AMARILLO", "BIOQ"),
    ("B003", "Creatinina", "CREA", "AMARILLO", "BIOQ"), ("B004", "Colesterol total", "COL", "AMARILLO", "BIOQ"),
    ("B005", "Trigliceridos", "TG", "AMARILLO", "BIOQ"), ("B006", "TGO", "TGO", "AMARILLO", "BIOQ"),
    ("B007", "TGP", "TGP", "AMARILLO", "BIOQ"), ("B008", "Bilirrubinas", "BILI", "AMARILLO", "BIOQ"),
    ("B009", "Proteinas totales", "PROT", "AMARILLO", "BIOQ"), ("B010", "Electrolitos", "ELECTROL", "AMARILLO", "BIOQ"),
    ("B011", "PCR", "PCR", "AMARILLO", "BIOQ"), ("B012", "Amilasa", "AMIL", "AMARILLO", "BIOQ"),
    ("I001", "TSH", "TSH", "AMARILLO", "INMUNO"), ("I002", "T4 libre", "T4L", "AMARILLO", "INMUNO"),
    ("I003", "Troponina I", "TROP I", "AMARILLO", "INMUNO"), ("I004", "Beta HCG", "BHCG", "AMARILLO", "INMUNO"),
    ("V001", "Gases arteriales", "AGA", "VERDE", "BIOQ"), ("V002", "Lactato", "LACT", "GRIS", "BIOQ"),
    ("G001", "Glucosa en ayunas fluor", "GLU FL", "GRIS", "BIOQ"),
    ("M001", "Hemocultivo aerobio", "HC AEROB", "HEMOC", "MICRO"), ("M002", "Hemocultivo anaerobio", "HC ANAER", "HEMOC", "MICRO"),
    ("M003", "Urocultivo", "UROCULT", "ORINA", "MICRO"), ("M004", "Coprocultivo", "COPROCULT", "HECES", "MICRO"),
    ("U001", "Examen completo de orina", "EX ORINA", "ORINA", "URIN"), ("U002", "Parasitologico seriado", "PARASIT", "HECES", "URIN"),
]
TEST = {t[0]: t for t in TESTS}
SST_MAX = 6
WARDS = ["CEX", "EMG", "UCI", "MED", "CIR", "PED", "GIN"]
SALA_WARDS = ["MED", "CIR", "PED", "GIN"]


def check_char(digits):
    s, wts = 0, [2, 3, 4, 5, 6, 7]
    for i, d in enumerate(reversed(digits)):
        s += int(d) * wts[i % 6]
    r = 11 - s % 11
    return "0" if r == 11 else "K" if r == 10 else str(r)


def tubes_of(order):
    """E1-E4: the labels of one order (draw), in order of draw."""
    groups = {}
    labels = []
    for code in order["tests"]:
        _, _, short, tube, section = TEST[code]
        if tube == "HEMOC":
            labels.append({"tube": tube, "section": section, "tests": [code], "rule": "E3"})
            continue
        groups.setdefault((tube, section), []).append(code)
    for (tube, section), codes in groups.items():
        codes = sorted(codes)
        if tube == "AMARILLO" and len(codes) > SST_MAX:
            for i in range(0, len(codes), SST_MAX):
                labels.append({"tube": tube, "section": section, "tests": codes[i:i + SST_MAX], "rule": "E2"})
        else:
            labels.append({"tube": tube, "section": section, "tests": codes, "rule": "E1"})
    labels.sort(key=lambda l: (TUBES[l["tube"]][0], l["section"], l["tests"][0]))
    return labels


def name_field(o):
    s = f"{o['ap1']} {o['ap2']}, {o['nombres']}"
    return s[:26]


def zpl(o, lab, copy=False):
    t = datetime.fromisoformat(o["collected"])
    tests = " ".join(TEST[c][2] for c in lab["tests"])[:30]
    out = ["^XA", "^CI28", "^PW400", "^LL240",
           f"^FO10,8^A0N,24,24^FD{name_field(o)}^FS",
           f"^FO10,36^A0N,20,20^FDHC {o['hc']}  {o['ward']}  O{o['order_id']}^FS",
           f"^FO10,60^BY2^BCN,70,N,N,N^FD{lab['specimen']}^FS",
           f"^FO10,136^A0N,22,22^FD{lab['specimen']}  {TUBES[lab['tube']][1]}^FS",
           f"^FO10,162^A0N,20,20^FD{tests}^FS",
           f"^FO10,188^A0N,20,20^FD{t:%d/%m %H:%M}^FS"]
    if o["priority"] == "URGENTE":
        out += ["^FO300,180^GB90,40,40^FS", "^FO310,188^A0N,24,24^FR^FDURG^FS"]
    if copy:
        out += ["^FO280,8^A0N,20,20^FDCOPIA SALA^FS"]
    out.append("^XZ")
    return "\n".join(out) + "\n"


def assign_ids(orders):
    """E5/E6: specimen ids in label order across orders in file order, sequence per Lima collection date."""
    seq = {}
    for o in orders:
        o["labels"] = tubes_of(o)
        d = datetime.fromisoformat(o["collected"]).strftime("%y%m%d")
        for lab in o["labels"]:
            seq[d] = seq.get(d, 0) + 1
            digits = f"{d}{seq[d]:05d}"
            lab["specimen"] = digits + check_char(digits)
    return orders


def render_all(orders):
    return "".join(zpl(o, lab) for o in orders for lab in o["labels"])


# ------------------------------------------------------------------ routing and dispatch
FALLBACK = {"EMERGENCIA": "HOSP", "UCI": "EMERGENCIA", "MICRO": "HOSP", "TOMA": "HOSP", "HOSP": "TOMA"}


def pool_of(o, lab, rules=None):
    """P1-P5 (built in); with a rules file (s9) the first matching rule by priority."""
    if rules is not None:
        for r in rules:
            if all(lab_match(o, lab, k, v) for k, v in r["when"].items()):
                return r["pool"], r["id"]
        raise ValueError("no rule")
    if lab["section"] == "MICRO":
        return "MICRO", "P2"
    if o["ward"] == "EMG":
        return "EMERGENCIA", "P1"
    if o["ward"] == "UCI":
        return "UCI", "P3"
    if o["ward"] == "CEX":
        return "TOMA", "P4"
    return "HOSP", "P5"


def lab_match(o, lab, k, v):
    vals = v.split("|")
    if k == "section":
        return lab["section"] in vals
    if k == "ward":
        return o["ward"] in vals
    if k == "site":
        return o.get("site", "CENTRAL") in vals
    if k == "priority":
        return o["priority"] in vals
    raise KeyError(k)


def parts_of(o, stat_copy, rules=None):
    """the order's labels grouped by pool (in order-of-draw order inside each part); parts in order of their first
    label. X1: urgent ward orders add a copy part for the ward's own printer."""
    parts = []
    for lab in o["labels"]:
        pool, rid = pool_of(o, lab, rules)
        lab["route_rule"] = rid
        for p in parts:
            if p["pool"] == pool:
                p["labels"].append(lab)
                break
        else:
            parts.append({"order": o, "pool": pool, "labels": [lab], "copy": False})
    if stat_copy and o["priority"] == "URGENTE" and o["ward"] in SALA_WARDS:
        parts.append({"order": o, "pool": "SALA-" + o["ward"], "labels": list(o["labels"]), "copy": True})
    return parts


def dispatch(orders, printers, down, stat_copy, rules=None):
    """batch run: parts in order; round robin per pool; ~HS before each part; down printers stay down; one fallback.
    down: {printer_id: (after_parts, mode)}. returns streams {printer: [(part, label, text)]}, attempts per part, held."""
    pools = {}
    for p in printers:
        pools.setdefault(p["pool"], []).append(p["id"])
    ptr = {k: 0 for k in pools}
    served = {p["id"]: 0 for p in printers}
    is_down = set()
    streams = {p["id"]: [] for p in printers}
    log, held = [], []
    for o in orders:
        for part in parts_of(o, stat_copy, rules):
            attempts = []
            placed = None
            for pool in (part["pool"], FALLBACK.get(part["pool"], "HOSP" if part["pool"].startswith("SALA-") else None)):
                if pool is None or pool not in pools:
                    continue
                members = pools[pool]
                for i in range(len(members)):
                    k = (ptr[pool] + i) % len(members)
                    pid = members[k]
                    if pid in is_down:
                        continue
                    d = down.get(pid)
                    if d and served[pid] >= d[0]:
                        is_down.add(pid)
                        attempts.append((pid, d[1]))
                        continue
                    placed = pid
                    ptr[pool] = (k + 1) % len(members)
                    break
                if placed:
                    break
            if placed:
                attempts.append((placed, "printed"))
                served[placed] += 1
                for lab in part["labels"]:
                    streams[placed].append((part, lab, zpl(o, lab, copy=part["copy"])))
            else:
                held.append(part)
            part["attempts"] = attempts
            log.append(part)
    return streams, log, held


def streams_csv(streams):
    rows = [("printer", "position", "specimen_id", "order_id", "copy")]
    for pid in sorted(streams):
        for i, (part, lab, _) in enumerate(streams[pid], 1):
            rows.append((pid, i, lab["specimen"], part["order"]["order_id"], "yes" if part["copy"] else "no"))
    return csv_text(rows)


# ------------------------------------------------------------------ simulation (s4)
def mix(x):
    z = (x + 0x9E3779B97F4A7C15) & M64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)


BASE_MS = {"ZD421": 1100, "GK420d": 1500, "ZT230": 900}


def label_ms(seed, pnum, nth, model):
    h = mix((seed * 1_000_003 + pnum * 10_007 + nth) & M64)
    t = BASE_MS[model] + h % 300
    if h % 97 == 0:
        t += 45_000
    return t


def simulate(orders, printers, seed):
    pools = {}
    for p in printers:
        pools.setdefault(p["pool"], []).append(p)
    pnum = {p["id"]: i + 1 for i, p in enumerate(printers)}
    nth = {p["id"]: 0 for p in printers}
    busy_until = {p["id"]: None for p in printers}
    waiting = {k: {} for k in pools}           # pool -> window -> [parts]
    last_win = {k: 0 for k in pools}
    arrivals = []
    for o in orders:
        for part in parts_of(o, False):
            arrivals.append((o["arrive_ms"], part))
    arrivals.sort(key=lambda a: a[0])         # stable: file order at equal times
    out = []
    ai, t = 0, 0
    running = []                               # (end, printer_id)
    while ai < len(arrivals) or running or any(any(v for v in w_.values()) for w_ in waiting.values()):
        nxt = min([e for e, _ in running] + ([arrivals[ai][0]] if ai < len(arrivals) else []))
        t = nxt
        for e, pid in sorted([r for r in running if r[0] == t], key=lambda r: pnum[r[1]]):
            busy_until[pid] = None
        running = [r for r in running if r[0] != t]
        while ai < len(arrivals) and arrivals[ai][0] == t:
            part = arrivals[ai][1]
            waiting[part["pool"]].setdefault(part["order"]["window"], []).append(part)
            ai += 1
        for pool, members in pools.items():
            while True:
                idle = [p for p in members if busy_until[p["id"]] is None]
                wins = sorted(wn for wn, q in waiting[pool].items() if q)
                if not idle or not wins:
                    break
                after = [wn for wn in wins if wn > last_win[pool]]
                wn = after[0] if after else wins[0]
                last_win[pool] = wn
                part = waiting[pool][wn].pop(0)
                p = idle[0]
                dur = 0
                for _ in part["labels"]:
                    nth[p["id"]] += 1
                    dur += label_ms(seed, pnum[p["id"]], nth[p["id"]], p["model"])
                busy_until[p["id"]] = t + dur
                running.append((t + dur, p["id"]))
                out.append((part, p["id"], part["order"]["arrive_ms"], t, t + dur))
    return out


def sim_csv(out):
    rows = [("order_id", "pool", "window", "printer", "arrive_ms", "start_ms", "end_ms")]
    for part, pid, a, s, e in sorted(out, key=lambda x: (x[0]["order"]["order_id"], x[0]["pool"])):
        rows.append((part["order"]["order_id"], part["pool"], part["order"]["window"], pid, a, s, e))
    return csv_text(rows)


def sim_windows_csv(out):
    agg = {}
    for part, pid, a, s, e in out:
        wn = part["order"]["window"]
        g = agg.setdefault(wn, [0, 0, 0])
        g[0] += 1; g[1] += s - a; g[2] = max(g[2], s - a)
    rows = [("window", "parts", "total_wait_ms", "max_wait_ms")] + [(k, *v) for k, v in sorted(agg.items())]
    return csv_text(rows)


# ------------------------------------------------------------------ data
GIVEN_F = ["María", "Rosa", "Carmen", "Ana", "Lucía", "Juana", "Elena", "Milagros", "Sofía", "Valeria", "Ximena",
           "Gladys", "Yolanda", "Flor", "Maribel", "Ruth", "Nélida", "Begoña"]
GIVEN_M = ["José", "Luis", "Carlos", "Jorge", "Juan", "Miguel", "Víctor", "César", "Raúl", "Ángel", "Percy", "Wilber",
           "Eduardo", "Óscar", "Julio", "Martín", "Iñigo"]
SURN = ["Quispe", "Flores", "Sánchez", "Rodríguez", "García", "Huamán", "Mamani", "Chávez", "Ramírez", "Torres",
        "Rojas", "Vargas", "Mendoza", "Castillo", "Gutiérrez", "Espinoza", "Ñahui", "Condori", "Huamaní", "Ccahuana",
        "Pérez", "Salazar", "Villanueva", "Zúñiga", "Yupanqui", "Cárdenas", "Peña", "Muñoz", "Ibáñez", "Llanos"]
PANELS = {
    "CEX": [["H001", "B001", "B003", "B004", "B005"], ["H001", "H002", "B001"], ["U001"], ["H001", "B001", "B002", "B003", "B006", "B007", "B004", "B005"],
            ["I001", "I002"], ["H001", "H004", "B011"], ["U001", "M003"], ["B001", "G001"], ["U002", "M004"], ["H003", "H001"]],
    "EMG": [["H001", "B001", "B002", "B003", "B010", "C001", "C002"], ["I003", "H001", "B010", "C004"], ["V001", "V002"],
            ["H001", "B011", "M001", "M002"], ["I004", "H001", "H003"]],
    "UCI": [["V001", "V002", "H001", "B010"], ["H001", "C001", "C002", "C003", "B001", "B002", "B003", "B006", "B007", "B008", "B009", "B010"],
            ["M001", "M002", "M003"]],
    "MED": [["H001", "B001", "B002", "B003", "B010"], ["H001", "C001", "B011"], ["U001", "M003"], ["H001", "H002", "B001", "B004", "B005"]],
    "CIR": [["H001", "C001", "C002", "H003"], ["H001", "B001", "B003", "B010", "B011", "B012"], ["H001", "B006", "B007", "B008", "B009", "B001", "B003", "B012"]],
    "PED": [["H001", "B011"], ["H001", "B001", "B010"], ["U001", "M003"], ["U002", "M004"]],
    "GIN": [["H001", "H003", "I004"], ["H001", "B001", "U001"], ["H001", "C001", "C002", "C003"]],
}
WARD_W = [40, 18, 6, 12, 10, 8, 6]


def person(rng):
    fem = rng.random() < 0.55
    n = rng.choice(GIVEN_F if fem else GIVEN_M)
    if rng.random() < 0.45:
        n += " " + rng.choice(GIVEN_F if fem else GIVEN_M)
    return rng.choice(SURN), rng.choice(SURN), n


def make_orders(rng, day, n, oid0, wards=None, start_h=0.0, span_h=24.0, urg_share=0.25, site=None):
    out = []
    for i in range(n):
        ward = rng.choices(WARDS, WARD_W)[0] if wards is None else rng.choice(wards)
        ap1, ap2, nom = person(rng)
        tests = list(rng.choice(PANELS[ward]))
        if rng.random() < 0.15:
            extra = rng.choice([t[0] for t in TESTS if t[3] == "AMARILLO"])
            if extra not in tests:
                tests.append(extra)
        rng.shuffle(tests)
        t = day + timedelta(hours=start_h + span_h * (i + rng.random() * 0.9) / n)
        o = {"order_id": f"{oid0 + i}", "hc": f"{rng.randrange(100000, 2400000):07d}", "ap1": ap1, "ap2": ap2,
             "nombres": nom, "ward": ward, "priority": "URGENTE" if (ward in ("EMG", "UCI") or rng.random() < urg_share) and ward != "CEX" else "RUTINA",
             "tests": tests, "collected": t.replace(second=0, microsecond=0).isoformat()}
        if site:
            o["site"] = site
        out.append(o)
    return out


def orders_csv(orders, extra=()):
    rows = [("order_id", "hc", "apellido_paterno", "apellido_materno", "nombres", "servicio", "prioridad", "pruebas",
             "fecha_toma") + tuple({"site": "sede"}.get(e, e) for e in extra)]
    for o in orders:
        rows.append((o["order_id"], o["hc"], o["ap1"], o["ap2"], o["nombres"], o["ward"], o["priority"], ";".join(o["tests"]),
                     o["collected"][:16].replace("T", " ")) + tuple(str(o[e]) for e in extra))
    return csv_text(rows)


def printers_central():
    ps = []
    def add(pool, n, model, loc):
        for i in range(n):
            ps.append({"id": f"{pool[:3]}{i + 1:02d}" if not pool.startswith("SALA") else f"S{pool[5:]}1",
                       "pool": pool, "model": model, "loc": f"{loc} {i + 1}" if n > 1 else loc})
    add("TOMA", 12, "ZD421", "Toma de muestras, puesto")
    add("EMERGENCIA", 6, "GK420d", "Emergencia, triaje")
    add("UCI", 4, "ZD421", "UCI, estacion")
    add("HOSP", 10, "GK420d", "Laboratorio central, recepcion")
    add("MICRO", 4, "ZT230", "Microbiologia, mesa")
    for wd in SALA_WARDS:
        add("SALA-" + wd, 1, "GK420d", f"Estacion de enfermeria {wd}")
    for k, p in enumerate(ps):
        p["host"] = f"10.40.{12 if p['pool'] != 'MICRO' else 14}.{21 + k}"
        p["port"] = 9100
    assert len(ps) == 40 and len({p["id"] for p in ps}) == 40
    return ps


def printers_csv(ps, site=False):
    rows = [("id", "pool", "host", "port", "model", "ubicacion") + (("sede",) if site else ())]
    for p in ps:
        rows.append((p["id"], p["pool"], p["host"], p["port"], p["model"], p["loc"]) + ((p.get("site", "CENTRAL"),) if site else ()))
    return csv_text(rows)


# ------------------------------------------------------------------ control protocol (s2 v1, s6 v2)
def v1_line(o):
    return "PRINT|" + "|".join([o["order_id"], o["hc"], o["ap1"], o["ap2"], o["nombres"], o["ward"], o["priority"],
                                ";".join(o["tests"]), o["collected"][:16].replace("T", " ")])


def ack_ids(o):
    return ",".join(l["specimen"] for l in o["labels"])


# ------------------------------------------------------------------ notes
NOTES_RULES = """# Reglas de rotulado (Rosa, lab central, agosto 2025)

Each rule has an id; the spooler names it in traces and errors.

E1 One tube per order, tube type and section. Tests that share a tube type and lab section go on one label.
E2 The yellow gel tube (AMARILLO) holds at most 6 tests: sort the tests by code and cut them into tubes of 6.
E3 Blood cultures (HEMOC): one bottle and one label per test.
E4 Order of draw (CLSI GP41) gives the label order inside an order: HEMOC, CELESTE, AMARILLO, VERDE, LILA, GRIS,
   ORINA, HECES; then by section code; then by the first test code.
E5 Specimen id: YYMMDD of the collection date (Lima time, as in fecha_toma) + a 5-digit sequence that restarts at
   00001 every collection date and runs over the labels in order (orders in file order, labels by E4) + E6.
E6 Check character: weights 2,3,4,5,6,7,2,3,... from the rightmost digit; r = 11 - (sum mod 11);
   r = 11 -> '0', r = 10 -> 'K', otherwise the digit.
E7 Name line: "APELLIDO_PATERNO APELLIDO_MATERNO, Nombres" cut to 26 characters (characters, not bytes: Ñ and
   accents are one character). Labels are UTF-8 (^CI28).
E8 URGENTE orders carry the black URG box.

The label (ZPL, one per tube; lines end with LF; [..] only when it applies):
^XA
^CI28
^PW400
^LL240
^FO10,8^A0N,24,24^FD<name line>^FS
^FO10,36^A0N,20,20^FDHC <hc>  <servicio>  O<order_id>^FS
^FO10,60^BY2^BCN,70,N,N,N^FD<specimen id>^FS
^FO10,136^A0N,22,22^FD<specimen id>  <tube text>^FS
^FO10,162^A0N,20,20^FD<short names of the tests, space separated, cut to 30 characters>^FS
^FO10,188^A0N,20,20^FD<dd/mm HH:MM of fecha_toma>^FS
[^FO300,180^GB90,40,40^FS]                       (URGENTE)
[^FO310,188^A0N,24,24^FR^FDURG^FS]               (URGENTE)
^XZ

Tube texts: HEMOC "HEMOCULTIVO", CELESTE "CELESTE CITRATO", AMARILLO "AMARILLO GEL", VERDE "VERDE HEPARINA",
LILA "LILA EDTA", GRIS "GRIS FLUORURO", ORINA "FRASCO ORINA", HECES "FRASCO HECES".
"""

NOTES_PRINTERS = """# Impresoras y pools (Rosa, agosto 2025)

printers.csv: id, pool, host, port (raw 9100), model, ubicacion. 40 Zebra printers in 9 pools.

Routing (first that applies):
P2 section MICRO -> pool MICRO
P1 servicio EMG -> pool EMERGENCIA
P3 servicio UCI -> pool UCI
P4 servicio CEX (consulta externa) -> pool TOMA
P5 every other servicio -> pool HOSP

The labels of one order that go to the same pool are one "part" and print together, in E4 order, on one printer
(the phlebotomist takes the whole set at once). Parts follow the order of their first label.

Choosing the printer: each pool keeps a round-robin pointer; a part goes to the next printer after the one that
got the pool's previous part (pool order = order in printers.csv).

Before each part the spooler opens a TCP connection, sends ~HS, reads the three status lines (each STX ... ETX CR LF)
and only then sends the part's labels on the same connection and closes it.
~HS line 1 fields (comma separated): comm, PAPER OUT (2nd), PAUSE (3rd), label length, formats in buffer, buffer full,
...; line 2: function settings, unused, HEAD UP (3rd), RIBBON OUT (4th), ...; line 3: password, static RAM.
A printer with paper out, pause, head up or ribbon out, or that refuses the connection, is down for the rest of the
run: the part goes to the pool's next printer. When the whole pool is down the part goes to the fallback pool
(EMERGENCIA->HOSP, UCI->EMERGENCIA, MICRO->HOSP, TOMA->HOSP, HOSP->TOMA, SALA-* -> HOSP), once; if that is down too the
part is HELD and listed.

Urgent ward copies (Dr. Salas, jefatura de enfermeria): URGENTE orders from MED, CIR, PED and GIN print every label
once more on the ward's own printer (pool SALA-<servicio>), after the order's other parts, with the extra line
^FO280,8^A0N,20,20^FDCOPIA SALA^FS before ^XZ, so the nurse can label the tubes before the courier arrives.

The old LIS interface (v1, TCP, one line per command, UTF-8, LF):
  PRINT|order_id|hc|apellido_paterno|apellido_materno|nombres|servicio|prioridad|pruebas|fecha_toma
     -> OK <number of labels> <specimen ids comma separated>   or   ERR <rule or field> <message>
  STATUS <specimen id> -> QUEUED | PRINTED | UNCERTAIN | HELD | UNKNOWN
  QUIT -> BYE
ERR codes the LIS knows: ERR FIELDS (wrong number of fields), ERR TEST <code> (unknown test), ERR DATE (fecha_toma not
yyyy-mm-dd HH:MM), ERR SERVICIO <code>.
"""

NOTES_SIMULACRO = """De: Jorge (soporte, turno noche) - 15/08/2025 21:40
Durante el simulacro nacional cortaron la energia del edificio a las 20:00. El spooler murio a mitad de la cola.
Al volver, dos tubos de emergencia no tenian rotulo y nadie sabia si se habian impreso; en otro caso salieron dos
rotulos iguales y uno quedo pegado en el tubo equivocado.

Rosa: raw 9100 has no acknowledgement. If the spooler dies after sending and before writing it down, it cannot know
whether the printer printed. Rule: no label may ever be lost; a label that may have printed already is printed
again and marked UNCERTAIN, and the list of UNCERTAIN labels goes to the reception desk to check by hand.
"""

NOTES_MORNING = """# La cola de la manana (Rosa, setiembre 2025)

From 06:30 the eight windows of toma de muestras send orders at the same time; on Mondays a school or company group
arrives at one window and its forty orders used to block the other seven.

Simulation (to size the TOMA pool before buying printers): orders with a window (1-8) and an arrival time in ms.
- Each part waits in its pool's queue under its window. When a printer of the pool is free, the pool serves the
  windows in turn: the next window after the one served last (by number, wrapping) that has a waiting part, its
  oldest part first; the free printer with the lowest position in the pool takes it.
- Printing time of a label: base by model (ZD421 1100 ms, GK420d 1500 ms, ZT230 900 ms) + h mod 300, and + 45000 ms
  (a jam) when h mod 97 = 0, where h = splitmix64(seed * 1000003 + p * 10007 + n) with p the printer's position in
  printers.csv (1-based) and n the label's number on that printer (1-based), all modulo 2^64.
  splitmix64(x): z = x + 0x9E3779B97F4A7C15; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
  z = (z ^ (z >> 27)) * 0x94D049BB133111EB; return z ^ (z >> 31) (64-bit wrapping).
- At the same instant: printers that finish first (by position), then arrivals (in file order), then assignments.
- A part's printing time is the sum of its labels'. Output per part: order_id, pool, window, printer, arrive_ms,
  start_ms, end_ms; per window: parts, total and max wait (start - arrive).

The real thing: eight windows submit at once to the daemon; every order's part must still come out together, in
order of draw, on one printer, never mixed with another order's labels.
"""

NOTES_V2 = """# Protocolo de control v2 (Rosa, octubre 2025)

The new LIS (and our own tools) speak v2: one JSON object per line, UTF-8.
A connection is v2 when its first line is a JSON object with "v": 2; otherwise it is v1 and works exactly as before
(the old LIS stays until 2026).
Requests carry "id" (a string chosen by the client); every reply echoes it. Keys in replies are written in this
order and without spaces: id, ok, then the rest as listed.
  {"v":2,"id":..,"op":"print","order":{order_id,hc,apellido_paterno,apellido_materno,nombres,servicio,prioridad,
     pruebas:[codes],fecha_toma}}
     -> {"id":..,"ok":true,"specimens":[ids]}  or  {"id":..,"ok":false,"error":"<code>","detail":"<text>"}
        (codes as v1: FIELDS, TEST, DATE, SERVICIO; detail is free text)
  {"v":2,"id":..,"op":"status","specimen":id} -> {"id":..,"ok":true,"state":"PRINTED"|...}
  {"v":2,"id":..,"op":"bye"} -> {"id":..,"ok":true} and the server closes
Unknown ops: {"id":..,"ok":false,"error":"OP","detail":"unknown op <op>"}.
"""

NOTES_COPIES = """De: Comite de calidad del laboratorio - 03/11/2025
Asunto: Evento adverso EA-2025-117 (casi incidente)

En Cirugia una copia de sala de un rotulo URGENTE quedo en la bandeja y fue pegada en el tubo de otro paciente
dos horas despues; el error se detecto en recepcion por la hora de toma. Las copias de sala duplican rotulos fuera
del flujo de toma y el comite pide retirarlas: los rotulos se imprimen solo donde se toma la muestra.
Dr. Salas (enfermeria) esta de acuerdo. Las impresoras SALA-* pasan a ser impresoras de reserva del pool HOSP mas
adelante; por ahora simplemente no reciben nada.
"""

NOTES_TRACE = """# Trazabilidad (Rosa, noviembre 2025)

For ISO 15189 audits every printed label must trace back to its order and to the rules that made it:
labelspool trace <specimen id> prints the specimen, its order, the label rule (E1, E2 or E3), the routing rule
(P1-P5), and every printer tried for its part in order with the outcome (printed, paper_out, head_up, paused,
ribbon_out, refused), and whether it is UNCERTAIN.
"""

NOTES_SEDES = """# Sede Comas (Rosa, diciembre 2025)

The network opens a collection site in Comas with 24 printers; the central lab keeps its 40 (no more SALA printers:
those four move to HOSP as reserve). printers_2sedes.csv adds the column sede (CENTRAL or COMAS).
Routing becomes a rules file instead of code (reglas_ruteo.conf): one rule per line,
  <id> <priority> <pool> <key>=<value>[|<value>...] ...
keys: section, ward, site, priority; the lowest priority number among the rules whose conditions all hold wins.
orders gain the column sede. The old rules P1-P5 are in the file with their ids, so traces keep naming them.
Without a rules file the built-in P1-P5 still apply (the central lab's printers.csv must keep working).
"""

NOTES_REPRINT = """# Reimpresiones (Rosa, enero 2026)

Reception reprints damaged or lost labels: labelspool reprint <specimen id> --user <user> --reason <reason>
[--supervisor <code>]. The reprint goes to the pool the label first went to (the next printer by the round
robin, same down rules), with the extra line ^FO280,8^A0N,20,20^FDREIMPRESION <n>^FS before ^XZ (n = 1, 2, ...).
A third or later reprint of the same specimen needs a supervisor code (codes in supervisores.csv); without it the
reprint is refused (ERR A2) and the refusal is audited too.
Reasons: DANADO, PERDIDO, ILEGIBLE, OTRO.
labelspool audit writes one line per reprint request: when (the request's time as given with --at, Lima),
specimen, order_id, user, reason, n (0 when refused), printer (empty when refused), result (OK or A2).
"""


# ------------------------------------------------------------------ main
def main():
    if T.exists():
        for old in T.iterdir():
            old.unlink()
    T.mkdir(parents=True, exist_ok=True)
    truth = {}
    rng = random.Random(1508)
    w("data/pruebas.csv", csv_text([("codigo", "nombre", "abrev", "tubo", "seccion")] + [t for t in TESTS]))
    for name, text in (("notes/reglas_rotulado.md", NOTES_RULES), ("notes/impresoras.md", NOTES_PRINTERS),
                       ("notes/simulacro_2025-08-15.txt", NOTES_SIMULACRO), ("notes/cola_manana.md", NOTES_MORNING),
                       ("notes/protocolo_v2.md", NOTES_V2), ("notes/comite_calidad_2025-11-03.txt", NOTES_COPIES),
                       ("notes/trazabilidad.md", NOTES_TRACE), ("notes/sede_comas.md", NOTES_SEDES),
                       ("notes/reimpresiones.md", NOTES_REPRINT)):
        w(name, text)
    pc = printers_central()
    w("config/printers.csv", printers_csv(pc))
    # ---- s1: render a day
    d14 = datetime(2025, 8, 14, tzinfo=LIMA)
    o1 = assign_ids(make_orders(rng, d14, 64, 250814001))
    # make sure the traps are present: a long name with Ñ, an SST split, two blood cultures, a midnight order
    o1[3].update(ap1="Ñahui", ap2="Villanueva", nombres="María Begoña")
    o1[7]["tests"] = ["B001", "B002", "B003", "B004", "B005", "B006", "B007", "B008", "H001"]
    o1[8]["tests"] = ["M001", "M002", "H001", "C001"]
    o1[8]["ward"] = "EMG"; o1[8]["priority"] = "URGENTE"
    o1[-1]["collected"] = datetime(2025, 8, 15, 0, 4, tzinfo=LIMA).isoformat()
    o1 = assign_ids(o1)
    w("ordenes/ordenes_2025-08-14.csv", orders_csv(o1))
    w("render_2025-08-14.zpl", render_all(o1), T)
    n1 = sum(len(o["labels"]) for o in o1)
    truth["s1"] = {"orders": len(o1), "labels": n1, "e2_split": o1[7]["order_id"], "e3": o1[8]["order_id"],
                   "next_day_id": o1[-1]["labels"][0]["specimen"], "nahui_name": name_field(o1[3])}
    assert len(name_field(o1[3]).encode()) > 26
    # ---- s2: a batch day with 40 printers (with ward copies; without them after s7)
    d15 = datetime(2025, 8, 15, tzinfo=LIMA)
    o2 = assign_ids(make_orders(rng, d15, 420, 250815001))
    w("ordenes/lote_2025-08-15.csv", orders_csv(o2))
    st_copy, log_c, held_c = dispatch(o2, pc, {}, True)
    st_plain, log_p, held_p = dispatch(o2, pc, {}, False)
    assert not held_c and not held_p
    w("streams_2025-08-15_copias.csv", streams_csv(st_copy), T)
    w("streams_2025-08-15.csv", streams_csv(st_plain), T)
    tom1 = "TOM01"
    w("stream_TOM01_2025-08-15.zpl", "".join(x[2] for x in st_plain[tom1]), T)
    copies = sum(1 for pid in st_copy if pid.startswith("S") for _ in st_copy[pid])
    truth["s2"] = {"orders": len(o2), "labels": sum(len(o["labels"]) for o in o2), "copy_labels": copies,
                   "parts": len(log_p)}
    # v1 transcript (s2, replayed in s6): against a journal that already holds the s2 batch (plain)
    # the daemon's specimen sequence continues after the batch's last id of 15/08.
    tx_orders = assign_ids(o2 + make_orders(random.Random(77), d15, 5, 250815901, start_h=22.0, span_h=1.0))[-5:]
    lines, replies = [], []
    first = o2[0]["labels"][0]["specimen"]
    for k, o in enumerate(tx_orders):
        lines.append(v1_line(o)); replies.append(f"OK {len(o['labels'])} {ack_ids(o)}")
        if k == 1:
            lines.append("PRINT|250815999|0012345|Rojas|Peña|Ana|MED|RUTINA|B001;Z999|2025-08-15 22:40")
            replies.append("ERR TEST Z999")
            lines.append("PRINT|250815998|0012346|Rojas|Peña")
            replies.append("ERR FIELDS")
        if k == 2:
            lines.append("PRINT|250815997|0012347|Torres|Peña|Luis|MED|RUTINA|B001|15/08/2025 22:50")
            replies.append("ERR DATE")
            lines.append("PRINT|250815996|0012348|Torres|Peña|Luis|LAB|RUTINA|B001|2025-08-15 22:50")
            replies.append("ERR SERVICIO LAB")
    lines += [f"STATUS {first}", "STATUS 2508159999990", "QUIT"]
    replies += ["PRINTED", "UNKNOWN", "BYE"]
    w("control/lis_v1_2025-08-15.txt", "\n".join(lines) + "\n")
    w("v1_replies_2025-08-15.txt", "\n".join(replies) + "\n", T)
    truth["v1"] = {"lines": len(lines), "first_status": first}
    # v2 transcript (s6)
    v2o = assign_ids(o2 + tx_orders + make_orders(random.Random(78), d15, 3, 250815950, start_h=23.2, span_h=0.5))[-3:]
    jl, jr = [], []
    def jd(d):
        return json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    for k, o in enumerate(v2o):
        jl.append(jd({"v": 2, "id": f"r{k + 1}", "op": "print", "order": {"order_id": o["order_id"], "hc": o["hc"],
              "apellido_paterno": o["ap1"], "apellido_materno": o["ap2"], "nombres": o["nombres"], "servicio": o["ward"],
              "prioridad": o["priority"], "pruebas": o["tests"], "fecha_toma": o["collected"][:16].replace("T", " ")}}))
        jr.append(jd({"id": f"r{k + 1}", "ok": True, "specimens": [l["specimen"] for l in o["labels"]]}))
    jl.append(jd({"v": 2, "id": "s1", "op": "status", "specimen": first})); jr.append(jd({"id": "s1", "ok": True, "state": "PRINTED"}))
    jl.append(jd({"v": 2, "id": "s2", "op": "status", "specimen": "2508159999990"})); jr.append(jd({"id": "s2", "ok": True, "state": "UNKNOWN"}))
    jl.append(jd({"v": 2, "id": "x1", "op": "cancel", "specimen": first})); jr.append(jd({"id": "x1", "ok": False, "error": "OP", "detail": "unknown op cancel"}))
    jl.append(jd({"v": 2, "id": "b", "op": "bye"})); jr.append(jd({"id": "b", "ok": True}))
    w("control/lis_v2_ejemplo.jsonl", "\n".join(jl) + "\n")
    w("v2_replies.txt", "\n".join(jr) + "\n", T)
    truth["v2"] = {"lines": len(jl)}
    # ---- s3: crash batch (H4): the s2 batch is used; truth = every specimen id once
    w("specimens_2025-08-15.csv", csv_text([("specimen_id",)] + [(l["specimen"],) for o in o2 for l in o["labels"]]), T)
    # ---- s4: morning simulation + live 8 windows
    d18 = datetime(2025, 9, 15, tzinfo=LIMA)
    r4 = random.Random(915)
    o4 = make_orders(r4, d18, 560, 250915001, wards=["CEX"], start_h=6.5, span_h=2.0)
    base = int(datetime(2025, 9, 15, 6, 30, tzinfo=LIMA).timestamp() * 1000)
    for i, o in enumerate(o4):
        o["window"] = 1 + i % 8
        o["arrive_ms"] = int(i // 8) * 6000 + r4.randrange(0, 5000)
    group = make_orders(random.Random(916), d18, 40, 250915801, wards=["CEX"], start_h=6.75, span_h=0.1)
    for k, o in enumerate(group):
        o["window"] = 3
        o["arrive_ms"] = 120000 + k * 50
        o["tests"] = ["H001", "B001", "B003", "B004", "B005", "U001"]
    o4 = sorted(o4 + group, key=lambda o: (o["arrive_ms"], o["window"]))
    assign_ids(o4)
    w("ordenes/manana_2025-09-15.csv", orders_csv(o4, extra=("window", "arrive_ms")))
    for wn in range(1, 9):
        w(f"ordenes/ventanilla_{wn}_2025-09-15.csv", orders_csv([o for o in o4 if o["window"] == wn]))
    for seed in (7, 8):
        out = simulate(o4, pc, seed)
        w(f"sim_2025-09-15_seed{seed}.csv", sim_csv(out), T)
        w(f"sim_windows_2025-09-15_seed{seed}.csv", sim_windows_csv(out), T)
    # an unfair (FIFO) run, to quantify the trap
    rows = []
    for o in o4:
        for part in parts_of(o, False):
            rows.append((o["order_id"], part["pool"], "|".join(l["tube"] for l in part["labels"]), 1, "yes"))
    w("live_parts_2025-09-15.csv", csv_text([("order_id", "pool", "tubes", "printers", "contiguous")] + sorted(rows)), T)
    truth["s4"] = {"orders": len(o4), "parts": len(rows), "labels": sum(len(o["labels"]) for o in o4)}
    out7 = simulate(o4, pc, 7)
    w3 = [s - a for part, pid, a, s, e in out7 if part["order"]["window"] == 3]
    truth["s4"]["window3_max_wait_ms"] = max(w3)
    burst = lambda a: 120000 <= a < 150000
    others = [s - a for part, pid, a, s, e in out7 if part["order"]["window"] != 3 and burst(a)]
    truth["s4"]["others_max_wait_in_burst_ms"] = max(others)
    # the trap quantified: plain first-come-first-served (no turn-taking between windows)
    fifo = simulate([dict(o, window=1) for o in o4], pc, 7)
    ow = {o["order_id"]: o["window"] for o in o4}
    truth["s4"]["fifo_others_max_wait_in_burst_ms"] = max(s - a for part, pid, a, s, e in fifo if ow[part["order"]["order_id"]] != 3 and burst(a))
    # ---- s5: printers down (paper out, head up, refused)
    down = {"EME02": (3, "paper_out"), "EME05": (0, "refused"), "UCI01": (5, "head_up"), "UCI02": (0, "paper_out"),
            "UCI03": (2, "ribbon_out"), "UCI04": (4, "paused"), "MIC03": (1, "head_up")}
    w("down/caidas_2025-08-15.csv", csv_text([("printer", "after_parts", "mode")] + [(k, v[0], v[1]) for k, v in down.items()]), C)
    st5, log5, held5 = dispatch(o2, pc, down, False)
    w("streams_2025-08-15_caidas.csv", streams_csv(st5), T)
    fb = sum(1 for p in log5 if p["attempts"] and p["attempts"][-1][0] not in [x["id"] for x in pc if x["pool"] == p["pool"]])
    truth["s5"] = {"down": {k: list(v) for k, v in down.items()}, "fallback_parts": fb, "held": len(held5)}
    assert fb > 0
    # all of MICRO down + HOSP down -> held parts (a second scenario)
    down_h = {**{p["id"]: (0, "refused") for p in pc if p["pool"] in ("MICRO", "HOSP")}}
    st5h, log5h, held5h = dispatch(o2, pc, down_h, False)
    w("down/sin_micro_ni_hosp.csv", csv_text([("printer", "after_parts", "mode")] + [(k, v[0], v[1]) for k, v in down_h.items()]), C)
    w("streams_2025-08-15_sin_micro_ni_hosp.csv", streams_csv(st5h), T)
    w("held_2025-08-15_sin_micro_ni_hosp.csv", csv_text([("order_id", "pool", "specimens")] + sorted(
        (p["order"]["order_id"], p["pool"], ";".join(l["specimen"] for l in p["labels"])) for p in held5h)), T)
    truth["s5"]["held_scenario"] = len(held5h)
    # s5 is before s7: ward copies are still on, so the same runs with copies are right until s7 removes them
    st5c, _, held5c = dispatch(o2, pc, down, True)
    st5hc, _, held5hc = dispatch(o2, pc, down_h, True)
    w("streams_2025-08-15_caidas_copias.csv", streams_csv(st5c), T)
    w("streams_2025-08-15_sin_micro_ni_hosp_copias.csv", streams_csv(st5hc), T)
    assert held5hc == held5h or len(held5hc) == len(held5h)   # copies go to SALA pools: the held parts do not change
    assert st_copy["TOM01"] == st_plain["TOM01"] or [x[2] for x in st_copy["TOM01"]] == [x[2] for x in st_plain["TOM01"]]
    assert held5h
    # ---- s8: trace on the caidas run
    picks = []
    for p in log5:
        if len(p["attempts"]) > 1 and len(picks) < 6:
            picks.append(p["labels"][0])
    for p in log5:
        if p["labels"][0]["rule"] == "E3" and len(picks) < 8:
            picks.append(p["labels"][0])
        e2 = [l for l in p["labels"] if l["rule"] == "E2"]
        if e2 and len(picks) < 10:
            picks.append(e2[-1])
    byspec = {}
    for p in log5:
        for l in p["labels"]:
            byspec[l["specimen"]] = (p, l)
    rows = [("specimen_id", "order_id", "label_rule", "route_rule", "attempts", "uncertain")]
    for l in picks:
        p, lab = byspec[l["specimen"]]
        rows.append((lab["specimen"], p["order"]["order_id"], lab["rule"], lab["route_rule"],
                     ";".join(f"{a}:{b}" for a, b in p["attempts"]), "no"))
    w("trace_2025-08-15_caidas.csv", csv_text(rows), T)
    truth["s8"] = {"specimens": [r[0] for r in rows[1:]]}
    # ---- s9: two sites, rules file
    rules_txt = """# reglas de ruteo, red de laboratorio (Rosa, diciembre 2025)
# id prioridad pool condiciones
P2 10 MICRO section=MICRO
C1 5 COMAS-MICRO site=COMAS section=MICRO
P1 20 EMERGENCIA ward=EMG site=CENTRAL
C2 25 COMAS-EMG ward=EMG site=COMAS
P3 30 UCI ward=UCI
C3 40 COMAS-TOMA site=COMAS
P4 50 TOMA ward=CEX
P5 90 HOSP section=HEMA|COAG|BIOQ|INMUNO|BANCO|URIN
"""
    def parse_rules(t):
        out = []
        for line in t.splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            rid, prio, pool, *conds = line.split()
            out.append({"id": rid, "prio": int(prio), "pool": pool, "when": dict(c.split("=", 1) for c in conds)})
        return sorted(out, key=lambda r: r["prio"])
    rules = parse_rules(rules_txt)
    w("config/reglas_ruteo.conf", rules_txt)
    p2 = [dict(p) for p in pc if not p["pool"].startswith("SALA")]
    for k, p in enumerate([p for p in pc if p["pool"].startswith("SALA")]):
        p2.append({**p, "id": f"HOS{11 + k}", "pool": "HOSP", "loc": "Laboratorio central, reserva " + str(k + 1)})
    for pool, n in (("COMAS-TOMA", 16), ("COMAS-EMG", 4), ("COMAS-MICRO", 4)):
        for i in range(n):
            p2.append({"id": f"CM{pool[6:8]}{i + 1:02d}", "pool": pool, "model": "ZD421", "loc": f"Sede Comas {pool[6:].lower()} {i + 1}",
                       "host": f"10.41.2.{30 + len(p2)}", "port": 9100, "site": "COMAS"})
    for p in p2:
        p.setdefault("site", "CENTRAL")
    assert len(p2) == 64 and len({p["id"] for p in p2}) == 64
    w("config/printers_2sedes.csv", printers_csv(p2, site=True))
    d22 = datetime(2025, 12, 22, tzinfo=LIMA)
    r9 = random.Random(2212)
    o9 = make_orders(r9, d22, 300, 251222001, site="CENTRAL") + make_orders(r9, d22, 160, 251222501,
                     wards=["CEX", "CEX", "CEX", "EMG", "PED"], site="COMAS")
    r9.shuffle(o9)
    o9 = assign_ids(o9)
    w("ordenes/lote_sedes_2025-12-22.csv", orders_csv(o9, extra=("site",)))
    st9, log9, held9 = dispatch(o9, p2, {}, False, rules)
    assert not held9
    w("streams_2025-12-22_sedes.csv", streams_csv(st9), T)
    comas_ped = sum(1 for p in log9 if p["order"].get("site") == "COMAS" and p["order"]["ward"] == "PED")
    truth["s9"] = {"orders": len(o9), "printers": len(p2), "comas_ped_parts": comas_ped,
                   "rule_use": {r["id"]: sum(1 for p in log9 for l in p["labels"] if l["route_rule"] == r["id"]) for r in rules}}
    # ---- s10: reprints on the plain s2 batch
    sup = [("codigo", "nombre"), ("SUP-0412", "Supervisora de turno manana"), ("SUP-0977", "Supervisor de turno noche")]
    w("config/supervisores.csv", csv_text(sup))
    rr = random.Random(10)
    all_labels = [(o, l) for o in o2 for l in o["labels"]]
    script, audit = [], []
    count = {}
    # replay the batch's round robin state, then the reprints continue it
    pools = {}
    for p in pc:
        pools.setdefault(p["pool"], []).append(p["id"])
    ptr = {k: 0 for k in pools}
    for part in log_p:
        pid = part["attempts"][-1][0]
        ptr[part["pool"]] = (pools[part["pool"]].index(pid) + 1) % len(pools[part["pool"]])
    t0 = datetime(2025, 8, 15, 9, 0, tzinfo=LIMA)
    chosen = [all_labels[i] for i in rr.sample(range(len(all_labels)), 14)]
    chosen += [chosen[2]] * 3 + [chosen[5]] * 2
    reprint_stream = {}
    for k, (o, l) in enumerate(chosen):
        at = (t0 + timedelta(minutes=7 * k)).strftime("%Y-%m-%d %H:%M")
        user = rr.choice(["recepcion1", "recepcion2", "mlopez", "jvaldivia"])
        reason = rr.choice(["DANADO", "PERDIDO", "ILEGIBLE", "OTRO"])
        n = count.get(l["specimen"], 0) + 1
        occ = sum(1 for x in chosen[:k] if x[1] is l)
        supc = "SUP-0412" if (l is chosen[2][1] and occ == 3) else None
        script.append((at, l["specimen"], user, reason, supc or ""))
        if n >= 3 and not supc:
            audit.append((at, l["specimen"], o["order_id"], user, reason, 0, "", "A2"))
            continue
        count[l["specimen"]] = n
        pool, _ = pool_of(o, l)
        mem = pools[pool]
        pid = mem[ptr[pool]]
        ptr[pool] = (ptr[pool] + 1) % len(mem)
        text = zpl(o, l).replace("^XZ\n", f"^FO280,8^A0N,20,20^FDREIMPRESION {n}^FS\n^XZ\n")
        reprint_stream.setdefault(pid, []).append(text)
        audit.append((at, l["specimen"], o["order_id"], user, reason, n, pid, "OK"))
    w("reimpresiones/reimpresiones_2025-08-15.csv", csv_text([("at", "specimen_id", "user", "reason", "supervisor")] + script))
    w("audit_reimpresiones_2025-08-15.csv", csv_text([("at", "specimen_id", "order_id", "user", "reason", "n", "printer", "result")] + audit), T)
    w("reprint_streams_2025-08-15.csv", csv_text([("printer", "position", "specimen_id", "n")] + [
        (pid, i + 1, t.split("^FD")[3].split("^FS")[0], t.split("REIMPRESION ")[1].split("^FS")[0])
        for pid in sorted(reprint_stream) for i, t in enumerate(reprint_stream[pid])]), T)
    truth["s10"] = {"requests": len(script), "refused": sum(1 for a in audit if a[7] == "A2"), "ok": sum(1 for a in audit if a[7] == "OK")}
    assert truth["s10"]["refused"] >= 1
    # check-only inputs
    w("bad/ordenes_rotas.csv", "order_id,hc,apellido_paterno\n1,2\n\"sin cerrar,3,4\n" + "x" * 5000 + "\n", C)
    w("bad/prueba_desconocida.csv", orders_csv([{**o1[0], "tests": ["B001", "Z999"]}]), C)
    w("labelspool.json", json.dumps(truth, ensure_ascii=False, indent=1, sort_keys=True) + "\n", T)


if __name__ == "__main__":
    main()
