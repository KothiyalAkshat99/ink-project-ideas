#!/usr/bin/env python3
"""The 2.1 million property connections (s9 bulk run), one GeoJSON feature per line, GDA94 / MGA zone 56, 3 decimals.
Deterministic (a 64-bit LCG on the index); about 265 MB, never committed.
usage: python3 -I gen/bigconn.py samples/gis/bulk/property_connections.geojson"""
import sys
from pathlib import Path
N = 2_100_000
out = Path(sys.argv[1]); out.parent.mkdir(parents=True, exist_ok=True)
x = 0x9E3779B97F4A7C15
with open(out, "w", buffering=1 << 20) as f:
    f.write('{"type": "FeatureCollection", "name": "property_connections", '
            '"crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::28356"}},\n"features": [\n')
    for i in range(1, N + 1):
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        e = 471500 + (x >> 40) % 16000000 / 1000
        n = 6501500 + (x >> 8) % 16000000 / 1000
        f.write('{"type":"Feature","properties":{"asset_id":"PC-%07d"},'
                '"geometry":{"type":"Point","coordinates":[%.3f,%.3f]}}%s\n' % (i, e, n, "," if i < N else ""))
    f.write("]\n}\n")
