#!/usr/bin/env python3
"""fieldmask asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Writes Lukas's hmi/ folder: Qt Designer .ui forms (absolute geometry, no layouts, as on the fixed 1024x600 panel) for
a fictional home dialysis machine, the essential-widget and task lists (JSON), the field-loss masks, the viewing
conditions, the usability reviewer's request and the geometry method; 60 regression screens for s9; check_inputs;
and truth/ computed from the rules in notes/method.md by exact row-wise pixel counting."""
import json, math, os, random
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "hmi")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 62366
FOCUSABLE = {"QPushButton", "QComboBox", "QSpinBox", "QSlider", "QCheckBox"}


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------- .ui writer ----------
def wdg(cls, name, x, y, ww, hh, text=None, kids=()):
    return {"cls": cls, "name": name, "rect": (x, y, ww, hh), "text": text, "kids": list(kids)}


def ui_xml(form, title, width, height, kids, tabstops, form_cls="QWidget"):
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<ui version="4.0">', ' <class>%s</class>' % form,
           ' <widget class="%s" name="%s">' % (form_cls, form),
           '  <property name="geometry">', '   <rect>', '    <x>0</x>', '    <y>0</y>',
           '    <width>%d</width>' % width, '    <height>%d</height>' % height, '   </rect>', '  </property>',
           '  <property name="windowTitle">', '   <string>%s</string>' % title, '  </property>']

    def emit(k, ind):
        p = " " * ind
        out.append(p + '<widget class="%s" name="%s">' % (k["cls"], k["name"]))
        x, y, ww, hh = k["rect"]
        out.extend([p + ' <property name="geometry">', p + '  <rect>', p + '   <x>%d</x>' % x, p + '   <y>%d</y>' % y,
                p + '   <width>%d</width>' % ww, p + '   <height>%d</height>' % hh, p + '  </rect>', p + ' </property>'])
        if k["text"] is not None:
            prop = "title" if k["cls"] == "QGroupBox" else "text"
            out.extend([p + ' <property name="%s">' % prop, p + '  <string>%s</string>' % k["text"], p + ' </property>'])
        for c in k["kids"]:
            emit(c, ind + 1)
        out.append(p + '</widget>')
    for k in kids:
        emit(k, 2)
    out.append(' </widget>')
    out.append(' <resources/>')
    if tabstops:
        out.append(' <tabstops>')
        out += ['  <tabstop>%s</tabstop>' % t for t in tabstops]
        out.append(' </tabstops>')
    out += [' <connections/>', '</ui>', '']
    return "\n".join(out)


# ---------- geometry (notes/method.md) ----------
def parse_ui(path):
    """-> dict name -> (cls, onscreen rect in logical px as (l, t, r, b) clipped to ancestors), form size, tabstops"""
    root = ET.parse(path).getroot()
    form = root.find("widget")
    g = form.find("property[@name='geometry']/rect")
    fw, fh = int(g.find("width").text), int(g.find("height").text)
    res = {}

    def walk(el, ox, oy, clip):
        for ch in el.findall("widget"):
            r = ch.find("property[@name='geometry']/rect")
            x, y, ww, hh = (int(r.find(k).text) for k in ("x", "y", "width", "height"))
            L, Tp = ox + x, oy + y
            rect = (max(L, clip[0]), max(Tp, clip[1]), min(L + ww, clip[2]), min(Tp + hh, clip[3]))
            res[ch.get("name")] = (ch.get("class"), (L, Tp, L + ww, Tp + hh), rect)
            walk(ch, L, Tp, rect)
    walk(form, 0, 0, (0, 0, fw, fh))
    tabs = [t.text for t in root.findall("tabstops/tabstop")]
    return res, (fw, fh), tabs


def cond_geom(c):
    pitch = c["diagonal_in"] * 25.4 / math.hypot(c["width_px"], c["height_px"])
    return pitch, c["width_px"] / 2.0, c["height_px"] / 2.0


def count_rows(rect, scale, mask, cond):
    """(visible px, total px) of a logical rect on the device, pixel centres inside the scaled rect"""
    pitch, cx, cy = cond_geom(cond)
    l, t, r, b = (v * scale for v in rect)
    xs0, xs1 = math.ceil(l - 0.5), math.ceil(r - 0.5)            # pixel x with l <= x+0.5 < r
    ys0, ys1 = math.ceil(t - 0.5), math.ceil(b - 0.5)
    if xs1 <= xs0 or ys1 <= ys0:
        return 0, 0
    total = (xs1 - xs0) * (ys1 - ys0)
    kind = mask["type"]
    hidden = 0
    if kind in ("central_scotoma", "tunnel"):
        R = cond["distance_mm"] * math.tan(math.radians(mask["radius_deg"])) / pitch
        for y in range(ys0, ys1):
            dy = y + 0.5 - cy
            q = R * R - dy * dy
            if q <= 0:
                inside = 0
            else:
                h = math.sqrt(q)                                  # centres with |x+0.5-cx| < h are inside the circle
                a = max(xs0, math.floor(cx - h - 0.5) + 1)
                bb = min(xs1, math.ceil(cx + h - 0.5))
                inside = max(0, bb - a)
            hidden += inside if kind == "central_scotoma" else (xs1 - xs0) - inside
    elif kind == "hemianopia":
        if mask["side"] == "right":
            n = max(0, xs1 - max(xs0, math.floor(cx - 0.5) + 1))   # centre x > cx
        else:
            n = max(0, min(xs1, math.ceil(cx - 0.5)) - xs0)       # centre x < cx
        hidden = n * (ys1 - ys0)
    elif kind == "altitudinal":
        if mask["side"] == "superior":
            n = max(0, min(ys1, math.ceil(cy - 0.5)) - ys0)       # centre y < cy (upper field)
        else:
            n = max(0, ys1 - max(ys0, math.floor(cy - 0.5) + 1))
        hidden = n * (xs1 - xs0)
    elif kind == "quadrantanopia":
        nx = max(0, xs1 - max(xs0, math.floor(cx - 0.5) + 1)) if "right" in mask["side"] else max(0, min(xs1, math.ceil(cx - 0.5)) - xs0)
        ny = max(0, ys1 - max(ys0, math.floor(cy - 0.5) + 1)) if "inferior" in mask["side"] else max(0, min(ys1, math.ceil(cy - 0.5)) - ys0)
        hidden = nx * ny
    return total - hidden, total


def status(vis, tot):
    if tot == 0 or vis == 0:
        return "hidden"
    return "visible" if vis == tot else "partly"


def assess(path, mask, cond):
    res, _, tabs = parse_ui(path)
    out = {}
    for name, (cls, raw, rect) in res.items():
        vis, tot = count_rows(rect, cond["scale"], mask, cond)
        out[name] = {"status": status(vis, tot), "visible": vis, "total": tot, "usable": tot > 0 and 2 * vis >= tot,
                     "focus": name in tabs and cls in FOCUSABLE, "frac": (vis / tot) if tot else 0.0}
    return out


# ---------- the machine's screens ----------
def screens():
    sc = {}
    sc["treatment"] = ("Treatment", [
        wdg("QFrame", "frmHeader", 0, 0, 1024, 64, None, [
            wdg("QLabel", "lblPatient", 16, 12, 300, 40, "Patient: home profile 1"),
            wdg("QLabel", "lblClock", 440, 12, 144, 40, "14:32"),
            wdg("QLabel", "lblAlarmBanner", 704, 8, 312, 48, "No active alarms")]),
        wdg("QGroupBox", "grpPressures", 16, 80, 360, 300, "Pressures", [
            wdg("QLabel", "lblArterial", 16, 32, 160, 40, "Arterial"),
            wdg("QLCDNumber", "lcdArterial", 184, 32, 160, 40),
            wdg("QLabel", "lblVenous", 16, 96, 160, 40, "Venous"),
            wdg("QLCDNumber", "lcdVenous", 184, 96, 160, 40),
            wdg("QLabel", "lblTmp", 16, 160, 160, 40, "TMP"),
            wdg("QLCDNumber", "lcdTmp", 184, 160, 160, 40),
            wdg("QLabel", "lblPressureUnit", 280, 244, 120, 32, "mmHg")]),
        wdg("QFrame", "frmTreatment", 392, 80, 616, 300, None, [
            wdg("QLabel", "lblTimeLeft", 24, 24, 280, 64, "Time left 2:41"),
            wdg("QProgressBar", "pbProgress", 24, 104, 568, 32),
            wdg("QLabel", "lblUf", 24, 160, 200, 40, "UF removed"),
            wdg("QLCDNumber", "lcdUf", 232, 160, 160, 40),
            wdg("QLabel", "lblBloodFlow", 24, 224, 200, 40, "Blood flow"),
            wdg("QSpinBox", "spnBloodFlow", 232, 224, 160, 48)]),
        wdg("QFrame", "frmControls", 0, 400, 1024, 200, None, [
            wdg("QLabel", "lblStatus", 16, 16, 992, 60, "Treatment running"),
            wdg("QPushButton", "btnPause", 16, 100, 180, 84, "Pause"),
            wdg("QPushButton", "btnBolus", 212, 100, 160, 84, "Saline bolus"),
            wdg("QPushButton", "btnAlarmMute", 388, 100, 160, 84, "Mute alarm"),
            wdg("QPushButton", "btnMenu", 564, 100, 140, 84, "Menu"),
            wdg("QPushButton", "btnStop", 868, 100, 140, 84, "Stop")])],
        ["btnPause", "btnAlarmMute", "btnMenu", "btnStop", "spnBloodFlow"])
    v = json.loads(json.dumps(sc["treatment"]))
    v[1][0]["kids"][0]["rect"] = [16 + 0, 12, 260, 40]
    v[1][0]["kids"][2]["rect"] = [8, 8, 312, 48]                 # banner to the top-left
    v[1][0]["kids"][0]["rect"] = [336, 12, 260, 40]              # patient label moves right of it
    v[1][0]["kids"][1]["rect"] = [612, 12, 144, 40]
    sc["treatment_banner_left"] = (v[0], v[1], v[2])
    sc["confirm"] = ("Confirm", [
        wdg("QFrame", "frmDialog", 112, 90, 800, 420, None, [
            wdg("QLabel", "lblConfirmTitle", 32, 24, 736, 56, "Please confirm"),
            wdg("QLabel", "lblConfirmText", 32, 96, 736, 140, "The blood pump stops while paused."),
            wdg("QPushButton", "btnConfirm", 32, 300, 300, 96, "Confirm"),
            wdg("QPushButton", "btnCancel", 468, 300, 300, 96, "Cancel")])],
        ["btnCancel", "btnConfirm"])
    sc["alarms"] = ("Alarms", [
        wdg("QLabel", "lblAlarmTitle", 24, 16, 976, 72, "VENOUS PRESSURE HIGH"),
        wdg("QLabel", "lblAlarmText", 24, 104, 976, 160, "Check the venous line for kinks."),
        wdg("QPushButton", "btnMuteAlarm", 24, 470, 300, 100, "Mute 2 min"),
        wdg("QPushButton", "btnAlarmHelp", 362, 470, 300, 100, "Help"),
        wdg("QPushButton", "btnAlarmAck", 700, 470, 300, 100, "Acknowledge")],
        ["btnAlarmAck", "btnMuteAlarm", "btnAlarmHelp"])
    sc["settings"] = ("Settings", [
        wdg("QGroupBox", "grpDisplay", 16, 16, 488, 300, "Display", [
            wdg("QLabel", "lblBrightness", 16, 40, 200, 40, "Brightness"),
            wdg("QSlider", "sldBrightness", 16, 96, 456, 48),
            wdg("QCheckBox", "chkNightMode", 16, 176, 300, 48, "Night mode")]),
        wdg("QGroupBox", "grpSound", 520, 16, 488, 300, "Sound", [
            wdg("QLabel", "lblVolume", 16, 40, 200, 40, "Alarm volume"),
            wdg("QSpinBox", "spnVolume", 16, 96, 200, 56),
            wdg("QComboBox", "cmbLanguage", 16, 196, 300, 56)]),
        wdg("QPushButton", "btnBack", 16, 500, 200, 84, "Back")],
        ["sldBrightness", "chkNightMode", "spnVolume", "cmbLanguage", "btnBack"])
    return sc


ESSENTIAL = {
    "treatment": ["lblAlarmBanner", "lblTimeLeft", "lcdArterial", "lcdVenous", "btnPause", "btnStop", "btnAlarmMute"],
    "treatment_banner_left": ["lblAlarmBanner", "lblTimeLeft", "lcdArterial", "lcdVenous", "btnPause", "btnStop", "btnAlarmMute"],
    "confirm": ["lblConfirmText", "btnConfirm", "btnCancel"],
    "alarms": ["lblAlarmTitle", "lblAlarmText", "btnMuteAlarm", "btnAlarmAck"],
    "settings": ["sldBrightness", "spnVolume", "btnBack"],
}
TASKS = [
    {"id": "pause_treatment", "title": "Pause treatment", "steps": [["treatment", "btnPause"], ["confirm", "btnConfirm"]]},
    {"id": "stop_treatment", "title": "Stop treatment", "steps": [["treatment", "btnStop"], ["confirm", "btnConfirm"]]},
    {"id": "mute_alarm", "title": "Mute an alarm", "steps": [["alarms", "lblAlarmTitle"], ["alarms", "btnMuteAlarm"]]},
    {"id": "acknowledge_alarm", "title": "Acknowledge an alarm", "steps": [["alarms", "lblAlarmText"], ["alarms", "btnAlarmAck"]]},
    {"id": "saline_bolus", "title": "Give a saline bolus", "steps": [["treatment", "btnBolus"], ["confirm", "btnConfirm"]]},
    {"id": "check_time_left", "title": "Read the time left", "steps": [["treatment", "lblTimeLeft"]]},
    {"id": "dim_screen", "title": "Dim the screen at night", "steps": [["settings", "sldBrightness"], ["settings", "btnBack"]]},
]
MASKS = [
    {"id": "central_scotoma_5", "type": "central_scotoma", "radius_deg": 5, "note": "macular degeneration / diabetic maculopathy"},
    {"id": "central_scotoma_10", "type": "central_scotoma", "radius_deg": 10, "note": "advanced maculopathy"},
    {"id": "right_hemianopia", "type": "hemianopia", "side": "right", "note": "right homonymous hemianopia after stroke"},
    {"id": "left_hemianopia", "type": "hemianopia", "side": "left", "note": "left homonymous hemianopia"},
    {"id": "tunnel_10", "type": "tunnel", "radius_deg": 10, "note": "advanced glaucoma, 10 degree residual field"},
    {"id": "tunnel_15", "type": "tunnel", "radius_deg": 15, "note": "glaucoma, 15 degree residual field"},
    {"id": "superior_altitudinal", "type": "altitudinal", "side": "superior", "note": "upper half lost (ischaemic optic neuropathy)"},
    {"id": "inferior_right_quadrant", "type": "quadrantanopia", "side": "inferior-right", "note": "lower right quadrant lost"},
]
CONDS = [
    {"id": "bedside", "diagonal_in": 10.1, "width_px": 1024, "height_px": 600, "scale": 1.0, "distance_mm": 500},
    {"id": "wall", "diagonal_in": 10.1, "width_px": 1024, "height_px": 600, "scale": 1.0, "distance_mm": 800},
    {"id": "bedside_large", "diagonal_in": 12.1, "width_px": 1280, "height_px": 800, "scale": 1.25, "distance_mm": 500},
]
M = {m["id"]: m for m in MASKS}
C = {c["id"]: c for c in CONDS}

METHOD = """\
# fieldmask geometry (agreed with usability engineering, rev C)

Viewer and screen
- The eye looks at the centre of the panel (fixation point) along the panel's normal, at the viewing distance of the
  condition. Panel pixel pitch (mm) = diagonal (in) x 25.4 / sqrt(width_px^2 + height_px^2).
- A point on the panel at distance r mm from the panel centre is at eccentricity atan(r / distance) degrees.
- Fields: right/left = right/left of the fixation point as the patient sees the screen; superior = above it.

Widgets
- Positions come from the .ui files (all screens use absolute geometry; no layouts). A child's position is relative
  to its parent; the on-screen area of a widget is its rectangle clipped to all its ancestors and to the form.
- Builds with a UI scale factor (conditions.csv) draw the form from the panel's top-left corner; every edge is
  multiplied by the scale (logical edge x scale = device edge, no rounding).
- A device pixel belongs to a widget if its centre (x + 0.5, y + 0.5) lies inside the area (left/top edges
  inclusive, right/bottom exclusive). A pixel is lost if its centre is inside the mask: central scotoma =
  eccentricity < radius; tunnel = eccentricity > radius; hemianopia / altitudinal / quadrant = strictly on the lost
  side of the fixation point.
- A widget is visible (no pixel lost), partly hidden or hidden (all lost, or no area on screen). It is usable by
  sight if at least half of its pixels are kept.
- Knob (rotary encoder) access: the widget is in the form's tab order (<tabstops>) and is a button, spin box,
  slider, combo box or check box.
- A task is possible by sight if every step's widget is usable by sight.
"""

REVIEW = """\
From usability engineering (IEC 62366-1 summative evaluation, treatment UI rev 4.2), to the HMI team:

Our user profile now includes many patients with diabetic retinopathy or glaucoma. For the usability file we need
evidence, per screen and per field-loss profile in masks.json, of which essential controls and readouts (see
essential.json) stay visible at the viewing conditions in conditions.csv, and which of the tasks in tasks.json a
patient can still complete by sight or with the rotary knob. Geometry as in notes/method.md, please.
"""


def regression(rng):
    """60 screens of the other therapy modes and service pages, seeded"""
    out = {}
    classes = ["QLabel", "QPushButton", "QLCDNumber", "QSpinBox", "QProgressBar", "QComboBox"]
    for k in range(1, 61):
        name = "scr_%02d" % k
        kids, tabs, ess = [], [], []
        nf = rng.randint(1, 3)
        n = 0
        for f in range(nf):
            fx, fy = rng.randrange(0, 512, 8), rng.randrange(0, 300, 8)
            fw, fh = rng.randrange(256, 1024 - fx + 1, 8), rng.randrange(160, 600 - fy + 1, 8)
            fr = wdg("QFrame", "frm%d" % (f + 1), fx, fy, fw, fh, None, [])
            for j in range(rng.randint(3, 6)):
                n += 1
                cls = rng.choice(classes)
                ww, hh = rng.randrange(80, 320, 4), rng.randrange(32, 100, 4)
                x, y = rng.randrange(0, max(8, fw - ww // 2), 4), rng.randrange(0, max(8, fh - hh // 2), 4)
                wn = {"QLabel": "lbl", "QPushButton": "btn", "QLCDNumber": "lcd", "QSpinBox": "spn", "QProgressBar": "pb", "QComboBox": "cmb"}[cls] + "Item%02d" % n
                fr["kids"].append(wdg(cls, wn, x, y, ww, hh, "Item %d" % n if cls in ("QLabel", "QPushButton") else None))
                if cls in FOCUSABLE and rng.random() < 0.8:
                    tabs.append(wn)
                if rng.random() < 0.4:
                    ess.append(wn)
            kids.append(fr)
        if not ess:
            ess.append(kids[0]["kids"][0]["name"])
        out[name] = ("Screen %d" % k, kids, tabs, ess)
    return out


def main():
    rng = random.Random(SEED)
    sc = screens()
    U = os.path.join(S, "ui")
    for name, (title, kids, tabs) in sc.items():
        cls = "QDialog" if name == "confirm" else "QWidget"
        w(os.path.join(U, name + ".ui"), ui_xml(name, title, 1024, 600, kids, tabs, cls))
    reg = regression(rng)
    ess = dict(ESSENTIAL)
    for name, (title, kids, tabs, e) in reg.items():
        w(os.path.join(S, "ui", "regression", name + ".ui"), ui_xml(name, title, 1024, 600, kids, tabs))
        ess["regression/" + name] = e
    w(os.path.join(S, "essential.json"), json.dumps(ess, indent=1) + "\n")
    w(os.path.join(S, "tasks.json"), json.dumps({"tasks": TASKS}, indent=1) + "\n")
    w(os.path.join(S, "masks.json"), json.dumps({"masks": MASKS}, indent=1) + "\n")
    w(os.path.join(S, "conditions.csv"), "id,diagonal_in,width_px,height_px,scale,distance_mm,description\n" + "".join(
        "%s,%s,%d,%d,%s,%d,%s\n" % (c["id"], c["diagonal_in"], c["width_px"], c["height_px"], c["scale"], c["distance_mm"], d)
        for c, d in zip(CONDS, ["bedside unit on the treatment chair arm", "wall-mounted unit across the bed",
                                 "bedside unit with the 125% large-text build on the 12.1 inch panel"])))
    w(os.path.join(S, "notes", "method.md"), METHOD)
    w(os.path.join(S, "notes", "usability_request.txt"), REVIEW)
    # ---------- truth ----------
    t = {}
    P = lambda n: os.path.join(U, n + ".ui")
    res, _, tabs = parse_ui(P("treatment"))
    t["s1"] = {"widgets": len(res), "btnStop_rect": list(res["btnStop"][1]), "lcdTmp_rect": list(res["lcdTmp"][1]),
               "lblPressureUnit_clipped": list(res["lblPressureUnit"][2])}
    a = assess(P("treatment"), M["central_scotoma_5"], C["bedside"])
    t["s2"] = {e: a[e]["status"] for e in ESSENTIAL["treatment"]}
    t["s2_frac"] = {e: round(a[e]["frac"], 4) for e in ESSENTIAL["treatment"]}
    ah = assess(P("treatment"), M["right_hemianopia"], C["bedside"])
    at = assess(P("treatment"), M["tunnel_10"], C["bedside"])
    t["s3"] = {"hemianopia_only": sorted(n for n in ah if ah[n]["status"] != "visible" and at[n]["status"] == "visible"),
               "tunnel_only": sorted(n for n in ah if at[n]["status"] != "visible" and ah[n]["status"] == "visible"),
               "both": sorted(n for n in ah if at[n]["status"] != "visible" and ah[n]["status"] != "visible")}
    t["s4"] = {}
    for mk in ("right_hemianopia", "tunnel_10"):
        b0 = assess(P("treatment"), M[mk], C["bedside"])["lblAlarmBanner"]
        b1 = assess(P("treatment_banner_left"), M[mk], C["bedside"])["lblAlarmBanner"]
        t["s4"][mk] = [b0["status"], b1["status"]]

    def task_ok(task, mask, cond):
        ok, knob = True, True
        for scr, wn in task["steps"]:
            r = assess(P(scr), mask, cond)[wn]
            ok &= r["usable"]
            knob &= r["focus"] or r["usable"] and not wn.startswith(("btn", "sld", "spn", "cmb", "chk"))
        return ok, knob
    t["s5"] = {}
    for mk in ("right_hemianopia", "tunnel_10"):
        t["s5"][mk] = sorted(tk["id"] for tk in TASKS if task_ok(tk, M[mk], C["bedside"])[0])
    t["s7"] = {}
    for cd in CONDS:
        a = assess(P("treatment"), M["central_scotoma_5"], cd)
        t["s7"][cd["id"]] = {e: a[e]["status"] for e in ESSENTIAL["treatment"]}
    a = assess(P("treatment"), M["central_scotoma_10"], C["bedside"])
    t["s8"] = {n: {"usable": a[n]["usable"], "knob": a[n]["focus"]} for n in ("btnPause", "btnBolus", "btnAlarmMute", "btnStop", "btnMenu")}
    # s9: every regression screen x mask x condition: does any essential widget lose sight (not usable)?
    combos = 0
    per_mask = {}
    for name in sorted(reg):
        for m in MASKS:
            for cd in CONDS:
                a = assess(os.path.join(U, "regression", name + ".ui"), m, cd)
                bad = [e for e in reg[name][3] if not a[e]["usable"]]
                if bad:
                    combos += 1
                    per_mask[m["id"]] = per_mask.get(m["id"], 0) + 1
    t["s9"] = {"screens": 60, "masks": 8, "conditions": 3, "combinations": 1440, "combos_with_essential_lost": combos, "per_mask": per_mask}
    for scr, mk in (("scr_47", "central_scotoma_5"), ("scr_29", "superior_altitudinal")):
        a = assess(os.path.join(U, "regression", scr + ".ui"), M[mk], C["bedside"])
        t["s9"][scr + "_" + mk + "_bedside"] = {e: a[e]["status"] for e in reg[scr][3]}
    t["s10"] = {"masks_in_pack": [m["id"] for m in MASKS]}
    os.makedirs(T, exist_ok=True)
    json.dump(t, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    json.dump(t, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    # ---------- check inputs ----------
    txt = open(P("settings")).read()
    w(os.path.join(CI, "ui_bad", "settings_truncated.ui"), txt[: len(txt) * 2 // 3])
    w(os.path.join(CI, "ui_bad", "service.ui"), ui_xml("service", "Service", 1024, 600, [
        wdg("QPushButton", "btnService", 16, 16, 200, 80, "Service")], ["btnService", "btnMissing"]))


if __name__ == "__main__":
    main()
