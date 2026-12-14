"""Builds the season folders (pilot, full, messy registration copy, midweek) for fixturegen. Seeded, stdlib."""
from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from fgdata import BASES, CLUBS, HOLIDAYS_2026, REGION, TERMS_2026, VENUES, csv_text, nfd, travel_minutes

CLUB = {c[0]: c for c in CLUBS}

VENUE_GRADES = {
    "WHG": "C1",
    "ALB": "P P2 Y9 Y10 Y11",
    "RAN": "C3 C4 Y9 Y10 Y11",
    "ELL": "C2 C3 C4 C5 Y9 Y10 Y11",
    "MNG": "P P2 C2 C5",
}

# code, name, legs, school, max_travel, clubs (in draw order)
PILOT_GRADES = [
    ("P", "Premier", 2, "N", 300, ["KOT", "POH", "KHK", "MOA", "TOT", "MAN", "NHW", "RWA"]),
    ("C1", "Senior A North", 2, "N", 150, ["KOT", "WAI", "POH", "KER", "RAU", "KAH", "TAK", "RUR"]),
    ("C2", "Senior A Central", 1, "N", 150, ["RAT", "MAN", "NHW", "ARA", "KHW", "RWA", "PIW", "RGI", "HAR"]),
    ("Y10", "Year 10", 2, "Y", 120, ["KHK", "MOA", "TOT", "MAN", "ARA", "PIW", "KAW"]),
]
FULL_GRADES = [
    ("P", "Premier", 2, "N", 300, ["KOT", "POH", "KHK", "MOA", "TOT", "MAN", "NHW", "RWA"]),
    ("P2", "Premier Reserve", 2, "N", 300, ["WAI", "KER", "TAK", "RUR", "HAR", "RAT", "ARA", "PIW"]),
    ("C1", "Senior A North", 1, "N", 150, ["KOT", "WAI", "TUI", "POH", "KER", "RAU", "KAH", "TAK", "RUR", "KHK",
                                           "KOT", "WAI", "TUI", "POH", "KER", "RAU"]),
    ("C2", "Senior A Central", 1, "N", 150, ["RAT", "MAN", "NHW", "ARA", "KHW", "RWA", "PIW", "RGI",
                                             "RAT", "MAN", "NHW", "ARA", "KHW", "RWA", "PIW", "RGI"]),
    ("C3", "Senior B", 1, "N", 150, ["KAW", "HAR", "TOT", "RAT", "MAN", "KHW", "MOA", "RUR", "TAK", "NHW", "ARA",
                                     "PIW", "KAW", "HAR", "TOT"]),
    ("C4", "Senior B North", 1, "N", 150, ["TAK", "KHK", "MOA", "RUR", "KAW", "HAR", "TOT", "KAH", "TAK", "KHK",
                                           "MOA", "RUR", "KAW", "HAR", "TOT", "KAH"]),
    ("C5", "Senior C South", 1, "N", 150, ["NHW", "ARA", "RWA", "PIW", "RGI", "KHW", "MAN", "RAT", "NHW", "ARA",
                                           "RWA", "PIW", "RGI"]),
    ("Y9", "Year 9", 1, "Y", 120, ["KHK", "MOA", "TOT", "MAN", "ARA", "PIW", "KAW", "RAT", "KHW", "RWA"]),
    ("Y10", "Year 10", 1, "Y", 120, ["MOA", "KHK", "MAN", "TOT", "PIW", "ARA", "RAT", "KAW", "RWA", "KHW"]),
    ("Y11", "Year 11", 2, "Y", 120, ["HAR", "RAT", "KHK", "MOA", "TOT", "MAN", "NHW", "RGI"]),
]
# s10: the secondary schools' midweek competition in term 3 (Wednesdays, 40-minute games)
MIDWEEK_GRADES = [
    ("SS1", "Secondary Senior", 2, "Y", 90, "wed", 40, ["KHK", "MOA", "TOT", "MAN", "ARA", "KHW"]),
    ("SS2", "Secondary Junior", 2, "Y", 90, "wed", 40, ["RAT", "KAW", "HAR", "NHW", "PIW", "RWA"]),
]
MIDWEEK_VENUE_GRADES = {"ALB": " SS1 SS2", "ELL": " SS1 SS2", "MNG": " SS1 SS2"}

GRADE_SUFFIX = {"P": "Premier", "P2": "Premier Reserve", "C1": "Senior A", "C2": "Senior A", "C3": "Senior B",
                "C4": "Senior B", "C5": "Senior C", "Y9": "Year 9", "Y10": "Year 10", "Y11": "Year 11",
                "SS1": "Secondary Senior", "SS2": "Secondary Junior"}


def saturdays():
    x = dt.date(2026, 5, 2)
    out = []
    while x <= dt.date(2026, 8, 29):
        out.append(x.isoformat())
        x += dt.timedelta(7)
    return out


def wednesdays():
    x = dt.date(2026, 7, 22)
    out = []
    while x <= dt.date(2026, 9, 23):
        out.append(x.isoformat())
        x += dt.timedelta(7)
    return out


def club_short(name):
    for w in (" Netball Club", " Netball"):
        if name.endswith(w):
            return name[: -len(w)]
    return name.replace("Netball ", "")


def make_teams(grades):
    teams = []
    for g in grades:
        code, clubs = g[0], g[-1]
        seen = {}
        for c in clubs:
            n = seen.get(c, 0)
            seen[c] = n + 1
            letter = ["", "B", "C"][n]
            tid = f"{c}-{code}{letter}"
            cname = CLUB[c][1]
            name = f"{club_short(cname)} {GRADE_SUFFIX[code]}{(' ' + letter) if letter else ''}"
            base = CLUB[c][2]
            teams.append((tid, name, cname, code, REGION[base], base))
    return teams


def linked_pairs(teams, n, seed):
    rng = random.Random(seed)
    byclub = {}
    for t in teams:
        if t[3][0] not in "YS":
            byclub.setdefault(t[2], []).append(t)
    pairs = []
    for club in sorted(byclub):
        ts = byclub[club]
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                if ts[i][3] != ts[j][3]:
                    pairs.append((ts[i][0], ts[j][0]))
    rng.shuffle(pairs)
    used = set()
    out = []
    for a, b in pairs:
        if a in used or b in used:
            continue
        used |= {a, b}
        out.append((a, b))
        if len(out) == n:
            break
    return out


def write_season(folder: Path, grades, venues, travel=True, linked=0, seed=1, midweek=None, form=None):
    folder.mkdir(parents=True, exist_ok=True)
    gl = list(grades)
    teams = make_teams(gl + (midweek or []))
    grows = [(g[0], g[1], g[2], g[3], g[4]) for g in gl]
    if midweek:
        ghead = ["code", "name", "legs", "school", "max_travel", "day", "minutes"]
        grows = [r + ("sat", 60) for r in grows] + [(g[0], g[1], g[2], g[3], g[4], g[5], g[6]) for g in midweek]
    else:
        ghead = ["code", "name", "legs", "school", "max_travel"]
    (folder / "grades.csv").write_text(csv_text(ghead, grows), encoding="utf-8")
    if form is None:
        (folder / "teams.csv").write_text(csv_text(["id", "name", "club", "grade", "region", "base"], teams),
                                          encoding="utf-8")
    else:
        form(folder / "teams.csv", teams)
    vrows = []
    for v in venues:
        name, loc, region, surface, courts, starts, wed = VENUES[v]
        gr = VENUE_GRADES[v] + (MIDWEEK_VENUE_GRADES.get(v, "") if midweek else "")
        row = [v, name, region, surface, courts, starts, gr]
        if midweek:
            row.append(wed if v in MIDWEEK_VENUE_GRADES else "")
        vrows.append(row)
    vhead = ["id", "name", "region", "surface", "courts", "starts", "grades"] + (["wed_starts"] if midweek else [])
    (folder / "venues.csv").write_text(csv_text(vhead, vrows), encoding="utf-8")
    cal = saturdays() + (wednesdays() if midweek else [])
    (folder / "calendar.csv").write_text(csv_text(["date"], [[x] for x in sorted(cal)]), encoding="utf-8")
    (folder / "holidays.csv").write_text(csv_text(["date", "name", "rest"], HOLIDAYS_2026), encoding="utf-8")
    (folder / "terms.csv").write_text(csv_text(["term", "start", "end"], TERMS_2026), encoding="utf-8")
    if travel:
        bases = sorted({t[5] for t in teams})
        rows = []
        for b in bases:
            for v in venues:
                m, br = travel_minutes(b, v)
                rows.append((b, v, m, "Y" if br else "N"))
        (folder / "travel.csv").write_text(csv_text(["base", "venue", "minutes", "bridge"], rows), encoding="utf-8")
    if linked:
        lp = linked_pairs(teams, linked, seed)
        (folder / "linked.csv").write_text(csv_text(["team_a", "team_b"], lp), encoding="utf-8")
    return teams


def messy_teams(path: Path, teams):
    """The registration system's export as Excel on a Mac saves it: BOM, CRLF, NFD, reordered and extra columns,
    quoted names, trailing spaces, blank lines at the end."""
    import csv as _csv
    import io
    buf = io.StringIO()
    w = _csv.writer(buf, lineterminator="\r\n", quoting=_csv.QUOTE_ALL)
    w.writerow(["Grade", "ID", "Name", "Club ", "Base", "Region", "Registered", "Contact"])
    for i, (tid, name, club, grade, region, base) in enumerate(teams):
        nm = name + ("  " if i % 5 == 0 else "")
        w.writerow([grade, tid, nfd(nm), nfd(club) + (" " if i % 3 == 0 else ""), nfd(base), nfd(region),
                    f"2026-03-{1 + i % 28:02d}", "club secretary"])
    data = "﻿" + buf.getvalue() + "\r\n\r\n"
    path.write_bytes(data.encode("utf-8"))
