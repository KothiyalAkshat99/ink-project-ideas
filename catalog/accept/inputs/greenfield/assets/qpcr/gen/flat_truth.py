#!/usr/bin/env python3
"""Flatten the per-plate truth (whose keys are export file names containing dots) into truth/flat_checks.json with
simple keys the check specs can address (plateN_WELL_cq, assay efficiencies, melt Tm, ...). Deterministic; reads only
truth/*.json written by gen_qpcr.py.   usage: python3 -I gen/flat_truth.py ."""
import json
import os
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
T = lambda n: json.load(open(os.path.join(ROOT, "truth", n)))
out = {}
s1 = T("truth_s1.json")
for i, (f, p) in enumerate(sorted(s1["plates"].items()), 1):
    for w in p["wells"]:
        if w.get("true_cq") is not None:
            out[f"s1_plate{i}_{w['well']}_cq"] = round(w["true_cq"], 4)
s1e = T("truth_s1_enrich.json")
for i, (f, p) in enumerate(sorted(s1e["plates"].items()), 1):
    for k in ("no_amp", "low_plateau", "hook"):
        out[f"s1_plate{i}_{k}"] = " ".join(p[k])
        out[f"s1_plate{i}_{k}_count"] = len(p[k])
s4 = T("truth_s4.json")
for f, p in sorted(s4.items()):
    out[f"s4_{p['assay']}_efficiency_pct"] = round(p["efficiency"] * 100, 1)
    out[f"s4_{p['assay']}_slope"] = p["slope"]
s6 = T("truth_s6_enrich.json")
for f, p in sorted(s6["plates"].items()):
    pl = f.split(" ")[3] if len(f.split(" ")) > 3 else f
    for a, v in p["summary_per_assay"].items():
        out[f"s6_{pl}_{a}_median_tm"] = v["median_tm"]
s8 = T("truth_s8.json")
for f, p in sorted(s8.items()):
    if f == "duplex":
        for dye, ws in p.items():
            for w in ws[:3]:
                out[f"s8_duplex_{dye}_{w['well']}_cq"] = round(w["true_cq"], 4)
        continue
    key = f.rsplit(".", 1)[0]
    for w in p["wells"][:3] + p["wells"][-2:]:
        if w.get("true_cq") is not None:
            out[f"s8_{key}_{w['well']}_cq"] = round(w["true_cq"], 4)
    out[f"s8_{key}_wells"] = len(p["wells"])
b = os.path.join(ROOT, "truth", "truth_s10_bulk.json")
if os.path.exists(b):
    bt = json.load(open(b))
    out["s10_bulk_plates"] = len(bt["plates"])
    first = sorted(bt["plates"])[0]
    for w in bt["plates"][first]["wells"][:3]:
        out[f"s10_P01_{w['well']}_cq"] = round(w["true_cq"], 4)
with open(os.path.join(ROOT, "truth", "flat_checks.json"), "w") as fh:
    json.dump(out, fh, indent=1, sort_keys=True)
    fh.write("\n")
print(len(out), "keys")
