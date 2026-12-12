"""Route definitions for the Kettle Lake Telephone Cooperative (fictional). Deterministic; used by make_samples.py.

route01  north loop, hand-typed by the records engineer from paper splice sheets (s1), with her typing slips
route02  west road, design lists typed by her; splices only on the old contractor's tablet sheets (s2)
route03  spring build design (s5) + crew work orders for April (s5) and May (s6)
route04  ribbon feeder to the business park (s9)
"""
from netgen import Route


def route01():
    r = Route(2801)
    C = r.closure
    C("CL-0101", "FOSC 450 C6", "splice", "KLC", 3.6, "handhole HH-17, County Rd 9 at 210th St")
    C("CL-0102", "FOSC 450 C6", "hub", "CL-0101", 2.0, "pole 9-114")
    C("CL-0103", "FOSC 450 B6", "distribution", "CL-0102", 1.3, "pole 9-131")
    C("CL-0104", "FOSC 450 B6", "distribution", "CL-0103", 1.5, "pedestal, Loon Ln")
    C("CL-0105", "FOSC 450 B6", "distribution", "CL-0104", 0.85, "pole 12-007")
    C("CL-0106", "FOSC 450 B6", "distribution", "CL-0102", 2.1, "handhole HH-41")
    C("CL-0107", "FOSC 450 A4", "distribution", "CL-0106", 1.0, "pole 14-022")
    K = r.cable
    K("FDR-01A", "feeder", 144, 12, 12, "KLC", "CL-0101", 3850, "underground")
    K("FDR-01B", "feeder", 96, 8, 12, "CL-0101", "CL-0102", 2120, "aerial")
    K("DST-0102-1", "distribution", 48, 4, 12, "CL-0102", "CL-0103", 1400, "aerial")
    K("DST-0103-1", "distribution", 48, 4, 12, "CL-0103", "CL-0104", 1650, "aerial")
    K("DST-0104-1", "distribution", 24, 2, 12, "CL-0104", "CL-0105", 900, "aerial")
    K("DST-0106-1", "distribution", 24, 3, 12, "CL-0102", "CL-0106", 2300, "underground")   # E1: 24 vs 3x12
    K("DST-0106-2", "distribution", 12, 1, 12, "CL-0106", "CL-0107", 1100, "aerial")
    for p in range(1, 5):
        r.olt.append({"port": "OLT1 1/1/%d" % p, "kind": "gpon", "cable": "FDR-01A", "fibre": p})
    S = r.splice
    d1 = dict(date="2021-09-14", crew="A")
    # CL-0101 express FDR-01A 1..24 -> FDR-01B 1..24
    for n in range(1, 25):
        row = S("CL-0101", ("FDR-01A", n), ("FDR-01B", n), **d1)
        if n == 11:
            row["a_fibre"] = row["b_fibre"] = "PK"         # crews write pink for rose (alias, fine)
        if n == 17:
            row["a_fibre"] = "GY"                           # grey for slate (alias, fine)
        if n == 21:
            row["a_fibre"] = "Yelow"                        # E5: typo, row refused with its line
        if n == 2:
            row["loss_db"] = "0.00"                         # measured zero
    # hub CL-0102
    d2 = dict(date="2021-09-16", crew="A")
    for p in range(1, 5):
        r.splitter("SP-0102-%d" % p, "CL-0102", "1x4", 6)
        S("CL-0102", ("FDR-01B", p), ("SP-0102-%d" % p, "IN"), tray=1, **d2)
    outs = [(1, k) for k in range(1, 5)] + [(2, k) for k in range(1, 5)] + [(3, k) for k in range(1, 5)]
    for i, (p, k) in enumerate(outs):
        dst = ("DST-0102-1", i + 1) if i < 8 else ("DST-0106-1", i - 7)
        S("CL-0102", ("SP-0102-%d" % p, k), dst, tray=2, **d2)
    acct = [40100]

    def drops(cl, sp, nk, tray, date, crew, lens=None):
        res = []
        for k in range(1, nk + 1):
            acct[0] += 1
            a = str(acct[0])
            m = (lens or {}).get(k) or r.rng.choice([60, 85, 120, 150, 210, 260, 340, 410])
            r.customer(a, cl, m)
            row = S(cl, (sp, k), ("DRP-" + a, 1), tray=tray, date=date, crew=crew)
            res.append((a, row))
        return res

    # CL-0103
    d3 = dict(date="2021-10-05", crew="B")
    for q in range(1, 4):
        r.splitter("SP-0103-%d" % q, "CL-0103", "1x8", 4)
        S("CL-0103", ("DST-0102-1", q), ("SP-0103-%d" % q, "IN"), tray=1, **d3)
    for n in range(4, 15):
        row = S("CL-0103", ("DST-0102-1", n), ("DST-0103-1", n), tray=1 if n < 13 else 2, **d3)
        if n == 4:
            row["loss_db"] = "0.00"
    S("CL-0103", ("DST-0102-1", 14), ("DST-0103-1", 21), tray=2, **d3)              # E3: fibre 14 twice
    S("CL-0103", ("DST-0102-1", 20), ("DST-0106-2", 3), tray=2, **d3)               # E6: DST-0106-2 not here
    cust = {}
    for q, nk in ((1, 5), (2, 4), (3, 3)):
        cust["SP-0103-%d" % q] = drops("CL-0103", "SP-0103-%d" % q, nk, 3, "2021-10-06", "B")
    # CL-0104
    d4 = dict(date="2021-10-12", crew="B")
    for q in range(1, 4):
        r.splitter("SP-0104-%d" % q, "CL-0104", "1x8", 4)
        row = S("CL-0104", ("DST-0103-1", q + 3), ("SP-0104-%d" % q, "IN"), tray=1, **d4)
        if q == 1:
            row["loss_db"] = "0.03"
    for n, m in ((7, 1), (8, 2)):
        row = S("CL-0104", ("DST-0103-1", n), ("DST-0104-1", m), tray=1, **d4)
        if n == 8:
            row["loss_db"] = "0.45"
    bad = S("CL-0104", ("DST-0103-1", 9), ("DST-0104-1", 3), tray=1, **d4)
    bad["a_tube"] = "VI"                                                              # E2: no tube 10 in 4 tubes
    for q, nk in ((1, 4), (2, 3), (3, 2)):
        cust["SP-0104-%d" % q] = drops("CL-0104", "SP-0104-%d" % q, nk, 2, "2021-10-13", "B")
    gainer_acct, grow = cust["SP-0104-1"][1]
    grow["loss_db"] = "-0.04"                                                         # OTDR gainer
    # CL-0105
    d5 = dict(date="2021-10-20", crew="A")
    for q in range(1, 3):
        r.splitter("SP-0105-%d" % q, "CL-0105", "1x8", 4)
        row = S("CL-0105", ("DST-0104-1", q), ("SP-0105-%d" % q, "IN"), tray=1, **d5)
        if q == 2:
            row["loss_db"] = "0.60"
    cust["SP-0105-1"] = drops("CL-0105", "SP-0105-1", 7, 2, "2021-10-21", "A")
    cust["SP-0105-2"] = drops("CL-0105", "SP-0105-2", 6, 2, "2021-10-21", "A", lens={4: 1600})   # E4: 13 in tray 2
    far_acct, frow = cust["SP-0105-2"][3]
    frow["loss_db"] = "1.20"
    # CL-0106
    d6 = dict(date="2021-11-02", crew="B")
    for q in range(1, 3):
        r.splitter("SP-0106-%d" % q, "CL-0106", "1x8", 4)
        S("CL-0106", ("DST-0106-1", q), ("SP-0106-%d" % q, "IN"), tray=1, **d6)
    S("CL-0106", ("DST-0106-1", 3), ("DST-0106-2", 1), tray=1, **d6)
    # the express DST-0106-1 f4 -> DST-0106-2 f2 was never written down (records gap, s4)
    cust["SP-0106-1"] = drops("CL-0106", "SP-0106-1", 4, 2, "2021-11-03", "B")
    cust["SP-0106-2"] = drops("CL-0106", "SP-0106-2", 3, 2, "2021-11-03", "B")
    # CL-0107
    d7 = dict(date="2021-11-09", crew="B")
    for q in range(1, 3):
        r.splitter("SP-0107-%d" % q, "CL-0107", "1x8", 2)
        S("CL-0107", ("DST-0106-2", q), ("SP-0107-%d" % q, "IN"), tray=1, **d7)
    cust["SP-0107-1"] = drops("CL-0107", "SP-0107-1", 3, 1, "2021-11-10", "B")
    cust["SP-0107-2"] = drops("CL-0107", "SP-0107-2", 2, 1, "2021-11-10", "B")
    meta = {"gainer_acct": gainer_acct, "far_acct": far_acct,
            "gap_accts": [a for a, _ in cust["SP-0107-2"]], "cust": {k: [a for a, _ in v] for k, v in cust.items()}}
    return r, meta


def route02():
    """West road. Splices are only on the contractor's sheets (rendered by legacy.py)."""
    r = Route(2802)
    C = r.closure
    C("CL-0201", "FOSC 450 C6", "hub", "KLC", 2.7, "handhole HH-03, Hwy 34")
    C("CL-0202", "FOSC 450 B6", "distribution", "CL-0201", 1.2, "pole 3-041")
    C("CL-0203", "FOSC 450 B6", "distribution", "CL-0202", 1.4, "pole 3-066")
    C("CL-0204", "FOSC 450 B6", "distribution", "CL-0203", 1.1, "pedestal, Aspen Ct")
    C("CL-0205", "FOSC 450 B6", "distribution", "CL-0202", 1.6, "pole 5-012")
    C("CL-0206", "FOSC 450 B6", "distribution", "CL-0205", 0.9, "pole 5-030")
    K = r.cable
    K("FDR-02A", "feeder", 96, 8, 12, "KLC", "CL-0201", 2900, "underground")
    K("DST-0201-1", "distribution", 48, 4, 12, "CL-0201", "CL-0202", 1200, "aerial")
    K("DST-0202-1", "distribution", 48, 4, 12, "CL-0202", "CL-0203", 1400, "aerial")
    K("DST-0203-1", "distribution", 24, 2, 12, "CL-0203", "CL-0204", 1100, "aerial")
    K("DST-0202-2", "distribution", 24, 2, 12, "CL-0202", "CL-0205", 1600, "aerial")
    K("DST-0205-1", "distribution", 12, 1, 12, "CL-0205", "CL-0206", 900, "aerial")
    for p in range(1, 3):
        r.olt.append({"port": "OLT1 1/1/%d" % (p + 4), "kind": "gpon", "cable": "FDR-02A", "fibre": p})
    S = r.splice
    for p in range(1, 3):
        r.splitter("SP-0201-%d" % p, "CL-0201", "1x4", 6)
        S("CL-0201", ("FDR-02A", p), ("SP-0201-%d" % p, "IN"), tray=1, loss="0.03", date="2022-06-08", crew="contractor")
    for i in range(8):
        S("CL-0201", ("SP-0201-%d" % (i // 4 + 1), i % 4 + 1), ("DST-0201-1", i + 1), tray=2,
          loss=r.rng.choice(["0.02", "0.04", "0.05", "0.03"]), date="2022-06-08", crew="contractor")
    # CL-0202: f1,2 splitters; f3..6 express to DST-0202-1 3..6; f7,8 to DST-0202-2 1,2; tube GR express (dark)
    for q in range(1, 3):
        r.splitter("SP-0202-%d" % q, "CL-0202", "1x8", 4)
        S("CL-0202", ("DST-0201-1", q), ("SP-0202-%d" % q, "IN"), tray=1, loss="0.04", date="2022-06-13", crew="contractor")
    for n in range(3, 7):
        S("CL-0202", ("DST-0201-1", n), ("DST-0202-1", n), tray=1, loss="0.03", date="2022-06-13", crew="contractor")
    for n, m in ((7, 1), (8, 2)):
        S("CL-0202", ("DST-0201-1", n), ("DST-0202-2", m), tray=1, loss="0.05", date="2022-06-13", crew="contractor")
    for n in range(25, 37):
        S("CL-0202", ("DST-0201-1", n), ("DST-0202-1", n), tray=2, loss="", date="2022-06-13", crew="contractor")
    acct = [41200]
    cust = {}

    def drops(cl, sp, nk, tray, date):
        out = []
        for k in range(1, nk + 1):
            acct[0] += 1
            a = str(acct[0])
            r.customer(a, cl, r.rng.choice([70, 95, 140, 180, 230, 300]))
            S(cl, (sp, k), ("DRP-" + a, 1), tray=tray, loss=r.rng.choice(["0.03", "0.05", "0.02", "0.06", "0.04"]),
              date=date, crew="contractor")
            out.append(a)
        return out

    cust["SP-0202-1"] = drops("CL-0202", "SP-0202-1", 4, 3, "2022-06-14")
    cust["SP-0202-2"] = drops("CL-0202", "SP-0202-2", 3, 3, "2022-06-14")
    # CL-0203: f3,4 splitters; f5,6 express to DST-0203-1 1,2; tube GR express 25..36 -> DST-0203-1 13..24
    for q, n in ((1, 3), (2, 4)):
        r.splitter("SP-0203-%d" % q, "CL-0203", "1x8", 4)
        S("CL-0203", ("DST-0202-1", n), ("SP-0203-%d" % q, "IN"), tray=1, loss="0.04", date="2022-06-20", crew="contractor")
    for n, m in ((5, 1), (6, 2)):
        S("CL-0203", ("DST-0202-1", n), ("DST-0203-1", m), tray=1, loss="0.02", date="2022-06-20", crew="contractor")
    for n in range(25, 37):
        S("CL-0203", ("DST-0202-1", n), ("DST-0203-1", n - 12), tray=2, loss="", date="2022-06-20", crew="contractor")
    cust["SP-0203-1"] = drops("CL-0203", "SP-0203-1", 5, 3, "2022-06-21")
    cust["SP-0203-2"] = drops("CL-0203", "SP-0203-2", 3, 3, "2022-06-21")
    # CL-0204
    for q in range(1, 3):
        r.splitter("SP-0204-%d" % q, "CL-0204", "1x8", 4)
        S("CL-0204", ("DST-0203-1", q), ("SP-0204-%d" % q, "IN"), tray=1, loss="0.05", date="2022-06-27", crew="contractor")
    cust["SP-0204-1"] = drops("CL-0204", "SP-0204-1", 4, 2, "2022-06-28")
    cust["SP-0204-2"] = drops("CL-0204", "SP-0204-2", 2, 2, "2022-06-28")
    # CL-0205: DST-0202-2 f1 splitter, f2 express to DST-0205-1 f1; tube OR express 13..24 -> DST-0205-1? (12f: no)
    r.splitter("SP-0205-1", "CL-0205", "1x8", 4)
    S("CL-0205", ("DST-0202-2", 1), ("SP-0205-1", "IN"), tray=1, loss="0.03", date="2022-07-06", crew="contractor")
    S("CL-0205", ("DST-0202-2", 2), ("DST-0205-1", 1), tray=1, loss="0.04", date="2022-07-06", crew="contractor")
    cust["SP-0205-1"] = drops("CL-0205", "SP-0205-1", 5, 2, "2022-07-07")
    # CL-0206
    r.splitter("SP-0206-1", "CL-0206", "1x8", 2)
    S("CL-0206", ("DST-0205-1", 1), ("SP-0206-1", "IN"), tray=1, loss="0.05", date="2022-07-12", crew="contractor")
    cust["SP-0206-1"] = drops("CL-0206", "SP-0206-1", 4, 1, "2022-07-12")
    return r, {"cust": cust}


def route03():
    """Spring build. Returns (design route with no splices, april rows by crew, may ops by crew, meta)."""
    r = Route(2803)
    C = r.closure
    C("CL-0301", "FOSC 450 C6", "hub", "KLC", 3.9, "handhole HH-52, Lake Edna Rd")
    C("CL-0302", "FOSC 450 B6", "distribution", "CL-0301", 1.1, "pole 21-008")
    C("CL-0303", "FOSC 450 C6", "distribution", "CL-0302", 0.85, "handhole HH-55")
    C("CL-0304", "FOSC 450 B6", "distribution", "CL-0303", 1.0, "pole 21-040")
    C("CL-0305", "FOSC 450 B6", "distribution", "CL-0304", 0.75, "business park, vault V-2")
    C("CL-0306", "FOSC 450 B6", "distribution", "CL-0305", 1.2, "pole 22-013")
    C("CL-0307", "FOSC 450 B6", "distribution", "CL-0303", 1.4, "pedestal, Heron Bay Rd")
    C("CL-0308", "FOSC 450 A4", "distribution", "CL-0307", 0.65, "pole 23-004")
    C("CL-0309", "FOSC 450 B6", "distribution", "CL-0307", 0.85, "pole 23-019")
    C("CL-0310", "FOSC 450 B6", "distribution", "CL-0309", 0.95, "pole 23-037")
    C("CL-0311", "FOSC 450 B6", "distribution", "CL-0310", 0.55, "pedestal, Tamarack Trl")
    C("CL-0312", "FOSC 450 A4", "distribution", "CL-0311", 0.45, "pole 24-002")
    K = r.cable
    K("FDR-03A", "feeder", 144, 12, 12, "KLC", "CL-0301", 4100, "underground")
    K("DST-0301-1", "distribution", 72, 6, 12, "CL-0301", "CL-0302", 1200, "aerial")
    K("DST-0302-1", "distribution", 72, 6, 12, "CL-0302", "CL-0303", 900, "aerial")
    K("DST-0303-1", "distribution", 48, 4, 12, "CL-0303", "CL-0304", 1100, "aerial")
    K("DST-0304-1", "distribution", 48, 4, 12, "CL-0304", "CL-0305", 800, "underground")
    K("DST-0305-1", "distribution", 24, 2, 12, "CL-0305", "CL-0306", 1300, "aerial")
    K("DST-0303-2", "distribution", 48, 4, 12, "CL-0303", "CL-0307", 1500, "aerial")
    K("DST-0307-1", "distribution", 24, 2, 12, "CL-0307", "CL-0308", 700, "aerial")
    K("DST-0307-2", "distribution", 24, 2, 12, "CL-0307", "CL-0309", 900, "aerial")
    K("DST-0309-1", "distribution", 24, 2, 12, "CL-0309", "CL-0310", 1000, "aerial")
    K("DST-0310-1", "distribution", 12, 1, 12, "CL-0310", "CL-0311", 600, "aerial")
    K("DST-0311-1", "distribution", 12, 1, 12, "CL-0311", "CL-0312", 500, "aerial")
    for p in range(1, 5):
        r.olt.append({"port": "OLT1 1/2/%d" % p, "kind": "gpon", "cable": "FDR-03A", "fibre": p})
    for k, n in enumerate(range(31, 35), 1):
        r.olt.append({"port": "ETH1 ge-0/0/%d" % k, "kind": "p2p", "cable": "FDR-03A", "fibre": n})
    S = r.splice
    rows = {}

    def s(cl, a, b, tray=None, crew="A", date="2026-04-14", loss=None):
        row = S(cl, a, b, tray=tray, date=date, crew=crew,
                loss=loss if loss is not None else r.rng.choice(["0.02", "0.03", "0.04", "0.05", ""]))
        rows.setdefault(crew, []).append(row)
        return row

    acct = [50300]
    sched = {}

    def cust(cl, n, status="ordered", service="gpon", metres=None):
        out = []
        for _ in range(n):
            acct[0] += 1
            a = str(acct[0])
            r.customer(a, cl, metres or r.rng.choice([80, 120, 160, 220, 300, 380]), status=status, service=service)
            out.append(a)
        return out

    # hub
    for p in range(1, 5):
        r.splitter("SP-0301-%d" % p, "CL-0301", "1x4", 6)
        s("CL-0301", ("FDR-03A", p), ("SP-0301-%d" % p, "IN"), tray=1)
    for i in range(16):
        s("CL-0301", ("SP-0301-%d" % (i // 4 + 1), i % 4 + 1), ("DST-0301-1", i + 1), tray=2 if i < 12 else 3)
    for n in range(31, 35):
        s("CL-0301", ("FDR-03A", n), ("DST-0301-1", n), tray=4)
    # CL-0302
    for q in (1, 2):
        r.splitter("SP-0302-%d" % q, "CL-0302", "1x8", 4)
        s("CL-0302", ("DST-0301-1", q), ("SP-0302-%d" % q, "IN"), tray=1)
    for n in list(range(3, 17)) + list(range(31, 35)):
        s("CL-0302", ("DST-0301-1", n), ("DST-0302-1", n), tray=1 if n < 11 else 2)
    sched["CL-0302"] = cust("CL-0302", 3)
    for k, a in enumerate(sched["CL-0302"], 1):
        s("CL-0302", ("SP-0302-1", k), ("DRP-" + a, 1), tray=3)
    # CL-0303
    for q, n in ((1, 3), (2, 4)):
        r.splitter("SP-0303-%d" % q, "CL-0303", "1x8", 5)
        s("CL-0303", ("DST-0302-1", n), ("SP-0303-%d" % q, "IN"), tray=1)
    for n in range(5, 10):
        s("CL-0303", ("DST-0302-1", n), ("DST-0303-1", n), tray=1)
    for n in range(10, 17):
        s("CL-0303", ("DST-0302-1", n), ("DST-0303-2", n), tray=2)
    for n in range(31, 35):
        s("CL-0303", ("DST-0302-1", n), ("DST-0303-1", n), tray=3)
    # CL-0304
    for q, n in ((1, 5), (2, 6)):
        r.splitter("SP-0304-%d" % q, "CL-0304", "1x8", 4)
        s("CL-0304", ("DST-0303-1", n), ("SP-0304-%d" % q, "IN"), tray=1)
    for n in (7, 8, 9):
        s("CL-0304", ("DST-0303-1", n), ("DST-0304-1", n), tray=1)
    for n in range(31, 35):
        s("CL-0304", ("DST-0303-1", n), ("DST-0304-1", n), tray=2)
    # CL-0305
    r.splitter("SP-0305-1", "CL-0305", "1x8", 4)
    s("CL-0305", ("DST-0304-1", 7), ("SP-0305-1", "IN"), tray=1)
    for n in (8, 9):
        s("CL-0305", ("DST-0304-1", n), ("DST-0305-1", n), tray=1)
    biz = cust("CL-0305", 1, status="in service", service="p2p", metres=140)
    s("CL-0305", ("DST-0304-1", 32), ("DRP-" + biz[0], 1), tray=2)
    # CL-0306
    for q, n in ((1, 8), (2, 9)):
        r.splitter("SP-0306-%d" % q, "CL-0306", "1x8", 4)
        s("CL-0306", ("DST-0305-1", n), ("SP-0306-%d" % q, "IN"), tray=1)
    sched["CL-0306"] = cust("CL-0306", 3)
    for k, a in enumerate(sched["CL-0306"], 1):
        s("CL-0306", ("SP-0306-1", k), ("DRP-" + a, 1), tray=2)
    # crew C (contract crew), branch
    dC = dict(crew="C", date="2026-04-15")
    for q, n in ((1, 10), (2, 11)):
        r.splitter("SP-0307-%d" % q, "CL-0307", "1x8", 2)
        s("CL-0307", ("DST-0303-2", n), ("SP-0307-%d" % q, "IN"), tray=1, **dC)
    for n, m in ((12, 1), (13, 2)):
        s("CL-0307", ("DST-0303-2", n), ("DST-0307-1", m), tray=1, **dC)
    for n, m in ((14, 1), (15, 2), (16, 3)):
        s("CL-0307", ("DST-0303-2", n), ("DST-0307-2", m), tray=1, **dC)
    sched["CL-0307"] = cust("CL-0307", 5)
    for k, a in enumerate(sched["CL-0307"], 1):
        s("CL-0307", ("SP-0307-1", k), ("DRP-" + a, 1), tray=3, **dC)
    for q in (1, 2):
        r.splitter("SP-0308-%d" % q, "CL-0308", "1x8", 2)
        s("CL-0308", ("DST-0307-1", q), ("SP-0308-%d" % q, "IN"), tray=1, **dC)
    sched["CL-0308"] = cust("CL-0308", 2)
    for k, a in enumerate(sched["CL-0308"], 1):
        s("CL-0308", ("SP-0308-1", k), ("DRP-" + a, 1), tray=1, **dC)
    r.splitter("SP-0309-1", "CL-0309", "1x8", 4)
    s("CL-0309", ("DST-0307-2", 1), ("SP-0309-1", "IN"), tray=1, **dC)
    for n, m in ((2, 1), (3, 2)):
        s("CL-0309", ("DST-0307-2", n), ("DST-0309-1", m), tray=1, **dC)
    sched["CL-0309"] = cust("CL-0309", 5)
    for k, a in enumerate(sched["CL-0309"], 1):
        s("CL-0309", ("SP-0309-1", k), ("DRP-" + a, 1), tray=2, **dC)
    r.splitter("SP-0310-1", "CL-0310", "1x8", 4)
    s("CL-0310", ("DST-0309-1", 1), ("SP-0310-1", "IN"), tray=1, **dC)
    s("CL-0310", ("DST-0309-1", 2), ("DST-0310-1", 1), tray=1, **dC)
    sched["CL-0310"] = cust("CL-0310", 2)
    for k, a in enumerate(sched["CL-0310"], 1):
        s("CL-0310", ("SP-0310-1", k), ("DRP-" + a, 1), tray=2, **dC)
    r.splitter("SP-0311-1", "CL-0311", "1x8", 4)
    s("CL-0311", ("DST-0310-1", 1), ("SP-0311-1", "IN"), tray=1, **dC)
    s("CL-0311", ("SP-0311-1", 8), ("DST-0311-1", 1), tray=1, **dC)
    s("CL-0311", ("SP-0311-1", 7), ("DST-0311-1", 2), tray=1, **dC)
    # customers ordered for May
    new = {}
    new["p2p_0305"] = cust("CL-0305", 1, service="p2p", metres=95)[0]
    new["drop_0307"] = cust("CL-0307", 1)[0]
    new["drop_0309"] = cust("CL-0309", 1)[0]
    new["drop_0306"] = cust("CL-0306", 1)[0]
    new["drops_0311"] = cust("CL-0311", 3)
    new["drops_0312"] = cust("CL-0312", 2)
    moved = sched["CL-0309"][3]
    # mark April customers in service (they are connected by the April work orders)
    for c in r.customers:
        if c["account"] in sum(sched.values(), []) + biz:
            c["status"] = "in service"
    april = {"A": rows["A"], "C": rows["C"]}
    W = lambda **k: k
    mayA = [
        W(op="splice", closure="CL-0305", tray=2, slot=2, a_cable="DST-0304-1", a_tube="GR", a_fibre="RD",
          b_cable="DRP-" + new["p2p_0305"], b_tube="", b_fibre="BL", loss_db="0.04", note="business park P2P"),
        W(op="move_tray", closure="CL-0307", tray=3, to_tray=4, note="tray 3 hinge cracked, moved all splices to tray 4"),
        W(op="cut", closure="CL-0309", tray=2, slot=4, note="SP-0309-1 leg 4 bad (OTDR 2.1 dB event)"),
        W(op="splice", closure="CL-0309", tray=2, slot=6, a_cable="SP-0309-1", a_tube="", a_fibre="6",
          b_cable="DRP-" + moved, b_tube="", b_fibre="BL", loss_db="0.03", note="moved from leg 4"),
        W(op="cut", closure="CL-0304", tray=1, slot=5, note="f9 freed for the business park lateral"),
        W(op="note", closure="CL-0304", note="f9 express cut, capped both ends"),
    ]
    for k, a in enumerate(new["drops_0311"], 1):
        mayA.append(W(op="splice", closure="CL-0311", tray=2, slot=k, a_cable="SP-0311-1", a_tube="", a_fibre=str(k),
                      b_cable="DRP-" + a, b_tube="", b_fibre="BL", loss_db="0.03", note=""))
    mayB = [
        W(op="splice", closure="CL-0305", tray=1, slot=4, a_cable="DST-0304-1", a_tube="GR", a_fibre="RD",
          b_cable="DST-0305-1", b_tube="OR", b_fibre="SL", loss_db="0.05", note="dark extension toward the tower"),
        W(op="splice", closure="CL-0307", tray=3, slot=6, a_cable="SP-0307-1", a_tube="", a_fibre="6",
          b_cable="DRP-" + new["drop_0307"], b_tube="", b_fibre="BL", loss_db="0.02", note="new drop"),
        W(op="splice", closure="CL-0309", tray=2, slot=7, a_cable="SP-0309-1", a_tube="", a_fibre="6",
          b_cable="DRP-" + new["drop_0309"], b_tube="", b_fibre="BL", loss_db="0.03", note="new drop"),
        W(op="splice", closure="CL-0306", tray=2, slot=4, a_cable="SP-0306-2", a_tube="", a_fibre="1",
          b_cable="DRP-" + new["drop_0306"], b_tube="", b_fibre="BL", loss_db="0.04", note="new drop"),
    ]
    for k, a in enumerate(new["drops_0312"], 1):
        mayB.append(W(op="splice", closure="CL-0312", tray=1, slot=k, a_cable="DST-0311-1", a_tube="BL",
                      a_fibre=["BL", "OR"][k - 1], b_cable="DRP-" + a, b_tube="", b_fibre="BL", loss_db="0.05", note=""))
    meta = {"sched": sched, "biz": biz[0], "new": new, "moved": moved}
    return r, april, {"A": mayA, "B": mayB}, meta


def route04():
    """Ribbon feeder to the north business park (s9)."""
    r = Route(2804)
    C = r.closure
    C("CL-0401", "FOSC 450 D6-R", "splice", "KLC", 4.8, "handhole HH-70, State Hwy 34")
    C("CL-0402", "FOSC 450 D6-R", "hub", "CL-0401", 1.7, "vault V-9, Industrial Dr")
    C("CL-0403", "FOSC 450 B6", "distribution", "CL-0402", 0.55, "business park, vault V-10")
    C("CL-0404", "FOSC 450 B6", "distribution", "CL-0402", 0.85, "business park, vault V-11")
    K = r.cable
    K("FDR-04A", "feeder", 288, 24, 12, "KLC", "CL-0401", 5200, "underground", ribbon=True)
    K("FDR-04B", "feeder", 288, 24, 12, "CL-0401", "CL-0402", 1800, "underground", ribbon=True)
    K("DST-0402-1", "distribution", 48, 4, 12, "CL-0402", "CL-0403", 600, "underground")
    K("DST-0402-2", "distribution", 24, 2, 12, "CL-0402", "CL-0404", 900, "underground")
    for p in range(1, 5):
        r.olt.append({"port": "OLT2 1/1/%d" % p, "kind": "gpon", "cable": "FDR-04A", "fibre": p})
    for k in range(1, 13):
        r.olt.append({"port": "ETH2 ge-0/0/%d" % k, "kind": "p2p", "cable": "FDR-04A", "fibre": 12 + k})
    for k in range(1, 13):
        r.olt.append({"port": "ETH2 ge-0/0/%d" % (12 + k), "kind": "p2p", "cable": "FDR-04A", "fibre": 144 + k})
    rows = []
    d = dict(date="2026-08-11", crew="B")

    def mass(cl, ca, ra, cb, rb, tray, loss=""):
        t, sl = r.next_slot(cl, tray)
        row = {"closure": cl, "tray": t, "slot": sl, "a_cable": ca, "a_tube": "R%02d" % ra, "a_fibre": "ALL",
               "b_cable": cb, "b_tube": "R%02d" % rb, "b_fibre": "ALL", "method": "mass", "loss_db": loss,
               "date": d["date"], "crew": "B"}
        r.splices.append(row)
        return row
    for rb in range(1, 25):
        ra = {13: 14, 14: 13}.get(rb, rb)       # ribbons 13 and 14 rolled at the reel end
        mass("CL-0401", "FDR-04A", ra, "FDR-04B", rb, tray=1 if rb <= 12 else 2,
             loss=r.rng.choice(["", "0.08", "0.11", "0.14"]) if rb not in (1,) else "")
    # planted: a single re-splice recorded on a fibre that is inside the ribbon 5 mass splice
    row = r.splice("CL-0401", ("FDR-04A", 51), ("FDR-04B", 51), tray=3, loss="0.06", **d)
    row["a_tube"] = row["b_tube"] = "R05"
    row["a_fibre"] = row["b_fibre"] = "3"
    # hub: ribbon 1 broken out to splitters, ribbon 2 to DST-0402-1 (P2P), ribbon 14 to DST-0402-2 (P2P)
    for p in range(1, 5):
        r.splitter("SP-0402-%d" % p, "CL-0402", "1x8", 6)
        row = r.splice("CL-0402", ("FDR-04B", p), ("SP-0402-%d" % p, "IN"), tray=1, **d)
        row["a_tube"] = "R01"
        row["a_fibre"] = str(p)
    for k in range(1, 9):
        r.splice("CL-0402", ("SP-0402-1", k), ("DST-0402-1", 12 + k), tray=2, **d)
    for k in range(1, 13):
        row = r.splice("CL-0402", ("FDR-04B", 12 + k), ("DST-0402-1", k), tray=3, **d)
        row["a_tube"], row["a_fibre"] = "R02", str(k)
    for k in range(1, 13):
        row = r.splice("CL-0402", ("FDR-04B", 156 + k), ("DST-0402-2", k), tray=4, **d)
        row["a_tube"], row["a_fibre"] = "R14", str(k)
    acct = [60400]
    cust = {"gpon": [], "p2p403": [], "p2p404": []}
    for k in range(1, 6):
        acct[0] += 1
        a = str(acct[0])
        r.customer(a, "CL-0403", r.rng.choice([60, 90, 140]))
        r.splice("CL-0403", ("DST-0402-1", 12 + k), ("DRP-" + a, 1), tray=1, **d)
        cust["gpon"].append(a)
    acct[0] = 60410
    for k in range(1, 4):
        acct[0] += 1
        a = str(acct[0])
        r.customer(a, "CL-0403", r.rng.choice([60, 90, 140]), service="p2p")
        r.splice("CL-0403", ("DST-0402-1", k), ("DRP-" + a, 1), tray=2, **d)
        cust["p2p403"].append(a)
    acct[0] = 60419
    for k in range(1, 4):
        acct[0] += 1
        a = str(acct[0])
        r.customer(a, "CL-0404", r.rng.choice([60, 90, 140]), service="p2p")
        r.splice("CL-0404", ("DST-0402-2", k), ("DRP-" + a, 1), tray=1, **d)
        cust["p2p404"].append(a)
    for row in r.splices:
        if row["method"] != "mass" and row["a_cable"].startswith("FDR-04") and not row["a_tube"].startswith("R"):
            pass
    return r, cust


def scale_route(big, rn):
    """One generated route (hub + 32 distribution closures in a tree) added to Route `big` (s10 whole network)."""
    rng = big.rng
    import math
    hub = "CL-%02d01" % rn
    ang = rng.uniform(0, 6.283)
    km = rng.uniform(3.0, 9.0)
    lat0, lon0 = big.pos["KLC"]
    big.pos[hub] = (lat0 + km * 0.009 * math.cos(ang), lon0 + km * 0.0132 * math.sin(ang))
    big.cl_model[hub] = "FOSC 450 C6"
    big.closures.append({"closure": hub, "model": "FOSC 450 C6", "kind": "hub", "lat": "%.6f" % big.pos[hub][0],
                         "lon": "%.6f" % big.pos[hub][1], "location": "handhole HH-%d" % (100 + rn)})
    fdr = "FDR-%02dA" % rn
    big.cable(fdr, "feeder", 144, 12, 12, "KLC", hub, int(km * 1000 * 1.15), "underground")
    names = ["CL-%02d%02d" % (rn, i) for i in range(2, 34)]
    parent = {}
    for i, n in enumerate(names):
        parent[n] = hub if i < 3 else names[rng.randrange(max(0, i - 4), i)]
    kids = {}
    for n in names:
        kids.setdefault(parent[n], []).append(n)
    sub = {}

    def size(n):
        sub[n] = 1 + sum(size(k) for k in kids.get(n, []))
        return sub[n]
    for k in kids[hub]:
        size(k)
    for n in names:
        p = parent[n]
        plat, plon = big.pos[p]
        a, d = rng.uniform(0, 6.283), rng.uniform(0.3, 1.4)
        big.pos[n] = (plat + d * 0.009 * math.cos(a), plon + d * 0.0132 * math.sin(a))
        model = "FOSC 450 B6" if kids.get(n) else "FOSC 450 A4"
        big.cl_model[n] = model
        big.closures.append({"closure": n, "model": model, "kind": "distribution", "lat": "%.6f" % big.pos[n][0],
                             "lon": "%.6f" % big.pos[n][1], "location": "pole %d-%03d" % (rn, rng.randrange(1, 400))})
        f = max(12, -(-sub[n] // 12) * 12)
        big.cable("DST-%s-1" % n[3:], "distribution", f, f // 12, 12, p, n, int(d * 1000 * 1.1),
                  rng.choice(["aerial", "aerial", "underground"]))
    oport = 0
    for q in range(1, 9):
        oport += 1
        big.olt.append({"port": "OLT%d 1/%d/%d" % (3 + rn // 16, rn % 16 + 1, q), "kind": "gpon", "cable": fdr,
                        "fibre": q})
        big.splitter("SP-%s-%d" % (hub[3:], q), hub, "1x4", 6)
        big.splice(hub, (fdr, q), ("SP-%s-%d" % (hub[3:], q), "IN"), date="2025-06-02", crew="A")
    outs = [("SP-%s-%d" % (hub[3:], q), k) for q in range(1, 9) for k in range(1, 5)]
    oi = 0
    for k in kids[hub]:
        cab = "DST-%s-1" % k[3:]
        for j in range(1, sub[k] + 1):
            big.splice(hub, outs[oi], (cab, j), date="2025-06-02", crew="A")
            oi += 1
    custs = []
    for n in names:
        cab_in = "DST-%s-1" % n[3:]
        sp = "SP-%s-1" % n[3:]
        big.splitter(sp, n, "1x8", 2 if big.cl_model[n] == "FOSC 450 A4" else 4)
        date = "2025-%02d-%02d" % (rng.randrange(6, 11), rng.randrange(1, 28))
        crew = rng.choice("ABC")
        big.splice(n, (cab_in, 1), (sp, "IN"), date=date, crew=crew, loss=rng.choice(["", "0.03", "0.05", "0.02"]))
        j = 2
        for k in kids.get(n, []):
            for m in range(1, sub[k] + 1):
                big.splice(n, (cab_in, j), ("DST-%s-1" % k[3:], m), date=date, crew=crew,
                           loss=rng.choice(["", "", "0.02", "0.04"]))
                j += 1
        nd = rng.randrange(3, 8)
        for leg in range(1, nd + 1):
            a = str(100000 + rn * 1000 + int(n[-2:]) * 10 + leg)
            big.customer(a, n, rng.choice([60, 90, 120, 180, 240, 320, 450]))
            big.splice(n, (sp, leg), ("DRP-" + a, 1), date=date, crew=crew, loss=rng.choice(["", "0.03", "0.05"]))
            custs.append(a)
        a = str(100000 + rn * 1000 + int(n[-2:]) * 10 + 9)
        big.customer(a, n, rng.choice([80, 150, 260]), status="ordered")
    return custs


def scale(n_routes=61):
    from netgen import Route as R
    big = R(2810)
    allc = []
    for rn in range(5, 5 + n_routes):
        allc += scale_route(big, rn)
    return big, allc
