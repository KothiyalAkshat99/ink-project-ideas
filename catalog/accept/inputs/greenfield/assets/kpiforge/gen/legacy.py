"""The outgoing PMX tool's daily cell exports (what Valtek PMX Analytics produced), computed by the QA reference with
PMX's own rules. These are the persona's files (samples/legacy/), not truth:
  * RRC / E-RAB / CSSR / traffic / availability: same as the catalogue;
  * E-RAB drop: PMX leaves MME-initiated releases out of the denominator;
  * DL UE throughput: PMX averages the quarter-hour DRB.UEThpDl values (kbit/s -> Mbit/s), skipping zero quarters;
  * cells of JMK0030 are missing (PMX's inventory was frozen at the contract end, 1 Oct 2026);
  * cp1250, ';', decimal comma, dd.mm.yyyy, 2 decimals (traffic 3), empty when there is no value.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as w  # noqa: E402
import sets as S  # noqa: E402
from qa import engine as E, pmread  # noqa: E402

COLS = ["LTE_RRC_SR(%)", "LTE_ERAB_SR(%)", "LTE_CSSR(%)", "LTE_ERAB_DROP(%)", "LTE_DL_UE_THP(Mbps)",
        "LTE_DL_TRAFFIC(GB)", "LTE_CELL_AVAIL(%)"]


def pmx_values(store, defs, types, cell, day):
    begins = w.day_rops(day)
    agg = E.time_agg(store, cell, begins, types)
    if not agg["_rops"]:
        return None
    from qa import kfref
    ev = lambda n: kfref.evaluate(defs[n], agg, defs)  # noqa: E731
    act = kfref.evaluate(kfref.parse_expr("sum(ERAB.RelAbnormalEnbAct.*)"), agg, defs)
    den = kfref.evaluate(kfref.parse_expr(
        "sum(ERAB.RelNormalEnb.*) + sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*)"), agg, defs)
    drop = None if not den else 100 * act / den
    q = [store.d[cell][b]["vals"].get("DRB.UEThpDl") for b in begins if b in store.d[cell]]
    q = [x for x in q if x]
    thp = sum(q) / len(q) / 1000 if q else None
    return [ev("rrc_setup_sr"), ev("erab_setup_sr"), ev("call_setup_sr"), drop, thp, ev("dl_traffic_gb"),
            ev("cell_avail")]


def fmt(x, nd=2):
    if x is None:
        return ""
    return ("%.*f" % (nd, x)).replace(".", ",")


def export(out_path, files, days, sm):
    store = E.Store()
    store.load_files(files)
    types = E.load_types(os.path.join(sm, "pm/valtek/Valtek_PM_Counters_L26.2.csv"))
    defs = E.defs_from(os.path.join(sm, "kpi/catalogue.kf"))
    lines = ["Date;Cell;Site;Region;" + ";".join(COLS)]
    for day in days:
        for c in S.JMK:
            if c.site == "JMK0030":
                continue
            v = pmx_values(store, defs, types, c.cell, day)
            if v is None:
                continue
            vals = [fmt(x, 3 if i == 5 else 2) for i, x in enumerate(v)]
            lines.append("%s;%s;%s;Jihomoravský kraj;%s" % (day.strftime("%d.%m.%Y"), c.cell, c.site, ";".join(vals)))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(("\r\n".join(lines) + "\r\n").encode("cp1250"))


def write_exports(out):
    sm = os.path.join(out, "samples")
    root = os.path.join(sm, "pm/valtek/JMK-VENKOV")

    def files_for(days):
        return [f for d in days for f in pmread.pm_files(os.path.join(root, d.strftime("%Y%m%d")))]
    export(os.path.join(sm, "legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv"), files_for(S.S3_DAYS),
           S.S3_DAYS, sm)
    export(os.path.join(sm, "legacy/PMX_DailyCell_JMK-VENKOV_20261130-20261206.csv"), files_for(S.S6_DAYS),
           S.S6_DAYS, sm)
