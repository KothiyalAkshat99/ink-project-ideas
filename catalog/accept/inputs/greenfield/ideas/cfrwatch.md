# cfrwatch — regulatory obligation register with change review (Go 1.23, go test, stdlib only, CLI, no web)

**Status:** new50 card #36 (written 2026-12-12 from NEW50_PROPOSAL_v3_rewrites.md #36 with the NEW50_AUDIT_v3 notes) ·
**Domain:** food safety / regulatory compliance · **Depth:** 4/5 · **Platform:** Go CLI over a local store

**Persona:** Jun Takeda, 34, QMS engineer at a fresh-cut produce and cold-pressed juice company in California's
Central Valley (fictional, unnamed) that grows part of its own produce. They came from process engineering on the
juice line, moved into the quality team three years ago, and write Go for the team's small tools. The company answers
to twelve parts of 21 CFR: the farms to the Produce Safety Rule (part 112), the salad plant to part 117, the juice line
to part 120 HACCP, labels to part 101, recalls to part 7, e-records to part 11. In January the regulatory affairs
manager who kept "the register" retired: a spreadsheet of which paragraph each procedure answers to, updated by
reading the Federal Register. Jun inherited it and wants it in a tool before the next change lands.

**Why not an existing tool:** ecfr-analyzer and the eRegs regulations-parser diff CFR text between dates, and the eCFR
site shows point-in-time comparisons. None keeps an obligation register as tags on paragraphs, opens review items for
owners, follows tags when paragraphs move, or reports impact per procedure and owner. The diff is a component here.

## Stack

**Language / toolchain:** Go (module `go 1.23`), standard library only: `encoding/xml` (both eCFR and annual-edition
schemas), `encoding/csv`, `archive/tar` + `compress/gzip` (bulk downloads), `crypto/sha256` (s9 content addressing).
The word-level similarity used for alignment is hand-written.

| Package | Why (one line) | From |
|---|---|---|
| (none) | standard library only | s1 |

**Offline:** no modules to fetch. The product never touches the network; the share holds the downloaded XML. No
prompt asks for an HTTP client, database driver or web UI.

**Size:** build cache < 200 MB. Share 7.3 MB committed (real XML, 3.5 MB annual edition the largest); the s9 bulk
tar.gz is 6.4 MB made from the committed sources.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | stdlib only |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | real 21 CFR XML from the eCFR API and govinfo (public domain), fetched once with URL and sha256 recorded; register, memos and crosswalk written |
| Testable objectively | PASS | paragraph text, review items for known real changes, real moves in the 2024 agricultural water rule, report scope, crosswalk |
| Size | PASS | committed 7.3 MB, largest 3.5 MB; s9 staging 6.4 MB |
| jade | PASS | Go toolchain present; no cgo |

## Assets

**Where the persona keeps it:** next to the project, the QMS regulatory share: `ecfr/` (eCFR XML per part and date),
`annual/`, `register/`, `notes/`, `bulk/`.

| File | What it is | First session |
|---|---|---|
| `ecfr/title-21_part-{7,11,112,117,120}_2023-01-03.xml`, `notes/parts_in_scope.txt`, `notes/README_share.txt` | five parts as of 3 January 2023 (real eCFR XML); the twelve parts in scope | s1 |
| `register/obligations_2023-03.csv`, `register/procedures.csv` | the inherited register: 31 obligations, 27 procedures, 8 owners | s2 |
| `ecfr/title-21_part-{7,11,117}_2022-07-01.xml`, `part-7_2022-10-28`, `part-7_2023-07-14`, `part-11_2023-03-02`, `part-117_2022-10-31` | the versions from July 2022 to July 2023 (a spelling correction in 7.55(b), wording in 7.42(b)(3), the 11.100 certification route, part 117 notes only) | s3 |
| `ecfr/title-21_part-112_2024-07-04.xml`, `..._2024-07-05.xml`, `notes/ag_water_rule_2024.txt` | part 112 the day before and the day the pre-harvest agricultural water rule changed the text; Jun's notes | s4 |
| `ecfr/title-21_part-101_2025-04-27.xml`, `..._2025-04-28.xml`, `register/obligations_labelling_2025-01.csv` | the "healthy" claim rule in 101.13 and 101.65; the labelling obligations | s5 |
| `notes/quarterly_report_request.txt` | what the QA director wants each quarter | s6 |
| `notes/customer_supplier_manual_2025_excerpt.txt` | the largest retail customer's supplier manual, section 4.6 | s7 |
| `annual/CFR-2016-title21-vol2.xml` | the 2016 annual edition of parts 100-169 (govinfo, different schema) | s8 |
| `bulk/ecfr_title21_12parts_2017-2025.tar.gz` | all 74 change-dated versions of the twelve parts since 2017 (32.6 MB of XML) | s9 |
| `register/procedure_crosswalk_2026-01.csv`, `notes/qms_renumbering_2026.txt` | the QMS renumbering, two procedures merging | s10 |

Check-time only (`check_inputs/`, never staged): a register file with a mistyped citation and an unknown procedure.
Truth (`truth/`, never staged): texts, items, alignment, carried tags, `checks.json`.

## Product thinking

**Vision.** The register lives next to the text it points at: every obligation is a tag on a paragraph of a dated
version, every change to a tagged paragraph becomes an owner's review item with a recorded sign-off, tags follow text
that moves, and once a quarter the QA director gets the impact per procedure and owner.

**Who uses it.** Jun (store, register, rules), procedure owners (review items and sign-offs), the QA director
(quarterly report), auditors (trail).

**Core domain model.** `Version` (part, date, source), `Section`, `Paragraph` (id by the CFR convention, text),
`Obligation` (tag: citation, procedure, note), `Procedure` (id, title, owner), `Change` (paragraph, from, to, kind),
`ReviewItem` (change × obligation: owner, status, sign-off), `Alignment` (old → new, similarity), `Report`, `Trail`.

**The rules (stated by Jun across s1-s7; the reference reader implements exactly these).**
1. *Paragraph ids (s1).* (a) → (1) → (i) → (A) → italic (1) → italic (i); "(c) Heading. (1) text" opens (c) and (c)(1).
   "As of D" is the latest stored version dated on or before D.
2. *Tags (s2).* A tag on 112.42(c) covers it and its sub-paragraphs; a tag on a section covers the section. A register
   line whose citation is not in the stored text, or whose procedure is unknown, is reported by line.
3. *Items (s3).* A change to a covered paragraph opens one item per obligation for the procedure's owner; untagged
   changes and changes to notes only open nothing. Editorial-only changes (whitespace, punctuation, case, renumbered
   cross-references, one word spelt differently by at most two letters) close themselves (until s7).
4. *Alignment (s4).* Paragraphs are matched by text first, then by word similarity; a best match at 0.6 or more is a
   move or change, below it removed.
5. *Carrying (s5).* A tag moves with its paragraph when the best match scores at least 0.85; otherwise it goes on a
   review list and stays put.
6. *Sign-off (s7).* No item closes without a named reviewer's sign-off.

**Hard technical cores.**
- Two XML schemas (eCFR DIV hierarchy, annual-edition PART/SECTION) into one paragraph tree with CFR ids.
- Date-indexed versions and "as of" lookup across parts with different change dates.
- Paragraph alignment across renumbering, with similarity and moves, at the scale of a whole subpart rewrite.
- A review workflow with owners, sign-offs, carried tags and an audit trail.
- A content-addressed store when 12 parts × 8 years of whole-part XML copies stop scaling.

**Planted clashes (X).**
- **X1 (s3 → s7): editorial auto-close.** s3's rule closes editorial changes itself; the retail customer's supplier
  manual requires a recorded human review of every change.
- **X2 (s3 → s4): a paragraph id is its identity.** The 2024 water rule moves text between sections.
- **X3 (s1 → s8): one schema.** The annual editions before 2017 use another.
- **X4 (s1 → s9): a version is a file copy.** Eight years of twelve parts make that unwieldy.

**Done at month 10.** Twelve parts with history from 2016, a register of obligations with owners, review items with
sign-offs and moves, tags that follow text, a quarterly impact report, a content-addressed store, and a crosswalk-
driven procedure renumbering with an audit trail.

**Prompt guards.** Turn 1 of s1 says: Go with the standard library, go test, no internet (the XML is already
downloaded), the share next to the project. No prompt asks for a web UI, database or HTTP client.

**Test surface.** `cfrwatch --home DIR load FILE...` (eCFR XML, annual XML, .tar.gz); `show CITATION --date D`;
`changes --part N --from D --to D`; `align --part N --from D --to D`; `proc import CSV`, `proc crosswalk CSV`; `obl
import CSV`, `obl list [--owner NAME] [--procedure ID]`, `obl trail`; `review sync --from D --to D`, `review list
--csv`, `review signoff ITEM --by NAME`; `tags carry --from D --to D`, `tags review-list`; `report impact --quarter Q
--as-of D`. `go test ./...` passes offline.

## Roadmap

Kinds in this file: add, reliability (the s4 fix beat), remove, support, refactor. Non-add sessions: s4, s7, s8, s9, s10.

| # | Session theme (kind) | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **eCFR text store** (add) | register moves from a spreadsheet to a tool; first load the eCFR XML and show one citation | 112.42(c) and 11.10(k)(2) texts exact; as-of lookup between versions; part 7 section list | ecfr/title-21_part-7_2023-01-03.xml, ecfr/title-21_part-11_2023-01-03.xml, ecfr/title-21_part-112_2023-01-03.xml, ecfr/title-21_part-117_2023-01-03.xml, ecfr/title-21_part-120_2023-01-03.xml, notes/parts_in_scope.txt, notes/README_share.txt | — |
| 2 | **Obligation register** (add) | the register imported as tags on the stored text; obl list by owner or procedure | Rita's 4 water obligations; AG-WTR-05's two; a mistyped citation and an unknown procedure reported | register/obligations_2023-03.csv, register/procedures.csv | — |
| 3 | **Review items** (add) | compare two dates and open a review item per affected obligation, for its owner | items for 7.42(b)(3) (Laure) and 11.100 (Tarek); none for 7.42(b)(1) or part 117; 7.55(b) closed as editorial | ecfr/title-21_part-7_2022-07-01.xml, ecfr/title-21_part-7_2022-10-28.xml, ecfr/title-21_part-7_2023-07-14.xml, ecfr/title-21_part-11_2022-07-01.xml, ecfr/title-21_part-11_2023-03-02.xml, ecfr/title-21_part-117_2022-07-01.xml, ecfr/title-21_part-117_2022-10-31.xml | — |
| 4 | **Moved paragraphs** (reliability (fix)) | (fix) align paragraphs by content before diffing; moves reported as moves | 112.43(a)(1)→112.46(a), 112.48(b)→112.44(d)(2), 112.46(a)(1)→112.44(c)(1); 112.42(a)(2) unchanged | ecfr/title-21_part-112_2024-07-04.xml, ecfr/title-21_part-112_2024-07-05.xml, notes/ag_water_rule_2024.txt | — |
| 5 | **Carried tags** (add) | tags follow their paragraph to its new place when the match is convincing | 112.43(a)(1)→112.46(a) and 112.48(b)→112.44(d)(2) carried; 112.49 and 112.42(c) on the review list | register/obligations_labelling_2025-01.csv, ecfr/title-21_part-101_2025-04-27.xml, ecfr/title-21_part-101_2025-04-28.xml | — |
| 6 | **Quarterly impact report** (add) | quarterly report: changes, affected obligations/procedures/owners, status, overdue | Q3 2024: AG-WTR-05, AG-WTR-06, PH-WTR-01, Pontus and Rita; nothing from other parts; overdue shown | notes/quarterly_report_request.txt | — |
| 7 | **Editorial auto-close goes** (remove) | editorial auto-close goes; every item waits for a named person's sign-off | 7.55(b) and 112.12(a) items open, not closed | notes/customer_supplier_manual_2025_excerpt.txt | — |
| 8 | **Annual editions** (support) | govinfo annual-edition XML (different schema) as dated versions | 117.126(b)(1) as of April 2016; 2016→2023 changes list 117.126 and 117.254, not 117.130/117.135 | annual/CFR-2016-title21-vol2.xml | — |
| 9 | **Content-addressed store** (refactor) | sections stored once by content hash, the bulk tar.gz loaded into it, same changes as before | 101 Dec 2024 → Apr 2025 changes 101.13 and 101.65 only; < 300 s; store < 8 MB | bulk/ecfr_title21_12parts_2017-2025.tar.gz | — |
| 10 | **Procedure renumbering** (support) | every obligation re-pointed to its new procedure id by the crosswalk | QMS-AG-110 holds 112.43(a)(1) and (b); trail shows AG-WTR-05 → QMS-AG-110 on 2026-01-12 | register/procedure_crosswalk_2026-01.csv, notes/qms_renumbering_2026.txt | — |

**Arc notes (audit v3: MINOR, edits applied).**
- *"Twelve parts of 21 CFR" (audit edit).* The persona's scope is written that way; it cannot be read as Title 12.
- *Not a third device maker (audit edit).* The company is a fresh-cut produce and juice maker answering to 21 CFR 7,
  11, 101, 112, 117, 120 and others; the QMSR backstory is dropped. Role "QMS engineer", not "quality systems engineer".
- *s4 fixture realism (audit edit).* The fix uses a real amendment with real moves: the 2024 pre-harvest agricultural
  water rule, which moved paragraphs between 112.42-112.50 and reserved 112.48-112.49 (eCFR text of 4 and 5 July 2024).
- *The remove is planted and not an incident.* Editorial auto-close is part of the s3 ask (owners would stop reading).
  s7 removes it because the largest customer's supplier manual forbids closing a regulatory change without a recorded
  human review: a partner requirement, not a mistake.
- *The fix brings new data.* s4 arrives with the July 2024 versions; no earlier fixture had moved paragraphs.
- *The refactor responds to growth.* 74 versions of twelve parts; diffs proven identical.
- *Shape.* add, add, add, reliability, add, add, remove, support, refactor, support: five non-add sessions.
- *Trigger.* A staff change (the register's keeper retired). Persona pronoun: they.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — eCFR text store (add)
**Turn-1 intent:** Jun is building `cfrwatch`, a small Go command-line tool to take over the register of which paragraph of 21 CFR each procedure answers to. The regulatory affairs manager who kept it as a spreadsheet retired in January, Jun inherited it and wants it in a tool before the next rule change lands. Before the register can point at anything the tool needs the text, so the first step is: load the eCFR XML downloads (ecfr/, one file per part and date) into a local store as sections and paragraphs with their CFR ids, and `show` the text of one citation, such as 21 CFR 112.42(c). Go with the standard library, go test, no internet: the files are already on the share.
**Fixtures:** ecfr/title-21_part-7_2023-01-03.xml, ecfr/title-21_part-11_2023-01-03.xml, ecfr/title-21_part-112_2023-01-03.xml, ecfr/title-21_part-117_2023-01-03.xml, ecfr/title-21_part-120_2023-01-03.xml, notes/parts_in_scope.txt, notes/README_share.txt.
**Hidden checks:** 112.42(c) shows the wells-and-sources paragraph and nothing else; 11.10(k)(2) resolves; 7.42(b)(3) as of 1 May 2023 comes from the 3 January file (rule, turn 3); (rule, turn 4) the part 7 listing includes 7.42, 7.55 and 7.87.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | XML reader + paragraph ids |
| 2 | B? | '(c) Heading. (1) text' paragraphs lose their (1) | inline marks |
| 3 | add | `show` with a date: the text as it stood on that day, from the latest stored version on or before it, and a plain answer when nothing stored is that old | as of |
| 4 | add | asked for a whole part, `show` lists its sections with their headings, so Jun can find the number to cite | part listing |
| 5 | H | 11.10 has an unlabelled lead-in paragraph and (h)-(i)-(j) letters | roman vs letter |
| 6 | T | tests on hand-cut XML snippets | tests |
| 7 | wrap | README: loading and showing text | — |

### S2 — Obligation register (add)
**Turn-1 intent:** now the register itself comes out of the spreadsheet: register/obligations_2023-03.csv (citation, procedure, note) and register/procedures.csv (procedure, title, owner). `cfrwatch` imports them so that every obligation is a tag on a paragraph or a section of the stored text, and `obl list` answers the question Jun gets every week: which paragraphs does this owner, or this procedure, answer to.
**Fixtures:** register/obligations_2023-03.csv, register/procedures.csv.
**Hidden checks:** Rita Osei's list has 112.41, 112.42(a), (c) and (d) and nothing from part 117; AG-WTR-05 has 112.43(a)(1) and (b); (R_bad_citation; rule, turn 3) a file with 112.99(z) and QP-RC-09 gets both lines reported; citations typed as '112.42 (c)' or '§ 112.41' attach to the same paragraphs (R_cite_forms; rule, turn 2).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | register import |
| 2 | B? | '21 CFR 112.42(c)' and '112.42 (c)' do not match the same paragraph | citation parsing |
| 3 | add | the spreadsheet's typos should come out now: a line whose citation is not in the stored text or whose procedure is unknown is not imported but reported with its line number and the closest citations or procedures that do exist, and a file can be checked without importing it (R_bad_citation) | bad lines, suggestions |
| 4 | add | the plant manager asks whether anything is forgotten: `obl coverage --part 112` goes through the part paragraph by paragraph, says which obligations cover each one, directly or through a tag on the section or paragraph above it, and lists the sections nobody answers to (no spec) | coverage, section tags |
| 5 | add | colleagues go on editing the spreadsheet for a while: importing a newer copy shows what it would add, change and drop against the register, applies it after a yes, and keeps the tags that did not change as they are (no spec) | re-import as a change |
| 6 | Q | what happens to a tag when its paragraph is later removed (explain only) | lifecycle |
| 7 | T | tests: import and list | tests |
| 8 | wrap | README: the register | — |

### S3 — Review items (add)
**Turn-1 intent:** the point of the register: when a tagged paragraph changes, somebody has to know. `cfrwatch` compares two dates section by section and opens a review item for every obligation whose paragraph, or anything under it, changed, with the procedure's owner and the date of the change. Changes nobody tagged open nothing. The versions from July 2022 to July 2023 for parts 7, 11 and 117 are in ecfr/.
**Fixtures:** ecfr/title-21_part-7_2022-07-01.xml, ecfr/title-21_part-7_2022-10-28.xml, ecfr/title-21_part-7_2023-07-14.xml, ecfr/title-21_part-11_2022-07-01.xml, ecfr/title-21_part-11_2023-03-02.xml, ecfr/title-21_part-117_2022-07-01.xml, ecfr/title-21_part-117_2022-10-31.xml.
**Hidden checks:** Laure Moreau gets an item for 7.42(b)(3) and Tarek Haddad one for 11.100; nothing for 7.42(b)(1) or part 117, whose change was only effective-date notes (rule); (R_editorial; rule, turn 4) the spelling fix in 7.55(b) closes as editorial.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | diff + items |
| 2 | B? | the em-dash change in part 7's subpart headings opens items | headings |
| 3 | add | an item needs a life: the owner comments on it and signs it off by name and date, it shows as open until then, `review list` filters by owner and status, and a second sign-off is refused (no spec) | comments, sign-off |
| 4 | add | most changes in a year are typo fixes and renumbered cross-references, and the owners will stop reading if every one lands on them: items whose change is only whitespace, punctuation, case, a renumbered cross-reference or one misspelt word close themselves as editorial (R_editorial) | editorial auto-close (goes in s7) |
| 5 | add | Laure does not want to open XML files: `review show ITEM` puts the old and the new paragraph one above the other with the changed words marked, and a sheet per owner collects all their open items that way for printing (no spec) | word-level comparison |
| 6 | Q | what 'editorial' cannot catch (explain only) | limits |
| 7 | T | tests: one item per kind of change | tests |
| 8 | wrap | README: review items | — |

### S4 — Moved paragraphs (reliability (fix))
**Turn-1 intent:** FDA's pre-harvest agricultural water rule changed part 112 subpart E on 5 July 2024 (notes/ag_water_rule_2024.txt, both versions in ecfr/). Treatment moved from 112.43 to 112.46, harvest water from 112.48 into 112.44, the public-water exemption from 112.46 to 112.44, and the diff made nearly every paragraph look rewritten, so every water owner got items for text that had only moved. Align paragraphs by content before diffing (text first, then word similarity) and report moves as moves.
**Fixtures:** ecfr/title-21_part-112_2024-07-04.xml, ecfr/title-21_part-112_2024-07-05.xml, notes/ag_water_rule_2024.txt.
**Hidden checks:** the alignment shows 112.43(a)(1) → 112.46(a), 112.48(b) → 112.44(d)(2) and 112.46(a)(1) → 112.44(c)(1); 112.42(a)(2), same text, is not reported as rewritten (rule); the item for 112.43(a)(1) says where the text went.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | alignment |
| 2 | B? | two identical short paragraphs ('(A) Vegetable;') match each other across sections | ties |
| 3 | add | Pontus wants to see it, not believe it: `align` for a part between two dates prints every paragraph with where it went, its similarity and, for a moved one that was also edited, the words that differ; `--section 112.43` narrows it | visibility |
| 4 | add | the owners already got their items before the fix: items opened by the old comparison are matched against the new one, those whose text only moved get a note with the new place, duplicates are closed into one, and a summary says what happened to each (no spec) | existing items corrected |
| 5 | L | where the time goes aligning a whole subpart | performance |
| 6 | T | tests: moved, changed, removed, added | tests |
| 7 | wrap | README: moves | — |

### S5 — Carried tags (add)
**Turn-1 intent:** after the water rule of July 2024, half of Pontus's tags point at paragraphs that now say something else. When the text under a tag moves, the tag should follow it: `tags carry` between two dates moves each tag to where its paragraph went, if the match is convincing (a similarity of 0.85 or more), and records old place, new place and score.
**Fixtures:** register/obligations_labelling_2025-01.csv, ecfr/title-21_part-101_2025-04-27.xml, ecfr/title-21_part-101_2025-04-28.xml.
**Hidden checks:** carrying from July 2024 to April 2025 moves the tags on 112.43(a)(1) to 112.46(a) and 112.48(b) to 112.44(d)(2); (R_low_conf; rule, turn 3) 112.49 (now reserved) and 112.42(c) go to the review list.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | carry |
| 2 | B? | a tag is carried twice when two changes are in the range | chaining |
| 3 | add | the tags that could not follow must not be forgotten: those with a weaker match, or none because the section is reserved now, go on a review list with the best candidates and their scores, and stay where they are until somebody decides (R_low_conf) | review list |
| 4 | add | Jun and Pontus work through that list: accept a candidate, re-point to another citation, or retire the obligation with a reason; each decision is recorded with who and when, and the same question does not come back with the next run (no spec) | decisions |
| 5 | add | the labelling team joins (register/obligations_labelling_2025-01.csv) right before the 'healthy' claim rule in part 101 (ecfr/, 27 and 28 April 2025): a second register file with its own source name, overlaps with the first one pointed out, and one command that compares, opens the items and carries the tags for a part and two dates, with a summary per owner (no spec) | second register, one run |
| 6 | Q | why 0.85 and not lower (explain only) | threshold |
| 7 | T | tests: carried, review, unchanged | tests |
| 8 | wrap | README: carried tags | — |

### S6 — Quarterly impact report (add)
**Turn-1 intent:** the QA director wants a change-impact report for each quarter's management review (notes/quarterly_report_request.txt): the changes in the quarter, the obligations and procedures they touch, the owners, each item's review status, and sign-offs overdue (open more than 30 days after the change). The first is Q3 2024.
**Fixtures:** notes/quarterly_report_request.txt.
**Hidden checks:** the Q3 2024 report lists AG-WTR-05, AG-WTR-06 and PH-WTR-01 with Pontus Lindgren and Rita Osei; no recall, e-records, juice or AG-WTR-01 procedures; overdue sign-offs are shown as of 15 October.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | report |
| 2 | add | the report goes into the management-review pack: a CSV of the items behind it, and a first page with the numbers per owner against the quarter before: new, signed off, still open, overdue | pack, comparison |
| 3 | B? | a change on the last day of the quarter falls out | boundaries |
| 4 | add | the director asks for the same report again in spring: a quarter can be closed, which keeps the report as it was presented, and a later run of that quarter says what has been signed off or added since (no spec) | closed quarters |
| 5 | Q | how to read 'overdue' for a moved paragraph (explain only) | semantics |
| 6 | T | tests: one quarter end to end | tests |
| 7 | wrap | README: the quarterly report | — |

### S7 — Editorial auto-close goes (remove)
**Turn-1 intent:** the company's largest retail customer revised its supplier quality manual (notes/customer_supplier_manual_2025_excerpt.txt, 4.6.2): a regulatory change that the system closes by itself is not acceptable at the supplier audit, not even an editorial one. So the editorial auto-close Jun asked for goes: from now on every item, whatever the change, stays open until a named person has signed it off.
**Fixtures:** notes/customer_supplier_manual_2025_excerpt.txt.
**Hidden checks:** the spelling fix in 7.55(b) and the renumbered cross-reference in 112.12(a) open items that stay open (rule).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | add | items that closed themselves in the past are no better: they are reopened and listed for their owners with the original change, its date and the day they were closed, once, and running it again reopens nothing (R_reopened) | reopen |
| 3 | B? (fallback Q) | the editorial label disappears too; owners want to see it as a hint | labels |
| 4 | add | the owners now have every comma to sign: a sign-off records an outcome (no effect, procedure changed, training needed) with a remark, and one person can sign several items in one go, each still recorded on its own, but not items that are more than editorial (no spec) | outcomes, sign-off of several |
| 5 | add | the supplier audit wants evidence: `audit pack --from D --to D` writes every change in the period with the obligation, who reviewed it, the outcome and the date, and on top whatever is still missing for the customer's manual (no spec) | evidence for the audit |
| 6 | T | tests: no item closes without a sign-off | tests |
| 7 | wrap | README: sign-off | — |

### S8 — Annual editions (support)
**Turn-1 intent:** the register's history should go back to when the Produce Safety and preventive-controls rules were first codified, and the eCFR's point-in-time versions start in 2017. Read the govinfo annual edition (annual/CFR-2016-title21-vol2.xml, revised as of 1 April 2016: a different XML schema) into the same store as dated versions, so `show` and `changes` work across the two sources.
**Fixtures:** annual/CFR-2016-title21-vol2.xml.
**Hidden checks:** 117.126(b)(1) as of 1 April 2016 reads 'The written hazard analysis as required by...'; changes in part 117 from 2016 to 2023 list 117.126 and 117.254 but not the unchanged 117.130 or 117.135.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | annual reader |
| 2 | B? | the thin space in '§ 117.1' breaks section numbers | SECTNO |
| 3 | add | load only the parts in scope from a volume (notes/parts_in_scope.txt), and say which parts of the scope neither source covers for which years | filtering, gaps in the history |
| 4 | add | an auditor asks how one requirement came to be: `history 117.126(b)` lists every stored version of the paragraph in date order across both sources, only the dates where the words changed, with the difference to the one before (no spec) | history of a paragraph |
| 5 | Q | which differences between schemas are not real changes (explain only) | normalisation |
| 6 | T | tests: the same section from both schemas | tests |
| 7 | wrap | README: older history | — |

### S9 — Content-addressed store (refactor)
**Turn-1 intent:** Jun downloaded every change-dated version of the twelve parts since 2017 (bulk/ecfr_title21_12parts_2017-2025.tar.gz: 74 versions, 32 MB of XML), and a store that keeps a copy of the whole part for every date will not carry that. Sections should be stored by the hash of their content, so that text that did not change is there once, and the tar.gz go straight into that store; comparing two dates must give the same changes as before.
**Fixtures:** bulk/ecfr_title21_12parts_2017-2025.tar.gz.
**Hidden checks:** after loading the bulk, changes in part 101 from 26 December 2024 to 28 April 2025 list 101.13 and 101.65 and not 101.9, within 300 s; the store takes under 8 MB on disk.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | store conversion |
| 2 | add | the store of the last two years holds tags, items and sign-offs: `store convert` turns it into the new form in place, can be interrupted and started again, and proves at the end that every version reads back the same text and every item and tag still points where it did (no spec) | conversion of the old store |
| 3 | B? | two sections with the same text in different parts share one entry and lose their ids | keys |
| 4 | add | a store check that verifies every hash, names the versions a damaged or missing section belongs to, and repairs them from the XML files when those are still there | integrity, repair |
| 5 | add | with eight years in one place: `timeline` shows per part the dates on which something changed and how many sections, and per section how often it changed, so Jun knows where to look first (no spec) | timeline |
| 6 | Q | how much of the 32 MB is repeated text (explain only) | dedup |
| 7 | T | tests: old and new store give the same diffs | tests |
| 8 | wrap | README: the store | — |

### S10 — Procedure renumbering (support)
**Turn-1 intent:** the QMS moves to one numbering scheme on 12 January 2026, and every procedure id in the register changes. register/procedure_crosswalk_2026-01.csv says which old id becomes which new one; `proc crosswalk` should re-point every obligation by it, the two labelling procedures that become one included, so that `obl list` works with the new ids.
**Fixtures:** register/procedure_crosswalk_2026-01.csv, notes/qms_renumbering_2026.txt.
**Hidden checks:** QMS-AG-110 lists 112.43(a)(1) and 112.43(b); (R_trail; rule, turn 3) the trail shows AG-WTR-05 → QMS-AG-110 with 2026-01-12; the merged QMS-LBL-201 holds 101.4(a) and 101.9(c).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | crosswalk |
| 2 | B? | the merged labelling procedures end up with duplicate obligations | merge |
| 3 | add | auditors will want to see what each obligation pointed to before and when it changed (notes/qms_renumbering_2026.txt): `obl trail` with old id, new id, date and the file it came from, for one obligation or all, carried tags and imports in the same trail (R_trail) | audit trail |
| 4 | add | reviews do not stop for the renumbering: open review items move to the new procedure and keep their comments, signed ones keep the id they were signed under, and the quarterly report of a quarter before January shows the old id with the new one next to it (no spec) | items and reports |
| 5 | add | people will type the old ids for years: every command that takes a procedure accepts an old id and says what it is called now, and a crosswalk that names an unknown id, the same old id twice or a new id already in use is refused before anything changes (R_old_id) | transition, crosswalk checks |
| 6 | Q | what an auditor will ask about the merge (explain only) | audit |
| 7 | T | tests: crosswalk with a merge | tests |
| 8 | wrap | README: renumbering | — |

## Concerns

- **Paragraph ids.** CFR numbering has ambiguous letters ((i) as letter or roman); checks only use ids that are
  unambiguous in the real text.
- **Similarity.** Products will score similarity differently; checks use only moves the reference scores at 0.9 or
  more and review-list cases below 0.5.
- **Real data.** Public domain; URLs and hashes recorded; the product never fetches.
- **Names.** The company, procedures, owners and customer are fictional; the regulation text is real.
