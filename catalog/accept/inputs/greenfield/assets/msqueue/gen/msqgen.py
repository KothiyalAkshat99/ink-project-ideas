#!/usr/bin/env python3
"""msqueue asset generator + QA reference planner (stdlib only, deterministic).

Writes Annelies's platform files (samples/), check-only inputs (check_inputs/) and the truth the hidden checks
compare against (truth/). The reference planner below implements the rules exactly as the idea file states them
(ideas/msqueue.md, "The planning rules"), so every run list in truth/ is the unique answer.

    python3 -I gen/msqgen.py --out samples --truth truth --check-inputs check_inputs

All groups, contacts, samples and bookings are fictional; the instrument, software and consumable names are real
products used as the persona would name them. No network, no clock: every date is fixed.
"""
from __future__ import annotations

import argparse
import csv
import io
import itertools
import json
import random
import re
from datetime import datetime, timedelta
from pathlib import Path

FMT = "%Y-%m-%d %H:%M"


def dt(s: str) -> datetime:
    return datetime.strptime(s, FMT)


def fmt(d: datetime) -> str:
    return d.strftime(FMT)


# ----------------------------------------------------------------------------------------------- the platform
INSTRUMENTS = {
    "ORBI": dict(name="Orbitrap Exploris 480", lc="Vanquish Neo UHPLC", software="Xcalibur 4.6", layout="xcalibur",
                 current_method="P_DDA90", plates=["R", "G"], blank_position="B:A1", qc_position="B:A2",
                 method_dir="C:\\Xcalibur\\methods", data_dir="D:\\Data"),
    "XEVO": dict(name="Xevo TQ-XS", lc="ACQUITY UPLC I-Class", software="MassLynx 4.2", layout="masslynx",
                 current_method="M_AA_POS", plates=["1", "2"], blank_position="3:A,1", qc_position="3:A,2",
                 tune_file="TQXS_2027_02"),
    "QQQ": dict(name="6495C Triple Quadrupole", lc="1290 Infinity II", software="MassHunter Acquisition 12.1",
                layout="masshunter", current_method="L_LIPID_POS", plates=["P1", "P2"], blank_position="P3-A1",
                qc_position="P3-A2", method_dir="D:\\MassHunter\\Methods", data_dir="D:\\MassHunter\\Data"),
}
ZENO = dict(name="ZenoTOF 7600", lc="ExionLC AD", software="SCIEX OS 3.3", layout="sciex_os",
            current_method="Z_SWATH_PEP", plates=["1", "2"], blank_position="Rack 1:1", qc_position="Rack 1:2",
            rack_type="Rack Code 1.5mL x 54", plate_type="96 Well Plate", data_dir="D:\\SCIEX OS Data\\Platform\\Data")

# method, instrument, column, ion, lc_method, ms_method, run_min, inj_vol, qc_material
METHODS = [
    ("P_DIA60", "ORBI", "Aurora Ultimate C18 25cm x 75um", "pos", "nLC_60min", "DIA_60min_v3", 72, 2, "HeLa digest 200 ng"),
    ("P_DDA90", "ORBI", "Aurora Ultimate C18 25cm x 75um", "pos", "nLC_90min", "DDA_Top20_90min", 102, 2, "HeLa digest 200 ng"),
    ("P_TMT120", "ORBI", "Aurora Ultimate C18 25cm x 75um", "pos", "nLC_120min", "TMTpro_SPS_MS3_120min", 135, 2, "HeLa digest 200 ng"),
    ("P_DIA30", "ORBI", "PepMap Neo C18 15cm x 75um", "pos", "nLC_30min", "DIA_30min_v2", 40, 1, "HeLa digest 200 ng"),
    ("P_PHOS60", "ORBI", "PepMap Neo C18 15cm x 75um", "pos", "nLC_60min", "DIA_Phospho_60min", 72, 2, "HeLa digest 200 ng"),
    ("M_AA_POS", "XEVO", "ACQUITY BEH Amide 2.1x100mm", "pos", "HILIC_12min", "AA_MRM_POS_v5", 14, 2, "Pooled plasma QC"),
    ("M_AA_NEG", "XEVO", "ACQUITY BEH Amide 2.1x100mm", "neg", "HILIC_12min", "AA_MRM_NEG_v5", 14, 2, "Pooled plasma QC"),
    ("M_BA_NEG", "XEVO", "ACQUITY BEH C18 2.1x100mm", "neg", "RP_15min", "BileAcids_NEG_v2", 17, 5, "Pooled plasma QC"),
    ("M_BA_POS", "XEVO", "ACQUITY BEH C18 2.1x100mm", "pos", "RP_15min", "BileAcids_POS_v1", 17, 5, "Pooled plasma QC"),
    ("M_SCFA", "XEVO", "ACQUITY HSS T3 2.1x100mm", "neg", "RP_8min", "SCFA_3NPH_NEG_v4", 10, 1, "Pooled plasma QC"),
    ("M_TRP", "XEVO", "ACQUITY HSS T3 2.1x100mm", "pos", "RP_10min", "Tryptophan_POS_v2", 12, 2, "Pooled plasma QC"),
    ("L_LIPID_POS", "QQQ", "ZORBAX Eclipse Plus C18 2.1x100mm", "pos", "Lipid_18min", "Lipidyzer_POS_v7", 20, 2, "NIST SRM 1950 plasma"),
    ("L_LIPID_NEG", "QQQ", "ZORBAX Eclipse Plus C18 2.1x100mm", "neg", "Lipid_18min", "Lipidyzer_NEG_v7", 20, 2, "NIST SRM 1950 plasma"),
    ("L_STEROID", "QQQ", "Poroshell 120 EC-C18 2.1x50mm", "pos", "Steroid_9min", "Steroids_dMRM_v3", 11, 10, "NIST SRM 1950 plasma"),
]
ZENO_METHODS = [
    ("Z_SWATH_PEP", "ZENO", "Kinetex XB-C18 2.1x150mm", "pos", "Micro_20min", "ZenoSWATH_DIA_20min", 24, 5, "K562 digest 1 ug"),
    ("Z_EAD_LIPID", "ZENO", "Kinetex C8 2.1x100mm", "pos", "Lipid_EAD_15min", "EAD_Lipid_DDA_v1", 18, 2, "NIST SRM 1950 plasma"),
]
MCOLS = ["method", "instrument", "column", "ion_mode", "lc_method", "ms_method", "run_min", "inj_vol_ul", "qc_material"]


def method_table(extra=()):
    return {m[0]: dict(zip(MCOLS, m)) for m in list(METHODS) + list(extra)}


CHANGEOVER = dict(column_change=45, ion_mode_switch=20, lc_method_change=10, ms_method_only=5, after_open_access=45)

GROUPS = {  # code: (name, contact, share, usage_30d minutes per instrument)
    "CARDIO": ("Cardiac Proteomics", "cardiac-proteomics@lsi.example", 3, {"ORBI": 2400, "XEVO": 0, "QQQ": 0}),
    "SYNAPSE": ("Synapse Biology", "synapse-lab@lsi.example", 2, {"ORBI": 300, "XEVO": 0, "QQQ": 0}),
    "ZFDEV": ("Zebrafish Development", "zebrafish-dev@lsi.example", 1, {"ORBI": 600, "XEVO": 120, "QQQ": 0}),
    "MICROB": ("Gut Microbiome", "gut-microbiome@lsi.example", 2, {"ORBI": 0, "XEVO": 900, "QQQ": 0}),
    "PLANTMET": ("Plant Metabolism", "plant-metabolism@lsi.example", 2, {"ORBI": 0, "XEVO": 300, "QQQ": 200}),
    "LIPSIG": ("Lipid Signalling", "lipid-signalling@lsi.example", 3, {"ORBI": 0, "XEVO": 0, "QQQ": 1600}),
    "CLINPIL": ("Clinical Chemistry Pilot", "clinchem-pilot@lsi.example", 1, {"ORBI": 0, "XEVO": 400, "QQQ": 300}),
    "STRUCT": ("Structural Proteomics", "structural-proteomics@lsi.example", 2, {"ORBI": 1200, "XEVO": 0, "QQQ": 0}),
}

FORM_HEADER = ["Submission ID", "Submitted", "Group", "Contact", "Method", "Sample ID", "Tube label", "Priority",
               "Deadline", "Notes"]


# ----------------------------------------------------------------------------------------------- intake
def parse_intake(path: Path, methods, file_idx=0):
    """Accepted sample rows + rejects [(line, reason)] by the s1 rules."""
    text = path.read_bytes().decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))
    head = [h.strip() for h in rows[0]]
    acc, rej, seen = [], [], set()
    for ln, r in enumerate(rows[1:], start=2):
        if not any(c.strip() for c in r):
            continue
        d = {h: (r[i].strip() if i < len(r) else "") for i, h in enumerate(head)}
        if d["Method"] not in methods:
            rej.append((ln, "unknown method " + d["Method"]))
            continue
        if not d["Sample ID"]:
            rej.append((ln, "empty sample id"))
            continue
        key = (d["Submission ID"], d["Sample ID"])
        if key in seen:
            rej.append((ln, "duplicate sample id " + d["Sample ID"]))
            continue
        seen.add(key)
        acc.append(dict(sub=d["Submission ID"], submitted=d["Submitted"], group=d["Group"], contact=d["Contact"],
                        method=d["Method"], sid=d["Sample ID"], tube=d["Tube label"],
                        priority=(d["Priority"] or "normal").lower(), deadline=d["Deadline"], file=file_idx, line=ln))
    return acc, rej


def fifo_key(s):
    return (s["submitted"], s["file"], s["line"])


# ----------------------------------------------------------------------------------------------- planner
def chg(methods, a, b, co=CHANGEOVER):
    if a == b:
        return 0
    ma, mb = methods[a], methods[b]
    if ma["column"] != mb["column"]:
        return co["column_change"]
    if ma["ion_mode"] != mb["ion_mode"]:
        return co["ion_mode_switch"] + (co["lc_method_change"] if ma["lc_method"] != mb["lc_method"] else 0)
    if ma["lc_method"] != mb["lc_method"]:
        return co["lc_method_change"]
    return co["ms_method_only"]


class Layout:
    """Lays rows out in time, honouring booked windows (s3)."""

    def __init__(self, methods, start, bookings=()):
        self.m, self.t, self.rows = methods, start, []
        self.bookings = sorted(bookings, key=lambda b: b["start"])

    def _place(self, typ, sid, method, dur, sample=None):
        hit = False
        while True:
            b = next((b for b in self.bookings if self.t < b["end"] and self.t + timedelta(minutes=dur) > b["start"]), None)
            if not b:
                break
            self.rows.append(dict(type="Booked", sid="", method="", start=b["start"], dur=int((b["end"] - b["start"]).total_seconds() // 60), sample=None, booking=b))
            self.t = max(self.t, b["end"])
            hit = True
        if hit:
            return False
        self.rows.append(dict(type=typ, sid=sid, method=method, start=self.t, dur=dur, sample=sample))
        self.t += timedelta(minutes=dur)
        return True

    def put(self, typ, sid, method, sample=None, dur=None):
        """Returns True when an open-access booking forced a re-setup (QC counter resets)."""
        if dur is None:
            dur = self.m[method]["run_min"]
        if self._place(typ, sid, method, dur, sample):
            return False
        if typ == "Changeover":
            self.put("Changeover", "", method, dur=CHANGEOVER["after_open_access"])
            return True
        self.put("Changeover", "", method, dur=CHANGEOVER["after_open_access"])
        if typ == "Sample":
            self.put("Blank", "", method)
            self.put("QC", "", method)
        elif typ == "QC":
            self.put("Blank", "", method)
        self.put(typ, sid, method, sample, dur)
        return True

    def block(self, method, samples):
        self.put("Blank", "", method)
        self.put("QC", "", method)
        k = 0
        for s in samples:
            if self.put("Sample", s["sid"], method, s):
                k = 0
            k += 1
            if k == 10:
                self.put("QC", "", method)
                k = 0
        if k:
            self.put("QC", "", method)


def subs_of(samples):
    out = {}
    for s in samples:
        out.setdefault(s["sub"], []).append(s)
    return out


def sub_key(sub_samples, usage, groups, inst):
    s0 = sub_samples[0]
    urgent = 0 if any(s["priority"] == "urgent" for s in sub_samples) else 1
    dl = min((s["deadline"] for s in sub_samples if s["deadline"]), default="9999-12-31")
    g = groups[s0["group"]] if groups else None
    ratio = usage.get(s0["group"], 0) / g["share"] if g else 0
    return (urgent, dl, ratio, min(s["submitted"] for s in sub_samples), s0["sub"])


def order_batch(method, samples, usage, groups, methods):
    """Within one method batch: whole submissions; with groups: urgent, deadline, usage/share, submitted, id."""
    subs = subs_of(sorted(samples, key=fifo_key))
    if not groups:
        return [s for sub in sorted(subs, key=lambda k: fifo_key(subs[k][0])) for s in subs[sub]]
    out, left = [], dict(subs)
    while left:
        best = min(left, key=lambda k: sub_key(left[k], usage, groups, None))
        ss = left.pop(best)
        out.extend(ss)
        usage[ss[0]["group"]] = usage.get(ss[0]["group"], 0) + len(ss) * methods[method]["run_min"]
    return out


def greedy_order(batches, cur, methods, groups):
    order, left = [], dict(batches)
    while left:
        cand = list(left)
        if groups:
            urg = [m for m in cand if any(s["priority"] == "urgent" for s in left[m])]
            if urg:
                cand = urg
                first = lambda m: min(s["submitted"] for s in left[m] if s["priority"] == "urgent")
            else:
                first = lambda m: min(s["submitted"] for s in left[m])
        else:
            first = lambda m: min(s["submitted"] for s in left[m])
        nxt = min(cand, key=lambda m: (chg(methods, cur, m), first(m), m))
        order.append(nxt)
        left.pop(nxt)
        cur = nxt
    return order


def plan(samples, inst, methods, start, strategy="batched", bookings=(), groups=None, current=None,
         order_override=None):
    samples = sorted([s for s in samples if methods[s["method"]]["instrument"] == inst], key=fifo_key)
    lay = Layout(methods, dt(start) if isinstance(start, str) else start, bookings if strategy != "fifo" else ())
    if not samples:
        return lay.rows
    if strategy == "fifo":
        blocks = [list(g) for _, g in itertools.groupby(samples, key=lambda s: s["method"])]
        for b in blocks:
            lay.block(b[0]["method"], b)
        lay.put("Blank", "", blocks[-1][0]["method"])
        return lay.rows
    cur = current or INSTRUMENTS.get(inst, ZENO)["current_method"]
    batches = {}
    for s in samples:
        batches.setdefault(s["method"], []).append(s)
    order = order_override or greedy_order(batches, cur, methods, groups)
    usage = {g: v["usage"][inst] for g, v in groups.items()} if groups else {}
    for m in order:
        c = chg(methods, cur, m)
        if c:
            lay.put("Changeover", "", m, dur=c)
        lay.block(m, order_batch(m, batches[m], usage, groups, methods))
        cur = m
    lay.put("Blank", "", cur)
    return lay.rows


def plan_csv(rows):
    out = ["type,sample_id,method,start"]
    for r in rows:
        out.append(f"{r['type']},{r['sid']},{r['method']},{fmt(r['start'])}")
    return "\n".join(out) + "\n"


def finishes(rows):
    fin = {}
    for r in rows:
        if r["type"] == "Sample":
            e = r["start"] + timedelta(minutes=r["dur"])
            k = r["sample"]["sub"]
            fin[k] = max(fin.get(k, e), e)
    return fin


def late_minutes(rows):
    fin, dls = finishes(rows), {}
    for r in rows:
        if r["type"] == "Sample" and r["sample"]["deadline"]:
            dls[r["sample"]["sub"]] = r["sample"]["deadline"]
    tot = 0
    for k, d in dls.items():
        lim = datetime.strptime(d, "%Y-%m-%d") + timedelta(days=1)
        tot += max(0, int((fin[k] - lim).total_seconds() // 60))
    return tot


def metrics(rows):
    return dict(samples=sum(r["type"] == "Sample" for r in rows), qcs=sum(r["type"] == "QC" for r in rows),
                blanks=sum(r["type"] == "Blank" for r in rows),
                changeovers=sum(r["type"] == "Changeover" for r in rows),
                changeover_min=sum(r["dur"] for r in rows if r["type"] == "Changeover"),
                late_min=late_minutes(rows))


# ----------------------------------------------------------------------------------------------- exports (s2, s8)
def assign_files(rows, inst, cfg, date):
    """Injection rows get data file names and vial positions (s2 rule)."""
    yymmdd = date.strftime("%y%m%d")
    n, well, out, gap = 0, 0, [], 0
    for r in rows:
        if r["type"] not in ("Blank", "QC", "Sample"):
            gap += r["dur"]
            continue
        n += 1
        label = r["sid"] if r["type"] == "Sample" else r["type"]
        if r["type"] == "Blank":
            pos = cfg["blank_position"]
        elif r["type"] == "QC":
            pos = cfg["qc_position"]
        else:
            if well >= 96 * len(cfg["plates"]):
                raise ValueError("autosampler full")
            plate, w = cfg["plates"][well // 96], well % 96
            row, col = "ABCDEFGH"[w // 12], w % 12 + 1
            pos = {"xcalibur": f"{plate}:{row}{col}", "masslynx": f"{plate}:{row},{col}",
                   "masshunter": f"{plate}-{row}{col}", "sciex_os": f"{plate}:{row}{col}"}[cfg["layout"]]
            well += 1
        out.append(dict(r, file=f"{yymmdd}_{inst}_{n:03d}_{label}", pos=pos, n=n, prev_gap=gap))
        gap = 0
    return out


def export(rows, inst, cfg, methods, date):
    inj = assign_files(rows, inst, cfg, date)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    lay = cfg["layout"]
    if lay == "xcalibur":
        head = ["Sample Type", "File Name", "Sample ID", "Path", "Instrument Method", "Process Method",
                "Calibration File", "Position", "Inj Vol", "Level", "Sample Wt", "Sample Vol", "ISTD Amt",
                "Dil Factor", "Comment", "Sample Name"]
        w.writerow(["Bracket Type=4"] + [""] * (len(head) - 1))
        w.writerow(head)
        for r in inj:
            m = methods[r["method"]]
            st = {"Sample": "Unknown"}.get(r["type"], r["type"])
            sid = r["sid"] if r["type"] == "Sample" else r["type"]
            name = r["sample"]["tube"] if r["type"] == "Sample" else ("Blank" if r["type"] == "Blank" else m["qc_material"])
            w.writerow([st, r["file"], sid, f"{cfg['data_dir']}\\{date:%Y}\\{date:%m}",
                        f"{cfg['method_dir']}\\{m['ms_method']}", "", "", r["pos"], m["inj_vol_ul"], "", "0", "0",
                        "0", "1", r["sample"]["sub"] if r["sample"] else "", name])
    elif lay == "masslynx":
        w.writerow(["Index", "FILE_NAME", "FILE_TEXT", "MS_FILE", "MS_TUNE_FILE", "INLET_FILE", "BOTTLE", "INJ_VOL", "TYPE"])
        for r in inj:
            m = methods[r["method"]]
            text = f"{r['sample']['sub']} {r['sample']['tube']}" if r["sample"] else ("Solvent blank" if r["type"] == "Blank" else m["qc_material"])
            w.writerow([r["n"], r["file"], text, m["ms_method"], cfg["tune_file"], m["lc_method"], r["pos"],
                        m["inj_vol_ul"], {"Sample": "Analyte"}.get(r["type"], r["type"])])
    elif lay == "masshunter":
        w.writerow(["Sample Name", "Sample Position", "Method", "Data File", "Sample Type", "Inj Vol (ul)", "Comment"])
        for r in inj:
            m = methods[r["method"]]
            name = r["sid"] if r["sample"] else ("Blank" if r["type"] == "Blank" else m["qc_material"])
            w.writerow([name, r["pos"], f"{cfg['method_dir']}\\{m['ms_method']}.m",
                        f"{cfg['data_dir']}\\{date:%Y}\\{r['file']}.d", r["type"], m["inj_vol_ul"],
                        r["sample"]["sub"] if r["sample"] else ""])
    elif lay == "sciex_os":
        w.writerow(["Sample Name", "Sample ID", "Barcode ID", "Sample Type", "Rack Type", "Rack Position",
                    "Plate Type", "Plate Position", "Vial Position", "Acquisition Method", "Injection Volume",
                    "Data File"])
        for r in inj:
            m = methods[r["method"]]
            if r["sample"]:
                plate, vial = r["pos"].split(":")
                rack_type, rack_pos, plate_type, plate_pos = "", "", cfg["plate_type"], plate
            else:
                rack, vial = r["pos"].split(":")
                rack_type, rack_pos, plate_type, plate_pos = cfg["rack_type"], rack.replace("Rack ", ""), "", ""
            name = r["sid"] if r["sample"] else ("Blank" if r["type"] == "Blank" else m["qc_material"])
            w.writerow([name, r["sample"]["tube"] if r["sample"] else "", "",
                        {"Sample": "Unknown", "QC": "Quality Control", "Blank": "Solvent"}[r["type"]], rack_type,
                        rack_pos, plate_type, plate_pos, vial, m["ms_method"], m["inj_vol_ul"], r["file"]])
    return buf.getvalue(), inj


# ----------------------------------------------------------------------------------------------- queue state (s5-s9)
class Queue:
    def __init__(self, methods):
        self.m = methods
        self.samples = {}      # (sub, sid) -> sample dict + status/attempts
        self.committed = {}    # file -> row
        self.history = []      # applied log rows per instrument, in order
        self.current = {k: v["current_method"] for k, v in INSTRUMENTS.items()}
        self.current["ZENO"] = ZENO["current_method"]
        self.free_at = {}
        self.mails = {}        # filename -> text
        self.mail_era = True

    def add(self, rows):
        for s in rows:
            k = (s["sub"], s["sid"])
            if k not in self.samples:
                self.samples[k] = dict(s, status="pending", attempts=0)

    def pending(self):
        return [s for s in self.samples.values() if s["status"] == "pending"]

    def plan(self, inst, start, groups=None, commit=True):
        st = dt(start)
        if inst in self.free_at and self.free_at[inst] > st:
            st = self.free_at[inst]
        rows = plan(self.pending(), inst, self.m, st, groups=groups, current=self.current[inst])
        if commit:
            inj = assign_files(rows, inst, INSTRUMENTS.get(inst, ZENO), st)
            self.last_inj = inj
            for r in inj:
                self.committed[r["file"]] = r
                if r["sample"]:
                    self.samples[(r["sample"]["sub"], r["sample"]["sid"])]["status"] = "planned"
        return rows

    def update(self, log_rows, inst, qc_results=None):
        seen = set()
        for lr in log_rows:
            r = self.committed[lr["Data File"]]
            seen.add(lr["Data File"])
            self.history.append(dict(file=lr["Data File"], type=r["type"], method=r["method"], status=lr["Status"],
                                     sample=r["sample"], inst=inst))
            if lr["Status"] == "Completed":
                self.current[inst] = r["method"]
            if r["sample"]:
                s = self.samples[(r["sample"]["sub"], r["sample"]["sid"])]
                if lr["Status"] == "Completed":
                    s["status"] = "done"
                else:
                    s["attempts"] += 1
                    s["status"] = "hold" if s["attempts"] >= 2 else "pending"
                    if s["status"] == "hold":
                        self._mail(f"{s['sub']}_{s['sid']}_hold.eml", s, f"sample {s['sid']} on hold after 2 failed injections")
            self.free_at[inst] = dt(lr["Finished"])
        for f, r in self.committed.items():
            if r["sample"] and f not in seen:
                s = self.samples[(r["sample"]["sub"], r["sample"]["sid"])]
                if s["status"] == "planned" and r["method"] and self.m[r["method"]]["instrument"] == inst:
                    s["status"] = "pending"
        self.committed = {f: r for f, r in self.committed.items() if self.m[r["method"]]["instrument"] != inst}
        if qc_results is not None:
            res = bracket_status([h for h in self.history if h["inst"] == inst], qc_results)
            for h in self.history:
                if h["inst"] == inst and h["sample"] and res.get(h["file"]) == "invalid":
                    s = self.samples[(h["sample"]["sub"], h["sample"]["sid"])]
                    if s["status"] == "done":
                        s["status"] = "pending"
                        h["requeued"] = True
        for sub in sorted({s["sub"] for s in self.samples.values()}):
            ss = [s for s in self.samples.values() if s["sub"] == sub]
            if all(s["status"] == "done" for s in ss):
                self._mail(f"{sub}_complete.eml", ss[0], f"{sub} complete ({len(ss)}/{len(ss)} injected)")

    def _mail(self, name, s, subject):
        if not self.mail_era or name in self.mails:
            return
        self.mails[name] = subject

    def status_rows(self):
        out = []
        for sub in sorted({s["sub"] for s in self.samples.values()}):
            ss = [s for s in self.samples.values() if s["sub"] == sub]
            c = lambda st: sum(s["status"] == st for s in ss)
            out.append([sub, ss[0]["group"], len(ss), c("done"), c("pending") + c("planned"), c("hold")])
        return out


def bracket_status(hist, qc_results):
    """s6 rule: a completed sample is valid when the nearest passing QC before and after it (same method, no
    method change in between) exist and at most 10 completed samples lie between them; 'open' if no QC after yet."""
    res = {}
    passing = lambda h: h["type"] == "QC" and h["status"] == "Completed" and qc_results.get(h["file"]) == "PASS"
    for i, h in enumerate(hist):
        if h["type"] != "Sample" or h["status"] != "Completed":
            continue
        a = None
        for j in range(i - 1, -1, -1):
            if hist[j]["method"] != h["method"]:
                break
            if passing(hist[j]):
                a = j
                break
        b, ended = None, True
        for j in range(i + 1, len(hist)):
            if hist[j]["method"] != h["method"]:
                ended = False
                break
            if passing(hist[j]):
                b = j
                ended = False
                break
        if a is None:
            res[h["file"]] = "invalid"
        elif b is None:
            res[h["file"]] = "open" if ended else "invalid"
        else:
            n = sum(1 for k in range(a + 1, b) if hist[k]["type"] == "Sample" and hist[k]["status"] == "Completed")
            res[h["file"]] = "ok" if n <= 10 else "invalid"
    return res


# ----------------------------------------------------------------------------------------------- writers
def write(path: Path, text: str, enc="utf-8", bom=False, newline="\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.replace("\r\n", "\n").replace("\n", newline).encode(enc)
    if bom:
        data = b"\xef\xbb\xbf" + data
    path.write_bytes(data)


def num(x, nd):
    t = f"{x:.{nd}f}"
    return t[1:] if t.startswith("-") and float(t) == 0 else t


def csv_text(rows, lt="\n"):
    buf = io.StringIO()
    csv.writer(buf, lineterminator=lt).writerows(rows)
    return buf.getvalue()


def form_rows(subs):
    """subs: list of (sub, submitted, group, method, [(sid, tube)], priority, deadline, notes)."""
    out = [FORM_HEADER]
    for sub, when, grp, meth, samples, prio, dl, notes in subs:
        for i, (sid, tube) in enumerate(samples):
            out.append([sub, when, grp, GROUPS.get(grp, ("", "unknown@lsi.example"))[1], meth, sid, tube, prio, dl,
                        notes if i == 0 else ""])
    return out


def series(prefix, n, tube_fmt, start=1):
    return [(f"{prefix}{i:02d}", tube_fmt.format(i=i)) for i in range(start, start + n)]


def instruments_toml(extra_zeno=False):
    lines = ["# LC-MS systems of the platform. Positions are as each vendor's software writes them.",
             "# current_method = what is installed on the system right now (update when you change it by hand).", ""]
    for k, v in INSTRUMENTS.items():
        lines.append(f"[instruments.{k}]")
        for kk, vv in v.items():
            if isinstance(vv, list):
                lines.append(f'{kk} = [{", ".join(chr(34) + x + chr(34) for x in vv)}]')
            else:
                lines.append(f"{kk} = '{vv}'" if "\\" in vv else f'{kk} = "{vv}"')
        lines.append("")
    return "\n".join(lines)


def zeno_toml():
    lines = ["# ZenoTOF 7600 + ExionLC AD, delivered May 2027. Same keys as instruments.toml, plus its methods.", "",
             "[instruments.ZENO]"]
    for kk, vv in ZENO.items():
        if isinstance(vv, list):
            lines.append(f'{kk} = [{", ".join(chr(34) + x + chr(34) for x in vv)}]')
        else:
            lines.append(f"{kk} = '{vv}'" if "\\" in vv else f'{kk} = "{vv}"')
    for m in ZENO_METHODS:
        d = dict(zip(MCOLS, m))
        lines += ["", "[[methods]]"]
        for kk in MCOLS:
            if kk == "instrument":
                continue
            vv = d[kk]
            lines.append(f"{kk} = {vv}" if isinstance(vv, int) else f'{kk} = "{vv}"')
    return "\n".join(lines) + "\n"


def groups_toml():
    lines = ["# Research groups served by the platform. share = agreed weight for fair share (from the 2027 service",
             "# agreement); usage_min = instrument minutes used in the last 30 days (from last month's invoicing run).", ""]
    for k, (name, contact, share, usage) in GROUPS.items():
        lines += [f"[groups.{k}]", f'name = "{name}"', f'contact = "{contact}"', f"share = {share}",
                  "usage_min = { " + ", ".join(f"{i} = {u}" for i, u in usage.items()) + " }", ""]
    return "\n".join(lines)


def groups_cfg():
    return {k: dict(name=v[0], contact=v[1], share=v[2], usage=v[3]) for k, v in GROUPS.items()}


def ics(events):
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Stratocore//PPMS calendar export//EN", "CALSCALE:GREGORIAN",
           "X-WR-CALNAME:6495C (QQQ) open access"]
    for e in events:
        out += ["BEGIN:VEVENT", f"UID:{e['uid']}@ppms", f"DTSTAMP:{e['created']}", f"CREATED:{e['created']}",
                f"DTSTART:{e['start']:%Y%m%dT%H%M%S}", f"DTEND:{e['end']:%Y%m%dT%H%M%S}",
                f"SUMMARY:QQQ open access - {e['group']}", "LOCATION:QQQ",
                f"DESCRIPTION:Group: {e['group']}\\nMethod: {e['method']}\\nSamples: {e['n']}\\nBooked via PPMS",
                f"STATUS:{e.get('status', 'CONFIRMED')}", "END:VEVENT"]
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"


def log_csv(rows):
    out = [["Data File", "Sample Type", "Started", "Finished", "Status"]]
    for r in rows:
        out.append([r["Data File"], r["Sample Type"], r["Started"], r["Finished"], r["Status"]])
    return csv_text(out)


def make_log(inj, statuses=None, stop_after=None, gap_min=1):
    """Run log rows for committed injections; statuses: {file index (1-based): Failed/Aborted}."""
    statuses = statuses or {}
    out, t = [], None
    for r in inj:
        if stop_after is not None and r["n"] > stop_after:
            break
        st = statuses.get(r["n"], "Completed")
        dur = r["dur"] if st == "Completed" else max(2, r["dur"] // 3)
        # the instrument starts the next injection as soon as the previous one ends (plus the changeover minutes
        # the plan put in front of it)
        t = r["start"] if t is None else t + timedelta(minutes=r["prev_gap"])
        out.append({"Data File": r["file"], "Sample Type": r["type"], "Started": fmt(t),
                    "Finished": fmt(t + timedelta(minutes=dur)), "Status": st})
        t = t + timedelta(minutes=dur)
    return out


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    S, T, C = Path(a.out), Path(a.truth), Path(a.check_inputs)
    M = method_table()
    rnd = random.Random(4545)
    truth = {}

    # ---------------- facility
    write(S / "facility/instruments.toml", instruments_toml())
    write(S / "facility/methods.csv", csv_text([MCOLS] + [list(m) for m in METHODS]))
    write(S / "facility/README.txt",
          "Platform facility files (maintained by Annelies).\n"
          "instruments.toml  the three LC-MS systems, vial positions, method/data folders on the instrument PCs\n"
          "methods.csv       every validated method: column, ion mode, LC gradient, MS method, run time incl.\n"
          "                  re-equilibration, injection volume and the QC material run with it\n"
          "Run times are what the sequence really takes per injection; blanks and QCs use the method's run time.\n")

    # ---------------- s1: first-come run lists
    s1 = [
        ("SUB-2027-0311", "2027-03-03 10:14", "CARDIO", "P_DIA60", series("LV-TAC-", 12, "LV TAC wk{i}"), "normal", "", "TAC model, left ventricle"),
        ("SUB-2027-0312", "2027-03-03 16:40", "SYNAPSE", "P_DDA90", series("SYN-HIP-", 6, "hippocampus PSD {i}"), "normal", "", ""),
        ("SUB-2027-0313", "2027-03-04 09:05", "MICROB", "M_SCFA", series("FEC-", 20, "faecal water {i}"), "normal", "", "3-NPH derivatised"),
        # entered late in the form tool but submitted before 0313: FIFO goes by the Submitted column
        ("SUB-2027-0314", "2027-03-05 11:30", "CARDIO", "P_DIA60", series("LV-SHAM-", 14, "LV sham wk{i}"), "normal", "", ""),
        ("SUB-2027-0315", "2027-03-05 13:02", "PLANTMET", "M_AA_POS", series("AT-ROOT-", 11, "Arabidopsis root {i}"), "normal", "", ""),
        ("SUB-2027-0316", "2027-03-04 08:20", "ZFDEV", "P_DIA30", series("ZF-72H-", 8, "72 hpf pool {i}"), "normal", "", "low input"),
        ("SUB-2027-0317", "2027-03-06 09:45", "PLANTMET", "M_AA_NEG", series("AT-ROOT-", 11, "Arabidopsis root {i}"), "normal", "", "same extracts as 0315"),
        ("SUB-2027-0318", "2027-03-06 15:12", "LIPSIG", "L_LIPID_POS", series("PL-", 16, "plasma lipids {i}"), "normal", "", ""),
        ("SUB-2027-0319", "2027-03-07 10:00", "LIPSIG", "L_LIPID-POS", series("PL-", 4, "plasma lipids rerun {i}", 17), "normal", "", "reruns"),
        ("SUB-2027-0320", "2027-03-07 17:21", "SYNAPSE", "P_DIA60", series("SYN-CTX-", 9, "cortex {i}"), "normal", "", ""),
    ]
    rows = form_rows(s1)
    # traps: a duplicated tube in 0316, an empty sample id in 0315, 0314 placed before 0316 in the file (0316 was submitted first)
    zf = [r for r in rows if r[0] == "SUB-2027-0316"]
    zf[5][5] = "ZF-72H-03"
    pm = [r for r in rows if r[0] == "SUB-2027-0315"]
    pm[7][5] = ""
    order = ["SUB-2027-0311", "SUB-2027-0312", "SUB-2027-0313", "SUB-2027-0314", "SUB-2027-0316", "SUB-2027-0315",
             "SUB-2027-0317", "SUB-2027-0318", "SUB-2027-0319", "SUB-2027-0320"]
    rows = [rows[0]] + [r for o in order for r in rows[1:] if r[0] == o]
    p1 = S / "intake/form_export_2027-03-08.csv"
    write(p1, csv_text(rows, "\r\n"), bom=True, newline="\r\n")
    acc1, rej1 = parse_intake(p1, M)
    for inst in ("ORBI", "XEVO", "QQQ"):
        write(T / f"s1_plan_{inst}.csv", plan_csv(plan(acc1, inst, M, "2027-03-09 08:00", "fifo")))
    truth["s1"] = dict(rejects=[list(x) for x in rej1], accepted=len(acc1),
                       per_instrument={i: sum(M[s["method"]]["instrument"] == i for s in acc1) for i in INSTRUMENTS})
    write(C / "form_export_broken_header.csv",
          csv_text([["Submission", "Submitted", "Group", "Method", "Sample"], ["SUB-2027-0399", "2027-03-07 09:00",
                                                                             "CARDIO", "P_DIA60", "X-01"]]))

    # ---------------- s2: instrument sequence files
    feb = [("SUB-2027-0201", "2027-02-10 09:00", "CARDIO", "P_DIA60", series("HRT-", 3, "heart pilot {i}"), "normal", "", ""),
           ("SUB-2027-0203", "2027-02-11 09:00", "MICROB", "M_SCFA", series("CEC-", 3, "caecum {i}"), "normal", "", ""),
           ("SUB-2027-0204", "2027-02-11 10:00", "LIPSIG", "L_LIPID_NEG", series("LN-", 3, "plasma neg {i}"), "normal", "", "")]
    pf = S / "instrument_examples/_feb_form.csv"
    write(pf, csv_text(form_rows(feb)))
    accf, _ = parse_intake(pf, M)
    pf.unlink()
    for inst, fname in (("ORBI", "xcalibur_sequence_2027-02-12.csv"), ("XEVO", "masslynx_samplelist_2027-02-12.csv"),
                        ("QQQ", "masshunter_worklist_2027-02-12.csv")):
        txt, _ = export(plan(accf, inst, M, "2027-02-12 08:30", "fifo"), inst, INSTRUMENTS[inst], M, datetime(2027, 2, 12))
        write(S / "instrument_examples" / fname, txt, newline="\r\n")
    write(S / "instrument_examples/NOTES.txt",
          "Exported from the instrument PCs on 12 Feb 2027 (a small run Annelies set up by hand).\n"
          "ORBI: Xcalibur 4.6 sequence, File > Export > CSV. Import the same way.\n"
          "XEVO: MassLynx 4.2 sample list, exported as CSV from the sample list editor.\n"
          "QQQ:  MassHunter Acquisition worklist, Worklist > Export > CSV.\n"
          "File names: yymmdd_SYSTEM_nnn_label, nnn counts injections in the list (blanks and QCs too),\n"
          "label = sample id, Blank or QC. Sample plates are filled A1, A2 ... A12, B1 ... row by row; the\n"
          "second plate starts when the first has 96. Blank and QC vials sit in fixed positions.\n")
    s2 = [
        ("SUB-2027-0331", "2027-03-10 09:12", "STRUCT", "P_DIA60", series("XL-", 64, "crosslink fraction {i}"), "normal", "", "64 SEC fractions"),
        ("SUB-2027-0332", "2027-03-10 14:30", "CARDIO", "P_DIA60", series("LV-TAC2-", 46, "LV TAC cohort 2 #{i}"), "normal", "", ""),
        ("SUB-2027-0333", "2027-03-11 10:00", "MICROB", "M_SCFA", series("FEC2-", 18, "faecal water b2 {i}"), "normal", "", ""),
        ("SUB-2027-0334", "2027-03-11 11:15", "LIPSIG", "L_LIPID_NEG", series("PLN-", 12, "plasma lipids neg {i}"), "normal", "", ""),
    ]
    p2 = S / "intake/form_export_2027-03-15.csv"
    write(p2, csv_text(form_rows(s2), "\r\n"), bom=True, newline="\r\n")
    acc2, _ = parse_intake(p2, M)
    d2 = datetime(2027, 3, 16)
    for inst in ("ORBI", "XEVO", "QQQ"):
        txt, inj = export(plan(acc2, inst, M, "2027-03-16 08:00", "fifo"), inst, INSTRUMENTS[inst], M, d2)
        write(T / f"s2_export_{inst}.csv", txt, newline="\r\n")
    big = [("SUB-2027-0390", "2027-03-12 09:00", "STRUCT", "P_DIA30", series("XLB-", 200, "fraction {i}", 1), "normal", "", "")]
    write(C / "form_export_too_many.csv", csv_text(form_rows(big), "\r\n"), bom=True, newline="\r\n")

    # ---------------- s3: batching, changeovers, open-access bookings
    write(S / "facility/changeover.toml",
          "# Minutes to switch an instrument between methods (agreed with the platform staff, March 2027).\n"
          "# Column swap includes purging, equilibration and a check injection; open access means the system comes\n"
          "# back from a user with their own column and must be set up again.\n"
          "column_change = 45\nion_mode_switch = 20\nlc_method_change = 10\nms_method_only = 5\nafter_open_access = 45\n")
    s3 = [
        ("SUB-2027-0341", "2027-03-16 09:00", "CARDIO", "P_DIA60", series("LV-TAC3-", 14, "TAC cohort 3 #{i}"), "normal", "", ""),
        ("SUB-2027-0342", "2027-03-16 10:30", "ZFDEV", "P_DIA30", series("ZF-48H-", 9, "48 hpf pool {i}"), "normal", "", ""),
        ("SUB-2027-0343", "2027-03-16 15:45", "SYNAPSE", "P_DDA90", series("SYN-STR-", 5, "striatum {i}"), "normal", "", ""),
        ("SUB-2027-0344", "2027-03-17 08:50", "CARDIO", "P_DIA60", series("LV-TAC3-", 8, "TAC cohort 3 #{i}", 15), "normal", "", "second half"),
        ("SUB-2027-0345", "2027-03-17 11:20", "ZFDEV", "P_DIA30", series("ZF-96H-", 6, "96 hpf pool {i}"), "normal", "", ""),
        ("SUB-2027-0346", "2027-03-17 13:00", "STRUCT", "P_PHOS60", series("PHO-", 12, "phospho enrich {i}"), "normal", "", ""),
        ("SUB-2027-0347", "2027-03-18 09:10", "SYNAPSE", "P_TMT120", series("TMT-SET", 3, "TMTpro set {i}"), "normal", "", "fractionated"),
        ("SUB-2027-0348", "2027-03-17 14:00", "MICROB", "M_SCFA", series("SC-", 15, "caecal {i}"), "normal", "", ""),
        ("SUB-2027-0349", "2027-03-17 16:00", "PLANTMET", "M_AA_NEG", series("LEAF-", 12, "leaf extract {i}"), "normal", "", ""),
        ("SUB-2027-0350", "2027-03-18 10:00", "MICROB", "M_BA_NEG", series("BA-", 10, "bile acid {i}"), "normal", "", ""),
        ("SUB-2027-0351", "2027-03-18 11:00", "PLANTMET", "M_AA_POS", series("LEAF-", 12, "leaf extract {i}"), "normal", "", ""),
        ("SUB-2027-0352", "2027-03-18 12:00", "CLINPIL", "M_TRP", series("CSF-", 8, "CSF pilot {i}"), "normal", "", ""),
        ("SUB-2027-0353", "2027-03-17 09:30", "LIPSIG", "L_LIPID_NEG", series("PLN2-", 18, "plasma neg {i}"), "normal", "", ""),
        ("SUB-2027-0354", "2027-03-17 10:30", "CLINPIL", "L_STEROID", series("SER-", 14, "serum steroid {i}"), "normal", "", ""),
        ("SUB-2027-0355", "2027-03-18 08:00", "LIPSIG", "L_LIPID_POS", series("PLP2-", 18, "plasma pos {i}"), "normal", "", ""),
    ]
    p3 = S / "intake/form_export_2027-03-22.csv"
    write(p3, csv_text(form_rows(s3), "\r\n"), bom=True, newline="\r\n")
    acc3, _ = parse_intake(p3, M)
    bk3 = [dict(uid="88412", created="20270310T091500", group="ZFDEV", method="L_LIPID_POS", n=12,
                start=datetime(2027, 3, 23, 13, 0), end=datetime(2027, 3, 23, 17, 0)),
           dict(uid="88419", created="20270311T140000", group="PLANTMET", method="L_STEROID", n=6,
                start=datetime(2027, 3, 23, 8, 0), end=datetime(2027, 3, 23, 10, 0), status="CANCELLED"),
           dict(uid="88430", created="20270314T100500", group="SYNAPSE", method="L_LIPID_NEG", n=8,
                start=datetime(2027, 3, 23, 3, 20), end=datetime(2027, 3, 23, 6, 0))]
    write(S / "bookings/qqq_open_access_2027-03.ics", ics(bk3))
    live3 = [b for b in bk3 if b.get("status") != "CANCELLED"]
    s3_truth = {}
    for inst in ("ORBI", "XEVO", "QQQ"):
        rows3 = plan(acc3, inst, M, "2027-03-22 20:00", "batched", bookings=live3 if inst == "QQQ" else ())
        write(T / f"s3_plan_{inst}.csv", plan_csv(rows3))
        s3_truth[inst] = metrics(rows3)
    rows3nb = plan(acc3, "QQQ", M, "2027-03-22 20:00", "batched")
    write(T / "s3_plan_QQQ_nobookings.csv", plan_csv(rows3nb))
    truth["s3"] = s3_truth

    # ---------------- s4: fair share, priority, deadlines, what-if
    write(S / "facility/groups.toml", groups_toml())
    G = groups_cfg()
    s4 = [
        ("SUB-2027-0361", "2027-03-23 09:00", "CARDIO", "P_DIA60", series("LV-OLD-", 16, "aged LV {i}"), "normal", "", ""),
        ("SUB-2027-0362", "2027-03-23 11:00", "STRUCT", "P_DIA60", series("XL2-", 12, "crosslink b2 {i}"), "normal", "2027-04-02", "revision deadline"),
        ("SUB-2027-0363", "2027-03-24 08:30", "SYNAPSE", "P_DIA60", series("SYN-AMY-", 10, "amygdala {i}"), "normal", "", ""),
        ("SUB-2027-0364", "2027-03-24 13:00", "ZFDEV", "P_DIA30", series("ZF-24H-", 10, "24 hpf {i}"), "normal", "", ""),
        ("SUB-2027-0365", "2027-03-25 10:00", "CARDIO", "P_DIA30", series("LV-SN-", 8, "single nuclei {i}"), "urgent", "2027-03-31", "grant report"),
        ("SUB-2027-0366", "2027-03-25 12:00", "SYNAPSE", "P_DDA90", series("SYN-PSD-", 6, "PSD {i}"), "normal", "2027-03-30", ""),
        ("SUB-2027-0367", "2027-03-24 09:00", "MICROB", "M_SCFA", series("SC2-", 22, "caecal b2 {i}"), "normal", "", ""),
        ("SUB-2027-0368", "2027-03-24 15:00", "CLINPIL", "M_SCFA", series("CP-SC-", 12, "pilot plasma {i}"), "normal", "2027-03-30", ""),
        ("SUB-2027-0369", "2027-03-25 09:30", "PLANTMET", "M_AA_POS", series("SEED-", 20, "seed extract {i}"), "normal", "", ""),
        ("SUB-2027-0370", "2027-03-25 11:30", "ZFDEV", "M_AA_POS", series("ZF-AA-", 8, "zebrafish AA {i}"), "normal", "", ""),
        ("SUB-2027-0371", "2027-03-26 08:00", "LIPSIG", "L_LIPID_POS", series("PLP3-", 20, "plasma pos b3 {i}"), "normal", "", ""),
        ("SUB-2027-0372", "2027-03-26 09:00", "CLINPIL", "L_LIPID_POS", series("CP-L-", 10, "pilot lipids {i}"), "normal", "", ""),
        ("SUB-2027-0373", "2027-03-26 10:00", "PLANTMET", "L_STEROID", series("BR-", 6, "brassinosteroid {i}"), "urgent", "", "reviewer request"),
    ]
    p4 = S / "intake/form_export_2027-03-29.csv"
    write(p4, csv_text(form_rows(s4), "\r\n"), bom=True, newline="\r\n")
    acc4, _ = parse_intake(p4, M)
    s4_truth = {}
    for inst in ("ORBI", "XEVO", "QQQ"):
        rows4 = plan(acc4, inst, M, "2027-03-29 08:00", groups=G)
        write(T / f"s4_plan_{inst}.csv", plan_csv(rows4))
        fin = finishes(rows4)
        s4_truth[inst] = dict(metrics(rows4), finish={k: fmt(v) for k, v in sorted(fin.items())})
    wi = [("SUB-2027-0380", "2027-03-29 07:40", "CLINPIL", "P_DIA60", series("CP-CSF-", 12, "CSF proteome {i}"), "urgent", "2027-03-30", "ethics deadline")]
    pw = S / "intake/urgent_clinpil_2027-03-29.csv"
    write(pw, csv_text(form_rows(wi), "\r\n"), bom=True, newline="\r\n")
    accw, _ = parse_intake(pw, M, file_idx=1)
    before = finishes(plan(acc4, "ORBI", M, "2027-03-29 08:00", groups=G))
    after_rows = plan(acc4 + accw, "ORBI", M, "2027-03-29 08:00", groups=G)
    after = finishes(after_rows)
    dls = {s["sub"]: s["deadline"] for s in acc4 + accw if s["deadline"]}
    wrows = [["submission", "finish_before", "finish_after", "late_after"]]
    for k in sorted(after):
        late = k in dls and after[k] > datetime.strptime(dls[k], "%Y-%m-%d") + timedelta(days=1)
        wrows.append([k, fmt(before[k]) if k in before else "", fmt(after[k]), "yes" if late else "no"])
    write(T / "s4_whatif_ORBI.csv", csv_text(wrows))
    s4_truth["whatif_late"] = [r[0] for r in wrows[1:] if r[3] == "yes"]
    truth["s4"] = s4_truth

    # ---------------- s5: queue state from run logs + e-mail notifications to the outbox
    s5 = [
        ("SUB-2027-0401", "2027-04-01 09:00", "CARDIO", "P_DIA60", series("LV-HF-", 8, "heart failure {i}"), "normal", "", ""),
        ("SUB-2027-0402", "2027-04-01 10:00", "SYNAPSE", "P_DIA60", series("SYN-OB-", 4, "olfactory bulb {i}"), "normal", "", ""),
        ("SUB-2027-0403", "2027-04-02 11:00", "ZFDEV", "P_DIA30", series("ZF-FIN-", 6, "fin regenerate {i}"), "normal", "", ""),
    ]
    p5 = S / "intake/form_export_2027-04-05.csv"
    write(p5, csv_text(form_rows(s5), "\r\n"), bom=True, newline="\r\n")
    acc5, _ = parse_intake(p5, M)
    q = Queue(M)
    q.add(acc5)
    rows5a = q.plan("ORBI", "2027-04-06 08:00")
    inj5a = q.last_inj
    # day 1: LV-HF-03 fails (autosampler needle), SYN-OB-02 aborted, the sequence stops after injection 18
    n_of = {r["sid"]: r["n"] for r in inj5a if r["type"] == "Sample"}
    log5a = make_log(inj5a, {n_of["LV-HF-03"]: "Failed", n_of["SYN-OB-02"]: "Aborted"}, stop_after=18)
    write(S / "logs/ORBI_2027-04-06.csv", log_csv(log5a))
    q.update(log5a, "ORBI")
    st_a = q.status_rows()
    rows5b = q.plan("ORBI", "2027-04-07 08:00")
    inj5b = q.last_inj
    n_of_b = {r["sid"]: r["n"] for r in inj5b if r["type"] == "Sample"}
    log5b = make_log(inj5b, {n_of_b["LV-HF-03"]: "Failed"})
    write(S / "logs/ORBI_2027-04-07.csv", log_csv(log5b))
    q.update(log5b, "ORBI")
    write(T / "s5_plan_day2_ORBI.csv", plan_csv(rows5b))
    stat_head = ["submission", "group", "samples", "done", "pending", "on_hold"]
    write(T / "s5_status_day1.csv", csv_text([stat_head] + st_a))
    write(T / "s5_status_day2.csv", csv_text([stat_head] + q.status_rows()))
    truth["s5"] = dict(mails=sorted(q.mails.items()), free_at=fmt(q.free_at["ORBI"]),
                       day1_last=log5a[-1]["Data File"], day2_start=fmt(rows5b[0]["start"]))
    write(S / "facility/notify.toml",
          "# Notifications to the groups. msqueue writes one .eml per event into outbox/; the institute's mail\n"
          "# relay (cron on the file server, run by IT) sends whatever it finds there and moves it to sent/.\n"
          "from = \"ms-platform@lsi.example\"\noutbox = \"outbox\"\nsignature = \"MS platform, building 4, room 0.12\"\n")

    # ---------------- s6: QC bracketing finding
    # a) standalone week of ORBI injections for the audit report
    hist, hrows = [], []
    t = dt("2027-04-12 08:00")
    seq = []
    plan_week = [("P_DIA60", 23), ("P_DIA60", 17), ("P_DIA30", 14), ("P_DIA60", 19), ("P_DDA90", 8)]
    n = 0
    qcres = {}
    for day, (meth, ns) in enumerate(plan_week):
        t = dt("2027-04-12 08:00") + timedelta(days=day)
        rows_d = []
        lay = Layout(M, t)
        pre = ["LV-AGE-", "XL-SEC-", "ZF-EMB-", "SYN-THA-", "SYN-PSD2-"][day]
        fake = [dict(sub=f"SUB-2027-03{80 + day}", sid=f"{pre}{i:02d}", tube="", method=meth, submitted="",
                     file=0, line=i, deadline="", priority="normal", group="CARDIO") for i in range(1, ns + 1)]
        lay.block(meth, fake)
        inj = assign_files(lay.rows, "ORBI", INSTRUMENTS["ORBI"], t)
        for r in inj:
            seq.append(r)
    # scripted events: QC failures, an aborted QC, a stop before the closing QC (continued next morning, same method)
    status = {}
    qc_list = [r for r in seq if r["type"] == "QC"]
    fail_qc = {qc_list[2]["file"], qc_list[9]["file"]}
    aborted_qc = {qc_list[11]["file"]}
    # day 2 stops after its 17th sample (no closing QC); day 4 continues the same method from day 2? no: day 3 is
    # P_DIA30, so the day-2 tail has no QC after it on the same method -> invalid
    day2_close = [r for r in seq if r["file"].startswith("270413") and r["type"] == "QC"][-1]["file"]
    day2_wash = [r for r in seq if r["file"].startswith("270413") and r["type"] == "Blank"][-1]["file"]
    # day 5 (P_DDA90) ends without its closing QC: those samples stay open
    day5_close = [r for r in seq if r["file"].startswith("270416") and r["type"] == "QC"][-1]["file"]
    day5_wash = [r for r in seq if r["file"].startswith("270416") and r["type"] == "Blank"][-1]["file"]
    wk = []
    for r in seq:
        if r["file"] in (day2_close, day2_wash, day5_close, day5_wash):
            continue
        st = "Aborted" if r["file"] in aborted_qc else "Completed"
        wk.append({"Data File": r["file"], "Sample Type": r["type"], "Started": fmt(r["start"]),
                   "Finished": fmt(r["start"] + timedelta(minutes=r["dur"] if st == "Completed" else 9)), "Status": st})
        if r["type"] == "QC" and st == "Completed":
            qcres[r["file"]] = "FAIL" if r["file"] in fail_qc else "PASS"
    write(S / "qa/ORBI_week14_log.csv", log_csv(wk))
    qrows = [["Data File", "Acquired", "Precursors", "RT shift (min)", "Median mass error (ppm)", "Verdict"]]
    for r in wk:
        if r["Data File"] in qcres:
            ok = qcres[r["Data File"]] == "PASS"
            qrows.append([r["Data File"], r["Started"], rnd.randint(41500, 46800) if ok else rnd.randint(18000, 26000),
                          num(rnd.uniform(-0.25, 0.25), 2) if ok else num(rnd.uniform(1.4, 2.2), 2),
                          num(rnd.uniform(-1.5, 1.5), 1), "PASS" if ok else "FAIL"])
    write(S / "qa/ORBI_week14_qc_results.csv", csv_text(qrows))
    hist = []
    for r in wk:
        meth = next(x["method"] for x in seq if x["file"] == r["Data File"])
        hist.append(dict(file=r["Data File"], type=r["Sample Type"], method=meth, status=r["Status"]))
    br = bracket_status(hist, qcres)
    arows = [["data_file", "sample_id", "status"]]
    for h in hist:
        if h["file"] in br:
            arows.append([h["file"], h["file"].split("_", 3)[3], br[h["file"]]])
    write(T / "s6_qc_audit_week14.csv", csv_text(arows))
    truth["s6"] = dict(audit_counts={k: sum(1 for r in arows[1:] if r[2] == k) for k in ("ok", "invalid", "open")},
                       failed_qcs=sorted(fail_qc), aborted_qcs=sorted(aborted_qc))
    write(S / "qa/QA_review_2027-04.txt",
          "Internal quality review - MS platform - April 2027 (institute QA office)\n\n"
          "Finding 3 (major). Sample results were released although the QC injections around them were not\n"
          "acceptable. The platform's own SOP (MS-SOP-014 v2) says a sample is valid only when it is bracketed by\n"
          "two passing QC injections of the same method, with no more than 10 sample injections between them.\n"
          "QC injections that were aborted or failed the QC tool's acceptance criteria do not count as QCs.\n"
          "In week 14 we found sequences that stopped overnight without their closing QC and runs that\n"
          "continued after a failed QC.\n\n"
          "Required action: the planning tool must take QC verdicts into account. Samples without a valid\n"
          "bracket must be put back into the queue for re-injection (this is not a failed injection of the\n"
          "sample), and the platform must be able to produce an audit of any period: every sample injection\n"
          "with its bracket status.\n")
    # b) state cycle: s6 intake, plan, log with a failing QC, update with verdicts
    s6 = [("SUB-2027-0411", "2027-04-14 09:00", "STRUCT", "P_DIA60", series("XL3-", 24, "crosslink b3 {i}"), "normal", "", ""),
          ("SUB-2027-0412", "2027-04-14 10:00", "ZFDEV", "P_DIA30", series("ZF-HRT-", 7, "zebrafish heart {i}"), "normal", "", "")]
    p6 = S / "intake/form_export_2027-04-19.csv"
    write(p6, csv_text(form_rows(s6), "\r\n"), bom=True, newline="\r\n")
    acc6, _ = parse_intake(p6, M)
    q6 = Queue(M)
    q6.add(acc6)
    rows6 = q6.plan("ORBI", "2027-04-20 08:00")
    inj6 = q6.last_inj
    log6 = make_log(inj6)
    write(S / "logs/ORBI_2027-04-20.csv", log_csv(log6))
    qc6 = [r for r in inj6 if r["type"] == "QC"]
    res6 = {r["file"]: "PASS" for r in qc6}
    res6[qc6[2]["file"]] = "FAIL"    # the QC after XL3-20 fails
    q6rows = [["Data File", "Acquired", "Precursors", "RT shift (min)", "Median mass error (ppm)", "Verdict"]]
    for r in qc6:
        ok = res6[r["file"]] == "PASS"
        q6rows.append([r["file"], fmt(r["start"]), rnd.randint(41500, 46800) if ok else 21877,
                       num(rnd.uniform(-0.25, 0.25), 2) if ok else "1.83", num(rnd.uniform(-1.5, 1.5), 1),
                       "PASS" if ok else "FAIL"])
    write(S / "qa/ORBI_2027-04-20_qc_results.csv", csv_text(q6rows))
    q6.update(log6, "ORBI", qc_results=res6)
    write(T / "s6_status_after_qc.csv", csv_text([stat_head] + q6.status_rows()))
    req = sorted(h["sample"]["sid"] for h in q6.history if h.get("requeued"))
    write(T / "s6_plan_requeue_ORBI.csv", plan_csv(q6.plan("ORBI", "2027-04-21 08:00", commit=False)))
    truth["s6"].update(requeued=req, mails=sorted(q6.mails.items()))

    # ---------------- s7: open access ends; bookings migrate into the queue
    bk7 = [dict(uid="88501", created="20270402T101500", group="LIPSIG", method="L_LIPID_NEG", n=16,
                start=datetime(2027, 4, 27, 9, 0), end=datetime(2027, 4, 27, 15, 0)),
           dict(uid="88517", created="20270409T083000", group="PLANTMET", method="L_STEROID", n=10,
                start=datetime(2027, 5, 4, 9, 0), end=datetime(2027, 5, 4, 12, 0)),
           dict(uid="88522", created="20270412T160000", group="CLINPIL", method="L_LIPID_POS", n=12,
                start=datetime(2027, 5, 6, 13, 0), end=datetime(2027, 5, 6, 18, 0)),
           dict(uid="88530", created="20270414T090000", group="ZFDEV", method="L_LIPID_POS", n=8,
                start=datetime(2027, 5, 11, 9, 0), end=datetime(2027, 5, 11, 12, 0), status="CANCELLED"),
           dict(uid="88534", created="20270420T113000", group="LIPSIG", method="L_LIPID_POS", n=20,
                start=datetime(2027, 5, 12, 8, 0), end=datetime(2027, 5, 12, 16, 0))]
    write(S / "bookings/qqq_open_access_2027-04_to_06.ics", ics(bk7))
    s7 = [("SUB-2027-0451", "2027-04-26 09:00", "LIPSIG", "L_LIPID_POS", series("PLP4-", 14, "plasma pos b4 {i}"), "normal", "", ""),
          ("SUB-2027-0452", "2027-04-27 14:00", "CLINPIL", "L_STEROID", series("SER2-", 9, "serum steroid b2 {i}"), "normal", "", "")]
    p7 = S / "intake/form_export_2027-04-30.csv"
    write(p7, csv_text(form_rows(s7), "\r\n"), bom=True, newline="\r\n")
    acc7, _ = parse_intake(p7, M)
    migrated, past = [], []
    asof = datetime(2027, 5, 1)
    for b in bk7:
        if b.get("status") == "CANCELLED":
            continue
        if b["start"] < asof:
            past.append(b)
            continue
        cr = datetime.strptime(b["created"], "%Y%m%dT%H%M%S")
        for i in range(1, b["n"] + 1):
            migrated.append(dict(sub=f"BK-{b['uid']}", submitted=fmt(cr), group=b["group"],
                                 contact=GROUPS[b["group"]][1], method=b["method"],
                                 sid=f"{b['group']}-BK{b['start']:%y%m%d}-{i:02d}", tube="", priority="normal",
                                 deadline="", file=9, line=i))
    rows7 = plan(acc7 + migrated, "QQQ", M, "2027-05-03 08:00", groups=G)
    write(T / "s7_plan_QQQ.csv", plan_csv(rows7))
    truth["s7"] = dict(migrated_submissions=sorted({m["sub"] for m in migrated}), migrated_samples=len(migrated),
                       history=[f"BK-{b['uid']}" for b in past], metrics=metrics(rows7))

    # ---------------- s8: the ZenoTOF arrives; instrument profiles and strategies
    write(S / "facility/instruments.d/zeno.toml", zeno_toml())
    MZ = method_table(ZENO_METHODS)
    txt, _ = export(plan([dict(sub="SUB-2027-0490", submitted="2027-05-05 09:00", group="STRUCT", contact="", method="Z_SWATH_PEP",
                               sid=f"FAT-{i:02d}", tube=f"factory acceptance {i}", priority="normal", deadline="", file=0, line=i)
                          for i in range(1, 4)], "ZENO", MZ, "2027-05-06 10:00", "fifo"), "ZENO", ZENO, MZ, datetime(2027, 5, 6))
    write(S / "instrument_examples/sciex_os_batch_2027-05-06.csv", txt, newline="\r\n")
    s8 = [("SUB-2027-0501", "2027-05-07 09:00", "SYNAPSE", "Z_SWATH_PEP", series("SYN-SW-", 22, "synaptosome {i}"), "normal", "", ""),
          ("SUB-2027-0502", "2027-05-07 11:00", "LIPSIG", "Z_EAD_LIPID", series("EAD-", 9, "EAD lipid {i}"), "normal", "", "sn-position"),
          ("SUB-2027-0503", "2027-05-08 09:30", "CARDIO", "Z_SWATH_PEP", series("LV-MIC-", 12, "microflow LV {i}"), "urgent", "", ""),
          ("SUB-2027-0504", "2027-05-08 10:00", "CARDIO", "P_DIA60", series("LV-ORB-", 6, "LV orbitrap {i}"), "normal", "", "")]
    p8 = S / "intake/form_export_2027-05-10.csv"
    write(p8, csv_text(form_rows(s8), "\r\n"), bom=True, newline="\r\n")
    acc8, _ = parse_intake(p8, MZ)
    G8 = groups_cfg()
    for g in G8.values():
        g["usage"]["ZENO"] = 0
    rows8 = plan(acc8, "ZENO", MZ, "2027-05-11 08:00", groups=G8)
    write(T / "s8_plan_ZENO.csv", plan_csv(rows8))
    txt8, _ = export(rows8, "ZENO", ZENO, MZ, datetime(2027, 5, 11))
    write(T / "s8_export_ZENO.csv", txt8, newline="\r\n")
    write(T / "s8_plan_ZENO_fifo.csv", plan_csv(plan(acc8, "ZENO", MZ, "2027-05-11 08:00", "fifo")))

    # ---------------- s9: e-mail goes, the LIMS status file replaces it
    s9 = [("SUB-2027-0521", "2027-05-17 09:00", "MICROB", "M_SCFA", series("SC3-", 12, "caecal b3 {i}"), "normal", "", ""),
          ("SUB-2027-0522", "2027-05-17 10:00", "PLANTMET", "M_AA_POS", series("ROOT2-", 6, "root b2 {i}"), "normal", "", "")]
    p9 = S / "intake/form_export_2027-05-24.csv"
    write(p9, csv_text(form_rows(s9), "\r\n"), bom=True, newline="\r\n")
    acc9, _ = parse_intake(p9, M)
    q9 = Queue(M)
    q9.add(acc9)
    rows9 = q9.plan("XEVO", "2027-05-25 08:00", groups=G)
    inj9 = q9.last_inj
    n9 = {r["sid"]: r["n"] for r in inj9 if r["type"] == "Sample"}
    log9 = make_log(inj9, {n9["SC3-07"]: "Failed"})
    write(S / "logs/XEVO_2027-05-25.csv", log_csv(log9))
    qc9 = {r["Data File"]: "PASS" for r in log9 if r["Sample Type"] == "QC"}
    q9.mail_era = False
    q9.update(log9, "XEVO", qc_results=qc9)
    write(T / "s9_status_XEVO.csv", csv_text([stat_head] + q9.status_rows()))
    write(S / "qa/XEVO_2027-05-25_qc_results.csv",
          csv_text([["Data File", "Acquired", "Analytes in range", "RT shift (min)", "Median CV (%)", "Verdict"]] +
                   [[r["Data File"], r["Started"], f"{rnd.randint(52, 56)}/56", num(rnd.uniform(-0.05, 0.05), 2),
                     num(rnd.uniform(3.0, 8.5), 1), "PASS"] for r in log9 if r["Sample Type"] == "QC"]))
    write(S / "facility/LIMS_status_import.txt",
          "From the institute's research IT (May 2027):\n"
          "The sample-tracking system (LIMS) now tells submitters about their samples itself. Each night at 23:00 it\n"
          "imports one CSV from the platform share: status/msqueue_status.csv, UTF-8, comma separated, header row\n"
          "submission,group,samples,done,pending,on_hold,updated\n"
          "one row per submission still open or finished in the last 14 days; 'updated' = time of the last change\n"
          "(YYYY-MM-DD HH:MM). The import replaces its copy, so the file must always be complete, never half-written.\n"
          "Please stop sending e-mails from the platform: users get two messages for every event.\n")

    # ---------------- s10: the backlog after the XEVO service visit
    rb = random.Random(10010)
    xmeth = ["M_AA_POS", "M_AA_NEG", "M_BA_NEG", "M_BA_POS", "M_SCFA", "M_TRP"]
    grps = ["MICROB", "PLANTMET", "CLINPIL", "ZFDEV", "LIPSIG", "CARDIO"]
    s10, total, k = [], 0, 0
    while total < 2000:
        k += 1
        n10 = min(rb.choice([12, 16, 20, 24, 32, 40, 48, 60, 80]), 2000 - total)
        m10 = rb.choice(xmeth)
        g10 = rb.choice(grps)
        day = 1 + (k * 7) % 27
        dl = f"2027-06-{rb.randint(14, 28):02d}" if rb.random() < 0.3 else ""
        pr = "urgent" if rb.random() < 0.05 else "normal"
        s10.append((f"SUB-2027-{600 + k:04d}", f"2027-05-{day:02d} {rb.randint(8, 17):02d}:{rb.choice([0, 15, 30, 45]):02d}",
                    g10, m10, series(f"B{k:03d}-", n10, "backlog " + str(k) + " #{i}"), pr, dl, ""))
        total += n10
    write(S / "bulk/xevo_backlog_2027-06.csv", csv_text(form_rows(s10), "\r\n"), bom=True, newline="\r\n")
    acc10, _ = parse_intake(S / "bulk/xevo_backlog_2027-06.csv", M)
    rows10 = plan(acc10, "XEVO", M, "2027-06-07 08:00", groups=G)
    truth["s10"] = dict(greedy=metrics(rows10), samples=len(acc10), submissions=len(s10))
    # small case where the greedy plan is not optimal (a deadline batch behind a cheap changeover)
    sm = [("SUB-2027-0701", "2027-06-01 09:00", "PLANTMET", "M_AA_NEG", series("SM-A-", 40, "leaf {i}"), "normal", "", ""),
          ("SUB-2027-0702", "2027-06-01 10:00", "CLINPIL", "M_SCFA", series("SM-B-", 24, "pilot {i}"), "normal", "2027-06-07", "interim analysis"),
          ("SUB-2027-0703", "2027-06-01 11:00", "MICROB", "M_BA_NEG", series("SM-C-", 20, "bile {i}"), "normal", "", ""),
          ("SUB-2027-0704", "2027-06-01 12:00", "ZFDEV", "M_TRP", series("SM-D-", 16, "larvae {i}"), "normal", "2027-06-07", "")]
    ps = S / "intake/small_reorder_2027-06-07.csv"
    write(ps, csv_text(form_rows(sm), "\r\n"), bom=True, newline="\r\n")
    accs, _ = parse_intake(ps, M)
    gr = plan(accs, "XEVO", M, "2027-06-07 08:00", groups=G)
    bm = sorted({s["method"] for s in accs})
    best = None
    for perm in itertools.permutations(bm):
        r = plan(accs, "XEVO", M, "2027-06-07 08:00", groups=G, order_override=list(perm))
        mt = metrics(r)
        j = mt["changeover_min"] + mt["late_min"]
        if best is None or j < best[0]:
            best = (j, perm, mt)
    js = sorted(metrics(plan(accs, "XEVO", M, "2027-06-07 08:00", groups=G, order_override=list(p)))["changeover_min"]
                + metrics(plan(accs, "XEVO", M, "2027-06-07 08:00", groups=G, order_override=list(p)))["late_min"]
                for p in itertools.permutations(bm))
    gm = metrics(gr)
    truth["s10"]["small"] = dict(greedy_objective=gm["changeover_min"] + gm["late_min"], greedy=gm,
                                 optimum=best[0], optimum_order=list(best[1]), optimum_metrics=best[2],
                                 unique=js[0] < js[1])
    write(T / "s10_small_optimum.csv", csv_text([["metric", "value"], ["objective", best[0]],
                                                 ["changeover_min", best[2]["changeover_min"]],
                                                 ["late_min", best[2]["late_min"]]]))

    write(T / "checks.json", json.dumps(truth, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
