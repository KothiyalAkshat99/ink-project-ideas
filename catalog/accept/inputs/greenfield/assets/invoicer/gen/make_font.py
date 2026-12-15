#!/usr/bin/env python3
"""Build the TrueType font Petra keeps in office/assets/ (deterministic, no network).

usage: python3 -I gen/make_font.py --out samples/office/assets

Source: Aileron Regular (Sora Sagano, dotcolon.net), released as CC0 1.0 / "No Rights Reserved". The limited-charset
copy that Pillow (>= 10.1) embeds in PIL.ImageFont.load_default is decoded and checked by sha256, so the input is on
the machine already. Aileron's subset has no umlauts, no ß and no €, so this script adds them (and ı, en dash, §)
from Aileron's own outlines: dieresis = two copies of the i dot, ı = the i stem, € = C + two bars, en dash = a wider
hyphen, § = two small S, ß = a hand-drawn polygon. Result: AileronOffice-Regular.ttf (family "Aileron Office"),
CC0 like its source, plus a licence note. fsType 0 (installable), fixed timestamps.
"""
import argparse
import base64
import hashlib
import inspect
import io
import os
import re

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

SRC_SHA = "69853909b940023570964e29cffe30da95aea8de3627736b5cd15ab30143169f"
FIXED_TIME = 3850000000          # seconds since 1904-01-01 (2026-01), pinned for byte-identical output
LICENCE = """Aileron Office (AileronOffice-Regular.ttf)

Based on Aileron Regular by Sora Sagano (dotcolon.net), released under CC0 1.0 Universal ("No Rights Reserved").
The added glyphs (umlauts, sharp s, euro sign, dotless i, en dash, section sign) were made from Aileron's own
outlines by gen/make_font.py and are released under CC0 1.0 as well. You may copy, modify, embed and redistribute
this font without asking permission. https://creativecommons.org/publicdomain/zero/1.0/
"""


def source_bytes():
    import PIL.ImageFont as F
    src = inspect.getsource(F.load_default)
    data = base64.b64decode(re.search(r'b"""(.*?)"""', src, re.S).group(1))
    if hashlib.sha256(data).hexdigest() != SRC_SHA:
        raise SystemExit("Pillow's embedded Aileron differs from the expected copy (sha256 mismatch)")
    return data


def contours(gs, name):
    rec = RecordingPen()
    gs[name].draw(rec)
    out, cur = [], []
    for op in rec.value:
        cur.append(op)
        if op[0] in ("closePath", "endPath"):
            out.append(cur)
            cur = []
    return out


def bbox(ops):
    pts = [p for _, args in ops for p in args if isinstance(p, tuple)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def replay(ops, pen, t=(1, 0, 0, 1, 0, 0)):
    tp = TransformPen(pen, t)
    for op, args in ops:
        getattr(tp, op)(*args)


def rect(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples/office/assets")
    a = ap.parse_args()
    f = TTFont(io.BytesIO(source_bytes()), recalcTimestamp=False)
    gs = f.getGlyphSet()
    glyf, hmtx = f["glyf"], f["hmtx"]
    cap = f["OS/2"].sCapHeight
    xh = f["OS/2"].sxHeight

    i_parts = contours(gs, "i")
    dot = max(i_parts, key=lambda c: bbox(c)[1])
    stem = [c for c in i_parts if c is not dot]
    dx0, dy0, dx1, dy1 = bbox(dot)
    dot_w = dx1 - dx0
    new = {}

    def add(name, uni, width, draw):
        pen = TTGlyphPen(None)
        draw(pen)
        new[name] = (uni, width, pen.glyph())

    def with_dieresis(base, upper):
        def draw(pen):
            for c in contours(gs, base):
                replay(c, pen)
            w = hmtx[base][0]
            gap = dot_w * 0.9
            lift = (cap + 60 - dy0) if upper else 0
            for cx in (w / 2 - gap / 2 - dot_w, w / 2 + gap / 2):
                replay(dot, pen, (1, 0, 0, 1, cx - dx0, lift))
        return draw

    for base, upper, uni in (("A", 1, 0xC4), ("O", 1, 0xD6), ("U", 1, 0xDC), ("a", 0, 0xE4), ("o", 0, 0xF6),
                             ("u", 0, 0xFC)):
        add(base + "dieresis", uni, hmtx[base][0], with_dieresis(base, upper))

    add("dotlessi", 0x131, hmtx["i"][0], lambda pen: [replay(c, pen) for c in stem])

    hx0, hy0, hx1, hy1 = bbox(contours(gs, "hyphen")[0])
    add("endash", 0x2013, 500, lambda pen: rect(pen, 0, hy0, 500, hy1))

    def euro(pen):
        for c in contours(gs, "C"):
            replay(c, pen, (1, 0, 0, 1, 60, 0))
        t = hy1 - hy0
        mid = cap / 2
        rect(pen, 0, mid + 0.18 * cap - t / 2, 0.62 * hmtx["C"][0], mid + 0.18 * cap + t / 2)
        rect(pen, 0, mid - 0.06 * cap - t / 2, 0.56 * hmtx["C"][0], mid - 0.06 * cap + t / 2)
    add("Euro", 0x20AC, hmtx["zero"][0], euro)

    def section(pen):
        s = 0.62
        for c in contours(gs, "S"):
            replay(c, pen, (s, 0, 0, s, 40, cap * 0.42))
            replay(c, pen, (s, 0, 0, s, 40, -cap * 0.12))
    add("section", 0xA7, int(hmtx["S"][0] * 0.62) + 80, section)

    def germandbls(pen):
        # stem with a squared shoulder and a two-step right side, straight segments only
        sw = (bbox(stem[0])[2] - bbox(stem[0])[0]) if stem else 80
        L, R, top = 70, 520, 720
        pts = [(L, 0), (L, top - 120), (L + 60, top - 20), (L + 180, top), (R - 120, top), (R - 40, top - 60),
               (R - 40, top - 200), (R - 140, top - 290), (R, top - 380), (R, 120), (R - 90, 0), (L + 240, 0),
               (L + 240, sw), (R - 130, sw), (R - 130 + 40, 140), (R - sw, top - 400), (R - 230, top - 290),
               (R - 230, top - 290 + sw), (R - 40 - sw, top - 210), (R - 40 - sw, top - 90), (R - 150, top - sw),
               (L + 190, top - sw), (L + sw + 40, top - 110), (L + sw, top - 140), (L + sw, 0)]
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    add("germandbls", 0xDF, 590, germandbls)

    order = f.getGlyphOrder() + sorted(new)
    f.setGlyphOrder(order)
    for name, (uni, width, g) in new.items():
        glyf[name] = g
        g.recalcBounds(glyf)
        lsb = g.xMin if g.numberOfContours else 0
        hmtx[name] = (int(width), int(lsb))
        for t in f["cmap"].tables:
            if t.isUnicode():
                t.cmap[uni] = name
    if "post" in f and f["post"].formatType == 2.0:
        f["post"].extraNames = []
    f["OS/2"].fsType = 0
    f["head"].created = f["head"].modified = FIXED_TIME
    for rec in f["name"].names:
        s = rec.toUnicode()
        if rec.nameID in (1, 16):
            rec.string = "Aileron Office"
        elif rec.nameID == 4:
            rec.string = "Aileron Office Regular"
        elif rec.nameID == 6:
            rec.string = "AileronOffice-Regular"
        elif rec.nameID == 3:
            rec.string = "AileronOffice-Regular;2026"
        elif rec.nameID == 0:
            rec.string = s
    f["name"].setName("CC0 1.0 Universal; see AileronOffice-LICENCE.txt", 13, 3, 1, 0x409)
    if "FFTM" in f:
        del f["FFTM"]
    os.makedirs(a.out, exist_ok=True)
    f.save(os.path.join(a.out, "AileronOffice-Regular.ttf"))
    with open(os.path.join(a.out, "AileronOffice-LICENCE.txt"), "w", newline="\n") as fh:
        fh.write(LICENCE)
    chk = TTFont(os.path.join(a.out, "AileronOffice-Regular.ttf"))
    cm = chk.getBestCmap()
    need = "€äöüÄÖÜßı–§·“”"
    missing = [c for c in need if ord(c) not in cm]
    assert not missing, missing
    print("font written,", len(cm), "code points")


if __name__ == "__main__":
    main()
