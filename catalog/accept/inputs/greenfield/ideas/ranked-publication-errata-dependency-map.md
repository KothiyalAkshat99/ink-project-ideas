# erratum — errata manager for an AsciiDoc handbook series kept in Git (TypeScript on Node 20+, commander + yaml + vitest from s1, own AsciiDoc-subset reader, system git from s8, offline)

**Status:** new (phase 2, 2026-12-11) · **Domain:** technical publishing / production editing · **Depth:** 4/5
**File id:** `ranked-publication-errata-dependency-map` (product name `erratum`; the id is kept).

**Persona:** Ingrid Solberg, 42, production editor at a small technical publisher in Oslo (fictional) that publishes
engineering handbooks in three editions with print-on-demand reprints. Authors write AsciiDoc in Git, Asciidoctor
builds the PDF and EPUB, and Ingrid maintains the build scripts in TypeScript because the house tooling runs on Node.
A maintenance fitter reported that the M12 bolt torque in the Hydraulic Assembly Handbook is wrong (58 N·m instead of
85 N·m); the value had been copied into two later editions, a torque table, a figure caption, a cross-reference link
text and the quick-reference appendix, and the 2023 fix for another error missed its table. Her errata process today
is a CSV log and memory. Technical: reads diffs, writes small CLI tools, knows Git well.

**Why not an existing tool:** Asciidoctor has no notion of a correction across editions; grep finds every "58" (part
numbers, pressures, a JIC fitting that really is 58 N·m); the commercial content systems the publisher looked at
want the books moved out of Git. She wants a small CLI next to the books that knows the house rules.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 20 or later (jade has Node 22), npm with an offline cache
(`npm ci --offline` from `vendor/npm-cache`), vitest as the test runner, `tsc` to `dist/`, a `bin` entry `erratum`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| commander 12.1.0 | `index`, `report`, `add`, `find`, `propose`, `approve`, `status`, `follow`, `apply`, `publish` subcommands | npm cache tarball | s1 |
| yaml 2.6.1 | the errata register `errata/errata.yaml` (round-trips comments), the reprint batch file | npm cache | s1 |
| vitest 2.1.8 (+ its tree) | tests per house rule (anchors, numbering, matching, decoys) | npm cache | s1 |
| typescript 5.6.3, @types/node 20.17.10 | compile | npm cache | s1 |
| system `git` (child_process) | edition-3 history: renames, moved passages (no Git library) | OS | s8 |

**Kept hand-written (the measurable core):** the AsciiDoc-subset reader (includes, anchors `[[id]]`/`[#id]`,
headings and section numbering with appendices, CSV and PSV tables, captions, xrefs), the use-finder with the house
matching rules (units, table keys, captions, link text, derived lbf·ft values), decoy rejection, change sets,
competing proposals, per-printing status, Git rename/move following, the batch applier, the errata page and printer
list. No AsciiDoc library (asciidoctor.js is not added: it renders, it does not answer "where is this value used").

**System libraries:** none. `git` (present on jade) from s8.

**Vendoring:** `vendor/npm-cache/` (≈ 30 MB with vitest's tree incl. the esbuild linux-x64 binary) + a committed
`package-lock.json`; `node_modules/`, `dist/`, `out/` gitignored.

**Growth set:** everything at s1 (commander, yaml, vitest, typescript); s8 uses the system `git`; no new packages.

**Size:** the books folder is 0.1 MB; the s9 series 0.3 MB (541 files); the errata register stays under 100 KB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Node + npm on jade; npm cache with the exact lockfile; vitest's esbuild binary is linux-x64 |
| Run offline | PASS | files in, files out; `git` on a bundle cloned locally |
| Assets obtainable | PASS | all generated (`gen/make_erratum.py`, seed 4406): three editions, reader reports, errata log, printings, a Git bundle with fixed commit ids, a 12-title series and a 30-fix batch |
| Testable objectively | PASS | every use is a file:line set computed by an independent reader of the written files; decoys are exact sets |
| Size | PASS | 0.4 MB samples, 20 KB truth |
| Growth | PASS | a year of production work: reports, fixes, printings, a restructure, a reprint |
| Vendored weight | PASS | ≈ 30 MB npm cache |

## Assets

**Where the persona keeps it:** the project is the publisher's `production-tools` repo next to the books:
`books/hydraulic-assembly-handbook/ed1|ed2|ed3/` (AsciiDoc sources, `tables/*.csv`, `images/`), `books/ASCIIDOC-SUBSET.txt`,
`errata/` (old log, reader reports, matching rules, proposals, printings, the reprint batch), `repos/` (the edition-3
Git bundle), `series/` (the 12 titles for the reprint).
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-publication-errata-dependency-map/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s6, s7, s8, s9); earlier files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| Hydraulic Assembly Handbook ed1 (2019, 6 chapters), ed2 (2021, + fluids chapter and quick-reference appendix), ed3 (2024, reordered, flanges and seals merged, `[#id]` anchors), with CSV tables and SVG figures | generated, own text, CC0 | 49 KB | s1 → all |
| `ASCIIDOC-SUBSET.txt` (the house subset) | own | 1 KB | s1 |
| old errata log 2019–2024 (3 corrections), reader reports 2025 (6), `MATCHING.txt` (house rules for what counts as a use) | generated | 3 KB | s2, s3, s4 |
| flushing proposals (two wordings with rationale) | generated | 1 KB | s6 |
| printings.csv (6 printings, cut-off dates) | generated | 0.3 KB | s7 |
| `repos/hydraulic-handbook-ed3.bundle` (3 commits; the last moves the torque section to a new chapter and renames its anchor) | generated with system git, fixed dates and identities | 6 KB | s8 |
| `series/` 12 titles × 3 editions (shared house chapters + a procedures chapter each) + `errata/reprint-batch-2026.yaml` (30 fixes: 2 duplicates, 1 chained) | generated | 0.3 MB | s9 |
| `check_inputs/books_broken/` (an edition with a duplicate anchor and a missing include) | generated, never staged | 50 KB | s1 check |
| truth `s1…s10.json` | reference reader in the generator | 20 KB | hidden checks only |

**Gaps / synthesised stand-ins:** handbook text, values and the publisher are invented (torque values are typical
published figures for µ = 0.14, not copied from any standard); the bundle's commit ids are stable because dates and
identities are fixed (the bundle bytes can differ between git versions; the ids cannot).

## Product thinking

**Vision.** Record a correction once, see every place in every edition where it applies (and nowhere else), track it
per printing, follow it when authors move things, apply a reprint's worth of fixes in one go, and publish the errata.

**Who uses it and why.** Ingrid for every reader report and reprint; the series editor reads the status table; the
printer gets the change list; readers get the public errata page.

**Core domain model.**
- `Edition`: book, number, source folder (or Git repo), files; `Passage`: anchor id, kind (section/table/figure/block),
  section number, file:line span.
- `Correction`: id, anchor, wrong text, right text, table keys, reports, status, approval date, proposals; `ChangeSet`:
  several locations changed together.
- `Use`: edition, file:line, kind (text, table cell, caption, xref link text, derived value).
- `Printing`: edition, number, date, corrections-through date, in or out of print.

**Hard technical cores.**
- AsciiDoc subset: nested includes with correct file:line, CSV includes inside tables, `[[id]]` and `[#id]`, section
  numbering with chapters inserted between editions and lettered appendices.
- Matching: unit spellings, table row/column keys, captions, link text, derived conversions; decoys with the same
  number (a JIC fitting really is 58 N·m, a 58 bar relief setting, part no. 58-1204, 58 °C).
- A sentence wrapped across two lines; competing proposals on one span.
- Git: find where an approved passage went after a move and an anchor rename; list xrefs it broke.
- Batch: 30 fixes in approval order, duplicates once, a chained fix, across 541 files, fast and repeatable.

**Done at month 10.** `erratum` indexes every edition, turns reader reports into corrections, finds every use with
the house rules, groups multi-place changes, keeps competing wordings until approval, reports status per printing,
follows passages through Git history, applies reprint batches, and writes the public errata page and the printer's
change list.

**Session-killer guards.**
- Turn 1 of every session: "the books and errata files are in the project folder, I can't copy anything else onto
  that machine" and "keep builds and test output inside the project folder".
- Turn 1 of s1 names the vendored set (commander, yaml, vitest, typescript in the npm cache; no internet).
- `erratum apply` defaults to a dry run; files change only with `--write`, and checks run on copies.

**Product over months:** index editions → reports to corrections → find every use → decoys and derived values →
change sets → competing wordings → printing status → follow moved passages in Git → reprint batch across the series
→ errata page and printer list.

**Planted clashes (X):**
- **X1 (s1 → s8): an edition is a folder vs an edition is a history.** s1–s7 read each edition from a folder. In s8 the
  ed3 source lives in Git and an approved passage was moved to another file with a new anchor after approval; uses
  recorded by file:line and anchor must be re-found from history, and the two xrefs to the old anchor are now broken.
- **X2 (s3 → s4/s5): a use is a string match vs a use is a place with meaning.** s3 finds the wrong value near the
  passage. s4 adds the same number in unrelated places (must not count) and converted values (must count); s5 needs
  one correction to change a caption, a table header and a sentence together, so a correction holds several places.
- **X3 (s2 → s6/s7): a correction is one fix vs a correction has a life.** s2 records wrong → right. s6 brings two
  competing wordings for one span (one is approved, the other superseded); s7 needs approval dates against printing
  cut-offs, and shows that "listed as fixed" is not "fixed in the source".

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `erratum index BOOKDIR [--json]`, `erratum report REPORTS.csv`, `erratum add|import-log`,
`erratum find ID [--json]`, `erratum propose|approve`, `erratum status [--printings FILE]`, `erratum follow ID --repo
DIR`, `erratum apply [--batch FILE] [--write]`, `erratum publish OUTDIR`. Locations are `edN/<file>:<line>`
relative to the book folder; `npx vitest run` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Index the editions** (add) | index every anchored passage per edition with section numbers; which ids are in which editions | ed1 25 / ed2 29 / ed3 28 anchors; sec-bolt-torque = 2.2 / 3.2 / 4.2; `[#id]` shorthand; appendix A; CSV includes; duplicate anchor and missing include refused | books/…/ed1–ed3, ASCIIDOC-SUBSET.txt | start, B?, add+Q, M, T, wrap | commander, yaml, vitest, typescript |
| 2 | **Reports to corrections** (add) | import the old CSV log; turn reader reports into corrections by edition + section number | R-0101/0102/0103 → one correction (E-2025-01); R-0104 section 9.4 unresolved; R-0105 → existing E-2023-02; register in errata.yaml round-trips | errata/errata-log-2019-2024.csv, reader-reports-2025.csv, MATCHING.txt | start, B?, Q, M, T, wrap | none new |
| 3 | **Find every use** (add) | every place the M12 torque error appears in every edition | text line, table cell in an included CSV, figure caption, xref link text, quick-reference row: ed1 4 places, ed2 and ed3 5 | (none new) | start, B?, add+Q, M, T, C?, wrap | none new |
| 4 | **Decoys and derived values** (reliability, **X2**) | 58 also appears as a JIC torque, a pressure, a part number, a temperature: never flag; but the lbf·ft conversions are part of the fix | decoys per edition = reference (JIC table row, quick-ref JIC row, 58 bar, 58-1204, 58 °C); derived 43 lbf·ft in text and table; unit spellings | (none new) | start, B?, X, M, T, wrap | none new |
| 5 | **One change, several places** (add, **X2**) | the psi → bar fix: caption, table header and sentence as one change set | E-2023-01 ed1 3 places, ed2 2, ed3 1 (table header); applying a change set is all or nothing | (none new) | start, B?, add+Q, M, T, O?, wrap | none new |
| 6 | **Competing wordings** (add, **X3**) | keep two proposed wordings with rationale until she approves one; the quick reference follows | two proposals on one span; approve B → A superseded; sentence wrapped over two lines replaced whole; quick-ref row line 12 follows | errata/flushing-proposals.txt | start, B?, Q, M, T, wrap | none new |
| 7 | **Status per printing** (add, **X3**) | which printings have each fix, which are out of print, which say fixed but are not | status table = reference: E-2021-01 ed2 p2 "listed fixed, still wrong"; E-2023-01 still wrong in ed3; E-2025-01 open everywhere in print | errata/printings.csv | start, B?, add+Q, M, T, wrap | none new |
| 8 | **Follow moved passages** (support, **X1**) | ed3 now lives in Git; a restructure moved the torque section and renamed its anchor after approval; follow it | move commit 689d723 (2025-11-03); sec-bolt-torque → sec-assembly-torque in assembly.adoc:7 (section 4.1); uses re-found; broken xrefs flanges-and-seals.adoc:8, commissioning.adoc:15 | repos/hydraulic-handbook-ed3.bundle | start, X, B?, Q, M, T, wrap | system git |
| 9 | **The reprint batch** (optimise) | 30 approved fixes across the 12-title series in one go, duplicates once, in approval order, fast | 28 applied, B-28 and B-29 duplicates, B-30 chained after B-13; 99 files / 132 lines changed; untouched titles keep 58; < 5 s; second run changes nothing | series/, errata/reprint-batch-2026.yaml | start, L, B?, W?, M, O?, wrap | none new |
| 10 | **Errata page + printer list** (remove / support) | the public errata page (AsciiDoc) and the printer's change list; the old CSV report goes; README for the next editor | page entries per edition = reference; printer list ed3 = uses; old `report --csv` explains its replacement; byte-identical re-run | (none new) | start, B?, remove, add, outside, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its JSON and table output, its edge cases and its
vitest tests. Merge two neighbouring small turns rather than sending a five-minute one.

### S1 — Index the editions (add)
**Turn-1 intent:** wants a TypeScript CLI `erratum` next to the books. First: index the three editions of the
Hydraulic Assembly Handbook in books/hydraulic-assembly-handbook/ed1, ed2, ed3: every anchored passage (sections,
tables, figures) with its anchor id, kind, printed section number and file:line, following the include:: lines into
chapter files and CSV tables, and a matrix of which ids appear in which edition. books/ASCIIDOC-SUBSET.txt says what
the house actually uses. commander, yaml, vitest and typescript are in the npm cache; no internet, nothing else.

**Deps before this session:** commander 12.1.0, yaml 2.6.1, vitest 2.1.8, typescript 5.6.3, @types/node 20.17.10 in `vendor/npm-cache` with a committed package-lock.json.

**Hidden checks:**
- Anchor counts: ed1 25, ed2 29, ed3 28; ids only in ed2/ed3: app-quick-ref, ch-fluids, sec-fluid-viscosity,
  sec-fluid-cleanliness; ch-seals not in ed3; 24 ids in all three editions.
- Section numbers: sec-bolt-torque 2.2 (ed1), 3.2 (ed2), 4.2 (ed3); sec-backup-rings 5.2 / 6.2 / 5.4; the quick
  reference is appendix A (not chapter 8).
- ed3's `[#sec-backup-rings]` shorthand indexed like `[[id]]`.
- file:line points into the chapter file, not book.adoc (sec-bolt-torque in ed1 is bolted-joints.adoc:13).
- A QA edition with a duplicate anchor (sec-hose-selection twice) and an include of a missing CSV → both reported with
  file:line, the rest indexed.
- `npx vitest run` passes offline.

**Stretch (driver pulls if the model finishes early):** table of contents per edition as Markdown [= reference
section list]; `--diff ed1 ed3` of id sets [= reference]; anchor kinds counted per edition.

**Fixtures:** `books/hydraulic-assembly-handbook/ed1/`, `ed2/`, `ed3/` (book.adoc, chapter .adoc files, tables/*.csv,
images/*.svg), `books/ASCIIDOC-SUBSET.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reader + index |
| 2 | B? (fallback Q) | ed2's bolted joints shows as 2.2, but the printed book says 3.2 | chapter inserted, numbering |
| 3 | add+Q | the appendix and its lettering; and how anchors inside included CSV tables are handled | appendix + includes |
| 4 | M | ed3's author writes [#id]: same thing | anchor shorthand |
| 5 | T | which ids are in which editions as a matrix plus JSON | matrix + JSON |
| 6 | wrap | README and clean build | — |

### S2 — Reports to corrections (add)
**Turn-1 intent:** wants the errata register started: import her old CSV log (errata/errata-log-2019-2024.csv) and
turn this year's reader reports (errata/reader-reports-2025.csv) into corrections. Readers cite edition and the printed
section number, so the report must be mapped to the anchor through the index; several reports about the same error
become one correction with all their report ids; reports that cannot be placed are listed, not guessed. The register
is errata/errata.yaml, edited by hand too, so comments must survive. errata/MATCHING.txt has her rules for later.

**Deps before this session:** none new.

**Hidden checks:**
- R-0101 (ed3 4.2) and R-0102 (ed2 3.2) both map to sec-bolt-torque; R-0103 (ed3 A, the quick reference row) is the
  same error → one correction E-2025-01 carrying R-0101, R-0102, R-0103.
- R-0104 cites ed3 section 9.4 (does not exist) → unresolved, listed with its quoted text.
- R-0105 (ed2 6.2, "Teflon") → the existing E-2023-02 from the old log, not a new correction.
- R-0106 (ed3 6.1) → sec-flushing (a new correction, no fix chosen yet).
- Old log imported: E-2021-01 (ed1 3.1 → sec-hose-selection), E-2023-01 (ed2 7.2 → sec-pressure-test), E-2023-02
  (ed2 6.2 → sec-backup-rings).
- A hand comment in errata.yaml survives an `add` (yaml document round-trip).

**Stretch (driver pulls if the model finishes early):** R-0104 placed by its quoted text instead [sec-flushing, ed3];
`erratum show E-2025-01` lists the reports with dates; report channels counted.

**Fixtures:** `errata/errata-log-2019-2024.csv`, `errata/reader-reports-2025.csv`, `errata/MATCHING.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | report → anchor mapping |
| 2 | B? (fallback Q) | the ed2 report about 3.2 landed on the property-classes section | per-edition numbering |
| 3 | Q | what happens to a report for a section that doesn't exist; explanation only | unresolved list |
| 4 | M | the quick-reference report is the same error: merge it | merge rule |
| 5 | T | the register file stays hand-editable with comments | yaml round-trip |
| 6 | wrap | README | — |

### S3 — Find every use (add)
**Turn-1 intent:** for E-2025-01 (M12 class 8.8: 58 N·m should be 85 N·m) wants every place the error appears in
every edition: the passage text, the torque table (an included CSV), the figure caption, the cross-reference in the
flanges chapter whose link text quotes the value, and the quick reference, as edition, file:line, anchor and kind;
JSON for her scripts. errata/MATCHING.txt has the house rules.

**Deps before this session:** none new.

**Hidden checks:**
- ed1: bolted-joints.adoc:17 (text), tables/torque-metric.csv:5 (M12 row, class 8.8 N·m), bolted-joints.adoc:34
  (caption of fig-flange-sequence), flanges.adoc:8 (xref link text).
- ed2: the same four + appendix-quick-reference.adoc:8; ed3: the same with flanges-and-seals.adoc:8 for the xref.
- The CSV cell location is the CSV file and line, not the include line in the chapter.
- The commissioning chapter's plain `<<sec-bolt-torque>>` (no value) is listed as a reference, not as a use.
- E-2021-01: ed1 hoses.adoc:8 and tables/hose-2sn.csv:4; ed2 only the table (the 2021 fix missed it); ed3 none.

**Stretch (driver pulls if the model finishes early):** counts per edition in a summary line [ed1 4, ed2 5, ed3 5];
`--edition 2` filter; output sorted by edition then file:line.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | use finder |
| 2 | B? (fallback Q) | the torque table isn't listed | CSV include cells |
| 3 | add+Q | xref link text counts; and how plain xrefs without the value are shown | xref rule |
| 4 | M | the bend-radius correction from 2021 too | second correction |
| 5 | T | find + register: uses stored on the correction | persistence |
| 6 | C? (fallback L) | its claim "covers all editions" → ed2's appendix missing | appendix coverage |
| 7 | wrap | README | — |

### S4 — Decoys and derived values (reliability, X2)
**Turn-1 intent:** 58 appears all over the book in places that have nothing to do with the M12 bolt: the -10 JIC
fitting really is 58 N·m, the flushing relief is 58 bar, the seal kit is part no. 58-1204, the fluid limit is 58 °C.
None of those may ever be flagged. But the lbf·ft values next to the wrong torque (43 lbf·ft in the text and in the
table's lbf·ft column) are part of the same correction and must be found and fixed with it (85 N·m = 63 lbf·ft).
Unit spellings in the books vary (N·m, Nm, N m).

**Deps before this session:** none new.

**Hidden checks:**
- Not flagged (ed3): tables/jic-torque.csv:5, appendix-quick-reference.adoc:10 (JIC row), hoses.adoc:9 (58 bar),
  hoses.adoc:23 and flanges-and-seals.adoc:28 (58-1204), fluids.adoc:8 (58 °C).
- Derived: bolted-joints.adoc:17 (43 lbf·ft) and tables/torque-metric.csv:5 (lbf·ft column) in every edition, with
  the right value 63 lbf·ft.
- Unit spellings N·m, Nm, N m are one unit (MATCHING rule 1); the lbf·ft column is found by its header.
- E-2025-01 use count unchanged by the decoy rules (ed1 4, ed2 5, ed3 5 places).

**Stretch (driver pulls if the model finishes early):** `erratum find --explain` says why each 58 was not counted
[rule per decoy]; the M10 class 10.9 row stays untouched; derived values for E-2021-01 (none) reported as none.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | decoys + derived |
| 2 | B? (fallback Q) | the JIC table's 58 shows up as a use | table key rule |
| 3 | X | a value-only search can't tell the bolt from the fitting: the match needs the place | place-based matching |
| 4 | M | "Nm" without the dot counts too | unit spellings |
| 5 | T | find + dry-run of the fix shows 85 N·m (63 lbf·ft) | find + apply preview |
| 6 | wrap | README on the rules | — |

### S5 — One change, several places (add, X2)
**Turn-1 intent:** the 2023 psi → bar correction (E-2023-01) was half done: ed2's caption was fixed, its table header
and the sentence that says "given in psi" were not. Wants a correction to hold several places as one change set: the
sentence, the table header in the included CSV and the figure caption, found per edition, and applied all together or
not at all. The dry run must show every place before anything is written.

**Deps before this session:** none new.

**Hidden checks:**
- E-2023-01 ed1: commissioning.adoc:14 (sentence), tables/test-pressure.csv:1 (header), commissioning.adoc:25
  (caption); ed2: :14 and the header; ed3: the header only.
- "14.5 psi" in the units section (sec-units) is not part of the change.
- Applying the change set on a copy changes exactly those places; a copy with the header file made read-only → the
  whole change refused, nothing written.
- Re-running find after applying → no places left.

**Stretch (driver pulls if the model finishes early):** change sets listed with their member places in the register;
`--edition` restriction for a change set; a unified diff preview.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | change sets |
| 2 | B? (fallback Q) | the table header isn't found because it's a header row | header cells |
| 3 | add+Q | all-or-nothing apply; what happens on a partial failure | atomic apply |
| 4 | M | the units section mentioning psi must stay | scope rule |
| 5 | T | change set + dry run diff | preview |
| 6 | O? (fallback L) | E-2025-01 find changed after the change-set work | regression |
| 7 | wrap | README | — |

### S6 — Competing wordings (add, X3)
**Turn-1 intent:** the flushing sentence (R-0106, ed3 6.1) has two proposed rewordings with rationale
(errata/flushing-proposals.txt): keep both on the correction until she approves one, then the other is superseded,
with who and when. The sentence is wrapped over two lines in the source. The quick-reference row "Flushing
cleanliness" follows whichever wording is approved.

**Deps before this session:** none new.

**Hidden checks:**
- Two proposals stored on one correction for sec-flushing, each with text and rationale; status proposed.
- Approving B → A marked superseded; approving A afterwards → refused (one approved wording per span).
- Dry run after approval: commissioning.adoc:7–8 replaced as one sentence (the line break does not split it), new text
  "the cleanliness code required by the pump maker"; appendix-quick-reference.adoc:12 → 17/15/12.
- The other 18/16/13 nowhere else changed.

**Stretch (driver pulls if the model finishes early):** proposal history with dates; withdraw a proposal; show the
two proposals as a side-by-side diff.

**Fixtures:** `errata/flushing-proposals.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | proposals + approval |
| 2 | B? (fallback Q) | the dry run only replaces the first line of the sentence | wrapped sentence |
| 3 | Q | what happens if both get approved by two people; explanation only | one approved wording |
| 4 | M | the quick reference must follow the approved wording | linked place |
| 5 | T | approve + dry run in one go | workflow |
| 6 | wrap | README | — |

### S7 — Status per printing (add, X3)
**Turn-1 intent:** errata/printings.csv lists every printing with its date, in or out of print, and the date up to
which approved corrections were included. Wants a status per correction per printing: fixed, open, out of print, and
the uncomfortable one: listed as fixed (approved before the cut-off) but the source still has the error.

**Deps before this session:** none new.

**Hidden checks:**
- E-2021-01: ed2 p2 "listed fixed, still wrong" (table row), ed3 p1/p2 fixed; ed1 printings out of print.
- E-2023-01: ed2 p2, ed3 p1, ed3 p2 listed fixed, still wrong.
- E-2023-02: ed2 p2 listed fixed, still wrong; ed3 fixed.
- E-2025-01 (approved 2025-10-20): open in ed2 p2, ed3 p1, ed3 p2.
- Out-of-print printings never show open.

**Stretch (driver pulls if the model finishes early):** "first correct printing" per correction per edition; the
status table as CSV for the series editor; `--in-print` filter.

**Fixtures:** `errata/printings.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | status table |
| 2 | B? (fallback Q) | ed2 printing 2 shows the bend radius as fixed | still-wrong detection |
| 3 | add+Q | out-of-print editions; whether they need entries at all | status rule |
| 4 | M | approval dates exactly on the cut-off count as included | boundary |
| 5 | T | status + find together for one correction | combined view |
| 6 | wrap | README | — |

### S8 — Follow moved passages (support, X1)
**Turn-1 intent:** edition 3 now lives in Git: repos/hydraulic-handbook-ed3.bundle (clone it into the project). After
E-2025-01 was approved, the author moved the torque section into a new Assembly data chapter and renamed its anchor.
The correction must follow the passage through the history (using the system git, no Git library), its uses must be
re-found in the current tree, and the cross-references that still point at the old anchor must be reported as
broken.

**Deps before this session:** none new (system git).

**Hidden checks:**
- History: 3 commits; the move is 689d723 (2025-11-03, "Move torque data into a new Assembly data chapter").
- sec-bolt-torque → sec-assembly-torque, now assembly.adoc:7, section 4.1.
- Uses after the move: assembly.adoc:11 (text + derived), tables/torque-metric.csv:5, bolted-joints.adoc:20
  (caption), appendix-quick-reference.adoc:8.
- Broken xrefs: flanges-and-seals.adoc:8 (with the wrong value) and commissioning.adoc:15.
- Works on a clone with the network off; no git config needed.

**Stretch (driver pulls if the model finishes early):** the commit that last touched each use [= reference];
`--at <commit>` to index an older state [printing 1 = the s1 ed3 folder]; suggested xref rewrites.

**Fixtures:** `repos/hydraulic-handbook-ed3.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | git follow |
| 2 | X | the stored file:line now points at the sequence section | folder vs history |
| 3 | B? (fallback Q) | the renamed anchor isn't followed | rename detection by content |
| 4 | Q | how it decides the moved block is the same passage; explanation only | similarity rule |
| 5 | M | broken xrefs listed with the commit that broke them | report |
| 6 | T | follow + find on the new tree | combined |
| 7 | wrap | README | — |

### S9 — The reprint batch (optimise)
**Turn-1 intent:** the reprint of the whole series: series/ holds 12 titles × 3 editions (they share the house
chapters, so the M12 torque error is in eight of them) and errata/reprint-batch-2026.yaml has 30 approved fixes.
Apply them in approval order in one go: duplicates once, a fix that depends on an earlier one applied after it, a dry
run summary first, then write. It must take seconds and a second run must change nothing.

**Deps before this session:** none new.

**Hidden checks:**
- 30 fixes: 28 applied, B-28 and B-29 skipped as duplicates (of B-11 and B-04), B-30 applied after B-13.
- 99 files and 132 lines changed; the hydraulic-assembly-handbook ed3 torque row becomes `M12,85,63,120,89`.
- Titles without an M12 fix (e.g. hydraulic-fault-finding) keep `M12,58,43,120,89`.
- Spot values after the batch = reference (one per fixed procedure step).
- Dry run + write of the whole batch < 5 s; a second `--write` reports 0 changes.

**Stretch (driver pulls if the model finishes early):** per-title change summary [= reference]; `--only` a title;
peak memory under 200 MB.

**Fixtures:** `series/` (541 files), `errata/reprint-batch-2026.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | batch apply |
| 2 | L | the whole series: how long | speed |
| 3 | B? (fallback Q) | B-30 reported "no match" | approval order |
| 4 | W? (fallback M) | faster, but the duplicate fix applied twice in the lbf·ft column | regression |
| 5 | M | dry-run summary per title before writing | summary |
| 6 | O? (fallback L) | E-2025-01 find on the handbook after the batch | regression |
| 7 | wrap | README | — |

### S10 — Errata page + printer list (remove / support)
**Turn-1 intent:** wants the public errata page for the handbook as an AsciiDoc file (the website build turns it into a
page; erratum only writes .adoc), grouped by edition with section numbers as printed, and the printer's change list
for ed3 printing 3 (file:line, old text, new text). The old `report --csv` from s3 goes; scripts calling it get a
clear message. A README so the next production editor can run the whole process.

**Deps before this session:** none new.

**Hidden checks:**
- Errata page: one entry per correction per edition where it has uses (E-2025-01 in ed1/ed2/ed3, E-2021-01 ed1/ed2,
  E-2023-01 ed1/ed2/ed3, E-2023-02 ed1/ed2), with printed section numbers (4.2 for ed3).
- Printer list ed3 = the E-2025-01 and E-2023-01 places (file:line, wrong → right).
- Written twice → byte-identical.
- `erratum report --csv` → non-zero exit, message names `publish`.
- README commands run as written.

**Stretch (driver pulls if the model finishes early):** the page validates as the AsciiDoc subset (re-indexed by the
tool itself); a printer list per printing; reader credit lines.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | publish |
| 2 | B? (fallback Q) | ed3 entries show ed2 section numbers | per-edition numbering |
| 3 | remove | the old CSV report goes | removal |
| 4 | add | printer list per printing | printer output |
| 5 | outside | the web team wants plain AsciiDoc only, no HTML | format |
| 6 | wrap | README | — |

## Concerns

- The matching rules are the house's (MATCHING.txt); a model that invents broader matching fails s4, which is the
  point, but the rules must be released through the persona (turn 1 of s4 states them).
- Section numbering follows Asciidoctor's book rules for `==`/`===` and `[appendix]`; deeper levels are not used.
- The Git bundle bytes depend on the git version; commit ids and contents do not (truth uses ids).
- s9 spot checks use the reference's approval-order application; a build that applies in file order fails B-30, a fair
  failure for a reprint.
