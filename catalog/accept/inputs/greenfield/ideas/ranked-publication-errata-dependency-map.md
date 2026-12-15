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
| 1 | **Index the editions** (add) | corrections get lost across editions because the process is a CSV log and memory; first index edition 1's anchored passages | ed1 25 / ed2 29 / ed3 28 anchors; sec-bolt-torque = 2.2 / 3.2 / 4.2; `[#id]` shorthand; appendix A; CSV includes; duplicate anchor and missing include refused | books/…/ed1–ed3, ASCIIDOC-SUBSET.txt | start, add ed2/ed3, B?, add matrix, add problems, Q, T, wrap | commander, yaml, vitest, typescript |
| 2 | **Reports to corrections** (add) | one register from the old CSV log and this year's reader reports, each on its passage | R-0101/0102/0103 → one correction (E-2025-01); R-0104 section 9.4 unresolved; R-0105 → existing E-2023-02; register in errata.yaml round-trips | errata/errata-log-2019-2024.csv, reader-reports-2025.csv, MATCHING.txt | start, B?, add merge, add unplaced, M, Q, wrap | none new |
| 3 | **Find every use** (add) | every use of the M12 torque error in all three editions, by the house rules | text line, table cell in an included CSV, figure caption, xref link text, quick-reference row: ed1 4 places, ed2 and ed3 5 | (none new) | start, B?, add stored uses, add all corrections, add CSV report, C?, wrap | none new |
| 4 | **Decoys and derived values** (reliability, **X2**) | 58 also appears as a JIC torque, a pressure, a part number, a temperature: never flag it, and show why | decoys per edition = reference (JIC table row, quick-ref JIC row, 58 bar, 58-1204, 58 °C); derived 43 lbf·ft in text and table; unit spellings | (none new) | start, B?, add derived + dry run, X, add conversion check, T, wrap | none new |
| 5 | **One change, several places** (add, **X2**) | the psi → bar correction as one change set: every place per edition | E-2023-01 ed1 3 places, ed2 2, ed3 1 (table header); applying a change set is all or nothing | (none new) | start, B?, add apply, add exclude, B?, add revert, wrap | none new |
| 6 | **Competing wordings** (add, **X3**) | two proposed wordings with their rationale kept on one correction | two proposals on one span; approve B → A superseded; sentence wrapped over two lines replaced whole; quick-ref row line 12 follows | errata/flushing-proposals.txt | start, add approve, B?, add quick reference, add third wording, Q, wrap | none new |
| 7 | **Status per printing** (add, **X3**) | which printing has which approved correction: fixed or open | status table = reference: E-2021-01 ed2 p2 "listed fixed, still wrong"; E-2023-01 still wrong in ed3; E-2025-01 open everywhere in print | errata/printings.csv | start, add still wrong, add out of print, B?, add next printing, T, wrap | none new |
| 8 | **Follow moved passages** (support, **X1**) | ed3 lives in Git and the torque section moved after approval: find where it went | move commit 689d723 (2025-11-03); sec-bolt-torque → sec-assembly-torque in assembly.adoc:7 (section 4.1); uses re-found; broken xrefs flanges-and-seals.adoc:8, commissioning.adoc:15 | repos/hydraulic-handbook-ed3.bundle | start, B?, add uses re-found, add broken references, add older commit, Q, wrap | system git |
| 9 | **The reprint batch** (optimise) | a dry run of the 30 approved fixes over the 12-title series, duplicates named | 28 applied, B-28 and B-29 duplicates, B-30 chained after B-13; 99 files / 132 lines changed; untouched titles keep 58; < 5 s; second run changes nothing | series/, errata/reprint-batch-2026.yaml | start, add write, L, B?, add per title, W?, wrap | none new |
| 10 | **Errata page + printer list** (remove / support) | the public errata page as an AsciiDoc file, by edition and printed section | page entries per edition = reference; printer list ed3 = uses; old `report --csv` explains its replacement; byte-identical re-run | (none new) | start, B?, remove, add printer list, outside, add replies, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its JSON and table output, its edge cases and its
vitest tests. Merge two neighbouring small turns rather than sending a five-minute one.

### S1 — Index the editions (add)
**Turn-1 intent:** Ingrid wants a TypeScript CLI `erratum` next to the books she keeps in Git. A maintenance fitter
reported that the M12 bolt torque in the Hydraulic Assembly Handbook is wrong, and the wrong value had been copied
into two later editions, a table, a caption and the appendix; her errata process today is a CSV log and memory. Before
a correction can be tied to a place, the tool has to know the places. First: index edition 1
(books/hydraulic-assembly-handbook/ed1): every anchored passage (sections, tables, figures) with its anchor id, kind,
printed section number and the file and line it really sits in. books/ASCIIDOC-SUBSET.txt says what the house uses of
AsciiDoc. commander, yaml, vitest and typescript are in the npm cache; no internet, nothing else.

**Deps before this session:** commander 12.1.0, yaml 2.6.1, vitest 2.1.8, typescript 5.6.3, @types/node 20.17.10 in `vendor/npm-cache` with a committed package-lock.json.

**Hidden checks:**
- Anchor counts: ed1 25; (R_editions; rule, turn 2) ed2 29, ed3 28; (R_matrix; rule, turn 4) ids only in ed2/ed3: app-quick-ref, ch-fluids, sec-fluid-viscosity,
  sec-fluid-cleanliness; ch-seals not in ed3; 24 ids in all three editions.
- Section numbers: sec-bolt-torque 2.2 (ed1); (R_editions; rule, turn 2) 3.2 (ed2), 4.2 (ed3); sec-backup-rings 5.2 / 6.2 / 5.4; the quick
  reference is appendix A (not chapter 8).
- (R_editions; rule, turn 2) ed3's `[#sec-backup-rings]` shorthand indexed like `[[id]]`.
- file:line points into the chapter file, not book.adoc (sec-bolt-torque in ed1 is bolted-joints.adoc:13).
- (R_problems; rule, turn 5) A QA edition with a duplicate anchor (sec-hose-selection twice) and an include of a missing CSV → both reported with
  file:line, the rest indexed.
- `npx vitest run` passes offline.

**Stretch (driver pulls if the model finishes early):** table of contents per edition as Markdown [= reference
section list]; `--diff ed1 ed3` of id sets [= reference]; anchor kinds counted per edition.

**Fixtures:** `books/hydraulic-assembly-handbook/ed1/`, `ed2/`, `ed3/` (book.adoc, chapter .adoc files, tables/*.csv,
images/*.svg), `books/ASCIIDOC-SUBSET.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reader + index |
| 2 | add | editions 2 and 3 the same way, each with the section numbers and appendix letter it was printed with (R_editions) | per-edition numbering, appendix, `[#id]` shorthand |
| 3 | B? (fallback Q) | ed2's bolted joints shows as 2.2, but the printed book says 3.2 | chapter inserted, numbering |
| 4 | add | which ids are in which editions, as a matrix, and the index as JSON for her scripts (R_matrix) | matrix + JSON |
| 5 | add | a list of what is wrong in the sources themselves: an anchor used twice, an include whose file is missing, each with its place, while the rest is still indexed (R_problems) | broken edition |
| 6 | Q | how anchors inside included CSV tables are handled; explanation only | includes |
| 7 | T | tests for the reader, with ed3's `[#id]` anchors among them | tests |
| 8 | wrap | README and clean build | — |

### S2 — Reports to corrections (add)
**Turn-1 intent:** Ingrid's errata live in an old CSV log and in her inbox; she wants one register,
errata/errata.yaml, started from what she has: the old log (errata/errata-log-2019-2024.csv) and this year's reader
reports (errata/reader-reports-2025.csv), listed with each entry on the passage it is about. Readers cite the edition
and the printed section number, so the index has to turn that into the anchor.

**Deps before this session:** none new.

**Hidden checks:**
- (R_merge; rule, turn 3) R-0101 (ed3 4.2) and R-0102 (ed2 3.2) both map to sec-bolt-torque; R-0103 (ed3 A, the quick reference row) is the
  same error → one correction E-2025-01 carrying R-0101, R-0102, R-0103.
- (R_unplaced; rule, turn 4) R-0104 cites ed3 section 9.4 (does not exist) → unresolved, listed with its quoted text.
- (R_merge; rule, turn 3) R-0105 (ed2 6.2, "Teflon") → the existing E-2023-02 from the old log, not a new correction.
- R-0106 (ed3 6.1) → sec-flushing (a new correction, no fix chosen yet).
- Old log imported: E-2021-01 (ed1 3.1 → sec-hose-selection), E-2023-01 (ed2 7.2 → sec-pressure-test), E-2023-02
  (ed2 6.2 → sec-backup-rings).
- (R_roundtrip; rule, turn 5) A hand comment in errata.yaml survives an `add` (yaml document round-trip).

**Stretch (driver pulls if the model finishes early):** R-0104 placed by its quoted text instead [sec-flushing, ed3];
`erratum show E-2025-01` lists the reports with dates; report channels counted.

**Fixtures:** `errata/errata-log-2019-2024.csv`, `errata/reader-reports-2025.csv`, `errata/MATCHING.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | report → anchor mapping |
| 2 | B? (fallback Q) | the ed2 report about 3.2 landed on the property-classes section | per-edition numbering |
| 3 | add | three readers wrote about the same torque: reports about one error become one correction carrying all their report ids, and a report about an error that is already in the log joins that entry instead of opening a new one; `erratum show` gives a correction with its reports, dates and channels (R_merge) | merge rule, existing entries |
| 4 | add | a report cites a section that does not exist: reports that cannot be placed are kept in their own list with the section and the quoted text, nothing guessed; next to each the passages whose text matches the quote, and `erratum place R-0104 ANCHOR` puts it where she decides (R_unplaced) | unresolved list, suggestions |
| 5 | M | she edits errata.yaml by hand too: her comments and her order survive every write of the tool, and a hand mistake (an unknown anchor, a status that does not exist, an id used twice) is refused with its line before anything is written (R_roundtrip) | yaml round-trip, validation |
| 6 | Q | how the tool decides that two reports are the same error; explanation only | merge rule |
| 7 | wrap | README | — |

### S3 — Find every use (add)
**Turn-1 intent:** the M12 torque error is one correction now (E-2025-01, three reader reports: 58 N·m should be 85
N·m), and before Ingrid writes to the authors she has to know everywhere it sits: `erratum find E-2025-01` over all
three editions, each use as edition, file:line, anchor and kind, by rules 1 to 4 of errata/MATCHING.txt.

**Deps before this session:** none new.

**Hidden checks:**
- ed1: bolted-joints.adoc:17 (text), tables/torque-metric.csv:5 (M12 row, class 8.8 N·m), bolted-joints.adoc:34
  (caption of fig-flange-sequence), flanges.adoc:8 (xref link text).
- ed2: the same four + appendix-quick-reference.adoc:8; ed3: the same with flanges-and-seals.adoc:8 for the xref.
- The CSV cell location is the CSV file and line, not the include line in the chapter.
- The commissioning chapter's plain `<<sec-bolt-torque>>` (no value) is listed as a reference, not as a use.
- (R_second; rule, turn 4) E-2021-01: ed1 hoses.adoc:8 and tables/hose-2sn.csv:4; ed2 only the table (the 2021 fix missed it); ed3 none.

**Stretch (driver pulls if the model finishes early):** counts per edition in a summary line [ed1 4, ed2 5, ed3 5];
`--edition 2` filter; output sorted by edition then file:line.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | use finder |
| 2 | B? (fallback Q) | the torque table isn't listed | CSV include cells |
| 3 | add | she works through the list over weeks: the uses found are stored on the correction with the date, and a later `find` says which places are new, which are gone and which only moved to another line (no spec) | uses kept, compared |
| 4 | add | the three corrections from the old log were never searched: `find --all` runs every correction and gives a table of corrections by edition with the number of places; the table keys an old correction needs (the 1/2-inch row of the bend radius) are stored on it (R_second) | other corrections, table keys |
| 5 | add | the series editor lives in a spreadsheet: `erratum report --csv FILE` with one row per place, correction, edition, printed section, file:line, old and new text, and the same as `--json` for Ingrid's scripts (no spec) | CSV report (goes in s10) |
| 6 | C? (fallback Q) | its claim "covers all editions" → ed2's appendix missing | appendix coverage |
| 7 | wrap | README | — |

### S4 — Decoys and derived values (reliability, X2)
**Turn-1 intent:** before the list goes to the authors Ingrid has to trust it. 58 stands all over the books in places
that have nothing to do with the M12 bolt: the -10 JIC fitting really is 58 N·m, the flushing relief is 58 bar, the
seal kit is part no. 58-1204, the fluid limit is 58 °C, and none of those may ever be flagged. She wants to see it for
herself: `erratum find E-2025-01 --explain` also lists every other 58 and the rule that keeps it out.

**Deps before this session:** none new.

**Hidden checks:**
- Not flagged (ed3): tables/jic-torque.csv:5, appendix-quick-reference.adoc:10 (JIC row), hoses.adoc:9 (58 bar),
  hoses.adoc:23 and flanges-and-seals.adoc:28 (58-1204), fluids.adoc:8 (58 °C).
- (R_derived; rule, turn 3) Derived: bolted-joints.adoc:17 (43 lbf·ft) and tables/torque-metric.csv:5 (lbf·ft column) in every edition, with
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
| 3 | add | the 43 lbf·ft next to the wrong torque is wrong too: rule 5 of MATCHING.txt, in the text and in the table's lbf·ft column, and a first `erratum apply E-2025-01` that only previews: every line as it is and as it would be, 85 N·m with 63 lbf·ft (R_derived) | derived values, fix preview |
| 4 | X | a value-only search can't tell the bolt from the fitting: the match needs the place | place-based matching |
| 5 | add | if one conversion was copied wrong, others may be: `erratum check-units` goes through every torque in text and tables of all editions and lists a pair that does not convert by the house rule and a torque in the text that has no lbf·ft in brackets at all (no spec) | conversions across the books |
| 6 | T | find and preview together, one test per kind of wrong 58 | tests |
| 7 | wrap | README on the rules | — |

### S5 — One change, several places (add, X2)
**Turn-1 intent:** the 2023 psi → bar correction (E-2023-01) was only half done: somebody fixed ed2's caption and
nobody saw the rest. Ingrid wants one correction to hold several places as a change set, so that `erratum find
E-2023-01` gives for every edition the sentence, the table header in the included CSV and the figure caption of the
pressure test, whichever still say psi.

**Deps before this session:** none new.

**Hidden checks:**
- E-2023-01 ed1: commissioning.adoc:14 (sentence), tables/test-pressure.csv:1 (header), commissioning.adoc:25
  (caption); ed2: :14 and the header; ed3: the header only.
- "14.5 psi" in the units section (sec-units) is not part of the change.
- (R_apply; rule, turn 3) Applying the change set on a copy changes exactly those places; a copy with the header file made read-only → the
  whole change refused, nothing written.
- (R_apply; rule, turn 3) Re-running find after applying → no places left.

**Stretch (driver pulls if the model finishes early):** change sets listed with their member places in the register;
`--edition` restriction for a change set; a unified diff preview.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | change sets |
| 2 | B? (fallback Q) | the table header isn't found because it's a header row | header cells |
| 3 | add | now fix it: `erratum apply E-2023-01 --write` changes all places of the set together or none of them, after a dry run that shows each place as a diff; when one file cannot be written nothing is changed and the message names it (R_apply) | atomic apply |
| 4 | add | sometimes a place must stay as it was printed: `erratum exclude PLACE --reason TEXT` takes one place out of a change set, `find` lists it apart with the reason, `apply` leaves it alone, and `include` brings it back (no spec) | exceptions with a reason |
| 5 | B? (fallback M) | the units section's 14.5 psi is listed as a place of the change | scope rule |
| 6 | add | an author objects after the fact: `erratum revert E-2023-01` takes an applied change set back in every place, and refuses as a whole when one of the lines has been edited since (no spec) | taking a change back |
| 7 | wrap | README | — |

### S6 — Competing wordings (add, X3)
**Turn-1 intent:** the flushing sentence (R-0106, ed3 6.1) has two proposed rewordings, one from a service engineer
and one from the author, and Ingrid cannot decide yet. Until she does, the correction has to keep both: read the two
proposals with their rationale from errata/flushing-proposals.txt and show them under the correction, each next to the
sentence as it is printed now.

**Deps before this session:** none new.

**Hidden checks:**
- Two proposals stored on one correction for sec-flushing, each with text and rationale; status proposed.
- (R_approve; rule, turn 2) Approving B → A marked superseded; approving A afterwards → refused (one approved wording per span).
- (R_quickref; rule, turn 4) Dry run after approval: commissioning.adoc:7–8 replaced as one sentence (the line break does not split it), new text
  "the cleanliness code required by the pump maker"; appendix-quick-reference.adoc:12 → 17/15/12.
- The other 18/16/13 nowhere else changed.

**Stretch (driver pulls if the model finishes early):** proposal history with dates; withdraw a proposal; show the
two proposals as a side-by-side diff.

**Fixtures:** `errata/flushing-proposals.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | proposals + approval |
| 2 | add | she decides: `erratum approve` takes one proposal with who and when, the other becomes superseded but stays readable, and a second approval on the same sentence is refused until the first is withdrawn with a reason (R_approve) | approval, superseding |
| 3 | B? (fallback Q) | the dry run only replaces the first line of the sentence | wrapped sentence |
| 4 | add | the approved wording goes into the fix: the preview replaces the sentence that runs over two lines as one, wrapped like the source, and the quick-reference row "Flushing cleanliness" changes with it to the code of the approved wording (R_quickref) | linked place |
| 5 | add | the next wording comes by email: `erratum propose ID --by NAME --text … --why …` from the command line, word-level differences between any two proposals, and the history of a correction (proposed, approved, withdrawn) in date order (no spec) | proposals from the command line |
| 6 | Q | what happens if both get approved by two people; explanation only | one approved wording |
| 7 | wrap | README | — |

### S7 — Status per printing (add, X3)
**Turn-1 intent:** a reader asked which printing has the torque right, and Ingrid could not say. errata/printings.csv
lists every printing with its date, whether it is in print, and the date up to which approved corrections went in.
Every correction that is approved carries its fix and its approval date (E-2025-01: 85 N·m, 2025-10-20); from that she
wants `erratum status`: per correction and printing, fixed or still open.

**Deps before this session:** none new.

**Hidden checks:**
- (R_stillwrong; rule, turn 2, for the still-wrong entries) E-2021-01: ed2 p2 "listed fixed, still wrong" (table row), ed3 p1/p2 fixed; ed1 printings out of print.
- (R_stillwrong; rule, turn 2) E-2023-01: ed2 p2, ed3 p1, ed3 p2 listed fixed, still wrong.
- (R_stillwrong; rule, turn 2) E-2023-02: ed2 p2 listed fixed, still wrong; ed3 fixed.
- E-2025-01 (approved 2025-10-20): open in ed2 p2, ed3 p1, ed3 p2.
- (R_oop; rule, turn 3) Out-of-print printings never show open.

**Stretch (driver pulls if the model finishes early):** "first correct printing" per correction per edition; the
status table as CSV for the series editor; `--in-print` filter.

**Fixtures:** `errata/printings.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | status table |
| 2 | add | the uncomfortable one: ed2 printing 2 counts as fixed for the bend radius, but its table still says 90 mm; when the approval was in time and the source still has the error, the status is "listed as fixed, still wrong", with the places (R_stillwrong) | listed is not fixed |
| 3 | add | nobody will reprint edition 1: printings out of print say so and never show open, and the table gets a line per correction with the first printing a reader can buy that is right, or none (R_oop) | out of print, first correct printing |
| 4 | B? (fallback M) | a correction approved exactly on the cut-off date shows as open | boundary |
| 5 | add | the printer asks what a third printing of ed3 would bring: `erratum next-printing 3 --through DATE` lists the approved corrections it would take in, the ones that need a source fix first, and the ones still waiting for approval (no spec) | planning a printing |
| 6 | T | status and find together for one correction, tests for the cut-off day | tests |
| 7 | wrap | README | — |

### S8 — Follow moved passages (support, X1)
**Turn-1 intent:** edition 3 now lives in Git (repos/hydraulic-handbook-ed3.bundle, to be cloned into the project),
and after E-2025-01 was approved the author moved the torque section into a new Assembly data chapter. The correction
still points at the old place. `erratum follow E-2025-01` should find through the history, with the system git and no
Git library, where the passage went: which commit moved it, and the file, line and anchor it has now.

**Deps before this session:** none new (system git).

**Hidden checks:**
- History: 3 commits; the move is 689d723 (2025-11-03, "Move torque data into a new Assembly data chapter").
- sec-bolt-torque → sec-assembly-torque, now assembly.adoc:7; (R_number; rule, turn 3) section 4.1.
- (R_refind; rule, turn 3) Uses after the move: assembly.adoc:11 (text + derived), tables/torque-metric.csv:5, bolted-joints.adoc:20
  (caption), appendix-quick-reference.adoc:8.
- (R_xrefs; rule, turn 4) Broken xrefs: flanges-and-seals.adoc:8 (with the wrong value) and commissioning.adoc:15.
- Works on a clone with the network off; no git config needed.

**Stretch (driver pulls if the model finishes early):** the commit that last touched each use [= reference];
`--at <commit>` to index an older state [printing 1 = the s1 ed3 folder]; suggested xref rewrites.

**Fixtures:** `repos/hydraulic-handbook-ed3.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | git follow |
| 2 | B? (fallback Q) | the renamed anchor isn't followed | rename detection by content |
| 3 | add | `find` on the Git edition still gives the folder's old line numbers, which now sit in the sequence section: on the current tree every use is found again in its new place with its new printed section number, and the register keeps both the place at approval and the place now (R_refind, R_number) | folder vs history |
| 4 | add | two other chapters still point at the anchor that is gone: every cross-reference without a target is listed with its place and the commit that broke it, and `--fix-refs` previews pointing them at the new anchor (R_xrefs) | broken references |
| 5 | add | what did printing 2 really contain: `erratum index` and `find` take `--at COMMIT` and read the books as they were then, without touching the working copy (no spec) | older states |
| 6 | Q | how it decides the moved block is the same passage; explanation only | similarity rule |
| 7 | wrap | README | — |

### S9 — The reprint batch (optimise)
**Turn-1 intent:** the whole series is being reprinted: series/ holds 12 titles × 3 editions that share the house
chapters, so the M12 error is in most of them, and errata/reprint-batch-2026.yaml has the 30 approved fixes. Before
anything is touched Ingrid wants a dry run of the batch: per fix, in approval order, whether it would apply and in how
many files, and which fixes are duplicates of an earlier one.

**Deps before this session:** none new.

**Hidden checks:**
- 30 fixes: 28 applied, B-28 and B-29 skipped as duplicates (of B-11 and B-04), (R_write; rule, turn 2) B-30 applied after B-13.
- (R_write; rule, turn 2) 99 files and 132 lines changed; the hydraulic-assembly-handbook ed3 torque row becomes `M12,85,63,120,89`.
- (R_write; rule, turn 2) Titles without an M12 fix (e.g. hydraulic-fault-finding) keep `M12,58,43,120,89`.
- (R_write; rule, turn 2) Spot values after the batch = reference (one per fixed procedure step).
- (R_speed; rule, turn 3) Dry run + write of the whole batch < 5 s; (R_write; rule, turn 2) a second `--write` reports 0 changes.

**Stretch (driver pulls if the model finishes early):** per-title change summary [= reference]; `--only` a title;
peak memory under 200 MB.

**Fixtures:** `series/` (541 files), `errata/reprint-batch-2026.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | batch apply |
| 2 | add | the dry run looks right, so write it: all fixes in approval order, so that one that builds on an earlier fix finds its text, and a second run finds nothing left to change (R_write) | batch write, chained fix, idempotence |
| 3 | L | the whole series on her laptop has to take seconds, dry run and write: she runs it again after every change to the batch file (R_speed) | speed |
| 4 | B? (fallback Q) | B-30 reported "no match" | approval order |
| 5 | add | each title has its own editor to sign off: a change file per title with every line before and after, grouped by fix, and `--only TITLE` to run the batch for the titles that are signed off and the rest later (no spec) | per-title sign-off |
| 6 | W? (fallback M) | faster, but the duplicate fix applied twice in the lbf·ft column | regression |
| 7 | wrap | README | — |

### S10 — Errata page + printer list (remove / support)
**Turn-1 intent:** readers who own a wrong handbook should be able to look it up: Ingrid wants a public errata page
for it, written by `erratum publish` as an AsciiDoc file that the publisher's website build picks up. Grouped by
edition, an entry for each approved correction that is in that edition, under the section number as printed there,
with what it says and what it should say.

**Deps before this session:** none new.

**Hidden checks:**
- Errata page: one entry per correction per edition where it has uses (E-2025-01 in ed1/ed2/ed3, E-2021-01 ed1/ed2,
  E-2023-01 ed1/ed2/ed3, E-2023-02 ed1/ed2), with printed section numbers (4.2 for ed3).
- (R_printer; rule, turn 4) Printer list ed3 = the E-2025-01 and E-2023-01 places (file:line, wrong → right).
- Written twice → byte-identical.
- (R_oldreport; rule, turn 3) `erratum report --csv` → non-zero exit, message names `publish`.
- README commands run as written.

**Stretch (driver pulls if the model finishes early):** the page validates as the AsciiDoc subset (re-indexed by the
tool itself); a printer list per printing; reader credit lines.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | publish |
| 2 | B? (fallback Q) | ed3 entries show ed2 section numbers | per-edition numbering |
| 3 | remove | with `publish` there the spreadsheet report nobody opens goes: `report --csv` out of the code, the tests and the help, and a script that still calls it gets a refusal that names `publish` (R_oldreport) | removal |
| 4 | add | the printer wants his list for ed3 printing 3: every place still wrong in the source with file:line, old text and new text, in page order of the book, and none that is already right (R_printer) | printer's change list |
| 5 | outside | the web team wants to link to single entries: each entry gets an anchor that stays the same when others are added, and a short list of the latest corrections on top; plain AsciiDoc, no HTML in it (R_plain) | stable anchors, format |
| 6 | add | the readers who reported something deserve an answer: `erratum reply R-0101` writes the text for that report: what was wrong, what is right, which printing has it or will have it, and whether the reader was the first (no spec) | answers to readers |
| 7 | wrap | README so the next production editor can run the whole process | — |

## Concerns

- The matching rules are the house's (MATCHING.txt); a model that invents broader matching fails s4, which is the
  point, but the rules must be released through the persona (turn 1 of s4 states them).
- Section numbering follows Asciidoctor's book rules for `==`/`===` and `[appendix]`; deeper levels are not used.
- The Git bundle bytes depend on the git version; commit ids and contents do not (truth uses ids).
- s9 spot checks use the reference's approval-order application; a build that applies in file order fails B-30, a fair
  failure for a reprint.
