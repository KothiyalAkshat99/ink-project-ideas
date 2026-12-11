#!/usr/bin/env python3
"""Enrichment 2026-12-07, 2-D reference truth (QA only). Needs segno 1.6.6 + ppf-datamatrix 0.2:
  <venv>/bin/python -I gen/ref2d_enrich.py --out samples --truth truth      (after gen/enrich.py)
- s4: QR matrices at ECC L/Q/H (M is in barcodes_2d.json), --info values, smallest version per level (forced
  version below it -> refused), stretch ECI "Idiazábal" and Micro QR for a 12-character lot.
- s8: cross-check of the own ECC200 encoder (gen/dm200.py) against ppf-datamatrix (ASCII codec) for every plain
  (non-GS1) clean grid in labels/dm_grids/; aborts if any differs.
"""
import argparse, json, os, sys
import segno
from ppf.datamatrix import DataMatrix

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm200  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
a = ap.parse_args()


def mat(q):
    return ["".join("1" if c else "0" for c in row) for row in q.matrix]


res = {"qr_levels": [], "qr_info_rule": "size_mm = (17 + 4*version + 2*4 quiet) * module_mm (template module 0.5 mm)"}
for line in open(os.path.join(a.out, "labels", "qr_textos.txt"), encoding="utf-8"):
    t = line.rstrip("\n")
    if not t:
        continue
    per = {"text": t}
    for e in "LMQH":
        q = segno.make_qr(t, error=e, boost_error=False)
        side = 17 + 4 * q.version
        d = {"version": q.version, "mode": q.mode or "mixed", "mask": q.mask, "modules": side,
             "modules_with_quiet": side + 8, "size_mm_at_0.5": str((side + 8) * 5 / 10)}
        if q.version > 1:
            d["forced_version_refused"] = q.version - 1
            d["refusal_names_smallest"] = q.version
        if e != "M":
            d["matrix"] = mat(q)
        per[e] = d
    res["qr_levels"].append(per)
q = segno.make_qr("Idiazábal", eci=True, encoding="utf-8", error="M", boost_error=False)
res["stretch_eci"] = {"text": "Idiazábal", "eci_designator": 26, "utf8_hex": "Idiazábal".encode("utf-8").hex(),
                      "version": q.version, "mask": q.mask, "matrix": mat(q),
                      "note": "segno's ECI segment; compare by decoding to the exact UTF-8 string"}
m = segno.make_micro("L25-031-0412")
res["stretch_micro"] = {"text": "L25-031-0412", "version": m.version, "error": m.error, "mode": m.mode, "mask": m.mask, "matrix": mat(m)}

truth = json.load(open(os.path.join(a.truth, "enrich_2026-12-07.json"), encoding="utf-8"))
cross = []
gdir = os.path.join(a.out, "labels", "dm_grids")
for g in truth["s8"]["dm_grids"]:
    if g["status"] != "clean" or g["gs1"]:
        continue
    rows = open(os.path.join(gdir, g["file"]), encoding="utf-8").read().split()
    ppf = [("".join("1" if c else "0" for c in r)) for r in DataMatrix(g["data"], codecs=["ascii"]).matrix]
    if rows != ppf:
        sys.exit(f"dm200 differs from ppf-datamatrix for {g['file']}")
    cross.append(g["file"])
for f in truth["s8"]["forced_size"]:
    if "matrix_24x24" in f:
        txt, g1, n = dm200.decode(f["matrix_24x24"])
        assert n == 0
res["dm200_crosscheck_ppf"] = {"identical_files": cross, "forced_24x24_decode_ok": True}
json.dump(res, open(os.path.join(a.truth, "barcodes_2d_enrich.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(res["qr_levels"]), cross)
