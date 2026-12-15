"""Truth for the kpiforge hidden checks (s1-s7, s9, s10; s8 comes from make_scale.py), computed by the QA reference
(gen/qa: own TS 32.435 reader, own .kf parser/evaluator, own aggregation) from the files in samples/.

Run from the assets dir after make_samples.py:  python3 -I gen/make_truth.py --out .
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as w  # noqa: E402
import sets as S  # noqa: E402
from qa import engine as E, kfref, pmread  # noqa: E402

D = dt.date
UTC = dt.timezone.utc


def hour_rops(begin_iso):
    b = dt.datetime.fromisoformat(begin_iso).astimezone(UTC)
    return [b + dt.timedelta(minutes=15 * i) for i in range(4)]


def rop(iso):
    return dt.datetime.fromisoformat(iso).astimezone(UTC)


def R(x, nd=6):
    return None if x is None else round(x, nd)


class Ctx:
    def __init__(self, sm):
        self.sm = sm
        self.vdict = os.path.join(sm, "pm/valtek/Valtek_PM_Counters_L26.2.csv")
        self.sdict_path = os.path.join(sm, "pm/sorana/Sorana_Counter_Reference_SRN24.3.csv")
        self.sdict = pmread.load_sorana_dictionary(self.sdict_path)
        self.mapping = pmread.load_mapping(os.path.join(sm, "kpi/mapping/sorana_lte.csv"))
        self.types = E.load_types(self.vdict, self.sdict_path, self.mapping)

    def day_files(self, sub, days, utc=False):
        out = []
        for d in days:
            if utc:
                ds = sorted({t.strftime("%Y%m%d") for t in w.day_rops(d)})
            else:
                ds = [d.strftime("%Y%m%d")]
            for x in ds:
                out += [f for f in pmread.pm_files(os.path.join(self.sm, sub, x))]
        return sorted(set(out))

    def store(self, files):
        st = E.Store()
        st.load_files(files, self.sdict, self.mapping)
        return st


def kv(ctx, st, defs, name, cells, begins, **k):
    return R(E.kpi(st, defs, name, cells, begins, ctx.types, **k))


def s1(ctx):
    root = os.path.join(ctx.sm, "pm/valtek/BRNO-JIH")
    files = pmread.pm_files(root)
    st = ctx.store(files)
    begins = set()
    counters = set()
    for c, rows in st.d.items():
        begins.update(rows)
        for rec in rows.values():
            counters.update(rec["vals"])
    t = {"sites": len({m["site"] for m in st.meta.values()}), "cells": len(st.d), "rops": len(begins),
         "counters": len(counters), "files": len(files), "measinfos": sorted({i for i, _ in w.VALTEK_INFOS})}
    a = rop("2026-10-25T02:30:00+01:00")
    b = rop("2026-10-25T02:30:00+02:00")
    t["lookup_second_0230"] = st.d["BRN0104-2"][a]["vals"]["RRC.ConnEstabAtt.mo-Data"]
    t["lookup_first_0230"] = st.d["BRN0104-2"][b]["vals"]["RRC.ConnEstabAtt.mo-Data"]
    t["lookup_gauge"] = st.d["BRN0108-1"][rop("2026-10-24T19:45:00+02:00")]["vals"]["RRC.ConnMean"]
    t["day_rops"] = {str(d): len(w.day_rops(d)) for d in S.S1_DAYS}
    return t, st


def s2(ctx, st):
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/kpis.kf"))
    defs["erab_drops_q"] = kfref.parse_expr("sum(ERAB.RelAbnormalEnbAct.*)")
    d24, d25 = w.day_rops(D(2026, 10, 24)), w.day_rops(D(2026, 10, 25))
    t = {
        "rrc_sr_BRN0103-1_d24": kv(ctx, st, defs, "rrc_setup_sr", ["BRN0103-1"], d24),
        "rrc_att_BRN0107-2_d25": kv(ctx, st, defs, "rrc_att", ["BRN0107-2"], d25),
        "erab_drop_BRN0109-3_d24": kv(ctx, st, defs, "erab_drop", ["BRN0109-3"], d24),
        "erab_abn_rel_BRN0109-3_d24": kv(ctx, st, defs, "erab_abn_rel", ["BRN0109-3"], d24),
        "net_erab_abn_rel_d24": kv(ctx, st, defs, "erab_abn_rel", sorted(st.d), d24),
        "trap_net_erab_abn_rel_prefix": kv(ctx, st, defs, "erab_abn_rel", sorted(st.d), d24)
        + kv(ctx, st, defs, "erab_drops_q", sorted(st.d), d24),
        "trap_erab_abn_rel_prefix": kv(ctx, st, defs, "erab_abn_rel", ["BRN0109-3"], d24)
        + kv(ctx, st, defs, "erab_drops_q", ["BRN0109-3"], d24),
        "cssr_BRN0102-2_d25": kv(ctx, st, defs, "call_setup_sr", ["BRN0102-2"], d25),
        "prb_BRN0105-1_d24": kv(ctx, st, defs, "prb_util_dl", ["BRN0105-1"], d24),
        "users_max_BRN0105-1_d24": kv(ctx, st, defs, "rrc_users_max", ["BRN0105-1"], d24),
        "rrc_att_BRN0107-2_h0200_cet": kv(ctx, st, defs, "rrc_att", ["BRN0107-2"], hour_rops("2026-10-25T02:00:00+01:00")),
        "rrc_att_BRN0107-2_h0200_cest": kv(ctx, st, defs, "rrc_att", ["BRN0107-2"], hour_rops("2026-10-25T02:00:00+02:00")),
        "dl_thp_BRN0101-1_h1800": kv(ctx, st, defs, "dl_ue_thp", ["BRN0101-1"], hour_rops("2026-10-24T18:00:00+02:00")),
        "reatt_BRN0110-2_d24": kv(ctx, st, defs, "rrc_reatt_share", ["BRN0110-2"], d24),
    }
    # traps, for the record
    fam_with_sum = sum(st.d["BRN0107-2"][b]["vals"][k] for b in d25 for k in st.d["BRN0107-2"][b]["vals"]
                       if k.startswith("RRC.ConnEstabAtt."))
    t["trap_rrc_att_with_sum"] = fam_with_sum
    t["trap_rrc_att_96_rops"] = kv(ctx, st, defs, "rrc_att", ["BRN0107-2"], d25[:96])
    naive = kfref.parse_expr("100 * sum(ERAB.RelAbnormalEnbAct.*) / (sum(ERAB.RelNormalEnb.*) + "
                             "sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelAbnormalEnbAct.*) "
                             "+ sum(ERAB.RelMme.*))")
    agg = E.time_agg(st, "BRN0109-3", d24, ctx.types)
    t["trap_erab_drop_prefix"] = R(kfref.evaluate(naive, agg, defs))
    # mean of quarter ratios (the wrong aggregation)
    vals = []
    for b in d25:
        a1 = E.time_agg(st, "BRN0102-2", [b], ctx.types)
        x = kfref.evaluate(defs["call_setup_sr"], a1, defs)
        if x is not None:
            vals.append(x)
    t["trap_cssr_mean_of_quarters"] = R(sum(vals) / len(vals))
    zero = [b for b in d24 if st.d["BRN0111-3"][b]["vals"]["RRC.ConnEstabAtt.Sum"] == 0]
    t["zero_att_rops_BRN0111-3_d24"] = [w.iso_local(b) for b in zero]
    t["syntax_error_lines"] = [3, 5, 8]
    return t


def s3(ctx):
    files = ctx.day_files("pm/valtek/JMK-VENKOV", S.S3_DAYS)
    st = ctx.store(files)
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"))
    days = {str(d): w.day_rops(d) for d in S.S3_DAYS}
    allc = sorted(st.d)
    site5 = [c for c in allc if c.startswith("JMK0005-")]
    week = E.begins_for_days(S.S3_DAYS)
    t = {
        "site_JMK0005_dl_thp_d03": kv(ctx, st, defs, "dl_ue_thp", site5, days["2026-11-03"]),
        "net_erab_drop_d05": kv(ctx, st, defs, "erab_drop", allc, days["2026-11-05"]),
        "avail_JMK0008-2_d04": kv(ctx, st, defs, "cell_avail", ["JMK0008-2"], days["2026-11-04"]),
        "avail_JMK0019-1_d06": kv(ctx, st, defs, "cell_avail", ["JMK0019-1"], days["2026-11-06"]),
        "net_dl_traffic_d07": kv(ctx, st, defs, "dl_traffic_gb", allc, days["2026-11-07"]),
        "week_rrc_sr_JMK0014-1": kv(ctx, st, defs, "rrc_setup_sr", ["JMK0014-1"], week),
        "net_prb_dl_d02": kv(ctx, st, defs, "prb_util_dl", allc, days["2026-11-02"]),
        "net_hosr_d06": kv(ctx, st, defs, "hosr", allc, days["2026-11-06"]),
        "cells": len(allc),
    }
    t["compare"] = compare(ctx, st, defs, "legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv")
    # legacy-mode throughput for one cell-day: mean of non-zero quarter DRB.UEThpDl / 1000
    q = [st.d["JMK0010-2"][b]["vals"]["DRB.UEThpDl"] for b in days["2026-11-04"]]
    q = [x for x in q if x]
    t["legacy_thp_JMK0010-2_d04"] = R(sum(q) / len(q) / 1000)
    t["new_thp_JMK0010-2_d04"] = kv(ctx, st, defs, "dl_ue_thp", ["JMK0010-2"], days["2026-11-04"])
    return t


def read_pmx(path):
    with open(path, "rb") as f:
        text = f.read().decode("cp1250")
    rows = list(csv.DictReader(io.StringIO(text), delimiter=";"))
    return rows


PMX = [("LTE_RRC_SR(%)", "rrc_setup_sr", 2), ("LTE_ERAB_SR(%)", "erab_setup_sr", 2), ("LTE_CSSR(%)", "call_setup_sr", 2),
       ("LTE_ERAB_DROP(%)", "erab_drop", 2), ("LTE_DL_UE_THP(Mbps)", "dl_ue_thp", 2),
       ("LTE_DL_TRAFFIC(GB)", "dl_traffic_gb", 3), ("LTE_CELL_AVAIL(%)", "cell_avail", 2)]


def compare(ctx, st, defs, rel, legacy_thp=False):
    rows = read_pmx(os.path.join(ctx.sm, rel))
    out = {k: {"compared": 0, "agree": 0, "disagree": 0} for _, k, _ in PMX}
    old_cells = set()
    for row in rows:
        d = dt.datetime.strptime(row["Date"], "%d.%m.%Y").date()
        cell = row["Cell"]
        old_cells.add(cell)
        begins = w.day_rops(d)
        for col, k, nd in PMX:
            o = row[col].strip()
            n = E.kpi(st, defs, k, [cell], begins, ctx.types)
            if not o or n is None:
                continue
            o = float(o.replace(",", "."))
            out[k]["compared"] += 1
            if abs(round(n, nd) - o) <= (0.011 if nd == 2 else 0.0011):
                out[k]["agree"] += 1
            else:
                out[k]["disagree"] += 1
    for k in out:
        c = out[k]
        c["agree_pct"] = round(100.0 * c["agree"] / c["compared"], 2) if c["compared"] else None
    out["new_only_cells"] = sorted(set(st.d) - old_cells)
    return out


def positional(ctx, cell, begin, std):
    """What a reader that pairs <r> with the n-th <measType> (ignoring p) would report for this counter."""
    import gzip, xml.etree.ElementTree as ET
    fn = "%s_SORANA-OMC-ZLN.xml.gz" % w.fname_stamp(begin, use_local=False)
    root = ET.fromstring(gzip.decompress(open(os.path.join(ctx.sm, "pm/sorana/ZLN", begin.strftime("%Y%m%d"), fn),
                                              "rb").read()))
    ns = pmread.NS
    sname = [k for k, v in ctx.mapping.items() if v[0] == std][0]
    sid = [i for i, r in ctx.sdict.items() if r["counter_name"] == sname][0]
    for mi in root.iter(ns + "measInfo"):
        ids = [mt.text for mt in mi.findall(ns + "measType")]
        if sid not in ids:
            continue
        for mv in mi.findall(ns + "measValue"):
            if mv.get("measObjLdn").endswith(cell):
                return float(mv.findall(ns + "r")[ids.index(sid)].text)


def s4(ctx):
    vfiles = ctx.day_files("pm/valtek/JMK-VENKOV", S.S4_DAYS)
    sfiles = ctx.day_files("pm/sorana/ZLN", S.S4_DAYS, utc=True)
    st = ctx.store(vfiles + sfiles)
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"), os.path.join(ctx.sm, "kpi/nr.kf"))
    days = {str(d): w.day_rops(d) for d in S.S4_DAYS}
    lte = sorted(c for c, m in st.meta.items() if m["tech"] == "LTE")
    sor_lte = [c for c in lte if c.startswith("ZLN")]
    b = rop("2026-11-17T09:00:00Z")
    t = {
        "lookup_ZLN0003-L2_erab_att_qci9": st.d["ZLN0003-L2"][b]["vals"]["ERAB.EstabInitAttNbr.QCI9"],
        "lookup_ZLN0003-L2_erab_succ_qci9": st.d["ZLN0003-L2"][b]["vals"]["ERAB.EstabInitSuccNbr.QCI9"],
        "lookup_ZLN0003-L2_rel_normal_qci9": st.d["ZLN0003-L2"][b]["vals"]["ERAB.RelNormalEnb.QCI9"],
        "trap_lookup_positional": positional(ctx, "ZLN0003-L2", b, "ERAB.RelNormalEnb.QCI9"),
        "thp_ZLN0011-L1_d17": kv(ctx, st, defs, "dl_ue_thp", ["ZLN0011-L1"], days["2026-11-17"]),
        "rrc_att_ZLN0002-L3_d17": kv(ctx, st, defs, "rrc_att", ["ZLN0002-L3"], days["2026-11-17"]),
        "net_rrc_sr_d16": kv(ctx, st, defs, "rrc_setup_sr", lte, days["2026-11-16"]),
        "net_rrc_sr_d16_valtek_only": kv(ctx, st, defs, "rrc_setup_sr", [c for c in lte if c.startswith("JMK")],
                                         days["2026-11-16"]),
        "sgnb_sr_ZLN0006-N1_d17": kv(ctx, st, defs, "endc_sgnb_add_sr", ["ZLN0006-N1"], days["2026-11-17"]),
        "zln_dl_traffic_d18": kv(ctx, st, defs, "dl_traffic_gb", sor_lte, days["2026-11-18"]),
        "nr_thp_ZLN0014-N3_d16": kv(ctx, st, defs, "nr_dl_thp", ["ZLN0014-N3"], days["2026-11-16"]),
        "reatt_ZLN0001-L1_d16": kv(ctx, st, defs, "rrc_reatt_share", ["ZLN0001-L1"], days["2026-11-16"]),
    }
    # wrong readings, for the record
    utcday = [rop("2026-11-17T00:00:00Z") + dt.timedelta(minutes=15 * i) for i in range(96)]
    t["trap_rrc_att_ZLN0002-L3_utc_day"] = kv(ctx, st, defs, "rrc_att", ["ZLN0002-L3"], utcday)
    t["trap_thp_ZLN0011-L1_bytes_as_kbit"] = R(t["thp_ZLN0011-L1_d17"] * 125)
    return t


def s5(ctx):
    files = ctx.day_files("pm/valtek/JMK-VENKOV", S.S5_DAYS)
    files += pmread.pm_files(os.path.join(ctx.sm, "pm/valtek/JMK-VENKOV/redelivered"))
    st = ctx.store(files)
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"))
    days = {str(d): w.day_rops(d) for d in S.S5_DAYS}
    allc = [c.cell for c in S.JMK]
    t = {
        "net_rrc_att_d25": kv(ctx, st, defs, "rrc_att", allc, days["2026-11-25"]),
        "prb_JMK0012-1_d26": kv(ctx, st, defs, "prb_util_dl", ["JMK0012-1"], days["2026-11-26"]),
        "thp_JMK0013-2_d26": kv(ctx, st, defs, "dl_ue_thp", ["JMK0013-2"], days["2026-11-26"]),
        "avail_JMK0007-2_d28": kv(ctx, st, defs, "cell_avail", ["JMK0007-2"], days["2026-11-28"]),
        "traffic_JMK0007-2_d29": kv(ctx, st, defs, "dl_traffic_gb", ["JMK0007-2"], days["2026-11-29"]),
        "net_avail_d28": kv(ctx, st, defs, "cell_avail", allc, days["2026-11-28"]),
        "bad_files": st.bad_files,
        "dup_measinfo_records": st.dupes,
    }
    # wrong readings
    t["trap_thp_JMK0013-2_d26_with_suspect"] = kv(ctx, st, defs, "dl_ue_thp", ["JMK0013-2"], days["2026-11-26"],
                                                  include_suspect=True)
    # coverage: quarters received per cell-day (suspect counted separately), DRB values per cell-day
    cov = {}
    for d, bs in days.items():
        for c in allc:
            rows = st.d.get(c, {})
            got = [b for b in bs if b in rows]
            sus = [b for b in got if rows[b]["suspect"]]
            drb = [b for b in got if "DRB" not in rows[b]["nil"]]
            cov.setdefault(d, {})[c] = {"expected": len(bs), "received": len(got), "suspect": len(sus),
                                        "drb_values": len(drb)}
    t["coverage"] = cov
    t["incomplete_d27"] = sorted(c for c, v in cov["2026-11-27"].items() if v["received"] < v["expected"])
    t["received_d25_any_cell"] = cov["2026-11-25"]["JMK0001-1"]["received"]
    t["received_d25_without_redelivered"] = t["received_d25_any_cell"] - 12
    t["JMK0003-1_d24"] = cov["2026-11-24"]["JMK0003-1"]
    return t


def weekly(ctx, st, defs, days, thresholds, exclusions):
    out = []
    week = E.begins_for_days(days)
    meta = {c.cell: c for c in S.JMK + S.ZLN}
    for k, th in thresholds.items():
        for cell in sorted(st.d):
            if k not in defs:
                continue
            bad = []
            for d in days:
                if any(e[0] == cell and e[1] <= d <= e[2] for e in exclusions):
                    continue
                bs = w.day_rops(d)
                vol = E.kpi(st, defs, th["min_kpi"], [cell], bs, ctx.types)
                v = E.kpi(st, defs, k, [cell], bs, ctx.types)
                if v is None or vol is None or vol < th["min"]:
                    continue
                if (th["below"] and v < th["limit"]) or (not th["below"] and v > th["limit"]):
                    bad.append((d, v))
            if len(bad) >= 3:
                worst = min(bad, key=lambda x: x[1]) if th["below"] else max(bad, key=lambda x: x[1])
                out.append({"cell": cell, "site": meta[cell].site, "cluster": meta[cell].cluster, "kpi": k,
                            "bad_days": len(bad), "worst_day": str(worst[0]), "worst_value": R(worst[1], 4),
                            "impact": R(E.kpi(st, defs, th["impact"], [cell], week, ctx.types), 1)})
    out.sort(key=lambda r: -r["impact"])
    return out


def busy_hour(st, cell, day, types):
    best = None
    for h in range(24):
        bs = [b for b in w.day_rops(day) if w.local(b).hour == h]
        vol = 0.0
        for b in bs:
            vals = st.d[cell].get(b, {}).get("vals", {})
            vol += sum(v for k, v in vals.items() if k.startswith("DRB.IPVolDl.") and v) + (vals.get("NR_DL_VOL_BYTE") or 0)
        if best is None or vol > best[1]:
            best = (h, vol)
    return best[0]


def s6(ctx):
    vfiles = ctx.day_files("pm/valtek/JMK-VENKOV", S.S6_DAYS)
    sfiles = ctx.day_files("pm/sorana/ZLN", S.S6_DAYS, utc=True)
    st = ctx.store(vfiles + sfiles)
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"), os.path.join(ctx.sm, "kpi/nr.kf"))
    th = {"rrc_setup_sr": {"below": True, "limit": 98.5, "min_kpi": "rrc_att", "min": 500, "impact": "rrc_fail"},
          "erab_drop": {"below": False, "limit": 1.2, "min_kpi": "erab_rel_total", "min": 300, "impact": "erab_drops"},
          "endc_sgnb_add_sr": {"below": True, "limit": 95.0, "min_kpi": "endc_sgnb_att", "min": 300,
                               "impact": "endc_sgnb_fail"}}
    excl = [("JMK0012-1", D(2026, 12, 1), D(2026, 12, 5)), ("JMK0007-2", D(2026, 11, 28), D(2026, 11, 29))]
    offenders = weekly(ctx, st, defs, S.S6_DAYS, th, excl)
    noex = weekly(ctx, st, defs, S.S6_DAYS, th, [])
    week = E.begins_for_days(S.S6_DAYS)
    vys = [c.cell for c in S.JMK if c.cluster == "Vyškov"]
    t = {"offenders": offenders, "offender_cells": sorted({o["cell"] for o in offenders}),
         "offenders_without_exclusions": sorted({o["cell"] for o in noex}),
         "busy_hour_JMK0017-3_d02": busy_hour(st, "JMK0017-3", D(2026, 12, 2), ctx.types),
         "busy_hour_ZLN0004-L1_d03": busy_hour(st, "ZLN0004-L1", D(2026, 12, 3), ctx.types),
         "rrc_sr_JMK0017-3_d02_busy_hour": None,
         "cluster_vyskov_rrc_sr_week": kv(ctx, st, defs, "rrc_setup_sr", vys, week),
         "cluster_vyskov_cells": len(vys)}
    bh = t["busy_hour_JMK0017-3_d02"]
    bs = [b for b in w.day_rops(D(2026, 12, 2)) if w.local(b).hour == bh]
    t["rrc_sr_JMK0017-3_d02_busy_hour"] = kv(ctx, st, defs, "rrc_setup_sr", ["JMK0017-3"], bs)
    # cell-days that are bad but not persistent / low traffic, for the record
    t["note"] = "JMK0025-1 bad 1 day, JMK0002-3 below min traffic, JMK0012-1 excluded (antenna swap)"
    return t, st


def s7(ctx, st3_days=None):
    team = [os.path.join(ctx.sm, "kpi/team", f) for f in ("access.kf", "retain.kf", "integrity.kf", "mobility.kf",
                                                           "availability.kf", "nr.kf")]
    defs = E.defs_from(*team)
    files = ctx.day_files("pm/valtek/JMK-VENKOV", S.S3_DAYS)
    st = ctx.store(files)
    allc = sorted(st.d)
    site5 = [c for c in allc if c.startswith("JMK0005-")]
    d = w.day_rops(D(2026, 11, 3))
    t = {"kpis_in_team_files": len(defs),
         "site_JMK0005_dl_thp_d03": kv(ctx, st, defs, "dl_ue_thp", site5, d),
         "net_erab_drop_d05": kv(ctx, st, defs, "erab_drop", allc, w.day_rops(D(2026, 11, 5))),
         "capacity_draft_error_lines": {"dl_gb_per_user": 5, "prb_headroom": 7, "busy_load": 10},
         "capacity_draft_valtek_only": ["reatt_pressure"],
         "typed_broken_lines": {"a1": 2, "a2": 3, "a3": 4, "a4": 5, "a5": 6, "a6": 7, "a7": 8},
         "valtek_only_kpis": sorted(n for n, e in defs.items()
                                    if any(r.startswith("VS.RRC") or r == "DRB.UEThpDl" for r in kfref.refs(e)))}
    return t


HISTORY = {  # the QA encoding of the board decisions (kpi/board/*.md): name -> [(valid_from, decided, expr)]
    "erab_drop": [("2026-12-01", "2026-11-20",
                   "100 * (sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*)) / (sum(ERAB.RelNormalEnb.*) + "
                   "sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelMme.*))")],
    "dl_ue_thp": [("2026-12-01", "2026-12-09", "DRB.IPVolDl.QCI9 / DRB.IPTimeDl.QCI9")],
}


def defs_on(base, day, as_of=None):
    d = dict(base)
    for n, vers in HISTORY.items():
        for vf, dec, src in vers:
            if str(day) >= vf and (as_of is None or dec <= str(as_of)):
                d[n] = kfref.parse_expr(src)
    return d


def s9(ctx, st6):
    base = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"), os.path.join(ctx.sm, "kpi/nr.kf"))
    lte = sorted(c for c, m in st6.meta.items() if m["tech"] == "LTE")

    def val(name, cells, day, as_of=None, begins=None):
        defs = defs_on(base, day, as_of)
        return R(E.kpi(st6, defs, name, cells, begins or w.day_rops(day), ctx.types))
    t = {
        "net_erab_drop_d1130_v1": val("erab_drop", lte, D(2026, 11, 30)),
        "net_erab_drop_d1202_v2": val("erab_drop", lte, D(2026, 12, 2)),
        "net_erab_drop_d1202_if_v1": R(E.kpi(st6, base, "erab_drop", lte, w.day_rops(D(2026, 12, 2)), ctx.types)),
        "thp_JMK0020-1_d1203_current": val("dl_ue_thp", ["JMK0020-1"], D(2026, 12, 3)),
        "thp_JMK0020-1_d1203_as_of_1207": val("dl_ue_thp", ["JMK0020-1"], D(2026, 12, 3), as_of=D(2026, 12, 7)),
        "week_net_erab_drop_part_v1": val("erab_drop", lte, D(2026, 11, 30), begins=w.day_rops(D(2026, 11, 30))),
        "week_net_erab_drop_part_v2": val("erab_drop", lte, D(2026, 12, 1),
                                          begins=E.begins_for_days(S.S6_DAYS[1:])),
        "week_net_thp_part_v1": val("dl_ue_thp", lte, D(2026, 11, 30), begins=w.day_rops(D(2026, 11, 30))),
        "week_net_thp_part_v2": val("dl_ue_thp", lte, D(2026, 12, 1), begins=E.begins_for_days(S.S6_DAYS[1:])),
        "week_net_thp_as_of_1207_all_v1": val("dl_ue_thp", lte, D(2026, 11, 30), as_of=D(2026, 12, 7),
                                              begins=E.begins_for_days(S.S6_DAYS)),
        "cssr_ZLN0004-L1_d1203": val("call_setup_sr", ["ZLN0004-L1"], D(2026, 12, 3)),
    }
    return t


def s10(ctx, st6):
    defs = E.defs_from(os.path.join(ctx.sm, "kpi/catalogue.kf"))
    files = ctx.day_files("pm/valtek/JMK-VENKOV", S.S3_DAYS)
    st3 = ctx.store(files)
    a = compare(ctx, st3, defs, "legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv")
    b = compare(ctx, st6, defs, "legacy/PMX_DailyCell_JMK-VENKOV_20261130-20261206.csv")
    tot = {}
    for k in a:
        if k == "new_only_cells":
            continue
        x = {f: a[k][f] + b[k][f] for f in ("compared", "agree", "disagree")}
        x["agree_pct"] = round(100.0 * x["agree"] / x["compared"], 2) if x["compared"] else None
        tot[k] = x
    return {"signoff_v1": tot, "w45": a, "w49": b,
            "rrc_sr_JMK0020-1_d1203": R(E.kpi(st6, defs_on(defs, D(2026, 12, 3)), "rrc_setup_sr", ["JMK0020-1"],
                                              w.day_rops(D(2026, 12, 3)), ctx.types))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    sm = os.path.join(a.out, "samples")
    ctx = Ctx(sm)
    out = {}
    out["s1"], st1 = s1(ctx)
    out["s2"] = s2(ctx, st1)
    out["s3"] = s3(ctx)
    out["s4"] = s4(ctx)
    out["s5"] = s5(ctx)
    out["s6"], st6 = s6(ctx)
    out["s7"] = s7(ctx)
    out["s9"] = s9(ctx, st6)
    out["s10"] = s10(ctx, st6)
    os.makedirs(os.path.join(a.out, "truth"), exist_ok=True)
    for k, v in out.items():
        with open(os.path.join(a.out, "truth", "%s.json" % k), "w", encoding="utf-8") as f:
            json.dump(v, f, indent=1, sort_keys=True, ensure_ascii=False, default=str)
            f.write("\n")


if __name__ == "__main__":
    main()
