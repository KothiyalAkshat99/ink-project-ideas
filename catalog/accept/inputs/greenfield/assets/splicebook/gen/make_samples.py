"""Write splicebook's samples/ (Teresa's osp/ folder), check_inputs/ and truth/ deterministically.

    python3 -I gen/make_samples.py --out .          (run from assets/splicebook/)

stdlib only. Truth is computed by the QA reference in gen/osp.py from the files written here, not typed by hand.
"""
import argparse
import copy
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legacy  # noqa: E402
import osp  # noqa: E402
import routes  # noqa: E402
from netgen import CO_LATLON, MODELS, wcsv  # noqa: E402

WO_HDR = ["op", "closure", "tray", "slot", "a_cable", "a_tube", "a_fibre", "b_cable", "b_tube", "b_fibre", "to_tray",
          "loss_db", "note"]

README = """Kettle Lake Telephone Co-op -- outside plant records (T. Vang)
==============================================================

What is in here
  closure_models.csv   closure types we stock, trays and splice positions per tray
  route01/             north loop (County Rd 9). Typed from the paper splice sheets, Sept-Nov 2021.
                       closures, cables, splitters, splices, OLT ports, customers.

Naming
  closures   CL-RRNN   RR = route, NN = closure on that route
  cables     FDR-RRx feeder segment, DST-<closure>-n distribution leaving <closure>, DRP-<account> drop
  splitters  SP-<closure>-n, ratio 1x4 at hubs and 1x8 in the field. Ports: IN, then legs 1..N.
  OLT ports  "OLT1 1/1/3" = OLT 1, shelf 1, slot 1, port 3 (Calix E7-2 GPON cards at the KLC central office)

Fibre colours (TIA-598 order), tubes and fibres both:
   1 BL blue    2 OR orange   3 GR green    4 BR brown    5 SL slate    6 WH white
   7 RD red     8 BK black    9 YL yellow  10 VI violet  11 RS rose    12 AQ aqua
  Fibre number in a cable = (tube - 1) x 12 + position in tube. FDR-01A GR/RD = tube 3, fibre 7 = fibre 31.
  Crews write PK (pink) for rose, GY (grey) for slate and sometimes TQ for aqua. Same colours.
  Drops are 1-fibre, I write the fibre as BL.

splices.csv: one row per fusion splice: closure, tray, slot, the two fibre ends (cable, tube, fibre),
  method, loss_db (crew's OTDR reading where they took one, blank if not), date, crew.
  A splitter end is written as the splitter id, no tube, and IN or the leg number.

Rule we have always had on paper: a fibre end is in one splice, one slot holds one splice.
"""

LOSS = """# Paper loss budget figures (engineering, rev. 2024-03). Used for every GPON circuit estimate.
# GPON downstream is 1490 nm, upstream 1310 nm. We budget both and quote the worse one.
fibre_db_per_km.1310 = 0.35
fibre_db_per_km.1490 = 0.25
fusion_splice_db = 0.10          # when the crew did not record a loss
mass_fusion_splice_db = 0.15     # ribbon mass fusion, when not recorded
connector_db = 0.30
connectors_per_circuit = 2       # OLT patch at the CO and the ONT
splitter_db.1x4 = 7.3
splitter_db.1x8 = 10.7
splitter_db.1x16 = 13.9
splitter_db.1x32 = 17.5
budget_db = 28.0                 # class B+ optics
min_margin_db = 3.0              # anything under this goes on the re-splice list
# Recorded losses: use the crew's number. A negative number is an OTDR gainer (one-direction shot),
# not a real gain: use the default for that splice instead. 0.00 recorded means measured and fine: use 0.
"""

WO_NOTE = """Crew work orders (field/)
=========================
From the spring build on, each crew writes what they did as a work order CSV, one row per action, the same
fibre notation as splices.csv. The first comment line says which crew and when.

  op         splice | cut | move_tray | note
  splice     closure, tray, slot, a_* and b_* fibre ends, loss_db, note
  cut        closure, tray, slot          (takes the splice in that slot out)
  move_tray  closure, tray, to_tray       (all splices of one tray moved to another, same slot numbers)
  note       closure, note

Crew A and crew B are ours. Crew C is the contract crew for the build season.
"""

RIBBON = """Route 04 (business park feeder), August build
==============================================
FDR-04A and FDR-04B are 288-fibre ribbon cable: 24 ribbons of 12 fibres. Ribbon numbers R01..R24.
Ribbon colours follow the same TIA-598 order; R13..R24 repeat the colours with a black stripe (BL/S = R13).
Fibre number = (ribbon - 1) x 12 + position. R13 position 1 = fibre 145.

A mass fusion splice joins two whole ribbons (12 fibres) in one position of a ribbon tray. In splices.csv it is
method = mass, tube = the ribbon (R05), fibre = ALL. Where a ribbon is broken out to single fibres the row is a
normal fusion splice with the ribbon in the tube column and the position 1..12 as the fibre.
FOSC 450 D6-R trays hold 12 mass splices each (or 12 single splices).
Crew B noted at CL-0401 that R13 and R14 were rolled at the reel end: R13 on the A side went to R14 on the B side.
"""


def put(base, rel, text):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def wo_csv(rows, comment):
    out = []
    for r in rows:
        r = dict(r)
        r.setdefault("op", "splice")
        out.append(r)
    return "# %s\n" % comment + wcsv(out, WO_HDR)


def splice_to_wo(row):
    return {"op": "splice", "closure": row["closure"], "tray": row["tray"], "slot": row["slot"],
            "a_cable": row["a_cable"], "a_tube": row["a_tube"], "a_fibre": row["a_fibre"], "b_cable": row["b_cable"],
            "b_tube": row["b_tube"], "b_fibre": row["b_fibre"], "loss_db": row["loss_db"], "note": ""}


def trace_dict(net, acct, rules=None):
    t = net.trace_up(acct)
    d = {"account": acct, "ok": t["ok"], "closures": t["closures"], "metres": t["metres"],
         "splitters": t["splitters"], "n_splices": len(t["splices"])}
    if t["ok"]:
        d["port"] = t["port"]
        d["co_fibre"] = list(t["co_fibre"])
    else:
        d["stop"] = t["stop"]
        d["stop_end"] = list(t["stop_end"])
    if rules and t["ok"]:
        d["loss"] = osp.loss_budget(net, t, rules)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    ap.add_argument("--skip-scale", action="store_true")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    S = os.path.join(out, "samples")
    for d in ("samples/osp", "truth", "check_inputs"):
        shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    O = "osp"
    truth = {}

    # ---------------- s1: models, README, route 01 ----------------
    put(S, O + "/closure_models.csv", wcsv([{"model": m[0], "trays": m[1], "slots_per_tray": m[2], "tray_type": m[3],
                                             "note": m[4]} for m in MODELS],
                                           ["model", "trays", "slots_per_tray", "tray_type", "note"]))
    put(S, O + "/README.txt", README)
    r1, m1 = routes.route01()
    for k, v in r1.write(O + "/route01").items():
        put(S, k, v)
    osp_dir = os.path.join(S, O)
    net1 = osp.load(osp_dir, osp_dir + "/route01")
    t1 = {"refused": [list(x) for x in net1.refused], "findings": [list(x) for x in net1.validate()],
          "splices_imported": len(net1.splices), "rows": len(r1.splices),
          "closures": len(net1.closures), "cables": len(net1.cables), "customers": len(net1.customers)}
    loc = [k for k, sp in net1.splices.items() if sp["closure"] == "CL-0101" and ("C", "FDR-01A", 11) in sp["a"]][0]
    t1["locate_FDR-01A_11_at_CL-0101"] = {"tray": loc[1], "slot": loc[2], "other": list(net1.splices[loc]["b"][0])}
    loc = [k for k, sp in net1.splices.items() if sp["closure"] == "CL-0101" and ("C", "FDR-01A", 17) in sp["a"]][0]
    t1["locate_FDR-01A_17_at_CL-0101"] = {"tray": loc[1], "slot": loc[2], "other": list(net1.splices[loc]["b"][0])}
    t1["splices_at"] = {c: sum(1 for sp in net1.splices.values() if sp["closure"] == c) for c in sorted(net1.closures)}
    truth["s1"] = t1

    # ---------------- s2: route 02 design lists + contractor sheets ----------------
    r2, m2 = routes.route02()
    for k, v in r2.write(O + "/route02", files=("closures", "cables", "splitters", "olt_ports", "customers")).items():
        put(S, k, v)
    sheets, planted = legacy.render(r2)
    for fn, text in sheets.items():
        put(S, O + "/legacy/contractor_2022/" + fn, text)
    net2 = osp.load(osp_dir, osp_dir + "/route02")
    imported, rejects, parked = [], [], 0
    for fn in sorted(sheets):
        rows, rej, pk = legacy.read_sheet(net2, fn, sheets[fn])
        imported += rows
        rejects += rej
        parked += pk
    for row in imported:
        net2.splices[(row["closure"], row["tray"], row["slot"])] = {
            "closure": row["closure"], "tray": row["tray"], "slot": row["slot"], "a": [row["a"]], "b": [row["b"]],
            "method": "fusion", "loss": float(row["loss"]) if row["loss"] else None, "src": ("legacy", 0)}
    per = {}
    for row in imported:
        per[row["closure"]] = per.get(row["closure"], 0) + 1
    truth["s2"] = {"imported": len(imported), "per_closure": per, "rejects": [list(x) for x in rejects],
                   "planted": [list(x) for x in planted], "parked": parked, "findings_after": net2.validate(),
                   "builder_rows": len(r2.splices),
                   "dead_after": net2.dead_accounts(),
                   "trace_41203": trace_dict(net2, "41203")}
    assert sorted((x[0], x[1]) for x in rejects) == sorted((x[0], x[1]) for x in planted), (rejects, planted)

    # ---------------- s3: editor / checkout (route01) ----------------
    put(out, "check_inputs/s3_crew_b_edit.csv", wo_csv([
        {"op": "splice", "closure": "CL-0106", "tray": 1, "slot": 4, "a_cable": "DST-0106-1", "a_tube": "BL",
         "a_fibre": "BR", "b_cable": "DST-0106-2", "b_tube": "BL", "b_fibre": "OR", "loss_db": "0.04",
         "note": "found the express in the closure, was never written down"}], "crew B, check-time edit"))
    # ---------------- s4: loss assumptions, traces ----------------
    put(S, O + "/loss_assumptions.txt", LOSS)
    rules = osp.read_rules(os.path.join(S, O, "loss_assumptions.txt"))
    t4 = {"rules": rules}
    for name, acct in (("gainer", m1["gainer_acct"]), ("far", m1["far_acct"])):
        t4[name] = trace_dict(net1, acct, rules)
    t4["gap"] = [trace_dict(net1, x) for x in m1["gap_accts"]]
    t4["down_1_1_1"] = net1.trace_down("FDR-01A", 1)
    t4["down_1_1_3"] = net1.trace_down("FDR-01A", 3)
    t4["flagged"] = sorted(a for a in net1.customers if net1.trace_up(a)["ok"] and
                           osp.loss_budget(net1, net1.trace_up(a), rules)["flag"])
    t4["all"] = {a: trace_dict(net1, a, rules) for a in sorted(net1.customers)}
    t4["route02_41203"] = trace_dict(net2, "41203", rules)
    truth["s4"] = t4
    # the gap filled by crew B's check-time edit (s3/s7 checks)
    netb = copy.deepcopy(net1)
    for op in osp.read_wo(os.path.join(out, "check_inputs/s3_crew_b_edit.csv")):
        assert netb.apply_op(op) is None
    truth["s3"] = {"gap_after_edit": [trace_dict(netb, x) for x in m1["gap_accts"]],
                   "cl0106_after": sum(1 for sp in netb.splices.values() if sp["closure"] == "CL-0106")}

    # ---------------- s5/s6: spring build ----------------
    r3, april, may, m3 = routes.route03()
    for c in r3.customers:
        c["status"] = "ordered"
    for k, v in r3.write(O + "/spring_build/design", files=("closures", "cables", "splitters", "olt_ports",
                                                            "customers")).items():
        put(S, k, v)
    put(S, O + "/field/WORK_ORDERS.txt", WO_NOTE)
    put(S, O + "/field/wo_A_2026-04-14.csv", wo_csv([splice_to_wo(x) for x in april["A"]],
                                                   "crew A, 2026-04-14 to 04-17, copy taken 2026-04-13"))
    put(S, O + "/field/wo_C_2026-04-15.csv", wo_csv([splice_to_wo(x) for x in april["C"]],
                                                   "crew C (contract), 2026-04-15 to 04-24, copy taken 2026-04-13"))
    put(S, O + "/field/wo_A_2026-05-19.csv", wo_csv(may["A"], "crew A, 2026-05-19 to 05-21, copy taken 2026-05-18"))
    put(S, O + "/field/wo_B_2026-05-20.csv", wo_csv(may["B"], "crew B, 2026-05-20 to 05-22, copy taken 2026-05-18"))
    adrop = [x for x in april["A"] if x["closure"] == "CL-0302" and x["tray"] == 3 and x["slot"] == 2][0]
    put(out, "check_inputs/s5_office_edits.csv", wo_csv([
        {"op": "splice", "closure": "CL-0301", "tray": 1, "slot": 1, "a_cable": "FDR-03A", "a_tube": "BL",
         "a_fibre": "BL", "b_cable": "SP-0301-1", "b_tube": "", "b_fibre": "IN", "loss_db": "", "note": "from photo"},
        {"op": "splice", "closure": "CL-0302", "tray": 3, "slot": 2, "a_cable": "SP-0302-1", "a_tube": "",
         "a_fibre": "5", "b_cable": adrop["b_cable"], "b_tube": "", "b_fibre": "BL", "loss_db": "",
         "note": "service ticket says leg 5"}], "office edits made while crew A was out (check-time)"))
    design = os.path.join(S, O, "spring_build/design")
    base = osp.load(osp_dir, design)
    woA = osp.read_wo(os.path.join(S, O, "field/wo_A_2026-04-14.csv"))
    woC = osp.read_wo(os.path.join(S, O, "field/wo_C_2026-04-15.csv"))
    office, apA, hdA = osp.merge(copy.deepcopy(base), base, woA, semantic=False)
    office, apC, hdC = osp.merge(office, base, woC, semantic=False)
    t5 = {"clean": {"held": hdA + hdC, "applied": len(apA) + len(apC), "findings": office.validate(),
                    "dead": office.dead_accounts(),
                    "trace": {x: trace_dict(office, x) for x in (m3["sched"]["CL-0302"][0], m3["sched"]["CL-0309"][0],
                                                                 m3["biz"])}}}
    office2 = copy.deepcopy(base)
    for op in osp.read_wo(os.path.join(out, "check_inputs/s5_office_edits.csv")):
        assert office2.apply_op(op) is None
    office2, apA2, hdA2 = osp.merge(office2, base, woA, semantic=False)
    office2, apC2, hdC2 = osp.merge(office2, base, woC, semantic=False)
    t5["office_edits"] = {"held": [(c, o["tray"], o["slot"], r) for c, o, r in hdA2 + hdC2],
                          "drop_acct": adrop["b_cable"][4:],
                          "trace_drop": trace_dict(office2, adrop["b_cable"][4:]),
                          "trace_first": trace_dict(office2, m3["sched"]["CL-0302"][0])}
    office3, ap3, hd3 = osp.merge(copy.deepcopy(office), base, woA, semantic=False)
    t5["twice"] = {"held": len(hd3), "findings": office3.validate(), "splices": len(office3.splices),
                   "splices_once": len(office.splices)}
    truth["s5"] = t5

    april_office = office
    april_office.history = []
    woA5 = osp.read_wo(os.path.join(S, O, "field/wo_A_2026-05-19.csv"))
    woB5 = osp.read_wo(os.path.join(S, O, "field/wo_B_2026-05-20.csv"))
    b6 = copy.deepcopy(april_office)
    o6, ap6a, hd6a = osp.merge(copy.deepcopy(b6), b6, woA5)
    o6, ap6b, hd6b = osp.merge(o6, b6, woB5)
    oB, apB, hdB = osp.merge(copy.deepcopy(b6), b6, woB5)
    oA, apAo, hdAo = osp.merge(copy.deepcopy(b6), b6, woA5)
    oR, apR, hdR = osp.merge(copy.deepcopy(b6), b6, woA5, semantic=False)
    oR, apR2, hdR2 = osp.merge(oR, b6, woB5, semantic=False)
    new = m3["new"]
    t6 = {"A_then_B": {"held_A": [(c, r) for c, o, r in hd6a], "held_B": [(c, o.get("tray"), o.get("slot"), r) for c, o, r in hd6b],
                       "findings": o6.validate(), "dead": o6.dead_accounts(),
                       "trace": {x: trace_dict(o6, x) for x in [m3["moved"], new["p2p_0305"], new["drop_0307"]]
                                 + new["drops_0311"] + new["drops_0312"]},
                       "not_connected": [x for x in (new["drop_0309"], new["drop_0306"])
                                         if x not in o6.connected_accounts()],
                       "cl0307_tray4": sorted(k[2] for k in o6.splices if k[0] == "CL-0307" and k[1] == 4),
                       "cl0307_tray3": sorted(k[2] for k in o6.splices if k[0] == "CL-0307" and k[1] == 3)},
          "B_alone": {"held": [(c, r) for c, o, r in hdB], "findings": oB.validate(), "dead": oB.dead_accounts(),
                      "trace": {x: trace_dict(oB, x) for x in (new["drop_0306"], new["drop_0309"])}},
          "A_alone": {"held": [(c, r) for c, o, r in hdAo], "findings": oA.validate(), "dead": oA.dead_accounts()},
          "record_level_only": {"held": len(hdR) + len(hdR2), "findings": oR.validate(), "dead": oR.dead_accounts()},
          "new": new, "moved": m3["moved"], "biz": m3["biz"]}
    truth["s6"] = t6

    # ---------------- s7/s8 check-time edits ----------------
    put(out, "check_inputs/s7_crew_b_copy.csv", wo_csv([
        {"op": "splice", "closure": "CL-0311", "tray": 2, "slot": 1, "a_cable": "SP-0311-1", "a_tube": "",
         "a_fibre": "1", "b_cable": "DRP-" + new["drops_0311"][0], "b_tube": "", "b_fibre": "BL", "loss_db": "0.03",
         "note": ""}], "crew B, check-time edit on its copy"))
    put(out, "check_inputs/s7_office_edit.csv", wo_csv([
        {"op": "note", "closure": "CL-0105", "note": "re-sealed, new gasket"},
        {"op": "cut", "closure": "CL-0103", "tray": 2, "slot": 3, "note": "duplicate row removed (fibre 14)"}],
        "office edit, check-time"))
    put(out, "check_inputs/s8_one_splice.csv", wo_csv([
        {"op": "splice", "closure": "CL-0303", "tray": 3, "slot": 5, "a_cable": "DST-0302-1", "a_tube": "OR",
         "a_fibre": "AQ", "b_cable": "DST-0303-2", "b_tube": "OR", "b_fibre": "AQ", "loss_db": "0.03",
         "note": "spare express"}], "office, one splice (check-time)"))
    netd = osp.load(osp_dir, osp_dir + "/route01", design)
    truth["s8"] = {"closures": sorted(netd.closures), "n_closures": len(netd.closures)}
    # which CL-0103 row is tray 2 slot 4?
    truth["s7"] = {"cl0103_t2s3": [list(e) for e in net1.splices[("CL-0103", 2, 3)]["a"] + net1.splices[("CL-0103", 2, 3)]["b"]],
                   "outstanding_after_A": ["B"]}

    # ---------------- s9: ribbon route 04 ----------------
    r4, c4 = routes.route04()
    for k, v in r4.write(O + "/route04").items():
        put(S, k, v)
    put(S, O + "/route04/RIBBON_NOTES.txt", RIBBON)
    net4 = osp.load(osp_dir, osp_dir + "/route04")
    t9 = {"refused": net4.refused, "findings": net4.validate(), "splices": len(net4.splices),
          "slots_used_CL-0401": len([k for k in net4.splices if k[0] == "CL-0401"]),
          "fibre_joins_CL-0401": sum(len(sp["a"]) for k, sp in net4.splices.items() if k[0] == "CL-0401")}
    t9["trace"] = {a: trace_dict(net4, a, rules) for a in c4["gpon"][:2] + c4["p2p403"][:1] + c4["p2p404"]}
    t9["cust"] = c4
    truth["s9"] = t9

    # ---------------- s10: whole network ----------------
    if not a.skip_scale:
        big, custs = routes.scale()
        files = big.write(O + "/network_2026")
        files[O + "/network_2026/sites.csv"] = "site,kind,lat,lon\nKLC,central office,%.6f,%.6f\n" % CO_LATLON
        # three splices the office has not typed yet (records gaps)
        lines = files[O + "/network_2026/splices.csv"].splitlines(keepends=True)
        drop_idx = [i for i, ln in enumerate(lines) if ",SP-" in ln and ",DRP-" in ln]
        gone = [drop_idx[len(drop_idx) // 7], drop_idx[len(drop_idx) // 2], drop_idx[5 * len(drop_idx) // 6]]
        gaps = []
        for i in gone:
            gaps.append(lines[i].split(",")[0])
        # remove the splitter IN splice of the closures instead: leaves its customers connected but dead
        in_idx = {}
        for i, ln in enumerate(lines):
            p = ln.rstrip("\n").split(",")
            if len(p) > 8 and p[0] in gaps and p[6].startswith("SP-") and p[8] == "IN" and p[0] not in in_idx:
                in_idx[p[0]] = i
        lines = [ln for i, ln in enumerate(lines) if i not in set(in_idx.values())]
        files[O + "/network_2026/splices.csv"] = "".join(lines)
        for k, v in files.items():
            put(S, k, v)
        netS = osp.load(osp_dir, osp_dir + "/network_2026")
        accts = sorted(netS.customers)
        dead = netS.dead_accounts()
        sample = [accts[i] for i in (17, 2111, 5003, 8100)]
        connset = set(netS.connected_accounts()) - set(dead)
        many = [x for x in accts if x in connset][::97][:100]
        put(out, "check_inputs/s10_accounts_100.txt", "\n".join(many) + "\n")
        # check-time changeset: disconnect one account, connect one ordered account
        conn = netS.connected_accounts()
        live = [x for x in conn if x not in dead]
        disc = live[3001]
        dk = [k for k, sp in netS.splices.items() if sp["closure"] == netS.customers[disc]["closure"]
              and ("C", "DRP-" + disc, 1) in sp["a"] + sp["b"]][0]
        ordered = [x for x, c in sorted(netS.customers.items()) if c["status"] == "ordered"
                   and c["closure"] not in [netS.customers[d]["closure"] for d in dead]]
        newc = ordered[40]
        ncl = netS.customers[newc]["closure"]
        spl = "SP-%s-1" % ncl[3:]
        used = {e[2] for (cl, e) in netS.ends_at() if cl == ncl and e[0] == "S" and e[1] == spl}
        leg = min(set(range(1, 9)) - used)
        tray_slots = {k[1:3] for k in netS.splices if k[0] == ncl}
        cap = netS.closures[ncl]
        free = [(t, s) for t in range(1, cap["trays"] + 1) for s in range(1, cap["slots"] + 1) if (t, s) not in tray_slots][0]
        put(out, "check_inputs/s10_changeset_ops.csv", wo_csv([
            {"op": "cut", "closure": dk[0], "tray": dk[1], "slot": dk[2], "note": "customer cancelled, drop removed"},
            {"op": "splice", "closure": ncl, "tray": free[0], "slot": free[1], "a_cable": spl, "a_tube": "",
             "a_fibre": str(leg), "b_cable": "DRP-" + newc, "b_tube": "", "b_fibre": "BL", "loss_db": "0.04",
             "note": "new connect"}], "crew A, check-time changeset on the whole network"))
        netS2 = copy.deepcopy(netS)
        for op in osp.read_wo(os.path.join(out, "check_inputs/s10_changeset_ops.csv")):
            assert netS2.apply_op(op) is None
        n_lines = sum(1 for c in netS.cables.values() if c["kind"] != "drop")
        t10 = {"closures": len(netS.closures), "cables_non_drop": n_lines, "drops": len(netS.cables) - n_lines,
               "customers": len(accts), "connected": len(conn), "splices": len(netS.splices),
               "fibres_in_cable": sum(c["fibres"] for c in netS.cables.values()),
               "dead": dead, "dead_closures": sorted(in_idx),
               "sample": {x: trace_dict(netS, x, rules) for x in sample},
               "disconnect": disc, "disconnect_before": trace_dict(netS, disc), "connect": newc, "connect_trace": trace_dict(netS2, newc),
               "disconnect_trace_after": netS2.trace_up(disc)["ok"] if disc in netS2.connected_accounts() else "not connected",
               "many_first": trace_dict(netS, many[0]), "many_last": trace_dict(netS, many[-1]),
               "closure_point": {"CL-0517": [netS.closures["CL-0517"]["lat"], netS.closures["CL-0517"]["lon"]]},
               "findings": netS.validate()}
        truth["s10"] = t10

    for k, v in truth.items():
        put(out, "truth/%s.json" % k, json.dumps(v, indent=1, sort_keys=True, default=list) + "\n")
    print("ok", {k: (len(json.dumps(v, default=list))) for k, v in truth.items()})


if __name__ == "__main__":
    main()
