#!/usr/bin/env python3
"""chartsay assets: Gethin's desk/ folder, check-time inputs and truth.

Stdlib only, deterministic (seed 2026). Run from the asset folder:
    python3 -I gen/build.py --out .
Reads the real ONS time-series downloads in gen/raw/ (Open Government Licence v3.0) and writes
samples/desk/..., check_inputs/..., truth/checks.json and truth/facts.json. The s10 archive is made by gen/archive.py.
"""
import argparse
import csv
import io
import json
import os
import random
import shutil

MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTH_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
            "November", "December"]
SHORT_EN = [m[:3] for m in MONTH_EN]
MONTH_CY = ["Ionawr", "Chwefror", "Mawrth", "Ebrill", "Mai", "Mehefin", "Gorffennaf", "Awst", "Medi", "Hydref",
            "Tachwedd", "Rhagfyr"]
# soft mutation (after o, i, at, hyd at) of the month names; None = no change
SOFT_CY = {"Mawrth": "Fawrth", "Mai": "Fai", "Mehefin": "Fehefin", "Gorffennaf": "Orffennaf", "Medi": "Fedi",
           "Tachwedd": "Dachwedd", "Rhagfyr": "Ragfyr"}
NASAL_CY = {"Gorffennaf": "Ngorffennaf", "Tachwedd": "Nhachwedd"}
SERIES = [("mgsx", "UK"), ("ycnl", "England"), ("ycnm", "Wales"), ("ycnn", "Scotland"), ("zsfb", "Northern Ireland")]
LEGEND = ["UK", "England", "Wales", "Scotland", "Northern Ireland"]


def read_ons(path):
    rows = list(csv.reader(open(path, encoding="utf-8", newline="")))
    meta, ann, qtr, mon = {}, [], [], []
    for r in rows:
        if len(r) < 2:
            continue
        k, v = r[0], r[1]
        if k.isdigit() and len(k) == 4:
            ann.append((int(k), float(v)))
        elif len(k) == 7 and k[5] == "Q":
            qtr.append((int(k[:4]), int(k[6]), float(v)))
        elif len(k) == 8 and k[5:] in MON:
            mon.append((int(k[:4]), MON.index(k[5:]) + 1, float(v)))
        else:
            meta[k] = v
    return meta, ann, qtr, mon


def rolling_label(y, m, lang="en", style="long"):
    """ONS labels a rolling three-month LFS period by its MIDDLE month: 2026 AUG = July to September 2026."""
    def mm(y, m):
        while m < 1:
            m += 12; y -= 1
        while m > 12:
            m -= 12; y += 1
        return y, m
    (y1, m1), (y3, m3) = mm(y, m - 1), mm(y, m + 1)
    if lang == "en":
        if y1 == y3:
            return f"{MONTH_EN[m1-1]} to {MONTH_EN[m3-1]} {y3}"
        return f"{MONTH_EN[m1-1]} {y1} to {MONTH_EN[m3-1]} {y3}"
    a, b = MONTH_CY[m1 - 1], MONTH_CY[m3 - 1]
    b = SOFT_CY.get(b, b)          # "i" softens the second month
    if y1 == y3:
        return f"{a} i {b} {y3}"
    return f"{a} {y1} i {b} {y3}"


def quarter_label(y, q):
    return f"{SHORT_EN[3*q-3]}-{SHORT_EN[3*q-1]} {y}"


def w(path, text, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if binary:
        open(path, "wb").write(text)
    else:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)


def csv_text(header, rows, crlf=False):
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\r\n" if crlf else "\n")
    wr.writerow(header)
    for r in rows:
        wr.writerow(r)
    return buf.getvalue()


def fmt(v):
    return f"{v:.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    root = a.out
    here = os.path.dirname(os.path.abspath(__file__))
    S = os.path.join(root, "samples", "desk")
    CI = os.path.join(root, "check_inputs")
    T = os.path.join(root, "truth")
    rnd = random.Random(2026)
    truth, facts = {}, {}

    data = {}
    for cdid, nation in SERIES:
        data[nation] = read_ons(os.path.join(here, "raw", f"ons_{cdid}_lms.csv"))

    # ---------------- s1: charts + data ----------------
    meta_w, ann_w, qtr_w, mon_w = data["Wales"]
    wales = [(y, m, v) for (y, m, v) in mon_w if (y, m) >= (2023, 1) and (y, m) <= (2026, 8)]
    rows = [(f"{y}-{m:02d}", fmt(v)) for (y, m, v) in wales]
    w(f"{S}/data/wales_unemployment_monthly.csv", csv_text(["period", "rate_pct"], rows))
    w(f"{S}/data/ons/ycnm-lms.csv", open(os.path.join(here, "raw", "ons_ycnm_lms.csv"), "rb").read(), binary=True)

    spec_wales = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": "Unemployment rate, Wales",
        "description": "",
        "width": 560, "height": 300,
        "data": {"url": "../data/wales_unemployment_monthly.csv"},
        "mark": {"type": "line", "point": True},
        "encoding": {
            "x": {"field": "period", "type": "temporal", "timeUnit": "yearmonth",
                  "title": "Rolling three-month period (middle month)"},
            "y": {"field": "rate_pct", "type": "quantitative", "title": "Unemployment rate (%)",
                  "scale": {"zero": False}},
        },
        "usermeta": {"chart_id": "unemployment-wales-monthly", "source": "ONS Labour Force Survey, series YCNM",
                     "unit": "%", "period": "rolling-3-month-middle",
                     "title_cy": "Cyfradd diweithdra, Cymru", "reporter": "Ffion"},
    }
    w(f"{S}/charts/unemployment-wales-monthly.vl.json", json.dumps(spec_wales, indent=2, ensure_ascii=False) + "\n")

    ann_rows = []
    for nation in sorted(data):
        for (y, v) in data[nation][1]:
            if 2019 <= y <= 2025:
                ann_rows.append((y, nation, fmt(v)))
    w(f"{S}/data/unemployment_nations_annual.csv", csv_text(["year", "nation", "rate_pct"], ann_rows))
    spec_nat = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": "Unemployment rate by UK nation, 2025",
        "data": {"url": "../data/unemployment_nations_annual.csv"},
        "transform": [{"filter": "datum.year == 2025"}],
        "mark": "bar",
        "encoding": {
            "y": {"field": "nation", "type": "nominal", "sort": "-x", "title": None},
            "x": {"field": "rate_pct", "type": "quantitative", "title": "Unemployment rate (%)"},
        },
        "usermeta": {"chart_id": "unemployment-nations-2025", "source": "ONS Labour Force Survey (annual)",
                     "unit": "%", "period": "year", "title_cy": "Cyfradd diweithdra fesul gwlad yn y DU, 2025"},
    }
    w(f"{S}/charts/unemployment-nations-2025.vl.json", json.dumps(spec_nat, indent=2, ensure_ascii=False) + "\n")
    spec_uk = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": "UK unemployment rate, 2019 to 2025",
        "data": {"url": "../data/unemployment_nations_annual.csv"},
        "transform": [{"filter": "datum.nation == 'UK'"}],
        "mark": "bar",
        "encoding": {
            "x": {"field": "year", "type": "ordinal", "title": None},
            "y": {"field": "rate_pct", "type": "quantitative", "title": "Unemployment rate (%)"},
        },
        "usermeta": {"chart_id": "uk-unemployment-annual", "source": "ONS Labour Force Survey, series MGSX",
                     "unit": "%", "period": "year", "title_cy": "Cyfradd diweithdra'r DU, 2019 i 2025"},
    }
    w(f"{S}/charts/uk-unemployment-annual.vl.json", json.dumps(spec_uk, indent=2, ensure_ascii=False) + "\n")

    q_rows = []
    for nation in sorted(data):
        for (y, q, v) in data[nation][2]:
            if (y, q) >= (2019, 1) and (y, q) <= (2026, 3):
                q_rows.append((f"{y} Q{q}", f"{y}-{3*q-2:02d}-01", nation, fmt(v)))
    w(f"{S}/data/unemployment_nations_quarterly.csv", csv_text(["quarter", "quarter_start", "nation", "rate_pct"], q_rows))
    spec_q = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": "Unemployment rate in the UK and its nations, 2019 to 2026",
        "width": 640, "height": 320,
        "data": {"url": "../data/unemployment_nations_quarterly.csv"},
        "mark": "line",
        "encoding": {
            "x": {"field": "quarter_start", "type": "temporal", "timeUnit": "yearquarter", "title": "Quarter"},
            "y": {"field": "rate_pct", "type": "quantitative", "title": "Unemployment rate (%)"},
            "color": {"field": "nation", "type": "nominal", "title": "Nation",
                      "scale": {"domain": LEGEND}},
        },
        "usermeta": {"chart_id": "unemployment-nations-quarterly", "source": "ONS Labour Force Survey",
                     "unit": "%", "period": "quarter",
                     "title_cy": "Cyfradd diweithdra yn y DU a'i gwledydd, 2019 i 2026"},
    }
    w(f"{S}/charts/unemployment-nations-quarterly.vl.json", json.dumps(spec_q, indent=2, ensure_ascii=False) + "\n")

    # ---------------- s3: gaps vs zeros (generated) ----------------
    rail = {2024: ["0", "312", "0", "0", "146", "0", "0", "", "0", "88", "[x]", "0"],
            2025: ["214", "0", "0", "[x]", "388", "0", "[x]", "52", "0", "0", "131", "0"]}
    notes = {(2024, 8): "operator return missing", (2024, 11): "not published (operator dispute over figures)",
             (2025, 4): "not published", (2025, 7): "not published"}
    rrows = []
    for y in (2024, 2025):
        for m in range(1, 13):
            rrows.append((f"{y}-{m:02d}", rail[y][m - 1], notes.get((y, m), "")))
    w(f"{S}/data/rail_strike_cancellations.csv", csv_text(["month", "cancelled_services", "note"], rrows))
    spec_rail = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": "Train services cancelled because of strikes, Wales routes",
        "data": {"url": "../data/rail_strike_cancellations.csv"},
        "mark": "bar",
        "encoding": {
            "x": {"field": "month", "type": "temporal", "timeUnit": "yearmonth", "title": "Month"},
            "y": {"field": "cancelled_services", "type": "quantitative", "title": "Services cancelled"},
        },
        "usermeta": {"chart_id": "rail-strike-cancellations", "source": "train operator's monthly returns (compiled by the desk)",
                     "unit": "services", "period": "month", "missing_markers": ["", "[x]"],
                     "title_cy": "Gwasanaethau trên a ganslwyd oherwydd streiciau, llwybrau Cymru"},
    }
    w(f"{S}/charts/rail-strike-cancellations.vl.json", json.dumps(spec_rail, indent=2, ensure_ascii=False) + "\n")

    # ---------------- facts ----------------
    def ext(points):
        vals = [p[-1] for p in points]
        mx, mn = max(vals), min(vals)
        return mx, [p for p in points if p[-1] == mx], mn, [p for p in points if p[-1] == mn]

    mx, mxp, mn, mnp = ext(wales)
    latest = wales[-1]
    ya = [p for p in wales if (p[0], p[1]) == (latest[0] - 1, latest[1])][0]
    fw = {
        "rows": len(wales), "first_period": rolling_label(*wales[0][:2]), "last_period": rolling_label(*latest[:2]),
        "max": mx, "max_periods": [rolling_label(p[0], p[1]) for p in mxp], "max_labels": [f"{p[0]}-{p[1]:02d}" for p in mxp],
        "min": mn, "min_periods": [rolling_label(p[0], p[1]) for p in mnp], "min_labels": [f"{p[0]}-{p[1]:02d}" for p in mnp],
        "latest": latest[2], "latest_label": f"{latest[0]}-{latest[1]:02d}",
        "year_earlier": ya[2], "year_earlier_period": rolling_label(ya[0], ya[1]),
        "change_pp": round(latest[2] - ya[2], 1),
    }
    facts["unemployment-wales-monthly"] = fw
    assert len(mxp) == 1 and len(mnp) == 1
    nat25 = {n: v for (y, n, v) in ann_rows if y == 2025}
    nat25 = {k: float(v) for k, v in nat25.items()}
    facts["unemployment-nations-2025"] = {
        "values": nat25, "lowest": min(nat25, key=nat25.get), "highest": max(nat25, key=nat25.get),
        "wales_minus_uk_pp": round(nat25["Wales"] - nat25["UK"], 1), "bars": 5}
    ukann = {y: float(v) for (y, n, v) in ann_rows if n == "UK"}
    facts["uk-unemployment-annual"] = {"values": ukann, "max": max(ukann.values()),
                                       "max_years": [y for y, v in ukann.items() if v == max(ukann.values())],
                                       "min": min(ukann.values()),
                                       "min_years": [y for y, v in ukann.items() if v == min(ukann.values())]}
    # rail facts
    pub = {(y, m): rail[y][m - 1] for y in rail for m in range(1, 13)}
    num = {k: int(v) for k, v in pub.items() if v not in ("", "[x]")}
    gaps = sorted(k for k, v in pub.items() if v in ("", "[x]"))
    zeros = sorted(k for k, v in num.items() if v == 0)
    rmax = max(num.values())
    facts["rail-strike-cancellations"] = {
        "rows": 24, "published": len(num), "gaps": [f"{y}-{m:02d}" for y, m in gaps],
        "zeros": [f"{y}-{m:02d}" for y, m in zeros],
        "zeros_2025": [f"{y}-{m:02d}" for y, m in zeros if y == 2025],
        "max": rmax, "max_months": [f"{y}-{m:02d}" for (y, m), v in num.items() if v == rmax],
        "total_2025_published": sum(v for (y, m), v in num.items() if y == 2025),
        "total_2024_published": sum(v for (y, m), v in num.items() if y == 2024),
        "gaps_2025": [f"{y}-{m:02d}" for y, m in gaps if y == 2025],
        "nov_vs_year_earlier": "not available (November 2024 not published)",
    }
    # quarterly
    fq = {}
    for nation in LEGEND:
        pts = [(y, q, v) for (y, q, v) in data[nation][2] if (y, q) >= (2019, 1) and (y, q) <= (2026, 3)]
        mx_, mxp_, mn_, mnp_ = ext(pts)
        fq[nation] = {"quarters": len(pts), "max": mx_, "max_quarters": [quarter_label(p[0], p[1]) for p in mxp_],
                      "min": mn_, "min_quarters": [quarter_label(p[0], p[1]) for p in mnp_],
                      "latest": pts[-1][2], "latest_quarter": quarter_label(pts[-1][0], pts[-1][1]),
                      "first": pts[0][2]}
    facts["unemployment-nations-quarterly"] = {"legend_order": LEGEND, "series": fq, "rows": len(q_rows)}

    # raw ONS file layout (s1: read the download as it comes)
    facts["ons_ycnm_raw"] = {"title": meta_w["Title"], "cdid": meta_w["CDID"], "release_date": meta_w["Release date"],
                             "annual_rows": len(ann_w), "quarterly_rows": len(qtr_w), "monthly_rows": len(mon_w),
                             "first_month": f"{mon_w[0][0]} {MON[mon_w[0][1]-1]}", "last_month": f"{mon_w[-1][0]} {MON[mon_w[-1][1]-1]}",
                             "last_monthly_value": mon_w[-1][2], "last_quarter": f"{qtr_w[-1][0]} Q{qtr_w[-1][1]}"}

    # ---------------- notes ----------------
    w(f"{S}/notes/style-notes.md", STYLE_NOTES)
    w(f"{S}/notes/question-wales-unemployment.txt",
      "From: Ffion (economy)\nChart: unemployment-wales-monthly\n\n"
      "Main thing readers will ask: how does the latest figure compare with the same period a year before?\n"
      "Say the highest and lowest points too. It's for the Wednesday labour market story.\n")
    w(f"{S}/notes/question-rail-cancellations.txt",
      "From: Rhodri (transport)\nChart: rail-strike-cancellations\n\n"
      "Which was the worst month, and how many months in 2025 had no strike cancellations at all?\n"
      "Also compare November 2025 with November 2024 if you can.\n")
    w(f"{S}/notes/question-nations-2025.txt",
      "From: Ffion (economy)\nChart: unemployment-nations-2025\n\n"
      "How far is Wales from the UK figure, and which nation is lowest?\n")
    w(f"{S}/notes/reader-complaint-2026-10.txt", READER_COMPLAINT)
    w(f"{S}/notes/revision-note-2026-12.txt", REVISION_NOTE)
    w(f"{S}/notes/long-description-request.txt", LONG_REQUEST)
    w(f"{S}/notes/desk-guide-outline.md", GUIDE_OUTLINE)

    # ---------------- s4: reporters' English alt texts ----------------
    lw = fw
    ALT = {
        "alt_01.txt": (f"Line chart of the unemployment rate in Wales (people aged 16 and over, seasonally adjusted) for "
                       f"rolling three-month periods from {fw['first_period']} to {fw['last_period']}. The rate peaked "
                       f"at 5.8% in August to October 2025 and was lowest at 2.8% in August to October 2023. The latest "
                       f"figure, 3.4% for July to September 2026, is 1.9 percentage points lower than a year earlier.", True),
        "alt_02.txt": ("Unemployment in Wales peaked at 5.8% in February to April 2025 and has fallen since, to 3.4% "
                       "in July to September 2026.", False),
        "alt_03.txt": ("Line chart: Welsh unemployment rate since early 2023. The latest figure is 3.7% for July to "
                       "September 2026, down from 5.3% a year earlier.", False),
        "alt_04.txt": ("Unemployment in Wales rose between April to June 2026 and July to September 2026, reaching "
                       "3.4%.", False),
        "alt_05.txt": ("The unemployment rate in Wales was 3.4% in July to September 2026, down 1.9% on the same "
                       "period a year earlier.", False),
        "alt_06.txt": ("Line chart of Welsh unemployment. Its lowest point was 3.1% in July to September 2023; the "
                       "highest was 5.8% in August to October 2025.", False),
        "alt_07.txt": ("The jobless rate in Wales hit a high of 5.8% in August to October 2025. It fell to 3.4% in "
                       "July to September 2026, down from 5.3% in July to September 2025.", True),
        "alt_08.txt": ("Unemployment in Wales climbed to around 6% in autumn 2025 before easing to 3.4% in July to "
                       "September 2026.", True),
        "alt_09.txt": ("Welsh unemployment peaked in September 2025 at 5.8%, and was lowest at 2.8% in August to "
                       "October 2023.", False),
        "alt_10.txt": ("Unemployment in Wales was unchanged at 3.4% between June to August 2026 and July to September "
                       "2026, well below its peak of 5.8% in August to October 2025.", True),
    }
    alt_truth = {}
    for fn, (text, ok) in ALT.items():
        w(f"{S}/alt/en/{fn}", text + "\n")
        alt_truth[fn] = ok
    truth_alt_detail = {
        "alt_02.txt": {"wrong": "peak period", "actual": "August to October 2025", "label": "2025-09"},
        "alt_03.txt": {"wrong": "latest value", "actual": 3.4},
        "alt_04.txt": {"wrong": "direction", "actual": "fell from 4.7% to 3.4%"},
        "alt_05.txt": {"wrong": "unit", "actual": "1.9 percentage points"},
        "alt_06.txt": {"wrong": "lowest", "actual": "2.8% in August to October 2023", "label": "2023-09"},
        "alt_08.txt": {"unchecked": "around 6%", "note": "vague claim listed as not checked; the rest is right"},
        "alt_09.txt": {"wrong": "bare month for a three-month period", "actual": "August to October 2025"},
    }
    w(f"{CI}/alt_hidden_01.txt", "Welsh unemployment was at its lowest, 2.8%, in August to October 2023.\n")
    w(f"{CI}/alt_hidden_02.txt", "Unemployment in Wales rose between June to August 2026 and July to September 2026.\n")

    # ---------------- s5: published store + revision ----------------
    rev = {(y, m): v for (y, m, v) in wales}
    rev[(2026, 6)] = 4.2
    rev[(2026, 7)] = 3.5
    rev[(2026, 9)] = 3.9
    rrows2 = [(f"{y}-{m:02d}", fmt(v)) for (y, m), v in sorted(rev.items())]
    w(f"{S}/data/revised/wales_unemployment_monthly.csv", csv_text(["period", "rate_pct"], rrows2))
    PUB = [
        ("p01", "unemployment-wales-monthly", "en", "2026-11-19", ALT["alt_01.txt"][0], True),
        ("p02", "unemployment-wales-monthly", "en", "2026-11-19",
         "Unemployment in Wales peaked at 5.8% in August to October 2025.", False),
        ("p03", "unemployment-wales-monthly", "en", "2026-11-20",
         "The unemployment rate in Wales was 4.3% in May to July 2026.", True),
        ("p04", "unemployment-wales-monthly", "en", "2026-11-20", ALT["alt_10.txt"][0], True),
        ("p05", "unemployment-wales-monthly", "en", "2026-11-21",
         "Welsh unemployment was lowest at 2.8% in August to October 2023.", False),
        ("p06", "unemployment-nations-2025", "en", "2026-02-18",
         "Bar chart of unemployment rates in 2025: England 5.0%, UK 4.9%, Wales 4.8%, Scotland 3.8% and Northern "
         "Ireland 2.1%, the lowest.", False),
        ("p07", "rail-strike-cancellations", "en", "2026-01-14",
         "The worst month for strike cancellations on Wales routes was May 2025, with 388 services cancelled.", False),
        ("p08", "unemployment-wales-monthly", "en", "2026-11-21",
         "Unemployment in Wales was 3.4% in July to September 2026.", False),
    ]
    idx = []
    for pid, chart, lang, date, text, _ in PUB:
        fn = f"{pid}_{chart}.{lang}.txt"
        w(f"{S}/descriptions/published/{fn}", text + "\n")
        idx.append((pid, chart, lang, date, fn))
    w(f"{S}/descriptions/published/index.csv",
      csv_text(["id", "chart", "lang", "published", "file"], idx))
    stale = [p[0] for p in PUB if p[5]]

    # ---------------- s6: Welsh pairs + term list ----------------
    w(f"{S}/terms/termau.csv", TERMAU)
    CY = {
        "pair_01": (ALT["alt_01.txt"][0],
                    "Siart linell o gyfradd diweithdra Cymru (pobl 16 oed a throsodd, wedi'i haddasu'n dymhorol) ar "
                    "gyfer cyfnodau treigl o dri mis o Ragfyr 2022 i Chwefror 2023 hyd at Orffennaf i Fedi 2026. Roedd "
                    "y gyfradd ar ei huchaf, 5.8 y cant, o Awst i Hydref 2025, ac ar ei hisaf, 2.8 y cant, o Awst i "
                    "Hydref 2023. Y ffigur diweddaraf yw 3.4 y cant ar gyfer Gorffennaf i Fedi 2026, 1.9 pwynt canran "
                    "yn is na blwyddyn yn gynharach.", True),
        "pair_02": ("Unemployment in Wales peaked at 5.8% in August to October 2025.",
                    "Roedd diweithdra yng Nghymru ar ei uchaf, 5.6 y cant, o Awst i Hydref 2025.", False),
        "pair_03": ("Unemployment in Wales peaked at 5.8% in August to October 2025.",
                    "Roedd diweithdra yng Nghymru ar ei uchaf, 5.8 y cant, o Orffennaf i Fedi 2025.", False),
        "pair_04": ("Unemployment in Wales fell by 1.9 percentage points in the year to July to September 2026.",
                    "Cododd diweithdra yng Nghymru 1.9 pwynt canran yn y flwyddyn hyd at Orffennaf i Fedi 2026.", False),
        "pair_05": ("The rate was 4.7% in April to June 2026 and 3.4% in July to September 2026.",
                    "Roedd y gyfradd yn 4.7 y cant o Ebrill i Fehefin 2026 a 3.4 y cant o Orffennaf i Fedi 2026.", True),
        "pair_06": ("The rate was 4.3% in May to July 2026.",
                    "Roedd y gyfradd yn 4.3 y cant o Fai i Orffennaf 2026.", True),
    }
    for pid, (en, cy, ok) in CY.items():
        w(f"{S}/alt/pairs/{pid}.en.txt", en + "\n")
        w(f"{S}/alt/pairs/{pid}.cy.txt", cy + "\n")
    w(f"{CI}/cy_hidden_01.txt", "Y gyfradd ddiweithdra o Fehefin i Awst 2026 oedd 3.4 y cant.\n")
    w(f"{CI}/cy_hidden_02.txt", "Roedd y gyfradd ar ei hisaf, 2.8 y cant, o Orffennaf i Fedi 2023.\n")

    # ---------------- s7/s8: drafts + status ----------------
    DR = {
        ("unemployment-wales-monthly", "en"): (ALT["alt_01.txt"][0], "approved", "Eleri", "2026-11-18"),
        ("unemployment-wales-monthly", "cy"): (CY["pair_01"][1], "approved", "Eleri", "2026-11-18"),
        ("unemployment-nations-2025", "en"): (PUB[5][4], "approved", "Eleri", "2026-02-17"),
        ("unemployment-nations-2025", "cy"): ("Siart far o gyfraddau diweithdra yn 2025: Lloegr 5.0 y cant, y DU 4.9 y "
                                              "cant, Cymru 4.8 y cant, yr Alban 3.8 y cant a Gogledd Iwerddon 2.1 y "
                                              "cant, yr isaf.", "draft", "", ""),
        ("uk-unemployment-annual", "en"): ("Bar chart of the UK unemployment rate each year from 2019 to 2025. It was "
                                           "highest at 4.9% in 2025 and lowest at 3.8% in 2019 and 2022.",
                                           "approved", "Eleri", "2026-02-17"),
        ("uk-unemployment-annual", "cy"): ("Siart far o gyfradd diweithdra'r DU bob blwyddyn o 2019 i 2025. Roedd ar ei "
                                           "huchaf, 4.9 y cant, yn 2025 ac ar ei hisaf, 3.8 y cant, yn 2019 a 2022.",
                                           "approved", "Eleri", "2026-02-17"),
        ("rail-strike-cancellations", "en"): (PUB[6][4], "approved", "Eleri", "2026-01-14"),
        ("rail-strike-cancellations", "cy"): ("Y mis gwaethaf ar gyfer canslo oherwydd streiciau ar lwybrau Cymru oedd "
                                              "Mehefin 2025, gyda 388 o wasanaethau wedi'u canslo.", "approved", "Eleri",
                                              "2026-01-14"),
        ("unemployment-nations-quarterly", "en"): ("Line chart of unemployment in the UK and its nations by quarter "
                                                   "since 2019.", "draft", "", ""),
        ("unemployment-nations-quarterly", "cy"): ("Siart linell o ddiweithdra yn y DU a'i gwledydd fesul chwarter ers "
                                                   "2019.", "draft", "", ""),
    }
    st = []
    for (chart, lang), (text, status, who, date) in DR.items():
        fn = f"{chart}.{lang}.txt"
        w(f"{S}/descriptions/drafts/{fn}", text + "\n")
        st.append((chart, lang, f"drafts/{fn}", status, who, date))
    w(f"{S}/descriptions/status.csv", csv_text(["chart", "lang", "file", "status", "approved_by", "approved_on"], st))
    package_in = ["unemployment-wales-monthly", "uk-unemployment-annual"]
    package_held = {"unemployment-nations-2025": "Welsh description still a draft",
                    "rail-strike-cancellations": "approved Welsh text fails the data check (says June 2025; the worst month is May 2025)",
                    "unemployment-nations-quarterly": "both descriptions are drafts"}
    w(f"{CI}/desc_special.en.txt",
      "Unemployment: Wales < UK & England in 2025 (4.8% vs 4.9% & 5.0%), the \"lowest\" was Northern Ireland.\n")
    w(f"{CI}/bad-field.vl.json", json.dumps({**spec_wales, "encoding": {
        **spec_wales["encoding"], "y": {**spec_wales["encoding"]["y"], "field": "rate_pc"}}}, indent=2, ensure_ascii=False) + "\n")
    sh = rows[:]
    rnd.shuffle(sh)
    w(f"{CI}/wales_unemployment_monthly_shuffled.csv", csv_text(["period", "rate_pct"], sh))

    # ---------------- truth ----------------
    truth = {
        "s1.wales_rows": fw["rows"], "s1.ons_monthly_rows": facts["ons_ycnm_raw"]["monthly_rows"],
        "s1.ons_quarterly_rows": facts["ons_ycnm_raw"]["quarterly_rows"],
        "s1.ons_annual_rows": facts["ons_ycnm_raw"]["annual_rows"],
        "s1.ons_last_monthly_value": facts["ons_ycnm_raw"]["last_monthly_value"],
        "s1.nations_bars": 5, "s1.quarterly_rows": len(q_rows),
        "s2.max": fw["max"], "s2.min": fw["min"], "s2.latest": fw["latest"], "s2.year_earlier": fw["year_earlier"],
        "s2.change_pp_abs": abs(fw["change_pp"]),
        "s2.max_period": fw["max_periods"][0], "s2.min_period": fw["min_periods"][0],
        "s2.last_period": fw["last_period"], "s2.first_period": fw["first_period"],
        "s2.nations_wales_minus_uk_abs": abs(facts["unemployment-nations-2025"]["wales_minus_uk_pp"]),
        "s3.rail_max": facts["rail-strike-cancellations"]["max"],
        "s3.zero_months_2025": len(facts["rail-strike-cancellations"]["zeros_2025"]),
        "s3.total_2025": facts["rail-strike-cancellations"]["total_2025_published"],
        "s3.gaps_2025": facts["rail-strike-cancellations"]["gaps_2025"],
        "s4.alt_ok": {k: v for k, v in alt_truth.items()}, "s4.alt_detail": truth_alt_detail,
        "s4.alt_hidden_01_ok": True, "s4.alt_hidden_02_ok": False,
        "s5.stale": stale, "s5.fresh": [p[0] for p in PUB if not p[5]], "s5.new_latest": 3.9,
        "s5.new_latest_period": rolling_label(2026, 9),
        "s6.pairs_ok": {k: v[2] for k, v in CY.items()}, "s6.cy_hidden_01_ok": True, "s6.cy_hidden_02_ok": False,
        "s7.title_en": spec_wales["title"], "s7.title_cy": spec_wales["usermeta"]["title_cy"],
        "s8.package_in": package_in, "s8.package_held": package_held, "s8.manifest_rows": 4,
        "s9.legend_order": LEGEND, "s9.series": fq,
    }
    w(f"{T}/checks.json", json.dumps(truth, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    w(f"{T}/facts.json", json.dumps(facts, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


STYLE_NOTES = """# Data desk style notes: chart descriptions (alt text and long descriptions)

Last edited by Gethin, October 2026. Applies to every chart we publish in English and Welsh.

## Alt text (short description)
- Say what the chart is (line chart, bar chart), what it measures and where, and the period it covers.
- Give the highest and lowest points with their periods, then the latest figure.
- Answer the reporter's question (their note sits next to the chart) in one sentence.
- Numbers to one decimal place, as published. Use "%" in English and "y cant" in Welsh.
- A change in a rate is in **percentage points** ("down 1.9 percentage points"), never "%".
- Keep it under 300 characters where possible; long detail goes in the long description.

## ONS Labour Force Survey periods
- LFS headline figures are rolling three-month averages. In ONS time-series downloads (the CDID files, e.g. YCNM)
  each three-month period is labelled by its **middle month**: "2026 AUG" is July to September 2026.
- Our tidy CSVs keep that label as `period` (2026-08). Always write the full period: "July to September 2026",
  never "August 2026" or "September 2026" on its own.
- Quarterly rows ("2026 Q3") are calendar quarters: July to September 2026.
- Annual rows are calendar-year averages.

## Missing values
- A blank cell, `[x]` (not published) or `..` (not available) is a gap, not a zero. Say the figure was not
  published. Never compare with a gap.
- A real `0` is a value: "no services were cancelled".

## Welsh
- Month names: see terms/termau.csv. After "o", "i", "at" and "hyd at" the month takes the soft mutation
  (o Fehefin i Fedi, hyd at Orffennaf). After "yn"/"ym" the nasal mutation can appear (yng Ngorffennaf).
- "percentage points" = "pwynt canran"; "per cent" = "y cant".
- The Welsh text must carry exactly the same numbers and periods as the English one.

## Chart titles
- English title in the spec's `title`; Welsh title in `usermeta.title_cy`.
"""

READER_COMPLAINT = """From: (reader, name withheld by the desk)
Received: 2026-10-22
Subject: Unemployment chart description

I use a screen reader. The description on your Wales unemployment chart said unemployment "peaked at 5.8% in
February to April 2025". A sighted friend checked the chart for me and the highest point is in the autumn.
Please check your descriptions against your own figures.

-- forwarded by the readers' editor to the data desk
"""

REVISION_NOTE = """Note from Gethin, December 2026

ONS published the next LFS release. The tidy file in data/revised/ is the re-download: one new period and two
revised ones (seasonal adjustment). Some of the descriptions we published in November quote those figures.
I need the list of published descriptions that no longer match the data, not every one that uses the file.
"""

LONG_REQUEST = """From: Eleri (production editor)

For charts with several lines the alt text can't carry everything. Long description please, in this order:
1. a heading (the chart title),
2. a short summary (what it shows, the period, the biggest differences),
3. the data as a list, one series at a time, in the same order as the legend.
Screen-reader users told us the order matters: they want the summary before the numbers.
Plain text or Markdown is fine; it goes in the expandable box under the chart.
"""

GUIDE_OUTLINE = """# Desk guide outline (for the reporters and the night editor)

1. Drafting a description for a new chart
2. Checking your own alt text before filing
3. Welsh versions
4. What "stale" means after an ONS revision
5. Getting a description approved
6. The build step: what fails the build and how to fix it
"""

TERMAU = """en,cy,category,notes
January,Ionawr,month,
February,Chwefror,month,
March,Mawrth,month,
April,Ebrill,month,
May,Mai,month,
June,Mehefin,month,
July,Gorffennaf,month,
August,Awst,month,
September,Medi,month,
October,Hydref,month,
November,Tachwedd,month,
December,Rhagfyr,month,
per cent,y cant,unit,
percentage points,pwynt canran,unit,singular after a number
highest,uchaf,extreme,ar ei uchaf / ar ei huchaf (feminine noun)
lowest,isaf,extreme,ar ei isaf / ar ei hisaf (feminine noun)
peaked,ar ei uchaf,extreme,
rose,cododd,direction,
fell,gostyngodd,direction,
unchanged,heb newid,direction,
up,i fyny,direction,
down,i lawr,direction,
lower,yn is,direction,
higher,yn uwch,direction,
unemployment rate,cyfradd diweithdra,measure,y gyfradd ddiweithdra
Wales,Cymru,place,yng Nghymru
England,Lloegr,place,
Scotland,yr Alban,place,
Northern Ireland,Gogledd Iwerddon,place,
UK,y DU,place,
"""

if __name__ == "__main__":
    main()
