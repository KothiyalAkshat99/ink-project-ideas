#!/usr/bin/env python3
"""fieldlink asset generator (stdlib only, seeded, deterministic).

Writes Camila's trip folder `campana-otono-2026/` into samples/, the check-only inputs into check_inputs/ and the
answers into truth/truth.json. Run from the assets folder:   python3 -I gen/build.py

The world: an autumn 2026 freshwater-invertebrate survey of 40 streams in the Los Rios region (Chile), two crews,
two ODK Collect tablets, vials A-D per stream, a lab intake scan list, a Garmin waypoint file, a discard log.
Every number in truth/ comes from `resolve()` below, a reference implementation of the linking rules Camila
states in the idea file (exact labels, partial codes, clock-reset inference, resubmissions, missing/discarded,
Chile time, consent, review decisions, Darwin Core export).
"""
import json
import math
import os
import random
import re
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIP = os.path.join(ROOT, "samples", "campana-otono-2026")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
UTC = timezone.utc
SEED = 26033

# ------------------------------------------------------------------ time rules (stated in trip_notes.md)
# America/Santiago: summer time (-03:00) until 2026-04-05T03:00:00Z (Saturday 4 April 24:00 local -> 23:00),
# -04:00 from then on.
DST_END = int(datetime(2026, 4, 5, 3, 0, 0, tzinfo=UTC).timestamp())


def chile_off(t):
    return -3 * 3600 if t < DST_END else -4 * 3600


def utc(y, mo, d, h=0, mi=0, s=0):
    return int(datetime(y, mo, d, h, mi, s, tzinfo=UTC).timestamp())


def local_to_utc(y, mo, d, h, mi, s=0):
    """Chile civil time -> epoch (no ambiguous hours are used by the generator)."""
    guess = utc(y, mo, d, h, mi, s) + 3 * 3600
    return utc(y, mo, d, h, mi, s) - chile_off(guess)


def fmt_off(off):
    sign = "-" if off < 0 else "+"
    off = abs(off)
    return "%s%02d:%02d" % (sign, off // 3600, (off % 3600) // 60)


def stamp(t_ms, off):
    """ODK Collect style ISO stamp with millis and offset."""
    sec, ms = divmod(t_ms, 1000)
    d = datetime.fromtimestamp(sec + off, UTC)
    return d.strftime("%Y-%m-%dT%H:%M:%S") + ".%03d" % ms + fmt_off(off)


def chile_local(t):
    off = chile_off(t)
    return datetime.fromtimestamp(t + off, UTC).strftime("%Y-%m-%dT%H:%M:%S") + fmt_off(off)


def chile_date(t):
    return datetime.fromtimestamp(t + chile_off(t), UTC).strftime("%Y-%m-%d")


def wfile(path, text, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(text)


def csv_cell(v, sep=","):
    v = "" if v is None else str(v)
    if any(c in v for c in (sep, '"', "\n", "\r")):
        return '"' + v.replace('"', '""') + '"'
    return v


def csv_text(header, rows, sep=",", eol="\n"):
    out = [sep.join(csv_cell(h, sep) for h in header)]
    for r in rows:
        out.append(sep.join(csv_cell(r.get(h, ""), sep) for h in header))
    return eol.join(out) + eol


def haversine(lat1, lon1, lat2, lon2):
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def uuid4(rng):
    h = "%032x" % rng.getrandbits(128)
    h = h[:12] + "4" + h[13:16] + "89ab"[int(h[16], 16) % 4] + h[17:]
    return "uuid:%s-%s-%s-%s-%s" % (h[:8], h[8:12], h[12:16], h[16:20], h[20:])


# ------------------------------------------------------------------ the world
BASINS = {
    "CRU": ("río Cruces", (-39.58, -39.76), (-72.86, -73.06), "Mariquina"),
    "CAL": ("río Calle-Calle", (-39.76, -39.90), (-72.62, -72.95), "Valdivia"),
    "VAL": ("tributarios bajos del río Valdivia", (-39.86, -40.04), (-73.08, -73.32), "Corral"),
}
NUMS = {
    "CRU": [3, 5, 9, 12, 17, 21, 26, 33, 35, 40, 44, 48, 51, 57],
    "CAL": [2, 8, 11, 14, 18, 19, 23, 27, 29, 31, 38, 40, 46],
    "VAL": [6, 12, 15, 17, 20, 23, 30, 36, 41, 43, 47, 52, 55],
}
NAMES = ["Estero Pichoy", "Estero Cayumapu", "Estero Folilco", "Estero Quitaqui", "Estero Llancahue",
         "Estero Los Ulmos", "Estero Tralcao", "Estero El Tambo", "Estero Huellelhue", "Estero Las Ánimas",
         "Estero Santo Domingo", "Estero Collico", "Estero Cutipay", "Estero Lingue", "Estero Punucapa",
         "Estero Pishuinco", "Estero Lumaco", "Estero Chaihuín", "Estero La Leona", "Estero Catrico",
         "Estero Naguilán", "Estero Quinchilca", "Estero Antilhue", "Estero Huichahue", "Estero Las Lumas",
         "Estero Iñaque", "Estero Pelchuquín", "Estero Ciruelos", "Estero San Ramón", "Estero Putabla",
         "Estero Cudico", "Estero Paillaco", "Estero Riñihue Chico", "Estero Los Guindos", "Estero Mafil",
         "Estero Pufudi", "Estero Linguento", "Estero Rucaco", "Estero Calafquén Bajo", "Estero Quillalhue"]
NO_CONSENT = {"CAL-26-019": "no", "VAL-26-047": "no", "CRU-26-051": "pendiente"}
LAND = {"CAL-26-019": "privado (Fundo Las Quemas)", "VAL-26-047": "privado (Fundo Pilolcura)",
        "CRU-26-051": "privado (comunidad, acta pendiente)"}
TAXA = {"A": ("Ephemeroptera", "order"), "B": ("Plecoptera", "order"), "C": ("Trichoptera", "order"),
        "D": ("Aeglidae", "family")}

DAYS = [(2026, 3, 30), (2026, 3, 31), (2026, 4, 1), (2026, 4, 2), (2026, 4, 3), (2026, 4, 4), (2026, 4, 5),
        (2026, 4, 6)]
ITIN = {  # crew -> per day the streams in visiting order
    "A": [["CAL-26-011", "CRU-26-005", "CRU-26-003"], ["CAL-26-027", "CRU-26-017", "CRU-26-009"],
          ["CRU-26-012", "CRU-26-040"], ["CAL-26-008", "CAL-26-023", "CAL-26-018"], ["CRU-26-026", "CRU-26-033"],
          ["CRU-26-035", "CAL-26-029", "CAL-26-031"], ["CRU-26-048", "CRU-26-051"], ["CRU-26-057", "CAL-26-002"]],
    "B": [["VAL-26-020", "VAL-26-006"], ["VAL-26-030", "VAL-26-017", "CRU-26-044"],
          ["VAL-26-015", "VAL-26-012", "VAL-26-036"], ["VAL-26-023", "VAL-26-052"],
          ["CAL-26-014", "VAL-26-041", "CRU-26-021"], ["CAL-26-046", "VAL-26-055", "CAL-26-019"],
          ["VAL-26-043", "CAL-26-038"], ["CAL-26-040", "VAL-26-047"]],
}
NIGHT_D = {"CRU-26-009", "CRU-26-040", "CAL-26-018", "CRU-26-033", "CAL-26-031", "CRU-26-051", "CAL-26-002",
           "VAL-26-006", "CRU-26-044", "VAL-26-036", "VAL-26-052", "CRU-26-021", "CAL-26-019", "VAL-26-043",
           "CAL-26-038"}
NIGHT_AT = {"CAL-26-038": (23, 10)}            # local; everything else 21:00-22:40
PARTIAL = {"CRU-26-005-C", "VAL-26-020-C", "CRU-26-017-B", "VAL-26-017-B", "CRU-26-012-A", "VAL-26-012-A",
           "CAL-26-023-A", "CRU-26-040-C", "CRU-26-048-B", "CAL-26-038-A"}
LABEL_OVERRIDE = {"CAL-26-027-A": "CAL-26-027", "CRU-26-026-C": "ilegible", "CAL-26-018-C": "CAL-26-008-C",
                  "VAL-26-015-A": " val-26-015-a", "CRU-26-035-B": "Cru-26-035-B", "CAL-26-046-C": "cal-26-046-c "}
RESUB = {"CAL-26-008-B": (40, {"depth_cm": 53}, "corrige profundidad, era 53 no 35"),
         "VAL-26-030-A": (15, {"substrate": "grava"}, "sustrato corregido"),
         "CRU-26-021-C": (25, {"depth_cm": 28}, "reenvío: profundidad 28 cm")}
MISSING = {"CAL-26-029-B", "VAL-26-043-D"}
DISCARDED = {"CRU-26-033-A": "frasco quebrado al cruzar el estero", "VAL-26-006-C": "etanol derramado, muestra perdida"}
DISCARD_RETURNED = {"CAL-26-011-B": "tapa suelta, descartar"}
NOTELESS = {"VAL-26-047-C"}
GPX_SKIP = {"VAL-26-041", "VAL-26-015", "CAL-26-040"}
PICKERS = {"A": ["CR", "MV"], "B": ["JP", "FA"]}
RESET_BOOT = local_to_utc(2026, 4, 3, 7, 52)          # tablet B powered on after the flat battery
RESET_FIX = local_to_utc(2026, 4, 4, 20, 30)          # crew B set the date/time back by hand
RESET_ZERO = utc(2019, 1, 1, 3, 0, 0)                 # 2019-01-01T00:00:00-03:00
DEVICE = {"A": "collect:Hk2rTq9WbX4mZsLe", "B": "collect:p7VnC3dQaY8uJf2R"}
SUBMITTER = {"A": ("41", "tableta-A"), "B": ("42", "tableta-B")}
FORM_VERSION = "2026031801"


def streams(rng):
    out, placed = {}, []
    names = NAMES[:]
    rng.shuffle(names)
    i = 0
    for b in ("CRU", "CAL", "VAL"):
        _, (la0, la1), (lo0, lo1), comuna = BASINS[b]
        for n in NUMS[b]:
            while True:
                lat = round(rng.uniform(min(la0, la1), max(la0, la1)), 6)
                lon = round(rng.uniform(min(lo0, lo1), max(lo0, lo1)), 6)
                if all(haversine(lat, lon, a, o) > 2500 for a, o in placed):
                    break
            placed.append((lat, lon))
            code = "%s-26-%03d" % (b, n)
            out[code] = {"code": code, "name": names[i], "basin": BASINS[b][0], "lat": lat, "lon": lon,
                         "comuna": comuna, "tenure": LAND.get(code, "fiscal / camino público"),
                         "consent": NO_CONSENT.get(code, "si")}
            i += 1
    return out


def jitter_point(rng, lat, lon, max_m):
    r = rng.uniform(3, max_m)
    a = rng.uniform(0, 2 * math.pi)
    return (round(lat + r * math.cos(a) / 111320.0, 7),
            round(lon + r * math.sin(a) / (111320.0 * math.cos(math.radians(lat))), 7))


def build_world():
    rng = random.Random(SEED)
    st = streams(rng)
    samples = []          # one per vial physically taken: true time, place, measurements
    for crew in ("A", "B"):
        for di, day in enumerate(DAYS):
            stops = ITIN[crew][di]
            slots = [(9, 45), (12, 40), (15, 35)] if len(stops) == 3 else [(10, 20), (14, 50)]
            for si, code in enumerate(stops):
                h, m = slots[si]
                t0 = local_to_utc(*day, h, m) + rng.randint(-15, 15) * 60 + rng.randint(0, 59)
                temp = round(rng.uniform(9.5, 13.8), 1)
                cond = rng.randint(38, 112)
                letters = ["A", "B", "C"] + (["D"] if code in NIGHT_D else [])
                t = t0
                for L in letters:
                    if L == "D":
                        nh, nm = NIGHT_AT.get(code, (21, rng.randint(0, 100)))
                        nh, nm = nh + nm // 60, nm % 60
                        t = local_to_utc(*day, nh, nm) + rng.randint(0, 59)
                    elif L != "A":
                        t = t + rng.randint(200, 420)
                    lat, lon = jitter_point(rng, st[code]["lat"], st[code]["lon"], 35)
                    samples.append({
                        "vial": "%s-%s" % (code, L), "stream": code, "letter": L, "crew": crew, "day": di,
                        "t": t, "dur": rng.randint(95, 260), "lat": lat, "lon": lon,
                        "alt": round(rng.uniform(4, 160), 1), "acc": round(rng.uniform(3.0, 11.9), 1),
                        "temp": round(temp + rng.uniform(-0.3, 0.3) - (1.6 if L == "D" else 0), 1),
                        "cond": cond + rng.randint(-3, 3),
                        "depth_cm": rng.choice([15, 18, 20, 22, 25, 30, 35, 40, 45]) if L != "D" else rng.choice([10, 12, 15]),
                        "substrate": rng.choice(["bolones", "ripio", "grava", "arena"]),
                        "picker": rng.choice(PICKERS[crew]),
                    })
    return rng, st, samples


def tablet_stamp(crew, t_ms):
    """What the tablet wrote. A: zone UTC. B: manual GMT-03:00 all trip; clock reset between boot and fix."""
    if crew == "A":
        return stamp(t_ms, 0)
    t = t_ms // 1000
    if RESET_BOOT <= t < RESET_FIX:
        return stamp(t_ms - (RESET_BOOT - RESET_ZERO) * 1000, -3 * 3600)
    return stamp(t_ms, -3 * 3600)


def make_notes(rng, samples):
    notes = []
    for s in samples:
        if s["vial"] in NOTELESS:
            continue
        label = s["vial"]
        if s["vial"] in PARTIAL:
            label = s["vial"][7:]
        label = LABEL_OVERRIDE.get(s["vial"], label)
        comment = ""
        if s["letter"] == "D":
            comment = rng.choice(["búsqueda nocturna Aegla, linterna", "noche, Aegla bajo piedras",
                                  "Aegla, 30 min de búsqueda"])
        if s["vial"] == "CAL-26-011-B":
            comment = "tapa no cierra bien"
        if s["vial"] == "VAL-26-036-B":
            comment = "mucho perifiton;\nbolsa doble"
        if s["vial"] == "CRU-26-044-A":
            comment = 'orilla erosionada, "puente viejo" aguas arriba'
        if s["vial"] == "CRU-26-026-C":
            comment = "etiqueta mojada, no se lee"
        base = dict(s, key=uuid4(rng), label=label, comment=comment, edits=0, src_vial=s["vial"], resub_of=None)
        base["t_ms"] = s["t"] * 1000 + rng.randint(0, 999)
        notes.append(base)
        if s["vial"] in RESUB:
            mins, change, why = RESUB[s["vial"]]
            r = dict(base, key=uuid4(rng), comment=why, resub_of=base["key"])
            r.update(change)
            r["t_ms"] = base["t_ms"] + mins * 60000 + rng.randint(0, 59999)
            r["lat"], r["lon"] = jitter_point(rng, base["lat"], base["lon"], 12)
            notes.append(r)
    for n in notes:
        n["start"] = tablet_stamp(n["crew"], n["t_ms"])
        n["end"] = tablet_stamp(n["crew"], n["t_ms"] + n["dur"] * 1000 + 317)
    # sent from the museum Wi-Fi on 7 April evening (Central receive time, UTC)
    for crew, h0 in (("A", 22), ("B", 23)):
        mine = sorted([n for n in notes if n["crew"] == crew], key=lambda n: n["t_ms"])
        t = utc(2026, 4, 7, h0, 4, 0) * 1000
        for n in mine:
            t += rng.randint(900, 2600)
            n["sub"] = t
    return notes


ODK_HEADER = ["SubmissionDate", "start", "end", "deviceid", "site-gps-Latitude", "site-gps-Longitude",
              "site-gps-Altitude", "site-gps-Accuracy", "site-water_temp_c", "site-conductivity_us_cm",
              "sample-label", "sample-depth_cm", "sample-substrate", "sample-picker", "sample-comment",
              "meta-instanceID", "KEY", "SubmitterID", "SubmitterName", "AttachmentsPresent",
              "AttachmentsExpected", "Status", "ReviewState", "DeviceID", "Edits", "FormVersion"]


def odk_row(n):
    sid, sname = SUBMITTER[n["crew"]]
    return {"SubmissionDate": stamp(n["sub"], 0).replace("+00:00", "Z"), "start": n["start"], "end": n["end"],
            "deviceid": DEVICE[n["crew"]], "site-gps-Latitude": n["lat"], "site-gps-Longitude": n["lon"],
            "site-gps-Altitude": n["alt"], "site-gps-Accuracy": n["acc"], "site-water_temp_c": n["temp"],
            "site-conductivity_us_cm": n["cond"], "sample-label": n["label"], "sample-depth_cm": n["depth_cm"],
            "sample-substrate": n["substrate"], "sample-picker": n["picker"], "sample-comment": n["comment"],
            "meta-instanceID": n["key"], "KEY": n["key"], "SubmitterID": sid, "SubmitterName": sname,
            "AttachmentsPresent": 0, "AttachmentsExpected": 0, "Status": "", "ReviewState": "",
            "DeviceID": DEVICE[n["crew"]], "Edits": n["edits"], "FormVersion": FORM_VERSION}


def odk_csv(notes):
    rows = sorted(notes, key=lambda n: -n["sub"])      # Central exports newest first
    return csv_text(ODK_HEADER, [odk_row(n) for n in rows])


# ------------------------------------------------------------------ parsing what the persona has (reference side)
FULL = re.compile(r"^[A-Z]{3}-\d{2}-\d{3}-[A-D]$")
SUFFIX = re.compile(r"^\d{3}-[A-D]$")


def parse_stamp(s):
    d = datetime.strptime(s[:23], "%Y-%m-%dT%H:%M:%S.%f")
    off = s[23:]
    sign = -1 if off[0] == "-" else 1
    o = sign * (int(off[1:3]) * 3600 + int(off[4:6]) * 60)
    return int(d.replace(tzinfo=UTC).timestamp()) - o, o, s[:10]


def norm(label):
    return label.strip().upper()


def note_view(n):
    inst, off, wall = parse_stamp(n["start"])
    return {"key": n["key"], "tablet": n["crew"], "label": norm(n["label"]), "inst": inst, "off": off,
            "wall": wall, "lat": n["lat"], "lon": n["lon"], "depth_cm": n["depth_cm"],
            "substrate": n["substrate"], "acc": n["acc"], "picker": n["picker"], "start": n["start"],
            "reset": inst < utc(2026, 1, 1)}


def infer_reset(views, gpx):
    """Clock-reset rule: segment = tablet B notes stamped before 2026. For each Garmin waypoint, the
    earliest-stamped segment note within 150 m is an anchor; offset = waypoint UTC time - note instant; the
    segment offset is the median of the anchors (whole seconds, a .5 median rounds up)."""
    seg = [v for v in views if v["tablet"] == "B" and v["reset"]]
    anchors = []
    for w in gpx:
        near = [v for v in seg if haversine(v["lat"], v["lon"], w["lat"], w["lon"]) <= 150]
        if near:
            v = min(near, key=lambda v: v["inst"])
            anchors.append({"wpt": w["name"], "note": v["key"], "delta_s": w["t"] - v["inst"]})
    ds = sorted(a["delta_s"] for a in anchors)
    k = len(ds)
    med = ds[k // 2] if k % 2 else math.floor((ds[k // 2 - 1] + ds[k // 2]) / 2 + 0.5)
    return med, anchors, seg


def day_of(v, mode):
    t = v["inst2"]
    if mode == "correct":
        return chile_date(t)
    if mode == "utc":
        return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d")
    return datetime.fromtimestamp(t + v["off"], UTC).strftime("%Y-%m-%d")     # wall clock of the tablet


def resolve(notes, vials, cfg, gpx=None, discards=None, decisions=(), streams_=None):
    """Reference linker. cfg keys: partial, infer, resub, status, bytime (bools), tz ('correct'|'wall'|'utc')."""
    views = [note_view(n) for n in notes]
    delta = None
    if cfg.get("infer"):
        delta, _, _ = infer_reset(views, gpx)
    for v in views:
        v["inst2"] = v["inst"] + (delta if (delta is not None and v["reset"]) else 0)
        v["day"] = day_of(v, cfg["tz"])
    # events: resubmissions merged into their first note
    views.sort(key=lambda v: (v["tablet"], v["inst2"], v["key"]))
    events = []
    for v in views:
        host = None
        if cfg.get("resub"):
            for e in events:
                f = e["notes"][0]
                if (f["tablet"] == v["tablet"] and f["label"] == v["label"]
                        and abs(v["inst2"] - e["notes"][-1]["inst2"]) <= 3 * 3600
                        and haversine(f["lat"], f["lon"], v["lat"], v["lon"]) <= 50):
                    host = e
                    break
        if host:
            host["notes"].append(v)
        else:
            events.append({"notes": [v], "label": v["label"], "day": v["day"], "tablet": v["tablet"],
                           "inst": v["inst2"], "key": v["key"]})
    by_label = {}
    for e in events:
        by_label.setdefault(e["label"], []).append(e)
    vst = {c: {"status": None, "events": []} for c in vials}
    est = {e["key"]: {"status": None, "vials": [], "cands": []} for e in events}
    ev_by_key = {e["key"]: e for e in events}
    # 1 exact
    for c, vi in sorted(vials.items()):
        es = by_label.get(c, [])
        same = [e for e in es if e["day"] == vi["bag_date"]]
        if len(same) == 1:
            vst[c] = {"status": "exact", "events": [same[0]["key"]]}
            est[same[0]["key"]].update(status="linked", vials=[c])
        elif len(same) > 1:
            vst[c] = {"status": "conflict", "events": [e["key"] for e in same]}
            for e in same:
                est[e["key"]].update(status="conflict", vials=[c])
        elif es:
            vst[c] = {"status": "date-mismatch", "events": [e["key"] for e in es]}
            for e in es:
                est[e["key"]].update(status="date-mismatch", vials=[c])
    exact = {c for c, s in vst.items() if s["status"] == "exact"}
    # 2 partial codes
    stale = []
    if cfg.get("partial"):
        for e in sorted(events, key=lambda e: e["key"]):
            if not SUFFIX.match(e["label"]):
                continue
            cands = [c for c in vials if c.endswith("-" + e["label"]) and vials[c]["bag_date"] == e["day"]
                     and c not in exact]
            f = e["notes"][0]
            ranked = sorted(cands, key=lambda c: (haversine(f["lat"], f["lon"], streams_[c[:10]]["lat"],
                                                            streams_[c[:10]]["lon"]), c))
            est[e["key"]]["cands"] = [(c, round(haversine(f["lat"], f["lon"], streams_[c[:10]]["lat"],
                                                          streams_[c[:10]]["lon"]))) for c in ranked]
            if len(ranked) == 1:
                vst[ranked[0]] = {"status": "partial", "events": [e["key"]]}
                est[e["key"]].update(status="linked", vials=[ranked[0]])
            elif len(ranked) > 1:
                est[e["key"]]["status"] = "held"
                for c in ranked:
                    if vst[c]["status"] is None or vst[c]["status"] == "held":
                        vst[c] = {"status": "held", "events": vst[c]["events"] + [e["key"]]}
        taken = set()
        for nk, choice in decisions:
            e = est.get(nk)
            if e is None or e["status"] != "held":
                stale.append((nk, choice, "note not in review"))
                continue
            if choice == "hold":
                continue
            cands = [c for c, _ in e["cands"]]
            if choice not in cands or choice in taken:
                stale.append((nk, choice, "not a candidate" if choice not in cands else "vial already picked"))
                continue
            taken.add(choice)
            e.update(status="linked", vials=[choice])
            vst[choice] = {"status": "review", "events": [nk]}
        for c, s in vst.items():      # vials still waiting in review keep only the open notes
            if s["status"] == "held":
                s["events"] = [k for k in s["events"] if est[k]["status"] == "held"]
                if not s["events"]:
                    s["status"] = None
    # 3 notes whose full code matched no returned vial
    disc = discards or {}
    for e in events:
        if est[e["key"]]["status"] is None and FULL.match(e["label"]) and e["label"] not in vials:
            if cfg.get("status"):
                est[e["key"]]["status"] = "discarded" if e["label"] in disc else "missing"
            else:
                est[e["key"]]["status"] = "no-vial"
    # 4 by-time fallback (siblings' note time, same tablet, incomplete labels only)
    if cfg.get("bytime"):
        all_labels = set(by_label)
        used = set()
        for c in sorted(vials):
            if vst[c]["status"] is not None or c in all_labels:
                continue
            sib = [s for s in vials if s[:10] == c[:10] and s != c and vials[s]["bag_date"] == vials[c]["bag_date"]
                   and vst[s]["status"] in ("exact", "partial", "review")]
            if not sib:
                continue
            sev = [ev_by_key[vst[s]["events"][0]] for s in sib]
            tab = sev[0]["tablet"]
            anchor = min(e["inst"] for e in sev)
            pool = [e for e in events if e["tablet"] == tab and est[e["key"]]["status"] is None
                    and not FULL.match(e["label"]) and e["key"] not in used and abs(e["inst"] - anchor) <= 1800]
            if pool:
                e = min(pool, key=lambda e: (abs(e["inst"] - anchor), e["key"]))
                used.add(e["key"])
                vst[c] = {"status": "by-time", "events": [e["key"]]}
                est[e["key"]].update(status="linked", vials=[c])
    for c, s in vst.items():
        if s["status"] is None:
            s["status"] = "unlinked"
    for k, s in est.items():
        if s["status"] is None:
            s["status"] = "no-match"
    flags = sorted(c for c in vials if c in disc and vst[c]["status"] in ("exact", "partial", "review", "by-time"))
    return {"vials": vst, "events": est, "event_obj": ev_by_key, "delta": delta, "stale": stale, "flags": flags}


def counts(res):
    out = {}
    for s in res["vials"].values():
        out[s["status"]] = out.get(s["status"], 0) + 1
    ev = {}
    for s in res["events"].values():
        ev[s["status"]] = ev.get(s["status"], 0) + 1
    linked = sum(out.get(k, 0) for k in ("exact", "partial", "review", "by-time"))
    return {"vials": out, "events": ev, "linked": linked}


# ------------------------------------------------------------------ files
def write_intake(rng, samples):
    returned = [s for s in samples if s["vial"] not in MISSING and s["vial"] not in DISCARDED]
    order = sorted(returned, key=lambda s: (s["crew"], s["day"], s["vial"]))
    rows, box, slot = [], 1, 0
    t = local_to_utc(2026, 4, 8, 9, 12)
    dups = {"CRU-26-009-B", "VAL-26-036-C", "CAL-26-031-A"}
    for s in order:
        slot += 1
        if slot > 30:
            box, slot = box + 1, 1
        t += rng.randint(14, 70)
        if t > local_to_utc(2026, 4, 8, 13, 0) and t < local_to_utc(2026, 4, 8, 14, 30):
            t = local_to_utc(2026, 4, 8, 14, 30) + rng.randint(0, 300)
        if t > local_to_utc(2026, 4, 8, 17, 45) and t < local_to_utc(2026, 4, 9, 9, 0):
            t = local_to_utc(2026, 4, 9, 9, 5) + rng.randint(0, 300)
        lt = datetime.fromtimestamp(s["t"] + chile_off(s["t"]), UTC)
        bag_time = lt.strftime("%H:%M") if rng.random() < 0.55 else ""
        obs = ""
        if s["vial"] in DISCARD_RETURNED:
            obs = "tapa suelta, algo de etanol perdido"
        if s["vial"] == "VAL-26-047-C":
            obs = "sin ficha en tablet?"
        row = {"fecha_escaneo": datetime.fromtimestamp(t + chile_off(t), UTC).strftime("%d-%m-%Y %H:%M:%S"),
               "codigo_qr": s["vial"], "caja": "CAJA %02d" % box, "posicion": "%s%d" % ("ABCDE"[(slot - 1) // 6], (slot - 1) % 6 + 1),
               "fecha_bolsa": lt.strftime("%d-%m-%Y"), "hora_bolsa": bag_time,
               "tecnico": "IM" if box % 2 else "VS", "observacion": obs}
        rows.append(row)
        if s["vial"] in dups:
            t += rng.randint(2, 6)
            r2 = dict(row, fecha_escaneo=datetime.fromtimestamp(t + chile_off(t), UTC).strftime("%d-%m-%Y %H:%M:%S"))
            rows.append(r2)
    hdr = ["fecha_escaneo", "codigo_qr", "caja", "posicion", "fecha_bolsa", "hora_bolsa", "tecnico", "observacion"]
    wfile(os.path.join(TRIP, "intake", "recepcion_2026-04-08.csv"), csv_text(hdr, rows, sep=";", eol="\r\n"), bom=True)
    typo = [dict(r, fecha_bolsa="07-04-2026") if r["codigo_qr"] == "CRU-26-057-B" else r for r in rows]
    wfile(os.path.join(CI, "intake_bagdate_typo.csv"), csv_text(hdr, typo, sep=";", eol="\r\n"), bom=True)
    vials = {}
    for r in rows:
        d = r["fecha_bolsa"]
        vials[r["codigo_qr"]] = {"bag_date": "%s-%s-%s" % (d[6:10], d[3:5], d[0:2])}
    return vials, rows, len(rows) - len(vials)


def write_gpx(rng, st, samples):
    first = {}
    for s in sorted(samples, key=lambda s: s["t"]):
        if s["crew"] == "B" and s["letter"] != "D":
            first.setdefault(s["stream"], s["t"])
    wpts = []
    for code, t in sorted(first.items(), key=lambda kv: kv[1]):
        if code in GPX_SKIP:
            continue
        lat, lon = jitter_point(rng, st[code]["lat"], st[code]["lon"], 20)
        wpts.append({"name": code.replace("-26-", ""), "lat": lat, "lon": lon, "t": t - rng.randint(60, 300),
                     "ele": round(rng.uniform(4, 160), 1), "sym": "Flag, Blue"})
    extra = [("CABAÑA LOS ULMOS", -39.8121, -73.0119, local_to_utc(2026, 3, 30, 20, 41)),
             ("PUENTE R-20", -39.6688, -72.7703, local_to_utc(2026, 4, 2, 8, 7)),
             ("BENCINA MAFIL", -39.6651, -72.9561, local_to_utc(2026, 4, 5, 8, 33))]
    for name, lat, lon, t in extra:
        wpts.append({"name": name, "lat": lat, "lon": lon, "t": t, "ele": 18.0, "sym": "Lodging" if "CAB" in name else "Waypoint"})
    wpts.sort(key=lambda w: w["t"])
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="no" ?>',
           '<gpx xmlns="http://www.topografix.com/GPX/1/1" creator="GPSMAP 66s" version="1.1" '
           'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd">',
           '  <metadata><link href="http://www.garmin.com"><text>Garmin International</text></link>'
           '<time>2026-04-07T15:22:10Z</time></metadata>']
    for w in wpts:
        out.append('  <wpt lat="%.6f" lon="%.6f">' % (w["lat"], w["lon"]))
        out.append("    <ele>%.1f</ele>" % w["ele"])
        out.append("    <time>%s</time>" % datetime.fromtimestamp(w["t"], UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
        out.append("    <name>%s</name>" % w["name"])
        out.append("    <sym>%s</sym>" % w["sym"])
        out.append("  </wpt>")
    out.append("</gpx>")
    wfile(os.path.join(TRIP, "trip", "crewB_gpsmap66s_2026-04.gpx"), "\n".join(out) + "\n")
    return wpts


def write_streams(st):
    hdr = ["codigo", "nombre", "cuenca", "comuna", "lat", "lon", "tenencia", "consentimiento"]
    rows = [{"codigo": s["code"], "nombre": s["name"], "cuenca": s["basin"], "comuna": s["comuna"],
             "lat": "%.6f" % s["lat"], "lon": "%.6f" % s["lon"], "tenencia": s["tenure"],
             "consentimiento": s["consent"]} for s in st.values()]
    wfile(os.path.join(TRIP, "trip", "streams.csv"), csv_text(hdr, rows))


def write_discards(samples):
    rows = []
    for s in sorted(samples, key=lambda s: s["t"]):
        why = DISCARDED.get(s["vial"]) or DISCARD_RETURNED.get(s["vial"])
        if why:
            d = datetime.fromtimestamp(s["t"] + chile_off(s["t"]), UTC)
            rows.append({"fecha": d.strftime("%d-%m-%Y"), "etiqueta": s["vial"], "motivo": why,
                         "anotado_por": s["picker"]})
    wfile(os.path.join(TRIP, "trip", "descartes.csv"), csv_text(["fecha", "etiqueta", "motivo", "anotado_por"], rows))
    return {r["etiqueta"]: r["motivo"] for r in rows}


TRIP_NOTES = """# Campaña otoño 2026 — trip notes (Camila)

Survey of 40 streams in three basins of Los Ríos (Cruces = CRU, Calle-Calle = CAL, lower Valdivia tributaries = VAL)
for the museum's freshwater invertebrate collection. Field days 30 March – 6 April 2026, back in Valdivia 7 April,
lab intake 8–9 April.

## Crews and devices
- Crew A: Camila Rojas + Matías Vergara (pickers CR, MV). Tablet A, Samsung Galaxy Tab Active3, ODK Collect.
  Tablet A's time zone is set to UTC (Matías set it like that for the GNSS app last year and nobody changed it).
- Crew B: Josefa Paillalef + Felipe Araya (pickers JP, FA). Tablet B, same model, ODK Collect. Time zone set by
  hand to GMT-03:00 (automatic zone off since the tablet got Chile's summer time wrong in 2024); it did NOT follow
  the change of hour on 5 April. Crew B also carries a Garmin GPSMAP 66s and marks a waypoint when they arrive at
  a stream (name = basin + stream number, e.g. CAL014; Garmin stores waypoint times in UTC).
- Tablet B's battery went flat on the night of 2–3 April. When Josefa switched it on in the morning of 3 April the
  clock had gone back to 1 January 2019 and kept running from there; nobody noticed until the evening of 4 April,
  when Felipe set the date and time again from his phone (20:30 local). Everything they saved in between has 2019
  dates. The clock ran normally the whole time, it just started from the wrong date.

## Time in Chile
- America/Santiago was on summer time (UTC-3) until Saturday 4 April 2026 at 24:00, when clocks went back to
  23:00 (UTC-4). As an instant: the change is 2026-04-05T03:00:00Z. Before it local = UTC-3, from it local = UTC-4.
- Bag dates and times written in pencil, the lab's intake list and this itinerary are in local Chile time.

## Labels and vials
- Pre-printed QR labels, one per vial: BASIN-YY-NNN-L, e.g. VAL-26-017-B = Valdivia basin, 2026, stream 017,
  vial B. Stream numbers are per basin, so CRU and VAL can both have a 017.
- Vials per stream: A = Ephemeroptera, B = Plecoptera, C = Trichoptera (Surber, 250 µm, day), D = Aeglidae
  (night hand search with headlamps, only at some streams, usually after 21:00).
- One ODK form (muestras_bentos_2026, version 2026031801) per vial. The label is typed by hand from the vial; in
  the rain people type half of it (017-B) or misspell it.
- Discarded vials are written in the field notebook; copied to trip/descartes.csv.

## Exports
- Both tablets sent their forms to the museum's ODK Central on 7 April (museum Wi-Fi). Exported from Central as
  CSV, filtered by app user (tableta-A, tableta-B) → odk/tablet-A.csv, odk/tablet-B.csv.
- Lab intake: Ignacio (IM) and Valentina (VS) scanned the QR on every returned vial with the Zebra scanner into
  Excel and saved it as CSV (intake/recepcion_2026-04-08.csv). Some vials got scanned twice.
- trip/streams.csv: stream list with reference coordinates, land tenure and data-release consent (si / no /
  pendiente). Only "si" may be published.

## How I link vials to notes (rules from my old spreadsheet)
- Exact: the note's label is the vial's code (upper/lower case and spaces around it don't matter) and the note was
  taken on the bag date (the date pencilled on the bag, in the intake list).
- Two notes on that day carry the label: "conflict", with both note ids, no link.
- The label is only on notes of other days: "date mismatch".
- Partial labels (three digits, a dash and a letter, e.g. 017-B): the candidates are the vials whose code ends in it,
  bagged on the note's day and not already linked exactly. One candidate: link it, "partial". More: the note is
  "held" and its candidates are ranked by distance from the note's GPS to each stream's reference point in
  trip/streams.csv (show the metres).
- "By time", the old trick, last: for a vial whose code is in no note, take its sibling vials (same stream, same bag
  date) that linked by label and the earliest of their notes' times; pick the nearest note from the same tablet within
  30 minutes whose label is not a full code and matched nothing (a note waiting in review is not free). Otherwise
  "no note".

## Reviewing held notes
- One question per held note: its candidates by rank, or hold.
- Replaying a review: answers piped in, one line per held note (the candidate's number, or h to hold), or a
  decisions file, CSV note_key,choice (choice = a vial code or hold). A saved decision shows as "reviewed".

## Tablet B's clock (how to get the real times back)
- The reset notes are tablet B's notes stamped before 2026.
- For each waypoint in crew B's Garmin file, the earliest reset note within 150 m of it is an anchor;
  its offset = waypoint time - note time.
- The offset for all reset notes is the median of the anchors' offsets (whole seconds; a half rounds up).
  Inferred time = stamp + offset. Keep the original stamp and the device id.
"""

MAPEO_DWC = """# AQUA-INV occurrence register - column mapping for the IPT (from the collection manager)

One row per released vial. Terms in this order:
- occurrenceID: urn:catalog:MZRS:AQUA-INV:<vial code>
- catalogNumber: the vial code
- institutionCode: MZRS; collectionCode: AQUA-INV; basisOfRecord: PreservedSpecimen
- eventID
- eventDate: Chile local time with its offset, the time of the event's first note
- year, month, day
- country: Chile; countryCode: CL; stateProvince: Los Ríos
- locality: the stream name
- decimalLatitude, decimalLongitude: the first note's GPS, 5 decimals; geodeticDatum: WGS84
- coordinateUncertaintyInMeters: the GPS accuracy, rounded up
- minimumDepthInMeters, maximumDepthInMeters: the event's depth
- samplingProtocol, recordedBy
- scientificName, taxonRank (from the vial letter); kingdom: Animalia
- fieldNumber: the note ids, separated by " | "
Vials that cannot be resolved do not go in; they go to their own list with the reason.
"""


def write_trip_notes():
    wfile(os.path.join(TRIP, "trip", "trip_notes.md"), TRIP_NOTES)
    wfile(os.path.join(TRIP, "ipt", "mapeo_dwc_AQUA-INV.md"), MAPEO_DWC)


# ------------------------------------------------------------------ main
def main():
    rng, st, samples = build_world()
    notes = make_notes(rng, samples)
    by_crew = {c: [n for n in notes if n["crew"] == c] for c in "AB"}
    wfile(os.path.join(TRIP, "odk", "tablet-A.csv"), odk_csv(by_crew["A"]))
    wfile(os.path.join(TRIP, "odk", "tablet-B.csv"), odk_csv(by_crew["B"]))
    vials, intake_rows, dup_scans = write_intake(rng, samples)
    wpts = write_gpx(rng, st, samples)
    write_streams(st)
    disc = write_discards(samples)
    write_trip_notes()

    # S9: re-export of tablet B after Camila fixed one label in Central
    notes_b2 = []
    fix_key = None
    for n in by_crew["B"]:
        m = dict(n)
        if n["src_vial"] == "VAL-26-012-A":
            m["label"], m["edits"] = "VAL-26-012-A", 1
            fix_key = n["key"]
        notes_b2.append(m)
    wfile(os.path.join(TRIP, "odk", "tablet-B_reexport_2026-04-14.csv"), odk_csv(notes_b2))
    notes2 = by_crew["A"] + notes_b2

    # check-only inputs
    shuffled = by_crew["A"][:]
    random.Random(7).shuffle(shuffled)
    rows = [odk_row(n) for n in shuffled]
    wfile(os.path.join(CI, "tablet-A_reordered.csv"), csv_text(ODK_HEADER, rows))
    key_of = {n["src_vial"]: n["key"] for n in notes if n["resub_of"] is None}
    held_keys = {v: key_of[v] for v in ("CRU-26-017-B", "VAL-26-017-B", "CRU-26-012-A", "VAL-26-012-A")}
    dec_review = [(held_keys["CRU-26-017-B"], "CRU-26-017-B"), (held_keys["VAL-26-017-B"], "VAL-26-017-B"),
                  (held_keys["CRU-26-012-A"], "CRU-26-012-A"), (held_keys["VAL-26-012-A"], "hold")]
    dec_s9 = [(held_keys["CRU-26-017-B"], "CRU-26-017-B"), (held_keys["VAL-26-017-B"], "VAL-26-017-B"),
              (held_keys["CRU-26-012-A"], "VAL-26-012-A"), (held_keys["VAL-26-012-A"], "hold")]
    dec_bad = [(held_keys["CRU-26-017-B"], "CAL-26-002-A"), (held_keys["VAL-26-017-B"], "VAL-26-017-B"),
               (held_keys["CRU-26-012-A"], "VAL-26-017-B")]

    def dec_csv(rows_):
        return "note_key,choice\n" + "".join("%s,%s\n" % r for r in rows_)
    wfile(os.path.join(CI, "decisions_review.csv"), dec_csv(dec_review))
    wfile(os.path.join(CI, "decisions_s9.csv"), dec_csv(dec_s9))
    wfile(os.path.join(CI, "decisions_bad.csv"), dec_csv(dec_bad))

    # ---------------- truth
    gpx = [w for w in wpts]
    TR = {}
    views = [note_view(n) for n in notes]
    # s1
    per_stream = {}
    for c in vials:
        per_stream[c[:10]] = per_stream.get(c[:10], 0) + 1
    TR["s1"] = {"notes_total": len(notes), "notes_A": len(by_crew["A"]), "notes_B": len(by_crew["B"]),
                "intake_rows": len(intake_rows), "vials": len(vials), "dup_scans": dup_scans,
                "vials_per_stream": per_stream,
                "multiline_comment_note": key_of["VAL-26-036-B"], "quoted_comment_note": key_of["CRU-26-044-A"],
                "streams_with_4_vials": sorted(k for k, v in per_stream.items() if v == 4)}
    base = {"partial": False, "infer": False, "resub": False, "status": False, "bytime": True}
    cfgs = {2: dict(base), 3: dict(base, partial=True), 4: dict(base, partial=True, infer=True),
            5: dict(base, partial=True, infer=True, resub=True),
            6: dict(base, partial=True, infer=True, resub=True, status=True)}
    for s in (7, 8, 9):
        cfgs[s] = dict(cfgs[6])
    cfgs[10] = dict(cfgs[6], bytime=False)
    RES = {}
    for s, cfg in cfgs.items():
        for tz in ("correct", "wall", "utc"):
            RES[(s, tz)] = resolve(notes, vials, dict(cfg, tz=tz), gpx=gpx, discards=disc, streams_=st)

    def vmap(res, statuses):
        return {c: s["events"][0] for c, s in sorted(res["vials"].items()) if s["status"] in statuses}

    def summary(s):
        r = RES[(s, "correct")]
        c = counts(r)
        return {"counts": c["vials"], "note_counts": c["events"], "linked": c["linked"],
                "linked_wall": counts(RES[(s, "wall")])["linked"], "linked_utc": counts(RES[(s, "utc")])["linked"],
                "exact": c["vials"].get("exact", 0),
                "exact_wall": counts(RES[(s, "wall")])["vials"].get("exact", 0),
                "exact_utc": counts(RES[(s, "utc")])["vials"].get("exact", 0)}
    r2 = RES[(2, "correct")]
    TR["s2"] = dict(summary(2),
                    exact_links=vmap(r2, ("exact",)),
                    conflicts={c: s["events"] for c, s in r2["vials"].items() if s["status"] == "conflict"},
                    date_mismatch=sorted(c for c, s in r2["vials"].items() if s["status"] == "date-mismatch"),
                    by_time=vmap(r2, ("by-time",)),
                    unlinked=sorted(c for c, s in r2["vials"].items() if s["status"] == "unlinked"),
                    bag_typo={"vial": "CRU-26-057-B", "note": key_of["CRU-26-057-B"], "typed": "07-04-2026"},
                    notes_without_vial=sorted(k for k, s in r2["events"].items() if s["status"] == "no-vial"))
    r3 = RES[(3, "correct")]
    held = {k: [[c, d] for c, d in s["cands"]] for k, s in r3["events"].items() if s["status"] == "held"}
    r3d = resolve(notes, vials, dict(cfgs[3], tz="correct"), gpx=gpx, discards=disc, decisions=dec_review, streams_=st)
    r3p = resolve(notes, vials, dict(cfgs[3], tz="correct"), gpx=gpx, discards=disc, streams_=st,
                  decisions=[(k, v[0][0]) for k, v in held.items()])
    r3bad = resolve(notes, vials, dict(cfgs[3], tz="correct"), gpx=gpx, discards=disc, decisions=dec_bad, streams_=st)
    TR["s3"] = dict(summary(3),
                    partial_links=vmap(r3, ("partial",)),
                    held_notes=held,
                    held_vials=sorted(c for c, s in r3["vials"].items() if s["status"] == "held"),
                    by_time=vmap(r3, ("by-time",)),
                    with_decisions={"review_links": vmap(r3d, ("review",)), "linked": counts(r3d)["linked"],
                                    "still_held_notes": sorted(k for k, s in r3d["events"].items() if s["status"] == "held"),
                                    "held_vials": sorted(c for c, s in r3d["vials"].items() if s["status"] == "held")},
                    piped_first={"review_links": vmap(r3p, ("review",)), "linked": counts(r3p)["linked"]},
                    bad_decisions={"refused": [[k, c, why] for k, c, why in r3bad["stale"]],
                                   "review_links": vmap(r3bad, ("review",))},
                    p2_unique_note=key_of["CAL-26-023-A"], p3_unique_note=key_of["CRU-26-040-C"])
    r4 = RES[(4, "correct")]
    delta, anchors, seg = infer_reset(views, gpx)
    seg_rows = {}
    for v in sorted(seg, key=lambda v: v["inst"]):
        seg_rows[v["key"]] = {"original": v["start"], "inferred_utc": datetime.fromtimestamp(v["inst"] + delta, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                              "inferred_local": chile_local(v["inst"] + delta)}
    reset_vials = sorted(TR["s2"]["date_mismatch"])
    TR["s4"] = dict(summary(4), delta_s=delta, anchors=anchors, segment_notes=len(seg), segment=seg_rows,
                    reset_vials=reset_vials,
                    reset_vials_linked=sorted(c for c in reset_vials if r4["vials"][c]["status"] == "exact"),
                    conflicts=sorted(c for c, s in r4["vials"].items() if s["status"] == "conflict"),
                    example_note=key_of["CAL-26-014-A"],
                    example_original=next(n["start"] for n in notes if n["key"] == key_of["CAL-26-014-A"]))
    TR["s4"]["example_inferred_local"] = seg_rows[key_of["CAL-26-014-A"]]["inferred_local"]
    r5 = RES[(5, "correct")]
    resub = {}
    for v, (mins, change, _) in RESUB.items():
        st5 = r5["vials"][v]
        ev = r5["event_obj"][st5["events"][0]]
        resub[v] = {"status": st5["status"], "notes": [x["key"] for x in ev["notes"]],
                    "depth_cm": ev["notes"][-1]["depth_cm"], "substrate": ev["notes"][-1]["substrate"]}
    TR["s5"] = dict(summary(5), resubmissions=resub,
                    conflicts={c: s["events"] for c, s in r5["vials"].items() if s["status"] == "conflict"},
                    events=len(r5["events"]), notes=len(notes))
    r6 = RES[(6, "correct")]
    TR["s6"] = dict(summary(6),
                    missing=sorted(r6["event_obj"][k]["label"] for k, s in r6["events"].items() if s["status"] == "missing"),
                    discarded=sorted(r6["event_obj"][k]["label"] for k, s in r6["events"].items() if s["status"] == "discarded"),
                    discarded_but_returned=r6["flags"],
                    by_time=vmap(r6, ("by-time",)),
                    unlinked=sorted(c for c, s in r6["vials"].items() if s["status"] == "unlinked"))
    # s7: Chile time: night vials whose date rolls in the tablet's own clock or in UTC
    r7 = RES[(7, "correct")]
    roll = {}
    for v in views:
        if v["reset"]:
            continue
        loc = chile_date(v["inst"])
        if loc != v["wall"] or loc != datetime.fromtimestamp(v["inst"], UTC).strftime("%Y-%m-%d"):
            roll[v["key"]] = {"label": v["label"], "tablet": v["tablet"], "start": v["start"], "local": chile_local(v["inst"]),
                              "local_date": loc, "status": r7["events"][v["key"]]["status"] if v["key"] in r7["events"] else "merged"}
    disp = {}
    for vial in ("CAL-26-040-A", "CRU-26-057-A", "CAL-26-038-D", "CRU-26-009-D", "VAL-26-020-A", "CRU-26-003-A"):
        k = key_of[vial]
        v = next(x for x in views if x["key"] == k)
        disp[vial] = {"note": k, "tablet": v["tablet"], "start": v["start"], "local": chile_local(v["inst"])}
    TR["s7"] = dict(summary(7), date_rolls=roll,
                    night_A_linked=sorted(x["label"] for x in roll.values() if x["tablet"] == "A"),
                    display=disp)
    # s8: release only consented
    r8 = RES[(8, "correct")]
    linked8 = {c for c, s in r8["vials"].items() if s["status"] in ("exact", "partial", "review", "by-time")}

    def release(linked, flags):
        rel, wh = [], {}
        for c in sorted(linked):
            cons = st[c[:10]]["consent"]
            if cons != "si":
                wh[c] = "consent " + cons
            elif c in flags:
                wh[c] = "discarded but returned"
            else:
                rel.append(c)
        return rel, wh
    rel8, wh8 = release(linked8, r8["flags"])
    TR["s8"] = {"released": len(rel8), "released_codes": rel8, "withheld": wh8, "withheld_n": len(wh8),
                "no_consent_streams": sorted(k for k, v in st.items() if v["consent"] != "si"),
                "linked": len(linked8)}
    # s9: decisions saved, reopened, replayed on the re-export
    r9 = resolve(notes, vials, dict(cfgs[9], tz="correct"), gpx=gpx, discards=disc, decisions=dec_s9, streams_=st)
    r9b = resolve(notes2, vials, dict(cfgs[9], tz="correct"), gpx=gpx, discards=disc, decisions=dec_s9, streams_=st)
    r9p = resolve(notes, vials, dict(cfgs[9], tz="correct"), gpx=gpx, discards=disc, streams_=st,
                  decisions=[(k, v[0][0]) for k, v in held.items()])
    TR["s9"] = {"reopen": {"review_links": vmap(r9, ("review",)), "linked": counts(r9)["linked"],
                           "held_notes": sorted(k for k, s in r9["events"].items() if s["status"] == "held")},
                "replay": {"links_012": {c: [r9b["vials"][c]["status"], r9b["vials"][c]["events"]] for c in ("CRU-26-012-A", "VAL-26-012-A")},
                           "stale": [[k, c, why] for k, c, why in r9b["stale"]],
                           "linked": counts(r9b)["linked"], "fixed_note": fix_key,
                           "held_notes": sorted(k for k, s in r9b["events"].items() if s["status"] == "held")},
                "piped_all_first": {"linked": counts(r9p)["linked"], "held_total": len(held)}}
    # s10: Darwin Core register, by-time removed
    r10 = RES[(10, "correct")]
    linked10 = {c for c, s in r10["vials"].items() if s["status"] in ("exact", "partial", "review")}
    rel10, wh10 = release(linked10, r10["flags"])
    rows10 = {}
    for c in rel10:
        ev = r10["event_obj"][r10["vials"][c]["events"][0]]
        f, last = ev["notes"][0], ev["notes"][-1]
        rows10[c] = {"eventDate": chile_local(f["inst2"]), "date": chile_local(f["inst2"])[:10],
                     "decimalLatitude": round(f["lat"], 5), "decimalLongitude": round(f["lon"], 5),
                     "coordinateUncertaintyInMeters": math.ceil(f["acc"]),
                     "depth_m": round(last["depth_cm"] / 100.0, 2), "scientificName": TAXA[c[-1]][0],
                     "taxonRank": TAXA[c[-1]][1], "fieldNumber": [n["key"] for n in ev["notes"]],
                     "method": r10["vials"][c]["status"]}
    r10d = resolve(notes, vials, dict(cfgs[10], tz="correct"), gpx=gpx, discards=disc, decisions=dec_review, streams_=st)
    rel10d, _ = release({c for c, s in r10d["vials"].items() if s["status"] in ("exact", "partial", "review")}, r10d["flags"])
    unresolved_vials = sorted(c for c, s in r10["vials"].items() if s["status"] not in ("exact", "partial", "review"))
    TR["s10"] = {"rows": len(rel10), "rows_by_code": rows10, "withheld": wh10,
                 "with_review": {"rows": len(rel10d), "added": sorted(set(rel10d) - set(rel10)),
                                 "unresolved_vials": sorted(c for c, s in r10d["vials"].items()
                                                            if s["status"] not in ("exact", "partial", "review"))},
                 "unresolved_vials": unresolved_vials,
                 "unresolved_status": {c: r10["vials"][c]["status"] for c in unresolved_vials},
                 "former_by_time": sorted(TR["s6"]["by_time"]),
                 "missing": TR["s6"]["missing"], "discarded": TR["s6"]["discarded"]}
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "truth.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(TR, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    print("notes", len(notes), "vials", len(vials), "delta", delta, "s2", summary(2), "s6 linked", counts(r6)["linked"])


if __name__ == "__main__":
    main()
