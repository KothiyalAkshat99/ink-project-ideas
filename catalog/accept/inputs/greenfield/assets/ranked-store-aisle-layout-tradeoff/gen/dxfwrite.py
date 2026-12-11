"""Minimal AutoCAD 2010 (AC1024) ASCII DXF writer, stdlib only (own work).

Writes what a "Save As AutoCAD 2010 DXF" of a store layout contains that matters here: HEADER (units = mm),
CLASSES, TABLES (VPORT, LTYPE, LAYER incl. a switched-off layer, STYLE, VIEW, UCS, APPID, DIMSTYLE, BLOCK_RECORD),
BLOCKS (model/paper space + fixture blocks whose geometry is on layer 0), ENTITIES (LWPOLYLINE, INSERT, LINE, TEXT)
and OBJECTS (root dictionary, groups, layouts, plot-style placeholder). Group codes/values follow the DXF reference.
Output is CRLF, as AutoCAD writes it on Windows.
"""


def _f(v):
    if isinstance(v, int):
        return str(v)
    return repr(float(v))


class DXF:
    def __init__(self):
        self.h = 0x20
        self.out = []

    def handle(self):
        self.h += 1
        return format(self.h, "X")

    @staticmethod
    def tags(pairs):
        lines = []
        for code, val in pairs:
            lines.append(str(code).rjust(3))
            lines.append(_f(val) if isinstance(val, (int, float)) else str(val))
        return lines


def write(path, layers, blocks, entities, extmin, extmax):
    """layers: [(name, color, off, frozen, linetype)]; blocks: {name: [entity dicts on layer 0]};
    entities: list of dicts {type, layer, ...}."""
    d = DXF()
    T = d.tags
    model_br, paper_br = d.handle(), d.handle()
    tbl = {n: d.handle() for n in ("VPORT", "LTYPE", "LAYER", "STYLE", "VIEW", "UCS", "APPID", "DIMSTYLE",
                                    "BLOCK_RECORD")}
    root, groups, layouts_d, psn, placeholder = (d.handle() for _ in range(5))
    lay_model, lay_paper = d.handle(), d.handle()
    blk_br = {name: d.handle() for name in blocks}
    body = []

    def table(name, records, extra=()):
        h = tbl[name]
        hdr = [(0, "TABLE"), (2, name), (5, h), (330, 0), (100, "AcDbSymbolTable"), (70, len(records))]
        if name == "DIMSTYLE":
            hdr += [(100, "AcDbDimStyleTable"), (71, 0)]
        body.extend(T(hdr))
        for rec in records:
            body.extend(T(rec))
        body.extend(T([(0, "ENDTAB")]))

    def rec(kind, sub, name, extra, code5=5, h=None):
        return [(0, kind), (code5, h or d.handle()), (330, tbl[kind]), (100, "AcDbSymbolTableRecord"),
                (100, sub), (2, name), (70, 0)] + list(extra)

    body.extend(T([(0, "SECTION"), (2, "TABLES")]))
    table("VPORT", [rec("VPORT", "AcDbViewportTableRecord", "*Active", [
        (10, 0.0), (20, 0.0), (11, 1.0), (21, 1.0), (12, (extmin[0] + extmax[0]) / 2), (22, (extmin[1] + extmax[1]) / 2),
        (13, 0.0), (23, 0.0), (14, 10.0), (24, 10.0), (15, 10.0), (25, 10.0), (16, 0.0), (26, 0.0), (36, 1.0),
        (17, 0.0), (27, 0.0), (37, 0.0), (40, float(extmax[1] - extmin[1]) * 1.1), (41, 1.6), (42, 50.0),
        (43, 0.0), (44, 0.0), (50, 0.0), (51, 0.0), (71, 0), (72, 1000), (73, 1), (74, 3), (75, 0), (76, 0),
        (77, 0), (78, 0), (281, 0), (65, 1), (146, 0.0)])])
    ltypes = []
    for name, desc in (("ByBlock", ""), ("ByLayer", ""), ("Continuous", "Solid line")):
        ltypes.append(rec("LTYPE", "AcDbLinetypeTableRecord", name, [(3, desc), (72, 65), (73, 0), (40, 0.0)]))
    ltypes.append(rec("LTYPE", "AcDbLinetypeTableRecord", "DASHED",
                      [(3, "Dashed __ __ __"), (72, 65), (73, 2), (40, 19.05), (49, 12.7), (74, 0), (49, -6.35),
                       (74, 0)]))
    table("LTYPE", ltypes)
    lrecs = []
    for name, color, off, frozen, lt in [("0", 7, False, False, "Continuous")] + list(layers):
        r = rec("LAYER", "AcDbLayerTableRecord", name, [(62, -color if off else color), (6, lt), (370, -3),
                                                       (390, placeholder)])
        r[6] = (70, 1 if frozen else 0)
        lrecs.append(r)
    table("LAYER", lrecs)
    table("STYLE", [rec("STYLE", "AcDbTextStyleTableRecord", "Standard",
                        [(40, 0.0), (41, 1.0), (50, 0.0), (71, 0), (42, 250.0), (3, "arial.ttf"), (4, "")])])
    table("VIEW", [])
    table("UCS", [])
    table("APPID", [rec("APPID", "AcDbRegAppTableRecord", "ACAD", [])])
    table("DIMSTYLE", [rec("DIMSTYLE", "AcDbDimStyleTableRecord", "Standard",
                           [(40, 1.0), (41, 180.0), (140, 250.0), (147, 90.0), (340, "0")], code5=105)])
    brs = [[(0, "BLOCK_RECORD"), (5, model_br), (330, tbl["BLOCK_RECORD"]), (100, "AcDbSymbolTableRecord"),
            (100, "AcDbBlockTableRecord"), (2, "*Model_Space"), (340, lay_model), (70, 0), (280, 1), (281, 0)],
           [(0, "BLOCK_RECORD"), (5, paper_br), (330, tbl["BLOCK_RECORD"]), (100, "AcDbSymbolTableRecord"),
            (100, "AcDbBlockTableRecord"), (2, "*Paper_Space"), (340, lay_paper), (70, 0), (280, 1), (281, 0)]]
    for name, h in blk_br.items():
        brs.append([(0, "BLOCK_RECORD"), (5, h), (330, tbl["BLOCK_RECORD"]), (100, "AcDbSymbolTableRecord"),
                    (100, "AcDbBlockTableRecord"), (2, name), (340, 0), (70, 0), (280, 1), (281, 0)])
    table("BLOCK_RECORD", brs)
    body.extend(T([(0, "ENDSEC")]))

    def entity(e, owner):
        base = [(0, e["type"]), (5, d.handle()), (330, owner), (100, "AcDbEntity"), (8, e["layer"])]
        if "linetype" in e:
            base.append((6, e["linetype"]))
        t = e["type"]
        if t == "LWPOLYLINE":
            pts = e["points"]
            out = base + [(100, "AcDbPolyline"), (90, len(pts)), (70, 1 if e.get("closed", True) else 0), (43, 0.0)]
            for x, y in pts:
                out += [(10, float(x)), (20, float(y))]
            return out
        if t == "LINE":
            (x0, y0), (x1, y1) = e["start"], e["end"]
            return base + [(100, "AcDbLine"), (10, float(x0)), (20, float(y0)), (30, 0.0), (11, float(x1)),
                           (21, float(y1)), (31, 0.0)]
        if t == "TEXT":
            x, y = e["insert"]
            return base + [(100, "AcDbText"), (10, float(x)), (20, float(y)), (30, 0.0), (40, float(e["height"])),
                           (1, e["text"]), (50, float(e.get("rotation", 0))), (7, "Standard"), (100, "AcDbText")]
        if t == "INSERT":
            x, y = e["insert"]
            out = base + [(100, "AcDbBlockReference"), (2, e["name"]), (10, float(x)), (20, float(y)), (30, 0.0)]
            if e.get("rotation"):
                out.append((50, float(e["rotation"])))
            return out
        raise ValueError(t)

    blk = T([(0, "SECTION"), (2, "BLOCKS")])
    for name, owner in (("*Model_Space", model_br), ("*Paper_Space", paper_br)):
        blk += T([(0, "BLOCK"), (5, d.handle()), (330, owner), (100, "AcDbEntity"), (8, "0"),
                  (100, "AcDbBlockBegin"), (2, name), (70, 0), (10, 0.0), (20, 0.0), (30, 0.0), (3, name), (1, "")])
        blk += T([(0, "ENDBLK"), (5, d.handle()), (330, owner), (100, "AcDbEntity"), (8, "0"),
                  (100, "AcDbBlockEnd")])
    for name, ents in blocks.items():
        owner = blk_br[name]
        blk += T([(0, "BLOCK"), (5, d.handle()), (330, owner), (100, "AcDbEntity"), (8, "0"),
                  (100, "AcDbBlockBegin"), (2, name), (70, 0), (10, 0.0), (20, 0.0), (30, 0.0), (3, name), (1, "")])
        for e in ents:
            blk += T(entity(e, owner))
        blk += T([(0, "ENDBLK"), (5, d.handle()), (330, owner), (100, "AcDbEntity"), (8, "0"),
                  (100, "AcDbBlockEnd")])
    blk += T([(0, "ENDSEC")])

    ent = T([(0, "SECTION"), (2, "ENTITIES")])
    for e in entities:
        ent += T(entity(e, model_br))
    ent += T([(0, "ENDSEC")])

    def layout_obj(h, name, br, order):
        return [(0, "LAYOUT"), (5, h), (330, layouts_d), (100, "AcDbPlotSettings"), (1, ""), (2, "none_device"),
                (4, "ISO_A3_(420.00_x_297.00_MM)"), (6, ""), (40, 7.5), (41, 20.0), (42, 7.5), (43, 20.0),
                (44, 420.0), (45, 297.0), (46, 0.0), (47, 0.0), (48, 0.0), (49, 0.0), (140, 0.0), (141, 0.0),
                (142, 1.0), (143, 100.0), (70, 688), (72, 1), (73, 1), (74, 5), (7, ""), (75, 16), (76, 0),
                (77, 2), (78, 300), (147, 0.01), (148, 0.0), (149, 0.0), (100, "AcDbLayout"), (1, name),
                (70, 1), (71, order), (10, 0.0), (20, 0.0), (11, 420.0), (21, 297.0), (12, 0.0), (22, 0.0),
                (32, 0.0), (14, float(extmin[0])), (24, float(extmin[1])), (34, 0.0), (15, float(extmax[0])),
                (25, float(extmax[1])), (35, 0.0), (146, 0.0), (13, 0.0), (23, 0.0), (33, 0.0), (16, 1.0),
                (26, 0.0), (36, 0.0), (17, 0.0), (27, 1.0), (37, 0.0), (76, 0), (330, br)]

    obj = T([(0, "SECTION"), (2, "OBJECTS")])
    obj += T([(0, "DICTIONARY"), (5, root), (330, 0), (100, "AcDbDictionary"), (281, 1), (3, "ACAD_GROUP"),
              (350, groups), (3, "ACAD_LAYOUT"), (350, layouts_d), (3, "ACAD_PLOTSTYLENAME"), (350, psn)])
    obj += T([(0, "DICTIONARY"), (5, groups), (330, root), (100, "AcDbDictionary"), (281, 1)])
    obj += T([(0, "DICTIONARY"), (5, layouts_d), (330, root), (100, "AcDbDictionary"), (281, 1),
              (3, "Layout1"), (350, lay_paper), (3, "Model"), (350, lay_model)])
    obj += T([(0, "ACDBDICTIONARYWDFLT"), (5, psn), (330, root), (100, "AcDbDictionary"), (281, 1),
              (3, "Normal"), (350, placeholder), (100, "AcDbDictionaryWithDefault"), (340, placeholder)])
    obj += T([(0, "ACDBPLACEHOLDER"), (5, placeholder), (330, psn)])
    obj += T(layout_obj(lay_model, "Model", model_br, 0))
    obj += T(layout_obj(lay_paper, "Layout1", paper_br, 1))
    obj += T([(0, "ENDSEC")])

    seed = format(d.h + 1, "X")
    hdr = T([(0, "SECTION"), (2, "HEADER"),
             (9, "$ACADVER"), (1, "AC1024"), (9, "$ACADMAINTVER"), (70, 6), (9, "$DWGCODEPAGE"), (3, "ANSI_1252"),
             (9, "$INSBASE"), (10, 0.0), (20, 0.0), (30, 0.0),
             (9, "$EXTMIN"), (10, float(extmin[0])), (20, float(extmin[1])), (30, 0.0),
             (9, "$EXTMAX"), (10, float(extmax[0])), (20, float(extmax[1])), (30, 0.0),
             (9, "$LIMMIN"), (10, 0.0), (20, 0.0), (9, "$LIMMAX"), (10, 420.0), (20, 297.0),
             (9, "$LUNITS"), (70, 2), (9, "$LUPREC"), (70, 0), (9, "$INSUNITS"), (70, 4),
             (9, "$MEASUREMENT"), (70, 1), (9, "$CLAYER"), (8, "0"), (9, "$TEXTSTYLE"), (7, "Standard"),
             (9, "$HANDSEED"), (5, seed), (0, "ENDSEC")])
    cls = T([(0, "SECTION"), (2, "CLASSES"), (0, "ENDSEC")])
    lines = hdr + cls + body + blk + ent + obj + T([(0, "EOF")])
    with open(path, "w", encoding="cp1252", newline="\r\n") as fh:
        fh.write("\n".join(lines) + "\n")
