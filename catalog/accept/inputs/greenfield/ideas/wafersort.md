# wafersort — STDF wafer-sort yield history, patterns and excursions (Rust stable, rusqlite bundled from s4, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#18`, audit v3 verdict PASS) ·
**Domain:** semiconductor test data · **Depth:** 4/5 · **Card id:** `wafersort`

**Persona:** Mei-Ling Tsai, 38, test data engineer at a small fabless mixed-signal company (fictional, unnamed) whose
sensor front end MXA210 is probed at an outsourced test house in Penang. She was a product engineer for eight years
and writes Rust for the company's tooling. Every week she gets a drop of STDF files; the free viewers open one file at
a time. At the last quarterly review the foundry's engineer showed her that edge yield had slid for six lots in a row
and nobody on her side had noticed. She wants her own tool: read every file the test house sends, keep a lot history,
and tell her about patterns and drifts before the next lot ships. Direct, quantitative, dislikes tools that hide the
raw numbers.

**Why not an existing tool:** STDF viewers (STDF-Viewer, GPL) and parsers (pystdf, Semi-ATE STDF) read files and draw
maps, but none keeps her lot history, flags spatial patterns per wafer, or runs excursion rules across lots with a
list she can work and close.

## Stack

**Language / toolchain:** Rust stable (`cargo build --offline`, `cargo test --offline`), crates vendored
(`cargo vendor`, `.cargo/config.toml` source replacement). One binary `wafersort`; a library crate with modules for
records, decode, maps, retest, history, patterns, excursions.

| Crate (pinned) | Why (one line) | From |
|---|---|---|
| `clap 4.5` (derive) | subcommands | s1 |
| `rusqlite 0.32` (feature `bundled`) | the lot history (bundled SQLite compiles with the C compiler on jade) | s4 |
| `rayon 1.10` | per-wafer parallel decode, if she chooses | s9 |

**Kept hand-written (the measurable core):** the STDF V4 decoder (byte order from FAR, Cn/U1/U2/U4/R4 fields,
optional trailing fields, PTR default inheritance per test number, multi-site PIR/PRR pairing), the ATDF writer
(until s8), maps, retest merging and policies, zone and run statistics for patterns, reticle stacking, excursion rules,
revision mapping.

**System libraries:** none (rusqlite bundles SQLite and builds it with the system C compiler). **Size:** vendor
≈ 60 MB, target ≈ 400 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Rust + vendored crates; gcc on jade for bundled SQLite |
| Run offline | PASS | binary files in, text/CSV out |
| Assets obtainable | PASS | STDF written by `gen/build_all.py` from the public V4 spec; self-checked by a decoder |
| Testable objectively | PASS | the generator knows every die's bin and results, the injected patterns and the excursion flags |
| Size | PASS | 3.5 MB committed; 93 MB history and 227 MB bulk lot generated from the manifest |
| Growth | PASS | reader → maps/retest → second tester → history → patterns → excursions → policies → ATDF removed → scale → revisions |

## Assets

**Where the persona keeps it:** the test house's weekly drop unpacked into `stdf/T1/` and `stdf/T2/` (one folder per
tester), the programme documents in `programs/`, her notes in `notes/` and `config/`, the archive of past lots in
`history/`, and the new product's first big lot in `bulk/`.
**Local set:** `assets/wafersort/`: 3.5 MB committed, 320 MB uncommitted (`--history`, `--bulk`), two check-only
files, truth 10 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| STDF V4 files, tester 1 (big-endian, full PTRs) incl. retest files | generated from the public STDF V4 spec (CC0) | 2.9 MB | s1-s10 |
| STDF V4 files, tester 2 (little-endian, 4-site interleaved, short PTRs) | generated (CC0) | 300 KB | s3, s5, s8 |
| Pattern review lot (6 wafers) | generated (CC0) | 2 MB | s5 |
| Programme test list and rev B mapping; notes | generated in her voice (CC0) | 3 KB | s1, s2, s5-s7, s10 |
| Lot history 34 x 25 wafers (drift, edge ring, bin spike, rev B) | generated (CC0), not committed | 93 MB | s4, s6, s10 |
| One 25-wafer lot with 1,200 tests a die | generated (CC0), not committed | 227 MB | s9 |
| `check_inputs/` truncated file, non-STDF file | generated, never staged | 41 KB | hunt |
| `truth/wafersort.json` | generator | 10 KB | all checks |

## Product thinking

**Vision.** Drop the week's STDF into a folder: wafersort reads every tester's flavour, merges retests under the rule
she chooses, keeps every lot in a history, flags spatial patterns on each wafer and drifts across lots, and gives her an
excursion list to work and close.

**Who uses it and why.** Mei-Ling daily; the product engineers read the excursion list and maps; the test house's
engineers get her questions with numbers attached.

**Core domain model.**
- `Record` (typed STDF records), `Lot` (MIR: lot, part, job, revision, tester), `Wafer` (WIR/WRR), `Die` (X, Y, site,
  soft/hard bin, results), `TestDef` (number, name, units, limits; inherited per test number).
- `RetestPolicy` (named: testhouse, company), `PatternFlag` (wafer, kind, score), `Excursion` (lot, metric, rule,
  status, note), `RevisionMap`.

**Hard technical cores.** A correct STDF V4 decoder for both byte orders with optional trailing fields and per-test
default inheritance; multi-site interleaving; merge rules; spatial statistics that tell an edge ring, a centre cluster,
a scratch and a reticle repeat from random fails; Western Electric and Nelson run rules against a baseline; streaming decode of
~15 M PTRs a lot.

**Done at month 10.** `wafersort` reads both testers' files, merges retests under named policies, keeps a history of
every lot by product and revision, flags patterns and excursions, decodes a 1,200-test lot in under two minutes, and
keeps trends continuous across programme revisions. ATDF output is gone.

**Prompt guards.** Turn 1 of every session says the files are in the project folder and crates are vendored (no
network). Prompts quote what she sees (a bin count from the test house's summary, a viewer screenshot described in
words), never truth.

**Planted clashes (X):**
- **X1 (s1 → s8): ATDF output.** In s1 she wants any file dumped as ATDF so the test house's engineers can read it; in
  s8 it goes: nobody opened it once the excursion list existed, and keeping it in step with the record code doubled the
  work each time the decoder grew.
- **X2 (s2 → s7): one retest rule.** s2 ships the test house's "last result counts"; s7 needs a second, stricter rule
  next to it without changing the default.

**Test surface (GUESSES until built):** `wafersort summary FILE...|DIR`, `stats FILE`, `die FILE --x X --y Y`,
`atdf FILE`, `map --wafer W --format csv FILE...`, `retest --wafer W [--policy P] FILE...`, `--db DB history ingest DIR`,
`lot list`, `trend TEST [--map FILE]`, `patterns FILE...`, `excursions list|close`; `cargo test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Reading the test house's STDF** (add) | a tool for every STDF drop; first, a V4 reader (byte order from FAR) with a per-wafer and per-lot summary and test statistics; header and ATDF text follow in later turns | good dies per wafer and lot; wafer 2's 51 IDDQ fails; programme/tester named; VREF stats; ATDF has FAR/MIR/PRR | `stdf/T1/MXA210_L2501_W0{1,2,3}.stdf`, `programs/MXA210_WS1_revA_tests.csv` | B endian, add stats, add ATDF, wrap | clap |
| 2 | **Wafer maps and retests** (add) | wafer maps from PRR X/Y: text in the terminal, CSV for the product engineers, soft or hard bin | 441 → 470 good on wafer 2; recovered and still-failing dies in the map; 500 dies a map | `stdf/T1/*_RT1.stdf`, `notes/bins_and_retest.txt` | add retest merge, B retest counted twice, add recovery report with the rule as a setting, add stacked lot map, Q which rule | none new |
| 3 | **The second tester's files** (reliability, fix) | the test house moved MXA210 onto a second tester; its statistics read wrong | VREF stats with names/limits on all 500 results (inheritance); good dies; site-2 die's own results; tester 1 unchanged | `stdf/T2/MXA210_L2502_W0{1,2}.stdf` | add one die's results, B sites swapped, add per-site comparison, add tester-to-tester comparison, Q spec reading | none new |
| 4 | **The lot history** (add) | ingest the archive of past lots into a SQLite history and list them with their yield | all 30 rev A lots; L2425 93.1 %; VREF lot means; rev B marked | `history/` | B re-ingest duplicates, add trend by revision, add fail pareto per lot, L only new files, Q revision key | rusqlite (bundled) |
| 5 | **Spatial patterns** (add) | flag edge ring and centre cluster per wafer of the review lot, nothing on a clean wafer | the four patterned wafers flagged; two clean wafers not; tester 2's reticle wafer | `stdf/T1/MXA210_L2503_W0{1..6}.stdf`, `notes/patterns.txt` | add scratch and reticle, B random fails flagged, add storage, add the evidence on the map, T drawn wafers | none new |
| 6 | **Excursions across lots** (add) | run her drift rules over the history and list the lots that break one | VREF L2424-L2426; soft bin 3 L2422-L2427; soft bin 4 L2428; baseline lots quiet | `notes/excursion_rules.txt`, `history/` | B baseline includes the drift, add close with a note, add one-page report for the test house, add watch list per product, Q rolling vs fixed | none new |
| 7 | **Retest policies** (refactor) | the retest rule moves behind named policies in config; the default yields do not change | default 487 on wafer 1; company 485 and 469 | `config/policies_testhouse_vs_company.txt` | add the company policy, O default changed, add both policies side by side, add policy per product, T golden yields | none new |
| 8 | **ATDF goes** (remove) | remove the ATDF writer from s1 | the help no longer offers atdf; reading unaffected | — | add a lot report the test house does open, refactor record table, add check against the file's own totals, O reader broke, wrap | none new |
| 9 | **1,200 tests a die** (optimise) | the new product's first full lot: the summary in under two minutes without holding the files in memory | good per wafer and lot; one lot under 2 minutes | `bulk/L2533/` | add worst tests of the lot, L all cores with progress, add only new wafers, O stats changed | rayon (optional) |
| 10 | **Programme rev B** (support) | rev B renumbered and renamed tests; a mapping file keeps trends continuous | VREF trend runs through L2431-L2434; mapping named | `programs/MXA210_WS1_revB_test_map.csv` | B mapped twice, add note on mapped tests, add before/after check per mapped test, Q unmapped tests | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a record family, a merge rule, a pattern detector, with tests).

### S1 — Reading the test house's STDF (add; X1 planted)
**Turn-1 intent:** Mei-Ling wants her own Rust tool `wafersort` that reads every STDF file the test house sends, keeps a lot
history and warns her about patterns and drifts before the next lot ships. First move: decode the three wafers of lot
L2501 in `stdf/T1/` (byte order taken from the FAR) into a per-wafer and per-lot summary of tested dies, good dies,
yield and soft/hard bins, with per-test statistics against `programs/MXA210_WS1_revA_tests.csv`.
**Hidden checks:**
- Wafer 1: 483 good; wafer 2: 441 good; lot 1,412 of 1,500.
- Wafer 2: soft bin 3 (IDDQ) 51, hard bin 4 51.
- (rule, turn 3) MXA210_WS1, J750-02 and L2501 in the summary.
- VREF_1V2 on wafer 1: 496 results, mean 1.2001, limits 1.188 / 1.212.
- (rule, turn 4) ATDF text has FAR, MIR (with the lot) and PRR lines.
- (hunt) a truncated file and a renamed zip do not panic.

**Fixtures:** `stdf/T1/MXA210_L2501_W01.stdf`, `stdf/T1/MXA210_L2501_W02.stdf`, `stdf/T1/MXA210_L2501_W03.stdf`,
`programs/MXA210_WS1_revA_tests.csv`; check-only `check_inputs/truncated.stdf`, `check_inputs/not_stdf.bin`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent (decoder, summary) | records, endian |
| 2 | B? (fallback add) | "every value is 10^-38" (little-endian assumed) | byte order |
| 3 | add | she forwards a summary to the product engineer, who asks which lot, programme and tester it came from: name them from the MIR | header |
| 4 | add | the test house's engineers do not run her tools: any file as ATDF text they can read | writer |
| 5 | wrap | README | — |

### S2 — Wafer maps and retests (add; X2 planted)
**Turn-1 intent:** a bin count does not show where on the wafer the dies fail, and the product engineers keep asking.
Mei-Ling wants a wafer map drawn from each die's X/Y: as text in the terminal for her and as CSV for them, by soft or
hard bin.

**Hidden checks:**
- (rule, turn 2) Wafer 2: 441 good first pass, 470 after the retest.
- (rule, turn 2) Wafer 1 CSV map: recovered dies show bin 1, dies that failed again keep their bin.
- A map has the wafer's 500 dies.
- (R_policy; rule, turn 4) the yield report names the rule used.

**Fixtures:** `stdf/T1/MXA210_L2501_W01_RT1.stdf`, `stdf/T1/MXA210_L2501_W02_RT1.stdf`, `notes/bins_and_retest.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | maps | grid |
| 2 | add | the test house retests failing dies at the end of a wafer (`*_RT1.stdf`, `notes/bins_and_retest.txt`): merge those files in, the last result counting as they do it, with the yield before and after and the map showing the merged bins | merge |
| 3 | B? | "a retested die counts twice in the total" | dedup |
| 4 | add | is the retest worth paying for? a recovery report per wafer and lot: for each first-fail bin how many dies were retested and how many passed; the merge rule becomes a setting and every yield names the rule it used | recovery, policy |
| 5 | add | one map for the whole lot: stack its wafers and show per die position how many failed, as text and CSV, so a spot that fails on every wafer stands out | stacked map |
| 6 | Q | which rule should be default (explain only) | policy |
| 7 | wrap | README: maps and retests | — |

### S3 — The second tester's files (reliability, fix)
**Turn-1 intent:** the test house moved MXA210 onto a second tester (UFLEX-11) and the first files are in
(`stdf/T2/`). They read wrong: the statistics show a test's name, units and limits for a single result and lose the
other 499. The second tester writes little-endian and omits a PTR's optional fields after a test's first result, as
the spec allows. Mei-Ling wants the same summary and statistics from these files as from the first tester's.

**Hidden checks:**
- VREF_1V2 on L2502 wafer 1: 500 results, mean 1.1997, limits kept; OSC_FREQ keeps its units.
- Good dies: 490 and 455.
- (R_site_die; rule, turn 2) the site-2 die at (3, 11) shows its own VREF and IDDQ, not its neighbour's.
- Tester 1 files read the same as before.

**Fixtures:** `stdf/T2/MXA210_L2502_W01.stdf`, `stdf/T2/MXA210_L2502_W02.stdf`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent with the symptoms | inheritance |
| 2 | add | a product engineer asks about single dies: show everything measured on the die at a given X/Y (each test with value, units, limits and pass or fail, its site and bins); this tester tests four dies at once, with their records mixed | one die, site pairing |
| 3 | B? | "die (3,11) has the IDDQ of the die next to it" | site pairing |
| 4 | add | four sites mean four probe cards' worth of trouble: yield and the mean and spread of every test per site, and a mark on a site that is off from the other three | per-site statistics |
| 5 | add | she has to sign off the new tester: compare a lot from each tester test by test (mean shift against the limits, spread, yield) and list the tests that moved most | tester comparison |
| 6 | Q | what else the spec lets a tester omit (explain, then tests) | robustness |

### S4 — The lot history (add)
**Turn-1 intent:** Mei-Ling only ever sees the lot that arrived last. The test house's archive of past MXA210 lots is
in `history/` (34 lots, 25 wafers each): ingest it into a SQLite history that keeps each wafer's bin counts and test
statistics, and list the lots with their yield.

**Hidden checks:**
- All 30 rev A lots listed; L2425 at 93.1 % and L2427 at 90.7 %.
- (R_trend; rule, turn 3) VREF_1V2 lot means: L2410 1.2002, L2426 1.2023.
- (R_rev; rule, turn 3) the rev B lots (L2431-L2434) carry their revision.

**Fixtures:** `history/` (generated by `python3 -I gen/build_all.py --history`, 93 MB).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | ingest + lot list | store |
| 2 | B? | "ingesting twice doubled the lot" | idempotence |
| 3 | add | trends: one test's lot mean over time for a product, split by programme revision, as a table and a text chart; the lot list shows each lot's revision too | trend, revision key |
| 4 | add | when a lot's yield is down she needs the why: a fail breakdown per lot, its soft bins from the largest, each against the average of the product's earlier lots, and which wafers carry the loss | fail breakdown |
| 5 | L | a weekly drop adds one lot to 34: ingest reads only files it has not seen, says what it skipped and how long it took, and the first load of the archive uses all cores | ingest speed |
| 6 | wrap | README: the history | — |

### S5 — Spatial patterns (add)
**Turn-1 intent:** Mei-Ling finds edge rings by staring at maps and wants the tool to say it. First the two zone
patterns, edge ring and centre cluster, as her `notes/patterns.txt` describes them: check each wafer of the review lot
(`stdf/T1/MXA210_L2503_W0*.stdf`) and name the pattern it has, with no flag on a wafer whose fails are just scattered.

**Hidden checks:**
- (R_scratch_reticle; rule, turn 2) L2503-01 edge, -02 centre, -03 scratch, -04 reticle.
- L2503-05 and -06 not flagged.
- (R_scratch_reticle; rule, turn 2) The second tester's L2502-02 reticle repeat flagged.

**Fixtures:** `stdf/T1/MXA210_L2503_W01.stdf` … `stdf/T1/MXA210_L2503_W06.stdf`, `notes/patterns.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | edge and centre | zones |
| 2 | add | the other two in her note: a scratch (fails along a line) and a reticle repeat (the same spot in every 4 x 3 shot), on files from both testers | runs, stacking |
| 3 | B? | "the clean wafer is flagged as a scratch" | thresholds |
| 4 | add | flags belong in the history: store them with the wafer, run the check over the whole archive once, and let the lot list show how many wafers of each lot had which pattern | history |
| 5 | add | the test house will want to see why: the map of a flagged wafer marks the dies behind the flag, with the score, the threshold and the suspected cause from her note | evidence |
| 6 | T | tests with small drawn wafers, one per pattern and some with scattered fails | tests |

### S6 — Excursions across lots (add)
**Turn-1 intent:** edge yield slid for six lots in a row and Mei-Ling did not notice, because every single lot looked
fine. Her rules are in `notes/excursion_rules.txt` (R1, R2 and R4, against a baseline of the first 20 lots); run them
over the history on VREF_1V2's lot mean and the IDDQ and VREF soft-bin percentages, and list each lot that breaks one
with the rule and the value.

**Hidden checks:**
- VREF excursions on L2424, L2425, L2426.
- Soft bin 3 on L2422 through L2427; soft bin 4 on L2428.
- Ordinary baseline lots are not listed.
- (R_close; rule, turn 3) a closed excursion stays closed after re-ingest.

**Fixtures:** `notes/excursion_rules.txt`, `history/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rules and list | SPC |
| 2 | B? | "the baseline includes the drifting lots" | baseline |
| 3 | add | she works the list every Monday: open, looked at, closed with a note and a date; what she closed stays closed when lots are ingested again, and the list shows open ones first | workflow |
| 4 | add | the test house only reacts to evidence: a one-page report per excursion with the lot's value against the baseline, the ten lots before it, the rule in words and the wafer patterns seen in that lot | report |
| 5 | add | MXA310 will need other limits watched: which tests and bins are watched, with which rules, comes from a settings file per product, and a dry run shows what a change would have flagged over the past lots | watch list |
| 6 | Q | rolling or fixed baseline (explain only) | design |

### S7 — Retest policies (refactor; X2)
**Turn-1 intent:** the company's quality lead and the test house disagree about which retests count, and the rule sits
in the middle of the merge code. First the rework: merging and binning go behind a policy trait with named policies in
config, the test house's as the default, and no yield after retest changes.

**Hidden checks:**
- Default on L2501-01 still 487 good.
- (R_company; rule, turn 2) Company policy: 485 on wafer 1, 469 on wafer 2.

**Fixtures:** `config/policies_testhouse_vs_company.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | trait |
| 2 | add | the company's own policy from `config/policies_testhouse_vs_company.txt`: a retest counts only when the first fail was continuity or IDDQ | second policy |
| 3 | O? | default yield changed | regression |
| 4 | add | for the meeting with the test house: both policies side by side per wafer and lot, the yield gap, and the dies they judge differently by first-fail bin, as CSV | policy comparison |
| 5 | add | the quality lead wants the stricter rule for one product only: choose the policy per product in config, refuse a config that names an unknown policy or bin, and have every yield report say which policy it used and why | policy per product |
| 6 | T | tests that pin both testers' yields under each policy | tests |

### S8 — ATDF goes (remove; X1)
**Turn-1 intent:** remove the ATDF writer from the first session. Nobody at the test house opened an ATDF file once
the excursion list existed, and each record type she added to the decoder needed the writer changed too.

**Hidden checks:**
- The help no longer offers the ATDF writer; a script still calling it gets a clear removal message.
- Summaries of both testers' files unchanged.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | add | the test house still needs to be told about its lots: one command that writes a lot report they can open, as CSV files (yield and bins per wafer, the maps, the open excursions); a script still calling the old command is pointed to it | lot report |
| 3 | refactor | with the writer gone, adding a record type should mean one place to change: describe the record layouts in one table the decoder reads, with every summary as before | record table |
| 4 | add | the files carry the tester's own totals (PCR, HBR and SBR records) that nobody has compared yet: check them against the dies counted and name every wafer and bin where they differ | cross-check |
| 5 | O? | a shared formatter went with it | regression |
| 6 | wrap | changelog | — |

### S9 — 1,200 tests a die (optimise)
**Turn-1 intent:** MXA310's first full lot is in (`bulk/L2533/`, 25 wafers, 1,200 tests a die, 227 MB), and the
summary takes far too long while memory keeps climbing. Mei-Ling wants that lot summarised in under two minutes
without holding the files in memory.

**Hidden checks:**
- Good dies per wafer and for the lot (12,026 of 12,500).
- Under 120 seconds wall time.

**Fixtures:** `bulk/L2533/` (generated by `python3 -I gen/build_all.py --bulk`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | streaming |
| 2 | add | 1,200 tests are too many to read: rank the tests of the lot by how close they run to their limits (Cpk) and by fails, show the worst 20, and write all of them as CSV | test ranking |
| 3 | L | wafers are independent: decode them on all cores, with a setting for how many, progress per wafer, and the same output whatever the number | per-wafer parallelism |
| 4 | add | the next lot will arrive wafer by wafer over two days: keep what was decoded, read only the new files on the next run, and show how the lot stands so far with the wafers still missing | incremental lot |
| 5 | O? | statistics changed after the rewrite | regression |
| 6 | wrap | README: big lots, with the measured time and memory | — |

### S10 — Programme rev B (support)
**Turn-1 intent:** the programme's rev B renumbered and renamed tests (`programs/MXA210_WS1_revB_test_map.csv`:
VREF_1V2 1002 → VREF_BG 2002, ...); a mapping file per revision keeps trends continuous across revisions.

**Hidden checks:**
- The VREF_1V2 trend includes L2431, L2432 and L2434 with their means, and still L2426.
- (R_map_note) the trend names VREF_BG / 2002 as mapped.

**Fixtures:** `programs/MXA210_WS1_revB_test_map.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | mapping |
| 2 | add | a trend that crosses the revision says which tests were mapped and where the change falls; a test with no counterpart is listed, not dropped | output |
| 3 | add | renumbering can hide a real shift: for every mapped test compare the last rev A lots with the first rev B lots (mean, spread, limits) and mark those that moved or had their limits changed | revision comparison |
| 4 | Q | tests with no counterpart (explain only) | design |

## Concerns

- **Scale:** the proposal's 4,000 tests a die would be ~800 MB of STDF per lot; s9 uses 1,200 to stay under the
  300 MB staging cap, with a 2-minute target for one lot.
- **Removal story (s8):** unused output plus maintenance cost, not an incident; ATDF is her own ask in s1.
- **Second s3 quirk added (audit option):** four-site interleaving next to PTR default inheritance, so s3 cannot be
  empty even if the s1 decoder already inherited defaults.
- **s1.atdf after s8:** accepts either the s1 ATDF text or a clear removal message (set-wide removed-feature rule); s8
  checks the removal through the help, never through the removed action.
- **History staging:** s4, s6 and s10 stage 93 MB; s9 stages 227 MB; nothing else above 4 MB.
