"""cfrwatch assets: real 21 CFR text (eCFR point-in-time XML, govinfo 2016 annual edition; US federal government
works, public domain) unpacked from gen/sources/, plus Jun's register, memos and crosswalk (written), and the truth
from the reference reader gen/cfrref.py. Python stdlib only; deterministic.

python3 -I gen/cfrgen.py --out samples --truth truth --check-inputs check_inputs     # samples + truth
python3 -I gen/cfrgen.py --only-bulk --out samples                                  # samples/bulk tar.gz (s9)
"""
import sys
sys.dont_write_bytecode = True
import argparse
import csv
import difflib
import gzip
import io
import json
import lzma
import os
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cfrref  # noqa: E402

SRC = HERE / "sources"
TS = 1798675200  # fixed mtime for the bulk tar members (2027-01-01)


def versions():
    """{name: bytes} from the eCFR source bundle"""
    out = {}
    with tarfile.open(SRC / "ecfr_title21_versions.tar.xz") as t:
        for m in t.getmembers():
            if m.isfile():
                out[m.name] = t.extractfile(m).read()
    return out


def ecfr_name(src):
    m = re.match(r"(?:asof_)?part-(\d+)_(\d{4}-\d{2}-\d{2})\.xml$", src)
    return f"title-21_part-{m.group(1)}_{m.group(2)}.xml"


# ------------------------------------------------------------------ reference logic
def flat(path_or_bytes):
    p = path_or_bytes
    if isinstance(p, bytes):
        tmp = io.BytesIO(p)
        secs = cfrref.sections_ecfr(tmp)
    else:
        secs = cfrref.sections_ecfr(p)
    return {k + lab: t for k, v in secs.items() for lab, t in v["paras"]}, secs


def norm_ws(t):
    return re.sub(r"\s+", " ", t).strip()


XREF = re.compile(r"§+\s*\d+\.\d+(?:-\d+\.\d+)?(?:\([^)]+\))*|paragraphs?\s+(?:\([^)]+\))+")


def editorial(a, b):
    """s3 rule: whitespace, punctuation, letter case, renumbered cross-references, or one word spelled differently by at
    most two letters"""
    def n(t):
        t = XREF.sub("XREF", t)
        t = re.sub(r"[^\w\s]", "", t.lower())
        return t.split()
    x, y = n(a), n(b)
    if x == y:
        return True
    if len(x) == len(y):
        diff = [(p, q) for p, q in zip(x, y) if p != q]
        if len(diff) == 1:
            p, q = diff[0]
            sm = difflib.SequenceMatcher(None, p, q)
            changed = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")
            return changed <= 2
    return False


def body(t):
    return re.sub(r"^(\(\w+\)\s*)+", "", t).lower()


def sim(a, b):
    return difflib.SequenceMatcher(None, body(a).split(), body(b).split(), autojunk=False).ratio()


def covered(tag_par, par):
    """a tag on 112.42(c) covers 112.42(c) and 112.42(c)(1)...; a tag on a section covers the section"""
    return par == tag_par or par.startswith(tag_par + "(") or par.startswith(tag_par + "#")


# ------------------------------------------------------------------ the register
OWNERS = {"LM": "Laure Moreau", "TH": "Tarek Haddad", "RO": "Rita Osei", "PL": "Pontus Lindgren", "AK": "Ana Kovač",
          "DV": "Dénes Varga", "SK": "Sabina Kowalczyk", "CI": "Camila Ibarra"}
PROCS = [
    ("QP-RC-02", "Recall effectiveness checks", "LM"), ("QP-RC-03", "Recall communications", "LM"),
    ("QP-RC-04", "Recall closure", "LM"), ("IT-VAL-01", "Validation of computerised systems", "TH"),
    ("IT-VAL-03", "Electronic signatures: certification and controls", "TH"), ("IT-SEC-02", "Identification codes and passwords", "TH"),
    ("AG-WTR-01", "Agricultural water quality", "RO"), ("AG-WTR-02", "Water system inspection", "RO"),
    ("AG-WTR-03", "Well and source maintenance", "RO"), ("AG-WTR-04", "Pooled water in fields", "RO"),
    ("AG-WTR-05", "Agricultural water treatment", "PL"), ("AG-WTR-06", "Pre-harvest water testing", "PL"),
    ("PH-WTR-01", "Harvest and wash water", "PL"), ("AG-WTR-08", "Alternatives to water criteria", "PL"),
    ("DOC-REC-01", "Farm records", "AK"), ("LAB-01", "Water test methods", "AK"),
    ("FS-PLAN-01", "Food safety plan", "DV"), ("FS-PC-02", "Preventive controls", "DV"), ("GMP-05", "Plant sanitation and processes", "DV"),
    ("SUP-01", "Supply-chain program", "SK"), ("SUP-03", "Supplier onsite audits", "SK"), ("SUP-04", "Supply-chain records", "SK"),
    ("JUICE-01", "Juice HACCP plan", "DV"), ("JUICE-03", "5-log pathogen reduction", "DV"),
    ("LBL-01", "Ingredient statements", "CI"), ("LBL-02", "Nutrition facts", "CI"), ("LBL-07", "Nutrient content and 'healthy' claims", "CI"),
]
TAGS = [  # citation, procedure, note
    ("7.42(b)(1)", "QP-RC-02", "recall depth by distribution level"), ("7.42(b)(3)", "QP-RC-02", "effectiveness check levels A-E"),
    ("7.49", "QP-RC-03", "recall letters and their format"), ("7.55(b)", "QP-RC-04", "request to terminate a recall"),
    ("11.10", "IT-VAL-01", "closed-system controls"), ("11.100", "IT-VAL-03", "e-signature certification to FDA"),
    ("11.300", "IT-SEC-02", "ID code and password controls"),
    ("112.41", "AG-WTR-01", "water safe and of adequate sanitary quality"), ("112.42(a)", "AG-WTR-02", "annual inspection"),
    ("112.42(c)", "AG-WTR-03", "wells and sources"), ("112.42(d)", "AG-WTR-04", "pooled water"),
    ("112.43(a)(1)", "AG-WTR-05", "treatment method effective"), ("112.43(b)", "AG-WTR-05", "monitoring treatment"),
    ("112.44(b)", "AG-WTR-06", "GM and STV criteria"), ("112.46(a)(1)", "AG-WTR-06", "no testing for public water"),
    ("112.46(b)", "AG-WTR-06", "untreated surface water profile"), ("112.48(b)", "PH-WTR-01", "visual monitoring of wash water"),
    ("112.48(c)", "PH-WTR-01", "wash water temperature"), ("112.49", "AG-WTR-08", "alternatives"), ("112.12(a)", "AG-WTR-08", "alternatives conditions"),
    ("112.50", "DOC-REC-01", "water records"), ("112.161(a)", "DOC-REC-01", "general record requirements"),
    ("112.151", "LAB-01", "test methods"),
    ("117.126", "FS-PLAN-01", "food safety plan contents"), ("117.135", "FS-PC-02", "preventive controls"),
    ("117.80(c)", "GMP-05", "manufacturing operations"), ("117.405", "SUP-01", "when a supply-chain program is required"),
    ("117.435", "SUP-03", "onsite audits"), ("117.475", "SUP-04", "supply-chain records"),
    ("120.8", "JUICE-01", "HACCP plan"), ("120.24", "JUICE-03", "5-log reduction"),
]
TAGS_101 = [("101.4(a)", "LBL-01", "ingredient order"), ("101.9(c)", "LBL-02", "nutrients declared"),
            ("101.65(d)(2)", "LBL-07", "'healthy' conditions"), ("101.65(d)(1)", "LBL-07", "general nutritional claims"),
            ("101.13(b)", "LBL-07", "nutrient content claim definition")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--only-bulk", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    V = versions()
    if a.only_bulk:
        build_bulk(out, V)
        return
    tr, ck = Path(a.truth), Path(a.check_inputs)
    for d in ("ecfr", "annual", "register", "notes", "bulk"):
        (out / d).mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    ck.mkdir(parents=True, exist_ok=True)
    checks = {}

    def put(src):
        (out / "ecfr" / ecfr_name(src)).write_bytes(V[src])
        return out / "ecfr" / ecfr_name(src)

    # ---------- s1
    s1 = {p: put(f"asof_part-{p}_2023-01-03.xml") for p in ("7", "11", "112", "117", "120")}
    F = {p: flat(str(f)) for p, f in s1.items()}
    checks["s1"] = dict(sections={p: len(F[p][1]) for p in F}, paragraphs={p: len(F[p][0]) for p in F})
    with open(tr / "s1_sections.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["part", "sections", "paragraphs"])
        for p in s1:
            w.writerow([p, len(F[p][1]), len(F[p][0])])
    checks["s1"]["texts"] = {c: F[c.split(".")[0]][0][c][:160] for c in ("112.42(c)", "7.42(b)(3)", "120.24(a)", "11.10(k)(2)")}
    (out / "notes/parts_in_scope.txt").write_text(PARTS)
    (out / "notes/README_share.txt").write_text(README)
    # ---------- s2: the register
    with open(out / "register/procedures.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["procedure", "title", "owner"])
        for pid, t, o in PROCS:
            w.writerow([pid, t, OWNERS[o]])
    powner = {pid: OWNERS[o] for pid, t, o in PROCS}
    with open(out / "register/obligations_2023-03.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["citation", "procedure", "note"])
        for c, pid, n in TAGS:
            w.writerow([f"21 CFR {c}", pid, n])
    for c, pid, n in TAGS:
        sec = re.match(r"\d+\.\d+", c).group(0)
        part = sec.split(".")[0]
        pars = F[part][0]
        assert sec in F[part][1] and any(covered(c, k) for k in pars), c
    by_owner = {}
    for c, pid, n in TAGS:
        by_owner.setdefault(powner[pid], []).append(c)
    checks["s2"] = dict(by_owner={k: sorted(v) for k, v in by_owner.items()}, tags=len(TAGS))
    bad = [("21 CFR 112.42(a)", "AG-WTR-02", "annual inspection"), ("21 CFR 112.99(z)", "AG-WTR-06", "typo in the citation"),
           ("21 CFR 117.135", "FS-PC-02", "preventive controls"), ("21 CFR 7.55(b)", "QP-RC-09", "procedure not in the list")]
    with open(ck / "obligations_with_errors.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["citation", "procedure", "note"])
        w.writerows(bad)
    # the same paragraphs as the register, typed the way people type citations in the spreadsheet
    forms = [("112.42 (c)", "AG-WTR-03", "wells and sources"), ("§ 112.41", "AG-WTR-01", "water quality"),
             ("21 CFR 112.42(d)", "AG-WTR-04", "pooled water"), ("21 C.F.R. 112.42(a)", "AG-WTR-02", "annual inspection")]
    with open(ck / "obligations_citation_forms.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["citation", "procedure", "note"])
        w.writerows(forms)
    # ---------- s3: review items between 1 July 2022 and 31 Dec 2023
    pairs3 = {"7": ["asof_part-7_2022-07-01.xml", "part-7_2022-10-28.xml", "part-7_2023-07-14.xml"],
              "11": ["asof_part-11_2022-07-01.xml", "part-11_2023-03-02.xml"],
              "117": ["asof_part-117_2022-07-01.xml", "part-117_2022-10-31.xml"]}
    for p, fs in pairs3.items():
        for s in fs:
            put(s)
    items = []
    for p, fs in pairs3.items():
        seq = [flat(V[s])[0] for s in fs]
        for i in range(1, len(seq)):
            A, B = seq[i - 1], seq[i]
            date = re.search(r"\d{4}-\d{2}-\d{2}", fs[i]).group(0)
            changed = [k for k in A if k in B and norm_ws(A[k]) != norm_ws(B[k])]
            for c, pid, n in TAGS:
                if not c.startswith(p + "."):
                    continue
                hit = [k for k in changed if covered(c, k)]
                if hit:
                    ed = all(editorial(A[k], B[k]) for k in hit)
                    items.append(dict(citation=f"21 CFR {c}", procedure=pid, owner=powner[pid], date=date,
                                      kind="editorial" if ed else "substantive", status="closed (editorial)" if ed else "open"))
    with open(tr / "s3_items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["citation", "procedure", "owner", "date", "kind", "status"], lineterminator="\n")
        w.writeheader()
        w.writerows(items)
    checks["s3"] = dict(items=len(items), editorial=[i["citation"] for i in items if i["kind"] == "editorial"])
    # ---------- s4: the 2024 agricultural water rule (part 112, 4 -> 5 July 2024)
    p4a, p4b = put("asof_part-112_2024-07-04.xml"), put("part-112_2024-07-05.xml")
    A, _ = flat(str(p4a))
    B, _ = flat(str(p4b))
    (out / "notes/ag_water_rule_2024.txt").write_text(AGWATER)
    moves = []
    for k, t in A.items():
        if k in B and norm_ws(B[k]) == norm_ws(t):
            continue
        best = max(B, key=lambda kb: (sim(t, B[kb]), kb))
        s = sim(t, B[best])
        moves.append(dict(old=f"21 CFR 112.{k.split('.', 1)[1]}", new=f"21 CFR 112.{best.split('.', 1)[1]}" if s >= 0.6 else "",
                          similarity=f"{s:.2f}", status=("moved" if best != k else "changed") if s >= 0.6 else "removed"))
    with open(tr / "s4_alignment.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["old", "new", "similarity", "status"], lineterminator="\n")
        w.writeheader()
        w.writerows(moves)
    M = {m["old"]: m for m in moves}
    clear = {o: M[o]["new"] for o in M if float(M[o]["similarity"]) >= 0.9 and M[o]["status"] == "moved"}
    gone = [o for o in M if float(M[o]["similarity"]) < 0.4 and o.startswith("21 CFR 112.4")]
    unchanged = sorted(k for k in A if k in B and norm_ws(A[k]) == norm_ws(B[k]) and k.startswith("112.4"))
    checks["s4"] = dict(clear_moves=clear, removed=sorted(gone)[:40], unchanged_subpart_e=unchanged[:20],
                        editorial_xref="21 CFR 112.12(a)", xref_editorial=editorial(A["112.12(a)"], B["112.12(a)"]))
    assert checks["s4"]["xref_editorial"]
    # ---------- s5: carried tags (112 and the 'healthy' rule in part 101)
    put("asof_part-101_2025-04-27.xml")
    put("part-101_2025-04-28.xml")
    with open(out / "register/obligations_labelling_2025-01.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["citation", "procedure", "note"])
        for c, pid, n in TAGS_101:
            w.writerow([f"21 CFR {c}", pid, n])
    A1, _ = flat(V["asof_part-101_2025-04-27.xml"])
    B1, _ = flat(V["part-101_2025-04-28.xml"])
    carried = []
    for (c, pid, n), (AA, BB) in [(t, (A, B)) for t in TAGS if t[0].startswith("112.")] + [(t, (A1, B1)) for t in TAGS_101]:
        own = [k for k in AA if covered(c, k)]
        if all(k in BB and norm_ws(AA[k]) == norm_ws(BB[k]) for k in own):
            continue
        head = own[0]
        best = max(BB, key=lambda kb: (sim(AA[head], BB[kb]), kb))
        s = sim(AA[head], BB[best])
        carried.append(dict(citation=f"21 CFR {c}", procedure=pid, new=f"21 CFR {best}", confidence=f"{s:.2f}",
                            action="carried" if s >= 0.85 else "review"))
    with open(tr / "s5_carried.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["citation", "procedure", "new", "confidence", "action"], lineterminator="\n")
        w.writeheader()
        w.writerows(carried)
    checks["s5"] = dict(carried={x["citation"]: x["new"] for x in carried if float(x["confidence"]) >= 0.9},
                        review=[x["citation"] for x in carried if float(x["confidence"]) < 0.5])
    # ---------- s6: quarterly impact report 2024-Q3 (uses s4's versions and the register)
    (out / "notes/quarterly_report_request.txt").write_text(QREPORT)
    aff = sorted({x["procedure"] for x in carried if x["citation"].startswith("21 CFR 112.")} |
                 {pid for c, pid, n in TAGS if c.startswith("112.") and any(covered(c, k) and (k not in B or norm_ws(A[k]) != norm_ws(B[k])) for k in A)})
    checks["s6"] = dict(quarter="2024-Q3", procedures=aff, owners=sorted({powner[p] for p in aff}),
                        unaffected_procedures=sorted({pid for c, pid, n in TAGS if c.startswith("112.")} - set(aff)))
    # ---------- s7: the customer's supplier manual
    (out / "notes/customer_supplier_manual_2025_excerpt.txt").write_text(SUPPLIER)
    checks["s7"] = dict(previously_auto_closed=checks["s3"]["editorial"] + ["21 CFR 112.12(a)"])
    # ---------- s8: the 2016 annual edition (govinfo)
    raw = lzma.decompress((SRC / "CFR-2016-title21-vol2.xml.xz").read_bytes())
    (out / "annual/CFR-2016-title21-vol2.xml").write_bytes(raw)
    an117 = cfrref.sections_annual(io.BytesIO(raw), "117")
    an112 = cfrref.sections_annual(io.BytesIO(raw), "112")
    e117 = F["117"][1]
    ch = sorted(k for k in e117 if k in an117 and [norm_ws(t) for l, t in an117[k]["paras"]] != [norm_ws(t) for l, t in e117[k]["paras"]])
    same = sorted(k for k in e117 if k in an117 and [norm_ws(t) for l, t in an117[k]["paras"]] == [norm_ws(t) for l, t in e117[k]["paras"]])
    checks["s8"] = dict(sections_117=len(an117), sections_112=len(an112), changed_117_2016_to_2023=ch, unchanged_117_sample=same[:30],
                        text_117_126_b1=dict(an117["117.126"]["paras"]).get("(b)(1)", "")[:120])
    # ---------- s10: procedure renumbering
    cw = [(pid, f"QMS-{pid.split('-')[0]}-{100 + k}") for k, (pid, t, o) in enumerate(PROCS)]
    cw = [(o, n) for o, n in cw if not o.startswith("LBL")] + [("LBL-01", "QMS-LBL-201"), ("LBL-02", "QMS-LBL-201"), ("LBL-07", "QMS-LBL-207")]
    with open(out / "register/procedure_crosswalk_2026-01.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["old_procedure", "new_procedure", "effective"])
        for o, n in cw:
            w.writerow([o, n, "2026-01-12"])
    (out / "notes/qms_renumbering_2026.txt").write_text(RENUM)
    cwd = dict(cw)
    newc = {}
    for c, pid, n in TAGS:
        newc.setdefault(cwd[pid], []).append(c)
    checks["s10"] = dict(repointed=len(TAGS), merged="QMS-LBL-201", by_new={k: sorted(v) for k, v in newc.items()},
                         sample_old="AG-WTR-05", sample_new=cwd["AG-WTR-05"])
    # ---------- s9
    checks["s9"] = dict(versions=sum(1 for n in V if n.startswith("part-")), parts=12,
                        raw_bytes=sum(len(b) for n, b in V.items() if n.startswith("part-")))
    (tr / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def build_bulk(out, V):
    (out / "bulk").mkdir(parents=True, exist_ok=True)
    path = out / "bulk/ecfr_title21_12parts_2017-2025.tar.gz"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as t:
        names = sorted(n for n in V if n.startswith("part-"))
        for n in names:
            ti = tarfile.TarInfo("ecfr_title21_12parts/" + ecfr_name(n))
            ti.size, ti.mtime, ti.mode, ti.uname, ti.gname = len(V[n]), TS, 0o644, "", ""
            t.addfile(ti, io.BytesIO(V[n]))
        idx = "".join(f"{ecfr_name(n)},https://www.ecfr.gov/api/versioner/v1/full/{n[-14:-4]}/title-21.xml?part={n.split('_')[0][5:]}\n" for n in names)
        idx = ("file,source\n" + idx).encode()
        ti = tarfile.TarInfo("ecfr_title21_12parts/INDEX.csv")
        ti.size, ti.mtime, ti.mode = len(idx), TS, 0o644
        t.addfile(ti, io.BytesIO(idx))
    with open(path, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="", compresslevel=9) as g:
        g.write(buf.getvalue())


PARTS = """Regulations in scope of the food safety and quality system (Jun Takeda, QMS)
We answer to twelve parts of 21 CFR:
  1    General enforcement regulations (subpart S traceability, prior notice)
  7    Enforcement policy (recalls)
  11   Electronic records; electronic signatures
  101  Food labeling
  108  Emergency permit control
  112  Standards for growing, harvesting, packing and holding produce (our farms)
  113  Thermally processed low-acid foods in hermetically sealed containers
  117  CGMP and preventive controls for human food (the cut-salad plant)
  120  Hazard analysis and critical control point (HACCP) systems (the juice line)
  121  Mitigation strategies against intentional adulteration
  129  Processing and bottling of bottled drinking water
  165  Beverages
Text comes from the eCFR (point-in-time XML downloaded per part and date) and, before 2017, the annual editions.
"""

README = """QMS regulatory share
ecfr/      eCFR XML downloads, one file per part and date: title-21_part-<n>_<date>.xml
annual/    annual-edition XML from govinfo (older history)
register/  the obligation register: which paragraph each procedure answers to
notes/     notes and memos
bulk/      big downloads
"""

AGWATER = """Pre-harvest agricultural water: what changed (Jun's notes)
FDA's final rule on pre-harvest agricultural water was published on 6 May 2024 and changed the eCFR text of part
112 subpart E on 5 July 2024. The old microbial criteria for pre-harvest water (GM/STV in 112.44(b), the testing in
112.46(b)) are replaced by annual agricultural water assessments (new 112.43); treatment moved from 112.43 to 112.46;
harvest and post-harvest water measures moved from 112.48 into 112.44; 112.48 and 112.49 are reserved.
When we ran the diff, almost every paragraph of subpart E showed up as rewritten and every owner got an item
for text that had only moved. Files: ecfr/title-21_part-112_2024-07-04.xml and ..._2024-07-05.xml.
"""

QREPORT = """Quarterly change-impact report (request from the QA director)
Once a quarter, for the management review: which regulation paragraphs changed in the quarter, which register
obligations and procedures they touch, who owns them, the review status of each item, and sign-offs overdue
(open more than 30 days after the change). First one: Q3 2024 (1 July - 30 September 2024).
"""

SUPPLIER = """Excerpt: Supplier Quality Manual, revision 2025-03 (our largest retail customer)
Section 4.6 Regulatory change management
4.6.1 The supplier shall maintain a register of the regulatory requirements applicable to the products supplied.
4.6.2 Every change to an applicable regulatory requirement shall be reviewed by a named, competent person, and the
review, its outcome and its date shall be recorded. Automatic or system closure of a regulatory change without a
recorded human review is not acceptable, including changes judged to be editorial.
4.6.3 Evidence of 4.6.1 and 4.6.2 shall be available at the annual supplier audit.
"""

RENUM = """QMS document renumbering, January 2026
The QMS is moving to one numbering scheme (QMS-<area>-<n>). The crosswalk is in
register/procedure_crosswalk_2026-01.csv; it takes effect on 12 January 2026. Two labelling procedures merge
(LBL-01 and LBL-02 become QMS-LBL-201). Auditors will want to see, for every obligation, what it pointed to before
and when it changed.
"""

if __name__ == "__main__":
    main()
