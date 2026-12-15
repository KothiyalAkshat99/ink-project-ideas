"""Write Tereza's folder (samples/) and the check-only inputs (check_inputs/) for kpiforge.

Run from the assets dir:  python3 -I gen/make_samples.py --out .
Deterministic: string-seeded random.Random, gzip mtime=0. The month archive for s8 is made by gen/make_scale.py.
"""
import argparse
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as w  # noqa: E402
import pmwrite  # noqa: E402
import sets as S  # noqa: E402
import texts  # noqa: E402


def wbytes(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def wtext(path, text, enc="utf-8"):
    wbytes(path, text.encode(enc))


def valtek_set(root, subnet, cells, days, seed, event, per_day=True, state=None):
    sites = S.by_site(cells)
    for t in S.rops(days):
        st = state(t) if state else "ok"
        name = "%s_%s.xml.gz" % (w.fname_stamp(t), subnet)
        data = pmwrite.gz(pmwrite.valtek_rop(subnet, sites, t, seed, event))
        folder = os.path.join(root, w.local(t).strftime("%Y%m%d")) if per_day else root
        if st in ("ok", "dup"):
            wbytes(os.path.join(folder, name), data)
        if st == "truncated":
            wbytes(os.path.join(folder, name), data[: len(data) // 2])
        if st in ("redelivered", "dup"):
            nxt = (w.local(t).date() + dt.timedelta(days=1)).strftime("%Y%m%d")
            wbytes(os.path.join(root, "redelivered", nxt, name), data)


def sorana_set(root, subnet, cells, days, seed, event):
    sites = S.by_site(cells)
    for t in S.rops(days):
        name = "%s_%s.xml.gz" % (w.fname_stamp(t, use_local=False), "SORANA-OMC-" + subnet)
        data = pmwrite.gz(pmwrite.sorana_rop(subnet, sites, t, seed, event))
        wbytes(os.path.join(root, t.strftime("%Y%m%d"), name), data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    sm = os.path.join(a.out, "samples")
    ci = os.path.join(a.out, "check_inputs")

    # s1: test cluster, flat drop folder, plus a stale .part upload
    root = os.path.join(sm, "pm/valtek/BRNO-JIH")
    valtek_set(root, "BRNO-JIH", S.BRNO, S.S1_DAYS, "s1", S.ev_s1, per_day=False)
    last = w.day_rops(S.S1_DAYS[-1])[-1]
    full = pmwrite.gz(pmwrite.valtek_rop("BRNO-JIH", S.by_site(S.BRNO), last, "s1", S.ev_s1))
    wbytes(os.path.join(root, "%s_BRNO-JIH.xml.gz.part" % w.fname_stamp(last)), full[:4096])
    wtext(os.path.join(sm, "pm/README.txt"), texts.PM_README)

    # s2: counter list + language notes + first KPI file
    wtext(os.path.join(sm, "pm/valtek/Valtek_PM_Counters_L26.2.csv"), texts.valtek_dictionary())
    wtext(os.path.join(sm, "kpi/LANGUAGE.md"), texts.LANGUAGE_MD)
    wtext(os.path.join(sm, "kpi/kpis.kf"), texts.KPIS_KF)
    wtext(os.path.join(ci, "broken_syntax.kf"), texts.BROKEN_SYNTAX_KF)

    # s3: region week 45 + old tool export + column names + catalogue
    jroot = os.path.join(sm, "pm/valtek/JMK-VENKOV")
    valtek_set(jroot, "JMK-VENKOV", S.JMK, S.S3_DAYS, "w45", S.ev_s3)
    wtext(os.path.join(sm, "kpi/catalogue.kf"), texts.CATALOGUE_KF)
    wtext(os.path.join(sm, "legacy/pmx_columns.csv"), texts.PMX_COLUMNS)

    # s4: Sorana region + Valtek same days, dictionary, mapping draft, NR KPIs
    valtek_set(jroot, "JMK-VENKOV", S.JMK, S.S4_DAYS, "w47", S.ev_s4)
    sorana_set(os.path.join(sm, "pm/sorana/ZLN"), "ZLN", S.ZLN, S.S4_DAYS, "w47", S.ev_s4)
    wtext(os.path.join(sm, "pm/sorana/Sorana_Counter_Reference_SRN24.3.csv"), texts.sorana_dictionary())
    wtext(os.path.join(sm, "kpi/mapping/sorana_lte.csv"), texts.sorana_mapping())
    wtext(os.path.join(sm, "kpi/nr.kf"), texts.NR_KF)

    # s5: outage week + topology
    valtek_set(jroot, "JMK-VENKOV", S.JMK, S.S5_DAYS, "w48", S.ev_s5, state=S.s5_file_state)
    wtext(os.path.join(sm, "topology/cells.csv"), texts.topology(S.JMK + S.ZLN))

    # s6: week 49 both vendors + review settings
    valtek_set(jroot, "JMK-VENKOV", S.JMK, S.S6_DAYS, "w49", S.ev_s6)
    sorana_set(os.path.join(sm, "pm/sorana/ZLN"), "ZLN", S.ZLN, S.S6_DAYS, "w49", S.ev_s6)
    wtext(os.path.join(sm, "review/thresholds.toml"), texts.THRESHOLDS_TOML)
    wtext(os.path.join(sm, "review/exclusions.csv"), texts.EXCLUSIONS_CSV)
    wtext(os.path.join(sm, "review/HOW_WE_REVIEW.md"), texts.HOW_WE_REVIEW)

    # s7: the team's formula files + a colleague's draft; check-only broken set
    for name, body in texts.team_files().items():
        wtext(os.path.join(sm, "kpi/team", name), body)
    wtext(os.path.join(ci, "typed_broken.kf"), texts.TYPED_BROKEN_KF)

    # s8: monthly catalogue (the archive itself comes from make_scale.py)
    wtext(os.path.join(sm, "kpi/monthly.kf"), texts.MONTHLY_KF)

    # s9: board decisions
    for name, body in texts.BOARD.items():
        wtext(os.path.join(sm, "kpi/board", name), body)

    # s3 + s10: the old tool's exports (cp1250, ';', decimal comma), computed by the QA reference with PMX's rules
    import legacy  # noqa: E402
    legacy.write_exports(a.out)


if __name__ == "__main__":
    main()
