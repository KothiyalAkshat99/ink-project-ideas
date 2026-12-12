"""Seeded network builder for splicebook (stdlib only): the fictional Kettle Lake Telephone Cooperative's plant.

Builds routes as Python rows and writes them in the persona's CSV formats. Everything is deterministic for a given
seed. Coordinates are synthetic (a made-up district); no real addresses or people.
"""
import csv
import io
import random

from osp import COL, colour_name

CO_LATLON = (46.9524, -95.8731)

MODELS = [
    # model, trays, slots_per_tray, tray_type, note
    ("FOSC 450 C6", 6, 12, "single", "dome, feeder and hub"),
    ("FOSC 450 B6", 4, 12, "single", "dome, distribution"),
    ("FOSC 450 A4", 2, 12, "single", "small dome, end of line"),
    ("FOSC 450 D6-R", 6, 12, "mass", "dome with ribbon trays, 12 mass splices per tray"),
]


def wcsv(rows, header, delim=","):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=delim, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow([r.get(h, "") for h in header])
    return buf.getvalue()


class Route:
    def __init__(self, seed, start=CO_LATLON):
        self.rng = random.Random(seed)
        self.closures, self.cables, self.splitters, self.splices = [], [], [], []
        self.olt, self.customers = [], []
        self.cab = {}
        self.slot = {}
        self.pos = {"KLC": start}
        self.model = {m[0]: m for m in MODELS}
        self.cl_model = {}

    # ---- plant ----
    def closure(self, cid, model, kind, near, km, location):
        lat0, lon0 = self.pos[near]
        ang = self.rng.uniform(0, 6.283)
        import math
        lat = lat0 + km * 0.009 * math.cos(ang)
        lon = lon0 + km * 0.0132 * math.sin(ang)
        self.pos[cid] = (lat, lon)
        self.cl_model[cid] = model
        self.closures.append({"closure": cid, "model": model, "kind": kind, "lat": "%.6f" % lat,
                              "lon": "%.6f" % lon, "location": location})

    def cable(self, cid, kind, fibres, tubes, per, frm, to, metres, placement, ribbon=False):
        r = {"cable": cid, "kind": kind, "fibres": fibres, "from": frm, "to": to, "length_m": metres,
             "placement": placement}
        if ribbon:
            r.update(ribbons=tubes, fibres_per_ribbon=per)
        else:
            r.update(tubes=tubes, fibres_per_tube=per)
        self.cab[cid] = r
        self.cables.append(r)

    def splitter(self, sid, closure, ratio, tray):
        self.splitters.append({"closure": closure, "splitter": sid, "ratio": ratio, "tray": tray})

    def fspec(self, end, style="abbr"):
        """end = (cable, n) or (splitter, 'IN'|k) -> (cable, tube, fibre) tokens"""
        cab, n = end
        if cab.startswith("SP-"):
            return cab, "", str(n)
        c = self.cab[cab]
        if not c.get("tubes") and not c.get("ribbons"):
            return cab, "", "BL"
        per = int(c.get("fibres_per_tube") or c.get("fibres_per_ribbon"))
        t, p = (n - 1) // per + 1, (n - 1) % per + 1
        tn, pn = colour_name(t), colour_name(p)
        if style == "full":
            full = {v: k.title() for k, v in __import__("osp").FULL.items()}
            tn = full[tn.split("/")[0]] + (" stripe" if t > 12 else "")
            pn = full[pn]
        return cab, tn, pn

    def next_slot(self, cl, tray=None):
        slots = self.model[self.cl_model[cl]][2]
        t, s = self.slot.get(cl, (1, 0))
        if tray is not None and tray != t:
            t, s = tray, max([x["slot"] for x in self.splices if x["closure"] == cl and x["tray"] == tray] or [0])
        s += 1
        if s > slots and tray is None:
            t, s = t + 1, 1
        self.slot[cl] = (t, s)
        return t, s

    def splice(self, cl, a, b, tray=None, loss="", date="", crew="", style="abbr", method="fusion", raw=None):
        t, s = self.next_slot(cl, tray)
        ac, at, af = self.fspec(a, style)
        bc, bt, bf = self.fspec(b, style)
        row = {"closure": cl, "tray": t, "slot": s, "a_cable": ac, "a_tube": at, "a_fibre": af,
               "b_cable": bc, "b_tube": bt, "b_fibre": bf, "method": method, "loss_db": loss, "date": date,
               "crew": crew}
        if raw:
            row.update(raw)
        self.splices.append(row)
        return row

    def customer(self, acct, cl, metres, status="in service", service="gpon"):
        drop = "DRP-%s" % acct
        self.cable(drop, "drop", 1, 0, 0, cl, "PREM-%s" % acct, metres, self.rng.choice(["aerial", "buried"]))
        self.customers.append({"account": acct, "drop": drop, "closure": cl, "status": status,
                               "service": service})
        return drop

    def write(self, folder, files=("closures", "cables", "splitters", "splices", "olt_ports", "customers")):
        out = {}
        if "closures" in files:
            out["closures.csv"] = wcsv(self.closures, ["closure", "model", "kind", "lat", "lon", "location"])
        if "cables" in files:
            loose = [c for c in self.cables if "ribbons" not in c]
            rib = [c for c in self.cables if "ribbons" in c]
            if loose:
                for c in loose:
                    if c["kind"] == "drop":
                        c.setdefault("tubes", 0)
                        c.setdefault("fibres_per_tube", 0)
                out["cables.csv"] = wcsv(loose, ["cable", "kind", "fibres", "tubes", "fibres_per_tube", "from", "to",
                                                 "length_m", "placement"])
            if rib:
                out["ribbon_cables.csv"] = wcsv(rib, ["cable", "kind", "fibres", "ribbons", "fibres_per_ribbon",
                                                      "from", "to", "length_m", "placement"])
        if "splitters" in files:
            out["splitters.csv"] = wcsv(self.splitters, ["closure", "splitter", "ratio", "tray"])
        if "splices" in files:
            out["splices.csv"] = wcsv(self.splices, ["closure", "tray", "slot", "a_cable", "a_tube", "a_fibre",
                                                     "b_cable", "b_tube", "b_fibre", "method", "loss_db", "date",
                                                     "crew"])
        if "olt_ports" in files:
            out["olt_ports.csv"] = wcsv(self.olt, ["port", "kind", "cable", "fibre"])
        if "customers" in files:
            out["customers.csv"] = wcsv(self.customers, ["account", "drop", "closure", "status", "service"])
        return {folder + "/" + k: v for k, v in out.items()}
