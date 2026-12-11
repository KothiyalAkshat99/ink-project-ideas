#!/usr/bin/env python3
"""QA measurer: read cell values from an .xlsx (stdlib zip + XML; cached values only, formulas are counted).

python3 -I xlsxcells.py BOOK.xlsx [SHEET!]CELL ...
Prints: 'sheets <names joined by |>', 'formulas <count over all sheets>', 'rows <sheet> <last used row>' per sheet,
then '<SHEET!CELL> <value>' for each requested cell (empty when blank). Default sheet = the first.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def main(path, *cells):
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        print("no workbook")
        return
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    sheets = []
    for s in wb.find("m:sheets", NS):
        t = target[s.get("{%s}id" % NS["r"])].lstrip("/")
        sheets.append((s.get("name"), t if t.startswith("xl/") else "xl/" + t))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(x.text or "" for x in si.iter("{%s}t" % NS["m"])))
    values, formulas = {}, 0
    print("sheets", "|".join(n for n, _ in sheets))
    for name, part in sheets:
        root = ET.fromstring(z.read(part))
        last = 0
        for c in root.iter("{%s}c" % NS["m"]):
            ref = c.get("r")
            if c.find("m:f", NS) is not None:
                formulas += 1
            t = c.get("t")
            v = c.find("m:v", NS)
            if t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
            elif t == "s" and v is not None:
                val = shared[int(v.text)]
            else:
                val = v.text if v is not None and v.text is not None else ""
            values[(name, ref)] = val
            if val != "":
                last = max(last, int(re.sub(r"[A-Z]", "", ref)))
        print("rows", name, last)
    print("formulas", formulas)
    for q in cells:
        sh, ref = (q.split("!", 1) if "!" in q else (sheets[0][0], q))
        print("%s!%s %s" % (sh, ref, values.get((sh, ref), "")))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
