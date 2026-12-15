"""articulate asset generator: Westmark State University's catalogue, six partner colleges' catalogues and
agreements (in the registrar's rule language), transcripts, the legacy equivalency export, the statewide
course-description feed, appeals, faculty decisions, degree requirements, plus check_inputs/ and truth/.
Deterministic (random.Random seeds, no clock, no network). Stdlib only. From the assets folder:
    python3 -I gen/artgen.py
A reference evaluator implements the rules as the docs state them at each stage and writes truth/."""
import csv
import io
import itertools
import json
import os
import random
import shutil
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def csvt(header, rows):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\n")
    wr.writerow(header)
    wr.writerows(rows)
    return b.getvalue()


# ------------------------------------------------------------------------------------------------ catalogue
SUBJ = {  # our subject: (department, titles)
    "MATH": ("Mathematics", ["College Algebra", "Trigonometry", "Precalculus", "Calculus I", "Calculus II", "Calculus III",
                             "Statistics", "Linear Algebra", "Discrete Mathematics", "Differential Equations"]),
    "ENGL": ("English", ["Composition I", "Composition II", "Introduction to Literature", "Technical Writing",
                         "Creative Writing", "American Literature", "World Literature"]),
    "CHEM": ("Chemistry", ["General Chemistry I", "General Chemistry II", "Organic Chemistry I", "Organic Chemistry II",
                           "Introductory Chemistry", "Chemistry Laboratory I", "Chemistry Laboratory II"]),
    "BIOL": ("Biology", ["Principles of Biology I", "Principles of Biology II", "Human Anatomy", "Human Physiology",
                         "Microbiology", "Genetics", "Ecology"]),
    "PHYS": ("Physics", ["College Physics I", "College Physics II", "Physics for Engineers I", "Physics for Engineers II",
                         "Astronomy"]),
    "HIST": ("History", ["United States History I", "United States History II", "World Civilizations I",
                         "World Civilizations II", "History of the American West"]),
    "PSYC": ("Psychology", ["General Psychology", "Developmental Psychology", "Abnormal Psychology", "Social Psychology"]),
    "ECON": ("Economics", ["Principles of Microeconomics", "Principles of Macroeconomics", "Economic Statistics"]),
    "CS": ("Computer Science", ["Introduction to Programming", "Data Structures", "Computer Organization",
                                "Web Development", "Database Systems"]),
    "SOC": ("Sociology", ["Introduction to Sociology", "Social Problems", "Marriage and Family"]),
    "POLS": ("Political Science", ["American Government", "State and Local Government", "Comparative Politics"]),
    "SPAN": ("World Languages", ["Elementary Spanish I", "Elementary Spanish II", "Intermediate Spanish I"]),
    "COMM": ("Communication", ["Public Speaking", "Interpersonal Communication", "Media and Society"]),
    "ART": ("Art", ["Drawing I", "Design Foundations", "Art History Survey I", "Ceramics I"]),
    "MUS": ("Music", ["Music Appreciation", "Music Theory I", "Class Piano I"]),
}
GRADES = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"]
GRANK = {g: i for i, g in enumerate(GRADES)}   # lower index = better


def meets(grade, minimum):
    if grade == "P":
        return minimum is None or GRANK[minimum] >= GRANK["C"]
    if grade in ("W", "I", "F"):
        return False
    return minimum is None or GRANK[grade] <= GRANK[minimum]


class Course:
    def __init__(self, subj, num, title, credits):
        self.subj, self.num, self.title, self.credits = subj, num, title, credits

    @property
    def code(self):
        return f"{self.subj} {self.num}"


def our_catalogue():
    cat = {}
    for subj, (dept, titles) in SUBJ.items():
        for i, t in enumerate(titles):
            num = 1010 + 10 * i if i < 4 else 2010 + 10 * (i - 4)
            cr = 4 if subj in ("CHEM", "BIOL", "PHYS") and "Laboratory" not in t else (1 if "Laboratory" in t else 3)
            if subj == "MATH" and "Calculus" in t:
                cr = 4
            cat[f"{subj} {num}"] = Course(subj, num, t, cr)
    return cat


COLLEGES = [  # code, name, quarter?, subject spelling map
    ("CVCC", "Cedar Valley Community College", False, {}),
    ("LKCC", "Lakeshore Community College", True, {"MATH": "MTH", "ENGL": "WR", "CHEM": "CH", "BIOL": "BI", "HIST": "HST"}),
    ("RRCC", "Red Rock Community College", False, {"CS": "CSC", "COMM": "SPCH"}),
    ("BHTC", "Birch Hill Technical College", False, {"CS": "CIS", "ENGL": "ENG"}),
    ("NPCC", "North Pines Community College", True, {"MATH": "MAT", "PSYC": "PSY", "SPAN": "SPN"}),
    ("SMCC", "Sand Mesa Community College", False, {"BIOL": "BIO", "POLS": "PS"}),
]
TERMS_SEM = ["SP", "SU", "FA"]
TERMS_QTR = ["WI", "SP", "SU", "FA"]


def term_key(t):
    y, s = int(t[:4]), t[4:]
    return y * 10 + {"WI": 1, "SP": 2, "SU": 3, "FA": 4}[s]


class Rule:
    def __init__(self, rid, college, sources, target, minimum=None, frm=None, to=None):
        self.rid, self.college, self.sources, self.target = rid, college, sources, target
        self.minimum, self.frm, self.to = minimum, frm, to

    def text(self):
        s = " + ".join(self.sources) + f" => {self.target}"
        if self.minimum:
            s += f" min {self.minimum}"
        return s

    def active(self, term):
        return (self.frm is None or term_key(term) >= term_key(self.frm)) and (self.to is None or term_key(term) <= term_key(self.to))


def build(rng):
    ours = our_catalogue()
    colleges = {}
    for code, name, qtr, spell in COLLEGES:
        cat = {}
        for oc in ours.values():
            if rng.random() < .82:
                subj = spell.get(oc.subj, oc.subj)
                num = (oc.num // 10) - (90 if oc.num >= 2000 else 0) + rng.choice((0, 0, 1))
                num = 100 + (num % 100) if oc.num < 2000 else 200 + (num % 100)
                while f"{subj} {num}" in cat:
                    num += 1
                cr = oc.credits
                if qtr:
                    cr = {1: 2, 3: 5, 4: 5}[oc.credits]
                title = oc.title if rng.random() < .7 else oc.title.replace(" I", " 1").replace(" II", " 2").replace("Introduction to", "Intro to")
                cat[f"{subj} {num}"] = (Course(subj, num, title, cr), oc.code)
        # courses with no equivalent (to route to faculty / suggestions)
        extras = [("Survey of Oceanography", "SCI", 4), ("Introduction to Criminal Justice", "CJ", 3), ("Medical Terminology", "HLTH", 3),
                  ("Welding Fundamentals", "WELD", 4), ("Personal Finance", "BUS", 3), ("Film Appreciation", "FILM", 3),
                  ("Introduction to Philosophy", "PHIL", 3), ("Nutrition", "HLTH", 3), ("Business Mathematics", "BUS", 3),
                  ("Environmental Science", "SCI", 4)]
        for i, (t, subj, cr) in enumerate(rng.sample(extras, 6)):
            num = 101 + i * 3
            cat[f"{subj} {num}"] = (Course(subj, num, t, 5 if qtr and cr > 3 else (4 if qtr else cr)), None)
        colleges[code] = dict(name=name, qtr=qtr, cat=cat)
    return ours, colleges


UNARTICULATED = {"RRCC": ("CS 2010", "PSYC 1030"), "SMCC": ("ECON 1030",), "LKCC": ("COMM 1020",)}


def make_rules(rng, ours, colleges):
    """1:1 rules for every equivalent course; the first three chemistry courses only through two combinations that
    share course A (A + B => CHEM 1010, A + C => CHEM 1020); some art/music courses also give elective credit"""
    rules = {}
    n = 0
    for code, c in colleges.items():
        rs = []
        cat = c["cat"]
        chem = sorted(sc for sc, (crs, oc) in cat.items() if oc and oc.startswith("CHEM"))[:3]
        elect = {sc for sc, (crs, oc) in sorted(cat.items())
                 if oc and oc.split()[0] in ("ART", "MUS", "HIST") and sc not in chem and rng.random() < .5}
        by_ours = {}
        for sc, (crs, oc) in cat.items():
            if oc and sc not in chem and sc not in elect and oc not in ("CHEM 1010", "CHEM 1020"):
                by_ours.setdefault(oc, []).append(sc)
        unart = UNARTICULATED.get(code, ())
        for oc in sorted(by_ours):
            for sc in by_ours[oc]:
                if oc in unart:
                    continue
                n += 1
                minimum = rng.choice([None, None, "C-", "C", "C", "D"])
                rs.append(Rule(f"{code}-{n:04d}", code, [sc], oc, minimum))
        if len(chem) == 3:
            a, b, cc = chem
            n += 1
            rs.append(Rule(f"{code}-{n:04d}", code, [a, b], "CHEM 1010", "C"))
            n += 1
            rs.append(Rule(f"{code}-{n:04d}", code, [a, cc], "CHEM 1020", "C"))
            n += 1
            rs.append(Rule(f"{code}-{n:04d}", code, [b], "CHEM 1XXX"))
        for sc in sorted(elect):
            oc = cat[sc][1]
            if True:
                n += 1
                rs.append(Rule(f"{code}-{n:04d}", code, [sc], oc.split()[0] + " 1XXX"))
        rules[code] = rs
    return rules


def candidates(student_rows, rules):
    held = {(r["college"], r["course"]): r for r in student_rows}
    cand = []
    for col in sorted({k[0] for k in held}):
        for rule in rules.get(col, []):
            if all((col, x) in held for x in rule.sources):
                rows = [held[(col, x)] for x in rule.sources]
                if not all(meets(x["grade"], rule.minimum) for x in rows):
                    continue
                if not all(rule.active(x["term"]) for x in rows):
                    continue
                cand.append((rule, rows))
    return held, cand


def evaluate(student_rows, rules, colleges, ours, stage):
    """stage 'any' (s1-s4: every applicable rule), 'once' (s5: agreement order, each course used once), 'best' (s6+:
    most credit, then most degree-applicable credit, then the smallest sorted list of rule ids)"""
    held, cand = candidates(student_rows, rules)
    if stage == "any":
        chosen = cand
    elif stage == "once":
        used, chosen = set(), []
        for rule, rows in cand:
            ks = {(rule.college, x["course"]) for x in rows}
            if ks & used:
                continue
            used |= ks
            chosen.append((rule, rows))
    else:
        best = None
        for mask in range(1 << len(cand)):
            sel = [cand[i] for i in range(len(cand)) if mask >> i & 1]
            ks = [(r.college, x["course"]) for r, rows in sel for x in rows]
            if len(ks) != len(set(ks)):
                continue
            cr = sum(credit(c, ours, colleges) for c in sel)
            da = sum(credit(c, ours, colleges) for c in sel if "XXX" not in c[0].target)
            ids = sorted(c[0].rid for c in sel)
            key = (-cr, -da, ids)
            if best is None or key < best[0]:
                best = (key, sel)
        chosen = best[1]
        chosen.sort(key=lambda c: cand.index(c))
    used = {(rule.college, x["course"]) for rule, rows in chosen for x in rows}
    unused = sorted(k for k in held if k not in used)
    return chosen, unused


def credit(c, ours, colleges):
    rule, rows = c
    if "XXX" in rule.target:
        tot = sum(Fraction(int(x["credits"])) for x in rows)
        return tot * Fraction(2, 3) if colleges[rule.college]["qtr"] else tot
    return Fraction(ours[rule.target].credits)


def row_credit(c, ours, colleges):
    return f"{float(round(credit(c, ours, colleges), 2)):.2f}"


def total(chosen, ours, colleges, policy):
    """policy 'per-course' (s1 doc: each quarter course rounded to two decimals) or 'total' (s9: quarter credits summed
    per college, converted once, rounded to one decimal)"""
    t = Fraction(0)
    qtr = {}
    for c in chosen:
        rule, rows = c
        if "XXX" in rule.target and colleges[rule.college]["qtr"]:
            if policy == "per-course":
                t += Fraction(row_credit(c, ours, colleges))
            else:
                qtr[rule.college] = qtr.get(rule.college, 0) + sum(int(x["credits"]) for x in rows)
        else:
            t += credit(c, ours, colleges)
    for col, q in qtr.items():
        t += Fraction(str(round(float(Fraction(q) * Fraction(2, 3)) + 1e-9, 1)))
    return f"{float(t):.2f}"


TR_HDR = ["student_id", "college", "course", "term", "grade", "credits"]
EV_HDR = ["student_id", "source_courses", "target", "credits", "rule"]


def tr_csv(studs):
    return csvt(TR_HDR, [[r["student"], r["college"], r["course"], r["term"], r["grade"], r["credits"]] for s in studs for r in s])


def ev_rows(studs, rules, colleges, ours, stage):
    out = []
    for s in studs:
        ch, _ = evaluate(s, rules, colleges, ours, stage)
        for c in ch:
            out.append([s[0]["student"], " + ".join(x["course"] for x in c[1]), c[0].target, row_credit(c, ours, colleges), c[0].rid])
    return out


def sum_rows(studs, rules, colleges, ours, stage, policy):
    return [[s[0]["student"], total(evaluate(s, rules, colleges, ours, stage)[0], ours, colleges, policy)] for s in studs]


STOP = {"i", "ii", "1", "2", "to", "of", "and", "the", "for", "in", "a", "an", "intro", "introduction", "with", "on",
        "this", "course", "students", "topics", "include", "covers", "study"}


def words(t):
    return {x for x in "".join(ch.lower() if ch.isalnum() else " " for ch in t).split() if x not in STOP}


def tail(rng, ours, colleges, rules, studs, facts):
    sem = lambda s: not colleges[s[0]["college"]]["qtr"]
    has_elective = lambda s: any("XXX" in c[0].target for c in evaluate(s, rules, colleges, ours, "any")[0])
    overlap = lambda s: len(evaluate(s, rules, colleges, ours, "any")[0]) != len(evaluate(s, rules, colleges, ours, "once")[0])
    # ---- s1
    s1a = [s for s in studs if sem(s) and not overlap(s)]
    s1b = [s for s in studs if not sem(s) and not overlap(s) and not has_elective(s)]
    w(f"{CHK}/transcripts/s1-semester.csv", tr_csv(s1a))
    w(f"{CHK}/transcripts/s1-quarter-specific.csv", tr_csv(s1b))
    w(f"{TRU}/s1/evaluation_semester.csv", csvt(EV_HDR, ev_rows(s1a, rules, colleges, ours, "any")))
    w(f"{TRU}/s1/evaluation_quarter_specific.csv", csvt(EV_HDR, ev_rows(s1b, rules, colleges, ours, "any")))
    w(f"{TRU}/s1/summary_semester.csv", csvt(["student_id", "total_credits"], sum_rows(s1a, rules, colleges, ours, "any", "per-course")))
    w(f"{TRU}/s1/unmatched_semester.csv", csvt(["student_id", "course"],
                                               [[s[0]["student"], c] for s in s1a for _, c in evaluate(s, rules, colleges, ours, "any")[1]]))
    facts["s1"] = {"semester_students": len(s1a), "quarter_specific_students": len(s1b)}
    # ---- s2 legacy export (40k rows over 120 institutions)
    lr = random.Random(2019)
    rows, report, inst_rules = [], [], {}
    ourcodes = sorted(ours)
    rid = 100000
    for k in range(120):
        inst = f"I{k + 1:03d}"
        name = f"{lr.choice(['Ash', 'Bay', 'Clear', 'Dun', 'Elk', 'Fox', 'Glen', 'Hazel', 'Iron', 'Juniper', 'Kite', 'Larch'])}" \
               f"{lr.choice(['ford', 'wood', 'brook', 'field', 'ridge', 'haven', 'stone'])} {lr.choice(['Community College', 'College', 'Technical Institute', 'State College'])}"
        qtr = k % 7 == 3
        combos = 0
        for j in range(333 if k < 40 else 334):
            rid += 1
            oc = ours[lr.choice(ourcodes)]
            subj = oc.subj if lr.random() < .7 else oc.subj[:3]
            num = 100 + lr.randrange(0, 199)
            eq_subj, eq_crse = oc.subj, str(oc.num)
            mg = lr.choice(["", "", "C", "C-", "D", "C"])
            y = lr.randrange(2008, 2024)
            eff = f"{y}{lr.choice(['10', '20', '30'] if not qtr else ['05', '10', '20', '30'])}"
            end = "" if lr.random() < .8 else f"{y + lr.randrange(1, 6)}30"
            combo, notes = "", ""
            reason = None
            u = lr.random()
            if u < .012:
                eq_crse, reason = lr.choice(["", "TBD"]), "no-target"
            elif u < .022:
                eq_subj, eq_crse, reason = "NURS", str(lr.randrange(1000, 3000)), "unknown-target"
            elif u < .032:
                eff, reason = lr.choice([f"{y}50", f"{y}9", "UNKNOWN"]), "bad-term"
            elif u < .045:
                notes, reason = lr.choice(["SEE ADVISOR", "DEPT APPROVAL REQUIRED", "per memo 2014-07 check syllabus"]), "needs-review"
            rows.append([rid, inst, name, subj, num, oc.title, eq_subj, eq_crse, mg, eff, end, combo, notes])
            if reason:
                report.append([rid, reason])
            else:
                inst_rules.setdefault(inst, []).append(Rule(f"L{rid}", inst, [f"{subj} {num}"], f"{eq_subj} {eq_crse}", mg or None,
                                                             legacy_term(eff), legacy_term(end) if end else None))
        # a combination group whose members point at different targets (untranslatable) and one that is consistent
        for g, (t1, t2) in enumerate([(ourcodes[k % 50], ourcodes[k % 50]), (ourcodes[k % 50], ourcodes[(k + 7) % 50])], 1):
            grp = f"G{k + 1:03d}{g}"
            members = []
            for t in (t1, t2):
                rid += 1
                oc = ours[t]
                members.append(rid)
                rows.append([rid, inst, name, oc.subj, 250 + g * 10 + len(members), oc.title, oc.subj, str(oc.num), "C", "201830", "", grp, ""])
            if t1 != t2:
                report += [[m, "combo-mismatch"] for m in members]
            else:
                inst_rules.setdefault(inst, []).append(Rule(f"L{members[0]}", inst, [f"{ours[t1].subj} {250 + g * 10 + 1}", f"{ours[t1].subj} {250 + g * 10 + 2}"],
                                                             t1, "C", "2018FA", None))
    # duplicate source/target rows at the same institution: keep the first (later ones reported)
    seen = {}
    for r in rows:
        key = (r[1], r[3], r[4], r[6], r[7], r[9])
        if key in seen and r[11] == "" and not any(x[0] == r[0] for x in report):
            report.append([r[0], "duplicate"])
            inst_rules[r[1]] = [x for x in inst_rules.get(r[1], []) if x.rid != f"L{r[0]}"]
        seen.setdefault(key, r[0])
    LHDR = ["ROW_ID", "INST_CODE", "INST_NAME", "SUBJ", "CRSE", "CRSE_TITLE", "EQUIV_SUBJ", "EQUIV_CRSE", "MIN_GRADE", "EFF_TERM",
            "END_TERM", "COMBO_GRP", "NOTES"]
    w(f"{SAM}/legacy/equivalency-export.csv", csvt(LHDR, rows))
    report.sort()
    w(f"{TRU}/s2/legacy_report.csv", csvt(["row_id", "reason"], report))
    facts["s2"] = {"rows": len(rows), "untranslated": len(report), "reasons": {r: sum(1 for x in report if x[1] == r) for r in sorted({x[1] for x in report})}}
    # a held-out transcript from institution I017 (semester) evaluated with the translated rules
    inst = "I017"
    lcols = dict(colleges)
    lcols[inst] = dict(name="", qtr=False, cat={})
    lrules = {inst: inst_rules[inst]}
    hs = []
    hr = random.Random(17)
    for n in range(25):
        picks = hr.sample(inst_rules[inst], 6)
        srows = []
        for r in picks:
            for src in r.sources:
                t = hr.choice(["2017FA", "2019SP", "2021FA", "2023SP", "2025FA"])
                srows.append(dict(student=str(8100000 + n), college=inst, course=src, term=t,
                                  grade=hr.choice(["A", "B", "C", "C-", "D", "P"]), credits="3"))
        if ev_rows([srows], lrules, lcols, ours, "any") == ev_rows([srows], lrules, lcols, ours, "best"):
            hs.append(srows)
    w(f"{CHK}/transcripts/s2-legacy-I017.csv", tr_csv(hs))
    w(f"{TRU}/s2/evaluation_I017.csv", csvt(EV_HDR, ev_rows(hs, lrules, lcols, ours, "any")))
    # ---- s3 dated agreements
    dr = random.Random(2023)
    dated = {k: list(v) for k, v in rules.items()}
    changes = []
    for code in ("CVCC", "LKCC", "RRCC"):
        newlist = []
        for r in dated[code]:
            if len(r.sources) == 1 and "XXX" not in r.target and dr.random() < .12:
                r1 = Rule(r.rid, code, r.sources, r.target, r.minimum, None, "2023SU")
                r2 = Rule(r.rid + "B", code, r.sources, r.target, "B-" if r.minimum != "B-" else "B", "2023FA", None)
                newlist += [r1, r2]
                changes.append(r.rid)
            else:
                newlist.append(r)
        dated[code] = newlist
    for code, rs in dated.items():
        L = [f"# Articulation agreement: {colleges[code]['name']} -> Westmark State University (2026 consolidated, with dates)",
             f"agreement {code} \"{colleges[code]['name']}\"", f"system {'quarter' if colleges[code]['qtr'] else 'semester'}", ""]
        for r in rs:
            d = (f" from {r.frm}" if r.frm else "") + (f" to {r.to}" if r.to else "")
            L.append(f"{r.rid}: {r.text()}{d}")
        w(f"{SAM}/agreements-2026/{code.lower()}.agr", "\n".join(L) + "\n")
    s3 = [s for s in studs if s[0]["college"] in ("CVCC", "RRCC") and not overlap(s)]
    w(f"{CHK}/transcripts/s3-dated.csv", tr_csv(s3))
    w(f"{TRU}/s3/evaluation_dated.csv", csvt(EV_HDR, ev_rows(s3, dated, colleges, ours, "any")))
    diff = sum(1 for a, b in zip(ev_rows(s3, dated, colleges, ours, "any"), ev_rows(s3, rules, colleges, ours, "any")) if a != b)
    facts["s3"] = {"changed_rules": changes, "students": len(s3), "rows_differ_from_undated": diff}
    # ---- s4 feed and suggestions
    desc = {}
    feed = []
    for c in ours.values():
        d = f"{c.title}. " + DESCR.get(c.subj, "Foundational study in the subject.")
        desc[c.code] = d
        feed.append({"institution": "Westmark State University", "course": c.code, "title": c.title, "description": d})
    for code, col in colleges.items():
        for sc, (crs, oc) in sorted(col["cat"].items()):
            d = f"{crs.title}. " + (DESCR.get(oc.split()[0], "Foundational study in the subject.") if oc else EXTRA_DESCR.get(crs.title, "Applied course."))
            feed.append({"institution": col["name"], "course": sc, "title": crs.title, "description": d})
    w(f"{SAM}/feed/course-descriptions-2026.jsonl", "".join(json.dumps(x, sort_keys=True) + "\n" for x in feed))
    fd = {(x["institution"], x["course"]): x for x in feed}

    def suggest(col, course):
        x = fd[(colleges[col]["name"], course)]
        a = words(x["title"] + " " + x["description"])
        sc = []
        for oc in sorted(ours):
            b = words(ours[oc].title + " " + desc[oc])
            j = len(a & b) / len(a | b)
            if j >= .25:
                sc.append((-round(j, 6), oc))
        return [oc for _, oc in sorted(sc)[:3]]
    s4 = [s for s in studs if any(UNARTICULATED.get(r["college"]) and colleges[r["college"]]["cat"][r["course"]][1] in UNARTICULATED[r["college"]]
                                  for r in s) and not overlap(s)][:12]
    w(f"{CHK}/transcripts/s4-unarticulated.csv", tr_csv(s4))
    sg = []
    for s in s4:
        for col, crs in evaluate(s, rules, colleges, ours, "any")[1]:
            if not any(r.sources == [crs] or crs in r.sources for r in rules[col]):
                for k, oc in enumerate(suggest(col, crs), 1):
                    sg.append([s[0]["student"], crs, k, oc])
    w(f"{TRU}/s4/suggestions.csv", csvt(["student_id", "course", "rank", "suggested"], sg))
    facts["s4"] = {"students": len(s4), "suggestion_rows": len(sg)}
    # ---- s5 and s6: overlap students
    ov = [s for s in studs if overlap(s)]
    same = [s for s in ov if ev_rows([s], rules, colleges, ours, "once") == ev_rows([s], rules, colleges, ours, "best")]
    w(f"{CHK}/transcripts/s5-overlap.csv", tr_csv(same))   # file order and best allocation agree for these
    w(f"{TRU}/s5/evaluation_once.csv", csvt(EV_HDR, ev_rows(same, rules, colleges, ours, "once")))
    w(f"{CHK}/transcripts/s6-overlap.csv", tr_csv(ov))
    w(f"{TRU}/s6/evaluation_best.csv", csvt(EV_HDR, ev_rows(ov, rules, colleges, ours, "best")))
    w(f"{TRU}/s6/evaluation_best_semester.csv", csvt(EV_HDR, ev_rows(s1a, rules, colleges, ours, "best")))
    gain = [s[0]["student"] for s in ov if ev_rows([s], rules, colleges, ours, "once") != ev_rows([s], rules, colleges, ours, "best")]
    facts["s5"] = {"overlap_students": [s[0]["student"] for s in ov], "checked": [s[0]["student"] for s in same]}
    facts["s6"] = {"best_differs": gain}
    appeal_student = next(s for s in ov if any(r["college"] == "CVCC" for r in s) or True)
    # ---- s8 faculty queue and decisions
    route = {}
    for code, col in colleges.items():
        for sc, (crs, oc) in col["cat"].items():
            subj = sc.split()[0]
            if oc:
                route.setdefault(subj, SUBJ[oc.split()[0]][0])
    for subj, dept in (("SCI", "Biology"), ("CJ", "Sociology"), ("HLTH", "Biology"), ("BUS", "Economics"), ("FILM", "Communication")):
        route[subj] = dept
    w(f"{SAM}/docs/subject-routing.csv", csvt(["partner_subject", "department"], sorted([k, v] for k, v in route.items())))
    q = {}
    for s in studs:
        for col, crs in evaluate(s, rules, colleges, ours, "best")[1]:
            if any(crs in r.sources for r in rules[col]):
                continue   # has a rule, failed on grade/term: not a faculty question
            dept = route.get(crs.split()[0], "Registrar")
            q.setdefault((dept, col, crs), set()).add(s[0]["student"])
    qrows = [[d, col, crs, colleges[col]["cat"][crs][0].title, len(v)] for (d, col, crs), v in sorted(q.items())]
    w(f"{TRU}/s8/queue.csv", csvt(["department", "college", "course", "title", "students"], qrows))
    dec = []
    n = 0
    for (d, col, crs), v in sorted(q.items()):
        oc = colleges[col]["cat"][crs][1]
        if oc or len(v) >= 3:
            n += 1
            target = oc if oc else ("NO CREDIT" if n % 2 else f"{'BIOL' if d == 'Biology' else 'SOC' if d == 'Sociology' else 'ECON' if d == 'Economics' else 'COMM'} 1XXX")
            dec.append([f"FD-2026-{n:03d}", col, crs, target, "2022FA", f"{d} chair"])
    w(f"{SAM}/decisions/faculty-decisions-2026-07.csv", csvt(["decision_id", "college", "course", "decision", "effective_term", "decided_by"], dec))
    r8 = {k: list(v) for k, v in rules.items()}
    for d_ in dec:
        if d_[3] != "NO CREDIT":
            r8[d_[1]].append(Rule(d_[0], d_[1], [d_[2]], d_[3], None, d_[4], None))
    s8 = [s for s in studs if any(d_[1] == r["college"] and d_[2] == r["course"] for d_ in dec for r in s)][:30]
    w(f"{CHK}/transcripts/s8-decided.csv", tr_csv(s8))
    w(f"{TRU}/s8/evaluation_after_decisions.csv", csvt(EV_HDR, ev_rows(s8, r8, colleges, ours, "best")))
    facts["s8"] = {"queue_items": len(qrows), "decisions": len(dec), "students": len(s8)}
    # ---- s9 rounding on the total (quarter students with electives)
    s9 = [s for s in studs if not sem(s) and has_elective(s)]
    w(f"{CHK}/transcripts/s9-quarter-electives.csv", tr_csv(s9))
    w(f"{TRU}/s9/summary_total_rounding.csv", csvt(["student_id", "total_credits"], sum_rows(s9, rules, colleges, ours, "best", "total")))
    chg = [a[0] for a, b in zip(sum_rows(s9, rules, colleges, ours, "best", "total"), sum_rows(s9, rules, colleges, ours, "best", "per-course")) if a != b]
    w(f"{TRU}/s9/changed_students.txt", "\n".join(chg) + "\n")
    facts["s9"] = {"students": len(s9), "changed": len(chg)}
    # ---- s10 degree requirements
    progs = {
        "BS Biology": [("Composition", ["ENGL 1010"]), ("Quantitative", ["MATH 1040", "MATH 2010", "MATH 1030"]),
                       ("Chemistry I", ["CHEM 1010"]), ("Chemistry II", ["CHEM 1020"]), ("Biology core", ["BIOL 1010", "BIOL 1020"]),
                       ("Social science", ["PSYC 1010", "SOC 1010", "ECON 1010", "POLS 1010"])],
        "BA Psychology": [("Composition", ["ENGL 1010"]), ("Statistics", ["MATH 2010"]), ("Psychology core", ["PSYC 1010"]),
                          ("Science", ["BIOL 1010", "CHEM 1010", "PHYS 1010"]), ("Humanities", ["HIST 1010", "HIST 1020", "ENGL 1030", "ART 1030"])],
        "BS Computer Science": [("Composition", ["ENGL 1010"]), ("Calculus", ["MATH 1040"]), ("Programming", ["CS 1010"]),
                                ("Data structures", ["CS 1020"]), ("Science", ["PHYS 1010", "PHYS 1030", "CHEM 1010"]),
                                ("Speaking", ["COMM 1010"])],
    }
    L = ["program,requirement,courses"]
    for pg, reqs in progs.items():
        for rq, opts in reqs:
            L.append(f"{pg},{rq},{' '.join(opts)}")
    w(f"{SAM}/programs/requirements.csv", "\n".join(L) + "\n")
    pr = random.Random(10)
    prog_of = {s[0]["student"]: pr.choice(sorted(progs)) for s in studs}
    w(f"{SAM}/transcripts/students-programs.csv", csvt(["student_id", "program"], sorted(prog_of.items())))
    s10 = [s for s in studs if not overlap(s)][::6]
    w(f"{CHK}/transcripts/s10-requirements.csv", tr_csv(s10))
    out = []
    for s in s10:
        ch, _ = evaluate(s, rules, colleges, ours, "best")
        have = [c[0].target for c in ch]
        used = set()
        for rq, opts in progs[prog_of[s[0]["student"]]]:
            hit = next((o for o in opts if o in have and o not in used), "")
            if hit:
                used.add(hit)
            out.append([s[0]["student"], prog_of[s[0]["student"]], rq, hit])
    w(f"{TRU}/s10/requirements.csv", csvt(["student_id", "program", "requirement", "satisfied_by"], out))
    facts["s10"] = {"students": len(s10), "satisfied": sum(1 for r in out if r[3])}
    # ---- final review (2026-12-12): more check-time inputs and truth
    # s1: grade minimums (P meets C / C- / D and none; W, F, I never; D- fails D)
    gr = []
    single = [r for r in rules["CVCC"] if len(r.sources) == 1 and "XXX" not in r.target]
    plan = [("P", "C"), ("P", None), ("P", "D"), ("W", None), ("F", "D"), ("I", None), ("D", "C-"), ("D-", "D"),
            ("C-", "C-"), ("C", "C"), ("D", "D"), ("B", "C")]
    used_r = set()
    for k, (g, mn) in enumerate(plan):
        if k % 4 == 0:
            used_r = set()
        r = next(x for x in single if x.minimum == mn and x.rid not in used_r)
        used_r.add(r.rid)
        crs = r.sources[0]
        gr.append(dict(student=str(7990001 + k // 4), college="CVCC", course=crs, term="2024FA", grade=g,
                       credits=str(colleges["CVCC"]["cat"][crs][0].credits)))
    gs = [[x for x in gr if x["student"] == sid_] for sid_ in sorted({x["student"] for x in gr})]
    w(f"{CHK}/transcripts/s1-grades.csv", tr_csv(gs))
    w(f"{TRU}/s1/evaluation_grades.csv", csvt(EV_HDR, ev_rows(gs, rules, colleges, ours, "any")))
    w(f"{TRU}/s1/unmatched_quarter_specific.csv", csvt(["student_id", "course"],
                                                       [[s[0]["student"], c] for s in s1b for _, c in evaluate(s, rules, colleges, ours, "any")[1]]))
    w(f"{TRU}/s1/summary_quarter_specific.csv", csvt(["student_id", "total_credits"], sum_rows(s1b, rules, colleges, ours, "any", "per-course")))
    # s1: an agreement file with a typo on line 9 (no "=>")
    L = open(f"{SAM}/agreements/cvcc.agr").read().split("\n")
    assert ": " in L[8] and "=>" in L[8], L[8]
    L[8] = L[8].replace(" => ", " ")
    w(f"{CHK}/agreements-typo/cvcc.agr", "\n".join(L))
    facts["s1"]["typo_line"] = [9, L[8]]
    # s3: the explanation names the dated rule; quarter college under dated rules (WI terms)
    ex3 = next((s[0]["student"], c[0].rid) for s in s3 for c in evaluate(s, dated, colleges, ours, "any")[0] if c[0].rid.endswith("B"))
    s3q = [s for s in studs if s[0]["college"] == "LKCC" and not overlap(s)]
    w(f"{CHK}/transcripts/s3-dated-quarter.csv", tr_csv(s3q))
    w(f"{TRU}/s3/evaluation_dated_quarter.csv", csvt(EV_HDR, ev_rows(s3q, dated, colleges, ours, "any")))
    facts["s3"]["explain"] = list(ex3)
    facts["s3"]["quarter_students"] = len(s3q)
    facts["s3"]["quarter_wi_rows"] = sum(1 for s in s3q for r in s if r["term"].endswith("WI"))
    # s5: the explanation of a blocked rule names the rule that used the course first; unmatched after consume-once
    ex5 = None
    for s in same:
        held, cand = candidates(s, rules)
        chosen, _ = evaluate(s, rules, colleges, ours, "once")
        for rule, rows in cand:
            if (rule, rows) in chosen:
                continue
            ks = {(rule.college, x["course"]) for x in rows}
            blocker = next(c[0].rid for c in chosen if ks & {(c[0].college, x["course"]) for x in c[1]})
            ex5 = (s[0]["student"], rule.rid, blocker)
            break
        if ex5:
            break
    facts["s5"]["explain"] = list(ex5)
    w(f"{TRU}/s5/unmatched_once.csv", csvt(["student_id", "course"],
                                            [[s[0]["student"], c] for s in same for _, c in evaluate(s, rules, colleges, ours, "once")[1]]))
    # s6: totals of the semester overlap students (best allocation; s9 does not touch semester totals)
    ovs = [s for s in ov if sem(s)]
    w(f"{CHK}/transcripts/s6-overlap-semester.csv", tr_csv(ovs))
    w(f"{TRU}/s6/summary_best_semester_overlap.csv", csvt(["student_id", "total_credits"], sum_rows(ovs, rules, colleges, ours, "best", "per-course")))
    # s7: the unarticulated students' unmatched list without suggestions
    w(f"{TRU}/s7/unmatched_s4.csv", csvt(["student_id", "course"],
                                         [[s[0]["student"], c] for s in s4 for _, c in evaluate(s, rules, colleges, ours, "best")[1]]))
    # s8: the queue after the decisions (decided items, NO CREDIT included, leave the queue)
    decided = {(d_[1], d_[2]) for d_ in dec}
    w(f"{TRU}/s8/queue_after_decisions.csv", csvt(["department", "college", "course", "title", "students"],
                                                  [r for r in qrows if (r[1], r[2]) not in decided]))
    facts["s8"]["queue_after"] = sum(1 for r in qrows if (r[1], r[2]) not in decided)
    # s9: rows keep per-course values
    w(f"{TRU}/s9/evaluation_quarter_electives.csv", csvt(EV_HDR, ev_rows(s9, rules, colleges, ours, "best")))
    # s10: requirements for overlap students (best allocation first, then one course per requirement)
    out2 = []
    for s in ovs:
        ch, _ = evaluate(s, rules, colleges, ours, "best")
        have = [c[0].target for c in ch]
        used = set()
        for rq, opts in progs[prog_of[s[0]["student"]]]:
            hit = next((o for o in opts if o in have and o not in used), "")
            if hit:
                used.add(hit)
            out2.append([s[0]["student"], prog_of[s[0]["student"]], rq, hit])
    w(f"{TRU}/s10/requirements_overlap.csv", csvt(["student_id", "program", "requirement", "satisfied_by"], out2))
    docs(colleges, ours, facts, same)
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True) + "\n")
    print(json.dumps(facts)[:1500])


def legacy_term(code):
    y, t = code[:4], code[4:]
    return y + {"05": "WI", "10": "SP", "20": "SU", "30": "FA"}[t]


DESCR = {
    "MATH": "Functions, equations, graphs and problem solving with quantitative methods.",
    "ENGL": "Reading, writing and analysis of texts; essays and research writing.",
    "CHEM": "Atoms, bonding, reactions, stoichiometry and laboratory measurement.",
    "BIOL": "Cells, genetics, organisms, evolution and ecosystems with laboratory work.",
    "PHYS": "Mechanics, energy, waves and electricity with laboratory measurement.",
    "HIST": "Political, social and economic history and its sources.",
    "PSYC": "Behaviour, cognition, development and research methods in psychology.",
    "ECON": "Markets, prices, households, firms, national income and policy.",
    "CS": "Programming, algorithms, data and computing systems.",
    "SOC": "Society, groups, institutions and social change.",
    "POLS": "Government, institutions, elections and public policy.",
    "SPAN": "Spanish language listening, speaking, reading and writing.",
    "COMM": "Speaking, listening and communication in personal and public settings.",
    "ART": "Studio practice, visual design and the history of art.",
    "MUS": "Listening, notation, theory and performance of music.",
}
EXTRA_DESCR = {
    "Survey of Oceanography": "Ocean basins, currents, marine life and coastal processes.",
    "Introduction to Criminal Justice": "Police, courts, corrections and the criminal justice system.",
    "Medical Terminology": "Word parts and terms used in health care and medical records.",
    "Welding Fundamentals": "Safety, equipment and basic welding processes in the shop.",
    "Personal Finance": "Budgeting, credit, saving, insurance and investing for households.",
    "Film Appreciation": "Film history, genres and visual storytelling.",
    "Introduction to Philosophy": "Knowledge, ethics, mind and reasoning in philosophical texts.",
    "Nutrition": "Nutrients, diet, health and the biology of food.",
    "Business Mathematics": "Percentages, interest, payroll and quantitative problem solving for business.",
    "Environmental Science": "Ecosystems, pollution, resources and environmental policy.",
}


def docs(colleges, ours, facts, ov):
    w(f"{SAM}/docs/rule-language.md", """# Articulation rules (registrar's office, draft syntax, January 2026)

One file per partner college (agreements/<code>.agr), UTF-8. Lines starting with # are comments.

    agreement CVCC "Cedar Valley Community College"
    system semester            # or quarter
    CVCC-0012: MATH 121 => MATH 1030 min C
    CVCC-0140: CHEM 101 + CHEM 102 => CHEM 1010 min C
    CVCC-0145: ART 102 => ART 1XXX

- `<rule id>: <source> [+ <source> ...] => <target> [min <grade>]`. Sources are partner course codes ("SUBJ NUM"),
  the target is a Westmark course or an elective (`<SUBJ> 1XXX` / `2XXX`).
- A rule applies when the student has every source course with a grade that meets the minimum. Grades A to D- with
  +/-; P meets a minimum of C or lower; F, W and I never meet anything. No minimum = any passing grade (D- or better, or P).
- Credits awarded: the Westmark course's credits for a specific target (catalog/westmark-courses.csv); for an
  elective, the source courses' credits; quarter credits convert to semester credits at two-thirds, rounded to two
  decimals for each course.
- Every rule that applies is awarded.

Transcripts (transcripts/*.csv): student_id,college,course,term,grade,credits (credits in the college's own system;
terms YYYYSP, YYYYSU, YYYYFA and, for quarter colleges, YYYYWI).

Output of an evaluation:
- evaluation CSV: student_id,source_courses,target,credits,rule - one row per awarded rule, source courses joined
  with " + " in the order the rule lists them, credits with two decimals;
- summary CSV: student_id,total_credits (two decimals);
- unmatched CSV: student_id,course - every transcript course no awarded rule used;
- an explanation per student and course in plain words (which rule, why it applied or not).
""")
    w(f"{SAM}/docs/legacy-export.md", """# The legacy equivalency table (export from the old student system, 2019)

legacy/equivalency-export.csv, one row per equivalency, about 40,000 rows for 120 institutions:
ROW_ID, INST_CODE, INST_NAME, SUBJ, CRSE (the institution's course), CRSE_TITLE, EQUIV_SUBJ, EQUIV_CRSE (the
Westmark course), MIN_GRADE (blank = none), EFF_TERM, END_TERM (blank = open), COMBO_GRP (rows with the same group
are one many-to-one equivalency), NOTES.
Term codes: YYYY + 05 winter (quarter schools), 10 spring, 20 summer, 30 fall; 202330 = 2023FA.
Translate each row (or combination group) into a rule with id `L<ROW_ID>` (a group: the smallest ROW_ID) in a
rules file per institution. A row that cannot be translated goes to the report (row_id,reason), one line per row,
with one of these reasons:
- no-target: EQUIV_CRSE blank or TBD;
- unknown-target: the Westmark course does not exist in catalog/westmark-courses.csv;
- bad-term: EFF_TERM or END_TERM is not a valid term code;
- needs-review: NOTES asks for a person to decide (anything in NOTES);
- combo-mismatch: the rows of a combination group point at different Westmark courses (every row of the group);
- duplicate: the same institution, course, Westmark course and EFF_TERM as an earlier row (the later rows).
""")
    w(f"{SAM}/docs/agreements-2026.md", """# Agreements with dates (2026 consolidation)

agreements-2026/ holds the consolidated agreements. A rule may end with `from <TERM>` and/or `to <TERM>`; the rule
applies to a course taken in a term within that range (inclusive). A course's term decides, not today's date; for a
combination every source course must be in range. Rules without dates apply to every term.
""")
    w(f"{SAM}/notes/suggestions-request.txt", """From: transfer evaluation team lead
Date: 9 March 2026

Most of our appeals start with an "unmatched" course that has an obvious Westmark equivalent nobody wrote a rule for.
The statewide course-description feed (feed/course-descriptions-2026.jsonl, licensed to the registrar's office through
the state transfer consortium) has titles and descriptions for every public institution's courses, ours included.
For each unmatched course that no rule in its agreement mentions, could the tool suggest up to three Westmark courses for the evaluator to accept? Score:
words of title + description, lower-cased, split on anything not a letter or digit, without the stop words in
docs/suggestion-stopwords.txt; similarity = shared words / all words of the two (Jaccard); keep scores of at least
0.25, best first (ties by Westmark course code). Output: student_id,course,rank,suggested.
""")
    w(f"{SAM}/docs/suggestion-stopwords.txt", "\n".join(sorted(STOP)) + "\n")
    st = ov[0][0]["student"]
    w(f"{SAM}/notes/appeal-2026-03.txt", f"""Transfer credit appeal, student {st} (decided 30 March 2026 by the associate registrar)

The student's evaluation credited the same chemistry course twice: once inside "CHEM ... + CHEM ... => CHEM 1010"
and again inside "CHEM ... + CHEM ... => CHEM 1020". A transfer course can be used for credit once.
Decision for all evaluations from now on: each transcript course is consumed by at most one rule. Rules are tried in
the order they appear in the agreement file; a rule whose source courses include one already used does not apply.
""")
    w(f"{SAM}/notes/best-allocation.txt", """From: Registrar
Date: 20 April 2026

Using rules in file order costs students credit when an earlier combination blocks two later rules. From the summer
evaluations: choose the set of rules (each course used once) that gives the most transfer credit; if two sets give
the same credit, the one with more degree-applicable credit (specific Westmark courses; electives are not degree-
applicable); if still tied, the set whose sorted rule ids come first. Same output files.
""")
    w(f"{SAM}/notes/feed-licence-2026.txt", """From: state transfer consortium
To: registrar's office
Date: 2 June 2026
Subject: course-description feed licence

The consortium's course-description feed moves to a paid data service on 1 July 2026. Your office's licence was not
renewed. Under the licence terms, copies of the feed and data derived from it must be deleted by 30 June 2026 and
not used after that date.

Registrar's note: take the suggestions out of the tool and delete the feed and anything stored from it. Unmatched
courses will go to the departments instead (being set up).
""")
    w(f"{SAM}/docs/faculty-review.md", """# Faculty review of unmatched courses (from July 2026)

Every unmatched transcript course with no rule at all in its college's agreement (a course with a rule that failed on
grade or term is not a faculty question) goes into a review queue for the department that owns the subject
(docs/subject-routing.csv; subjects not listed go to "Registrar"). One queue line per college and course:
department,college,course,title,students (how many evaluated students hold it).
Department decisions come back as a CSV (decisions/*.csv): decision_id,college,course,decision,effective_term,
decided_by; decision is a Westmark course, an elective (SUBJ 1XXX) or NO CREDIT. An approved equivalency becomes a
rule of that college's agreement with the decision id as its rule id, applying from the effective term; NO CREDIT
takes the course out of the queue for good.
""")
    w(f"{SAM}/notes/appeal-2026-08.txt", """Transfer credit appeal (decided 12 August 2026 by the associate registrar)

The student, from a quarter-system college, quotes the published catalogue policy (Undergraduate Catalogue
2025-26, Transfer Credit, paragraph 4): "Quarter hours are converted to semester hours by multiplying the total
number of quarter hours accepted in transfer by two-thirds; the result is rounded to the nearest tenth of a semester
hour." Our evaluations converted and rounded each course and added the results (three 5-hour electives gave 9.99,
not 10.0).
Decision: follow the catalogue. A student's total converts the sum of quarter hours of electives from each quarter
college once and rounds to one decimal; evaluation rows keep each course's own conversion for information. Re-evaluate
every stored evaluation and list the students whose total changed.
""")
    w(f"{SAM}/docs/degree-requirements.md", """# Degree requirements (advising, September 2026)

programs/requirements.csv: program,requirement,courses (Westmark courses, space-separated, any one satisfies it).
Students' programs: transcripts/students-programs.csv. For each student, in the order the requirements are listed,
the requirement is satisfied by the first listed course the student received as transfer credit that has not
already satisfied an earlier requirement. Output: student_id,program,requirement,satisfied_by (blank if none).
""")


def main():
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(4848)
    ours, colleges = build(rng)
    rules = make_rules(rng, ours, colleges)
    facts = {}
    # catalogues
    w(f"{SAM}/catalog/westmark-courses.csv", csvt(["course", "title", "credits", "department"],
                                                  [[c.code, c.title, c.credits, SUBJ[c.subj][0]] for c in ours.values()]))
    for code, c in colleges.items():
        w(f"{SAM}/catalog/{code.lower()}-courses.csv", csvt(["course", "title", f"{'quarter' if c['qtr'] else 'semester'}_credits"],
                                                            [[sc, crs.title, crs.credits] for sc, (crs, oc) in sorted(c["cat"].items())]))
    # agreements in the rule language (s1: no dates)
    for code, rs in rules.items():
        L = [f"# Articulation agreement: {colleges[code]['name']} -> Westmark State University",
             f"agreement {code} \"{colleges[code]['name']}\"", f"system {'quarter' if colleges[code]['qtr'] else 'semester'}", ""]
        for r in rs:
            L.append(f"{r.rid}: {r.text()}")
        w(f"{SAM}/agreements/{code.lower()}.agr", "\n".join(L) + "\n")
    facts["rules"] = {k: len(v) for k, v in rules.items()}
    # transcripts
    studs = []
    sid = 7000100
    terms = ["2022FA", "2023SP", "2023FA", "2024SP", "2024FA", "2025SP", "2025FA"]
    for k in range(360):
        code = list(colleges)[k % 6]
        c = colleges[code]
        sid += rng.randrange(1, 9)
        courses = rng.sample(sorted(c["cat"]), rng.randrange(5, 11))
        # plant the A+B / A+C overlap for some students
        chem = sorted(sc for sc, (crs, oc) in c["cat"].items() if oc and oc.startswith("CHEM"))[:3]
        if k % 30 == 4:
            courses = list(dict.fromkeys(courses + chem))
        rows = []
        for crs in courses:
            t = rng.choice(terms)
            if c["qtr"] and t.endswith("FA") and rng.random() < .3:
                t = t[:4] + "WI"
            g = rng.choices(GRADES[:-1] + ["F", "P", "W"], weights=[8, 6, 6, 8, 6, 5, 6, 4, 3, 2, 1, 1, 2, 1])[0]
            rows.append(dict(student=str(sid), college=code, course=crs, term=t, grade=g, credits=str(c["cat"][crs][0].credits)))
        studs.append(rows)
    allrows = [r for s in studs for r in s]
    w(f"{SAM}/transcripts/transcripts-2026-spring.csv", csvt(["student_id", "college", "course", "term", "grade", "credits"],
                                                             [[r["student"], r["college"], r["course"], r["term"], r["grade"], r["credits"]] for r in allrows]))

    tail(rng, ours, colleges, rules, studs, facts)


if __name__ == "__main__":
    main()
