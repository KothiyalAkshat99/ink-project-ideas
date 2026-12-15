#!/usr/bin/env python3
"""Seeded generator for the legible card (exhibition label legibility audit, Sala 12).

Writes Sofia's folder (samples/sala12/...), the check-time inputs (check_inputs/) and the truth (truth/).
Run from the asset folder:  python3 -I gen/legible_gen.py --out . --seed 1210
Needs numpy 2.3.x and Pillow 12.1.x (generator side only; the product never sees them) and the two Source Sans 3
TTFs in gen/fonts/ (SIL OFL 1.1). Everything else is stdlib. Same seed + same library versions -> same bytes.
"""
import argparse
import io
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_REG = os.path.join(HERE, "fonts", "SourceSans3-Regular.ttf")
FONT_SEMI = os.path.join(HERE, "fonts", "SourceSans3-Semibold.ttf")
PT_MM = 25.4 / 72.0
# OS/2 metrics of the two fonts (units per em 1000): capHeight 660 both, xHeight 486 regular / 491 semibold
CAP = {"semibold": 0.660, "regular": 0.660}
XH = {"semibold": 0.491, "regular": 0.486}

TRIPOD_V1 = 1300.0       # mm, DISTO on the tripod thread, visit 1
TRIPOD_V2 = 1250.0       # visit 2 (tripod legs were shortened; written in the visit-2 note)
EYE = {"S": 1600.0, "W": 1150.0}   # standing / seated (wheelchair) eye heights, from the standard

# ----------------------------------------------------------------------------------------------- labels
# id: title, body lines (it + en), credit, mount (wall|lectern), tilt deg, panel mm (w,h), title pt, body pt,
#     credit pt, actual centre height mm, centre height in the installation list, print scale, body text scale in the
#     SVG (Illustrator text-frame transform), case (behind glass)
LABELS = {
    "L12-01": dict(title="Sala 12 · Bologna etrusca", body=[
        "Tra il IX e il IV secolo a.C. Felsina fu il maggiore centro etrusco",
        "a nord dell'Appennino. Le tombe delle necropoli Arnoaldi, Benacci",
        "e Certosa hanno restituito i materiali esposti in questa sala.",
        "Between the 9th and 4th centuries BC Felsina was the largest",
        "Etruscan town north of the Apennines."],
        credit="Allestimento 2025 · Ala nuova, primo piano",
        mount="wall", tilt=0.0, panel=(700, 400), tpt=96, bpt=36, cpt=16, hc=1450.0, hc_list=1450.0,
        scale=1.0, bscale=1.0, case=False),
    "L12-02": dict(title="Stele funeraria felsinea", body=[
        "Arenaria, fine V secolo a.C.",
        "Il defunto parte per l'aldilà su un carro",
        "guidato da un demone alato.",
        "Sandstone grave marker, late 5th century BC."],
        credit="Inv. MCA-ETR 1914 · Necropoli della Certosa, scavi 1871",
        mount="wall", tilt=0.0, panel=(320, 180), tpt=48, bpt=20, cpt=12, hc=1500.0, hc_list=1500.0,
        scale=1.0, bscale=1.0, case=False),
    "L12-03": dict(title="Corredo della tomba Benacci 34", body=[
        "Ceramica, bronzo e ambra, VIII secolo a.C.",
        "Il corredo di una donna: fibule, fusaiole,",
        "un rasoio lunato e vasi per il banchetto.",
        "Grave goods of a woman, 8th century BC."],
        credit="Inv. MCA-ETR 3402-3417 · Scavi Benacci 1874",
        mount="lectern", tilt=35.0, panel=(420, 240), tpt=54, bpt=24, cpt=13, hc=1000.0, hc_list=1000.0,
        scale=1.0, bscale=1.0, case=False),
    "L12-04": dict(title="Askos a forma di anatra", body=[
        "Bucchero, metà del VI secolo a.C.",
        "Vaso per versare olio profumato,",
        "dalla tomba Arnoaldi 106.",
        "Duck-shaped pouring vessel, mid 6th century BC."],
        credit="Inv. MCA-ETR 1170 · Vetrina 12.3",
        mount="wall", tilt=0.0, panel=(320, 180), tpt=48, bpt=24, cpt=12, hc=1350.0, hc_list=1350.0,
        scale=1.0, bscale=1.0, case=True),
    "L12-05": dict(title="Specchio in bronzo inciso", body=[
        "Bronzo, inizio IV secolo a.C.",
        "Sul retro, il giudizio di Paride",
        "inciso a bulino.",
        "Engraved bronze mirror, early 4th century BC."],
        credit="Inv. MCA-ETR 2083 · Necropoli Arnoaldi",
        mount="wall", tilt=0.0, panel=(320, 180), tpt=54, bpt=26, cpt=12, hc=1400.0, hc_list=1400.0,
        scale=0.90, bscale=1.0, case=False),
    "L12-06": dict(title="Fibule e ornamenti", body=[
        "Bronzo e ambra baltica, VIII-VII secolo a.C.",
        "Spille per vesti e collane",
        "dalle tombe femminili di Villanova.",
        "Brooches and amber necklaces, 8th-7th century BC."],
        credit="Inv. MCA-ETR 512-548 · Scavi Gozzadini",
        mount="wall", tilt=0.0, panel=(320, 180), tpt=48, bpt=26, cpt=12, hc=1470.0, hc_list=1550.0,
        scale=1.0, bscale=0.90, case=False),
    "L12-07": dict(title="Cratere attico a figure rosse", body=[
        "Ceramica attica, 440-430 a.C.",
        "Importato da Atene, usato per mescolare",
        "acqua e vino durante il simposio.",
        "Attic red-figure krater, 440-430 BC."],
        credit="Inv. MCA-ETR 2470 · Tomba Certosa 271",
        mount="lectern", tilt=35.0, panel=(420, 240), tpt=54, bpt=18, cpt=13, hc=950.0, hc_list=950.0,
        scale=1.0, bscale=1.0, case=False),
    "L12-08": dict(title="Monete della zecca di Felsina", body=[
        "Argento e bronzo, III-II secolo a.C.",
        "Le prime monete coniate a Bologna",
        "dopo la conquista dei Galli Boi.",
        "Coins struck at Bologna, 3rd-2nd century BC."],
        credit="Inv. MCA-NUM 77-91 · Collezione Palagi",
        mount="wall", tilt=0.0, panel=(320, 180), tpt=48, bpt=24, cpt=12, hc=1600.0, hc_list=1600.0,
        scale=1.0, bscale=1.0, case=False),
}

# floor marks: id, label, type (S standing line / W wheelchair position), true horizontal distance mm, place note
MARKS = [
    ("P01", "L12-01", "S", 1800.0, ""), ("P02", "L12-01", "W", 1950.0, ""),
    ("P03", "L12-02", "S", 1200.0, ""), ("P04", "L12-02", "W", 1450.0, "gradino davanti alla parete"),
    ("P05", "L12-03", "S", 650.0, ""), ("P06", "L12-03", "W", 700.0, ""),
    ("P07", "L12-04", "S", 1000.0, ""), ("P08", "L12-04", "W", 1150.0, ""),
    ("P09", "L12-05", "S", 1100.0, ""), ("P10", "L12-05", "W", 1250.0, ""),
    ("P11", "L12-06", "S", 1000.0, ""), ("P12", "L12-06", "W", 1100.0, ""),
    ("P13", "L12-07", "S", 750.0, ""), ("P14", "L12-07", "W", 800.0, ""),
    ("P15", "L12-08", "S", 1300.0, ""), ("P16", "L12-08", "W", 1500.0, ""),
    ("P17", "L12-01", "S", 4600.0, "porta d'ingresso"), ("P18", "L12-06", "W", 2400.0, "panca centrale"),
]
OBSTRUCTED = {"P12": "plinto del busto (Vetrina 12.5)", "P18": "plinto del busto (Vetrina 12.5)",
              "P17": "visitatori in fila alla porta, vetrina 12.1"}
MOVE_V2 = {"L12-04": 400.0}     # visit 2: the case with L12-04 moved 400 mm further back

STANDARD = {"title": 20.0, "body": 11.0}   # arcmin, x-height visual angle (set in standard_testi_accessibili.yaml)

# s9: revised layout (planned, not built) -- rev2 SVGs and planned positions
REV2 = {"L12-02": dict(bpt=26, credit="Inv. MCA-ETR 1914 · Necropoli della Certosa, scavi 1871 · rev. 2"),
        "L12-05": dict(scale=1.0, credit="Inv. MCA-ETR 2083 · Necropoli Arnoaldi · rev. 2 (ristampa al 100%)")}
PLANNED = {"P07": 1000.0, "P08": 1150.0,          # L12-04 case back to its October place
           "P05": 1000.0, "P06": 1300.0}          # lectern L12-03 pulled back for a wheelchair turning circle
PLANNED_HC = {"L12-08": 1450.0}                   # coins label lowered 150 mm

PHOTOS = [  # file, label, yaw, pitch, roll (deg), blur radius, fill fraction, special, seed
    ("IMG_4821.JPG", "L12-01", 4.0, -2.0, 0.6, 0.7, 0.86, "", 11),
    ("IMG_4822.JPG", "L12-02", -3.0, 1.5, -0.8, 0.7, 0.84, "", 12),
    ("IMG_4823.JPG", "L12-03", 2.0, 3.0, 0.4, 0.7, 0.84, "", 13),
    ("IMG_4824.JPG", "L12-04", -5.0, -1.0, 0.0, 0.8, 0.82, "glass", 14),
    ("IMG_4825.JPG", "L12-05", 3.0, 2.0, 1.0, 0.7, 0.84, "", 15),
    ("IMG_4826.JPG", "L12-06", -2.0, -2.5, -0.5, 0.7, 0.84, "", 16),
    # s7: poor captures
    ("IMG_4907.JPG", "L12-07", 38.0, 4.0, 1.5, 0.8, 0.80, "", 17),
    ("IMG_4908.JPG", "L12-07", 2.0, 1.0, 0.5, 4.5, 0.84, "", 18),
    ("IMG_4909.JPG", "L12-08", 3.0, 1.0, 0.0, 0.7, 0.84, "cardcut", 19),
]
HIDDEN_PHOTOS = [("IMG_5001.JPG", "L12-02", 14.0, -3.0, 1.2, 0.8, 0.70, "", 21)]

IMG_W, IMG_H = 2400, 1600
K = 5.0   # canvas px per mm on the label plane


# ----------------------------------------------------------------------------------------------- helpers
def r3(x):
    return float(f"{x:.3f}")


def r2(x):
    return float(f"{x:.2f}")


def write(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(data)
    else:
        with open(path, "wb") as f:
            f.write(data)


def jdump(path, obj):
    write(path, json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


def it_num(x, nd):
    return f"{x:.{nd}f}".replace(".", ",")


def sizes(lab, rev=None):
    """designed (pt) and printed (mm) letter heights per role."""
    d = dict(LABELS[lab])
    if rev:
        d.update(rev)
    bpt_eff = d["bpt"] * d["bscale"]
    out = {}
    for role, pt, w in (("title", d["tpt"], "semibold"), ("body", bpt_eff, "regular")):
        em = pt * PT_MM
        out[role] = dict(pt=r2(pt), cap_mm_design=r3(em * CAP[w]), x_mm_design=r3(em * XH[w]),
                         cap_mm_print=r3(em * CAP[w] * d["scale"]), x_mm_print=r3(em * XH[w] * d["scale"]))
    return out


def angle_arcmin(h_mm, d_mm, phi_deg):
    return 2.0 * math.degrees(math.atan(h_mm * math.cos(math.radians(phi_deg)) / (2.0 * d_mm))) * 60.0


def geometry(H, hc, eye, tilt):
    d = math.hypot(H, hc - eye)
    beta = math.degrees(math.atan2(eye - hc, H))   # + = eye above the label centre (looking down)
    phi = abs(beta - tilt)
    return d, beta, phi


# ----------------------------------------------------------------------------------------------- DISTO export
def disto_rows(rng, tripod, move=None, dropped=(), reshoot=None):
    rows = []
    for mid, lab, typ, H, place in MARKS:
        if mid in dropped:
            continue
        H = H + (move or {}).get(lab, 0.0)
        dh = LABELS[lab]["hc"] - tripod
        S = math.hypot(H, dh)
        inc = math.degrees(math.atan2(dh, H))
        S_m = round(S / 1000.0 + rng.choice([-0.001, 0.0, 0.0, 0.001]), 3)
        inc_r = round(inc, 1)
        Hm = round(S_m * math.cos(math.radians(inc_r)), 3)
        hm = round(S_m * math.sin(math.radians(inc_r)), 3)
        rows.append(dict(mark=mid, label=lab, typ=typ, place=place, S=S_m, inc=inc_r, H=Hm, h=hm))
    return rows


def disto_csv_v1(rows, date, rng):
    """Leica DISTO Plan app export (Italian phone, UTF-8 with BOM, ';', decimal comma, CRLF)."""
    out = ["Leica DISTO Plan;Esportazione misure", "Progetto;Sala 12 - Ala nuova - rilievo leggibilità",
           "Dispositivo;DISTO X4 (S/N 2154 0387)", f"Data esportazione;{date} 17:06", "",
           "N.;Data;Ora;Modalità;Distanza;Unità;Inclinazione [°];Dist. orizzontale;Altezza;Nota"]
    t = 10 * 3600 + 2 * 60 + 11
    n = 0
    rows_out = []
    mm_block = {"P09", "P10", "P11", "P12"}     # she switched the unit to mm for a while
    for r in rows:
        t += rng.randint(70, 260)
        lab = r["label"] if r["mark"] != "P10" else r["label"].lower()
        note = f"{r['mark']} {lab} {'in piedi' if r['typ'] == 'S' else 'seduto'}"
        if r["place"]:
            note += f" - {r['place']}"
        if r["mark"] == "P08":   # first shot hit the case glass: a short distance, re-shot right after
            n += 1
            bad = round(r["S"] - 0.287, 3)
            rows_out.append([str(n), date, hms(t), "Smart Horizontal", it_num(bad, 3), "m", it_num(r["inc"], 1),
                             it_num(bad * math.cos(math.radians(r["inc"])), 3),
                             it_num(bad * math.sin(math.radians(r["inc"])), 3), note])
            t += 41
        if r["mark"] == "P13":   # a plain distance shot before switching mode: no inclination, not usable
            n += 1
            rows_out.append([str(n), date, hms(t), "Distanza", it_num(r["S"], 3), "m", "", "", "", note])
            t += 35
        n += 1
        if r["mark"] in mm_block:
            rows_out.append([str(n), date, hms(t), "Smart Horizontal", str(int(round(r["S"] * 1000))), "mm",
                             it_num(r["inc"], 1), str(int(round(r["H"] * 1000))), str(int(round(r["h"] * 1000))),
                             note])
        else:
            rows_out.append([str(n), date, hms(t), "Smart Horizontal", it_num(r["S"], 3), "m", it_num(r["inc"], 1),
                             it_num(r["H"], 3), it_num(r["h"], 3), note])
    out += [";".join(x) for x in rows_out]
    return "﻿" + "\r\n".join(out) + "\r\n"


def disto_csv_v2(rows, date, rng):
    """Visit 2: the app updated (v3.x) and the phone was set to English: new header, extra column, '.' decimals."""
    out = ["Leica DISTO Plan;Measurement export", "Project;Sala 12 - Ala nuova - visita 2",
           "Device;DISTO X4 (S/N 2154 0387)", f"Exported;{date} 15:48", "",
           "No.;Date;Time;Mode;Distance;Unit;Tilt [°];Horizontal distance;Height;Reference;Note"]
    t = 9 * 3600 + 41 * 60 + 5
    for i, r in enumerate(rows, 1):
        t += rng.randint(60, 240)
        note = f"{r['mark']} {r['label']} {'in piedi' if r['typ'] == 'S' else 'seduto'}"
        if r["place"]:
            note += f" - {r['place']}"
        out.append(";".join([str(i), date, hms(t), "Smart Horizontal", f"{r['S']:.3f}", "m", f"{r['inc']:.1f}",
                             f"{r['H']:.3f}", f"{r['h']:.3f}", "Tripod", note]))
    return "﻿" + "\r\n".join(out) + "\r\n"


def disto_csv_ft(rows, date):
    """check-time variant: same visit-1 shots exported with the unit set to ft (DISTO 'ft' decimal feet)."""
    out = ["Leica DISTO Plan;Esportazione misure", "Progetto;Sala 12 - prova unità",
           "Dispositivo;DISTO X4 (S/N 2154 0387)", f"Data esportazione;{date} 18:10", "",
           "N.;Data;Ora;Modalità;Distanza;Unità;Inclinazione [°];Dist. orizzontale;Altezza;Nota"]
    for i, r in enumerate(rows, 1):
        ft = 0.3048
        note = f"{r['mark']} {r['label']} {'in piedi' if r['typ'] == 'S' else 'seduto'}"
        out.append(";".join([str(i), date, "18:0%d:00" % (i % 10), "Smart Horizontal", it_num(r["S"] / ft, 2), "ft",
                             it_num(r["inc"], 1), it_num(r["H"] / ft, 2), it_num(r["h"] / ft, 2), note]))
    return "﻿" + "\r\n".join(out) + "\r\n"


def hms(t):
    return "%02d:%02d:%02d" % (t // 3600, (t // 60) % 60, t % 60)


# ----------------------------------------------------------------------------------------------- SVG artwork
def layout(lab, rev=None):
    """text lines with baseline positions (mm from panel top-left) and sizes (mm em) as designed."""
    d = dict(LABELS[lab])
    if rev:
        d.update(rev)
    m = 18.0 if d["panel"][0] < 500 else 30.0
    t_em = d["tpt"] * PT_MM
    b_em = d["bpt"] * PT_MM * d["bscale"]
    c_em = d["cpt"] * PT_MM
    lines = []
    y = m + t_em * CAP["semibold"]
    lines.append(("title", d["title"], m, y, t_em))
    y += t_em * 0.55 + b_em * 1.05
    for i, s in enumerate(d["body"]):
        if i:
            y += b_em * 1.22
        lines.append(("body", s, m, y, b_em))
    y = d["panel"][1] - m * 0.8
    lines.append(("credit", d["credit"], m, y, c_em))
    for role, text, x, yy, em in lines:   # everything must fit on the panel as designed
        f = ImageFont.truetype(FONT_SEMI if role == "title" else FONT_REG, 1000)
        assert x + f.getlength(text) * em / 1000.0 <= d["panel"][0] - m * 0.5, (lab, text)
    assert lines[-2][3] + 0.3 * b_em < y - c_em, (lab, "body runs into credit")
    return lines


def svg_artwork(lab, rev=None, nested=False):
    d = dict(LABELS[lab])
    if rev:
        d.update(rev)
    W, Hh = d["panel"]
    pw, ph = W / PT_MM, Hh / PT_MM
    m = 18.0 if W < 500 else 30.0
    lines = layout(lab, rev)
    s = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<svg id="Livello_1" data-name="Livello 1" xmlns="http://www.w3.org/2000/svg" '
         f'viewBox="0 0 {pw:.2f} {ph:.2f}">', '  <defs>', '    <style>',
         '      .cls-1 {', '        fill: #ede8da;', '      }', '',
         '      .cls-2 {', '        fill: #231f1c;', "        font-family: SourceSans3-Semibold, 'Source Sans 3';",
         f'        font-size: {d["tpt"]:g}px;', '        font-weight: 600;', '      }', '',
         '      .cls-3 {', '        fill: #231f1c;', "        font-family: SourceSans3-Regular, 'Source Sans 3';",
         f'        font-size: {d["bpt"]:g}px;', '      }', '',
         '      .cls-4 {', '        fill: #5b554f;', "        font-family: SourceSans3-Regular, 'Source Sans 3';",
         f'        font-size: {d["cpt"]:g}px;', '      }', '',
         '      .cls-5 {', '        letter-spacing: .01em;', '      }', '    </style>', '  </defs>',
         f'  <rect class="cls-1" width="{pw:.2f}" height="{ph:.2f}"/>']
    t = [x for x in lines if x[0] == "title"][0]
    s.append(f'  <text class="cls-2" transform="translate({t[2] / PT_MM:.2f} {t[3] / PT_MM:.2f})">'
             f'<tspan x="0" y="0">{esc(t[1])}</tspan></text>')
    body = [x for x in lines if x[0] == "body"]
    bx, by = body[0][2] / PT_MM, body[0][3] / PT_MM
    lead = d["bpt"] * 1.22
    last = ' class="cls-5"'
    tsp = "".join(f'<tspan x="0" y="{i * lead:.2f}"{last if i == len(body) - 1 else ""}>'
                  f'{esc(b[1])}</tspan>' for i, b in enumerate(body))
    if d["bscale"] != 1.0:
        tr = f'matrix({d["bscale"]:g} 0 0 {d["bscale"]:g} {bx:.2f} {by:.2f})'
    else:
        tr = f'translate({bx:.2f} {by:.2f})'
    body_el = f'<text class="cls-3" transform="{tr}">{tsp}</text>'
    if nested:   # check-time variant: body inside two groups, scale on the outer group
        s.append(f'  <g id="testo" transform="matrix(0.85 0 0 0.85 {bx * 0.15:.2f} {by * 0.15:.2f})">')
        s.append('    <g id="corpo">')
        s.append(f'      {body_el}')
        s.append('    </g>')
        s.append('  </g>')
    else:
        s.append(f'  {body_el}')
    c = [x for x in lines if x[0] == "credit"][0]
    s.append(f'  <text class="cls-4" transform="translate({c[2] / PT_MM:.2f} {c[3] / PT_MM:.2f})">'
             f'<tspan x="0" y="0">{esc(c[1])}</tspan></text>')
    s.append('</svg>')
    return "\n".join(s) + "\n"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace("'", "&#x27;")


# ----------------------------------------------------------------------------------------------- photos
def rot(yaw, pitch, roll):
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


def plane_canvas(lab, scene):
    """label plane in mm: panel at (60, 60); 120 mm card (100 mm 5x5 checker) to the right of the panel."""
    d = LABELS[lab]
    W, Hh = d["panel"]
    mg = 60.0
    card_x, card_y = mg + W + 40.0, mg + Hh - 120.0
    Wt, Ht = card_x + 120.0 + mg, max(Hh, 120.0) + 2 * mg
    img = Image.new("RGB", (int(Wt * K), int(Ht * K)), (66, 74, 82))
    dr = ImageDraw.Draw(img)
    sc = d["scale"]
    # printed panel (print scale shrinks the whole artwork; the panel board stays its size)
    dr.rectangle([mg * K, mg * K, (mg + W) * K, (mg + Hh) * K], fill=(237, 232, 218))
    for role, text, x, y, em in layout(lab):
        f = ImageFont.truetype(FONT_SEMI if role == "title" else FONT_REG, max(1, int(round(em * sc * K))))
        col = (35, 31, 28) if role != "credit" else (91, 85, 79)
        dr.text(((mg + x * sc) * K, (mg + y * sc) * K), text, font=f, fill=col, anchor="ls")
    # calibration card
    dr.rectangle([card_x * K, card_y * K, (card_x + 120) * K, (card_y + 120) * K], fill=(246, 246, 243))
    for i in range(5):
        for j in range(5):
            if (i + j) % 2 == 0:
                x0, y0 = card_x + 10 + 20 * i, card_y + 10 + 20 * j
                dr.rectangle([x0 * K, y0 * K, (x0 + 20) * K - 1, (y0 + 20) * K - 1], fill=(18, 18, 18))
    fsm = ImageFont.truetype(FONT_REG, int(3.2 * K))
    dr.text(((card_x + 10) * K, (card_y + 116.5) * K), "100 mm - stampare al 100%", font=fsm, fill=(60, 60, 60),
            anchor="ls")
    checker = [(card_x + 10, card_y + 10), (card_x + 110, card_y + 10), (card_x + 110, card_y + 110),
               (card_x + 10, card_y + 110)]
    centre = (Wt / 2.0, Ht / 2.0)
    return img, (Wt, Ht), checker, centre


def homography(R, f, Wt, Ht, centre, fill):
    Z = f * Wt / (fill * IMG_W)
    cw = np.array([centre[0], centre[1], 0.0])
    C = cw - Z * (R.T @ np.array([0.0, 0.0, 1.0]))
    Kc = np.array([[f, 0, IMG_W / 2.0], [0, f, IMG_H / 2.0], [0, 0, 1]])
    H = Kc @ np.column_stack([R[:, 0], R[:, 1], -R @ C])
    return H / H[2, 2], Z


def apply_h(H, x, y):
    v = H @ np.array([x, y, 1.0])
    return v[0] / v[2], v[1] / v[2]


def photo(spec, when, seed):
    fname, lab, yaw, pitch, roll, blur, fill, scene, s2 = spec
    rng = np.random.default_rng(seed * 1000 + s2)
    canvas, (Wt, Ht), checker, centre = plane_canvas(lab, scene)
    R = rot(yaw, pitch, roll)
    f = 2650.0
    H, Z = homography(R, f, Wt, Ht, centre, fill)
    if scene == "cardcut":   # the card slipped: its right third falls outside the picture
        right = max(apply_h(H, *p)[0] for p in checker[1:3])
        T = np.array([[1, 0, IMG_W + 110.0 - right], [0, 1, 0], [0, 0, 1]])
        H = T @ H
        H = H / H[2, 2]
    S = np.diag([K, K, 1.0])
    M = S @ np.linalg.inv(H)
    M = M / M[2, 2]
    im = canvas.transform((IMG_W, IMG_H), Image.Transform.PERSPECTIVE, tuple(M.flatten()[:8]),
                          resample=Image.Resampling.BICUBIC, fillcolor=(66, 74, 82))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype(np.float64)
    yy, xx = np.mgrid[0:IMG_H, 0:IMG_W]
    r2_ = ((xx - IMG_W / 2) / (IMG_W / 2)) ** 2 + ((yy - IMG_H / 2) / (IMG_H / 2)) ** 2
    a *= (1.0 - 0.16 * r2_)[..., None]
    a *= np.array([1.03, 1.0, 0.94])        # warm gallery light
    if scene == "glass":
        g = np.clip(1.0 - np.abs((xx * 0.6 - yy) - 300) / 500.0, 0, 1) * 38.0
        a += g[..., None]
    a += rng.normal(0, 2.4, a.shape)
    a = np.clip(np.round(a), 0, 255).astype(np.uint8)
    im = Image.fromarray(a, "RGB")
    ex = Image.Exif()
    ex[0x010F] = "Canon"
    ex[0x0110] = "Canon EOS R6m2"
    ex[0x0132] = when.replace("-", ":")
    exif_ifd = ex.get_ifd(0x8769)
    exif_ifd[0x9003] = when.replace("-", ":")
    exif_ifd[0x829A] = 1 / 60
    exif_ifd[0x829D] = 4.0
    exif_ifd[0x8827] = 1600
    exif_ifd[0x920A] = 50.0
    exif_ifd[0xA434] = "RF24-105mm F4 L IS USM"
    exif_ifd[0xA431] = "083021004417"
    exif_ifd[0xA430] = "Sofia Marchetti"
    gps = ex.get_ifd(0x8825)
    gps[0x0000] = b"\x02\x03\x00\x00"
    gps[0x0001] = "N"
    gps[0x0002] = (44.0, 29.0, 41.8)
    gps[0x0003] = "E"
    gps[0x0004] = (11.0, 20.0, 47.3)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90, exif=ex, optimize=False)
    pts = [apply_h(H, *p) for p in checker]
    sides = [math.dist(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    inside = all(0 <= x < IMG_W and 0 <= y < IMG_H for x, y in pts)
    return buf.getvalue(), dict(label=lab, yaw=yaw, pitch=pitch, roll=roll, blur_px=blur, card_visible=inside,
                                checker_corners_px=[[r2(x), r2(y)] for x, y in pts],
                                mm_per_px=(r3(100.0 / (sum(sides) / 4.0) * 1000) / 1000.0) if inside else None,
                                side_px=[r2(s) for s in sides], distance_mm=r2(Z))


# ----------------------------------------------------------------------------------------------- audit reference
def audit(points, sizes_by_label, source_by_label, obstructed=(), uncertain=()):
    res = {}
    for p in points:
        lab = p["label"]
        tilt = LABELS[lab]["tilt"]
        row = dict(label=lab, type=p["type"], d_mm=p["d_mm"], phi_deg=None, roles={})
        d, beta, phi = geometry(p["H_mm"], p["hc_mm"], p["eye_mm"], tilt)
        row["phi_deg"] = r2(phi)
        worst = "pass"
        for role in ("title", "body"):
            h = sizes_by_label[lab][role]
            a = angle_arcmin(h, d, phi)
            ok = a >= STANDARD[role]
            row["roles"][role] = dict(x_mm=h, arcmin=r2(a), threshold=STANDARD[role], ok=ok)
            if not ok:
                worst = "fail"
        if lab in uncertain and worst == "pass":
            worst = "uncertain"
        if lab in uncertain and worst == "fail":
            worst = "fail_or_uncertain"
        row["source"] = source_by_label[lab]
        row["verdict"] = "obstructed" if p["mark"] in obstructed else worst
        row["verdict_ignoring_obstruction"] = worst
        res[p["mark"]] = row
    return res


def points_from(rows, tripod, hc_override=None):
    pts = []
    for r in rows:
        lab = r["label"]
        hc = tripod + r["h"] * 1000.0
        if hc_override and lab in hc_override:
            hc = hc_override[lab]
        for_eye = EYE[r["typ"]]
        d = math.hypot(r["H"] * 1000.0, hc - for_eye)
        beta = math.degrees(math.atan2(for_eye - hc, r["H"] * 1000.0))
        pts.append(dict(mark=r["mark"], label=lab, type=r["typ"], H_mm=r3(r["H"] * 1000.0), hc_mm=r3(hc),
                        eye_mm=for_eye, d_mm=r3(d), elev_deg=r2(beta)))
    return pts


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    ap.add_argument("--seed", type=int, default=1210)
    ap.add_argument("--skip-photos", action="store_true")
    a = ap.parse_args()
    base = os.path.abspath(a.out)
    S = os.path.join(base, "samples", "sala12")
    T = os.path.join(base, "truth")
    CI = os.path.join(base, "check_inputs")
    rng = random.Random(a.seed)
    truth = {}

    # ---- s1: DISTO visit 1, notes, installation list
    rows1 = disto_rows(rng, TRIPOD_V1)
    write(os.path.join(S, "rilievo", "disto_2025-10-14.csv"), disto_csv_v1(rows1, "14/10/2025", rng))
    write(os.path.join(S, "rilievo", "note_rilievo_2025-10-14.txt"), NOTE_V1)
    el = ["etichetta;titolo;supporto;inclinazione_gradi;larghezza_mm;altezza_mm;altezza_centro_mm;vetrina"]
    for lab, d in LABELS.items():
        el.append(";".join([lab, d["title"], "parete" if d["mount"] == "wall" else "leggio",
                            str(int(d["tilt"])), str(d["panel"][0]), str(d["panel"][1]), str(int(d["hc_list"])),
                            "12.3" if d["case"] else ""]))
    write(os.path.join(S, "etichette_sala12.csv"), "\r\n".join(el) + "\r\n")
    pts1 = points_from(rows1, TRIPOD_V1)
    truth["points_v1"] = {p["mark"]: p for p in pts1}
    hc_meas = {}
    for p in pts1:
        hc_meas.setdefault(p["label"], []).append(p["hc_mm"])
    truth["height_mismatch"] = {lab: r2(sum(v) / len(v) - LABELS[lab]["hc_list"]) for lab, v in hc_meas.items()
                                if abs(sum(v) / len(v) - LABELS[lab]["hc_list"]) > 20}
    truth["disto_v1_rows"] = dict(data_rows=len(rows1) + 2, usable_marks=len(rows1), plain_distance_row_mark="P13",
                                  reshot_mark="P08", mm_unit_marks=["P09", "P10", "P11", "P12"])

    # ---- s2/s3/s7 photos
    photos = {}
    for spec, when in [(p, "2025-10-14 11:%02d:%02d" % (10 + i, 7 * i % 60)) for i, p in enumerate(PHOTOS)]:
        if spec[0] >= "IMG_49":
            when = "2025-10-21 16:%02d:12" % (2 + int(spec[0][6:8]) % 10)
        if a.skip_photos:
            continue
        data, info = photo(spec, when, a.seed)
        write(os.path.join(S, "foto", spec[0]), data)
        photos[spec[0]] = info
    for spec in HIDDEN_PHOTOS:
        if a.skip_photos:
            continue
        data, info = photo(spec, "2025-10-28 10:12:40", a.seed)
        write(os.path.join(CI, spec[0]), data)
        photos[spec[0]] = info
    for k, v in photos.items():
        v["printed"] = sizes(v["label"])
    truth["photos"] = photos
    write(os.path.join(S, "foto", "cartoncino_scala.txt"), CARD_NOTE)
    idx = ["file;etichetta;nota"] + [f"{p[0]};{p[1]};{PHOTO_NOTES.get(p[0], '')}" for p in PHOTOS[:6]]
    write(os.path.join(S, "foto", "foto_etichette.csv"), "\r\n".join(idx) + "\r\n")
    idx2 = ["file;etichetta;nota"] + [f"{p[0]};{p[1]};{PHOTO_NOTES.get(p[0], '')}" for p in PHOTOS[6:]]
    write(os.path.join(S, "foto", "foto_etichette_2025-10-21.csv"), "\r\n".join(idx2) + "\r\n")

    # ---- s4 artwork
    design = {}
    for lab in LABELS:
        write(os.path.join(S, "grafica", f"{lab}.svg"), svg_artwork(lab))
        design[lab] = sizes(lab)
        design[lab]["print_scale"] = LABELS[lab]["scale"]
    write(os.path.join(S, "grafica", "metriche_font.txt"), FONT_NOTE)
    write(os.path.join(CI, "L12-09_gruppi.svg"), svg_artwork("L12-02", nested=True).replace("Stele funeraria felsinea",
                                                                                             "Stele con cavaliere"))
    nb = dict(LABELS["L12-02"])
    nested_body_pt = nb["bpt"] * 0.85
    truth["design"] = design
    truth["design_nested"] = dict(title_pt=nb["tpt"], body_pt_effective=r2(nested_body_pt),
                                  body_x_mm=r3(nested_body_pt * PT_MM * XH["regular"]))
    truth["print_mismatch"] = {lab: LABELS[lab]["scale"] for lab in LABELS if LABELS[lab]["scale"] != 1.0}

    # ---- s5 standard, s6 obstructions
    write(os.path.join(S, "standard_testi_accessibili.yaml"), STANDARD_YAML)
    ob = ["punto;ostacolo;nota"]
    for k, v in OBSTRUCTED.items():
        ob.append(f"{k};{v};{OBS_NOTES[k]}")
    ob.append("P21;colonna;segnato per errore? controllare")
    write(os.path.join(S, "rilievo", "ostruzioni.csv"), "\r\n".join(ob) + "\r\n")

    measured = {lab: {r: sizes(lab)[r]["x_mm_print"] for r in ("title", "body")} for lab in LABELS}
    design_x = {lab: {r: sizes(lab)[r]["x_mm_design"] for r in ("title", "body")} for lab in LABELS}
    src5 = {lab: ("photo" if lab in [p[1] for p in PHOTOS[:6]] else "design") for lab in LABELS}
    sz5 = {lab: (measured[lab] if src5[lab] == "photo" else design_x[lab]) for lab in LABELS}
    truth["audit_s5"] = audit(pts1, sz5, src5)
    truth["audit_s6"] = audit(pts1, sz5, src5, obstructed=OBSTRUCTED)
    src7 = dict(src5, **{"L12-07": "photo_low_precision", "L12-08": "design_no_scale"})
    sz7 = dict(sz5, **{"L12-07": measured["L12-07"]})
    truth["audit_s7"] = audit(pts1, sz7, src7, obstructed=OBSTRUCTED, uncertain=("L12-07",))

    # ---- s8 visit 2
    rng2 = random.Random(a.seed + 8)
    rows2 = disto_rows(rng2, TRIPOD_V2, move=MOVE_V2, dropped=("P17",))
    write(os.path.join(S, "rilievo", "disto_2025-11-18.csv"), disto_csv_v2(rows2, "2025-11-18", rng2))
    write(os.path.join(S, "rilievo", "note_rilievo_2025-11-18.txt"), NOTE_V2)
    pts2 = points_from(rows2, TRIPOD_V2)
    truth["points_v2"] = {p["mark"]: p for p in pts2}
    a2 = audit(pts2, sz7, src7, obstructed=OBSTRUCTED, uncertain=("L12-07",))
    truth["audit_v2"] = a2
    cmp = {}
    for m, r in truth["audit_s7"].items():
        if m not in a2:
            cmp[m] = dict(status="missing_in_visit2")
            continue
        cmp[m] = dict(d_v1=r["d_mm"], d_v2=a2[m]["d_mm"], dd=r2(a2[m]["d_mm"] - r["d_mm"]),
                      verdict_v1=r["verdict"], verdict_v2=a2[m]["verdict"],
                      status="changed" if r["verdict"] != a2[m]["verdict"] else "same")
    truth["visits"] = cmp

    # ---- s9 revised layout
    os.makedirs(os.path.join(S, "grafica", "rev2"), exist_ok=True)
    for lab, rv in REV2.items():
        write(os.path.join(S, "grafica", "rev2", f"{lab}.svg"), svg_artwork(lab, rv))
    lay = ["punto;etichetta;dist_orizzontale_mm;altezza_centro_mm;motivo"]
    rows_plan = []
    for r in rows2:
        lab = r["label"]
        H = PLANNED.get(r["mark"], r["H"] * 1000.0)
        hc = PLANNED_HC.get(lab, TRIPOD_V2 + r["h"] * 1000.0)
        why = PLAN_WHY.get(r["mark"], PLAN_WHY.get(lab, ""))
        lay.append(f"{r['mark']};{lab};{int(round(H))};{int(round(hc))};{why}")
        rows_plan.append(dict(mark=r["mark"], label=lab, typ=r["typ"], H=round(H) / 1000.0, h=(round(hc) - 0) / 1000.0))
    write(os.path.join(S, "layout_rivisto_2026-01.csv"), "\r\n".join(lay) + "\r\n")
    pts9 = points_from([dict(x, h=x["h"]) for x in rows_plan], 0.0)
    sz9 = {}
    src9 = {}
    for lab in LABELS:
        if lab in REV2:
            s9 = sizes(lab, dict(REV2[lab], scale=1.0))
            sz9[lab] = {r: s9[r]["x_mm_design"] for r in ("title", "body")}
            src9[lab] = "design_rev2"
        else:
            sz9[lab] = sz7[lab]
            src9[lab] = src7[lab]
    a9 = audit(pts9, sz9, src9, obstructed=OBSTRUCTED, uncertain=("L12-07",))
    truth["audit_s9"] = a9
    chg = {}
    for m, r in a2.items():
        before, after = r["verdict"], a9[m]["verdict"]
        lab = r["label"]
        cause = []
        if lab in REV2:
            cause.append("artwork")
        if m in PLANNED or lab in PLANNED_HC:
            cause.append("position")
        chg[m] = dict(before=before, after=after, cause=cause)
    truth["layout_changes"] = chg

    # ---- s10
    write(os.path.join(S, "richiesta_gruppo_accessibilita.txt"), REQUEST)
    # check-time: DISTO export in feet (same shots as visit 1, no quirks)
    write(os.path.join(CI, "disto_unita_ft.csv"), disto_csv_ft(rows1, "14/10/2025"))

    truth["constants"] = dict(tripod_v1=TRIPOD_V1, tripod_v2=TRIPOD_V2, eye=EYE, standard_arcmin=STANDARD,
                              font_cap=CAP, font_x=XH)
    jdump(os.path.join(T, "legible_truth.json"), truth)
    flat = flatten_checks(truth)
    jdump(os.path.join(T, "checks.json"), flat)


def flatten_checks(t):
    c = {}
    p1 = t["points_v1"]
    c["s1"] = {m: dict(d_mm=p["d_mm"], d_m=r3(p["d_mm"] / 1000.0), hc_mm=p["hc_mm"], H_mm=p["H_mm"])
               for m, p in p1.items()}
    c["s1_v2"] = {m: dict(d_mm=p["d_mm"], d_m=r3(p["d_mm"] / 1000.0), hc_mm=p["hc_mm"])
                  for m, p in t["points_v2"].items()}
    c["s1"]["n_marks"] = len(p1)
    c["s1"]["mismatch_label"] = list(t["height_mismatch"].keys())
    c["s1"]["mismatch_mm"] = list(t["height_mismatch"].values())
    c["s2"] = {k.replace(".JPG", ""): v["mm_per_px"] for k, v in t["photos"].items()}
    c["s3"] = {k.replace(".JPG", ""): dict(title_cap=v["printed"]["title"]["cap_mm_print"],
                                           title_x=v["printed"]["title"]["x_mm_print"],
                                           body_x=v["printed"]["body"]["x_mm_print"],
                                           body_cap=v["printed"]["body"]["cap_mm_print"])
               for k, v in t["photos"].items()}
    c["s4"] = {lab: dict(title_pt=v["title"]["pt"], body_pt=v["body"]["pt"], title_cap=v["title"]["cap_mm_design"],
                         body_x=v["body"]["x_mm_design"]) for lab, v in t["design"].items()}
    c["s4"]["nested"] = t["design_nested"]
    for key in ("audit_s5", "audit_s6", "audit_s7", "audit_v2", "audit_s9"):
        c[key] = {m: dict(verdict=r["verdict"], body=r["roles"]["body"]["arcmin"], title=r["roles"]["title"]["arcmin"])
                  for m, r in t[key].items()}
    c["s8"] = t["visits"]
    c["s9"] = t["layout_changes"]
    return c


NOTE_V1 = """Rilievo Sala 12 - martedì 14/10/2025 (Sofia)

Strumento: Leica DISTO X4 su treppiede, modalità Smart Horizontal (distanza, inclinazione,
distanza orizzontale, altezza). Riferimento di misura: filetto del treppiede.
Altezza del filetto dal pavimento: 1300 mm (misurata col metro, uguale per tutto il giro).
"Altezza" nell'export = dislivello dal DISTO al centro dell'etichetta (positivo se sopra).

Punti a pavimento: nastro giallo con il numero (P01...P18). Nella nota di ogni misura:
  Pnn  etichetta  in piedi | seduto  [- luogo]
"in piedi" = linea di sosta dei visitatori, "seduto" = posizione della carrozzina
(di solito più indietro per le pedane). Altezze occhi da usare: vedi lo standard
(in piedi 1600 mm, seduto 1150 mm), NON l'altezza del treppiede.

Problemi durante il giro:
- P08: il primo colpo ha preso il vetro della vetrina 12.3, rifatto subito dopo (vale il secondo).
- P13: prima misura in modalità sola distanza per sbaglio, poi rifatta in Smart Horizontal.
- verso metà giro ho cambiato l'unità a mm per un po' (P09-P12) poi rimesso m.
- P10 l'ho scritto in minuscolo sul telefono.
Le etichette sui leggii (L12-03, L12-07) sono inclinate di 35° all'indietro.
"""

NOTE_V2 = """Visita 2 - martedì 18/11/2025 (Sofia)

Stessi punti a pavimento della visita del 14/10 (nastro ancora al suo posto).
Treppiede: ho accorciato le gambe, filetto a 1250 mm dal pavimento (non più 1300).
L'app DISTO Plan si è aggiornata e il telefono ora è in inglese: l'export ha intestazioni
diverse e una colonna in più ("Reference").
P17 (porta) non rifatto: c'era una scolaresca.
Cambiamenti in sala dal 14/10: la vetrina 12.3 (con L12-04) è stata spostata indietro di circa 40 cm
per far passare le carrozzine. Le altre etichette non sono state toccate.
"""

CARD_NOTE = """Cartoncino di scala per le foto delle etichette

Stampato al 100% su cartoncino opaco 120 x 120 mm.
Scacchiera 5 x 5 quadrati da 20 mm = 100 mm x 100 mm (bordo bianco di 10 mm tutto intorno).
Il quadrato in alto a sinistra è nero. Sotto la scacchiera c'è la scritta "100 mm - stampare al 100%".
Il cartoncino va appoggiato sullo stesso piano dell'etichetta (parete o leggio), accanto al pannello.
Verificato col calibro: lato scacchiera 100,0 mm.
"""

PHOTO_NOTES = {"IMG_4821.JPG": "pannello introduttivo", "IMG_4822.JPG": "",
               "IMG_4823.JPG": "leggio, foto perpendicolare al piano del leggio",
               "IMG_4824.JPG": "attraverso il vetro della vetrina 12.3, riflesso", "IMG_4825.JPG": "",
               "IMG_4826.JPG": "",
               "IMG_4907.JPG": "leggio, presa di lato (c'era gente davanti)",
               "IMG_4908.JPG": "leggio, mossa? senza treppiede",
               "IMG_4909.JPG": "cartoncino scivolato, tagliato in alto"}

FONT_NOTE = """Metriche dei font delle etichette (da Informazioni font, tabella OS/2; unità per em = 1000)

Source Sans 3 Regular   altezza maiuscole (capHeight) 660   altezza x (xHeight) 486
Source Sans 3 Semibold  altezza maiuscole (capHeight) 660   altezza x (xHeight) 491

Le esportazioni SVG da Illustrator 2025 usano 1 px = 1 pt (72 per pollice).
"""

STANDARD_YAML = """# Standard interno per i testi espositivi accessibili - rev. 3 (marzo 2024)
# Trascrizione di Sofia dal PDF del gruppo accessibilità, sezione 4 "Leggibilità a distanza".
versione: 3
altezza_occhi_mm:
  in_piedi: 1600
  seduto: 1150
# angolo visivo minimo dell'altezza x, in primi d'arco (1 grado = 60 primi)
soglie_altezza_x_primi:
  titolo: 20
  corpo: 11
# il credito (inventario, provenienza) non è valutato
metodo: |
  Per ogni punto di osservazione si valuta il centro dell'etichetta.
  d = distanza occhio-centro etichetta (in linea retta).
  phi = angolo tra la linea di vista e la normale al piano dell'etichetta, nel piano verticale
        (parete: normale orizzontale; leggio inclinato di t gradi all'indietro: normale alzata di t gradi).
  angolo = 2 * atan( h_x * cos(phi) / (2 * d) ), espresso in primi.
  Un'etichetta supera il punto se titolo E corpo sono sopra soglia.
  Usare l'altezza x misurata sulla stampa (foto con cartoncino); se non c'è una foto utilizzabile, l'altezza
  di progetto, dichiarandolo.
"""

OBS_NOTES = {"P12": "dalla carrozzina il plinto copre la parte bassa dell'etichetta",
             "P18": "dalla panca si vede solo il titolo",
             "P17": "nelle ore di punta la vista dalla porta è coperta"}

PLAN_WHY = {"P07": "vetrina 12.3 riportata dov'era a ottobre", "P08": "vetrina 12.3 riportata dov'era a ottobre",
            "P05": "leggio arretrato: spazio di manovra carrozzina 150 cm",
            "P06": "leggio arretrato: spazio di manovra carrozzina 150 cm",
            "L12-08": "etichetta abbassata di 15 cm"}

REQUEST = """Da: gruppo di lavoro accessibilità
A: Sofia Marchetti, allestimenti
Oggetto: Sala 12 - materiale per la riunione di gennaio

Ciao Sofia,
per la riunione ci serve il rilievo della sala 12 in una forma che possiamo leggere tutti:
- una tabella (CSV, si apre in Excel) con una riga per punto di osservazione ed etichetta:
  punto, etichetta, in piedi/seduto, distanza, altezza x di titolo e corpo in mm, angolo in primi,
  soglia, esito (supera / non supera / ostruito / incerto) e da dove viene la misura (foto o progetto);
- per ogni etichetta un ritaglio della foto con il titolo e il corpo del testo, così vediamo di cosa parliamo,
  e la foto intera rimpicciolita (lato lungo 1200 px) per capire dov'è l'etichetta;
- per favore NIENTE dati di posizione nelle immagini (le foto del telefono e della macchina hanno il GPS,
  e i ritagli finiscono in una cartella condivisa);
- due righe su come rifare il rilievo, per chi verrà dopo di te.
Grazie, a presto
"""


if __name__ == "__main__":
    main()
