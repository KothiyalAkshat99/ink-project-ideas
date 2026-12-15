# quotecheck assets (ranked-evidence-first-outline-editor): Niamh's report/ folder and the annual review

Everything is generated (own work, CC0). The institute, the agencies (Office for Housing Statistics, Residential
Tenancies Register, Department of Housing and Local Development, Institute for Housing Affordability, Local Government
Observatory, Central Bank Research Unit, National Economic Council) and all people are fictional; no text is copied
from any real publication. Pandoc citation syntax, CSL-JSON fields and the `pdftotext -layout` page layout are real.

Regenerate everything (≈ 5 s, Python 3.10+, stdlib only; deterministic, seeded):
```
python3 -I gen/make_assets.py --out .
```
The generator builds the sources sentence by sentence from topic banks (every figure is a variable it knows), writes
drafts that cite them with planted cases, then runs its own reference checker (normalisation with both dehyphenation
readings, printed→PDF page mapping, number equivalence) over the written files to produce truth; it asserts the
planted counts.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/report/NOTES.md`, `style/house-rules.md` | her conventions: page files, front pages, claim divs, hedge list, printed pages | s1+ | hand-written | CC0 | 2 KB | make_assets.py |
| `samples/report/refs.json` | Better BibTeX CSL-JSON export, 10 items (one with no source text: byrne2021renting) | s1+ | generated | CC0 | 4 KB | make_assets.py |
| `samples/report/drafts/rent-pressure-draft3.md` | 142 lines, 49 citations: multi-cite, `pp. 7-8`, narrative, `[-@…]`, unknown key murphy2019, quotes ok / wrong page / misquoted, figures ok / mismatched / rounded | s1–s4 | generated | CC0 | 25 KB | make_assets.py |
| `samples/report/sources/<6 keys>/page-NNN.txt` + `source.json` | clean pdftotext-layout pages; dhld2024plan has 4 front pages | s2+ | generated | CC0 | 0.4 MB | make_assets.py |
| `samples/report/sources_old_pdfs/<3 keys>/` | ligatures U+FB01/FB02, curly apostrophes, line-end hyphenation, compounds broken at their hyphen; cbr2023bulletin 2 front pages | s3+ | generated | CC0 | 0.2 MB | make_assets.py |
| `samples/report/drafts/rent-pressure-draft4.md` | + 8 `::: claim` blocks, 3 uncited | s5, s6 | generated | CC0 | 26 KB | make_assets.py |
| `samples/report/drafts/rent-pressure-draft5.md` | sections Supply and Affordability moved up; 3 hedges dropped, 1 claim removed, 1 new, 1 gained a citation | s6–s10 | generated | CC0 | 26 KB | make_assets.py |
| `samples/report/sources_revised/` | revised ohs2025rents: Box 1 inserted after p. 5, percentages changed on two cited pages; REVISION_NOTICE.txt | s7 | generated | CC0 | 70 KB | make_assets.py |
| `samples/annual/` (**not committed**) | annual review: 300 citations, 90 sources (30 % with old-PDF damage), 634 lines | s8 | generated | CC0 | 2.4 MB (12 MB on disk) | make_assets.py |
| `check_inputs/hedge_before.md`, `hedge_after.md` | check-only pair for the configurable hedge list ("arguably", "probably") | s10 checks | hand-written | CC0 | 1 KB | make_assets.py |
| `truth/s1_citations_draft3.csv` | line,key,locator | s1 | reference checker | CC0 | 1 KB | make_assets.py |
| `truth/s2_quotes_draft3.csv`, `s3_quotes_draft3.csv` | line,key,status,found_on (clean sources only / + old PDFs) | s2, s3, s5 | reference checker | CC0 | 1 KB | make_assets.py |
| `truth/s4_numbers_draft3.csv` | line,key,status (ok/rounded/mismatch) | s4 | reference checker | CC0 | 1 KB | make_assets.py |
| `truth/s5_unsupported_draft4.csv`, `s6_*.csv` | uncited claims; draft 4→5 comparison; draft-5 quotes and uncited claims | s5, s6 | generator | CC0 | 1 KB | make_assets.py |
| `truth/s7_revision_draft5.csv` | line,what,status,new_page against the revised edition | s7 | reference checker | CC0 | 1 KB | make_assets.py |
| `truth/s8_annual_findings.csv` | problem rows of the annual review | s8 | reference checker | CC0 | 2 KB | make_assets.py |
| `truth/s9_review_draft5.csv` | editor's review list for draft 5 | s9, s10 | reference checker | CC0 | 1 KB | make_assets.py |
| `truth/s10_hedges_*.csv`, `truth.json` | hedge lists default / with "arguably"; claim tables | s10 | hand / generator | CC0 | 3 KB | make_assets.py |

Staging: `samples/report/` → project `report/` (drafts 4/5, `sources_old_pdfs/` and `sources_revised/` appear at
their sessions), `samples/annual/` → project `annual/` from s8. `check_inputs/` and `truth/` are never staged.
