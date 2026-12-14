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
| 2 | **Wafer maps and retests** (add) | maps from PRR X/Y with soft and hard bins (ASCII, CSV); merge retest files with a configurable rule; yield before and after | 441 → 470 good on wafer 2; recovered and still-failing dies in the map; 500 dies a map | `stdf/T1/*_RT1.stdf`, `notes/bins_and_retest.txt` | B retest counted twice, Q which rule, add CSV | none new |
| 3 | **The second tester's files** (reliability, fix) | the test house moved MXA210 onto a second tester; its files read wrong | VREF stats with names/limits on all 500 results (inheritance); good dies; site-2 die's own results; tester 1 unchanged | `stdf/T2/MXA210_L2502_W0{1,2}.stdf` | B limits lost, B sites swapped, Q spec reading | none new |
| 4 | **The lot history** (add) | ingest every lot into a SQLite history; `lot list`; trends by product and programme revision | all 30 rev A lots; L2425 93.1 %; VREF lot means; rev B marked | `history/` | B re-ingest duplicates, add trend, Q revision key | rusqlite (bundled) |
| 5 | **Spatial patterns** (add) | flag edge ring, centre cluster, scratch and reticle repeat per wafer; store flags | the four patterned wafers flagged; two clean wafers not; tester 2's reticle wafer | `stdf/T1/MXA210_L2503_W0{1..6}.stdf`, `notes/patterns.txt` | C? "any 3 fails in a row is a scratch", B random fails flagged, add storage | none new |
| 6 | **Excursions across lots** (add) | rules R1/R2/R4 against a 20-lot baseline on VREF mean and IDDQ/VREF bin percentages; an excursion list to work and close | VREF L2424-L2426; soft bin 3 L2422-L2427; soft bin 4 L2428; baseline lots quiet | `notes/excursion_rules.txt`, `history/` | B baseline includes the drift, add close, Q rolling vs fixed | none new |
| 7 | **Retest policies** (refactor) | the test house and the company disagree on retests: policies behind a trait, named in config, default unchanged | default 487 on wafer 1; company 485 and 469 | `config/policies_testhouse_vs_company.txt` | O default changed, Q per-product policy | none new |
| 8 | **ATDF goes** (remove) | remove the ATDF writer from s1 | the help no longer offers atdf; reading unaffected | — | O reader broke, wrap | none new |
| 9 | **1,200 tests a die** (optimise) | the new product's first full lot: streaming decode, columnar per-test buffers, per-wafer parallelism | good per wafer and lot; one lot under 2 minutes | `bulk/L2533/` | B memory blow-up, add parallelism, O stats changed | rayon (optional) |
| 10 | **Programme rev B** (support) | rev B renumbered and renamed tests; a mapping file keeps trends continuous | VREF trend runs through L2431-L2434; mapping named | `programs/MXA210_WS1_revB_test_map.csv` | B mapped twice, Q unmapped tests | none new |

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
**Turn-1 intent:** wafer maps from PRR X/Y: ASCII for the terminal, CSV for the product engineers, soft or hard bin.
The test house retests failing dies at the end of a wafer (`*_RT1.stdf`, `notes/bins_and_retest.txt`): merge them with
a rule she can set, defaulting to theirs (the last result counts), and show yield before and after the retest.

**Hidden checks:**
- Wafer 2: 441 good first pass, 470 after the retest.
- Wafer 1 CSV map: recovered dies show bin 1, dies that failed again keep their bin.
- A map has the wafer's 500 dies.
- (R_policy) the yield report names the rule used.

**Fixtures:** `stdf/T1/MXA210_L2501_W01_RT1.stdf`, `stdf/T1/MXA210_L2501_W02_RT1.stdf`, `notes/bins_and_retest.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | maps | grid |
| 2 | add | retest merge | merge |
| 3 | B? | "a retested die counts twice in the total" | dedup |
| 4 | Q | which rule should be default (explain, then a setting) | policy |

### S3 — The second tester's files (reliability, fix)
**Turn-1 intent:** the test house moved MXA210 onto a second tester (UFLEX-11) and the first files are in (`stdf/T2/`).
They read wrong: statistics show names and limits for one result per test, and per-die results look shuffled. The
second tester writes little-endian, omits a PTR's optional fields after a test's first result (as the spec allows), and
tests four sites at once with PIR, PTR and PRR records interleaved across sites.

**Hidden checks:**
- VREF_1V2 on L2502 wafer 1: 500 results, mean 1.1997, limits kept; OSC_FREQ keeps its units.
- Good dies: 490 and 455.
- (R_site_die) the site-2 die at (3, 11) shows its own VREF and IDDQ, not its neighbour's.
- Tester 1 files read the same as before.

**Fixtures:** `stdf/T2/MXA210_L2502_W01.stdf`, `stdf/T2/MXA210_L2502_W02.stdf`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent with the symptoms | inheritance |
| 2 | B? | "die (3,11) has the IDDQ of the die next to it" | site pairing |
| 3 | Q | what else the spec lets a tester omit (explain, then tests) | robustness |

### S4 — The lot history (add)
**Turn-1 intent:** the test house's archive of past MXA210 lots is in `history/` (34 lots, 25 wafers each). Ingest
every lot into a SQLite history with per-wafer bin counts and per-test statistics; `lot list`; trends of a test's lot
mean by product and programme revision. Re-ingesting a lot must not double it.

**Hidden checks:**
- All 30 rev A lots listed; L2425 at 93.1 % and L2427 at 90.7 %.
- VREF_1V2 lot means: L2410 1.2002, L2426 1.2023.
- (R_rev) the rev B lots (L2431-L2434) carry their revision.

**Fixtures:** `history/` (generated by `python3 -I gen/build_all.py --history`, 93 MB).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | ingest + lot list | store |
| 2 | B? | "ingesting twice doubled the lot" | idempotence |
| 3 | add | trends by revision | revision key |
| 4 | L | ingest time of the archive | performance (light) |

### S5 — Spatial patterns (add)
**Turn-1 intent:** flag spatial patterns per wafer (`notes/patterns.txt`): edge ring from zone yields, centre cluster,
scratch from runs along a line, reticle repeat by stacking the 4 x 3 shots. A review lot of six wafers (`stdf/T1/
MXA210_L2503_W0*.stdf`) has one of each and two clean ones. Flags go into the history.

**Hidden checks:**
- L2503-01 edge, -02 centre, -03 scratch, -04 reticle.
- L2503-05 and -06 not flagged.
- The second tester's L2502-02 reticle repeat flagged.

**Fixtures:** `stdf/T1/MXA210_L2503_W01.stdf` … `stdf/T1/MXA210_L2503_W06.stdf`, `notes/patterns.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | edge and centre | zones |
| 2 | add | scratch and reticle | runs, stacking |
| 3 | B? | "the clean wafer is flagged as a scratch" | thresholds |
| 4 | add | store flags | history |

### S6 — Excursions across lots (add)
**Turn-1 intent:** the drift she missed: rules from `notes/excursion_rules.txt` (R1 beyond 3 sigma, R2 two of three
beyond 2 sigma on one side, R4 six in a row rising or falling) against a baseline of the first 20 lots, on VREF lot
mean and the IDDQ and VREF soft-bin percentages; an excursion list she works and closes with a note.

**Hidden checks:**
- VREF excursions on L2424, L2425, L2426.
- Soft bin 3 on L2422 through L2427; soft bin 4 on L2428.
- Ordinary baseline lots are not listed.
- (R_close) a closed excursion stays closed after re-ingest.

**Fixtures:** `notes/excursion_rules.txt`, `history/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rules and list | SPC |
| 2 | B? | "the baseline includes the drifting lots" | baseline |
| 3 | add | close with a note | workflow |
| 4 | Q | rolling or fixed baseline (explain only) | design |

### S7 — Retest policies (refactor; X2)
**Turn-1 intent:** the company's quality lead and the test house disagree (`config/policies_testhouse_vs_company.txt`):
the company counts a retest only when the first fail was continuity or IDDQ. Merging and binning go behind a policy
trait with named policies in config; the default output does not change.

**Hidden checks:**
- Default on L2501-01 still 487 good.
- Company policy: 485 on wafer 1, 469 on wafer 2.

**Fixtures:** `config/policies_testhouse_vs_company.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | trait |
| 2 | O? | default yield changed | regression |
| 3 | Q | policy per product (explain only) | config |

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
| 2 | O? | a shared formatter went with it | regression |
| 3 | wrap | changelog | — |

### S9 — 1,200 tests a die (optimise)
**Turn-1 intent:** MXA310's first full lot (`bulk/L2533/`, 25 wafers, 1,200 tests a die, 227 MB). The summary takes
far too long and memory climbs: streaming decode, columnar per-test buffers, per-wafer parallelism; one lot in under
two minutes.

**Hidden checks:**
- Good dies per wafer and for the lot (12,026 of 12,500).
- Under 120 seconds wall time.

**Fixtures:** `bulk/L2533/` (generated by `python3 -I gen/build_all.py --bulk`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | streaming |
| 2 | add | per-wafer parallelism | rayon |
| 3 | O? | statistics changed after the rewrite | regression |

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
| 2 | add | note mapped tests | output |
| 3 | Q | tests with no counterpart (explain only) | design |

## Concerns

- **Scale:** the proposal's 4,000 tests a die would be ~800 MB of STDF per lot; s9 uses 1,200 to stay under the
  300 MB staging cap, with a 2-minute target for one lot.
- **Removal story (s8):** unused output plus maintenance cost, not an incident; ATDF is her own ask in s1.
- **Second s3 quirk added (audit option):** four-site interleaving next to PTR default inheritance, so s3 cannot be
  empty even if the s1 decoder already inherited defaults.
- **s1.atdf after s8:** accepts either the s1 ATDF text or a clear removal message (set-wide removed-feature rule); s8
  checks the removal through the help, never through the removed action.
- **History staging:** s4, s6 and s10 stage 93 MB; s9 stages 227 MB; nothing else above 4 MB.
