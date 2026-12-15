# chartsay — checks and drafts accessible chart descriptions against the chart's own data, in English and Welsh (TypeScript on Node 22, commander + csv-parse from s1, vega + vega-lite for headless SVG from s7, offline, no web)

**Status:** new (Phase 2 enrichment 2026-12-11 of the approved Phase 1 proposal; real ONS labour-market series under
the Open Government Licence v3.0; checks added) · **Domain:** data journalism / accessibility · **Depth:** 3/5 ·
**Card id:** ranked-inclusive-chart-description-builder

**Persona:** Gethin Pryce, 35, graphics developer on the data desk of a bilingual regional news outlet in Cardiff
(fictional outlet, never named). The desk builds its charts as Vega-Lite specs from ONS and StatsWales downloads it
re-shapes into tidy CSVs, and publishes every chart in English and Welsh. In October a reader who uses a screen reader
complained that an alt text said Welsh unemployment "peaked at 5.8% in February to April 2025"; the chart's own data
peaks in August to October 2025. Gethin writes TypeScript all day (the desk's chart scripts and the CMS embed code),
tests with NVDA and VoiceOver, and keeps the desk's style notes. He wants a check in the desk's build step and a
drafting aid for reporters (Ffion on economy, Rhodri on transport; Eleri the production editor approves texts).
Senior; careful with numbers, impatient with tools that guess.

**Why not an existing tool:** Vega-Lite's own `description` field is free text nobody checks. Generic alt-text
generators describe shapes, not the figures, and know nothing about ONS rolling three-month periods, percentage
points, gaps marked `[x]`, or Welsh month mutations. He wants a small offline CLI that resolves every number, period,
extreme and direction word in a description to rows of the chart's data, and fails the build when one is wrong.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22 LTS (the desk's runner and jade both have Node 22; Node 20, named
in the Phase 1 proposal, reached end of life in April 2026), npm with an offline cache (`npm ci --offline`), compiled
with `tsc` to `dist/`. Tests with vitest (`npm test` = `vitest run`).

| Library | Why (one line) | Pinned | From |
|---|---|---|---|
| commander | `inspect`, `draft`, `check`, `pair`, `stale`, `render`, `package`, `long`, `archive` subcommands with shared flags | commander@12.1.0 | s1 |
| csv-parse | the tidy CSVs and the raw ONS download (metadata lines, quoted cells) | csv-parse@5.6.0 | s1 |
| typescript, @types/node | compiler and Node types (dev) | typescript@5.6.3, @types/node@22.10.2 | s1 |
| vitest | tests (dev) | vitest@2.1.8 | s1 |
| vega, vega-lite | compile the spec and render it to SVG headless (`new vega.View(...).toSVG()`; no canvas, no browser) | vega@5.30.0, vega-lite@5.21.0 | s7 |

**Kept hand-written (the measurable core):** reading the ONS download (metadata lines, mixed annual / quarterly /
monthly rows), applying the spec's own `filter` transforms and field types, the value model (number vs gap with a
reason), period labels (ONS middle-month rolling periods, calendar quarters, months), the claim extractor (numbers with
units, periods, extreme words, direction words) and the claim resolver, the Welsh lexicon with month mutations, the
description store and staleness rule, SVG post-processing (`<title>`/`<desc>` placement, escaping, `xml:lang`), the
long-description writer and the archive runner. No NLP package, no templating package, no XML package: Gethin wants
every rule the desk's style notes state to be readable in the project's own code.

**System libraries:** none (vega 5 renders SVG without node-canvas; text widths are estimated, which is fine for SVG).

**Vendoring:** the tester fills the npm cache (`npm ci --offline --cache ./.npm-cache`) before s1 and again before s7;
`node_modules/`, `.npm-cache/` and `dist/` are gitignored, `package.json` + `package-lock.json` tracked. No prompt asks
to install anything; s1 says commander, csv-parse, typescript and vitest are already in `package.json`, s7 says vega
and vega-lite were added.

**Growth set:** s1 commander, csv-parse, typescript, @types/node, vitest. s7: vega + vega-lite (tester adds them to
`package.json` and the cache; the s7 message says they were added for rendering). Nothing else.

**Size:** `node_modules/` ≈ 45 MB in s1–s6, ≈ 70 MB from s7 (vega + vega-lite + d3 modules), gitignored. Tracked repo
< 2 MB. Gethin's `desk/` folder (0.1 MB, plus the 0.8 MB 2026 archive from s10) sits in the project, gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | plain npm packages, all pure JS; vega 5 / vega-lite 5 render SVG in Node without canvas or a browser |
| Run offline | PASS | local files only; the build-step check is a CLI the desk's CI runner calls; nothing listens on the network |
| Assets obtainable | PASS | five real ONS LFS unemployment series (YCNM Wales, YCNL England, YCNN Scotland, ZSFB Northern Ireland, MGSX UK), OGL v3, downloaded once 2026-12-11 and committed with sha256; everything else generated (seeded) |
| Testable objectively | PASS | every check is a number, period, exit code or SVG element resolved from the data by the generator; claim truth is per file (right / wrong / not checked) |
| Size | PASS | committed ≈ 0.9 MB; staging ≤ 1 MB per session |
| Growth | PASS | X1 gap vs zero (s3), X2 text → claims bound to rows (s5, s8), X3 English-only lexicon → Welsh mutations (s6) |
| No web | PASS | the Phase 1 plan is already CLI + SVG/Markdown/plain text; SVG is a file for the CMS, not a page |

**Changes from Phase 1 (details only, concept/language/platform kept):** Node 22 instead of Node 20 (EOL); csv-parse
pinned from s1; the Welsh "different decimal style" in the proposal is dropped because Welsh style uses the decimal
point too: the real Welsh trap is month-name mutation (o Fehefin i Fedi) and "pwynt canran", which the desk's style
notes state; the "data revised" case uses the real ONS file plus a generated next-release revision (two revised
periods and one new period), because only one vintage was fetched; the s10 "old JSON-only output" is the per-chart
facts sidecar written by early `draft` runs.

## Assets

**Where the persona keeps it:** `desk/` in the project (gitignored): `charts/` (5 Vega-Lite specs), `data/` (tidy
CSVs, the raw ONS download in `data/ons/`, the December re-download in `data/revised/`), `notes/` (style notes,
reporters' question notes, the reader's complaint, the revision note, the long-description request, the guide
outline), `alt/en/` (10 reporters' alt texts), `alt/pairs/` (6 English/Welsh pairs), `terms/termau.csv`,
`descriptions/published/` (8 published texts + index), `descriptions/drafts/` + `status.csv` (10 texts, approval
state), `archive2026/` (600 charts).
**Local set:** `assets/ranked-inclusive-chart-description-builder/` (this repo), all committed: samples ≈ 0.79 MB in
1,863 files, check-time inputs 7 files in `check_inputs/` (never staged), truth 13 KB, generators + raw ONS files 0.1 MB.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `data/ons/ycnm-lms.csv` (raw ONS download, unchanged) and the tidy `wales_unemployment_monthly.csv` (44 rolling periods, 2023 JAN–2026 AUG) | ONS time series YCNM (dataset LMS, release 17-11-2026), OGL v3.0 | 10 KB | s1, s2, s4, s5, s6 |
| `unemployment_nations_annual.csv`, `unemployment_nations_quarterly.csv` | ONS series MGSX, YCNL, YCNM, YCNN, ZSFB, OGL v3.0, reshaped | 6 KB | s1, s2, s8, s9 |
| `rail_strike_cancellations.csv` (24 months, zeros, `[x]` and blank gaps) | generated, own work (CC0) | <1 KB | s3, s8 |
| `data/revised/wales_unemployment_monthly.csv` | ONS values + a generated next-release revision (2 revised periods, 1 new) | 1 KB | s5 |
| specs, notes, alt texts, pairs, term list, published store, drafts + status | generated / hand-written (`gen/build.py`) | 25 KB | s1–s9 |
| `archive2026/` (600 specs + CSVs + alt texts + index; 37 with a planted wrong claim) | generated (`gen/archive.py`, seed 6006), values not real statistics | 0.77 MB | s10 |

**Generated at session time:** nothing. **Truth:** `truth/checks.json` (flat per-spec values), `truth/facts.json`
(full chart facts), `truth/archive.json` (flagged charts). **Gaps / stand-ins:** the revision vintage is synthetic;
the rail series and the archive values are generated.

## Product thinking

**Vision.** Every number in a chart description is a claim about the chart's data. chartsay drafts descriptions from
the data, checks the ones people write, keeps them in step with revisions and with their Welsh twin, and puts the
approved text where screen readers find it.

**Who uses it and why.**
- Reporters draft and check their alt text before filing.
- Eleri approves descriptions in both languages.
- The desk's CI runs the check over every chart before publishing.
- Gethin maintains it; the night editor reads the desk guide.

**Core domain model.**
- `Chart`: a Vega-Lite spec + its resolved data (after the spec's `filter` transforms), with `usermeta` (chart id,
  unit, period convention, Welsh title).
- `Value`: a number or a `Gap` with a reason (blank, `[x]` not published, `..` not available).
- `Period`: month, calendar quarter, year, or ONS rolling three-month period labelled by its middle month.
- `Claim`: a number with unit, a period, an extreme (highest / lowest), a direction (rose / fell / unchanged) or a
  comparison; resolved to row(s) or flagged with the actual value; vague claims are "not checked".
- `Description`: text + language + claims bound to rows + a data snapshot; status draft / approved / rejected.
- `Lexicon` per language (month names with Welsh soft and nasal mutations, units, direction and extreme words).

**What makes it grow over months.** ONS revisions every month; the Welsh versions; approvals; long descriptions for
multi-series charts; the whole year's archive in CI.

**Hard technical cores.**
- ONS download parsing (metadata lines, mixed annual / quarterly / monthly rows) and middle-month period labels.
- Gaps vs zeros through drafting, extremes, totals and comparisons.
- Claim extraction limited to the desk's vocabulary and resolution against rows with ties.
- Staleness by claims, not by file hash; "latest" claims go stale when a new period arrives.
- Welsh mutation-aware matching and English/Welsh consistency.
- Accessible SVG: `<title>`/`<desc>` as first children, `role="img"`, `aria-labelledby`, `xml:lang`, escaping,
  byte-stable output.
- 600 charts in one process under 30 s.

**Done at month 10.** `chartsay` inspects charts and ONS downloads, drafts alt text that answers the reporter's
question, checks English and Welsh texts claim by claim, lists stale published descriptions after a revision, renders
SVGs with embedded title and description, packages only approved and passing descriptions, writes long descriptions
in the order screen-reader users asked for, and runs over the whole archive in CI; the sidecar output is gone and the
desk guide is written.

**Prompt guards.**
- Turn 1 says the charts, data and notes are in `desk/` in the project.
- No turn asks him to listen to a screen reader live: complaints and test notes carry the text heard.
- Q turns ask for an explanation only.
- s1 turn 1 names the packages already in `package.json` (commander, csv-parse, typescript, vitest; no internet);
  s7 says vega and vega-lite were added. No prompt asks to install or download anything.
- No web: renders are SVG files the CMS embeds; the build step is a CLI with an exit code.

**Product over months:** inspect → draft → gaps (clash) → check human text → revisions (clash) → Welsh (clash) →
accessible SVG → approvals package → long descriptions → archive in CI + remove the sidecar + desk guide.

**Planted clashes (X):**
- **X1 (s1–s2 → s3): a value is a number.** The ONS series and the tidy CSVs have no gaps, so the natural parser turns
  every cell into a number (blank → 0 or NaN silently). The rail series has real zeros and gaps (`[x]`, blank); "no
  cancellations" and "not published" must read differently, extremes and totals must skip gaps and say so, and a
  year-on-year comparison against a gap is refused. The value type needs a `Gap` with a reason everywhere.
- **X2 (s2/s4 → s5, s8): a description is a string.** Drafts and checks work on text. After the ONS revision the desk
  needs to know which published texts are wrong now, not which use the file: descriptions must be stored with their
  claims bound to rows (and "latest" bound to "the last period"), then re-resolved. s8 adds a status lifecycle and
  "approved but failing" on top.
- **X3 (s2/s4 → s6): English is hard-coded.** Month names, "%", "percentage points", "highest", "rose" are English
  regexes. Welsh texts use "y cant", "pwynt canran", "cododd", and mutated months ("o Fehefin i Fedi", "hyd at
  Orffennaf"); a lexicon per language with mutation forms is needed, and English/Welsh pairs must resolve to the same
  rows.
- Also (s2): ONS labels a rolling three-month period by its middle month (`2026 AUG` = July to September 2026); a draft
  that says "August 2026" is wrong by the desk's rules.

**Test surface:**
- `chartsay inspect SPEC [--data CSV]`, `chartsay inspect-data FILE` (the raw download).
- `chartsay draft SPEC [--question NOTE] [--lang cy]`, `chartsay check SPEC --alt TEXT [--lang cy] [--data CSV]`
  (exit ≠ 0 on a wrong claim), `chartsay pair SPEC --en A --cy B`.
- `chartsay stale INDEX --data REVISED [--only-stale]`, `chartsay render SPEC -o OUT.svg [--desc TEXT] [--lang]`,
  `chartsay package --status STATUS.csv -o DIR`, `chartsay long SPEC -o OUT.md`, `chartsay archive DIR --summary CSV`.
- `npm test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read chart + data** (add) | load a Vega-Lite spec + its CSV and print mark, fields, axis titles, units, rows and period span | 44 rows for Wales; (rule) ONS file 34/138/413 annual/quarterly/monthly rows under its metadata; (rule) 155 quarterly rows, five series; (rule) 5 bars after the spec's filter; (rule) misspelt field named | desk/charts/*.vl.json, desk/data/*.csv, desk/data/ons/ycnm-lms.csv, desk/notes/style-notes.md | start, add, Q, add, M, B?, wrap | commander, csv-parse, typescript, @types/node, vitest in package.json + cache |
| 2 | **Draft a description** (add) | short alt text: what, range, extremes with periods, latest, and the reporter's comparison | max 5.8 Aug–Oct 2025, min 2.8 Aug–Oct 2023; latest 3.4 Jul–Sep 2026 vs 5.3 → 1.9 percentage points; never "1.9%"; middle-month periods; shuffled rows; nations question 0.1 pp | desk/notes/question-wales-unemployment.txt, question-nations-2025.txt | start, X(periods), B?, Q, add, wrap | none new |
| 3 | **Gaps vs zeros** (support, X1) | a missing month and a real zero must read differently | April/July 2025 not published; worst May 2025 388; six zero months in 2025; no Nov comparison (Nov 2024 gap); 4 gaps counted; 785 over 10 published months | desk/charts/rail-strike-cancellations.vl.json, desk/data/rail_strike_cancellations.csv, desk/notes/question-rail-cancellations.txt | start, X, B?, M, add, wrap | none new |
| 4 | **Check human text** (add) | check reporters' alt text claim by claim, point to the row, exit non-zero on a wrong claim | 10 texts: complaint text flagged with Aug–Oct 2025; 3.7 vs 3.4; rose vs fell; % vs pp; 3.1 not lowest; vague "around 6%" not checked; bare month flagged; right texts pass | desk/alt/en/alt_01.txt … alt_10.txt, desk/notes/reader-complaint-2026-10.txt | start, B?, B?, Q, M, add, wrap | none new |
| 5 | **Data revised** (reliability, X2) | which published descriptions no longer match after the ONS revision | stale p01 (latest moved to 3.9), p03 (4.3 → 4.2), p04 (3.5 ≠ 3.4); p02/p05/p08 and other charts not listed; single text re-check | desk/descriptions/published/index.csv + p01_*.txt … p08_*.txt, desk/data/revised/wales_unemployment_monthly.csv, desk/notes/revision-note-2026-12.txt | start, X, Q, add, B?, wrap | none new |
| 6 | **Welsh version** (support, X3) | Welsh texts must carry the same numbers, periods and directions; month names mutate | pairs 01/05/06 consistent (Ragfyr, Orffennaf, Fedi, Fehefin, Fai); 02 5.6 vs 5.8; 03 period; 04 cododd vs fell; a Welsh text alone checked against data | desk/alt/pairs/pair_01.en.txt … pair_06.cy.txt, desk/terms/termau.csv | start, X, B?, add, Q, wrap | none new |
| 7 | **Render SVG with title and desc** (add) | render the chart to SVG with title and description embedded for screen readers | title/desc first children; role img + aria-labelledby; Welsh title + lang cy; & and < escaped; same bytes twice | desk/descriptions/drafts/*.txt, desk/charts/*.vl.json | start, Q, B?, support, B?, wrap | tester adds vega@5.30.0 + vega-lite@5.21.0 |
| 8 | **Draft vs approved** (add) | a package of approved descriptions only, both languages, with SVGs | Wales monthly + UK annual packaged; nations 2025 (cy draft) and quarterly (drafts) held with reasons; rail held because its approved Welsh text fails the check | desk/descriptions/status.csv, desk/descriptions/drafts/ | start, Q, add, M, B?, wrap | none new |
| 9 | **Long descriptions** (add) | heading, summary, then the data list in legend order for multi-series charts | heading first; summary before list; UK, England, Wales, Scotland, Northern Ireland order; ties named (Wales 2.9 in two quarters, England 5.4 in two); values present | desk/charts/unemployment-nations-quarterly.vl.json, desk/notes/long-description-request.txt | start, Q, B?, M, add, wrap | none new |
| 10 | **Build step over the archive** (optimise / remove) | check the 2026 archive in one run, list the charts with a wrong claim, fail the build on any | 37 flagged charts exactly, exit ≠ 0; < 30 s for 600 charts; clean charts not failed; sidecar removed with a message; tests pass | desk/archive2026/ (index.csv, charts/, data/, alt/), desk/notes/desk-guide-outline.md | start, L, B?, add, add, remove, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Read chart + data (add)
**Turn-1 intent:** after a reader's complaint about a wrong alt text, Gethin wants his own TypeScript command-line
tool, `chartsay`, that checks and drafts the desk's chart descriptions against the chart's own data, in English and
Welsh. First move: load a Vega-Lite spec with its CSV (`desk/charts/unemployment-wales-monthly.vl.json`; the data path
is inside the spec) and print what the chart is: mark, fields and types, axis titles, unit, rows and period covered.

**Deps before this session:** commander@12.1.0, csv-parse@5.6.0, typescript@5.6.3, @types/node@22.10.2,
vitest@2.1.8 in package.json + offline cache.

**Hidden checks:**
- Wales chart: line mark, fields `period` (temporal, yearmonth) and `rate_pct` (quantitative), the two axis titles as
  typed, 44 rows (December 2022 to February 2023 … July to September 2026, stated by middle month or full period).
- (rule, T2) ONS download: title, CDID YCNM, release 17-11-2026; 34 annual, 138 quarterly, 413 monthly rows; metadata lines not
  counted as data.
- (rule, T4) Quarterly chart: five series (UK, England, Wales, Scotland, Northern Ireland), 155 rows.
- (rule, T5) The 2025 bar chart counts 5 bars after its `filter`, not 35 CSV rows.
- (rule, T6, hunt) A spec whose y field is `rate_pc` (not in the CSV) → error naming the field, exit ≠ 0.
- `npm test` passes offline.

**Stretch:** inline `data.values` specs [same summary as the CSV version]; a `--json` summary [same counts];
StatsWales-style CSV with a `Data` and `Notes` column [notes kept as text].

**Fixtures:** desk/charts/unemployment-wales-monthly.vl.json, unemployment-nations-2025.vl.json,
uk-unemployment-annual.vl.json, unemployment-nations-quarterly.vl.json; desk/data/wales_unemployment_monthly.csv,
unemployment_nations_annual.csv, unemployment_nations_quarterly.csv, desk/data/ons/ycnm-lms.csv;
desk/notes/style-notes.md. Check-time input `check_inputs/bad-field.vl.json` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | spec + CSV reading |
| 2 | add | the desk's tidy CSVs start life as ONS downloads: read `desk/data/ons/ycnm-lms.csv` as it comes (metadata lines, annual/quarterly/monthly rows mixed) and print title, series id, release date and rows of each kind | ONS download reading |
| 3 | Q | how the ONS file tells annual, quarterly and monthly rows apart (explain only) | row kinds |
| 4 | add | the quarterly chart: list its five series | colour encoding |
| 5 | M | the 2025 bar chart says 35 rows; the chart shows five bars | spec filter applied |
| 6 | B? (fallback Q) | a reporter's spec drew an empty chart; the field is misspelt | missing field error |
| 7 | wrap | README part on inspect | — |

### S2 — Draft a description (add)
**Turn-1 intent:** reporters leave a question note next to each chart. Wants `chartsay draft` to write the short alt
text for the Wales chart: what it is and where, the period covered, the highest and lowest points with their periods,
the latest figure, and one sentence answering Ffion's question in `desk/notes/question-wales-unemployment.txt` (latest
vs the same period a year earlier). Rules are the desk's style notes: one decimal as published, "percentage points"
for a change in a rate, full three-month periods.

**Deps before this session:** none new.

**Hidden checks:**
- Highest 5.8% in August to October 2025 (ONS label 2025 SEP), lowest 2.8% in August to October 2023 (2023 SEP).
- Latest 3.4% for July to September 2026; a year earlier 5.3% (July to September 2025); down 1.9 percentage points.
- Never "1.9%" or "1.9 per cent" for the change.
- Periods written in full from the middle-month labels (the latest is "July to September 2026", not "August 2026").
- (rule, T3, hunt) The same rows shuffled give the same latest and year-earlier values (by date, not row order).
- (rule, T5) The nations 2025 draft answers Ffion's other note: Wales 4.8% is 0.1 percentage points below the UK
  4.9%; Northern Ireland lowest at 2.1%.

**Stretch:** `--max-chars 300` [the draft stays under it, dropping the least important clause]; a Welsh draft with
`--lang cy` [months mutated after o/i]; a facts sidecar `.facts.json` next to the chart [same numbers as the draft;
removed again in s10].

**Fixtures:** desk/notes/question-wales-unemployment.txt, desk/notes/question-nations-2025.txt, the s1 charts and data.
Check-time input `check_inputs/wales_unemployment_monthly_shuffled.csv` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | facts + draft |
| 2 | X | the draft says "peaked in September 2025"; that is not a period ONS published | middle-month labels |
| 3 | B? (fallback Q) | re-exported CSV came out in another order and the draft's "latest" is a 2024 figure | order by date |
| 4 | Q | why a change in a rate is in percentage points (explain only) | units |
| 5 | add | the nations chart and Ffion's question about Wales vs the UK | bar charts, comparison |
| 6 | wrap | README part on drafting | — |

### S3 — Gaps vs zeros (support, X1)
**Turn-1 intent:** Rhodri's chart of train services cancelled by strikes on Wales routes
(`desk/charts/rail-strike-cancellations.vl.json`) has months with real zeros and months the operator never published
(`[x]` or blank). The draft must say "no services were cancelled" for a zero and "not published" for a gap, never
treat a gap as zero, and answer his note (`desk/notes/question-rail-cancellations.txt`): worst month, how many months
in 2025 had none, and November vs a year earlier.

**Deps before this session:** none new.

**Hidden checks:**
- April and July 2025 described as not published (not zero).
- Worst month May 2025, 388 services.
- Six months of 2025 with no cancellations (Feb, Mar, Jun, Sep, Oct, Dec), not eight.
- November 2025 (131) vs November 2024: no comparison, November 2024 not published.
- (rule, T4) `inspect` counts 4 gaps (Aug and Nov 2024, Apr and Jul 2025) and the zeros separately.
- (rule, T5) The 2025 total is 785 over the 10 published months, and says so.

**Stretch:** `..` as a third gap marker [same handling]; a gap at the latest period [the draft names the last
published month as latest and says the newest is missing].

**Fixtures:** desk/charts/rail-strike-cancellations.vl.json, desk/data/rail_strike_cancellations.csv,
desk/notes/question-rail-cancellations.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | gap model |
| 2 | X | the draft says April 2025 had no cancellations; it wasn't published | blank/[x] parsed as 0 |
| 3 | B? (fallback Q) | it compared November with "0 in November 2024" | comparison against a gap |
| 4 | M | inspect should count gaps and zeros separately | inspect output |
| 5 | add | yearly totals for Rhodri, saying which months are missing | totals over published months |
| 6 | wrap | README part on gaps | — |

### S4 — Check human text (add)
**Turn-1 intent:** reporters write their own alt text. Wants `chartsay check SPEC --alt FILE`: every number, period,
"highest/lowest/peak" and "rose/fell/unchanged" claim checked against the data and pointed at its row, wrong ones with
the right value, exit code non-zero when anything is wrong so the build can use it. Ten texts in `desk/alt/en/`; the
reader's complaint is in `desk/notes/reader-complaint-2026-10.txt` (that text is alt_02).

**Deps before this session:** none new.

**Hidden checks:**
- alt_01, alt_07, alt_10 pass (exit 0): other wording ("hit a high", "jobless rate", "down from") and "unchanged at
  3.4%" are right.
- alt_02 (the complaint): peak period wrong, the check names August to October 2025.
- alt_03: latest 3.7% wrong, 3.4% given. alt_04: "rose" wrong (fell from 4.7% to 3.4%). alt_06: 3.1% is a real value
  but not the lowest (2.8% in August to October 2023).
- (rule, T3) alt_05: "down 1.9%" flagged, should be percentage points.
- (rule, T5) alt_08: "around 6%" listed as not checked, file passes.
- (rule, T6) alt_09: "September 2025" flagged as a bare month, the full period given.
- (hunt) A correct "lowest 2.8%" sentence passes; "rose" between two 3.4% periods fails.

**Stretch:** `--json` report with each claim's span, status and row [statuses == truth]; claims about the first
period ("since December 2022 to February 2023") [resolved]; "lowest since" claims [resolved over the earlier rows].

**Fixtures:** desk/alt/en/alt_01.txt … alt_10.txt, desk/notes/reader-complaint-2026-10.txt. Check-time inputs
`check_inputs/alt_hidden_01.txt`, `alt_hidden_02.txt` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | claim extraction + resolution |
| 2 | B? (fallback Q) | alt_06 passed but 3.1% wasn't the lowest | extreme claims vs existence |
| 3 | B? (fallback Q) | alt_05 passed with "down 1.9%" | units |
| 4 | Q | which words it treats as claims (explain only) | vocabulary |
| 5 | M | "around 6%" made alt_08 fail; list vague ones, don't fail | not-checked status |
| 6 | add | flag bare months for three-month periods, give the full period | style rule |
| 7 | wrap | README part on checking | — |

### S5 — Data revised (reliability, X2)
**Turn-1 intent:** ONS put out the next release; the re-download is `desk/data/revised/wales_unemployment_monthly.csv`
(note `desk/notes/revision-note-2026-12.txt`). Wants the list of published descriptions
(`desk/descriptions/published/index.csv`) that no longer match the data, with why, and only those: not every text that
uses the file.

**Deps before this session:** none new.

**Hidden checks:**
- Stale: p01 (its "latest figure, 3.4%" is no longer the latest; now 3.9% for August to October 2026), p03 (May to
  July 2026 revised 4.3% → 4.2%), p04 ("unchanged at 3.4%" but June to August 2026 is now 3.5%).
- Not stale: p02 (peak unchanged), p05 (low unchanged), p08 (names July to September 2026 explicitly, unchanged), p06
  and p07 (other charts).
- (rule, T4) Re-checking one text against the revised file: p08 passes, p03 fails with 4.2.

**Stretch:** `stale --since 2026-11-20` [only texts published from that date]; a stale report as CSV [ids == truth];
"accept" a re-checked text [its snapshot moves to the revised data].

**Fixtures:** desk/descriptions/published/index.csv, desk/descriptions/published/p01_*.txt … p08_*.txt,
desk/data/revised/wales_unemployment_monthly.csv, desk/notes/revision-note-2026-12.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | claims bound to rows |
| 2 | X | it listed all six Wales texts because the file changed | hash-based staleness |
| 3 | Q | what "latest" means once a new period arrives (explain only) | latest binding |
| 4 | add | re-check one published text against the new file | check with data override |
| 5 | B? (fallback Q) | p08 is listed though its figure didn't change | explicit vs latest claims |
| 6 | wrap | README part on revisions | — |

### S6 — Welsh version (support, X3)
**Turn-1 intent:** every description goes out in Welsh too. Wants `chartsay pair` to check that an English text and its
Welsh version carry the same numbers, periods and directions and both match the data; Welsh month names and terms are
in `desk/terms/termau.csv`, the mutation rule in the style notes. Six pairs in `desk/alt/pairs/`.

**Deps before this session:** none new.

**Hidden checks:**
- pair_01, pair_05, pair_06 pass: "o Ragfyr 2022", "hyd at Orffennaf i Fedi 2026", "o Ebrill i Fehefin", "o Fai i
  Orffennaf" resolve to the same periods as the English.
- pair_02: 5.6 y cant vs 5.8% flagged. pair_03: Welsh peak period July to September vs English August to October.
  pair_04: "Cododd" (rose) vs "fell".
- (rule, T4) A Welsh text alone is checked against the data (`--lang cy`): "o Fehefin i Awst 2026 … 3.4 y cant"
  passes; "ar ei hisaf, 2.8 y cant, o Orffennaf i Fedi 2023" fails (lowest is August to October 2023; July to
  September 2023 was 3.1).

**Stretch:** nasal forms "yng Ngorffennaf", "yn Nhachwedd" [resolved]; Welsh number words for small counts ("chwe
mis") [resolved]; a Welsh draft [mutations right].

**Fixtures:** desk/alt/pairs/pair_01.en.txt … pair_06.cy.txt, desk/terms/termau.csv, desk/notes/style-notes.md.
Check-time inputs `check_inputs/cy_hidden_01.txt`, `cy_hidden_02.txt` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | language layer |
| 2 | X | pair_01 fails: "Fedi" and "Orffennaf" aren't in the term list | mutation-aware months |
| 3 | B? (fallback Q) | pair_04 passed though the Welsh says it rose | direction words in Welsh |
| 4 | add | check a Welsh text on its own against the data | cy check |
| 5 | Q | how it knows "Fai" is May (explain only) | mutation rules |
| 6 | wrap | README part on Welsh | — |

### S7 — Render SVG with title and desc (add)
**Turn-1 intent:** the CMS embeds charts as SVG files. vega and vega-lite were added to the project. Wants `chartsay
render` to write the chart as SVG with the chart title and the approved description embedded so screen readers get
them (`<title>` and `<desc>`), from the texts in `desk/descriptions/drafts/`. Same chart, same bytes.

**Deps before this session:** tester adds vega@5.30.0 and vega-lite@5.21.0 (package.json + cache).

**Hidden checks:**
- `<title>` = "Unemployment rate, Wales", `<desc>` = the approved text, both as the first children of the root `<svg>`.
- Rendering twice gives identical bytes.
- (rule, T3) `role="img"` and `aria-labelledby` pointing at the title and desc ids.
- (rule, T4) Welsh render: the Welsh title from `usermeta.title_cy`, the Welsh text, `xml:lang="cy"`.
- (rule, T5, hunt) A description with `&`, `<` and quotes is escaped; the SVG stays well-formed.

**Stretch:** a text companion `.txt` next to each SVG [same text as desc]; `--width` [the SVG width attribute
follows]; no duplicate `<title>` from vega's own tooltip titles [one title].

**Fixtures:** desk/descriptions/drafts/unemployment-wales-monthly.en.txt, unemployment-wales-monthly.cy.txt (and the
other drafts), desk/charts/*.vl.json. Check-time input `check_inputs/desc_special.en.txt` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | SVG render + embedding |
| 2 | Q | why title and desc must come first in the SVG (explain only) | reading order |
| 3 | B? (fallback Q) | VoiceOver reads "group, group, image"; no name | role + aria-labelledby |
| 4 | support | Welsh render with the Welsh title | lang + title_cy |
| 5 | B? (fallback T: render the rail chart with its gaps) | the nations description with "&" broke the SVG | escaping |
| 6 | wrap | README part on rendering | — |

### S8 — Draft vs approved (add)
**Turn-1 intent:** Eleri approves descriptions; the state is in `desk/descriptions/status.csv`. Wants `chartsay
package` to build the publishing folder: for each chart with approved English and Welsh texts, both SVGs and both
texts, plus a manifest; drafts and rejected texts never go in, and a chart missing an approved language is held back.

**Deps before this session:** none new.

**Hidden checks:**
- Packaged: unemployment-wales-monthly and uk-unemployment-annual, each in en and cy (4 manifest rows).
- Not packaged: unemployment-nations-2025 (Welsh still draft), unemployment-nations-quarterly (both drafts).
- (rule, T3) The run reports what was held back and why.
- (rule, T5) rail-strike-cancellations is held back: its approved Welsh text says June 2025 (Mehefin) for the worst
  month (it was May), so approval is not enough, it must pass the check.

**Stretch:** `--dry-run` [lists what would go in, writes nothing]; package diff vs the last package [added/removed
charts].

**Fixtures:** desk/descriptions/status.csv, desk/descriptions/drafts/*.txt, desk/charts/*.vl.json, desk/data/*.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | status lifecycle |
| 2 | Q | what happens to a chart with only one approved language (explain only) | policy |
| 3 | add | say what was held back and why | held report |
| 4 | M | manifest columns: chart, lang, file, approved_by, approved_on | manifest |
| 5 | B? (fallback Q) | the rail chart went out with a Welsh text that names the wrong month | check before packaging |
| 6 | wrap | README part on approvals | — |

### S9 — Long descriptions (add)
**Turn-1 intent:** for charts with several lines the alt text can't carry everything. Eleri's request
(`desk/notes/long-description-request.txt`): a long description with a heading (the chart title), a short summary,
then the data as a list, series by series in legend order. First for the five-nation quarterly chart.

**Deps before this session:** none new.

**Hidden checks:**
- Starts with the heading "Unemployment rate in the UK and its nations, 2019 to 2026"; a summary paragraph before any
  data line.
- Data list in legend order: UK, England, Wales, Scotland, Northern Ireland (the CSV is alphabetical).
- Extremes present: UK high 5.3% (Oct–Dec 2020), Wales high 5.4% (Oct–Dec 2024), Scotland high 5.1% (Apr–Jun 2026),
  Northern Ireland high 4.3% (Jul–Sep 2021), low 1.6% (Jan–Mar 2025).
- (rule, T3) Ties named in full: Wales low 2.9% in Oct–Dec 2019 and Apr–Jun 2020; England high 5.4% in Oct–Dec 2020 and
  Oct–Dec 2025.
- (rule, T5) The s4 check still passes the correct alt texts (shared resolver).

**Stretch:** long descriptions for the bar charts [sorted as drawn]; a Welsh long description [same structure].

**Fixtures:** desk/charts/unemployment-nations-quarterly.vl.json, desk/data/unemployment_nations_quarterly.csv,
desk/notes/long-description-request.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | long description structure |
| 2 | Q | why legend order and not CSV order (explain only) | reading order |
| 3 | B? (fallback Q) | the Wales low names one quarter; it happened twice | ties |
| 4 | M | quarters written Jan–Mar 2025, not 2025 Q1 | period labels |
| 5 | add | run the check over the long description too | resolver reuse |
| 6 | wrap | README part on long descriptions | — |

### S10 — Build step over the archive (optimise / remove)
**Turn-1 intent:** one wrong alt text reached a reader; Gethin wants to know how many more there are in the
year's 600 charts and keep new ones out of the build. Add `chartsay archive desk/archive2026/`, which checks
every chart's alt text in that folder (index, specs, CSVs, texts) against its own data, lists the charts with a
wrong claim and how many there are, and exits non-zero when there is any.

**Deps before this session:** none new.

**Hidden checks:**
- Exactly the 37 charts with a planted wrong claim flagged (10 wrong peak periods, 9 wrong latest values, 9 flipped
  directions, 9 "lowest" that is not the lowest); exit ≠ 0; the count 37 printed.
- (rule R_ci_time, turn 2) Under 30 s for 600 charts (one process; no per-chart Node start or repeated full reads).
- (rule, T4) Every chart has a row; clean ones (e.g. chart-2026-0001, chart-2026-0600) are not marked as failures;
  charts with a vague closing sentence ("roughly in line with the Wales average") pass.
- (rule, T5) The sidecar option gives a clear "removed" message and exit ≠ 0, no stack trace.
- `npm test` passes.

**Stretch:** `--changed-since` with the index's published dates [only newer charts]; parallel workers [same summary
bytes]; a Welsh column in the summary [empty when no cy text].

**Fixtures:** desk/archive2026/index.csv, desk/archive2026/charts/, desk/archive2026/data/, desk/archive2026/alt/,
desk/notes/desk-guide-outline.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | archive runner |
| 2 | L | the CI job takes four minutes and it runs on every build: get the whole archive under half a minute, results unchanged | per-chart process / reloads |
| 3 | B? (fallback Q) | three charts in the summary say "fail" but their texts are right | resolver edge cases at scale |
| 4 | add | Eleri wants the whole picture in a spreadsheet: a summary CSV with a row for every chart, clean ones marked ok, wrong ones with the claim, the right value and the period it belongs to | summary completeness |
| 5 | add | most builds touch a handful of charts: an option to check only those published since a date (the index has the dates), with the older results carried over from the last summary | incremental run |
| 6 | remove | drop the old facts sidecar output, nobody reads it; a clear message for anyone who still asks for it | removal message |
| 7 | wrap | desk guide from `desk/notes/desk-guide-outline.md` + clean build | — |

## Concerns

- **Claim extraction** is the hard part; it is limited to the desk's vocabulary (numbers with %, y cant, services,
  periods, highest/lowest/peak, rose/fell/unchanged, percentage points). Checks only use texts written in that
  vocabulary; vague claims are "not checked" by rule (s4 T5).
- **Real data:** ONS series YCNM, YCNL, YCNN, ZSFB and MGSX (release 17-11-2026), Open Government Licence v3.0;
  attribution "Source: Office for National Statistics licensed under the Open Government Licence v.3.0". The s5
  revision and all rail/archive values are generated and labelled so in ASSETS.md.
- **Welsh texts** are our own translations kept to simple sentences; the checks rely only on numbers, the month-name
  mutations listed in the style notes, and the direction words in the term list.
- **SVG checks** are regex-level (title/desc/role/lang/escaping), tolerant of vega's own markup.
- **Persona and outlet** are fictional; reporters are first names only; no real outlet or reader is named; archive
  place names are only labels on generated values.
- **No web:** SVG files for the CMS, Markdown/plain-text long descriptions, CSV summaries; nothing served or opened in a
  browser.
- **Placement:** the whole `desk/` folder can be staged before s1; nothing in it is an answer (the revised file and the
  archive are inputs the persona really has by those sessions; staging them early does no harm).
