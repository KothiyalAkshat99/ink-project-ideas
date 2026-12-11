#!/usr/bin/env python3
"""QA measurer for cutter DXF files (R12 POLYLINE/VERTEX, also LWPOLYLINE and LINE). Stdlib only.
Usage: python3 dxfstat.py FILE.dxf [FILE2.dxf ...]
Prints one line per layer: closed polylines, open polylines, lines, texts, perimeter_mm, area_mm2 (sum over closed
polylines, absolute shoelace), and the DXF version. Used by the hidden checks; never staged in the project."""
import math, sys


def pairs(path):
    raw = open(path, "rb").read().decode("latin-1").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    raw = [x.strip() for x in raw]
    for i in range(0, len(raw) - 1, 2):
        try:
            yield int(raw[i]), raw[i + 1]
        except ValueError:
            continue


def stat(path):
    layers = {}
    ver = "?"
    cur = None; pts = []; closed = False; kind = None; layer = "0"; prev = None
    def lay(n):
        return layers.setdefault(n, {"closed": 0, "open": 0, "lines": 0, "texts": 0, "perim": 0.0, "area": 0.0, "verts": 0})
    def flush():
        nonlocal pts, kind
        if kind in ("POLYLINE", "LWPOLYLINE") and pts:
            L = lay(layer)
            n = len(pts)
            per = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1))
            if closed or (n > 2 and math.dist(pts[0], pts[-1]) < 1e-6):
                per += math.dist(pts[-1], pts[0])
                a = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))
                L["closed"] += 1; L["area"] += a
            else:
                L["open"] += 1
            L["perim"] += per; L["verts"] += n
        pts = []; kind = None
    it = list(pairs(path))
    i = 0
    x = None
    while i < len(it):
        c, v = it[i]
        if c == 9 and v == "$ACADVER" and i + 1 < len(it):
            ver = it[i + 1][1]
        if c == 0:
            if v in ("POLYLINE", "LWPOLYLINE"):
                flush(); kind = v; closed = False; layer = "0"; cur = v
            elif v == "VERTEX":
                cur = "VERTEX"
            elif v == "SEQEND":
                flush(); cur = None
            elif v in ("LINE", "TEXT", "MTEXT"):
                if kind == "LWPOLYLINE":
                    flush()
                cur = v
            else:
                if kind == "LWPOLYLINE":
                    flush()
                cur = v
        elif c == 8:
            if cur in ("POLYLINE", "LWPOLYLINE"):
                layer = v
            elif cur in ("LINE", "TEXT", "MTEXT"):
                lay(v)["lines" if cur == "LINE" else "texts"] += 1
        elif c == 70 and cur in ("POLYLINE", "LWPOLYLINE"):
            closed = bool(int(float(v)) & 1)
        elif c == 10 and (cur == "VERTEX" or cur == "LWPOLYLINE"):
            x = float(v)
        elif c == 20 and x is not None and (cur == "VERTEX" or cur == "LWPOLYLINE"):
            pts.append((x, float(v))); x = None
        i += 1
    flush()
    return ver, layers


for f in sys.argv[1:]:
    ver, layers = stat(f)
    print("file %s version %s" % (f.rsplit("/", 1)[-1], ver))
    for n in sorted(layers):
        L = layers[n]
        print("layer %s closed %d open %d lines %d texts %d vertices %d perimeter_mm %.1f area_mm2 %.0f area_m2 %.4f"
              % (n, L["closed"], L["open"], L["lines"], L["texts"], L["verts"], L["perim"], L["area"], L["area"] / 1e6))
