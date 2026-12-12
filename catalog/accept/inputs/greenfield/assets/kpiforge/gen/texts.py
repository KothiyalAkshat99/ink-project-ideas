"""Hand-written text files in Tereza's folder (and the check-only formula files). Own work."""
import world as w

PM_README = """PM files from the OSS file drop, pulled by the nightly sftp job (pm-pull.sh on the perf box).

valtek/<SubNetwork>/...   Valtek OSS export. 3GPP TS 32.435 measCollec XML, gzip, one file per 15-minute ROP per
                          subnetwork, every eNodeB of the subnetwork in the same file. Names follow TS 32.432:
                          A20261024.0000+0200-0015+0200_BRNO-JIH.xml.gz = ROP begin and end, local time with offset.
                          BRNO-JIH is the test cluster (12 sites) from the Brno south optimisation project.
                          JMK-VENKOV (30 rural sites) arrives in day folders (YYYYMMDD) from November.
sorana/...                Sorana OMC export from the swap regions, from mid November (not here yet).

*.part = an upload the sftp job did not finish; the complete file comes under the real name.
Everything we report is Europe/Prague local time. 25 Oct 2026 the clocks went back one hour.
"""


def valtek_dictionary():
    lines = ["counter;measInfo;object_class;unit;type;description"]
    for info, cs in w.VALTEK_INFOS:
        for c in cs:
            unit, typ, desc = w.counter_meta(c)
            lines.append("%s;%s;EUtranCellFDD;%s;%s;%s" % (c, info, unit, typ, desc))
    lines.append("")
    lines.append("# type: CC = cumulative counter over the ROP, GAUGE = mean value over the ROP, MAX = peak in the ROP")
    lines.append("# source: Valtek L26.2 Performance Counter Reference, chapter 4 (KPI job counters only)")
    return "\n".join(lines) + "\n"


def sorana_dictionary():
    lines = ["counter_id,counter_name,object_class,unit,type,description"]
    for (std, name, cid, unit, typ, desc, scale) in w.SORANA_LTE:
        lines.append('%d,%s,EUtranCell,%s,%s,"%s"' % (cid, name, unit, typ, desc))
    for (name, cid, unit, typ, desc) in w.SORANA_NR:
        lines.append('%d,%s,NRCellDU,%s,%s,"%s"' % (cid, name, unit, typ, desc))
    return "\n".join(lines) + "\n"


def sorana_mapping():
    lines = ["# Sorana LTE counters behind our standard (TS 32.425) names. From the Sorana PM workshop, 12 Nov.",
             "# factor multiplies the Sorana value into the unit of the standard counter (bytes -> kbit = 0.008).",
             "# No Sorana equivalent: VS.RRC.ConnEstabAtt.Reatt, DRB.UEThpDl, the .Sum counters.",
             "standard_counter;sorana_counter;factor;note"]
    for (std, name, cid, unit, typ, desc, scale) in w.SORANA_LTE:
        note = ""
        if scale != 1.0:
            note = "Sorana counts bytes"
        if std.startswith("VS.CellUnavail"):
            note = "Sorana keeps the VS names' meaning"
        lines.append("%s;%s;%s;%s" % (std, name, ("%g" % (1 / scale)) if scale != 1.0 else "1", note))
    return "\n".join(lines) + "\n"


def topology(cells):
    lines = ["cell,site,vendor,technology,band,cluster,region,on_air"]
    for c in cells:
        region = "JMK" if c.site.startswith(("JMK", "BRN")) else "ZLK"
        on_air = "2019-05-14" if c.vendor == "valtek" else ("2026-11-09" if c.tech == "LTE" else "2026-11-11")
        if c.site == "JMK0030":
            on_air = "2026-10-19"
        lines.append("%s,%s,%s,%s,%s,%s,%s,%s" % (c.cell, c.site, c.vendor.capitalize(), c.tech, c.band, c.cluster,
                                                region, on_air))
    return "\n".join(lines) + "\n"


LANGUAGE_MD = """# KPI formulas: what I want to be able to write

Notes for kpiforge's formula files (`*.kf`). Ported by hand from the PMX formula screens, October 2026.

One KPI per definition:

    kpi rrc_setup_sr "RRC setup success rate" unit % =
        100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*)

- `kpi <name> ["title"] [unit <unit>] = <formula>`; the formula may go on over indented lines. `#` starts a comment.
- Counter names are the names in the PM files (Valtek: TS 32.425 names). They have dots and sometimes hyphens
  (`RRC.ConnEstabAtt.mo-Data`), so a minus sign always has a space before it.
- `sum(RRC.ConnEstabAtt.*)` adds the subcounters of a family (one per cause or per QCI). Valtek also sends a
  `.Sum` subcounter; that one is their own total and is NOT part of the family.
- `+ - * /`, brackets, numbers, `min(a, b)`, `max(a, b)`.
- Dividing by zero gives no value (empty in the output), never 0 and never infinity. No value in, no value out.
- A KPI can use another KPI by name (`call_setup_sr = rrc_setup_sr * erab_setup_sr / 100`).
- `period_s` is the length of the period the data covers, in seconds (900 per quarter-hour that arrived).

How a KPI is computed for an hour, a day or a week (and later a site or the whole network):
first the counters are added up over the period, then the formula is applied. Ratio of sums, never the average of
the quarter-hour ratios. Counters that are not counts (the GAUGE and MAX types in the Valtek counter list) are not
added: a GAUGE is averaged over the quarters, a MAX takes the highest quarter. A KPI that uses another KPI uses that
KPI's value for the same period.
"""

KPIS_KF = """# Kvarta RAN KPIs, first set. Ported from the PMX formula screens (Tereza, Oct 2026).

# --- accessibility
kpi rrc_att "RRC setup attempts" unit count = sum(RRC.ConnEstabAtt.*)
kpi rrc_setup_sr "RRC setup success rate" unit % =
    100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*)
kpi erab_setup_sr "Initial E-RAB setup success rate" unit % =
    100 * sum(ERAB.EstabInitSuccNbr.*) / sum(ERAB.EstabInitAttNbr.*)
kpi call_setup_sr "Call setup success rate" unit % = rrc_setup_sr * erab_setup_sr / 100
kpi rrc_reatt_share "RRC re-attempt share" unit % = 100 * VS.RRC.ConnEstabAtt.Reatt / sum(RRC.ConnEstabAtt.*)

# --- retainability
kpi erab_drop "E-RAB drop rate" unit % =
    100 * sum(ERAB.RelAbnormalEnbAct.*)
        / (sum(ERAB.RelNormalEnb.*) + sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelMme.*))

kpi erab_abn_rel "Abnormal E-RAB releases without data in the buffer" unit count = sum(ERAB.RelAbnormalEnb.*)

# --- integrity
kpi dl_ue_thp "DL user throughput" unit Mbit/s = sum(DRB.IPVolDl.*) / sum(DRB.IPTimeDl.*)
kpi ul_ue_thp "UL user throughput" unit Mbit/s = sum(DRB.IPVolUl.*) / sum(DRB.IPTimeUl.*)

# --- mobility
kpi hosr_intra "Intra-frequency handover success rate" unit % =
    100 * HO.ExeSuccOutIntraFreq / HO.ExeAttOutIntraFreq

# --- load
kpi prb_util_dl "DL PRB utilisation" unit % = RRU.PrbTotDl
kpi rrc_users_avg "Average RRC-connected users" unit users = RRC.ConnMean
kpi rrc_users_max "Peak RRC-connected users" unit users = RRC.ConnMax
"""

CATALOGUE_KF = KPIS_KF.replace("first set. Ported from the PMX formula screens (Tereza, Oct 2026).",
                               "network catalogue v1 for the parallel run with PMX (Tereza, Nov 2026).") + """
# --- added for the parallel run
kpi rrc_fail "Failed RRC setups" unit count = sum(RRC.ConnEstabAtt.*) - sum(RRC.ConnEstabSucc.*)
kpi erab_rel_total "E-RAB releases" unit count =
    sum(ERAB.RelNormalEnb.*) + sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelMme.*)
kpi erab_drops "Dropped E-RABs" unit count = sum(ERAB.RelAbnormalEnbAct.*)
kpi erab_setup_sr_volte "VoLTE E-RAB setup success rate" unit % =
    100 * ERAB.EstabInitSuccNbr.QCI1 / ERAB.EstabInitAttNbr.QCI1
kpi volte_drop "VoLTE drop rate" unit % =
    100 * ERAB.RelAbnormalEnbAct.QCI1
        / (ERAB.RelNormalEnb.QCI1 + ERAB.RelAbnormalEnb.QCI1 + ERAB.RelAbnormalEnbAct.QCI1 + ERAB.RelMme.QCI1)
kpi hosr_inter "Inter-frequency handover success rate" unit % =
    100 * HO.ExeSuccOutInterFreq / HO.ExeAttOutInterFreq
kpi hosr "Handover success rate" unit % =
    100 * (HO.ExeSuccOutIntraFreq + HO.ExeSuccOutInterFreq) / (HO.ExeAttOutIntraFreq + HO.ExeAttOutInterFreq)
kpi dl_traffic_gb "DL traffic" unit GB = sum(DRB.IPVolDl.*) / 8000000
kpi ul_traffic_gb "UL traffic" unit GB = sum(DRB.IPVolUl.*) / 8000000
kpi prb_util_ul "UL PRB utilisation" unit % = RRU.PrbTotUl
kpi cell_avail "Cell availability (planned work excluded)" unit % =
    100 * (period_s - VS.CellUnavailTime.Auto - VS.CellUnavailTime.Manual) / (period_s - VS.CellUnavailTime.Manual)
"""

NR_KF = """# NR (EN-DC, n78) KPIs for the Sorana swap regions. Sorana counter names, there is no Valtek NR.

kpi endc_sgnb_att "SgNB addition attempts" unit count = SGNB_ADD_ATT
kpi endc_sgnb_fail "Failed SgNB additions" unit count = SGNB_ADD_ATT - SGNB_ADD_SUCC
kpi endc_sgnb_add_sr "SgNB addition success rate" unit % = 100 * SGNB_ADD_SUCC / SGNB_ADD_ATT
kpi endc_sgnb_drop "SgNB abnormal release rate" unit % = 100 * SGNB_REL_ABNORMAL / SGNB_REL_TOTAL
kpi nr_dl_thp "NR DL user throughput" unit Mbit/s = NR_DL_VOL_BYTE * 0.008 / NR_DL_ACT_TIME_MS
kpi nr_dl_traffic_gb "NR DL traffic" unit GB = NR_DL_VOL_BYTE / 1000000000
kpi nr_prb_util_dl "NR DL PRB utilisation" unit % = NR_PRB_DL_UTIL_PCT
kpi nr_cell_avail "NR cell availability (planned work excluded)" unit % =
    100 * (period_s - NR_CELL_UNAVAIL_FAULT_S - NR_CELL_UNAVAIL_ADMIN_S) / (period_s - NR_CELL_UNAVAIL_ADMIN_S)
"""

BROKEN_SYNTAX_KF = """# copy of kpis.kf after a bad afternoon
kpi rrc_att "RRC setup attempts" unit count = sum(RRC.ConnEstabAtt.*)
kpi rrc_setup_sr "RRC setup success rate" unit % = 100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*
kpi dl_ue_thp unit Mbit/s = sum(DRB.IPVolDl.*) / sum(DRB.IPTimeDl.*)
kpi erab_setup_sr unit % = 100 * avg(ERAB.EstabInitSuccNbr.*) / sum(ERAB.EstabInitAttNbr.*)
kpi prb_util_dl unit % = RRU.PrbTotDl

kpi hosr_intra unit % = 100 * / HO.ExeAttOutIntraFreq
"""

PMX_COLUMNS = """old_column;kpi;note
LTE_RRC_SR(%);rrc_setup_sr;
LTE_ERAB_SR(%);erab_setup_sr;
LTE_CSSR(%);call_setup_sr;
LTE_ERAB_DROP(%);erab_drop;
LTE_DL_UE_THP(Mbps);dl_ue_thp;
LTE_DL_TRAFFIC(GB);dl_traffic_gb;
LTE_CELL_AVAIL(%);cell_avail;
LTE_HOSR(%);hosr;not in the daily cell export
"""

THRESHOLDS_TOML = """# Weekly worst-cell review (agreed in the optimisation meeting, November 2026).
# A cell-day is bad when the KPI is on the wrong side of the limit AND the day had enough traffic (min_daily).

[review]
persistent_days = 3      # listed when bad on at least this many days of the Monday-Sunday week
top = 20                 # rows in the meeting list

[kpi.rrc_setup_sr]
bad_if = "below"
limit = 98.5
min_daily = { kpi = "rrc_att", value = 500 }
impact = "rrc_fail"

[kpi.erab_drop]
bad_if = "above"
limit = 1.2
min_daily = { kpi = "erab_rel_total", value = 300 }
impact = "erab_drops"

[kpi.endc_sgnb_add_sr]
bad_if = "below"
limit = 95.0
min_daily = { kpi = "endc_sgnb_att", value = 300 }
impact = "endc_sgnb_fail"
"""

EXCLUSIONS_CSV = """cell,from,to,reason
JMK0012-1,2026-12-01,2026-12-05,antenna swap WO-48113
JMK0007-2,2026-11-28,2026-11-29,locked for the mast inspection
"""

HOW_WE_REVIEW = """# Weekly worst-cell review

Monday 10:00, optimisation crew + me. We go through last week (Monday to Sunday, Prague time).

- The list: cells that were bad on enough days (thresholds.toml), worst first by impact = how many failures the
  cell caused over the whole week (a cell at 97 % with 40,000 attempts hurts more than one at 90 % with 600).
- Cells in exclusions.csv are under planned work for those days: those days do not count for the cell.
- For each listed cell we also look at its busy hour: per day, the local hour with the most DL traffic, and the KPI
  in that hour.
- The crew imports the list as tickets (CSV, one row per cell and KPI: cell, site, cluster, kpi, bad_days,
  worst_day, worst_value, impact).
- A per-cluster table for the week goes on top of the Markdown summary I send to the regional managers.
"""


def _family_kpis():
    out = []
    for cause in w.CAUSES:
        n = cause.replace("-", "_").lower()
        out.append("kpi rrc_sr_%s unit %% = 100 * RRC.ConnEstabSucc.%s / RRC.ConnEstabAtt.%s" % (n, cause, cause))
    return "\n".join(out)


def team_files():
    access = """# Accessibility KPIs (owner: Tereza). Valtek names; Sorana through kpi/mapping/sorana_lte.csv.
kpi rrc_att "RRC setup attempts" unit count = sum(RRC.ConnEstabAtt.*)
kpi rrc_fail "Failed RRC setups" unit count = sum(RRC.ConnEstabAtt.*) - sum(RRC.ConnEstabSucc.*)
kpi rrc_setup_sr "RRC setup success rate" unit % =
    100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*)
kpi erab_setup_sr "Initial E-RAB setup success rate" unit % =
    100 * sum(ERAB.EstabInitSuccNbr.*) / sum(ERAB.EstabInitAttNbr.*)
kpi call_setup_sr "Call setup success rate" unit % = rrc_setup_sr * erab_setup_sr / 100
kpi rrc_reatt_share "RRC re-attempt share" unit % = 100 * VS.RRC.ConnEstabAtt.Reatt / sum(RRC.ConnEstabAtt.*)
kpi erab_setup_sr_volte "VoLTE E-RAB setup success rate" unit % =
    100 * ERAB.EstabInitSuccNbr.QCI1 / ERAB.EstabInitAttNbr.QCI1
kpi erab_setup_sr_ims unit % = 100 * ERAB.EstabInitSuccNbr.QCI5 / ERAB.EstabInitAttNbr.QCI5
kpi erab_setup_sr_data unit % =
    100 * (ERAB.EstabInitSuccNbr.QCI8 + ERAB.EstabInitSuccNbr.QCI9) / (ERAB.EstabInitAttNbr.QCI8 + ERAB.EstabInitAttNbr.QCI9)
""" + _family_kpis() + "\n"
    retain = """# Retainability KPIs (owner: Tereza)
kpi erab_rel_total "E-RAB releases" unit count =
    sum(ERAB.RelNormalEnb.*) + sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelMme.*)
kpi erab_drops "Dropped E-RABs" unit count = sum(ERAB.RelAbnormalEnbAct.*)
kpi erab_drop "E-RAB drop rate" unit % = 100 * erab_drops / erab_rel_total
kpi erab_abnormal_rate "Abnormal E-RAB release rate (any)" unit % =
    100 * (sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*)) / erab_rel_total
kpi volte_drop "VoLTE drop rate" unit % =
    100 * ERAB.RelAbnormalEnbAct.QCI1
        / (ERAB.RelNormalEnb.QCI1 + ERAB.RelAbnormalEnb.QCI1 + ERAB.RelAbnormalEnbAct.QCI1 + ERAB.RelMme.QCI1)
kpi mme_release_share unit % = 100 * sum(ERAB.RelMme.*) / erab_rel_total
"""
    integrity = """# Integrity / traffic KPIs (owner: Ondřej)
kpi dl_ue_thp "DL user throughput" unit Mbit/s = sum(DRB.IPVolDl.*) / sum(DRB.IPTimeDl.*)
kpi ul_ue_thp "UL user throughput" unit Mbit/s = sum(DRB.IPVolUl.*) / sum(DRB.IPTimeUl.*)
kpi dl_ue_thp_data "DL user throughput, data bearers" unit Mbit/s =
    (DRB.IPVolDl.QCI8 + DRB.IPVolDl.QCI9) / (DRB.IPTimeDl.QCI8 + DRB.IPTimeDl.QCI9)
kpi dl_traffic_gb "DL traffic" unit GB = sum(DRB.IPVolDl.*) / 8000000
kpi ul_traffic_gb "UL traffic" unit GB = sum(DRB.IPVolUl.*) / 8000000
kpi total_traffic_gb "DL+UL traffic" unit GB = dl_traffic_gb + ul_traffic_gb
kpi volte_traffic_gb unit GB = (DRB.IPVolDl.QCI1 + DRB.IPVolUl.QCI1) / 8000000
kpi ul_dl_ratio unit % = 100 * sum(DRB.IPVolUl.*) / sum(DRB.IPVolDl.*)
"""
    mobility = """# Mobility KPIs (owner: Ondřej)
kpi hosr_intra "Intra-frequency handover success rate" unit % =
    100 * HO.ExeSuccOutIntraFreq / HO.ExeAttOutIntraFreq
kpi hosr_inter "Inter-frequency handover success rate" unit % =
    100 * HO.ExeSuccOutInterFreq / HO.ExeAttOutInterFreq
kpi hosr "Handover success rate" unit % =
    100 * (HO.ExeSuccOutIntraFreq + HO.ExeSuccOutInterFreq) / (HO.ExeAttOutIntraFreq + HO.ExeAttOutInterFreq)
kpi ho_att "Handover attempts" unit count = HO.ExeAttOutIntraFreq + HO.ExeAttOutInterFreq
kpi ho_inter_share unit % = 100 * HO.ExeAttOutInterFreq / ho_att
"""
    avail = """# Availability and load (owner: Pavla, capacity)
kpi cell_avail "Cell availability (planned work excluded)" unit % =
    100 * (period_s - VS.CellUnavailTime.Auto - VS.CellUnavailTime.Manual) / (period_s - VS.CellUnavailTime.Manual)
kpi cell_unavail_fault_s unit s = VS.CellUnavailTime.Auto
kpi prb_util_dl "DL PRB utilisation" unit % = RRU.PrbTotDl
kpi prb_util_ul "UL PRB utilisation" unit % = RRU.PrbTotUl
kpi rrc_users_avg "Average RRC-connected users" unit users = RRC.ConnMean
kpi rrc_users_max "Peak RRC-connected users" unit users = RRC.ConnMax
"""
    capacity_draft = """# Capacity planning KPIs, draft (Pavla, 3 Dec). Not in the nightly run yet.
# Ideas for the 2027 capacity plan, please check before I add them.

kpi users_per_prb "Users per % PRB" unit users = RRC.ConnMean / max(RRU.PrbTotDl, 1)
kpi dl_gb_per_user "DL GB per average user" unit GB = sum(DRB.IPVolDl.*) / 8000000 / RRC.ConnMean

kpi prb_headroom "DL PRB headroom" unit % = 100 - RRU.PrbTotDL
kpi ul_heavy_share "UL share of traffic" unit % = 100 * sum(DRB.IPVolUl.*) / sum(DRB.IPVolDl.*)

kpi busy_load "DL load indicator" unit Mbit/s = sum(DRB.IPVolDl.*) + sum(DRB.IPTimeDl.*)
kpi reatt_pressure "Re-attempts per 100 setups" unit % = 100 * VS.RRC.ConnEstabAtt.Reatt / sum(RRC.ConnEstabSucc.*)
kpi peak_to_avg_users unit % = 100 * RRC.ConnMax / RRC.ConnMean
"""
    return {"access.kf": access, "retain.kf": retain, "integrity.kf": integrity, "mobility.kf": mobility,
            "availability.kf": avail, "nr.kf": NR_KF, "capacity_draft.kf": capacity_draft}


TYPED_BROKEN_KF = """# check-time only: mistakes the checker must catch, one per line
kpi a1 unit % = 100 * sum(RRC.ConnEstabSuc.*) / sum(RRC.ConnEstabAtt.*)
kpi a2 unit % = sum(DRB.IPTimeDl.*) / 1000
kpi a3 unit Mbit/s = sum(DRB.IPVolDl.*) - sum(DRB.IPTimeDl.*)
kpi a4 unit % = 100 * SGNB_ADD_SUCC / sum(RRC.ConnEstabAtt.*)
kpi a5 unit % = 100 * rrc_setup_rate / 100
kpi a6 unit count = a7 + 1
kpi a7 unit count = a6 + 1
"""

MONTHLY_KF = """# Monthly network pack (board report). The month archive only carries the KPI PM job's counters.
kpi rrc_att "RRC setup attempts" unit count = sum(RRC.ConnEstabAtt.*)
kpi rrc_setup_sr "RRC setup success rate" unit % = 100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*)
kpi rrc_sr_data "RRC setup success rate, mo-Data" unit % =
    100 * RRC.ConnEstabSucc.mo-Data / RRC.ConnEstabAtt.mo-Data
kpi dl_ue_thp "DL user throughput" unit Mbit/s = sum(DRB.IPVolDl.*) / sum(DRB.IPTimeDl.*)
kpi dl_traffic_gb "DL traffic" unit GB = sum(DRB.IPVolDl.*) / 8000000
"""

BOARD = {
    "2026-11-20_kpi_board.md": """# KPI board, 20 Nov 2026 (minutes, extract)

Present: network performance (Tereza, Ondřej), quality, regional managers JMK/ZLK.

**KPI-26-14, E-RAB drop rate.** From 1 December 2026 `erab_drop` counts every abnormal release by the eNodeB,
with or without data in the buffer (the old definition hid radio-link failures on idle bearers). New definition:

    100 * (sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*))
        / (sum(ERAB.RelNormalEnb.*) + sum(ERAB.RelAbnormalEnb.*) + sum(ERAB.RelAbnormalEnbAct.*) + sum(ERAB.RelMme.*))

Days before 1 December keep the old definition in every report, including re-runs.
""",
    "2026-12-09_kpi_board.md": """# KPI board, 9 Dec 2026 (minutes, extract)

**KPI-26-17, DL user throughput.** `dl_ue_thp` becomes QCI 9 only (the default bearer; QCI 8 is the business APN
with its own shaping), applied from 1 December 2026, i.e. backdated:

    DRB.IPVolDl.QCI9 / DRB.IPTimeDl.QCI9

The week 49 pack that went to the regions on 7 December stays as it was sent; we reissue it with the new definition
and must be able to show both. Anyone asking "what did we send on the 7th" gets the old numbers.
""",
}
