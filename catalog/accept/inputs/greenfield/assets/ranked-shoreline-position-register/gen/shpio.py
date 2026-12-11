"""Minimal ESRI shapefile (PolyLine) writer and reader, stdlib only (format: ESRI Shapefile Technical Description,
July 1998). Writes .shp, .shx, .dbf (dBase III, C and N fields), .prj and .cpg."""
import datetime
import struct

PRJ_NZTM = ('PROJCS["NZGD_2000_New_Zealand_Transverse_Mercator",GEOGCS["GCS_NZGD_2000",DATUM["D_NZGD_2000",'
            'SPHEROID["GRS_1980",6378137.0,298.257222101]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],'
            'PROJECTION["Transverse_Mercator"],PARAMETER["False_Easting",1600000.0],PARAMETER["False_Northing",10000000.0],'
            'PARAMETER["Central_Meridian",173.0],PARAMETER["Scale_Factor",0.9996],PARAMETER["Latitude_Of_Origin",0.0],'
            'UNIT["Meter",1.0]]')
PRJ_NZMG = ('PROJCS["NZGD_1949_New_Zealand_Map_Grid",GEOGCS["GCS_New_Zealand_1949",DATUM["D_New_Zealand_1949",'
            'SPHEROID["International_1924",6378388.0,297.0]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],'
            'PROJECTION["New_Zealand_Map_Grid"],PARAMETER["False_Easting",2510000.0],PARAMETER["False_Northing",6023150.0],'
            'PARAMETER["Longitude_Of_Origin",173.0],PARAMETER["Latitude_Of_Origin",-41.0],UNIT["Meter",1.0]]')


def _bbox(parts):
    xs = [p[0] for part in parts for p in part]
    ys = [p[1] for part in parts for p in part]
    return min(xs), min(ys), max(xs), max(ys)


def write(base, records, fields, prj, last_update=datetime.date(2024, 3, 4)):
    """records: list of (parts, attrs); parts = list of point lists; fields = [(name, 'C'|'N', size, decimals)]"""
    recs = []
    for parts, _ in records:
        npts = sum(len(p) for p in parts)
        content = struct.pack("<i", 3) + struct.pack("<4d", *_bbox(parts)) + struct.pack("<2i", len(parts), npts)
        idx = 0
        for p in parts:
            content += struct.pack("<i", idx)
            idx += len(p)
        for p in parts:
            for x, y in p:
                content += struct.pack("<2d", x, y)
        recs.append(content)
    allb = _bbox([pt for parts, _ in records for pt in parts])
    def header(length_words):
        return (struct.pack(">i", 9994) + b"\0" * 20 + struct.pack(">i", length_words) + struct.pack("<2i", 1000, 3)
                + struct.pack("<4d", *allb) + struct.pack("<4d", 0, 0, 0, 0))
    shp, shx, off = b"", b"", 50
    for i, c in enumerate(recs, 1):
        shp += struct.pack(">2i", i, len(c) // 2) + c
        shx += struct.pack(">2i", off, len(c) // 2)
        off += 4 + len(c) // 2
    with open(base + ".shp", "wb") as f:
        f.write(header(50 + len(shp) // 2) + shp)
    with open(base + ".shx", "wb") as f:
        f.write(header(50 + len(shx) // 2) + shx)
    reclen = 1 + sum(fl[2] for fl in fields)
    hdr = struct.pack("<B3BIHH20x", 3, last_update.year - 1900, last_update.month, last_update.day, len(records),
                      32 + 32 * len(fields) + 1, reclen)
    for name, typ, size, dec in fields:
        hdr += struct.pack("<11sc4xBB14x", name.encode("ascii"), typ.encode("ascii"), size, dec)
    hdr += b"\r"
    body = b""
    for _, attrs in records:
        body += b" "
        for (name, typ, size, dec), v in zip(fields, attrs):
            if typ == "N":
                s = ("%.*f" % (dec, v) if dec else "%d" % v).rjust(size)
            else:
                s = str(v).ljust(size)
            b = s.encode("utf-8")
            assert len(b) == size, (name, s)
            body += b
    with open(base + ".dbf", "wb") as f:
        f.write(hdr + body + b"\x1a")
    with open(base + ".prj", "w") as f:
        f.write(prj)
    with open(base + ".cpg", "w") as f:
        f.write("UTF-8")


def read(base):
    """-> list of (parts, attrs dict); used by the generator to check its own files."""
    data = open(base + ".shp", "rb").read()
    out, pos = [], 100
    while pos < len(data):
        n, ln = struct.unpack(">2i", data[pos:pos + 8])
        c = data[pos + 8: pos + 8 + 2 * ln]
        typ = struct.unpack("<i", c[:4])[0]
        assert typ == 3
        nparts, npts = struct.unpack("<2i", c[36:44])
        starts = list(struct.unpack("<%di" % nparts, c[44:44 + 4 * nparts]))
        pts = [struct.unpack("<2d", c[44 + 4 * nparts + 16 * k: 60 + 4 * nparts + 16 * k]) for k in range(npts)]
        parts = [pts[a:b] for a, b in zip(starts, starts[1:] + [npts])]
        out.append(parts)
        pos += 8 + 2 * ln
    d = open(base + ".dbf", "rb").read()
    nrec, hlen, rlen = struct.unpack("<IHH", d[4:12])
    fields, p = [], 32
    while d[p] != 0x0D:
        name = d[p:p + 11].split(b"\0")[0].decode()
        fields.append((name, chr(d[p + 11]), d[p + 16]))
        p += 32
    attrs = []
    for i in range(nrec):
        r = d[hlen + i * rlen: hlen + (i + 1) * rlen]
        q, a = 1, {}
        for name, typ, size in fields:
            a[name] = r[q:q + size].decode("utf-8").strip()
            q += size
        attrs.append(a)
    return list(zip(out, attrs))
