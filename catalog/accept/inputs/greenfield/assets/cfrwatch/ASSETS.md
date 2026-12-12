# cfrwatch assets: Jun's QMS regulatory share (ecfr/, annual/, register/, notes/, bulk/)

**Real text.** The regulation text is real: 21 CFR as served by the eCFR point-in-time API
(`https://www.ecfr.gov/api/versioner/v1/full/<date>/title-21.xml?part=<n>`) for twelve parts at every date their text
changed since 2017 plus a few as-of dates, and the 2016 annual edition of 21 CFR parts 100-169 from govinfo bulk data
(`https://www.govinfo.gov/bulkdata/CFR/2016/title-21/CFR-2016-title21-vol2.xml`). Both are works of the US federal
government: **public domain** (17 U.S.C. 105), no attribution required; source: Office of the Federal Register / National
Archives and the Government Publishing Office. Downloaded once on 2026-12-12; each file's URL, sha256 and size are
in `gen/sources/SOURCES.csv` (87 files), and they are committed compressed in `gen/sources/` (xz, 0.77 MB).
The product never touches the network.

**Written.** The register (31 obligations on parts 7, 11, 112, 117, 120 and 5 on part 101), the procedure list and
crosswalk, and the memos are written for the card; the company, its procedures, owners and the customer manual are
fictional. The real regulatory events used: the 2022-10-28 spelling correction in 7.55(b); the 2023-03-02 change to
11.100(c)(1); the 2023-07-14 wording change in 7.42(b)(3); the 2022-10-31 removal of effective-date notes in part 117
(no paragraph changes); FDA's pre-harvest agricultural water rule (part 112 subpart E, text changed 2024-07-05:
paragraphs moved between 112.42-112.50, 112.48-112.49 reserved, the cross-reference in 112.12(a) renumbered); the
"healthy" claim rule in 101.13 and 101.65 (text changed 2025-04-28).

**Truth** comes from the reference reader `gen/cfrref.py` (paragraph ids by the CFR convention) and the rules in
`gen/cfrgen.py` (editorial test, word-similarity alignment, tag coverage).

Regenerate (from this folder):
```
python3 -I gen/cfrgen.py --out samples --truth truth --check-inputs check_inputs   # < 10 s, all committed
python3 -I gen/cfrgen.py --only-bulk --out samples                                 # ~3 s, the s9 tar.gz (6.4 MB, not committed)
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/ecfr/title-21_part-{7,11,112,117,120}_2023-01-03.xml`, `samples/notes/parts_in_scope.txt`, `samples/notes/README_share.txt` | five parts as of 3 Jan 2023; the twelve parts in scope | s1 | eCFR | public domain | 0.46 MB | cfrgen.py from sources |
| `samples/register/obligations_2023-03.csv`, `procedures.csv` | 31 obligations, 27 procedures, 8 owners | s2 | written | CC0 | 3 KB | cfrgen.py |
| `samples/ecfr/title-21_part-{7,11,117}_2022-07-01.xml`, `part-7_2022-10-28`, `part-7_2023-07-14`, `part-11_2023-03-02`, `part-117_2022-10-31` | the versions between July 2022 and July 2023 | s3, s7 | eCFR | public domain | 0.5 MB | cfrgen.py |
| `samples/ecfr/title-21_part-112_2024-07-04.xml`, `..._2024-07-05.xml`, `samples/notes/ag_water_rule_2024.txt` | the agricultural water rule: paragraphs moved and rewritten | s4, s5, s6, s7 | eCFR / written | public domain / CC0 | 0.35 MB | cfrgen.py |
| `samples/ecfr/title-21_part-101_2025-04-27.xml`, `..._2025-04-28.xml`, `samples/register/obligations_labelling_2025-01.csv` | the "healthy" claim rule; the labelling obligations | s5 | eCFR / written | public domain / CC0 | 1.6 MB | cfrgen.py |
| `samples/notes/quarterly_report_request.txt` | what the QA director wants in the quarterly report | s6 | written | CC0 | <1 KB | cfrgen.py |
| `samples/notes/customer_supplier_manual_2025_excerpt.txt` | the retail customer's rule: no regulatory change closed without a recorded human review | s7 | written | CC0 | <1 KB | cfrgen.py |
| `samples/annual/CFR-2016-title21-vol2.xml` | 2016 annual edition, parts 100-169 (different schema) | s8 | govinfo | public domain | 3.5 MB | cfrgen.py (from the xz) |
| `samples/bulk/ecfr_title21_12parts_2017-2025.tar.gz` | all 74 change-dated versions of the twelve parts (32.6 MB of XML) + INDEX.csv with source URLs | s9 | eCFR | public domain | 6.4 MB, **not committed** (MANIFEST make) | cfrgen.py --only-bulk |
| `samples/register/procedure_crosswalk_2026-01.csv`, `samples/notes/qms_renumbering_2026.txt` | procedure renumbering (two procedures merge) | s10 | written | CC0 | 1 KB | cfrgen.py |
| `check_inputs/obligations_with_errors.csv` | a register with a mistyped citation and an unknown procedure | s2 check | written | CC0 | <1 KB | cfrgen.py |
| `check_inputs/obligations_citation_forms.csv` | register lines with the citation typed four ways ('112.42 (c)', '§ 112.41', '21 C.F.R. ...') | s2 check | written | CC0 | <1 KB | cfrgen.py |
| `truth/checks.json`, `s1_sections.csv`, `s3_items.csv`, `s4_alignment.csv`, `s5_carried.csv` | counts, texts, review items, alignment, carried tags, report scope, annual-edition diffs | s1-s10 | reference | — | 30 KB | cfrgen.py + cfrref.py |

Committed about 7 MB (largest file 3.5 MB: the annual edition). Staged per session at most 4 MB except s9 (6.4 MB).
