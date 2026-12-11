#!/usr/bin/env python3
"""QA measurer for the planners' export folder: CSV rows, GeoJSON features and SVG files.

python3 -I exportcheck.py DIR
Prints: csv_files, csv_rows (largest CSV), geojson_files, geojson_features, geojson_linestrings, geojson_crs,
geojson_props (sorted property keys of the first feature), svg_files, svg_valid, svg_shapes (polylines/paths/lines
in all SVGs), svg_text (text elements).
"""
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET


def main(d):
    files = []
    for root, _, fs in os.walk(d):
        files += [os.path.join(root, f) for f in fs]
    csvs = [f for f in files if f.lower().endswith(".csv")]
    gjs = [f for f in files if f.lower().endswith((".geojson", ".json")) and not f.lower().endswith("record.json")]
    svgs = [f for f in files if f.lower().endswith(".svg")]
    rows = 0
    for f in csvs:
        try:
            rows = max(rows, sum(1 for _ in csv.reader(open(f, newline="", encoding="utf-8-sig"))) - 1)
        except Exception:   # noqa: BLE001
            pass
    print("csv_files", len(csvs))
    print("csv_rows", rows)
    feats = lines = 0
    crs, props = "none", []
    for f in gjs:
        try:
            g = json.load(open(f, encoding="utf-8"))
        except Exception:   # noqa: BLE001
            continue
        if g.get("type") != "FeatureCollection":
            continue
        fs = g.get("features") or []
        feats += len(fs)
        lines += sum(1 for x in fs if (x.get("geometry") or {}).get("type") in ("LineString", "MultiLineString"))
        crs = ((g.get("crs") or {}).get("properties") or {}).get("name", crs)
        if fs and not props:
            props = sorted((fs[0].get("properties") or {}).keys())
    print("geojson_files", len(gjs))
    print("geojson_features", feats)
    print("geojson_linestrings", lines)
    print("geojson_crs", crs)
    print("geojson_props", ",".join(props))
    valid, shapes, texts = True, 0, 0
    for f in svgs:
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            valid = False
            continue
        for el in root.iter():
            tag = el.tag.split("}")[-1]
            if tag in ("polyline", "path", "line"):
                shapes += 1
            if tag == "text":
                texts += 1
    print("svg_files", len(svgs))
    print("svg_valid", "yes" if svgs and valid else "no")
    print("svg_shapes", shapes)
    print("svg_text", texts)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
