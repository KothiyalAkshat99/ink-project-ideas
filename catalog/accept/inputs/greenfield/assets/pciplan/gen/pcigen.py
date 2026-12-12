"""pciplan assets: venues, CM exports (modelled on 3GPP bulk CM XML, TS 32.615), inventories, handover statistics,
macro border lists, the full network for s8-s10, and the truth computed with pcicore's stated rules.

python3 -I gen/pcigen.py --out samples --truth truth --check-inputs check_inputs   # committed files
python3 -I gen/pcigen.py --only-bulk --out samples                                 # the s8 network export
"""
import argparse
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import pcicore as P  # noqa: E402
from pcicore import Cell, Net  # noqa: E402

DC = "DC=nh-ops.example"
NS = ('xmlns="http://www.3gpp.org/ftp/specs/archive/32_series/32.615#configData" '
      'xmlns:xn="http://www.3gpp.org/ftp/specs/archive/32_series/32.625#genericNrm" '
      'xmlns:en="http://www.3gpp.org/ftp/specs/archive/32_series/32.765#eutranNrm" '
      'xmlns:nr="urn:3gpp:sa5:_3gpp-nr-nrm-nrcelldu"')
INV_HDR = ["cell_id", "venue", "tech", "floor", "x_m", "y_m", "azimuth_deg", "carrier", "border", "vendor"]


# ------------------------------------------------------------------ venue geometry
def make_cells(code, w, h, floors, per_floor, rnd, tech="LTE", carrier=1300, vendor="Altara", prefix=None,
               start=1, ring=False, border_frac=0.15):
    cells = []
    k = start
    for f in floors:
        n = per_floor if isinstance(per_floor, int) else per_floor[f]
        cols = max(1, round(math.sqrt(n * w / h)))
        rows = math.ceil(n / cols)
        pts = []
        for i in range(n):
            if ring:
                a = 2 * math.pi * (i + 0.5 * (f % 2)) / n
                rx, ry = w / 2 - 12 - 4 * f, h / 2 - 12 - 4 * f
                x, y = w / 2 + rx * math.cos(a), h / 2 + ry * math.sin(a)
                az = (math.degrees(math.atan2(h / 2 - y, w / 2 - x)) + 360) % 360
            else:
                cx, cy = i % cols, i // cols
                x = (cx + 0.5) * w / cols + rnd.uniform(-4, 4)
                y = (cy + 0.5) * h / rows + rnd.uniform(-4, 4)
                az = rnd.choice([0, 90, 180, 270])
            pts.append((round(x, 1), round(y, 1), round(az)))
        for x, y, az in pts:
            edge = min(x, y, w - x, h - y) < 0.12 * min(w, h)
            tag = prefix or ("L" if tech == "LTE" else "N")
            cells.append(Cell(id=f"{code}-{tag}-{k:03d}", venue=code, tech=tech, floor=f, x=x, y=y, az=az,
                              carrier=carrier, pci=None, border="yes" if edge and rnd.random() < border_frac * 4 else "no",
                              vendor=vendor, site=f"{code}-SC{k:03d}", local=1))
            k += 1
    return cells


def relations(cells, rnd, k_same=6, r_same=70.0, k_adj=2, r_adj=40.0, k_if=2, r_if=60.0):
    """configured neighbour relations, as an OSS's ANR + planners leave them: mostly mutual"""
    rels = set()
    by = defaultdict(list)
    for c in cells:
        by[c.venue].append(c)
    for grp in by.values():
        for c in grp:
            same = sorted((P.hdist(c, o), o.id) for o in grp if o is not c and o.key() == c.key() and o.floor == c.floor
                          and P.hdist(c, o) <= r_same)[:k_same]
            adj = sorted((P.hdist(c, o), o.id) for o in grp if o.key() == c.key() and abs(o.floor - c.floor) == 1
                         and P.hdist(c, o) <= r_adj)[:k_adj]
            other = sorted((P.hdist(c, o), o.id) for o in grp if o.key() != c.key() and P.hdist(c, o) <= r_if)[:k_if]
            for _, o in same + adj + other:
                rels.add((c.id, o))
                if rnd.random() < 0.9:
                    rels.add((o, c.id))
    return rels


def fast_plan(net, nb, ids, rng, rnd, avoid=frozenset()):
    """plan without hard conflicts: avoid PCIs of neighbours and second neighbours, random among the free ones,
    preferring PCIs that are also free of mod-3 with direct neighbours"""
    C = net.cells
    for cid in ids:
        near = nb.get(cid, set())
        two = set(near)
        for b in near:
            two |= nb.get(b, set())
        two.discard(cid)
        used = {C[b].pci for b in two if C[b].pci is not None}
        m3 = {C[b].pci % 3 for b in near if C[b].pci is not None}
        free = [p for p in range(rng[0], rng[1] + 1) if p not in used and p not in avoid]
        good = [p for p in free if p % 3 not in m3] or free
        C[cid].pci = rnd.choice(good)


# ------------------------------------------------------------------ writers
def dn(c):
    fn = "ENBFunction=1,EUtranCellFDD" if c.tech == "LTE" else "GNBDUFunction=1,NRCellDU"
    return f"{DC},SubNetwork={c.venue},MeContext={c.site},ManagedElement=1,{fn}={c.id}"


def cm_xml(cells, rels, stamp, vendor):
    out = ['<?xml version="1.0" encoding="UTF-8"?>', f"<bulkCmConfigDataFile {NS}>",
           f'  <fileHeader fileFormatVersion="32.615 V9.2" vendorName="{vendor}"/>', f'  <configData dnPrefix="{DC}">']
    C = {c.id: c for c in cells}
    rel_by = defaultdict(list)
    for s, d in sorted(rels):
        rel_by[s].append(d)
    by_v = defaultdict(list)
    for c in cells:
        by_v[c.venue].append(c)
    for v in sorted(by_v):
        out.append(f'    <xn:SubNetwork id="{v}">')
        for c in sorted(by_v[v], key=lambda c: c.id):
            out.append(f'      <xn:MeContext id="{c.site}">')
            out.append('        <xn:ManagedElement id="1">')
            if c.tech == "LTE":
                out.append('          <en:ENBFunction id="1">')
                out.append(f'            <en:EUtranCellFDD id="{c.id}">')
                out.append(f"              <en:attributes><en:cellLocalId>{c.local}</en:cellLocalId><en:pci>{c.pci}</en:pci>"
                           f"<en:earfcnDl>{c.carrier}</en:earfcnDl><en:tac>{4000 + int(v[-2:])}</en:tac></en:attributes>")
                for i, d in enumerate(rel_by.get(c.id, []), 1):
                    if d not in C:
                        continue
                    if C[d].tech != "LTE":
                        continue
                    out.append(f'              <en:EUtranRelation id="{i}"><en:attributes><en:adjacentCell>{dn(C[d])}'
                               f"</en:adjacentCell></en:attributes></en:EUtranRelation>")
                out.append("            </en:EUtranCellFDD>")
                out.append("          </en:ENBFunction>")
            else:
                out.append('          <nr:GNBDUFunction id="1">')
                out.append(f'            <nr:NRCellDU id="{c.id}">')
                out.append(f"              <nr:attributes><nr:cellLocalId>{c.local}</nr:cellLocalId><nr:nRPCI>{c.pci}</nr:nRPCI>"
                           f"<nr:ssbFrequency>{c.carrier}</nr:ssbFrequency></nr:attributes>")
                for i, d in enumerate(rel_by.get(c.id, []), 1):
                    if d not in C or C[d].tech != "NR":
                        continue
                    out.append(f'              <nr:NRCellRelation id="{i}"><nr:attributes><nr:adjacentNRCellRef>{dn(C[d])}'
                               f"</nr:adjacentNRCellRef></nr:attributes></nr:NRCellRelation>")
                out.append("            </nr:NRCellDU>")
                out.append("          </nr:GNBDUFunction>")
            out.append("        </xn:ManagedElement>")
            out.append("      </xn:MeContext>")
        out.append("    </xn:SubNetwork>")
    out += ["  </configData>", f'  <fileFooter dateTime="{stamp}"/>', "</bulkCmConfigDataFile>", ""]
    return "\n".join(out)


def inv_rows(cells):
    return [dict(cell_id=c.id, venue=c.venue, tech=c.tech, floor=c.floor, x_m=f"{c.x:.1f}", y_m=f"{c.y:.1f}",
                 azimuth_deg=c.az, carrier=c.carrier, border=c.border, vendor=c.vendor) for c in sorted(cells, key=lambda c: c.id)]


def lte_only_rels(rels, C):
    return {(s, d) for s, d in rels if C[s].tech == C[d].tech}


def conf_rows(rows):
    return [dict(cell_a=a, cell_b=b, type=t) for a, b, t in rows]


# ------------------------------------------------------------------ scenario
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--only-bulk", action="store_true")
    a = ap.parse_args()
    out, tr, ck = Path(a.out), Path(a.truth), Path(a.check_inputs)
    if a.only_bulk:
        network(out, None, {}, write_xml=True)
        return
    for d in ("cm", "inventory", "planning", "macro", "vendor_cli", "stats", "field", "notes", "macro/quarterly"):
        (out / d).mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    ck.mkdir(parents=True, exist_ok=True)
    checks = {}

    # ---------------- ARN01 arena (s1-s3)
    rnd = random.Random(3101)
    arn = make_cells("ARN01", 180, 140, [0, 1, 2, 3], 20, rnd)
    vip = make_cells("ARN01", 120, 40, [2, 3], 8, rnd, carrier=3050, start=81)
    for c in vip:
        c.x, c.y = round(c.x + 30, 1), round(c.y + 50, 1)
        c.border = "no"
    arn += vip
    rels = relations(arn, rnd)
    net = Net(arn, rels)
    nbvn = net.neighbours(vn=True)
    order = sorted(net.cells)
    rnd.shuffle(order)
    fast_plan(net, nbvn, order, P.LTE_RANGE, rnd)
    nb = net.neighbours()
    C = net.cells
    # plant: two collisions and three confusions on configured relations, an inter-frequency same-PCI pair
    pairs = sorted({tuple(sorted((s, d))) for s, d in rels if C[s].key() == C[d].key()})
    for s, d in rnd.sample(pairs, 2):
        C[d].pci = C[s].pci
    hubs = [x for x in sorted(nb) if len(nb[x]) >= 4 and C[x].carrier == 1300]
    for hub in rnd.sample(hubs, 3):
        bs = sorted(b for b in nb[hub])
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                if bs[j] not in nb[bs[i]]:
                    C[bs[j]].pci = C[bs[i]].pci
                    break
            else:
                continue
            break
    ifr = [(s, d) for s, d in sorted(rels) if C[s].carrier != C[d].carrier][0]
    C[ifr[1]].pci = C[ifr[0]].pci
    for cid in rnd.sample(sorted(C), 6):  # a few hand retunes over the years
        if C[cid].carrier == 1300:
            C[cid].pci = rnd.randint(*P.LTE_RANGE)
    (out / "cm/ARN01_bulkcm_2027-02-14.xml").write_text(cm_xml(arn, rels, "2027-02-14T03:00:00Z", "Altara"))
    P.write_csv(out / "inventory/ARN01_cells.csv", inv_rows(arn), INV_HDR)
    r1 = P.conflicts(net, nb)
    P.write_csv(tr / "s1_conflicts_ARN01.csv", conf_rows(r1), ["cell_a", "cell_b", "type"])
    checks["s1"] = dict(totals=P.totals(r1), cells=len(arn), relations=len(rels), interfreq_same_pci=list(ifr))
    # ---------------- s2: expansion, ranges, macro border, virtual neighbours
    exp = make_cells("ARN01", 180, 140, [4], 24, rnd, vendor="Brevik", start=97)
    for c in exp:
        c.site = f"ARN01-BX{int(c.id[-3:]):03d}"
    P.write_csv(out / "inventory/ARN01_expansion_cells.csv",
                [dict(r, pci="") for r in inv_rows(exp)], INV_HDR)
    border = sorted(rnd.sample(range(252, 504), 9) + rnd.sample(range(0, 252), 5))
    (out / "macro/ARN01_border_pcis.csv").write_text(
        "operator,earfcn,pci\n" + "".join(f"{['MNO-A', 'MNO-B', 'MNO-C'][i % 3]},1300,{p}\n" for i, p in enumerate(border)))
    (out / "planning/venues.csv").write_text(
        "venue,name,kind,lte_pci_range,nr_pci_range\nARN01,Harbourside Arena,arena,252-503,504-1007\n"
        "CMP02,Riverside Office Campus,campus,252-503,504-1007\nSTD03,Ravensmoor Stadium,stadium,252-503,504-1007\n")
    rvn = P.conflicts(net, nbvn)
    P.write_csv(tr / "s2_conflicts_ARN01_vn.csv", conf_rows(rvn), ["cell_a", "cell_b", "type"])
    checks["s2"] = dict(totals_vn=P.totals(rvn), border_1300=[p for p in border if p >= 252],
                        new_cells=[c.id for c in exp])
    # feasibility: greedy for the 24 new cells under VN, existing unchanged
    net2 = Net(arn + [Cell(**{s: getattr(c, s) for s in Cell.__slots__}) for c in exp], rels)
    nb2 = net2.neighbours(vn=True)
    fast_plan(net2, nb2, [c.id for c in exp], P.LTE_RANGE, random.Random(1), avoid=set(border))
    t2 = P.totals(P.conflicts(net2, nb2))
    assert t2["hard"] == checks["s2"]["totals_vn"]["hard"], (t2, checks["s2"])
    # ---------------- s3: retune list + vendor syntaxes
    re_old = [c for c in sorted(arn, key=lambda c: c.id) if c.carrier == 1300][5:8]
    re_new = exp[3:6]
    used = {c.pci for c in arn}
    freepcis = [p for p in range(300, 504) if p not in used and p not in border]
    ret = [(c.id, freepcis[i * 7], "confusion seen at gate 4" if i < 3 else "level 4 drive test") for i, c in enumerate(re_old + re_new)]
    (out / "planning/retune_ARN01_2027-03-20.csv").write_text(
        "cell_id,new_pci,reason\n" + "".join(f"{c},{p},{r}\n" for c, p, r in ret))
    Cx = {c.id: c for c in arn + exp}
    lines = []
    for cid, p, _ in ret:
        c = Cx[cid]
        if c.vendor == "Altara":
            lines += [f"set ManagedElement=1,ENodeBFunction=1,EUtranCellFDD={cid} physicalLayerCellIdGroup {p // 3}",
                      f"set ManagedElement=1,ENodeBFunction=1,EUtranCellFDD={cid} physicalLayerSubCellId {p % 3}"]
        else:
            lines += [f'BLK CELL:CELLNAME="{cid}";', f'MOD CELL:CELLNAME="{cid}",PCI={p};', f'UBL CELL:CELLNAME="{cid}";']
    (tr / "s3_change_orders.txt").write_text("\n".join(lines) + "\n")
    (out / "vendor_cli/altara_cli_notes.txt").write_text(ALTARA)
    (out / "vendor_cli/brevik_mml_notes.txt").write_text(BREVIK)
    checks["s3"] = dict(retunes=len(ret), altara_cells=[c for c, _, _ in ret if Cx[c].vendor == "Altara"])
    # ---------------- CMP02 campus with NR (s4)
    rnd = random.Random(3104)
    lte = make_cells("CMP02", 240, 90, [0, 1, 2], 12, rnd, vendor="Altara")
    nra = make_cells("CMP02", 240, 90, [0, 1, 2], 14, rnd, tech="NR", carrier=632256, vendor="Altara")
    nrb = make_cells("CMP02", 100, 60, [1, 2], 9, rnd, tech="NR", carrier=643296, vendor="Altara", start=43)
    for c in nrb:
        c.x, c.y = round(c.x + 70, 1), round(c.y + 15, 1)
    cmp_cells = lte + nra + nrb
    for c in nra + nrb:
        c.site = f"CMP02-GN{int(c.id[-3:]):03d}"
    rels4 = relations(cmp_cells, rnd)
    rels4 = lte_only_rels(rels4, {c.id: c for c in cmp_cells}) | {(s, d) for s, d in rels4 if False}
    # NR inter-SSB relations exist (ANR adds them): same tech, different SSB
    net4 = Net(cmp_cells, rels4)
    C4 = net4.cells
    nb4 = net4.neighbours(vn=True)
    ids = sorted(C4)
    rnd.shuffle(ids)
    for cid in ids:
        rngx = P.LTE_RANGE if C4[cid].tech == "LTE" else P.NR_RANGE
        fast_plan(net4, nb4, [cid], rngx, rnd)
    nb4c = net4.neighbours()
    nrpairs = sorted({tuple(sorted((s, d))) for s, d in rels4 if C4[s].tech == "NR" and C4[s].carrier == C4[d].carrier})
    for s, d in rnd.sample(nrpairs, 2):
        C4[d].pci = C4[s].pci
    xs = sorted({tuple(sorted((s, d))) for s, d in rels4 if C4[s].tech == "NR" and C4[s].carrier != C4[d].carrier})
    for s, d in xs[:3]:
        C4[d].pci = C4[s].pci            # same PCI on different SSB frequencies: not a conflict
    l_n = [(c, n) for c in lte for n in nra if P.hdist(c, n) < 10][:2]
    for c, n in l_n:
        n.pci = c.pci + 504 if c.pci + 504 <= 1007 else n.pci  # LTE/NR numerically related but different tech
    for c in rnd.sample(nra, 4):
        c.pci = rnd.randint(*P.NR_RANGE)
    (out / "cm/CMP02_bulkcm_2027-04-02.xml").write_text(cm_xml(cmp_cells, rels4, "2027-04-02T03:00:00Z", "Altara"))
    P.write_csv(out / "inventory/CMP02_cells.csv", inv_rows(cmp_cells), INV_HDR)
    r4 = P.conflicts(net4, nb4c)
    P.write_csv(tr / "s4_conflicts_CMP02.csv", conf_rows(r4), ["cell_a", "cell_b", "type"])
    r4n = [r for r in r4 if C4[r[0]].tech == "NR"]
    checks["s4"] = dict(totals=P.totals(r4), totals_nr=P.totals(r4n), nr_cross_ssb_same_pci=[list(x) for x in xs[:3]],
                        totals_vn=P.totals(P.conflicts(net4, nb4)))
    # ---------------- STD03 stadium (s5-s7, s9)
    std, rel5, net5, meas, phantom = stadium(out, tr, checks)
    # ---------------- network (s8, s10)
    network(out, tr, checks, write_xml=False)
    (out / "notes/README_planning_share.txt").write_text(README)
    (tr / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")


def stadium(out, tr, checks):
    rnd = random.Random(3105)
    W, H = 320.0, 260.0
    bowl = make_cells("STD03", W, H, [2, 3, 4], 24, rnd, ring=True, border_frac=0.0)
    conc = make_cells("STD03", W, H, [0, 1], 34, rnd, start=73)
    for c in conc:  # concourses: a ring band 40-70 m in from the outer wall
        ang = math.atan2(c.y - H / 2, c.x - W / 2)
        c.x = round(W / 2 + (W / 2 - 30) * math.cos(ang) + rnd.uniform(-6, 6), 1)
        c.y = round(H / 2 + (H / 2 - 30) * math.sin(ang) + rnd.uniform(-6, 6), 1)
        c.border = "yes" if rnd.random() < 0.3 else "no"
    cells = bowl + conc
    for c in cells:
        c.vendor = "Altara"
    rels = relations(cells, rnd, k_same=5, r_same=60.0)
    net = Net(cells, rels)
    C = net.cells
    nbvn = net.neighbours(vn=True)
    ids = sorted(C)
    rnd.shuffle(ids)
    fast_plan(net, nbvn, ids, P.LTE_RANGE, rnd)
    # handover statistics: configured pairs, plus cross-bowl line-of-sight pairs (> 150 m apart, other tiers)
    meas = {}
    for s, d in sorted(rels):
        if C[s].key() == C[d].key():
            meas[(s, d)] = rnd.randint(180, 2600)
    across = [(a.id, b.id) for a in bowl for b in bowl if a.id < b.id and a.floor != b.floor and P.hdist(a, b) > 190]
    los = rnd.sample(across, 14)
    for s, d in los:
        meas[(s, d)] = rnd.randint(140, 900)
        meas[(d, s)] = rnd.randint(100, 700)
    noise = rnd.sample([(a.id, b.id) for a in cells for b in cells if a is not b and P.hdist(a, b) < 120], 40)
    for s, d in noise:
        meas.setdefault((s, d), rnd.randint(3, 60))
    # planted: two measured collisions, two measured confusions (across the bowl, invisible to configured and VN)
    nb_cfg = net.neighbours()
    for s, d in los[:2]:
        C[d].pci = C[s].pci
    for s, d in los[2:4]:
        hub = C[s]
        others = sorted(nb_cfg[s])
        C[d].pci = C[others[0]].pci if others[0] != d else C[others[1]].pci
    # phantom VN-only collisions: concourse cell vs bowl cell within 150 m on other floors, never measured
    cand = [(a.id, b.id) for a in conc for b in bowl if P.hdist(a, b) <= 140 and (a.id, b.id) not in meas
            and (b.id, a.id) not in meas and b.id not in nb_cfg.get(a.id, set())]
    phantom = []
    for s, d in rnd.sample(cand, 30):
        if len(phantom) == 4:
            break
        if any(x in (s, d) for p in phantom for x in p) or any(x in (s, d) for p in los[:4] for x in p):
            continue
        C[s].pci = C[d].pci
        phantom.append((s, d))
    ho_rows = []
    start = "2027-05-08"
    for (s, d), n in sorted(meas.items()):
        f = max(0, round(n * (0.31 if (s, d) in los[:4] or (d, s) in los[:4] else rnd.uniform(0.002, 0.02))))
        ho_rows.append(dict(period_start=start, period_end="2027-05-28", source_cell=s, target_cell=d, ho_attempts=n,
                            ho_failures=f))
    P.write_csv(out / "stats/STD03_ho_2027-05-08_to_05-28.csv", ho_rows,
                ["period_start", "period_end", "source_cell", "target_cell", "ho_attempts", "ho_failures"])
    (out / "cm/STD03_bulkcm_2027-05-06.xml").write_text(cm_xml(cells, rels, "2027-05-06T03:00:00Z", "Altara"))
    P.write_csv(out / "inventory/STD03_cells.csv", inv_rows(cells), INV_HDR)
    (out / "field/STD03_golive_report.txt").write_text(GOLIVE)
    mrel = [(s, d) for (s, d), n in meas.items() if n >= P.HO_MIN]
    # s5 truth: VN on (the s2 rule still in place), configured + measured
    nb5 = net.neighbours(vn=True, measured=mrel)
    r5 = P.conflicts(net, nb5)
    r5_cfg_vn = P.conflicts(net, net.neighbours(vn=True))
    P.write_csv(tr / "s5_conflicts_STD03.csv", conf_rows(r5), ["cell_a", "cell_b", "type"])
    hard5 = [r for r in r5 if r[2] in ("collision", "confusion")]
    hard_cfg = {r for r in r5_cfg_vn if r[2] in ("collision", "confusion")}
    new_hard = [r for r in hard5 if r not in hard_cfg]
    P.write_csv(tr / "s5_measured_only_hard.csv", conf_rows(new_hard), ["cell_a", "cell_b", "type"])
    P.write_csv(tr / "s5_hard_STD03.csv", conf_rows(hard5), ["cell_a", "cell_b", "type"])
    checks["s5"] = dict(totals=P.totals(r5), totals_without_stats=P.totals(r5_cfg_vn), measured_pairs=len(mrel),
                        measured_only_hard=len(new_hard), los=[list(x) for x in los[:4]], phantom=[list(p) for p in phantom])
    # after the s9 removal of virtual neighbours the same requests answer as without them (regression answers)
    r5n = P.conflicts(net, net.neighbours(vn=False, measured=mrel))
    hard5n = {r for r in r5n if r[2] in ("collision", "confusion")}
    post_vn = dict(s2_totals=checks["s1"]["totals"], s5_totals=P.totals(r5n),
                   s5_without_stats=P.totals(P.conflicts(net, net.neighbours(vn=False))),
                   s5_hard_in_both=sorted([list(r) for r in hard5 if r in hard5n]))
    # ---------------- s6: optimisation with a budget and locked cells
    hard_cells = sorted({x for r in hard5 for x in r[:2]})
    locked = sorted({r[0] for r in hard5[:3]} | set(rnd.sample(sorted(C), 5)))
    (out / "planning/STD03_locked_cells.txt").write_text(
        "# cells the broadcast compound and the press box depend on: do not retune during the season\n"
        + "".join(f"{x}\n" for x in locked))
    import copy
    net6 = copy.deepcopy(net)
    changes = repair(net6, nb5, locked, budget=12)
    t6 = P.totals(P.conflicts(net6, nb5))
    assert t6["hard"] == 0 and len(changes) <= 12, (t6, changes)
    checks["s6"] = dict(initial=P.totals(r5), reference_changes=len(changes), reference_after=t6, locked=locked,
                        hard_cells=hard_cells)
    # ---------------- s7: what-ifs
    rnd7 = random.Random(3107)
    ext = make_cells("STD03", W, H, [1], 20, rnd7, start=200, border_frac=0.0)
    for c in ext:
        ang = math.atan2(c.y - H / 2, c.x - W / 2)
        c.x = round(W / 2 + (W / 2 - 55) * math.cos(ang), 1)
        c.y = round(H / 2 + (H / 2 - 55) * math.sin(ang), 1)
        c.vendor = "Altara"
    P.write_csv(out / "inventory/STD03_extension_cells.csv", [dict(r, pci="") for r in inv_rows(ext)], INV_HDR)
    bcells = sorted(c.id for c in cells if c.border == "yes")
    newb = sorted({C[x].pci for x in bcells[:5]} | set(rnd7.sample(range(252, 504), 7)))
    (out / "macro/STD03_border_pcis_2027-07.csv").write_text(
        "operator,earfcn,pci\n" + "".join(f"{['MNO-A', 'MNO-B', 'MNO-C'][i % 3]},1300,{p}\n" for i, p in enumerate(newb)))
    # feasibility: the 20 extension cells fit without a new hard conflict, existing cells unchanged
    net7e = Net(list(copy.deepcopy(net).cells.values()) + copy.deepcopy(ext), rels)
    nb7e = net7e.neighbours(vn=True, measured=mrel)
    fast_plan(net7e, nb7e, [c.id for c in ext], P.LTE_RANGE, random.Random(2))
    ext_ids = {c.id for c in ext}
    hard7 = [r for r in P.conflicts(net7e, nb7e) if r[2] in ("collision", "confusion")]
    assert not [r for r in hard7 if r[0] in ext_ids or r[1] in ext_ids]
    clash = [dict(cell_id=x, pci=C[x].pci) for x in bcells if C[x].pci in newb]
    P.write_csv(tr / "s7_border_clash_STD03.csv", clash, ["cell_id", "pci"])
    gone = sorted(hard_cells)[0]
    net7 = copy.deepcopy(net)
    del net7.cells[gone]
    nb7 = net7.neighbours(vn=True, measured=mrel)
    t7 = P.totals(P.conflicts(net7, nb7))
    t7n = P.totals(P.conflicts(net7, net7.neighbours(vn=False, measured=mrel)))
    checks["s7"] = dict(removed=gone, totals_after_removal=t7, border_clash=len(clash), new_border=newb)
    post_vn["s7_totals_after_removal"] = t7n
    checks["post_vn_removal"] = post_vn
    # ---------------- s9: three months of measurements; virtual neighbours removed
    rnd9 = random.Random(3109)
    q2 = []
    for (s, d), n in sorted(meas.items()):
        q2.append(dict(month="2027-06", source_cell=s, target_cell=d, ho_attempts=n * 4 // 3 if n >= 60 else n,
                       ho_failures=(n * 4 // 3) // 150 if n >= 60 else 0))
    for m in ("2027-07", "2027-08"):
        for (s, d), n in sorted(meas.items()):
            if n >= 60:
                att = max(100, n + rnd9.randint(-50, 50))
                q2.append(dict(month=m, source_cell=s, target_cell=d, ho_attempts=att, ho_failures=att // 160))
    P.write_csv(out / "stats/STD03_ho_2027-06_to_08.csv", q2, ["month", "source_cell", "target_cell", "ho_attempts",
                                                                "ho_failures"])
    m9 = {}
    for r in q2:
        m9[(r["source_cell"], r["target_cell"])] = m9.get((r["source_cell"], r["target_cell"]), 0) + r["ho_attempts"]
    mrel9 = [k for k, v in m9.items() if v >= P.HO_MIN]
    nb9 = net.neighbours(vn=False, measured=mrel9)
    r9 = P.conflicts(net, nb9)
    P.write_csv(tr / "s9_conflicts_STD03.csv", conf_rows(r9), ["cell_a", "cell_b", "type"])
    r9vn = P.conflicts(net, net.neighbours(vn=True, measured=mrel9))
    vn_only = sorted(set(r for r in r9vn if r[2] in ("collision", "confusion")) - set(r9))
    P.write_csv(tr / "s9_vn_only_hard.csv", conf_rows(vn_only), ["cell_a", "cell_b", "type"])
    (out / "notes/virtual_neighbour_review_2027-09.txt").write_text(VNMEMO.format(n=len(vn_only)))
    checks["s9"] = dict(totals=P.totals(r9), totals_with_vn=P.totals(r9vn), vn_only_hard=len(vn_only))
    return cells, rels, net, meas, phantom


def repair(net, nb, locked, budget):
    """reference repair: change the non-locked cell of each hard conflict to its cheapest PCI"""
    C = net.cells
    changes = []
    for _ in range(budget):
        rows = [r for r in P.conflicts(net, nb) if r[2] in ("collision", "confusion")]
        if not rows:
            break
        a, b, _ = rows[0]
        cid = b if b not in locked else a
        if cid in locked:
            raise SystemExit(f"both locked {a} {b}")
        best = min(range(P.LTE_RANGE[0], P.LTE_RANGE[1] + 1), key=lambda p: (P.cell_cost(net, nb, cid, p), p))
        C[cid].pci = best
        changes.append(cid)
    return changes


VENUE_KINDS = [("arena", 160, 130, 4, 14), ("campus", 260, 100, 3, 12), ("metro", 220, 40, 2, 10),
               ("mall", 200, 160, 3, 16), ("hospital", 180, 120, 5, 10)]


def network(out, tr, checks, write_xml):
    rnd = random.Random(3108)
    cells, rels = [], set()
    venues = []
    for v in range(1, 61):
        code = f"V{v:03d}"
        if v == 7:
            code = "AIR07"
            vc = make_cells(code, 1200, 300, [0, 1], 250, rnd, vendor="Brevik")
            kind = "airport"
        else:
            kind, w, h, nf, per = VENUE_KINDS[v % len(VENUE_KINDS)]
            per = per + rnd.randint(-2, 3)
            vc = make_cells(code, w, h, list(range(nf)), per, rnd, vendor=rnd.choice(["Altara", "Brevik"]))
        venues.append((code, kind))
        cells += vc
    target = 4000 - len(cells)
    # top up the largest kinds to 4,000 cells
    k = 0
    while target > 0:
        code = venues[k % 60][0]
        if code != "AIR07":
            same = [c for c in cells if c.venue == code]
            n0 = max(int(c.id[-3:]) for c in same) + 1
            c0 = same[-1]
            nc = Cell(**{s: getattr(c0, s) for s in Cell.__slots__})
            nc.id, nc.site = f"{code}-L-{n0:03d}", f"{code}-SC{n0:03d}"
            nc.x, nc.y = round(c0.x + rnd.uniform(-15, 15), 1), round(c0.y + rnd.uniform(-15, 15), 1)
            cells.append(nc)
            target -= 1
        k += 1
    rels = relations(cells, rnd, k_same=10, r_same=90.0, k_adj=3, r_adj=50.0)
    net = Net(cells, rels)
    nbvn = net.neighbours(vn=True)
    ids = sorted(net.cells)
    rnd.shuffle(ids)
    fast_plan(net, nbvn, ids, P.LTE_RANGE, rnd)
    C = net.cells
    for cid in rnd.sample(sorted(C), 120):
        C[cid].pci = rnd.randint(*P.LTE_RANGE)
    if write_xml:
        (out / "bulk").mkdir(parents=True, exist_ok=True)
        (out / "bulk/network_bulkcm_2027-08-31.xml").write_text(cm_xml(cells, rels, "2027-08-31T03:00:00Z", "mixed"))
        return
    P.write_csv(out / "inventory/network_cells_2027-08-31.csv", inv_rows(cells), INV_HDR)
    places = ["Saltcote", "Riverside", "Harbour Point", "Brackwater", "Elm Park", "Westbrook", "Cobalt Quay", "Ashfield",
              "Millbank", "Southwark Lane", "Hollin Bridge", "Saltire", "Larchwood", "Fennimore", "Brightwater",
              "Oakhurst", "Calder Vale", "Stonegate", "Marlow Cross", "Ivydene"]
    kindw = {"arena": "Arena", "campus": "Business Campus", "metro": "Station", "mall": "Shopping Centre",
             "hospital": "Hospital", "airport": "Airport Terminals"}
    vname = {}
    for i, (code, kind) in enumerate(venues):
        vname[code] = places[i % 20] + ("" if i < 20 else f" {['II', 'III'][i // 20 - 1]}") + f" {kindw[kind]}"
    assert len({v.upper()[:24] for v in vname.values()}) == 60
    (out / "planning/venues_all.csv").write_text("venue,name,kind,lte_pci_range\n" + "".join(
        f"{c},{vname[c]},{k},252-503\n" for c, k in venues))
    t8 = P.totals(P.conflicts(net, nbvn))
    airc = [c for c in cells if c.venue == "AIR07"]
    t8a = P.totals(P.conflicts(Net(airc, {(s, d) for s, d in rels if s.startswith("AIR07")}),
                               Net(airc, {(s, d) for s, d in rels if s.startswith("AIR07")}).neighbours(vn=True)))
    t8n = P.totals(P.conflicts(net, net.neighbours()))
    import copy
    an = Net(copy.deepcopy(airc), {(s, d) for s, d in rels if s.startswith("AIR07")})
    ach = repair(an, an.neighbours(vn=True), [], 40)
    assert P.totals(P.conflicts(an, an.neighbours(vn=True)))["hard"] == 0 and len(ach) <= 40
    checks["s8"] = dict(cells=len(cells), relations=len(rels), totals_vn=t8, totals_no_vn=t8n, air07=t8a,
                        air07_cells=len(airc), air07_reference_changes=len(ach))
    # ---------------- s10: quarterly border lists in three layouts
    bc = defaultdict(list)
    for c in cells:
        if c.border == "yes":
            bc[c.venue].append(c)
    lists = {}
    rnd10 = random.Random(3110)
    for code, _ in venues:
        ps = set(rnd10.sample(range(252, 504), 4))
        if bc[code] and rnd10.random() < 0.3:
            ps.add(rnd10.choice(bc[code]).pci)
        lists[code] = sorted(ps)
    ops = {"A": [], "B": [], "C": []}
    for i, (code, _) in enumerate(venues):
        for j, p in enumerate(lists[code]):
            ops["ABC"[(i + j) % 3]].append((code, p))
    q = out / "macro/quarterly"
    (q / "MNO-A_border_2027Q4.csv").write_text("venue_code,earfcn,pci\n" + "".join(f"{v},1300,{p}\n" for v, p in ops["A"]))
    byv = defaultdict(list)
    for v, p in ops["B"]:
        byv[v].append(p)
    (q / "MNO-B_border_2027Q4.txt").write_text(
        "Site;DL_EARFCN;PCI_list\r\n" + "".join(f"{v};1300;{' '.join(map(str, ps))}\r\n" for v, ps in sorted(byv.items())))
    names = {code: vname[code].upper()[:24] for code, _ in venues}
    (q / "MNO-C_border_2027Q4.dat").write_text(
        "".join(f"{names[v]:<24}{1300:>6}{p:>5}\n" for v, p in ops["C"]))
    (q / "MNO-C_layout.txt").write_text("MNO-C fixed width: venue name cols 1-24 (upper case, cut at 24 characters),"
                                        " EARFCN cols 25-30, PCI cols 31-35. No header.\n")
    allp = defaultdict(set)
    for o in ops.values():
        for v, p in o:
            allp[v].add(p)
    need = []
    for code, _ in venues:
        n = sum(1 for c in bc[code] if c.pci in allp[code])
        if n:
            need.append(dict(venue=code, border_cells_clashing=n))
    P.write_csv(tr / "s10_venues_to_change.csv", need, ["venue", "border_cells_clashing"])
    per_op = {}
    for o in ("B", "C"):          # one operator's file on its own (layout checks)
        po = defaultdict(set)
        for v, p in ops[o]:
            po[v].add(p)
        rows = [dict(venue=code, border_cells_clashing=sum(1 for c in bc[code] if c.pci in po[code]))
                for code, _ in venues]
        rows = [r for r in rows if r["border_cells_clashing"]]
        P.write_csv(tr / f"s10_venues_MNO-{o}_only.csv", rows, ["venue", "border_cells_clashing"])
        per_op[o] = len(rows)
    checks["s10"] = dict(venues=len(need), venues_mno_b_only=per_op["B"], venues_mno_c_only=per_op["C"])


ALTARA = """Altara small cells - changing a PCI (from the vendor's operations guide, our summary)
PCI is not one parameter: it is physicalLayerCellIdGroup (0-167) and physicalLayerSubCellId (0-2), PCI = 3 x group + sub.
One command per parameter, cell addressed by its MO path:
  set ManagedElement=1,ENodeBFunction=1,EUtranCellFDD=<cell id> physicalLayerCellIdGroup <group>
  set ManagedElement=1,ENodeBFunction=1,EUtranCellFDD=<cell id> physicalLayerSubCellId <sub>
The cell does not need locking; the change takes effect at the next cell restart in the maintenance window.
"""

BREVIK = """Brevik small cells - MML for a PCI change (vendor note BRV-MML-112, our summary)
The cell must be blocked before the change and unblocked after it. Three commands per cell, in this order:
  BLK CELL:CELLNAME="<cell id>";
  MOD CELL:CELLNAME="<cell id>",PCI=<pci>;
  UBL CELL:CELLNAME="<cell id>";
"""

GOLIVE = """Ravensmoor Stadium go-live: handover failures (field report FR-STD03-07, ops)
Opening fixture 7 May. Handover failure rate 6.8 % in the upper tiers against 0.9 % at our other stadium. Drive and walk
tests show phones in the north upper tier handing over to cells across the bowl (south and west upper tiers,
200 m and more away, line of sight over the pitch). The plan only considered configured and nearby cells.
Attached: handover statistics 8-28 May per cell pair (stats/STD03_ho_2027-05-08_to_05-28.csv).
"""

VNMEMO = """Virtual neighbours - review after three months of measurements (planning team, September)
Since June we have three months of handover statistics for Ravensmoor (stats/STD03_ho_2027-06_to_08.csv).
Virtual neighbours (any cell within 150 m, any floor) were a stand-in for measurements we did not have. Between the
concourses and the bowl tiers there are concrete slabs: none of the pairs they add there shows a single handover in
three months, yet they produce {n} hard conflicts on Ravensmoor alone and stop the optimiser using PCIs that are
perfectly safe. Measured relations now cover what virtual neighbours were guessing at.
"""

README = """Planning share
cm/            bulk CM exports from the OSS (3GPP bulk CM XML, one file per venue per export)
inventory/     cell inventory from the planning database: position (venue frame, metres), floor, carrier, border, vendor
planning/      venue list with PCI ranges, retune lists, locked cells
macro/         macro operators' border PCI lists
stats/         handover statistics exports
vendor_cli/    our notes on each vendor's command syntax
field/, notes/ reports and memos
"""

if __name__ == "__main__":
    main()
