#!/usr/bin/env python3
"""quotecheck assets: Niamh's report/ folder (drafts, refs.json, page-split source texts, style rules) + truth.
Stdlib only, seeded, deterministic. python3 -I gen/make_assets.py --out <assets dir>"""
import argparse, csv, io, json, random, re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=".")
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for d in (S, T, C):
    d.mkdir(parents=True, exist_ok=True)


def w(p, text, enc="utf-8"):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding=enc, newline="\n") as f:
        f.write(text)


def rows_csv(header, rows):
    b = io.StringIO()
    cw = csv.writer(b, lineterminator="\n")
    cw.writerow(header)
    for r in rows:
        cw.writerow(r)
    return b.getvalue()


# ------------------------------------------------------------------ source documents (fictional agencies)
AREAS = ["Dublin City", "Dún Laoghaire-Rathdown", "Fingal", "South Dublin", "Cork City", "Galway City", "Limerick City",
         "Waterford City", "Kildare", "Meath", "Wicklow", "Louth", "Kilkenny", "Wexford", "Clare", "Tipperary",
         "Westmeath", "Sligo", "Donegal", "Kerry", "Mayo", "Laois", "Offaly", "Carlow", "Cavan", "Monaghan"]


def eur(x):
    return f"€{x:,.0f}"


class Doc:
    def __init__(self, key, publisher, title, issued, pages_n, rnd, front=0, messy=False):
        self.key, self.publisher, self.title, self.issued = key, publisher, title, issued
        self.front = front          # unnumbered/roman front pages before printed page 1
        self.messy = messy
        self.rnd = rnd
        self.pages = []             # list of list of sentences (body), index = pdf page - 1
        self.n = pages_n

    def printed(self, pdf_index):   # pdf page (1-based) -> printed page label
        if pdf_index <= self.front:
            return ["i", "ii", "iii", "iv", "v", "vi"][pdf_index - 1]
        return str(pdf_index - self.front)


BANKS = {
 "rents": [
  "The standardised average rent for new tenancies in {area} was {rent} per month in the {q} quarter of {yr}.",
  "Rents for new tenancies in {area} rose by {pct} per cent in the year to the {q} quarter of {yr}.",
  "Annual rent inflation in {a2} eased to {pct2} per cent, the slowest pace recorded in the county since {yr0}.",
  "Outside the five cities, the standardised average rent stood at {rent2} per month, {pct3} per cent higher than a year earlier.",
  "The gap between the most and least expensive counties widened to {gap} per month during {yr}.",
  "Rents for existing tenancies rose more slowly than rents for new tenancies, reflecting the effect of the rent pressure zone rules on sitting tenants.",
  "In {k} of the 26 counties the standardised rent for new tenancies exceeded {thr} per month for the first time.",
  "Quarter-on-quarter growth in {area} was {qoq} per cent, compared with {qoq2} per cent nationally.",
 ],
 "tenancies": [
  "A total of {ntn} new tenancies were registered in the {q} quarter of {yr}, the lowest quarterly figure since the register was established.",
  "The number of registered tenancies in {area} fell by {pct2} per cent year on year to {ntn2}.",
  "Notices of termination citing the landlord's intention to sell accounted for {share} per cent of all notices received.",
  "Some {nld} landlords deregistered in {yr}, while {nld2} new landlords registered over the same period.",
  "The median length of a tenancy ending in the quarter was {months} months.",
  "Registrations are recorded on the date the tenancy begins rather than the date the registration is received.",
  "Late registrations typically add between {lr1} and {lr2} per cent to a quarter's total over the following twelve months.",
 ],
 "delivery": [
  "Local authorities delivered {sh} new social homes in {yr} against a target of {sht}.",
  "Of the homes delivered, {build} were built directly, {acq} were acquired and the remainder were provided under long-term leasing.",
  "Delivery in {area} reached {pct4} per cent of the annual target, the highest of any local authority.",
  "Planning permission was granted for {perm} apartments in {yr}, but construction had commenced on fewer than half of them by year end.",
  "The average construction cost of a three-bedroom semi-detached social home was {cost} excluding land and VAT.",
  "The Department will publish revised delivery targets following the review of the national planning framework.",
  "Vacant property refurbishment grants were approved for {vac} homes, of which {vac2} had been completed by December.",
 ],
 "completions": [
  "There were {comp} new dwelling completions in {yr}, an increase of {pct} per cent on the previous year.",
  "Apartments accounted for {share} per cent of completions, up from {share2} per cent in {yr0}.",
  "Completions in {area} reached {comp2}, which remains well below the estimated level of structural demand.",
  "One-off houses made up {share3} per cent of all completions outside the Greater Dublin Area.",
  "The figures are based on new connections to the electricity network and may differ from local authority returns.",
  "Scheme developments of ten or more units accounted for the majority of completions in every region except the Border and the West.",
 ],
 "affordability": [
  "A single person on median earnings in {area} would need to spend {share} per cent of net income to rent a one-bedroom home.",
  "Some {share2} per cent of renting households spent more than a third of their disposable income on rent in {yr}.",
  "The affordability gap was widest for lone-parent households, at {gap2} per month.",
  "Only {k2} of the 26 counties had an average one-bedroom rent below thirty per cent of median single earnings.",
  "Households receiving housing assistance payments paid an average top-up of {topup} per month above the scheme limit.",
  "Measured against median earnings, rents in {a2} are now less affordable than in parts of Dublin.",
 ],
 "survey": [
  "{share} per cent of renters said they had moved at least once in the past three years.",
  "Asked about their main concern, {share2} per cent of respondents named the cost of rent and {share3} per cent the security of their tenancy.",
  "Fewer than one in {onein} renters aged 25 to 34 expected to own a home within five years.",
  "Respondents in {area} were the most likely to report problems with damp or mould, at {share4} per cent.",
  "The survey was carried out online between {mon} and {mon2} {yr} with a sample of {ns} adult renters.",
  "Results are weighted to the national population of renters by age, sex and region.",
 ],
 "credit": [
  "New mortgage lending for first-time buyers rose to €{meur} million in {yr}, {pct} per cent above the previous year.",
  "The average loan-to-income ratio for first-time buyers was {lti}, close to the macroprudential limit.",
  "Arrears of more than 90 days affected {share} per cent of buy-to-let mortgage accounts.",
  "Credit conditions for small landlords tightened over the period, with lenders reporting lower demand for buy-to-let finance.",
  "Household deposits grew by {pct2} per cent, while outstanding mortgage credit was broadly unchanged.",
 ],
 "policy": [
  "Rent controls alone cannot address a shortage that has its roots in two decades of under-supply.",
  "The Council recommends a permanent, cost-rental tenure delivered at scale by a public developer.",
  "Without a sustained increase in output, affordability will continue to deteriorate for renters on middle incomes.",
  "International experience suggests that security of tenure matters as much to renters as the level of rent.",
  "Housing policy has relied too heavily on demand-side subsidies that are capitalised into prices.",
  "A long-term rental sector needs institutional and non-profit providers alongside small landlords.",
 ],
}
TOPICS = {"ohs2025rents": ["rents", "tenancies"], "rtr2025q2": ["tenancies", "rents"],
          "dhld2024plan": ["delivery", "completions"], "ohs2024completions": ["completions", "delivery"],
          "ham2025": ["affordability", "rents"], "lgo2025survey": ["survey", "affordability"],
          "ohs2019rents": ["rents", "tenancies"], "cbr2023bulletin": ["credit", "affordability"],
          "nesc2022": ["policy", "affordability"]}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November"]


def fill_v(t, rnd, yr):
    area = rnd.choice(AREAS)
    v = dict(area=area, a2=rnd.choice([a for a in AREAS if a != area]), q=rnd.choice(["first", "second", "third", "fourth"]),
             yr=yr, yr0=yr - rnd.randint(3, 8), rent=eur(rnd.randint(1100, 2400)), rent2=eur(rnd.randint(1050, 1500)),
             pct=f"{rnd.uniform(2.0, 12.5):.1f}", pct2=f"{rnd.uniform(0.5, 6.0):.1f}", pct3=f"{rnd.uniform(4.0, 11.0):.1f}",
             pct4=f"{rnd.randint(70, 128)}", gap=eur(rnd.randint(900, 1400)), gap2=eur(rnd.randint(180, 420)),
             k=rnd.randint(4, 12), k2=rnd.randint(2, 6), thr=eur(rnd.choice([1500, 1750, 2000])),
             qoq=f"{rnd.uniform(0.4, 3.9):.1f}", qoq2=f"{rnd.uniform(0.2, 2.1):.1f}", ntn=f"{rnd.randint(9000, 19000):,}",
             ntn2=f"{rnd.randint(4000, 60000):,}", share=rnd.randint(11, 58), share2=rnd.randint(12, 47),
             share3=rnd.randint(9, 33), share4=rnd.randint(14, 31), nld=f"{rnd.randint(2500, 6500):,}",
             nld2=f"{rnd.randint(900, 2400):,}", months=rnd.randint(19, 44), lr1=rnd.randint(3, 5), lr2=rnd.randint(7, 11),
             sh=f"{rnd.randint(7000, 11000):,}", sht=f"{rnd.randint(9000, 12000):,}", build=f"{rnd.randint(4000, 7000):,}",
             acq=f"{rnd.randint(600, 1800):,}", perm=f"{rnd.randint(14000, 30000):,}", cost=eur(rnd.randint(330000, 420000)),
             vac=f"{rnd.randint(1500, 4200):,}", vac2=f"{rnd.randint(300, 1400):,}", comp=f"{rnd.randint(28000, 34000):,}",
             comp2=f"{rnd.randint(900, 4200):,}", topup=eur(rnd.randint(120, 380)), onein=rnd.choice(["three", "four", "five"]),
             mon=rnd.choice(MONTHS[:6]), mon2=rnd.choice(MONTHS[6:]), ns=f"{rnd.randint(1500, 3200):,}",
             meur=f"{rnd.randint(4200, 6800):,}", lti=f"{rnd.uniform(3.1, 3.9):.2f}")
    return t.format(**v), v


def sentences_for(doc, pno, rnd):
    """topic sentences with numbers; deterministic per page"""
    yr = int(doc.issued[:4]) - (1 if doc.key in ("dhld2024plan", "ohs2024completions", "ohs2019rents") else 0)
    if doc.key == "ohs2025rents":
        yr = 2025
    pool = []
    for t in TOPICS[doc.key]:
        pool += [(t, x) for x in BANKS[t]]
    rnd.shuffle(pool)
    n = rnd.randint(6, 8)
    out = []
    for t, x in pool[:n]:
        txt, v = fill_v(x, rnd, yr)
        INFO[(doc.key, txt)] = (t, BANKS[t].index(x), v)
        out.append(txt)
    return out


INFO = {}


def build_doc(key, publisher, title, issued, pages_n, seed, front=0, messy=False, topics=None):
    rnd = random.Random(seed)
    d = Doc(key, publisher, title, issued, pages_n, rnd, front, messy)
    if topics:
        TOPICS[key] = topics
    for p in range(1, pages_n + 1):
        if p <= front:
            d.pages.append([f"{title}", "Contents" if p == 2 else "Foreword" if p == 3 else publisher,
                            "This publication is provisional and subject to revision."])
        else:
            d.pages.append(sentences_for(d, p, rnd))
    return d


LIG = {"fi": "ﬁ", "fl": "ﬂ"}


def layout_page(doc, pdf_index, width=88):
    """pdftotext -layout style text of one page: running header, wrapped body, page footer."""
    rnd = random.Random(hash((doc.key, pdf_index)) & 0xffffffff)
    lines = []
    hdr = f"{doc.publisher}"
    lines.append(hdr + " " * max(2, width - len(hdr) - len(doc.title)) + doc.title)
    lines.append("")
    para = []
    body = doc.pages[pdf_index - 1]
    chunks = [body[i:i + 3] for i in range(0, len(body), 3)]
    for ch in chunks:
        text = " ".join(ch)
        if doc.messy:
            text = text.replace("'", "’")
            for a, b in LIG.items():
                text = text.replace(a, b)
        words = text.split(" ")
        cur = ""
        for wd in words:
            if len(cur) + 1 + len(wd) > width - 6:
                if doc.messy and "-" in wd.strip(".,") and len(cur) + 1 + wd.index("-") + 1 <= width - 6:
                    h = wd.index("-")
                    lines.append("     " + cur + " " + wd[:h + 1])
                    cur = wd[h + 1:]
                    continue
                if doc.messy and len(wd) > 9 and wd.isalpha() and len(cur) + 6 < width - 6:
                    cut = len(wd) // 2
                    lines.append("     " + cur + " " + wd[:cut] + "-")
                    cur = wd[cut:]
                    continue
                lines.append("     " + cur)
                cur = wd
            else:
                cur = (cur + " " + wd) if cur else wd
        if cur:
            lines.append("     " + cur)
        lines.append("")
    lines.append("")
    pl = doc.printed(pdf_index)
    lines.append(" " * (width // 2 - 1) + pl)
    return "\n".join(lines) + "\n\f"


def write_source(doc, base):
    for i in range(1, doc.n + 1):
        w(base / doc.key / f"page-{i:03d}.txt", layout_page(doc, i))
    meta = {"key": doc.key, "pdf": f"{doc.key}.pdf", "pages": doc.n,
            "extracted_with": "pdftotext -layout 24.02.0, one file per PDF page (page-NNN.txt = PDF page NNN)",
            "printed_page_1_is_pdf_page": doc.front + 1}
    w(base / doc.key / "source.json", json.dumps(meta, indent=1) + "\n")


DOCS = [
    build_doc("ohs2025rents", "Office for Housing Statistics", "Rent Index Q2 2025", "2025-08-14", 18, 101),
    build_doc("rtr2025q2", "Residential Tenancies Register", "Quarterly Tenancy Report Q2 2025", "2025-09-02", 12, 102),
    build_doc("dhld2024plan", "Department of Housing and Local Development", "Housing Delivery Progress Report 2024",
              "2025-03-28", 26, 103, front=4),
    build_doc("ohs2024completions", "Office for Housing Statistics", "New Dwelling Completions 2024", "2025-02-12", 10, 104),
    build_doc("ham2025", "Institute for Housing Affordability", "Housing Affordability Monitor 2025", "2025-06-30", 14, 105),
    build_doc("lgo2025survey", "Local Government Observatory", "Renters' Experience Survey 2025", "2025-05-20", 9, 106),
]
MESSY = [
    build_doc("ohs2019rents", "Office for Housing Statistics", "Rent Index Q4 2019", "2020-02-11", 16, 201, messy=True),
    build_doc("cbr2023bulletin", "Central Bank Research Unit", "Household Credit Bulletin 2023/4", "2023-11-29", 20, 202,
              front=2, messy=True),
    build_doc("nesc2022", "National Economic Council", "Housing Policy Review", "2022-10-05", 22, 203, messy=True),
]
for d in DOCS:
    write_source(d, S / "report/sources")
for d in MESSY:
    write_source(d, S / "report/sources_old_pdfs")

ALLD = {d.key: d for d in DOCS + MESSY}


# ------------------------------------------------------------------ refs.json (CSL-JSON as Better BibTeX exports it)
def csl(d):
    y, m, dd = d.issued.split("-")
    return {"id": d.key, "type": "report", "title": d.title, "publisher": d.publisher,
            "author": [{"literal": d.publisher}], "issued": {"date-parts": [[int(y), int(m), int(dd)]]},
            "publisher-place": "Dublin", "language": "en-IE"}


refs = [csl(d) for d in DOCS + MESSY]
refs.append({"id": "byrne2021renting", "type": "article-journal", "title": "Generation rent and the limits of tenure policy",
             "author": [{"family": "Byrne", "given": "Aoife"}], "container-title": "Irish Housing Review", "volume": "14",
             "issue": "2", "page": "45-71", "issued": {"date-parts": [[2021]]}})
w(S / "report/refs.json", json.dumps(refs, indent=2, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ Niamh's report model
SECTIONS = ["Introduction", "Rents in the main cities", "Beyond Dublin", "Supply and completions", "Who is renting",
            "Affordability", "Policy options", "Conclusion"]
def norm(t):
    t = t.replace("’", "'").replace("“", '"').replace("”", '"')
    for a, b in LIG.items():
        t = t.replace(b, a)
    return re.sub(r"\s+", " ", t).strip()


def page_text(d, pdf):
    return norm(" ".join(d.pages[pdf - 1]))


def occurrences(d, q):
    nq = norm(q)
    return [p for p in range(1, d.n + 1) if nq in page_text(d, p)]


QN = {"first": "1", "second": "2", "third": "3", "fourth": "4"}
# paraphrase templates for numbers: (topic, template index) -> (var, text with {N} for the number)
PARA = {
    ("rents", 0): ("rent", "new lettings in {area} averaged {N} a month in Q{qn} {yr}"),
    ("rents", 1): ("pct", "new-tenancy rents in {area} rose by {N} over the year"),
    ("rents", 2): ("pct2", "annual rent inflation in {a2} slowed to {N}"),
    ("rents", 3): ("rent2", "the standardised rent outside the five cities reached {N} a month"),
    ("rents", 7): ("qoq", "rents in {area} rose {N} in a single quarter"),
    ("tenancies", 0): ("ntn", "only {N} new tenancies were registered in Q{qn} {yr}"),
    ("tenancies", 2): ("share", "{N} of termination notices gave the landlord's intention to sell as the reason"),
    ("tenancies", 3): ("nld", "{N} landlords left the register in {yr}"),
    ("tenancies", 4): ("months", "the median tenancy that ended lasted just {N} months"),
    ("delivery", 0): ("sh", "local authorities delivered {N} new social homes in {yr}"),
    ("delivery", 4): ("cost", "a three-bedroom social home cost {N} to build, excluding land and VAT"),
    ("completions", 0): ("comp", "{N} new homes were completed in {yr}"),
    ("completions", 1): ("share", "apartments made up {N} of completions"),
    ("affordability", 0): ("share", "a single earner in {area} would need {N} of net income for a one-bedroom home"),
    ("affordability", 1): ("share2", "{N} of renting households spent more than a third of disposable income on rent in {yr}"),
    ("affordability", 4): ("topup", "tenants on housing assistance paid an average top-up of {N} a month"),
    ("survey", 0): ("share", "{N} of renters had moved at least once in three years"),
    ("survey", 3): ("share4", "{N} of renters in {area} reported damp or mould"),
    ("credit", 0): ("meur", "first-time buyer lending reached €{N} million in {yr}"),
    ("credit", 1): ("lti", "the average first-time buyer borrowed {N} times income"),
}
PCT_VARS = {"pct", "pct2", "pct3", "qoq", "share", "share2", "share3", "share4"}

PROSE = [
    "This pattern matters because the policy debate still treats rent pressure as a Dublin problem.",
    "The picture outside the capital is more uneven than the national averages suggest.",
    "Commuter counties have absorbed much of the overflow from Dublin, and their rents now track the capital's with a lag of about a year.",
    "Smaller cities have seen the sharpest change in the past five years.",
    "None of these figures captures informal lettings, which are thought to be common in rural areas.",
    "We return to the question of supply in the next section.",
    "The data have limits: registrations lag lettings, and some tenancies are never registered at all.",
    "For renters, the level of rent is only part of the story; security of tenure is the other part.",
    "This section draws on administrative data and on one recent survey.",
    "What follows sets out three options and their likely costs.",
    "Taken together, the evidence points in the same direction.",
    "It is worth separating the short-term effects of interest rates from the longer-run shortfall in building.",
]
HEDGES = ["may", "around", "appears to", "is likely to", "up to", "about", "suggests that", "probably"]
CLAIMS = [  # (hedged text as in draft 4, hedge word, text with the hedge dropped)
    ("Rent pressure may now be greater in the regional cities than in Dublin itself.", "may",
     "Rent pressure is now greater in the regional cities than in Dublin itself."),
    ("The fall in new tenancies appears to reflect landlords leaving the market rather than fewer people renting.",
     "appears to", "The fall in new tenancies reflects landlords leaving the market rather than fewer people renting."),
    ("Without new supply, rents outside Dublin are likely to rise by a further 8 per cent by 2027.", "are likely to", None),
    ("Cost-rental homes could house up to 3,750 households a year if delivery reached the targets.", "up to", None),
    ("Renters on middle incomes may be the group most exposed to the next round of increases.", "may",
     "Renters on middle incomes are the group most exposed to the next round of increases."),
    ("The rent pressure zone rules appear to have slowed growth for sitting tenants but not for new lettings.",
     "appear to", None),
    ("Affordability in the commuter belt has deteriorated faster than in the capital.", None, None),
    ("A public developer is the most credible route to building at the scale needed.", None, None),
]


class Draft:
    def __init__(self, title, date):
        self.lines = ["---", f"title: \"{title}\"", "author: Niamh O'Doherty",
                      "institute: Housing and Communities Research Institute (working draft)", f"date: {date}",
                      "bibliography: refs.json", "csl: chicago-author-date.csl", "lang: en-IE", "---", ""]

    def add(self, text):
        self.lines.append(text)
        self.lines.append("")
        return len(self.lines) - 1

    def text(self):
        return "\n".join(self.lines) + "\n"


def make_items(rnd, docs, n_per_section=4):
    """the report's cited sentences, as objects with expected outcomes"""
    items = []
    for d in docs:
        pass
    return items


def cite_item(rnd, d, kind, used):
    """returns dict(text, key, locator, kind, expected) for one citing sentence"""
    for _ in range(150):
        p = rnd.randint(d.front + 1, d.n)
        s = rnd.choice(d.pages[p - 1])
        if s in used:
            continue
        info = INFO[(d.key, s)]
        if kind.startswith("quote"):
            q = s.rstrip(".")
            if "," in q and len(q.split()) > 18:
                q = q.split(",")[0]
            if len(q.split()) < 7 or len(occurrences(d, q)) != 1:
                continue
            used.add(s)
            lead = rnd.choice(["As the {pub} put it,", "The {pub} is explicit:", "In the words of the {pub},",
                               "The {short} puts it plainly:", "According to the {pub},", "The {short} says:"])
            lead = lead.format(pub=d.publisher, short=d.title)
            if kind == "quote_ok":
                return dict(text=f"{lead} “{q}”", key=d.key, loc=d.printed(p), kind=kind, q=q, page=p)
            if kind == "quote_wrong_page":
                wp = rnd.choice([x for x in range(d.front + 1, d.n + 1) if abs(x - p) > 1])
                return dict(text=f"{lead} “{q}”", key=d.key, loc=d.printed(wp), kind=kind, q=q, page=p,
                            found=d.printed(p))
            if kind == "quote_not_found":
                mq = misquote(q)
                if mq == q or occurrences(d, mq):
                    continue
                return dict(text=f"{lead} “{mq}”", key=d.key, loc=d.printed(p), kind=kind, q=mq, page=p)
        else:
            key = (info[0], info[1])
            if key not in PARA:
                continue
            var, tpl = PARA[key]
            v = dict(info[2])
            num = v[var]
            used.add(s)
            v["qn"] = QN[v["q"]]
            is_pct = var in PCT_VARS
            if kind == "number_ok":
                shown = (f"{num}%" if rnd.random() < 0.5 else f"{num} per cent") if is_pct else str(num)
            elif kind == "number_mismatch":
                if isinstance(num, int) or str(num).isdigit():
                    bad = int(num) + rnd.choice([-3, -2, 2, 3])
                elif "." in str(num) and not str(num).startswith("€"):
                    bad = f"{float(num) + rnd.choice([-0.4, -0.2, 0.2, 0.3]):.{len(str(num).split('.')[1])}f}"
                else:
                    digits = re.sub(r"[^\d]", "", str(num))
                    newd = str(int(digits) + rnd.choice([-1, 1]) * 10 ** max(1, len(digits) - 3))
                    bad = ("€" if str(num).startswith("€") else "") + f"{int(newd):,}"
                shown = (f"{bad}%" if rnd.random() < 0.5 else f"{bad} per cent") if is_pct else str(bad)
            elif kind == "number_rounded":
                if not ("." in str(num) and is_pct):
                    used.discard(s)
                    continue
                shown = f"about {round(float(num))} per cent"
            v.pop(var)
            body = tpl.replace("{N}", "{__N}").format(__N=shown, **v)
            body = body[0].upper() + body[1:]
            return dict(text=body, key=d.key, loc=d.printed(p), kind=kind, shown=shown, page=p, num=str(num))
    raise RuntimeError("no item")


def misquote(q):
    swaps = [("rose by", "rose to"), ("lowest", "highest"), ("more slowly", "faster"), ("fewer than half", "half"),
             ("widened", "narrowed"), ("most likely", "least likely"), ("remains well below", "remains below"),
             ("cannot address", "cannot fully address"), ("too heavily", "heavily"), ("tightened", "eased"),
             ("eased", "fell"), ("the slowest", "the fastest"), ("matters as much", "matters more"),
             ("for the first time", "again"), ("fell by", "rose by"), ("only", "just"), ("Some ", "About ")]
    for a, b in swaps:
        if a in q:
            return q.replace(a, b, 1)
    return q


def build_report(rnd):
    """sections -> list of paragraphs -> list of parts; a part is prose or a cite item"""
    used = set()
    prose = PROSE[:]
    rnd.shuffle(prose)
    prose_it = iter(prose * 12)
    plan = []
    kinds = (["quote_ok"] * 12 + ["quote_wrong_page"] * 4 + ["quote_not_found"] * 4 + ["number_ok"] * 10 +
             ["number_mismatch"] * 4 + ["number_rounded"] * 3 + ["paraphrase"] * 6)
    rnd.shuffle(kinds)
    clean = DOCS
    for si, sec in enumerate(SECTIONS):
        paras = []
        for k in range(rnd.randint(5, 7)):
            parts = []
            if rnd.random() < 0.6:
                parts.append(next(prose_it))
            if kinds:
                kind = kinds.pop()
                d = rnd.choice(clean + MESSY[:2]) if kind.startswith("quote") else rnd.choice(clean)
                if kind == "paraphrase":
                    p = rnd.randint(d.front + 1, d.n)
                    parts.append(dict(text=rnd.choice(["Pressure is spreading well beyond the capital",
                                                       "The trend is similar in most regions",
                                                       "Supply has not kept pace with household formation",
                                                       "Older renters are a growing share of the market"]),
                                      key=d.key, loc=d.printed(p), kind="paraphrase", page=p, see=True))
                else:
                    pool = (clean + MESSY[:2]) if kind.startswith("quote") else clean
                    for _try in range(20):
                        try:
                            parts.append(cite_item(rnd, d, kind, used))
                            break
                        except RuntimeError:
                            d = rnd.choice(pool)
            if rnd.random() < 0.4:
                parts.append(next(prose_it))
            paras.append(parts)
        plan.append((sec, paras))
    return plan, used


def citation(it):
    pre = "see " if it.get("see") else ""
    loc = it["loc"]
    if "-" in loc:
        return f"[{pre}@{it['key']}, pp. {loc}]"
    return f"[{pre}@{it['key']}, p. {loc}]" if loc else f"[{pre}@{it['key']}]"


def render(plan, title, date, extras=True, claims=None):
    """returns Draft, list of (line, item) for cite items, list of claim rows"""
    dr = Draft(title, date)
    cites = []
    claim_rows = []
    for si, (sec, paras) in enumerate(plan):
        dr.add(f"# {sec}")
        for parts in paras:
            txt, its = [], []
            for part in parts:
                if isinstance(part, str):
                    txt.append(part)
                else:
                    txt.append(part["text"] + " " + citation(part) + ".")
                    its.append(part)
            ln = dr.add(" ".join(txt))
            cites += [(ln, it) for it in its]
        if extras and si == 1:
            for it in MESSY_ITEMS:
                ln = dr.add(f"{it['lead']} \u201c{it['q']}\u201d {citation(it)}.")
                cites.append((ln, it))
        if extras and si == 2:
            ln = dr.add("Several commentators have made the same point [@byrne2021renting, p. 52; @ohs2025rents].")
            cites += [(ln, dict(key="byrne2021renting", loc="52", kind="paraphrase")),
                      (ln, dict(key="ohs2025rents", loc="", kind="no_locator"))]
            d = DOCS[0]
            q = [x for x in d.pages[7] if len(occurrences(d, x.rstrip("."))) == 1][0].rstrip(".")
            ln = dr.add(f"The release is explicit about this: \u201c{q}\u201d [@{d.key}, pp. "
                        f"{d.printed(7)}-{d.printed(8)}].")
            cites.append((ln, dict(key=d.key, loc=f"{d.printed(7)}-{d.printed(8)}", kind="quote_ok", q=q, page=8)))
        if extras and si == 4:
            ln = dr.add("Earlier work found similar patterns in the 2010s [@murphy2019, p. 3].")
            cites.append((ln, dict(key="murphy2019", loc="3", kind="unknown_key")))
            ln = dr.add("@lgo2025survey [p. 4] is the only source that asks renters directly.")
            cites.append((ln, dict(key="lgo2025survey", loc="4", kind="paraphrase")))
        if extras and si == 6:
            ln = dr.add("> These estimates are provisional and are revised as late registrations are processed "
                        f"[-@{DOCS[1].key}, p. 3].")
            cites.append((ln, dict(key=DOCS[1].key, loc="3", kind="paraphrase")))
        if claims:
            for sec_i, ctext, cited, idx in claims:
                if sec_i == si:
                    dr.lines.append("::: claim")
                    body = (ctext.rstrip(".") + " " + citation(cited) + ".") if cited else ctext
                    dr.lines.append(body)
                    dr.lines.append(":::")
                    dr.lines.append("")
                    ln = len(dr.lines) - 2
                    claim_rows.append((ln, sec, ctext, cited["key"] if cited else "", idx))
                    if cited:
                        cites.append((ln, cited))
    return dr, cites, claim_rows


def raw_join(txt):
    return re.sub(r"\s+", " ", " ".join(l.strip() for l in txt.replace("\f", "").splitlines()[1:]))


def messy_items(rnd):
    out = []
    for d in MESSY:
        cands = []
        for p in range(d.front + 1, d.n + 1):
            raw = raw_join(layout_page(d, p))
            for s_ in d.pages[p - 1]:
                q = s_.rstrip(".")
                if len(q.split()) < 8 or len(occurrences(d, q)) != 1:
                    continue
                if q not in raw:     # naive matching fails: ligature, curly apostrophe or a broken word
                    cands.append((p, q))
        rnd.shuffle(cands)
        for p, q in cands[:2]:
            out.append(dict(key=d.key, loc=d.printed(p), kind="quote_ok", q=q, page=p,
                            lead=f"The older {d.publisher} report already said so:"))
        for p, q in cands[2:]:
            mq = misquote(q)
            if mq != q and not occurrences(d, mq):
                out.append(dict(key=d.key, loc=d.printed(p), kind="quote_not_found", q=mq, page=p,
                                lead=f"As the {d.publisher} argued,"))
                break
    return out


rnd = random.Random(2025)
MESSY_ITEMS = messy_items(random.Random(31))
plan3, used = build_report(rnd)
d3, cites3, _ = render(plan3, "Rent pressure outside Dublin (draft 3)", "2025-10-03")
w(S / "report/drafts/rent-pressure-draft3.md", d3.text())


# ------------------------------------------------------------------ reference checker (QA side): truth from the files
_PAGES = {}


def load_pages(folder, key):
    if (folder, key) in _PAGES:
        return _PAGES[(folder, key)]
    _PAGES[(folder, key)] = _load_pages(folder, key)
    return _PAGES[(folder, key)]


def _load_pages(folder, key):
    base = folder / key
    if not base.exists():
        return None, None
    meta = json.loads((base / "source.json").read_text(encoding="utf-8"))
    pages = []
    for i in range(1, meta["pages"] + 1):
        pages.append((base / f"page-{i:03d}.txt").read_text(encoding="utf-8"))
    return pages, meta


def clean_page(txt):
    """drop running header + page-number footer, join hyphenated line ends (both readings kept), normalise"""
    lines = [l for l in txt.replace("\f", "").splitlines()]
    body = [l.strip() for l in lines[1:] if l.strip() and not re.fullmatch(r"\s*[0-9ivx]+\s*", l)]
    joined_a, joined_b = "", ""
    for l in body:
        if joined_a.endswith("-"):
            joined_a = joined_a[:-1] + l          # hyphen removed (soft)
            joined_b = joined_b + l               # hyphen kept (hard)
        else:
            joined_a = (joined_a + " " + l) if joined_a else l
            joined_b = (joined_b + " " + l) if joined_b else l
    return norm(joined_a), norm(joined_b)


def pdf_index(meta, label):
    off = meta["printed_page_1_is_pdf_page"] - 1
    return int(label) + off


def find_quote(folders, key, loc, q):
    for f in folders:
        pages, meta = load_pages(f, key)
        if pages:
            break
    else:
        return "no_source", ""
    nq = norm(q)
    cleaned = [clean_page(p) for p in pages]
    hits = [i + 1 for i, (a, b) in enumerate(cleaned) if nq in a or nq in b]
    if "-" in loc:
        lo, hi = [pdf_index(meta, x) for x in loc.split("-")]
        want = set(range(lo, hi + 1))
    else:
        want = {pdf_index(meta, loc)}
    if want & set(hits):
        return "ok", ""
    if hits:
        off = meta["printed_page_1_is_pdf_page"] - 1
        return "wrong_page", str(hits[0] - off)
    return "not_found", ""


def num_forms(x):
    x = x.replace("€", "").replace(",", "")
    return x


def find_number(folders, key, loc, shown):
    pages, meta = None, None
    for f in folders:
        pages, meta = load_pages(f, key)
        if pages:
            break
    if not pages:
        return "no_source"
    a, b = clean_page(pages[pdf_index(meta, loc) - 1])
    m = re.search(r"€?\d[\d,]*(?:\.\d+)?", shown)
    val = num_forms(m.group(0))
    nums = [num_forms(z) for z in re.findall(r"€?\d[\d,]*(?:\.\d+)?", a)]
    if val in nums:
        return "ok"
    if shown.startswith("about"):
        for z in nums:
            if "." in z and round(float(z)) == int(val):
                return "rounded"
    return "mismatch"


def truth_rows(cites, folders, kinds):
    rows = []
    for ln, it in cites:
        k = it["kind"]
        if kinds == "cites":
            rows.append([ln, it["key"], it["loc"]])
        elif kinds == "quotes" and k.startswith("quote"):
            st, pg = find_quote(folders, it["key"], it["loc"], it["q"])
            exp = {"quote_ok": "ok", "quote_wrong_page": "wrong_page", "quote_not_found": "not_found"}[k]
            assert st in (exp, "no_source"), (ln, it, st)
            rows.append([ln, it["key"], st, pg])
        elif kinds == "numbers" and k.startswith("number"):
            st = find_number(folders, it["key"], it["loc"], it["shown"])
            exp = {"number_ok": "ok", "number_mismatch": "mismatch", "number_rounded": "rounded"}[k]
            assert st == exp, (ln, it, st)
            rows.append([ln, it["key"], st])
    return rows


SRC = S / "report/sources"
OLD = S / "report/sources_old_pdfs"
w(T / "s1_citations_draft3.csv", rows_csv(["line", "key", "locator"], truth_rows(cites3, [SRC], "cites")))
w(T / "s2_quotes_draft3.csv", rows_csv(["line", "key", "status", "found_on"], truth_rows(cites3, [SRC], "quotes")))
w(T / "s3_quotes_draft3.csv", rows_csv(["line", "key", "status", "found_on"], truth_rows(cites3, [SRC, OLD], "quotes")))
w(T / "s4_numbers_draft3.csv", rows_csv(["line", "key", "status"], truth_rows(cites3, [SRC, OLD], "numbers")))
TRUTH = {"draft3": [[ln, it["key"], it["loc"], it["kind"]] for ln, it in cites3]}

# ------------------------------------------------------------------ style rules + Niamh's notes
w(S / "report/style/house-rules.md", """# House rules for reports (research team, rev. March 2025)

1. Every direct quote carries a page locator: `[@key, p. 14]` or `[@key, pp. 14-15]`.
2. Numbers taken from a source carry a locator to the page they are on.
3. Paragraphs that make an argument the institute will be held to are marked as claims with a fenced div:

   ```
   ::: claim
   The text of the claim, with its citation [@key, p. 3].
   :::
   ```

   A claim without a citation is not allowed past the second review.
4. Hedged claims ("may", "around", "appears to", "is likely to", "up to", "about", "suggests that", "probably")
   keep their hedge unless the evidence changed. Dropping a hedge needs a note to the editor.
5. Page numbers are the numbers printed on the page, not the PDF viewer's page count.
6. Percentages: "per cent" in running text; "%" is acceptable in tables and short asides.
""")
w(S / "report/NOTES.md", """Niamh's notes for quotecheck

- sources/<key>/page-NNN.txt are `pdftotext -layout` per PDF page (I split them with my own script).
  source.json says which PDF page printed page 1 is (the Department's report has four front pages).
- sources_old_pdfs/ = older reports I re-extracted from scanned/old PDFs: ligatures, curly apostrophes,
  words broken at line ends. Same layout otherwise.
- refs.json is the Better BibTeX CSL-JSON export of the "Rent pressure 2025" Zotero collection.
- Drafts are Pandoc Markdown, one paragraph per line (VS Code soft wrap).
""")

# ------------------------------------------------------------------ draft 4 (claims) and draft 5 (moved sections, hedges)
def claim_list():
    out = []
    srcs = [it for sec, paras in plan3 for parts in paras for it in parts
            if isinstance(it, dict) and it["kind"] in ("quote_ok", "number_ok")]
    for i, (txt, hedge, hard) in enumerate(CLAIMS):
        cited = None if i in (2, 5, 7) else dict(srcs[(i * 3) % len(srcs)], kind="claim_cite")
        out.append([min(i, 6) + (1 if i >= 6 else 0), txt, cited, i])
    return out


CL4 = claim_list()
d4, cites4, claims4 = render(plan3, "Rent pressure outside Dublin (draft 4)", "2025-10-17", claims=CL4)
w(S / "report/drafts/rent-pressure-draft4.md", d4.text())
w(T / "s5_unsupported_draft4.csv", rows_csv(["line", "section"], [[ln, sec] for ln, sec, txt, key, i in claims4 if not key]))
TRUTH["draft4_claims"] = [[ln, sec, txt, key, i] for ln, sec, txt, key, i in claims4]

# draft 5: sections Supply (3) and Affordability (5) move up; hedges dropped on claims 0, 1, 4; claim 3 removed;
# claim 2 gains a citation; one new claim
order5 = [0, 3, 1, 2, 5, 4, 6, 7]
plan5 = [plan3[i] for i in order5]
CL5 = []
for sec_i, txt, cited, i in CL4:
    if i == 3:
        continue
    if CLAIMS[i][2]:
        txt = CLAIMS[i][2]
    if i == 2:
        cited = dict(CL4[0][2], kind="claim_cite")
    CL5.append([order5.index(sec_i), txt, cited, i])
CL5.append([order5.index(5), "Rents for new lettings in the regional cities now rise faster than wages in every quarter.",
            None, 9])
d5, cites5, claims5 = render(plan5, "Rent pressure outside Dublin (draft 5)", "2025-11-07", claims=CL5)
w(S / "report/drafts/rent-pressure-draft5.md", d5.text())

by4 = {r[4]: r for r in claims4}
cs5 = []
for ln, sec, txt, key, i in claims5:
    if i not in by4:
        cs5.append([ln, "new", ""])
    elif CLAIMS[i][2]:
        cs5.append([ln, "hedge_dropped", CLAIMS[i][1]])
    elif by4[i][1] != sec:
        cs5.append([ln, "moved", ""])
    else:
        cs5.append([ln, "unchanged", ""])
w(T / "s6_claims_draft5.csv", rows_csv(["line_draft5", "status", "hedge"], cs5))
w(T / "s6_removed_draft4.csv", rows_csv(["line_draft4", "status", "hedge"], [[by4[3][0], "removed", ""]]))
w(T / "s6_quotes_draft5.csv", rows_csv(["line", "key", "status", "found_on"], truth_rows(cites5, [SRC, OLD], "quotes")))
w(T / "s6_unsupported_draft5.csv", rows_csv(["line", "section"], [[ln, sec] for ln, sec, txt, key, i in claims5 if not key]))
TRUTH["draft5_claims"] = [[ln, sec, txt, key, i] for ln, sec, txt, key, i in claims5]

# ------------------------------------------------------------------ s7: the Office revised its Q2 release
rev = build_doc("ohs2025rents", "Office for Housing Statistics", "Rent Index Q2 2025 (revised)", "2025-10-01", 18, 101)
rev.pages = [list(pg) for pg in DOCS[0].pages]
rnd7 = random.Random(77)
cited_ohs = sorted({it["page"] for ln, it in cites5 if it["key"] == "ohs2025rents" and "page" in it
                    and it["kind"] in ("quote_ok", "number_ok") and re.search(r"\d\.\d per cent",
                                                                             " ".join(DOCS[0].pages[it["page"] - 1]))})
changed_pages = cited_ohs[:2] if len(cited_ohs) >= 2 else cited_ohs + [9]
for p in changed_pages:          # late registrations revise the numbers on two pages
    newp = []
    for s_ in rev.pages[p - 1]:
        newp.append(re.sub(r"(\d+)\.(\d)( per cent)", lambda m: f"{m.group(1)}.{(int(m.group(2)) + 3) % 10}{m.group(3)}", s_))
    rev.pages[p - 1] = newp
rev.pages.insert(5, ["Box 1: Revision to the standardised rent series.",
                     "This edition incorporates late registrations received up to 15 September 2025.",
                     "Figures for the second quarter have been revised as a result; see the notes to Tables 2 and 4."])
rev.n = 19
for i in range(1, rev.n + 1):
    w(S / f"report/sources_revised/ohs2025rents/page-{i:03d}.txt", layout_page(rev, i))
w(S / "report/sources_revised/ohs2025rents/source.json", json.dumps(
    {"key": "ohs2025rents", "pdf": "ohs2025rents-revised-2025-10-01.pdf", "pages": rev.n,
     "extracted_with": "pdftotext -layout 24.02.0, one file per PDF page (page-NNN.txt = PDF page NNN)",
     "printed_page_1_is_pdf_page": 1}, indent=1) + "\n")
w(S / "report/sources_revised/REVISION_NOTICE.txt", """Office for Housing Statistics - notice of revision
Rent Index Q2 2025, first published 14 August 2025, revised 1 October 2025.

Late registrations received up to 15 September 2025 have been added. A methodological box (Box 1) has been
inserted after page 5; later pages move by one. Percentage changes on two pages of the county commentary
have been revised. All other text is unchanged.
""")
REVD = S / "report/sources_revised"


def revision_rows(cites):
    rows = []
    for ln, it in cites:
        if it["key"] != "ohs2025rents" or it["kind"] not in ("quote_ok", "number_ok", "quote_wrong_page", "claim_cite"):
            continue
        if "q" in it:
            old_st, _ = find_quote([SRC], it["key"], it["loc"], it["q"])
            new_st, new_pg = find_quote([REVD], it["key"], it["loc"], it["q"])
            if old_st != "ok":
                continue
            st = "unchanged" if new_st == "ok" else "moved" if new_st == "wrong_page" else "changed"
            rows.append([ln, "quote", st, new_pg if st == "moved" else ""])
        elif "shown" in it:
            old = find_number([SRC], it["key"], it["loc"], it["shown"])
            new = find_number([REVD], it["key"], it["loc"], it["shown"])
            if old != "ok":
                continue
            if new == "ok":
                st, pg = "unchanged", ""
            else:
                pages, meta = load_pages(REVD, "ohs2025rents")
                m = re.search(r"€?\d[\d,]*(?:\.\d+)?", it["shown"]).group(0)
                hits = [i + 1 for i, pg_ in enumerate(pages) if num_forms(m) in
                        [num_forms(z) for z in re.findall(r"€?\d[\d,]*(?:\.\d+)?", clean_page(pg_)[0])]]
                nxt = pdf_index(meta, it["loc"]) + 1
                st, pg = ("moved", str(nxt)) if nxt in hits else ("changed", "")
            rows.append([ln, "number", st, pg])
    return rows


w(T / "s7_revision_draft5.csv", rows_csv(["line", "what", "status", "new_page"], revision_rows(cites5)))


# ------------------------------------------------------------------ s8: the institute's annual review (big; not committed)
AN = S / "annual"
rnd8 = random.Random(8080)
pubs = ["Office for Housing Statistics", "Residential Tenancies Register", "Department of Housing and Local Development",
        "Institute for Housing Affordability", "Local Government Observatory", "Central Bank Research Unit",
        "National Economic Council", "Regional Assembly Research Unit", "Construction Industry Monitor"]
ANDOCS = []
for i in range(90):
    pub = pubs[i % len(pubs)]
    key = re.sub(r"[^a-z]", "", "".join(w_[0] for w_ in pub.lower().split())) + f"{2019 + i % 7}_{i:02d}"
    topics = rnd8.sample(list(BANKS), 2)
    d = build_doc(key, pub, f"{pub.split()[0]} report {i + 1}", f"{2019 + i % 7}-0{1 + i % 9}-15",
                              rnd8.randint(18, 40), 9000 + i, front=rnd8.choice([0, 0, 0, 2, 4]),
                              messy=rnd8.random() < 0.3, topics=topics)
    ANDOCS.append(d)
    write_source(d, AN / "sources")
w(AN / "refs.json", json.dumps([csl(d) for d in ANDOCS], indent=2, ensure_ascii=False) + "\n")
an = Draft("Annual review of housing 2025", "2025-11-20")
an_cites = []
used8 = set()
kinds8 = (["quote_ok"] * 150 + ["quote_wrong_page"] * 12 + ["quote_not_found"] * 12 + ["number_ok"] * 100 +
          ["number_mismatch"] * 14 + ["number_rounded"] * 12)
rnd8.shuffle(kinds8)
chap = 0
for j, kind in enumerate(kinds8):
    if j % 25 == 0:
        chap += 1
        an.add(f"# Chapter {chap}")
    for _try in range(40):
        d = rnd8.choice(ANDOCS)
        try:
            it = cite_item(rnd8, d, kind, used8)
            break
        except RuntimeError:
            continue
    ln = an.add(it["text"] + " " + citation(it) + ".")
    an_cites.append((ln, it))
w(AN / "annual-review-2025.md", an.text())
ANSRC = AN / "sources"
w(T / "s8_annual_findings.csv", rows_csv(["line", "key", "status"],
  [[r[0], r[1], r[2]] for r in truth_rows(an_cites, [ANSRC], "quotes") + truth_rows(an_cites, [ANSRC], "numbers")
   if r[2] != "ok"]))
TRUTH["annual_counts"] = {"citations": len(an_cites), "sources": len(ANDOCS)}

# ------------------------------------------------------------------ s9: review list for draft 5
review = []
for r in truth_rows(cites5, [SRC, OLD], "quotes"):
    if r[2] != "ok":
        review.append([r[0], r[1], "quote_" + r[2]])
for r in truth_rows(cites5, [SRC, OLD], "numbers"):
    if r[2] != "ok":
        review.append([r[0], r[1], "number_" + r[2]])
for ln, it in cites5:
    if it["kind"] == "no_locator":
        review.append([ln, it["key"], "no_locator"])
    if it["kind"] == "unknown_key":
        review.append([ln, it["key"], "unknown_key"])
for ln, sec, txt, key, i in claims5:
    if not key:
        review.append([ln, "", "unsupported_claim"])
review.sort(key=lambda r: (r[0], r[1]))
w(T / "s9_review_draft5.csv", rows_csv(["line", "key", "problem"], review))

# ------------------------------------------------------------------ s10: check-time drafts for configured hedge words
w(C / "hedge_before.md", """---
title: "Hedge test"
bibliography: refs.json
---

# Test

::: claim
Rents in the regional cities are arguably rising faster than in Dublin [@ohs2025rents, p. 3].
:::

::: claim
Supply will probably remain below demand until 2027 [@ohs2024completions, p. 2].
:::
""")
w(C / "hedge_after.md", """---
title: "Hedge test"
bibliography: refs.json
---

# Test

::: claim
Rents in the regional cities are rising faster than in Dublin [@ohs2025rents, p. 3].
:::

::: claim
Supply will remain below demand until 2027 [@ohs2024completions, p. 2].
:::
""")
w(T / "s10_hedges_default.csv", rows_csv(["line", "hedge"], [[13, "probably"]]))
w(T / "s10_hedges_arguably.csv", rows_csv(["line", "hedge"], [[9, "arguably"], [13, "probably"]]))
w(T / "truth.json", json.dumps(TRUTH, indent=1, ensure_ascii=False) + "\n")
cmp_rows = [["new"] + r for r in cs5] + [["old", by4[3][0], "removed", ""]]
w(T / "s6_compare_4_5.csv", rows_csv(["draft", "line", "status", "hedge"], cmp_rows))
