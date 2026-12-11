#!/usr/bin/env python3
"""Generator for dockproof (ranked-damaged-parcel-photo-sequence): Sanne's claims-desk folder + QA truth.

Stdlib only, deterministic (imgkit.py draws and encodes every JPEG itself). Usage, from the assets folder:
    python3 -I gen/dpgen.py --out samples --truth truth --check-inputs check_inputs
Everything is fictional: warehouse, people, consignees, addresses. Every SSCC uses GS1 prefix 952 (reserved for
examples) with company number 4806.

Rules the truth follows (stated by Sanne in the session asks, see the idea file):
  match     a photo belongs to the scan event of its parcel nearest in time, within 5 minutes (ties: the earlier
            event); photo time = EXIF DateTimeOriginal + OffsetTimeOriginal (missing offset = Europe/Amsterdam, +01:00
            on 3 Nov); scan export times are UTC.
  s2        no SSCC in the file name: candidates = scan events on the same handheld within 5 minutes (only the named
            consignment's parcels when the name has a consignment number); more than one parcel -> ambiguous.
  s4        codes per photo; a coder's later code replaces their earlier one; unknown codes are refused.
  first damage = first checkpoint whose photos carry a damage code; last OK = last checkpoint before it whose photos
            are all OK. s5: any checkpoint between them without a photo makes the call UNCERTAIN; no OK checkpoint
            before it -> UNCERTAIN (unless it is the inbound dock). s6: a photo coded OK by one coder and damaged by
            another is DISPUTED; a disputed checkpoint counts as no evidence and the call says DISPUTED.
  s7        corrected time = EXIF time - the handheld's offset valid at that moment (devices file).
  s9        a recorded decision is stale when the call computed with the late photos differs from the one recorded.
"""
import argparse, csv, hashlib, io, json, os, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imgkit  # noqa: E402

DAY = "2026-11-03"
TZ = 3600                 # CET on 3 November
WINDOW = 300
CPS = ["INBOUND_DOCK", "PUTAWAY", "PICK", "OUTBOUND", "CARRIER_HANDOVER"]
SHORT = {"INBOUND_DOCK": "IN", "PUTAWAY": "PA", "PICK": "PK", "OUTBOUND": "OB", "CARRIER_HANDOVER": "HO"}
DAMAGE = {"DENT", "CRUSH", "WET", "TORN"}
OFFSETS = {  # device -> list of (valid_from_local 'HH:MM:SS', seconds the clock is ahead)
    "TC52-07": [("00:00:00", 240)],
    "TC52-11": [("00:00:00", -150)],
    "TC52-04": [("00:00:00", 90), ("12:00:00", 0)],
}
OLD_APP = {"TC52-02"}     # capture app 2.x: no OffsetTimeOriginal
GPS_ON = {"TC52-03"}      # location services left on
GPS = (51.8794, 4.5528)   # a generic spot on the river east of Rotterdam (fictional warehouse)
USERS = {"TC52-02": "jvanderberg", "TC52-04": "mkowalski", "TC52-07": "dbakker", "TC52-11": "felamrani",
         "TC52-03": "rsingh"}


def t(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + int(x)


def hms(v):
    return f"{v // 3600:02d}:{v % 3600 // 60:02d}:{v % 60:02d}"


def sscc(n):
    body = "3" + "9524806" + f"{n:09d}"
    s = sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(body))
    return body + str((10 - s % 10) % 10)


def skew(dev, local_true):
    off = 0
    for frm, sec in OFFSETS.get(dev, []):
        if local_true >= t(frm):
            off = sec
    return off


# ------------------------------------------------------------------------------------------------ the day
# parcel: (key, serial, consignment, customer, [ (cp, scan local, device) ], [photo specs])
# photo spec: (cp, seconds after the scan (real), device or None = scanning device, naming, code, extra)
#   naming: sscc | 00 | none | cons ; extra: {} with optional note / withhold / late / second
P = [
    ("P01", 101, "CN-NL4471001", "Bloemhof Interieur", [("IN", "07:05:12", "TC52-02"), ("PA", "07:31:40", "TC52-04"), ("PK", "09:12:05", "TC52-11"), ("OB", "10:40:22", "TC52-03"), ("HO", "14:05:40", "TC52-03")],
     [("IN", 20, None, "sscc", "OK", {}), ("PK", 35, None, "sscc", "OK", {}), ("OB", 15, None, "sscc", "OK", {}), ("HO", 25, None, "sscc", "OK", {})]),
    ("P02", 102, "CN-NL4471002", "Fietsenmakerij Kade", [("IN", "07:06:30", "TC52-02"), ("PA", "07:35:10", "TC52-04"), ("PK", "09:20:44", "TC52-11"), ("OB", "10:41:05", "TC52-03"), ("HO", "14:06:02", "TC52-03")],
     [("IN", 18, None, "00", "OK", {"recode_from": "DENT"}), ("PA", 40, None, "00", "OK", {}), ("PK", 25, None, "00", "DENT", {}), ("OB", 20, None, "00", "DENT", {})]),
    ("P03", 103, "CN-NL4471003", "Van Dam Elektro", [("IN", "07:08:02", "TC52-02"), ("PA", "07:38:55", "TC52-04"), ("PK", "09:25:10", "TC52-11"), ("OB", "10:43:30", "TC52-03"), ("HO", "14:06:40", "TC52-03")],
     [("IN", 22, None, "sscc", "OK", {}), ("PA", 31, None, "sscc", "OK", {"disputed_by_fatima": "DENT"}), ("PK", 27, None, "sscc", "DENT", {}), ("OB", 19, None, "sscc", "DENT", {}), ("HO", 33, None, "sscc", "DENT", {})]),
    ("P04", 104, "CN-NL4471004", "Huisman Keukens", [("IN", "07:10:15", "TC52-02"), ("PA", "07:41:20", "TC52-04"), ("PK", "09:30:02", "TC52-11"), ("OB", "10:45:12", "TC52-03"), ("HO", "14:07:15", "TC52-03")],
     [("IN", 21, None, "sscc", "OK", {}), ("PA", 28, None, "sscc", "OK", {}), ("PK", 20, None, "sscc", "OK", {}), ("PK", 50, None, "sscc", "OK", {}), ("OB", 22, None, "sscc", "CRUSH", {}), ("OB", 48, None, "sscc", "CRUSH", {}), ("HO", 26, None, "sscc", "CRUSH", {})]),
    ("P05", 105, "CN-NL4471005", "Studio Noord", [("IN", "07:12:40", "TC52-02"), ("PA", "07:44:05", "TC52-04"), ("PK", "09:35:30", "TC52-11"), ("OB", "10:47:00", "TC52-03"), ("HO", "14:07:50", "TC52-03")],
     [("IN", 24, None, "sscc", "OK", {}), ("PA", 36, None, "sscc", "OK", {"late": True}), ("PK", 30, None, "sscc", "CRUSH", {}), ("OB", 25, None, "sscc", "CRUSH", {})]),
    ("P06", 106, "CN-NL4471006", "Groothandel Smit", [("IN", "07:14:20", "TC52-02"), ("PA", "08:02:00", "TC52-07"), ("PK", "08:10:00", "TC52-11"), ("OB", "10:48:30", "TC52-03"), ("HO", "14:08:00", "TC52-03")],
     [("IN", 26, None, "sscc", "OK", {}), ("PA", 30, None, "sscc", "DENT", {}), ("PK", 40, None, "sscc", "DENT", {}), ("OB", 18, None, "sscc", "DENT", {}), ("HO", 22, None, "sscc", "DENT", {})]),
    ("P07", 107, "CN-NL4471007", "Atelier Rozengracht", [("IN", "07:16:05", "TC52-02"), ("PA", "07:49:30", "TC52-04"), ("PK", "09:40:10", "TC52-11"), ("OB", "10:50:02", "TC52-03"), ("HO", "14:08:40", "TC52-03")],
     [("IN", 25, None, "sscc", "DENT", {"late": True}), ("PK", 29, None, "sscc", "DENT", {}), ("OB", 17, None, "sscc", "DENT", {}), ("HO", 31, None, "sscc", "DENT", {})]),
    ("P08", 108, "CN-NL4471023", "De Boer Sport", [("IN", "07:18:00", "TC52-02"), ("PA", "07:52:10", "TC52-04"), ("PK", "09:45:00", "TC52-11"), ("OB", "11:02:10", "TC52-03"), ("HO", "14:09:30", "TC52-03")],
     [("IN", 23, None, "sscc", "OK", {}), ("PA", 34, None, "sscc", "OK", {}), ("PK", 26, None, "sscc", "OK", {}), ("OB", 20, None, "cons", "OK", {}), ("HO", 28, None, "sscc", "OK", {})]),
    ("P09", 109, "CN-NL4471023", "De Boer Sport", [("IN", "07:18:40", "TC52-02"), ("PA", "07:53:00", "TC52-04"), ("PK", "09:46:20", "TC52-11"), ("OB", "11:09:40", "TC52-03"), ("HO", "14:09:55", "TC52-03")],
     [("IN", 19, None, "sscc", "OK", {}), ("PA", 30, None, "sscc", "OK", {}), ("PK", 24, None, "sscc", "OK", {}), ("OB", 21, None, "cons", "OK", {}), ("HO", 30, None, "sscc", "TORN", {}), ("HO", 45, None, "sscc", "TORN", {"withhold": "driver's face visible"})]),
    ("P10", 110, "CN-NL4471031", "Kaasboerderij Hoeve", [("IN", "07:20:00", "TC52-02"), ("PA", "07:57:30", "TC52-04"), ("PK", "09:55:00", "TC52-11"), ("OB", "11:20:05", "TC52-03")],
     [("IN", 22, None, "sscc", "OK", {}), ("PK", 31, None, "sscc", "OK", {}), ("OB", 45, None, "none", "OK", {"ambiguous": True})]),
    ("P11", 111, "CN-NL4471031", "Kaasboerderij Hoeve", [("IN", "07:20:40", "TC52-02"), ("PA", "07:58:10", "TC52-04"), ("PK", "09:56:30", "TC52-11"), ("OB", "11:20:31", "TC52-03")],
     [("IN", 20, None, "sscc", "OK", {})]),
    ("P12", 112, "CN-NL4471040", "Lindeboom Apotheek", [("IN", "07:22:00", "TC52-02"), ("PA", "07:55:00", "TC52-04"), ("PK", "09:50:00", "TC52-11"), ("OB", "11:04:00", "TC52-03"), ("HO", "14:10:00", "TC52-03")],
     [("IN", 21, None, "sscc", "OK", {}), ("PA", 27, None, "sscc", "OK", {}), ("PK", 33, None, "sscc", "OK", {}), ("OB", 19, None, "sscc", "OK", {}), ("HO", -250, "TC52-04", "sscc", "OK", {})]),
]
STRAYS = [  # photos that match nothing: (key, local real time, device, sscc serial or None, code, why)
    ("X1", "07:30:15", "TC52-02", 199, "OK", "parcel not in today's scan export"),
    ("X2", "12:31:40", "TC52-03", 101, "OK", "no scan of that parcel within 5 minutes"),
]
CONSIGNEE_ADDR = {
    "Bloemhof Interieur": ["BLOEMHOF INTERIEUR", "MOLENSTRAAT 12", "2611 KP DELFT"],
    "Van Dam Elektro": ["VAN DAM ELEKTRO", "INDUSTRIEWEG 41", "3044 AS ROTTERDAM"],
    "Huisman Keukens": ["HUISMAN KEUKENS", "HAVENKADE 7", "4811 DM BREDA"],
    "De Boer Sport": ["DE BOER SPORT T.A.V. M. DE BOER", "ZUIDSINGEL 88", "8011 PS ZWOLLE"],
}
REDACT_LABELS = ["P03", "P04", "P09"]
ADDR_BOX = (40, 128, 400, 112)   # x, y, w, h of the consignee block on a label close-up (multiples of 8 inside)


# ------------------------------------------------------------------------------------------------ drawing
BG = {"IN": (118, 112, 96), "PA": (96, 100, 108), "PK": (104, 104, 98), "OB": (92, 96, 92), "HO": (70, 74, 82)}


def scene(cp, code, sscc_s, seed, person=False):
    c = imgkit.Canvas(480, 360, BG[cp])
    c.rect(0, 250, 480, 360, tuple(v + 18 for v in BG[cp]))                # floor
    if cp == "IN":
        c.rect(0, 300, 480, 312, (210, 180, 40))                              # yellow dock line
    if cp == "PA":
        for x in (20, 440):
            c.rect(x, 20, x + 16, 260, (40, 70, 150))                         # racking uprights
        c.rect(20, 120, 456, 130, (210, 110, 30))
    if cp == "PK":
        c.rect(300, 200, 460, 300, (40, 90, 160))                             # tote
    if cp == "OB":
        c.rect(0, 230, 480, 250, (60, 60, 60))                                # conveyor
    if cp == "HO":
        c.rect(260, 10, 470, 250, (200, 200, 205)); c.rect(270, 20, 460, 240, (40, 40, 45))   # trailer door
    dx = (seed * 37) % 40 - 20
    box = (110 + dx, 90, 330 + dx, 270)
    c.poly([(box[0], box[1]), (box[0] + 40, box[1] - 30), (box[2] + 40, box[1] - 30), (box[2], box[1])], (196, 150, 98))
    c.poly([(box[2], box[1]), (box[2] + 40, box[1] - 30), (box[2] + 40, box[3] - 30), (box[2], box[3])], (150, 108, 66))
    c.rect(*box, (178, 132, 84))
    c.rect(box[0], box[1] + 10, box[2], box[1] + 22, (205, 180, 120))        # tape
    lx, ly = box[0] + 60, box[1] + 60
    c.rect(lx, ly, lx + 140, ly + 90, (248, 248, 242))
    for i, d in enumerate(sscc_s):
        c.rect(lx + 8 + i * 7, ly + 8, lx + 8 + i * 7 + (1 + int(d) % 3), ly + 50, (20, 20, 20))
    c.text(lx + 6, ly + 58, sscc_s[:9], (0, 0, 0)); c.text(lx + 6, ly + 70, sscc_s[9:], (0, 0, 0))
    if code == "DENT":
        c.shade_ellipse(box[0] + 50, box[1] + 130, 30, 22, 0.55)
    elif code == "CRUSH":
        c.poly([(box[2] - 50, box[3]), (box[2], box[3] - 60), (box[2], box[3])], (110, 80, 50))
        c.line(box[2] - 70, box[3], box[2], box[3] - 80, (90, 60, 40), 2)
    elif code == "WET":
        c.shade_ellipse(box[0] + 110, box[1] + 120, 70, 50, 0.7)
    elif code == "TORN":
        pts = [(box[0] + 20 + i * 18, box[1] + 100 + (12 if i % 2 else -10)) for i in range(10)]
        for a, b in zip(pts, pts[1:]):
            c.line(a[0], a[1], b[0], b[1], (238, 230, 210), 3)
    if person:
        c.shade_ellipse(60, 80, 28, 34, 0.6); c.rect(30, 115, 92, 260, (30, 50, 90))
    return c


def label_closeup(sscc_s, consignee, seed):
    c = imgkit.Canvas(480, 360, (176, 130, 82))
    c.rect(24, 16, 456, 344, (250, 250, 246))
    c.text(40, 28, "FROM: MAASVLAKTE FULFILMENT BV, RIDDERKERK", (0, 0, 0))
    c.text(40, 44, "SSCC (00) " + sscc_s, (0, 0, 0))
    for i, d in enumerate("00" + sscc_s):
        c.rect(40 + i * 18, 60, 40 + i * 18 + 4 + int(d) % 5, 116, (10, 10, 10))
    x, y, w, h = ADDR_BOX
    c.rect(x, y, x + w, y + h, (235, 235, 228))
    for i, ln in enumerate(CONSIGNEE_ADDR[consignee]):
        c.text(x + 8, y + 10 + i * 24, ln, (0, 0, 0), 2)
    c.text(x + 8, y + 84, "TEL 06-" + f"{(seed * 7919) % 100000000:08d}", (0, 0, 0), 2)
    c.text(40, 260, "COLLI 1/1   GEWICHT 12.4 KG", (0, 0, 0))
    c.text(40, 280, "ROUTE NL-ZW-07", (0, 0, 0))
    return c


# ------------------------------------------------------------------------------------------------ model
def build():
    scans, photos = [], []
    for key, serial, cons, cust, evs, ph in P:
        s = sscc(serial)
        for cp, tm, dev in evs:
            scans.append(dict(parcel=key, sscc=s, cons=cons, cp=cp, t=t(tm), dev=dev, user=USERS[dev]))
        evmap = {cp: (t(tm), dev) for cp, tm, dev in evs}
        nth = {}
        for cp, dt, dev, naming, code, extra in ph:
            st, sdev = evmap[cp]
            dev = dev or sdev
            real = st + dt
            nth[cp] = nth.get(cp, 0) + 1
            photos.append(dict(parcel=key, sscc=s, cons=cons, cust=cust, cp=cp, real=real, dev=dev, naming=naming,
                               code=code, extra=extra, exif=real + skew(dev, real), seq=nth[cp]))
    for key, tm, dev, serial, code, why in STRAYS:
        real = t(tm)
        photos.append(dict(parcel=key, sscc=sscc(serial), cons=None, cust=None, cp=None, real=real, dev=dev,
                           naming="sscc", code=code, extra={"stray": why}, exif=real + skew(dev, real), seq=1))
    for p in photos:
        ts = hms(p["exif"]).replace(":", "")
        ref = {"sscc": "_" + p["sscc"], "00": "_00" + p["sscc"], "none": "", "cons": "_" + (p["cons"] or "")}[p["naming"]]
        p["file"] = f"IMG_{DAY.replace('-', '')}_{ts}_{p['dev']}{ref}.jpg"
    names = [p["file"] for p in photos]
    assert len(names) == len(set(names)), "duplicate photo names"
    return scans, photos


def ref_sscc(p):
    return p["sscc"] if p["naming"] in ("sscc", "00") else None


def match(photos, scans, corrected=False, device_link=False):
    """-> {file: (sscc, cp)} plus unmatched {file: why} and ambiguous [file]."""
    by_sscc = {}
    for e in scans:
        by_sscc.setdefault(e["sscc"], []).append(e)
    out, unmatched, ambiguous = {}, {}, []
    for p in photos:
        if p["extra"].get("late"):
            continue
        when = p["exif"] - (skew(p["dev"], p["real"]) if corrected else 0)
        s = ref_sscc(p)
        if s is not None:
            evs = by_sscc.get(s)
            if not evs:
                unmatched[p["file"]] = "unknown parcel"; continue
            near = sorted((abs(e["t"] - when), e["t"], e["cp"]) for e in evs if abs(e["t"] - when) <= WINDOW)
            if not near:
                unmatched[p["file"]] = "no scan within 5 minutes"; continue
            out[p["file"]] = (s, near[0][2])
        elif device_link:
            cand = [e for e in scans if e["dev"] == p["dev"] and abs(e["t"] - when) <= WINDOW
                    and (p["naming"] != "cons" or e["cons"] == p["cons"])]
            parcels = {e["sscc"] for e in cand}
            if len(parcels) == 1:
                e = min(cand, key=lambda e: (abs(e["t"] - when), e["t"]))
                out[p["file"]] = (e["sscc"], e["cp"])
            elif len(parcels) > 1:
                ambiguous.append(p["file"])
            else:
                unmatched[p["file"]] = "no scan on that handheld within 5 minutes"
        else:
            unmatched[p["file"]] = "no SSCC in the file name"
    return out, unmatched, ambiguous


def checkpoint_photos(assign):
    res = {}
    for f, (s, cp) in sorted(assign.items()):
        res.setdefault(s, {}).setdefault(cp, []).append(f)
    return res


def call(sscc_s, assign, codes, reached, disputes=False, gaps=True):
    """first-damage call for one parcel. codes: file -> {coder: code}."""
    status = {}
    for cp in reached:
        files = [f for f, (s, c) in assign.items() if s == sscc_s and c == cp]
        if not files:
            status[cp] = "NONE"; continue
        st = "OK"
        for f in files:
            views = set(codes.get(f, {}).values())
            dmg = bool(views & DAMAGE); ok = "OK" in views
            if dmg and ok and disputes:
                st = "DISPUTED" if st != "DAMAGED" else st
            elif dmg:
                st = "DAMAGED"
        status[cp] = st
    first = next((cp for cp in reached if status[cp] == "DAMAGED"), None)
    if first is None:
        return dict(first_damage="NONE", last_ok="-", certainty="-", status=status)
    before = reached[:reached.index(first)]
    last_ok = next((cp for cp in reversed(before) if status[cp] == "OK"), None)
    between = before[before.index(last_ok) + 1:] if last_ok else before
    if not gaps:
        cert = "-"
    elif any(status[c] == "DISPUTED" for c in between):
        cert = "DISPUTED"
    elif first == "IN" or (last_ok is not None and not between):
        cert = "CERTAIN"
    else:
        cert = "UNCERTAIN"
    return dict(first_damage=first, last_ok=last_ok or "NONE", certainty=cert, status=status)


# ------------------------------------------------------------------------------------------------ writers
def csv_text(rows, header, delim=","):
    b = io.StringIO()
    w = csv.writer(b, delimiter=delim, lineterminator="\n")
    w.writerow(header); w.writerows(rows)
    return b.getvalue()


def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


def exif_for(p, gps):
    local = p["exif"]
    dt = f"{DAY.replace('-', ':')} {hms(local)}"
    offset = None if p["dev"] in OLD_APP else "+01:00"
    soft = "Capture 2.9" if p["dev"] in OLD_APP else "Capture 3.4"
    return imgkit.exif_app1("Zebra Technologies", "TC52", soft, dt, offset, GPS if gps else None, 480, 360)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "claims", Path(o.truth), Path(o.check_inputs)
    scans, photos = build()
    ix = {p["file"]: p for p in photos}

    # ---- photos (main folder + late folder)
    for i, p in enumerate(photos):
        img = scene(p["cp"] or "PK", p["code"], p["sscc"], i, person=bool(p["extra"].get("withhold")))
        sub = "late_2026-11-05" if p["extra"].get("late") else "photos_2026-11-03"
        write(S / sub / p["file"], imgkit.jpeg(img, 80, exif_for(p, p["dev"] in GPS_ON)))
    # ---- label close-ups taken at the claims desk on 4 Nov (TC52-03, location on)
    labels = []
    for k, key in enumerate(REDACT_LABELS):
        par = next(x for x in P if x[0] == key)
        s = sscc(par[1])
        local = t("09:12:00") + 95 * k
        f = f"IMG_20261104_{hms(local).replace(':', '')}_TC52-03_{s}.jpg"
        dt = f"2026:11:04 {hms(local)}"
        app1 = imgkit.exif_app1("Zebra Technologies", "TC52", "Capture 3.4", dt, "+01:00", GPS, 480, 360)
        write(S / "labels_2026-11-04" / f, imgkit.jpeg(label_closeup(s, par[3], k + 1), 85, app1))
        labels.append(dict(parcel=key, file=f, sscc=s))
    marks = [[L["file"], *ADDR_BOX, "sdewit", "2026-11-04 09:40"] for L in labels]
    write(S / "redact-marks.csv", csv_text(marks, ["photo", "x", "y", "w", "h", "marked_by", "marked_at"]))

    # ---- WMS scan export (UTC, semicolons, Dutch header names)
    rows = []
    for n, e in enumerate(sorted(scans, key=lambda e: (e["t"], e["sscc"])), 1):
        u = e["t"] - TZ
        rows.append([f"EV{20261103000 + n}", e["sscc"], e["cons"], [k for k, v in SHORT.items() if v == e["cp"]][0],
                     f"{DAY}T{hms(u)}Z", e["dev"], e["user"], {"IN": "DOCK-03", "PA": "R-12-04-B", "PK": "PICK-Z2",
                                                              "OB": "OUT-LANE-5", "HO": "DOCK-07"}[e["cp"]]])
    write(S / "scans_2026-11-03.csv", csv_text(rows, ["EventId", "SSCC", "Zending", "Checkpoint", "ScanTijdUTC",
                                                      "Device", "Gebruiker", "Locatie"], ";"))
    # ---- condition codes
    write(S / "condition-codes.txt", CODES_TXT)
    coding, line_dmg = [], None
    cbase = t("08:55:00")
    for k, p in enumerate(sorted([p for p in photos if not p["extra"].get("late")], key=lambda p: p["file"])):
        at = f"2026-11-04 {hms(cbase + 40 * k)}"
        if p["extra"].get("recode_from"):
            coding.append([p["file"], p["extra"]["recode_from"], "joost.v", at, ""])
            at = f"2026-11-04 {hms(cbase + 40 * k + 20)}"
            coding.append([p["file"], p["code"], "joost.v", at, "corrected, wrong photo"])
            continue
        note = ("withhold: " + p["extra"]["withhold"]) if p["extra"].get("withhold") else ""
        coding.append([p["file"], p["code"], "joost.v", at, note])
    # legacy code from the old paper form -> refused with its line
    stray = next(p for p in photos if p["parcel"] == "P12" and p["cp"] == "PK")
    coding.append([stray["file"], "DMG", "joost.v", "2026-11-04 10:02:00", "old form code"])
    line_dmg = len(coding) + 1
    write(S / "coding_2026-11-04.csv", csv_text(coding, ["photo", "code", "coder", "coded_at", "note"]))
    # second coder (s6): Fatima's pass over selected photos
    fat = []
    for p in photos:
        if p["extra"].get("disputed_by_fatima"):
            fat.append([p["file"], p["extra"]["disputed_by_fatima"], "fatima.e", "2026-11-05 08:31:00", "dent left side, under tape"])
    for key, cp, code in (("P04", "OB", "DENT"), ("P02", "PK", "DENT"), ("P09", "HO", "TORN")):
        p = next(p for p in photos if p["parcel"] == key and p["cp"] == cp)
        fat.append([p["file"], code, "fatima.e", "2026-11-05 08:40:00", ""])
    write(S / "coding_fatima_2026-11-05.csv", csv_text(fat, ["photo", "code", "coder", "coded_at", "note"]))
    # the late photos, coded by Joost when they came in (s9)
    late_rows = [[p["file"], p["code"], "joost.v", "2026-11-05 14:02:00", "late upload from handheld"] for p in photos
                 if p["extra"].get("late")]
    write(S / "coding_late_2026-11-05.csv", csv_text(late_rows, ["photo", "code", "coder", "coded_at", "note"]))
    # devices (s7)
    dev_rows = [["TC52-02", "21086522500102", "0", "2026-11-03 00:00", "app 2.9, no time zone in photos"],
                ["TC52-03", "21086522500103", "0", "2026-11-03 00:00", ""],
                ["TC52-04", "21086522500104", "+90", "2026-11-03 00:00", "resynced 12:00 after reboot"],
                ["TC52-04", "21086522500104", "0", "2026-11-03 12:00", ""],
                ["TC52-07", "21086522500107", "+240", "2026-11-03 00:00", "runs 4 min fast (checked against the dock clock)"],
                ["TC52-11", "21086522500111", "-150", "2026-11-03 00:00", "2.5 min slow"]]
    write(S / "device-clocks.csv", csv_text(dev_rows, ["device", "serial", "seconds_ahead", "valid_from_local", "note"]))
    # decisions recorded on 5 Nov (s9), from the claims-desk spreadsheet
    # carrier claim form requirements (s10)
    write(S / "carrier-claim-requirements.txt", CARRIER_REQ)

    # ---- truth
    T.mkdir(parents=True, exist_ok=True)
    reached = {}
    for e in scans:
        reached.setdefault(e["sscc"], []).append(e["cp"])
    reached = {s: [c for c in ["IN", "PA", "PK", "OB", "HO"] if c in cps] for s, cps in reached.items()}
    parcels = {sscc(x[1]): x[0] for x in P}
    keyof = {x[0]: sscc(x[1]) for x in P}

    def codes_from(rows, upto=None):
        cur = {}
        for f, code, coder, at, note in rows:
            if code not in {"OK"} | DAMAGE:
                continue
            cur.setdefault(f, {})[coder] = code
        return cur

    a1, u1, amb1 = match(photos, scans)
    a2, u2, amb2 = match(photos, scans, device_link=True)
    a7, u7, amb7 = match(photos, scans, corrected=True, device_link=True)
    late = [p for p in photos if p["extra"].get("late")]
    a9 = dict(a7)
    for p in late:   # late photos carry their SSCC; matched with corrected times
        when = p["exif"] - skew(p["dev"], p["real"])
        evs = [e for e in scans if e["sscc"] == p["sscc"] and abs(e["t"] - when) <= WINDOW]
        e = min(evs, key=lambda e: (abs(e["t"] - when), e["t"]))
        a9[p["file"]] = (p["sscc"], e["cp"])
    c4 = codes_from(coding)
    c6 = codes_from(coding + fat)
    c9 = dict((k, dict(v)) for k, v in c6.items())
    for p in late:
        c9[p["file"]] = {"joost.v": p["code"]}

    def calls(assign, codes, disputes, gaps=True):
        return {parcels[s]: call(s, assign, codes, reached[s], disputes, gaps) for s in sorted(parcels)}

    tw = lambda n, obj: (T / n).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")
    cpname = {v: k for k, v in SHORT.items()}
    tw("s1_import.json", dict(checkpoint_photos={parcels.get(s, s): {cpname[c]: fs for c, fs in d.items()}
                                                 for s, d in checkpoint_photos(a1).items()},
                              unmatched=u1, sscc={k: v for k, v in keyof.items()},
                              photo_count=len([p for p in photos if not p["extra"].get("late")]),
                              p02_files=[p["file"] for p in photos if p["parcel"] == "P02"]))
    tw("s2_link.json", dict(checkpoint_photos={parcels.get(s, s): {cpname[c]: fs for c, fs in d.items()}
                                               for s, d in checkpoint_photos(a2).items()},
                            unmatched=u2, ambiguous=amb2))
    def match_csv(assign, unmatched, ambiguous):
        rows = [[sc, cpname[c], f] for f, (sc, c) in assign.items()]
        rows += [["", "UNMATCHED", f] for f in unmatched] + [["", "AMBIGUOUS", f] for f in ambiguous]
        return csv_text(sorted(rows, key=lambda r: r[2]), ["sscc", "checkpoint", "photo"])
    (T / "s1_matches.csv").write_text(match_csv(a1, u1, amb1))
    (T / "s2_matches.csv").write_text(match_csv(a2, u2, amb2))
    (T / "s7_matches.csv").write_text(match_csv(a7, u7, amb7))
    c4calls = calls(a2, c4, False, gaps=False)
    tw("s4_first_damage.json", dict(calls={k: {x: v[x] for x in ("first_damage", "last_ok")} for k, v in c4calls.items()},
                                    refused_line=line_dmg, refused_code="DMG"))
    c5 = calls(a2, c4, False)
    tw("s5_gaps.json", dict(calls={k: {x: v[x] for x in ("first_damage", "last_ok", "certainty")} for k, v in c5.items()},
                            no_evidence={k: [cpname[c] for c, st in v["status"].items() if st == "NONE"] for k, v in c5.items()}))
    c6c = calls(a2, c6, True)
    p03pa = next(p["file"] for p in photos if p["parcel"] == "P03" and p["cp"] == "PA")
    tw("s6_disputes.json", dict(calls={k: {x: v[x] for x in ("first_damage", "last_ok", "certainty")} for k, v in c6c.items()},
                                disputed_photo=p03pa, views=c6[p03pa]))
    c7 = calls(a7, c6, True)
    p06pa = next(p["file"] for p in photos if p["parcel"] == "P06" and p["cp"] == "PA")
    p12ho = next(p["file"] for p in photos if p["parcel"] == "P12" and p["cp"] == "HO")
    tw("s7_clocks.json", dict(calls={k: {x: v[x] for x in ("first_damage", "last_ok", "certainty")} for k, v in c7.items()},
                              p06_pa_photo=p06pa, p06_pa_raw_checkpoint=cpname[a2[p06pa][1]] if p06pa in a2 else None,
                              p06_pa_corrected_checkpoint=cpname[a7[p06pa][1]], p12_ho_photo=p12ho,
                              p12_ho_corrected_checkpoint=cpname[a7[p12ho][1]],
                              corrected_local={p["file"]: hms(p["real"]) for p in photos if p["dev"] in OFFSETS
                                               and not p["extra"].get("late")}))
    # decisions recorded 5 Nov from the s7 view; the late photos change P05 and P07
    dec_rows = []
    for key, by in (("P02", "sdewit"), ("P05", "sdewit"), ("P07", "joost.v"), ("P09", "sdewit")):
        v = c7[key]
        dec_rows.append([keyof[key], key and f"C-{110 + int(key[1:])}", "2026-11-05 11:20", by, v["first_damage"],
                         v["last_ok"], v["certainty"]])
    write(S / "claims-desk-decisions.csv", csv_text(dec_rows, ["sscc", "claim", "decided_at", "decided_by",
                                                               "first_damage", "last_ok", "certainty"]))
    c9c = calls(a9, c9, True)
    stale = sorted(k for k, *_ in [(r[0],) for r in dec_rows]
                   if (c9c[parcels[k]]["first_damage"], c9c[parcels[k]]["last_ok"], c9c[parcels[k]]["certainty"])
                   != tuple(next(r for r in dec_rows if r[0] == k)[4:7]))
    tw("s9_late.json", dict(calls={k: {x: v[x] for x in ("first_damage", "last_ok", "certainty")} for k, v in c9c.items()},
                            stale=[parcels[s] for s in stale], stale_sscc=stale, late=[p["file"] for p in late],
                            late_checkpoints={p["file"]: cpname[a9[p["file"]][1]] for p in late}))
    # ---- s8 redaction truth + s10 packet truth
    lab_sha = {}
    for L in labels:
        lab_sha[L["file"]] = hashlib.sha256((S / "labels_2026-11-04" / L["file"]).read_bytes()).hexdigest()
    tw("s8_redaction.json", dict(labels=[L["file"] for L in labels], box=ADDR_BOX, original_sha256=lab_sha,
                                 original_sha256_list=[lab_sha[L["file"]] for L in labels],
                                 gps_photos=sorted(p["file"] for p in photos if p["dev"] in GPS_ON)))
    p09 = [p for p in photos if p["parcel"] == "P09"]
    inc = sorted(p["file"] for p in p09 if not p["extra"].get("withhold"))
    withheld = [p["file"] for p in p09 if p["extra"].get("withhold")]
    sha = {}
    for p in p09:
        sub = "late_2026-11-05" if p["extra"].get("late") else "photos_2026-11-03"
        sha[p["file"]] = hashlib.sha256((S / sub / p["file"]).read_bytes()).hexdigest()
    tw("s10_packet.json", dict(claim="C-119", sscc=keyof["P09"], included=inc, withheld=withheld,
                               withheld_sha256=[sha[f] for f in withheld], included_sha256_gps_free=[sha[f] for f in inc if ix[f]["dev"] not in GPS_ON],
                               included_gps=[f for f in inc if ix[f]["dev"] in GPS_ON],
                               label=next(L["file"] for L in labels if L["parcel"] == "P09"),
                               call=c9c["P09"]["first_damage"], last_ok=c9c["P09"]["last_ok"]))
    # ---- check-time inputs (never staged)
    C.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).resolve().parent / "jpegprobe.py", C / "jpegprobe.py")
    bad = csv_text([[stray["file"], "dented", "joost.v", "2026-11-04 10:10:00", ""],
                    [photos[0]["file"], "OK", "", "2026-11-04 10:11:00", "no coder"]],
                   ["photo", "code", "coder", "coded_at", "note"])
    write(C / "coding_bad.csv", bad)
    print("photos", len(photos), "labels", len(labels), "ambiguous", amb2, "unmatched s2", u2)
    for k in sorted(c7):
        print(k, c4calls[k]["first_damage"], c5[k]["certainty"], c6c[k]["certainty"], c7[k]["first_damage"], c7[k]["certainty"], c9c[k]["first_damage"], c9c[k]["certainty"])
    print("stale", stale)


CODES_TXT = """# Condition codes for handheld photos (claims desk, agreed with the shift leads, Oct 2026)
# code   meaning
OK       no visible damage
DENT     dent or puncture, carton still closed
CRUSH    crushed corner or edge, carton deformed
WET      water staining or wet carton
TORN     outer carton torn or split, contents may be exposed
# The old paper form used DMG for everything; do not use it any more.
"""

CARRIER_REQ = """Claim packet requirements (from the carrier's claims department, mail of 21-10-2026)

1. One packet per claim, as a ZIP named after the claim number.
2. Photos as JPEG, baseline (our portal does not open progressive JPEGs), no larger than 2 MB each.
3. A timeline of the parcel: checkpoint, scan time (local time), photo file names.
4. A list of SHA-256 checksums of every file in the packet (sha256sum format).
5. Personal data of third parties must be removed (addresses other than ours, phone numbers, faces).
   Tell us which photos you withheld and why; do not send them.
6. Location data in photo metadata must be removed.
"""

if __name__ == "__main__":
    main()
