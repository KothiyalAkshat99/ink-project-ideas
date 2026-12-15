#!/usr/bin/env python3
"""Reference 2-D matrices for labelforge truth (QA only, never shipped to a project).
Needs segno (BSD) and ppf-datamatrix (MIT) in the python that runs it:
  <venv>/bin/python -I gen/ref2d.py --out samples --truth truth
QR: ECC M, smallest version, mask chosen by segno's 4-rule penalty, segno's own segmentation.
DataMatrix: ECC200 square, plain (non-GS1) ASCII content only; GS1 FNC1-first symbols are checked by decoding.
"""
import argparse, json, os
import segno
from ppf.datamatrix import DataMatrix

ap = argparse.ArgumentParser(); ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
a = ap.parse_args()
res = {"qr": [], "datamatrix": []}
for line in open(os.path.join(a.out, "labels", "qr_textos.txt"), encoding="utf-8"):
    t = line.rstrip("\n")
    if not t:
        continue
    q = segno.make_qr(t, error="M", boost_error=False)
    res["qr"].append({"text": t, "version": q.version, "mask": q.mask, "mode": q.mode,
                      "matrix": ["".join("1" if c else "0" for c in row) for row in q.matrix]})
for line in open(os.path.join(a.out, "labels", "datamatrix_auditoria.txt"), encoding="utf-8"):
    t = line.rstrip("\n")
    if not t or t.startswith("#"):
        continue
    if t[:2].isdigit() and len(t) > 16:
        res["datamatrix"].append({"text": t, "gs1": True, "matrix": None,
                                  "note": "GS1: FNC1 (codeword 232) first; verify by decoding, not by matrix"})
        continue
    dm = DataMatrix(t)
    res["datamatrix"].append({"text": t, "gs1": False, "matrix": ["".join("1" if c else "0" for c in row) for row in dm.matrix]})
json.dump(res, open(os.path.join(a.truth, "barcodes_2d.json"), "w"), indent=1, ensure_ascii=False)
print(len(res["qr"]), len(res["datamatrix"]))
