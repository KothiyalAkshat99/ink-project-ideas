"""Builders for every customer-style sketch of the sketchmin card (own work, CC0).

Each builder returns (sketch, pre_change) where pre_change is a list of (constraint index, value after the customer's
edit): the stored geometry is solved with the original values, then they are changed to these -- exactly how a FreeCAD file looks
after "I changed one dimension and the sketch turned red" (FreeCAD keeps the last good geometry).
"""
import math

from sketchlib import Sketch, UNDEF

D2R = math.pi / 180


def triangle(c_len=40.0, label="trojkat_test"):
    s = Sketch(label, "0.21")
    a = (0.0, 0.0); b = (60.0, 0.0); c = (22.5, math.sqrt(40 ** 2 - 22.5 ** 2))
    L = s.polyline([a, b, c])
    s.c("Horizontal", L[0])
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Distance", L[0], value=60)
    s.c("Distance", L[1], value=50)
    s.c("Distance", L[2], value=c_len)
    return s


def bracket(width=80.0, label="wspornik_L"):
    s = Sketch(label, "1.0")
    pts = [(0, 0), (80, 0), (80, 12), (15, 12), (15, 60), (0, 60)]
    L = s.polyline([(float(x), float(y)) for x, y in pts])
    s.c("Coincident", L[0], 1, -1, 1)
    for i in (0, 2, 4):
        s.c("Horizontal", L[i])
    for i in (1, 3, 5):
        s.c("Vertical", L[i])
    s.c("DistanceX", L[0], value=width, name="szer_calk")
    s.c("Distance", L[5], value=60, name="wys_calk")
    s.c("Distance", L[1], value=12, name="gr_stopy")
    s.c("Distance", L[4], value=15, name="gr_pionu")
    c0 = s.circle(55, 6, 3.3)
    c1 = s.circle(7.5, 40, 3.3)
    s.c("Diameter", c0, value=6.6, name="fi_otw")
    s.c("Equal", c0, 0, c1, 0)
    s.c("DistanceX", c0, 3, value=55)
    s.c("DistanceY", c0, 3, value=6)
    s.c("DistanceX", c1, 3, value=7.5)
    s.c("DistanceY", c1, 3, value=40)
    return s


def bracket_loose():
    """bracket without the overall width, without the hole diameter and without the upright hole's height."""
    s = Sketch("wspornik_L_szkic", "1.0")
    pts = [(0, 0), (80, 0), (80, 12), (15, 12), (15, 60), (0, 60)]
    L = s.polyline([(float(x), float(y)) for x, y in pts])
    s.c("Coincident", L[0], 1, -1, 1)
    for i in (0, 2, 4):
        s.c("Horizontal", L[i])
    for i in (1, 3, 5):
        s.c("Vertical", L[i])
    s.c("Distance", L[5], value=60, name="wys_calk")
    s.c("Distance", L[1], value=12, name="gr_stopy")
    s.c("Distance", L[4], value=15, name="gr_pionu")
    c0 = s.circle(55, 6, 3.3)
    c1 = s.circle(7.5, 40, 3.3)
    s.c("Equal", c0, 0, c1, 0)
    s.c("DistanceX", c0, 3, value=55)
    s.c("DistanceY", c0, 3, value=6)
    s.c("DistanceX", c1, 3, value=7.5)
    return s


def _slot(s, cx, cy, length, r, first=None, named=None):
    """slot as the Sketcher slot tool draws it: top/bottom lines + two half arcs joined by endpoint-to-endpoint
    Tangent constraints, Horizontal, Equal arcs. Returns the left-arc GeoId. 10 constraints."""
    top = s.line(cx, cy + r, cx + length, cy + r)
    bot = s.line(cx + length, cy - r, cx, cy - r)
    left = s.arc(cx, cy, r, math.pi / 2, 3 * math.pi / 2)
    right = s.arc(cx + length, cy, r, -math.pi / 2, math.pi / 2)
    s.c("Tangent", top, 1, left, 1)
    s.c("Tangent", left, 2, bot, 2)
    s.c("Tangent", bot, 1, right, 1)
    s.c("Tangent", right, 2, top, 2)
    s.c("Horizontal", top)
    s.c("Equal", left, 0, right, 0)
    if first is None:
        s.c("Radius", left, value=r, name=named or "")
    else:
        s.c("Equal", first, 0, left, 0)
    s.c("DistanceX", left, 3, right, 3, value=length)
    s.c("DistanceX", left, 3, value=cx)
    s.c("DistanceY", left, 3, value=cy)
    return left


def mounting_plate():
    s = Sketch("plyta_montazowa", "1.0")
    L = s.polyline([(0.0, 0.0), (120.0, 0.0), (120.0, 70.0), (0.0, 70.0)])
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Horizontal", L[0]); s.c("Horizontal", L[2]); s.c("Vertical", L[1]); s.c("Vertical", L[3])
    s.c("DistanceX", L[0], value=120, name="szer")
    s.c("DistanceY", L[1], value=70, name="wys")
    cl = s.line(60, 0, 60, 70, construction=True)
    s.c("Symmetric", L[0], 1, L[0], 2, cl, 1)
    s.c("Symmetric", L[2], 1, L[2], 2, cl, 2)
    h = [s.circle(10, 10, 4.5), s.circle(110, 10, 4.5), s.circle(10, 60, 4.5), s.circle(110, 60, 4.5)]
    s.c("Diameter", h[0], value=9, name="fi_otw")
    for k in (1, 2, 3):
        s.c("Equal", h[0], 0, h[k], 0)
    s.c("DistanceX", h[0], 3, value=10)
    s.c("DistanceY", h[0], 3, value=10)
    s.c("Symmetric", h[0], 3, h[1], 3, cl, 0)
    s.c("DistanceY", h[0], 3, h[2], 3, value=50)
    s.c("Vertical", h[0], 3, h[2], 3)
    s.c("Symmetric", h[2], 3, h[3], 3, cl, 0)
    _slot(s, 45.0, 35.0, 30.0, 5.0, named="r_rowka")
    # a reference (blue, non-driving) dimension whose stored value is stale, and a deactivated old dimension
    s.c("DistanceX", h[0], 3, h[1], 3, value=99.5, name="rozstaw_ref", driving=False)
    s.c("Distance", L[1], value=72, name="wys_stara", active=False)
    return s


def wedge_guide():
    s = Sketch("prowadnica_klin", "0.21")
    h = 80 * math.tan(30 * D2R)
    L0 = s.line(0, 0, 80, 0)
    L1 = s.line(80, 0, 80, h)
    L2 = s.line(0, 0, 80, h)
    s.c("Coincident", L0, 2, L1, 1)
    s.c("Coincident", L1, 2, L2, 2)
    s.c("Coincident", L2, 1, L0, 1)
    s.c("Coincident", L0, 1, -1, 1)
    s.c("Horizontal", L0)
    s.c("Vertical", L1)
    s.c("Distance", L0, value=80, name="dl_podst")
    s.c("Angle", L0, 0, L2, 0, value=30 * D2R, name="kat_klina")
    return s


def flange_two_lengths():
    s = Sketch("kolnierz_plaski", "0.21")
    L = s.polyline([(0.0, 0.0), (45.0, 0.0), (45.0, 20.0), (0.0, 20.0)])
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Horizontal", L[0]); s.c("Vertical", L[1]); s.c("Horizontal", L[2]); s.c("Vertical", L[3])
    s.c("DistanceY", L[1], value=20, name="wys")
    s.c("DistanceX", L[0], value=45, name="szer_dol")
    i = s.c("Distance", L[2], value=45, name="dl_gora")
    return s, [(i, 40.0)]


def spacer_redundant():
    s = Sketch("tulejka_dystansowa", "1.0")
    L = s.polyline([(0.0, 0.0), (30.0, 0.0), (30.0, 8.0), (0.0, 8.0)])
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Horizontal", L[0]); s.c("Horizontal", L[2]); s.c("Vertical", L[1]); s.c("Vertical", L[3])
    s.c("DistanceX", L[0], value=30, name="dl")
    s.c("DistanceY", L[1], value=8, name="grubosc")
    s.c("Parallel", L[2], 0, L[0], 0)
    return s


def plate_radius_clash():
    s = Sketch("zaslepka", "0.21")
    c0 = s.circle(20, 20, 9)
    c1 = s.circle(60, 20, 9)
    i = s.c("Radius", c0, value=9, name="r_otw")
    s.c("Diameter", c1, value=18, name="fi_18")
    s.c("Equal", c0, 0, c1, 0)
    s.c("DistanceX", c0, 3, value=20); s.c("DistanceY", c0, 3, value=20)
    s.c("DistanceX", c0, 3, c1, 3, value=40); s.c("Horizontal", c0, 3, c1, 3)
    return s, [(i, 10.0)]


def customer_412(shuffle=False):
    """perforated cover plate: stepped bottom edge, 104 perforation holes, 2 mounting holes, 7 slots, 412 constraints.
    The customer added szer_calk late (FreeCAD warned 'redundant', ignored), then changed b_stopien 60 -> 61."""
    s = Sketch("pokrywa_perforowana", "1.0")
    P = [(0.0, 0.0), (60.0, 0.0), (60.0, -6.0), (120.0, -6.0), (120.0, 0.0), (180.0, 0.0), (180.0, 120.0),
         (0.0, 120.0)]
    L = s.polyline(P)                                         # 8 coincident
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Horizontal", L[0]); s.c("Vertical", L[1]); s.c("Horizontal", L[2]); s.c("Vertical", L[3])
    s.c("Parallel", L[4], 0, L[0], 0)
    s.c("Vertical", L[5]); s.c("Horizontal", L[6]); s.c("Vertical", L[7])
    s.c("Distance", L[0], value=60, name="a_stopien")
    ib = s.c("Distance", L[2], value=60, name="b_stopien")
    s.c("Distance", L[4], value=60, name="c_stopien")
    s.c("Distance", L[1], value=6, name="gl_stopnia")
    s.c("Equal", L[3], 0, L[1], 0)
    # perforation 8 x 13, d 5, pitch 10, first at (30, 40)
    first = None
    prev = None
    for r in range(8):
        for col in range(13):
            h = s.circle(30 + 10 * col, 40 + 10 * r, 2.5)
            if first is None:
                s.c("Diameter", h, value=5, name="fi_perf")
                s.c("DistanceX", h, 3, value=30)
                s.c("DistanceY", h, 3, value=40)
                first = h
            else:
                s.c("Equal", first, 0, h, 0)
                if col == 0:
                    rowstart = h - 13
                    s.c("DistanceX", rowstart, 3, h, 3, value=0)
                    s.c("DistanceY", rowstart, 3, h, 3, value=10)
                else:
                    s.c("DistanceX", prev, 3, h, 3, value=10)
                    s.c("DistanceY", prev, 3, h, 3, value=0)
            prev = h
    # mounting holes
    for x in (8.0, 172.0):
        h = s.circle(x, 112, 3.3)
        s.c("Diameter", h, value=6.6)
        s.c("DistanceX", h, 3, value=x)
        s.c("DistanceY", h, 3, value=112)
    # slots
    sl0 = None
    for k in range(7):
        left = _slot(s, 15.0 + 22 * k, 20.0, 20.0, 3.0, first=sl0, named="r_rowka" if sl0 is None else None)
        if sl0 is None:
            sl0 = left
    s.c("DistanceY", L[5], value=120, name="wys_calk")
    isz = s.c("DistanceX", L[0], 1, L[4], 2, value=180, name="szer_calk")
    assert len(s.cons) == 412, len(s.cons)
    if shuffle:
        import random
        rnd = random.Random(4120)
        order = list(range(len(s.cons)))
        rnd.shuffle(order)
        s.cons = [s.cons[i] for i in order]
        ib = order.index(ib)
    return s, [(ib, 61.0)]


def hinge_plate():
    s = Sketch("plytka_zawiasu", "1.0")
    L0 = s.line(0, 0, 40, 0)
    cl = s.line(-5, 15, 45, 15, construction=True)
    L1 = s.line(0, 30, 40, 30)           # mirror image of L0 about the construction centre line
    s.c("Coincident", L0, 1, -1, 1)
    s.c("Horizontal", L0)
    s.c("Distance", L0, value=40, name="dl")
    s.c("Horizontal", cl)
    s.c("DistanceX", cl, 1, value=-5)
    s.c("DistanceY", cl, 1, value=15, name="os_zawiasu")
    s.c("Distance", cl, value=50)
    s.c("Symmetric", L0, 1, L1, 1, cl, 0)
    s.c("Symmetric", L0, 2, L1, 2, cl, 0)
    j = s.c("Distance", L1, value=40, name="dl_gorna")
    return s, [(j, 42.0)]


def gearbox_cover():
    s = Sketch("pokrywa_przekladni", "1.0")
    H1 = s.circle(50, 40, 11)
    La = s.line(30, 29, 70, 29)
    Lb = s.line(30, 51, 70, 51)
    H2 = s.circle(100, 40, 11)
    s.c("DistanceX", La, 1, value=30, name="")
    s.c("DistanceY", La, 1, value=29)
    s.c("Horizontal", La)
    s.c("Distance", La, value=40)
    s.c("Parallel", Lb, 0, La, 0)
    s.c("Vertical", La, 1, Lb, 1)
    s.c("Equal", Lb, 0, La, 0)
    s.c("Distance", La, 1, Lb, 0, value=22, name="szer_kanalu")
    s.c("Tangent", H1, 0, La, 0)
    s.c("Tangent", H1, 0, Lb, 0)
    s.c("DistanceX", H1, 3, value=50)
    i = s.c("Diameter", H1, value=22, name="fi_20")
    s.c("Radius", H2, value=11, name="r_otw2")
    s.c("Equal", H1, 0, H2, 0)
    s.c("DistanceX", H2, 3, value=100)
    s.c("DistanceY", H2, 3, value=40)
    return s, [(i, 20.0)]


def cover_loose():
    s = Sketch("oslona_szkic", "1.0")
    L = s.polyline([(0.0, 0.0), (100.0, 0.0), (100.0, 50.0), (0.0, 50.0)])
    s.c("Coincident", L[0], 1, -1, 1)
    s.c("Horizontal", L[0]); s.c("Horizontal", L[2]); s.c("Vertical", L[1]); s.c("Vertical", L[3])
    s.c("DistanceY", L[1], value=50, name="wys")
    c = s.circle(70, 25, 4)
    s.c("Diameter", c, value=8)
    s.c("DistanceY", c, 3, value=25)
    return s


def nearly_collinear(bc, label):
    s = Sketch(label, "1.0")
    A = (0.0, 0.0); B = (40.0, 0.0); C = (100.0, 0.0)
    L0 = s.line(*A, *B)
    L1 = s.line(*B, *C)
    s.c("Coincident", L0, 2, L1, 1)
    s.c("Coincident", L0, 1, -1, 1)
    s.c("Horizontal", L0)
    s.c("Distance", L0, value=40, name="dl_ab")
    s.c("Distance", L1, value=bc, name="dl_bc")
    s.c("Distance", L0, 1, L1, 2, value=100, name="rozstaw")
    return s


def frame_angle():
    """hidden check input: an angle that fights the two projections of the same line."""
    s = Sketch("rama_kat", "1.0")
    L0 = s.line(0, 0, 50, 0)
    L1 = s.line(0, 0, 30, 40)
    s.c("Coincident", L0, 1, -1, 1)
    s.c("Coincident", L1, 1, L0, 1)
    s.c("Horizontal", L0)
    s.c("Distance", L0, value=50)
    s.c("DistanceX", L1, value=30, name="dx")
    s.c("DistanceY", L1, value=40, name="dy")
    i = s.c("Angle", L0, 0, L1, 0, value=math.atan2(40, 30), name="kat")
    return s, [(i, 45 * D2R)]
