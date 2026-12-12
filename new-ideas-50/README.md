# 50 new green-field project ideas (proposal, for discussion)

Status: proposal only, **version 2** (rebalanced). Nothing here has been turned into catalog cards, and no repo or pipeline was touched. Version 1 is kept as `NEW50_PROPOSAL.v1.md`; section 5 lists the changes.
Date: 2026-12-12.

## 1. Inventory of what exists, and the gaps

Sources read: our fork (accept + pending, 236 cards), the teammate's catalog (256 cards, of which 70 are the new ones in `new70.txt`). Union by id: 306 distinct ideas.

**Languages (union, 306):** Python 91, C++ 59, Rust 56, Go 33, C 25, C# 21, TypeScript 21. **Java 0, Kotlin 0**, and no other language at all (no Zig, Elixir, OCaml, Haskell, F#, Swift). The 70 new ones are only Rust 17, Python 17, C++ 14, C 11, Go 11.

**Milestone shape:** our cards tag milestones add 1733, support 321, reliability 152, optimise 106, remove 26, refactor 22. The 70 new cards are 700/700 `add`. Remove and refactor are almost absent everywhere.

**Domains, rough counts by reading titles and personas (union):**
- Creative tools and media editing (DAW, NLE, animation, typeface, sculpting, notation, DTP, compositing, subtitles, ebook): ~30.
- Museums, archives, libraries, publishing, accessibility audits (the "ranked-" set): ~35.
- Engineering simulation and CAD (circuits, FEM, linkages, PCB, BIM, lens, physics, fluids): ~30.
- Classic systems/devtools rebuilds (VCS, shell, KV store, compiler, regex, SAT, parser generator, build system, FS-in-a-file): ~35. Many of these exist as well-known open source.
- GIS/survey/environment field data: ~15. Puzzles and games: ~25. Education/teaching tools: ~15.
- Finance/accounting: ~10, all small-business or personal (bookkeeper recon, invoicer, vestlog, nebenkosten, plain-text ledger, one treasury settlement card, one grant-cost card). **Nothing on trading, funds, treasury netting, tax returns or market data.**
- Insurance: 1 (a broker document migration). Telecom: 0 real (only "radio modem lab"). Networking clients/servers: ~3 (zonecheck, a protocol simulator, a message queue). Healthcare data: ~3 (glucoscope, simulation-centre playback, ward rostering). Legal/compliance: ~3 (redline, logic-rule engine, access-policy engine). Agriculture: 1 (vinemet). Energy: ~6, mostly building energy. Logistics: ~12, mostly warehouses.

**Personas:** heavily skewed to instructors/teachers, museum and archive staff, designers/artists, hobbyists and "player" personas. The 70 new personas are generic ("Player who…", "Data analyst who…"). Few people inside regulated operations (trading ops, insurance, utilities, telecom NOC, hospital integration, environmental compliance).

**Data:** nearly all synthetic. Real formats used: GTFS, CAN, DNS zones, iCal, mbox, FAT, ABC notation, EDL, a few others. Missing: binary industry formats (STDF, SOR, tachograph, COMTRADE, SAS XPORT, EBCDIC), regulatory data sets, and real public data (SEC, EPA, NOAA, USGS, FAA, FCC, UK council spend).

**Gaps this proposal targets:** finance/trading/treasury, insurance, telecom and networking (non-HTTP), energy/utility compliance, healthcare integration data, legal/public sector, media/broadcast operations, agriculture, lab QC; Java, Kotlin and other languages; binary and industry file formats; real public data; arcs with remove/fix/refactor/optimise/support; and (v2) more products a persona lives with: planners with what-if and saved state, daemons with their own languages, training simulators, offline editors with merge.

Rule check (user reinforcement): **no web at all.** No browser front ends, no HTTP/REST services as the product, no HTTP dashboards, no scrapers or crawlers. Every idea below is a CLI, TUI, library, batch pipeline or a daemon speaking a non-HTTP protocol (Modbus TCP, ASTM over TCP/serial, chrony/PTP logs, a framed TCP relay, a Unix-socket control protocol) or watching folders. Where real public data is used, it is a one-off bulk file download used as fixtures, not something the product fetches or scrapes. I dropped an OCPP idea because OCPP runs over WebSocket.

## 2. Spread plan: targets and actual counts

**Product shape** (new in v2). v1 had about 25 of 50 ideas of one shape: read an industry file, then check, reconcile or report. v2 brings that down to about a third and adds products a persona lives with day to day.

| Shape | Target | v1 | v2 | v2 ideas |
|---|---|---|---|---|
| Read an industry file → check / reconcile / report | ≤ 17 | ~25 | 17 | 1, 3, 4, 9, 10, 13, 14, 18, 24, 25, 27, 29, 36, 39, 40, 41, 47 |
| Planner / scheduler / optimiser with what-if and saved state | 6–8 | 1 | 7 | 7, 16, 30, 31, 33, 34, 45 |
| Local daemon (non-HTTP), some with their own query or recipe language | 5–6 | 5 | 6 | 6, 21, 32, 35, 37, 42 |
| Original simulation or training tool (game-like) | 3–4 | 1 | 4 | 20, 22, 43, 50 |
| Stateful tracker or editor lived in daily (incl. offline edit + merge) | 4 | 3 | 4 | 15, 17, 28, 46 |
| Calculation engine / library | 5 | 5 | 5 | 2, 5, 11, 44, 49 |
| Language / DSL compiler | 4 | 4 | 4 | 8, 19, 38, 48 |
| Converter / migration tool | 2 | 4 | 2 | 12, 26 |
| Device / embedded tooling | 1 | 2 | 1 | 23 |

**Languages** (no language above 20%, i.e. max 10). Unchanged from v1: each swapped idea was replaced in the same language.

| Language | Target | Actual |
|---|---|---|
| Python | 6–7 | 6 |
| TypeScript / Node | 6 | 6 |
| Go | 6–7 | 6 |
| Rust | 6–7 | 6 |
| Java | 4 | 4 |
| Kotlin | 3–4 | 4 |
| C# | 5 | 5 |
| C | 4 | 4 |
| C++ | 4 | 4 |
| Other (OCaml, F#, Haskell, Zig, Elixir, one each) | 4–5 | 5 |
| **Total** | 50 | 50 |

Largest share is 12% (Python, TS, Go, Rust at 6 each). Java + Kotlin together are 8 (16%), deliberately weighted up because the catalog has none.

**Domain groups** (also unchanged in count; swaps stayed inside their group):

| Group | Target | Actual | Ideas |
|---|---|---|---|
| Finance, trading, treasury | 6–8 | 7 | 1–7 |
| Insurance | 4–5 | 5 | 8–12 |
| Logistics and transport (sea, air, road/rail depot) | 4 | 4 | 13–16 |
| Manufacturing and quality | 4–5 | 5 | 17–21 |
| Energy and utilities | 5 | 5 | 22–26 |
| Telecom and networking | 5–6 | 6 | 27–32 |
| Healthcare operations data (non-clinical) | 3 | 3 | 33–35 |
| Legal, compliance, public sector | 4 | 4 | 36–39 |
| Media and broadcast | 3 | 3 | 40–42 |
| Agriculture | 2 | 2 | 43–44 |
| Science labs and environment | 3 | 3 | 45–47 |
| Education operations | 1 | 1 | 48 |
| Retail / e-commerce | 1 | 1 | 49 |
| Security operations | 1 | 1 | 50 |

File conversion and migration work also appears inside other groups: EBCDIC copybooks (12), DXF to asset records (26), EDIFACT (14), NewsML (42), bank statements (3), legacy splice sheets (28), old controller recipes (21). **Pure games: 0.** Three ideas are game-like training products tied to an industry persona: 22 (switching drills), 50 (SOC investigation exercises) and the dispatcher practice mode in 43.

**Product types (primary type of each idea):**

| Type | Target | v1 | v2 |
|---|---|---|---|
| CLI / batch tool | 12–15 | 18 | 14 |
| Data pipeline | 8–10 | 10 | 9 |
| TUI (planner, editor, tracker) | 6–8 | 4 | 8 |
| Daemon / service (non-HTTP) | 5–6 | 5 | 6 |
| Compiler / DSL | 5 | 5 | 5 |
| Simulation / training | 3–4 | 1 | 4 |
| Library (with a thin CLI) | 3–5 | 6 | 3 |
| Embedded / device tooling | 1–2 | 1 | 1 (plus 19, a DSL that targets firmware) |

The TUIs are 1, 7, 15, 16, 28, 33, 41 and 46; the simulations are 20, 22, 43 and 50. The CLIs in 31, 34 and 45 are schedulers/optimisers with saved state rather than one-shot checkers.

**Data shapes (approximate; an idea can have more than one):** binary formats 6, text/message formats ~10, tabular ~25, time series ~13, geospatial 6, graphs 6, signal/waveform 2. The swap cost some binary-format coverage (STDF, COMTRADE, EBCDIC, the SunSpec/Modbus framing and the relay framing remain). If binary formats matter more than shape, 31 or 16 from v1 could come back.

**Real public data used as fixtures in 16 ideas:** SEC financial statement data sets, ECB reference rates, central-bank collateral haircut schedules (public legal texts), FEMA flood hazard layer, NOAA Marine Cadastre AIS, FAA airworthiness directives, USGS NWIS stream data, SRTM terrain, FCC ULS licences, eCFR/govinfo XML, UK council spend CSVs (OGL), UN/EDIFACT directories, IPTC NewsML-G2 examples, SunSpec JSON models, MusicBrainz (CC0), IEEE PES distribution test feeders. Licence notes are given per idea where I am unsure.

**Arcs** (v2, 500 beats): add 210, support 92, fix 61, refactor 57, remove 42, optimise 38. Non-add beats per idea: 4 (2 ideas), 5 (10), 6 (34), 7 (4). There are 27 distinct mixes of non-add beats; the most common mix covers only 6 ideas. Examples:
- **Refactor/optimise-heavy:** 13 portcalls, 16 yardplan, 18 wafersort.
- **Several removals or a big migration:** 3, 10, 19, 26, 31, 38, 44, 45; migrations in 2, 15, 28, 36, 37.
- **Long support tails (3 support beats):** 6, 11, 15, 23, 28, 29, 36, 40, 42, 49.
- **Fix-heavy:** 1, 8, 12, 17, 20, 22, 25, 32, 35, 39, 48.
- **No optimise beat, where the product would not grow much:** 1, 3, 8, 11, 15, 19, 21, 22, 25, 29, 33, 35, 36, 38, 39, 41, 44, 48, 49.
- **No remove beat:** 2, 5, 6, 12, 13, 14, 16, 17, 24, 27, 28, 30, 32, 40, 46, 47.

---

## 3. The 50 ideas

Tags: **[add] [remove] [fix] [refactor] [optimise] [support]**. Size: S (comfortable in 10 sessions), M (full 10 sessions), L (ambitious; needs tight scoping).

---

### A. Finance, trading, treasury

### 1. breakdesk — FIX drop-copy break reconciler
- **Pitch:** Match every execution a broker's venues report over FIX drop copy against the firm's own order-management export, and work the breaks in a terminal queue.
- **Persona:** Trade support analyst at a mid-size agency broker (equities and listed options). Every morning she has to explain the executions that the OMS and the venues disagree on before the regulatory report goes out. She knows FIX tags by heart, likes Java, and is tired of a VLOOKUP workbook.
- **Stack / type:** Java 21, Maven, JUnit 5; Lanterna for the TUI from session 4. Primary type: TUI over a batch matcher.
- **Data:** FIX 4.4/5.0SP2 session logs (tag=value with SOH delimiter, spec freely available from the FIX Trading Community) generated synthetically with realistic tag noise; OMS CSV export synthetic. Text + tabular.
- **Arc:**
  1. [add] Parse FIX session logs into ExecutionReports; match against OMS fills by ClOrdID/ExecID; break list as CSV.
  2. [add] Partial fills, cancels/corrects (ExecType=H/G) applied to the right parent execution.
  3. [add] Tolerance rules: price ticks, quantity, venue time-window matching when IDs are missing.
  4. [add] TUI break queue: assign, comment, mark resolved; state saved to a local file.
  5. [fix] Real use: the same execution arrives twice after a drop-copy resend (PossDupFlag=Y), creating phantom breaks. Dedupe and add a regression test.
  6. [support] Second venue with a non-standard dialect (custom tags, different timestamp precision); dictionary-driven venue profiles.
  7. [refactor] Matching rules grew as nested ifs per venue; restructure into a rule pipeline with per-rule explanation output.
  8. [remove] Drop the fuzzy "probable match" scoring she asked for in session 3: it hid real breaks. Remove it and migrate saved states that refer to it.
  9. [fix] Trades booked by the OMS on the next business day after a late fill showed up as breaks; make matching aware of trade date vs booking date.
  10. [support] Export the day's unresolved breaks as an evidence pack (CSV + FIX excerpts) for compliance; keep reading the old state-file version.
- **Feasibility / risks:** All synthetic, so feasible. The tricky part is a realistic FIX generator; the agent has to write one in session 1.
- **Closest OSS:** QuickFIX/J (an engine, not reconciliation), FIXYL (test client), a few tiny drop-copy clients on GitHub. Searches found no open-source reconciliation tool; the commercial ones are vendor products.
- **Size:** M.

### 2. caadjust — corporate-actions adjustment engine
- **Pitch:** Apply splits, dividends, rights issues, spin-offs and mergers to positions, cost basis and price histories, with an audit trail of every adjustment.
- **Persona:** Reference-data engineer at a small fund administrator. Holdings for 40 client funds live in flat files. Each corporate-action season someone adjusts them by hand, and the auditors keep asking why a cost basis changed.
- **Stack / type:** Kotlin/JVM, Gradle, kotlin.test; kotlinx.serialization later. Library + CLI.
- **Data:** Synthetic security master, positions and price series; action events in a small JSON/CSV feed modelled on public announcement fields. Tabular + time series.
- **Arc:**
  1. [add] Security master + positions; forward and reverse splits adjust quantity and price history.
  2. [add] Cash dividends with ex/record/pay dates; accrual and payable entries.
  3. [add] Stock dividends and rights issues with fractional-share cash-in-lieu.
  4. [add] Mergers and spin-offs with cost-basis allocation ratios; per-lot output.
  5. [fix] An ex-date falling on a market holiday was applied a day early. Add a holiday calendar and backfill a fix for already-adjusted histories.
  6. [refactor] Event types were a giant `when`; move to sealed classes plus an event-processor interface, with tests proving the output does not change.
  7. [support] Restatements: a corrected announcement after processing triggers reversal and re-application, with full lineage.
  8. [refactor] In-place mutation of price files becomes append-only adjustment factors, with a one-off migration of every existing adjusted output.
  9. [optimise] 15 years of daily prices × 8k securities: cumulative adjustment factors computed once, not per query.
  10. [support] Multi-currency dividends with FX at a chosen fixing (ECB reference rates as real public data).
- **Feasibility / risks:** Domain rules are well documented in general terms; the agent must not claim tax correctness. Keep it to the accounting mechanics.
- **Closest OSS:** OpenGamma Strata (pricing/analytics; as far as I know, no corporate-action processing). I found no open-source corporate-actions processor, though I am not certain one does not exist.
- **Size:** M.

### 3. nettingrun — intercompany netting with bank statement intake
- **Pitch:** Ingest bank statements from many subsidiaries, build the intercompany payables matrix and run a monthly multilateral netting cycle in a base currency.
- **Persona:** Treasury systems analyst at a mid-size industrial group with 25 subsidiaries across 9 countries. The netting is currently a spreadsheet passed around by email, and the statement formats differ per bank.
- **Stack / type:** C# 12 / .NET 8, xUnit; CsvHelper. Batch CLI.
- **Data:** ISO 20022 camt.053 (XSDs free from iso20022.org), MT940 and BAI2 statements generated synthetically; ECB euro reference rates (real, free reuse with attribution). Text/XML + tabular.
- **Arc:**
  1. [add] camt.053 parser into a canonical statement-line model; balances checked.
  2. [support] MT940 and BAI2 parsers to the same model; a format sniffer.
  3. [add] Intercompany invoice register import; matrix of who owes whom, per currency.
  4. [add] Multilateral netting: net position per participant in base currency, settlement instructions.
  5. [fix] Rounding left the netting centre with a 0.01 residual each cycle. Add a deterministic residual allocation rule and test.
  6. [add] Cycle calendar: cut-off, rate fixing date, settlement date; locking a cycle.
  7. [refactor] Three parsers had copy-pasted balance logic; extract a shared statement validator and normalise error reporting.
  8. [remove] Remove the "auto-settle disputed invoices" option after a bad cycle; disputed items are now carried forward explicitly.
  9. [remove] Retire the BAI2 parser now that the last US bank sends camt.053; archived BAI2 files are converted once and kept as canonical lines.
  10. [support] New subsidiary bank sends camt.053 with a newer schema version; support both versions side by side.
- **Feasibility / risks:** Feasible. The MT940/BAI2 grammars must be written from public descriptions; the BAI2 spec text is available, but its exact licence is unclear to me.
- **Closest OSS:** Statement parsers exist (several MT940 and camt libraries). I know of no open-source multilateral netting engine; commercial treasury systems do this.
- **Size:** M.

### 4. restatewatch — XBRL restatement tracker
- **Pitch:** Load the SEC's quarterly financial statement data sets, track every reported figure across original and amended filings, and flag restatements and silent changes.
- **Persona:** Data engineer on a two-person quant research team at a regional asset manager. Their factor models broke last year because an amended 10-K quietly changed a prior-period figure.
- **Stack / type:** Python 3.12, pytest; DuckDB from session 3. Data pipeline.
- **Data:** **Real:** SEC "Financial Statement Data Sets" (public domain; quarterly zips of num/sub/tag/pre tables, tens of MB each). Tabular + time series.
- **Arc:**
  1. [add] Load one quarter's sub/num/tag files; query a company's reported value for a tag and period.
  2. [add] Across quarters: build a history per (company, tag, period, dimensions) with filing lineage.
  3. [add] Restatement detection: same fact, different value in a later or amended filing; report with both accession numbers.
  4. [add] Tag mapping: alias custom and deprecated tags to a canonical concept list.
  5. [fix] Facts with segment dimensions were merged with consolidated totals, creating false restatements. Key on dimensions; add a regression fixture.
  6. [refactor] Pandas-everywhere code becomes a DuckDB-backed store with typed query functions.
  7. [optimise] 10+ years of quarters: incremental loading that only reads new zips; load time tracked in a benchmark.
  8. [remove] Drop the per-company CSV dump (nobody uses it, and it was 40k files); replace it with on-demand query output.
  9. [support] Handle the data-set layout changes between years (new columns, the separate text table) with versioned readers.
  10. [optimise] Restatement detection becomes one window query over the store; a 15-year rescan drops from 40 minutes to about 2.
- **Feasibility / risks:** Data is public and moderate in size; select 8–12 quarters to keep fixtures small. The download is a one-off fixture step; the product works on local zips (no scraping).
- **Closest OSS:** Arelle (XBRL processor), edgartools (EDGAR client library). Neither keeps a restatement history across filings as its main job.
- **Size:** M.

### 5. crystallise — performance fee and equalisation engine
- **Pitch:** Compute hedge-fund performance fees with high-water marks, series accounting or equalisation, so every investor pays only on their own gains.
- **Persona:** Fund accounting developer at a boutique fund administrator. He writes OCaml because the firm's pricing tools do, and he currently checks fee calculations against three different spreadsheets that disagree.
- **Stack / type:** OCaml 5, dune, alcotest; Zarith for exact decimals. Library + CLI.
- **Data:** Synthetic NAV series, subscriptions and redemptions; worked examples transcribed from public explanations of equalisation. Tabular + time series.
- **Arc:**
  1. [add] Single-class fund: monthly NAV, annual crystallisation over a high-water mark, fee accrual per period.
  2. [add] Subscriptions and redemptions mid-period; fee crystallised on redemption.
  3. [add] Series accounting: a new series per subscription month, own HWM, roll-up into the lead series after crystallisation.
  4. [add] Equalisation method (equalisation credit/debit and depreciation deposit) as an alternative to series.
  5. [fix] Floating-point drift made two methods differ by cents; switch all money to exact decimals and fix rounding order.
  6. [refactor] The three methods share no code; introduce a fee-method module signature and functors, with a cross-method property test (same total fee when there are no flows).
  7. [support] Hurdle rates (hard and soft) and quarterly crystallisation frequency.
  8. [refactor] Second restructure: the investor ledger is separated from fee computation, so the same engine drives the monthly investor statements.
  9. [optimise] 300 investors × 10 years × daily NAV: memoised period state so a full rerun takes under a second.
  10. [support] Import the administrator's old CSV ledgers to reproduce historic fees and diff them against the engine.
- **Feasibility / risks:** Pure computation; easy to test. The risk is subtle domain errors, so arcs should require reproducing hand-worked examples.
- **Closest OSS:** The search found no open-source equalisation or series-accounting calculator, only commercial fund-admin systems and explanatory articles.
- **Size:** M.

### 6. clockwatch — trading clock-sync compliance monitor
- **Pitch:** A daemon that samples every trading host's clock offset to UTC from chrony and PTP logs, keeps evidence, and reports the divergence and traceability that EU business-clock rules require.
- **Persona:** Infrastructure engineer at a small electronic market-maker. The regulator asked for proof that their order-gateway clocks stayed within 100 microseconds of UTC last quarter. Today the only evidence is a few Grafana screenshots.
- **Stack / type:** Go 1.23, go test; reads chrony `tracking`/`statistics` logs and linuxptp `ptp4l`/`phc2sys` logs; bbolt store. Daemon + report CLI.
- **Data:** Synthetic chrony and ptp4l log streams with injected steps, holdover and GNSS loss; real chrony output can be captured on the box if chrony is installed. Time series + text.
- **Arc:**
  1. [add] Parse chrony tracking logs; offset series per host; check against a per-host tolerance class.
  2. [support] linuxptp `ptp4l`/`phc2sys` log parsing into the same model.
  3. [add] Daemon mode: tail logs from a spool directory, write compact evidence records, rotate.
  4. [add] Quarterly compliance report: max divergence, time out of tolerance, gaps in evidence, per host.
  5. [fix] Log rotation made the daemon lose 30 s of samples and report a false gap; handle truncate/rename and add a test.
  6. [add] Traceability chain: record which grandmaster/GNSS source each host was locked to and when it changed.
  7. [refactor] Parsers are entangled with storage; split into source adapters, a sample bus and sinks.
  8. [optimise] 200 hosts at 1 Hz for 90 days: downsample with retained extrema, so the report never misses a peak.
  9. [support] Two Windows order gateways: parse their time-service logs into the same sample model.
  10. [support] Evidence store schema v2 with a migration and a verify command that detects tampered records (hash chain).
- **Feasibility / risks:** No real PTP hardware is needed: logs are files. The regulatory text (RTS 25 / Delegated Regulation 2017/574) is public; the clock-sync requirement is reported to have moved into MiFIR Art. 22c, so persona wording should say "EU business-clock rules".
- **Closest OSS:** chrony and linuxptp themselves, and Prometheus exporters for them. The search found no open-source compliance-evidence or reporting tool.
- **Size:** M.

### 7. collateralloc — daily collateral allocation planner
- **Pitch:** Each morning, allocate the bank's securities and cash to its repo, central-bank and derivative-margin obligations under eligibility schedules, haircuts and concentration limits. Keep yesterday's allocation stable and run what-if stress scenarios.
- **Persona:** Collateral management engineer in the treasury of a regional savings bank. Allocation is done in a workbook by two people who fight over the cheapest-to-deliver bonds every morning. Nobody can answer "what happens if this issuer is downgraded" before lunch.
- **Stack / type:** Java 21, Maven, JUnit 5; Lanterna TUI from session 3; an exact solver (OR-Tools Java artifact, or a hand-written branch-and-bound if native libraries are awkward on the box) from session 6. Planner/optimiser with saved state.
- **Data:** Synthetic inventory, obligations and agreements. Haircut schedules modelled on central-bank eligibility haircut tables, which are published in public legal texts. Tabular.
- **Arc:**
  1. [add] Inventory, obligations, eligibility rules and haircuts; feasibility check: can each obligation be covered at all?
  2. [add] Greedy cheapest-to-deliver allocation; allocation report with post-haircut values.
  3. [add] Saved daily state: tomorrow's allocation starts from today's and minimises substitutions.
  4. [add] What-if scenarios: issuer downgrade, haircut add-on, new obligation; diff against the base plan.
  5. [refactor] Eligibility rules move from Java code into versioned schedule files with a small rule language.
  6. [add] Exact optimiser (minimise funding cost plus a substitution penalty) next to the greedy one.
  7. [fix] Issuer concentration limits were computed on pre-haircut values; fix them and re-run saved scenarios.
  8. [remove] Remove the greedy allocator once the optimiser has matched or beaten it on 60 recorded days. Clean up the settings and saved scenarios that referenced it.
  9. [optimise] Warm-start from yesterday's solution; 5,000 positions × 40 obligations solved in under 10 seconds.
  10. [add] TUI: pin or lock allocations, and an "explain why ineligible" view per security and obligation.
- **Feasibility / risks:** Solver availability is the main risk (the OR-Tools Java artifact bundles native libraries). A hand-written fallback keeps it feasible. Synthetic data only.
- **Closest OSS:** The search found no open-source collateral optimiser; the results were commercial custody and vendor platforms. FINOS's Common Domain Model is a data standard, not an optimiser.
- **Size:** M–L.
---

### B. Insurance

### 8. ratebook — versioned commercial rating tables and impact study
- **Pitch:** A small rating-table language for commercial property/liability rates, with effective dating, and a tool that re-rates the whole in-force book to show what a proposed rate change would do.
- **Persona:** Pricing systems developer at a regional commercial insurer (small business package policies). Actuaries hand her rate changes in spreadsheets, and nobody can say which policies a change affects until renewals go out.
- **Stack / type:** TypeScript 5.6 on Node 22, node:test; a hand-written parser. Compiler/DSL + CLI.
- **Data:** Synthetic rate tables (base rates by class code, territory factors, deductible credits, minimum premiums) and a synthetic in-force book of 50k policies. Tabular + text (DSL).
- **Arc:**
  1. [add] Table DSL: lookup tables, factors, rounding rules; rate one policy with a step-by-step worksheet.
  2. [add] Effective dating: versions of each table, rate as of a date; new business vs renewal dates.
  3. [add] Impact study: re-rate the book under current vs proposed versions; distribution of premium change.
  4. [add] Capping rules (max ±15% per renewal) with transition over several years.
  5. [fix] Interpolation for limits between table rows was linear in the wrong space; fix to the documented log interpolation and re-baseline tests.
  6. [refactor] The interpreter walks raw AST nodes; introduce a typed IR and compile step so errors are caught before rating.
  7. [support] Import the legacy rate spreadsheets (CSV exports) into DSL with a round-trip check.
  8. [remove] Remove the per-agent commission factor that crept into rating (it belongs elsewhere); provide a migration warning for tables that used it.
  9. [fix] Capping was applied before the minimum premium, which a filing reviewer spotted; fix the order and re-run saved impact studies.
  10. [support] Multi-state: territory definitions per state, and a filing export listing every changed table row.
- **Feasibility / risks:** Fully synthetic and well bounded. The DSL design gives natural refactors.
- **Closest OSS:** OpenL Tablets (an open-source Java rules/tables engine that is used in insurance). The difference is a purpose-built text DSL with effective dating, in-force impact studies and capping, rather than a general rules engine.
- **Size:** M.

### 9. accumulate — flood-zone exposure accumulation
- **Pitch:** Geocode a property book, intersect it with flood hazard zones, and report insured value accumulations per zone, county and event footprint, with what-if footprints.
- **Persona:** Catastrophe exposure analyst at a small homeowners' insurer in a hurricane-exposed state. Reinsurers ask for accumulation by flood zone every renewal, and the current process is a desktop GIS session that takes a week.
- **Stack / type:** Rust stable, cargo test; geo, rstar, shapefile/geojson crates. Data pipeline.
- **Data:** **Real:** FEMA National Flood Hazard Layer for one or two counties (public domain; county downloads are tens to hundreds of MB, so pick small coastal counties) and US Census TIGER county boundaries (public domain). Synthetic policy book with addresses as coordinates. Geospatial + tabular.
- **Arc:**
  1. [add] Load policies (lat/lon, TIV, deductible); load zone polygons; point-in-polygon zone assignment.
  2. [add] Accumulation report per zone and county; top-N concentrations.
  3. [add] Event footprints: user-supplied polygons or buffers around a track line; exposed TIV and loss after deductible.
  4. [fix] Points exactly on shared boundaries were counted in two zones; fix the boundary rule and add a fixture.
  5. [optimise] R-tree index over polygons; 1M policies in under a minute.
  6. [support] Read the FEMA layer's newer schema and an older vintage; map both to the same zone codes.
  7. [refactor] Policy and geometry code mixed in one module; separate the exposure model, the spatial index and reporting.
  8. [optimise] Cache zone assignments per policy and redo only changed policies when the book is refreshed.
  9. [remove] Drop the hand-rolled CSV geocoder lookup (bad accuracy); require coordinates and report ungeocoded policies.
  10. [support] Export in an open exposure format that cat modelling tools accept (Oasis OED-like CSV), with validation.
- **Feasibility / risks:** Hazard data download is big for whole states, so fix two counties as fixtures. No geocoding service is used (offline).
- **Closest OSS:** The Oasis LMF ecosystem (open-source cat modelling, OED exposure format and transformation tools) and GDAL/QGIS for overlays. This idea is the operational accumulation-control tool around them, not a loss model.
- **Size:** M.

### 10. bdxintake — coverholder bordereaux intake
- **Pitch:** Turn the messy monthly risk and claims bordereaux that delegated-authority partners send into one validated, standard dataset, with per-partner mapping profiles and a rejection report.
- **Persona:** Data operations engineer at a specialty insurer that writes through 30 managing agents. Each agent sends a spreadsheet with its own columns, date formats and currency habits. Month-end is spent in Excel.
- **Stack / type:** Kotlin/JVM, Gradle; Apache POI for xlsx from session 2. Data pipeline.
- **Data:** Synthetic bordereaux (CSV and xlsx) with realistic mess: merged header rows, mixed dates, totals rows, trailing notes. Field list modelled on the public London-market coverholder reporting standard (not named in persona text). Tabular.
- **Arc:**
  1. [add] Standard schema; map one partner's CSV by a mapping profile; validation report.
  2. [support] xlsx input with header detection, merged cells and footers.
  3. [add] Field rules: date windows inside the binding authority period, currency codes, premium arithmetic (gross − commission = net).
  4. [add] Claims bordereaux linked to risk records; paid/outstanding movements month on month.
  5. [fix] Day/month ambiguity silently swapped dates for one partner; per-profile date policy plus an ambiguity report.
  6. [refactor] Profiles were Kotlin code per partner; move to declarative mapping files with a loader and tests.
  7. [remove] Remove auto-correction of "obvious" premium errors; corrections must now come back from the partner, and rejections are tracked.
  8. [optimise] 3 years × 30 partners re-run in one go; cached parsed workbooks and parallel profile execution.
  9. [support] Standard version 4 → 5 field changes, with both supported and a converter.
  10. [remove] Retire three partner profiles after their binding authorities lapse; their history is archived read-only, and the scorecard idea is dropped as nobody used it.
- **Feasibility / risks:** Feasible. The risk is realistic mess generation; the persona should hand over "awful" samples.
- **Closest OSS:** General tools (OpenRefine, Great Expectations). I know of no open-source bordereaux tool; this work is usually done with commercial platforms or in-house.
- **Size:** M.

### 11. treatyrec — reinsurance treaty recoveries
- **Pitch:** Apply a programme of quota-share, surplus, per-risk XoL and cat XoL treaties to a claims history and compute recoveries, reinstatement premiums and remaining limits.
- **Persona:** Reinsurance accountant turned F# developer at a mid-size property insurer. Recoveries are calculated in a workbook with 40 tabs, and the reinsurers' statements never quite match.
- **Stack / type:** F# on .NET 8, Expecto or xUnit. Library + CLI.
- **Data:** Synthetic programme definitions and claims/event files. Tabular.
- **Arc:**
  1. [add] Quota share with commission; ceded premium and loss per claim.
  2. [add] Per-risk XoL layers with retention and limit; inuring order (QS inures to XoL).
  3. [add] Cat XoL by event with reinstatements (pro rata as to amount and time) and premium.
  4. [add] Statement export per reinsurer share; compare with a reinsurer's statement CSV.
  5. [fix] Reinstatement premium used the original rather than the adjusted premium base; correct it and add worked examples.
  6. [refactor] Treaties as records with type tags become a discriminated-union treaty algebra with a composable inuring pipeline.
  7. [support] Multi-currency claims with rates of exchange fixed per treaty year.
  8. [remove] Drop the "estimated IBNR recoveries" feature; it belongs to reserving. Keep the interface for an external file instead.
  9. [support] Create programme definitions from the broker's structured treaty slip summary (CSV), with a check report.
  10. [support] Prior-year programme versions and commutation of a treaty mid-life.
- **Feasibility / risks:** Pure computation. Domain errors are the main risk; checks need hand-computed examples.
- **Closest OSS:** reinsureR (R; QS/XoL/stop loss with reinstatements), reinspy (CAS, Python, maturity unclear), OpenQuake (cat-modelling reinsurance). This idea is a programme-level, inuring-order, statement-reconciling tool in F#.
- **Size:** S–M.

### 12. cobmig — EBCDIC copybook data migrator
- **Pitch:** Convert mainframe policy and claims extracts (EBCDIC, COBOL copybooks, packed decimals, REDEFINES) to CSV/JSON Lines, with control totals that prove nothing was lost.
- **Persona:** Data migration engineer at a life insurer moving a 1990s policy-admin system off the mainframe. Batches arrive as fixed-length EBCDIC files plus copybooks, and finance signs off only when control totals match.
- **Stack / type:** Zig 0.14 (pin the version), `zig build test`. CLI converter.
- **Data:** Synthetic copybooks and generated EBCDIC files (the generator is part of the product); code page tables CP037/CP500/CP1047. Binary + tabular.
- **Arc:**
  1. [add] Copybook parser (PIC X/9, levels, OCCURS); fixed-length records; CP037 to UTF-8; CSV out.
  2. [add] COMP-3 packed decimal, COMP binary, signed zoned decimal.
  3. [add] REDEFINES with a selector rule; OCCURS DEPENDING ON variable records.
  4. [add] Control totals: record counts and sums per numeric field, and the trailer-record check.
  5. [fix] Negative zoned decimals with an overpunched sign in the last byte decoded wrong for one code page; fix and add per-code-page fixtures.
  6. [support] Variable-length records with RDW/BDW blocking; CP500 and CP1047.
  7. [refactor] Decoder was a big switch per PIC; compile the copybook into a field-plan that the reader executes.
  8. [optimise] 20 GB extracts: streaming with fixed buffers, multi-threaded chunks; throughput benchmark.
  9. [fix] Binary COMP fields with PIC S9(4) were read as unsigned for copybooks compiled with a different truncation option; add a dialect flag and fixtures.
  10. [support] Reverse direction: write EBCDIC from CSV for reconciliation feeds back to the mainframe, round-trip tested.
- **Feasibility / risks:** Zig is still pre-1.0, so pin the toolchain and expect API churn. Fixtures are generated, so nothing licensed is needed. If Zig is judged too risky, C or Go are natural fallbacks.
- **Closest OSS:** Cobrix (Spark/Scala), JRecord (Java), pycobol2csv (Python). This idea adds control-total reconciliation, a reverse writer and a migration-batch workflow; still, it is closer to existing OSS than most. It is in the risky list.
- **Size:** M.

---

### C. Logistics and transport

### 13. portcalls — AIS port-call register
- **Pitch:** Turn raw AIS position reports into a register of port calls: anchorage wait, berth arrival, berth departure and dwell, per vessel and terminal.
- **Persona:** Port operations analyst at a mid-size container and bulk port authority. Terminal operators dispute congestion figures, and the port's own numbers come from pilot logs that miss anchorage time.
- **Stack / type:** Rust stable; csv, geo, chrono. Data pipeline.
- **Data:** **Real:** NOAA/BOEM Marine Cadastre AIS daily CSVs (public domain; roughly hundreds of MB per day zipped for all US waters, so pre-filter to one port's bounding box as fixtures). Berth and anchorage polygons hand-drawn by the persona. Geospatial + time series.
- **Arc:**
  1. [add] Read AIS CSV; per-vessel tracks; speed and status cleaning.
  2. [add] Berth and anchorage polygons; state machine underway → anchored → at berth → departed.
  3. [add] Port-call register with dwell, wait and berth occupancy per day.
  4. [fix] GPS jumps put vessels briefly inside a berth polygon; add a dwell minimum and jump filter, with fixtures from real tracks.
  5. [refactor] Track cleaning is split from event detection and becomes a reusable stage with its own tests.
  6. [optimise] One year of data for the port area: spatial pre-filter and per-vessel streaming; memory bound.
  7. [refactor] The state machine grew special cases; restructure into explicit transitions with reasons logged per event.
  8. [support] Second data source format (NMEA AIVDM sentences from the port's own receiver), decoded to the same model.
  9. [optimise] A per-vessel segment index, so editing a berth polygon re-runs a year in seconds.
  10. [support] Berth layout changes over time (a new quay opens): versioned polygons by date.
- **Feasibility / risks:** Data is large; fixtures must be pre-cut. AIVDM decoding is a substantial but documented sub-task.
- **Closest OSS:** pyais (AIVDM decoding), MovingPandas (trajectories), and academic port-call methods. The search found papers but no open-source port-call register tool.
- **Size:** M–L.

### 14. edigate — EDIFACT partner conformance gate
- **Pitch:** Validate inbound and outbound EDIFACT messages against each trading partner's own implementation guide, and diff guide versions so onboarding a change takes hours, not weeks.
- **Persona:** EDI analyst at a freight forwarder exchanging IFTMIN, IFTSTA and DESADV with 60 shippers and carriers. Each partner's guide is a PDF with its own restrictions, and errors surface only when a shipment goes missing.
- **Stack / type:** Java 21, Maven, JUnit 5. CLI + library.
- **Data:** **Real:** UN/EDIFACT directories from UNECE (free), e.g. D.96A and D.01B. Synthetic partner guides (as YAML) and messages. Text.
- **Arc:**
  1. [add] EDIFACT tokenizer (UNA service chars, release char), segment tree, UNB/UNH/UNT/UNZ envelope checks.
  2. [add] Load directory segment and composite definitions; validate the standard structure for one message type.
  3. [add] Partner guide overlay: restricted code lists, mandatory-in-guide elements, max repeats.
  4. [add] Human-readable error report pointing to segment position and guide rule.
  5. [fix] Release-character handling broke on `?'` inside free text; fix the tokenizer and fuzz it.
  6. [support] Second directory version; one partner migrates D.96A → D.01B.
  7. [add] Guide diff: what changed between two versions of a partner guide; impact on stored messages.
  8. [refactor] Validation rules were hard-coded classes; move to a rule engine fed by guide files.
  9. [support] A third partner moves to a newer directory (D.16B) and the UNOC syntax level; both are supported with per-partner settings.
  10. [optimise] Validate a day's 200k messages in one run; streaming and cached guide compilation.
- **Feasibility / risks:** UNECE directory files are plain text and parseable. Guides are synthetic but realistic.
- **Closest OSS:** Bots (open-source Python EDI translator) and Smooks (Java) translate; commercial tools do partner-specific validation. The search found no open-source partner-guide conformance checker.
- **Size:** M.

### 15. adtrack — airworthiness directive compliance tracker
- **Pitch:** Track which airworthiness directives and service bulletins apply to each aircraft, engine and component in a small fleet, and when repetitive inspections are next due by hours, cycles or calendar.
- **Persona:** Technical records engineer at a regional turboprop operator's continuing-airworthiness office (10 aircraft). The AD status list is a spreadsheet that an auditor recently found two errors in.
- **Stack / type:** C# 12 / .NET 8, xUnit; Spectre.Console for a TUI view; SQLite. TUI + CLI.
- **Data:** **Real:** FAA Airworthiness Directives (public domain) for one aircraft type and engine, hand-transcribed into structured applicability; synthetic fleet, utilisation logs and component history. Tabular + text.
- **Arc:**
  1. [add] Fleet model: aircraft, engines, components by serial and part number; utilisation logs (hours, cycles).
  2. [add] AD records with applicability by model and serial range; applicable-AD list per aircraft.
  3. [add] Compliance records and next-due by hours, cycles or date, whichever comes first.
  4. [add] TUI: due-list for the next 60 days, colour by margin.
  5. [fix] A component swapped between aircraft kept the old aircraft's compliance; fix transfer logic so compliance follows the component.
  6. [support] Superseding ADs: a new AD replaces an old one, and credit for prior compliance is applied.
  7. [refactor] Due calculations scattered across views; a single forecasting service with tests over edge cases.
  8. [remove] Remove the free-text "notes as compliance" shortcut; compliance needs structured method/reference, and old notes are migrated into a review list.
  9. [support] Migration of three years of history from the old spreadsheet and paper cards, with a discrepancy list the quality manager signs off.
  10. [support] Audit package export in the layout the authority's inspectors use, with a frozen snapshot per audit date.
- **Feasibility / risks:** Must be framed as a records/planning tool, not a release-to-service decision tool. Transcribing ADs is manual but small.
- **Closest OSS:** The search found no clear open-source AD tracker; commercial CAMO/MRO products dominate.
- **Size:** M.

### 16. yardplan — container depot yard stacking planner
- **Pitch:** Decide where each arriving container goes in an inland depot's stacks so that later pickups need as few reshuffles as possible. Keep a live yard state, plan quiet-shift re-marshalling, and test what-ifs like a closed block or a late train.
- **Persona:** Planning engineer at an inland rail-road container depot run with reach stackers. The yard plan is in the shift supervisor's head, reshuffles eat a third of the machine hours, and the depot is about to add a second rail siding.
- **Stack / type:** C++20, CMake + CTest, Catch2; FTXUI for the terminal bay view from session 3. TUI planner with saved state.
- **Data:** Synthetic gate-in, gate-out and rail events with realistic dwell distributions, container types (20/40/45 ft, reefers, empties, hazardous) and block layouts. Tabular + spatial grid.
- **Arc:**
  1. [add] Yard model (blocks, rows, bays, tiers), stacking rules (size, weight, empties apart), and yard state rebuilt from an event log.
  2. [add] Slot assignment heuristic using expected pickup time; replay a week of events and count reshuffles.
  3. [add] TUI bay view: search by container, see stack contents and next moves.
  4. [add] What-if replay: close a block, delay a train, add a siding; compare KPIs with the base run.
  5. [optimise] A month of events (200k moves) replayed in 10 seconds instead of 3 minutes, using incremental state updates.
  6. [refactor] Hard-coded rules become policy objects, so heuristics can be swapped and compared.
  7. [add] Re-marshalling planner for the night shift: a move list that reduces expected reshuffles for tomorrow's pickups.
  8. [fix] Reefers were placed away from power points; add a reefer-slot constraint and a regression scenario.
  9. [optimise] Beam search replaces the greedy assignment, with the reshuffle reduction measured on recorded months.
  10. [refactor] The single big snapshot file becomes an append-only event log with periodic snapshots, with conversion of old saves.
- **Feasibility / risks:** Pure computation; easy to check with recorded scenarios. The persona must keep the stacking rules realistic.
- **Closest OSS:** The search found academic stacking and reshuffle research (some using GLPK) and commercial terminal operating systems, but no open-source yard planner.
- **Size:** M.
---

### D. Manufacturing and quality

### 17. lottrace — lot genealogy and recall tracer
- **Pitch:** Record which ingredient and packaging lots went into which production batches and shipments, and answer forward and backward traces for a recall in seconds.
- **Persona:** Quality systems engineer at a mid-size snack-food manufacturer (two plants). The last mock recall took 9 hours across three spreadsheets, and the auditor wants under 4.
- **Stack / type:** Go 1.23, go test; SQLite (modernc, pure Go). CLI.
- **Data:** Synthetic receiving, production, rework and shipment records with realistic splits and merges. Graphs + tabular.
- **Arc:**
  1. [add] Event model: receive lot, consume into batch, produce batch, ship; CSV imports.
  2. [add] Backward trace (finished lot → all inputs) and forward trace (input lot → customers), with quantities.
  3. [add] Rework: batches partly fed back into later batches; cycle-safe tracing.
  4. [add] Mock-recall report: affected customers, quantities, time taken.
  5. [fix] Partial-pallet shipments double-counted quantity in the forward trace; fix the allocation and add a fixture.
  6. [optimise] 3 years, 2 plants, 5M events: closure tables or a recursive CTE with indices; trace in under 2 seconds.
  7. [refactor] Import code per source system had duplicated validation; a common event normaliser.
  8. [support] Second plant's ERP export with different unit-of-measure conventions; UoM conversion tables.
  9. [fix] A mock recall missed a shipment because a pallet was relabelled at dispatch; record relabel events and trace through them.
  10. [support] GS1-128 barcode string parsing (application identifiers for lot, best-before and quantity) at receiving.
- **Feasibility / risks:** Straightforward. Make the graph shapes nasty (rework loops, merges).
- **Closest OSS:** ERP suites (Odoo, ERPNext) have lot tracking inside a full ERP; GS1's open-source syntax engine handles barcodes. A standalone trace engine over exports is a common in-house build.
- **Size:** S–M.

### 18. wafersort — STDF wafer test yield analyser
- **Pitch:** Read STDF test data from wafer sort, build wafer maps and bin summaries, merge retests, and flag yield excursions and spatial patterns.
- **Persona:** Test data engineer at a small fabless chip company (mixed-signal parts) using an outsourced test house. The data comes back as STDF files, and the free viewers choke on retest merging.
- **Stack / type:** Rust stable, cargo test. Data pipeline + CLI.
- **Data:** Synthetic STDF V4 files from a generator built on the publicly available STDF V4 specification; spatial defect patterns injected (edge ring, scratch, cluster). Binary + tabular + spatial (die grid).
- **Arc:**
  1. [add] STDF V4 record reader (FAR, MIR, WIR, PIR, PRR, PTR, WRR, MRR) with endian handling.
  2. [add] Wafer map from PRR X/Y and soft/hard bins; ASCII map output and CSV.
  3. [add] Parametric stats per test (mean, sigma, Cpk vs limits) per wafer and lot.
  4. [add] Retest merge: the last test of each die wins, with a configurable policy; yield before and after retest.
  5. [fix] Files from a second tester omitted optional PTR fields after the first occurrence (a legal default rule); fix the defaults inheritance.
  6. [refactor] Second refactor: retest merge and binning go behind a policy trait, so the test house's rules and the company's own can coexist.
  7. [optimise] 25-wafer lots with 4000 tests per die (GBs): streaming record decode and columnar per-test buffers.
  8. [refactor] Record structs hand-written per type; generate them from a table of field definitions.
  9. [remove] Drop ATDF (text format) output added early; nobody uses it, and it doubled the record code.
  10. [optimise] Memory-mapped files and per-wafer parallelism; the weekly 50-lot run finishes in under 5 minutes.
- **Feasibility / risks:** The spec PDF is public; the generator is substantial but well defined.
- **Closest OSS:** pystdf, Semi-ATE STDF, STDFReader (wafer maps, Cpk), stdf2map. The overlap is real on parsing and maps; the difference is retest-merge policy, spatial pattern flags and cross-lot excursions in a fast Rust pipeline.
- **Size:** M.

### 19. calblock — calibration-data layout compiler
- **Pitch:** A small language that describes the per-unit calibration block stored in a sensor's EEPROM. It compiles to a C header, a packed binary image per unit, and a verifier that reads a dump and explains it.
- **Persona:** Production test engineer at a maker of industrial pressure transmitters. Calibration coefficients are written by a test script and read by firmware, and the two sides keep disagreeing about the layout after every revision.
- **Stack / type:** C11, CMake + CTest. Compiler/DSL with an embedded target.
- **Data:** Synthetic layout files, per-unit calibration CSVs and EEPROM dumps. Binary + text.
- **Arc:**
  1. [add] Layout DSL: typed fields (u8–u32, i16, float32, fixed-point Qm.n), arrays, padding; emit a C header with offsets.
  2. [add] Pack a unit's calibration CSV into a binary image with endianness and alignment; a CRC-16 field.
  3. [add] Verifier: decode a dump against the layout and print field values plus CRC status.
  4. [add] Layout versions: a version byte, and the verifier picks the right layout.
  5. [fix] Fixed-point rounding (truncate vs round-half-even) differed from the firmware's; make it explicit per field and test against firmware vectors.
  6. [support] Migration: convert a v2 image to v3 with field defaults and renamed fields.
  7. [refactor] The parser and code generator share global state; restructure into AST → checked IR → backends.
  8. [remove] Drop the Python-dict output backend (nobody imports it); keep the C and JSON backends.
  9. [support] Second target with a different word size and a bit-field packing convention.
  10. [remove] Remove v1 layout support after the last v1 units are scrapped; the verifier keeps a read-only legacy decode.
- **Feasibility / risks:** Small, self-contained, very testable. No hardware is needed (dumps are files).
- **Closest OSS:** General binary description tools (Kaitai Struct reads formats; it does not generate firmware headers plus a packer). I know of no tool aimed at EEPROM calibration blocks; teams usually build their own.
- **Size:** S–M.

### 20. gpreflight — CNC program preflight against machine profiles
- **Pitch:** Before a G-code program reaches the machine, simulate its motion against the target machine's envelope, tool table, spindle and feed limits, and the shop's own rules.
- **Persona:** CNC programmer at a 15-machine job shop (3-axis mills and two lathes). Posts sometimes go to the wrong machine, and a crash last year cost a spindle.
- **Stack / type:** C++20, CMake + CTest, Catch2. Simulation + CLI.
- **Data:** Synthetic G-code from simple parametric generators plus hand-written edge cases; machine profiles as config files. Text + geometry.
- **Arc:**
  1. [add] RS-274/NGC parser: modal groups, G0/G1/G2/G3, units, absolute/incremental.
  2. [add] Motion simulation with arc interpolation; travel bounds per axis vs machine envelope.
  3. [add] Tool table checks: tool exists, length offsets, max RPM, coolant requirements.
  4. [add] Feed and spindle limits; estimated cycle time.
  5. [fix] Arcs given in R-format with a negative radius (the >180° convention) were drawn the wrong way; fix and add fixtures.
  6. [support] A lathe profile: X diameter mode, G96 constant surface speed with a max RPM clamp.
  7. [refactor] The controller dialect handling (two controller families with different canned cycles) moved from if/else into dialect plug-ins.
  8. [fix] Canned-cycle retract planes (G98/G99) were mis-modelled and a clamp collision was missed in a test program; fix and add fixtures.
  9. [remove] Remove the stock-removal voxel preview (too slow, rarely used); keep envelope and rule checks.
  10. [optimise] 200k-line 3D surfacing programs: streaming simulation with a constant-memory bounds check.
- **Feasibility / risks:** Feasible; arcs and canned cycles are the hard parts.
- **Closest OSS:** CAMotics (simulation and visual verification), LinuxCNC's interpreter, small G-code linters. The difference is shop-specific machine profiles and rule checks as a headless gate.
- **Size:** M.

### 21. furnaced — heat-treat furnace recipe controller and pyrometry register
- **Pitch:** A local daemon that runs heat-treat recipes on a furnace (simulated here) through a recipe language, keeps run records, runs temperature uniformity surveys, and refuses to start when an instrument's calibration or a survey is overdue. Query it over a Unix socket.
- **Persona:** Heat-treat process engineer at a supplier of fasteners to aerospace customers. The old furnace controller's recipes are not version-controlled. Survey and calibration due dates live in a spreadsheet, and the last customer audit found a run done on an overdue thermocouple.
- **Stack / type:** C11, CMake + CTest; a Unix-domain socket control protocol (no network, no HTTP). Daemon with its own recipe DSL.
- **Data:** Simulated furnace: a lumped thermal model of zones, load and thermocouples with lag and noise. Synthetic recipes, instrument register and survey results. Time series + text.
- **Arc:**
  1. [add] Thermal simulation of one zone plus load thermocouples; PID control to a setpoint; logging.
  2. [add] Recipe language (ramps, soaks, guaranteed-soak bands, holdbacks); the daemon runs a recipe and writes a run record.
  3. [add] Control CLI over the socket: status, start, hold, abort, and queries over run records.
  4. [fix] The soak timer started when the control thermocouple reached temperature, not the lagging load thermocouple; fix it per the recipe rule and test with a heavy load.
  5. [add] Multi-zone furnace with zone offsets and a uniformity check during runs.
  6. [add] Survey mode: temperature uniformity surveys with many test thermocouples and pass/fail against the furnace class tolerance.
  7. [refactor] Control, simulation and record keeping shared one loop; split into modules on a fixed-tick scheduler that can be replayed deterministically in tests.
  8. [support] Import recipes from the old controller's text export, with a diff report for anything that cannot be translated.
  9. [remove] Remove "auto-extend soak on deviation", which hides process failures. A deviation now holds the run and flags it for the engineer.
  10. [support] Calibration and survey register with due dates; runs are refused on overdue instruments, with an override that needs a recorded reason.
- **Feasibility / risks:** No hardware: the furnace is simulated. The aerospace pyrometry standard (AMS2750) is paid, so tolerances and classes are generic and set by the persona.
- **Closest OSS:** The search found only commercial survey and recipe software (instrument vendors) and no open-source recipe controller with a pyrometry register. General PLC or OpenPLC setups are lower-level.
- **Size:** M.
---

### E. Energy and utilities

### 22. switchdrill — switching schedule editor and training simulator
- **Pitch:** Write switching schedules for a medium-voltage distribution network step by step. Each step is simulated (what is energised, which customers are off, whether a safety rule is broken), and new control engineers are trained on scored fault scenarios.
- **Persona:** Senior control engineer at a regional electricity distributor who trains new control-room staff. Trainees practise on paper copies of the network diagram, and mistakes surface only when an instructor reads the schedule.
- **Stack / type:** Python 3.12, pytest; Textual for the TUI from session 4. Simulation / training tool.
- **Data:** Network models in a small text format. **Real:** IEEE PES distribution test feeders (published free by the IEEE PES test feeder working group; check the terms) converted into exercises. Synthetic scenarios. Graphs + text.
- **Arc:**
  1. [add] Network description (sources, busbars, breakers, switches, earth switches, loads); energisation by graph traversal from sources.
  2. [add] Schedule language (open, close, earth, prove dead); step-by-step simulation listing energised sections and customers off supply.
  3. [add] Safety rules: earthing live equipment, breaking load on a disconnector, paralleling different sources, leaving customers off longer than necessary.
  4. [add] TUI: text single-line view, step forward and back through a schedule.
  5. [add] Training mode: fault scenarios (isolate a faulted section, restore everyone else) with scoring against the instructor's model answer.
  6. [fix] Meshed sections fed from the same busbar were wrongly flagged as paralleling; track source identity rather than counting connections.
  7. [refactor] Full topology recompute per step becomes incremental union-find updates; the rules engine moves out of the simulator.
  8. [support] Import the public IEEE test feeders as training networks, with a mapping report for unsupported elements.
  9. [fix] Customer minutes lost double-counted loads on a section switched twice in one schedule; fix the accounting and add fixtures.
  10. [remove] Remove the "auto-generate schedule" planner added in session 6. Instructors want trainees to write schedules; the validator stays.
- **Feasibility / risks:** Must be framed as training and desk-checking, not operational switching. Pure software; easy to check by replaying schedules.
- **Closest OSS:** OpenDSS and HELICS are open-source grid simulators, not switching trainers; commercial dispatcher training simulators exist (ETAP switching sequence management and others). The search found no open-source switching-schedule trainer.
- **Size:** M.
### 23. sunspec-commission — inverter Modbus commissioning tool
- **Pitch:** Scan a solar inverter or meter over Modbus TCP, discover its SunSpec models, check the settings against the site's commissioning sheet, and write a signed-off report. A built-in device simulator is used for tests.
- **Persona:** Commissioning engineer at a solar operations-and-maintenance contractor that handles 80 commercial rooftop sites with mixed inverter brands. Commissioning is a laptop, a vendor tool per brand, and a paper checklist.
- **Stack / type:** TypeScript 5.6 / Node 22, node:test; a hand-written Modbus TCP client and server (no HTTP). Embedded/device tooling + CLI.
- **Data:** **Real:** SunSpec information model definitions (JSON, published free on GitHub; I believe Apache-2.0, check). Synthetic device personalities for the simulator. Binary protocol + tabular.
- **Arc:**
  1. [add] Modbus TCP client (read holding registers, write multiple registers) and a simulator serving a register map.
  2. [add] SunSpec discovery: find the base address and walk the model chain; decode points with scale factors.
  3. [add] Commissioning sheet (YAML) of expected settings; compare and produce a pass/fail report.
  4. [add] Guarded writes: set a value, read it back, log before and after.
  5. [fix] Scale factor registers that are "not implemented" (0x8000) were applied as −32768; handle sentinel values for every type.
  6. [support] Repeating groups and newer model versions; two simulated brand personalities with quirks.
  7. [support] A third brand with a non-SunSpec register map, described by a mapping file.
  8. [remove] Remove the "write all settings from sheet" bulk mode after a near-miss; writes now go one at a time with confirmation.
  9. [optimise] Scanning 40 inverters on a site: concurrent connections with per-device rate limits and retry.
  10. [support] Modbus RTU over a serial line (tested via a pseudo-terminal pair), same decoder.
- **Feasibility / risks:** Simulator-based, so no hardware is needed. Pseudo-terminals work headless.
- **Closest OSS:** pysunspec2 (Python), the Rust `sunspec` crates, jdblair/sunspec (C test tool). Libraries exist; a commissioning workflow with sheets, guarded writes and reports does not, as far as the search showed.
- **Size:** M.

### 24. meterVEE — interval meter data validation, estimation and editing
- **Pitch:** Validate interval meter reads, estimate gaps and failed intervals with auditable methods, and publish a clean version while keeping every original.
- **Persona:** Meter data analyst at a small electricity retailer serving commercial customers. The distributor's meter data files have gaps and spikes, billing disputes go back months, and nothing records which value was estimated how.
- **Stack / type:** Go 1.23, go test; SQLite. Data pipeline.
- **Data:** NEM12 interval files (format spec public from the Australian market operator) generated synthetically from realistic load shapes, with injected faults. Time series + text.
- **Arc:**
  1. [add] NEM12 parser (100/200/300/400/500/900 records); interval series per meter and channel with quality flags.
  2. [add] Validation rules: gaps, zero runs, spikes vs a rolling profile, register-vs-interval sum check.
  3. [add] Estimation: like-day substitution, linear for short gaps, scaled to a register read when available.
  4. [add] Versioning: originals kept, every estimate is a new version with method and reason.
  5. [fix] DST transitions in the market's local time produced 46- and 50-interval days for some meters; the spec says market time has no DST, so fix the time model.
  6. [support] NEM13 (accumulation reads) and a second interval length (5-minute).
  7. [refactor] Rules hard-coded in the validator become a configurable rule set with per-customer overrides.
  8. [optimise] 20k meters × 3 years of 30-minute data: chunked processing, columnar storage of values.
  9. [refactor] Validation rules and estimation methods become plug-in modules, and the original monolithic validator is retired.
  10. [support] Dispute export: for one meter and period, all versions side by side with reasons.
- **Feasibility / risks:** Spec is public; data is synthetic but shaped. Feasible.
- **Closest OSS:** nemreader (Python) and nem12reader (npm) parse files; the search found no open-source VEE engine.
- **Size:** M.

### 25. faultrep — COMTRADE fault record reporter
- **Pitch:** Read disturbance recordings from protective relays (COMTRADE), detect the fault, classify its type, measure relay and breaker operate times, and write a one-page fault report.
- **Persona:** Protection engineer at a regional distribution utility. After each feeder trip he opens recordings in a vendor viewer and types the numbers into a report template by hand.
- **Stack / type:** C11, CMake + CTest. CLI.
- **Data:** Synthetic COMTRADE files (CFG + DAT, ASCII and binary) generated from simulated three-phase faults with noise, DC offset and CT saturation. Binary + text + signal.
- **Arc:**
  1. [add] CFG parser (1999 revision) and ASCII DAT reader; channel scaling (a·x+b, primary/secondary).
  2. [support] Binary DAT (16-bit) and 2013 binary32/float32 variants.
  3. [add] Phasor estimation (one-cycle DFT) per channel; RMS and phase over time.
  4. [add] Fault inception detection and fault type classification (AG, BC, BCG, ABC...).
  5. [add] Digital channels: trip, breaker status; operate times from inception.
  6. [fix] Recordings with variable sample rates (several rate sections in CFG) produced wrong timestamps; fix the time base.
  7. [refactor] Signal code tangled with file parsing; a separate library with a clean channel API and a CLI on top.
  8. [remove] Drop the SVG plot output (hard to maintain in C); emit CSV for plotting elsewhere.
  9. [fix] Fault inception detection triggered on transformer inrush; add a second-harmonic check and fixtures.
  10. [support] COMTRADE CFF single-file format (2013) and the old 1991 CFG quirks.
- **Feasibility / risks:** The IEEE standard is paid, but the format is widely documented and the OSS parsers show the structure; fixtures are synthetic. The DSP is modest.
- **Closest OSS:** python-comtrade, Gemstone COMTRADE (C#), the Rust `comtrade` crate. Parsers exist; the fault analysis and report is the difference.
- **Size:** M.

### 26. dxf2assets — gas network drawings to asset records
- **Pitch:** Convert decades of DXF network drawings into a clean asset register (pipes, valves, regulators) with geometry, attributes from block attributes, and topology checks.
- **Persona:** GIS data migration engineer at a small gas distribution utility. Thirty years of CAD drawings follow four different layer conventions, and the regulator wants a connected network model.
- **Stack / type:** C# 12 / .NET 8, xUnit; netDxf (MIT) or a hand-written DXF reader; NetTopologySuite. Data pipeline / converter.
- **Data:** Synthetic DXF drawings generated in four "decade" styles (layer names, block definitions, attribute tags); the DXF reference is freely published. Geospatial + text.
- **Arc:**
  1. [add] Read DXF entities (LINE, LWPOLYLINE, INSERT with ATTRIBs); map layers to asset classes via a mapping file.
  2. [add] Asset register output (GeoJSON + CSV) with material, diameter, install year from attributes.
  3. [add] Topology: snap endpoints within tolerance, build the network graph, report dangles and unconnected valves.
  4. [support] Second and third layer conventions; a convention detector per drawing.
  5. [fix] Blocks inserted with negative X scale (mirrored) placed attributes wrongly; fix the transform and add fixtures.
  6. [refactor] Convention handling became a pile of special cases; restructure into convention profiles with rules plus tests.
  7. [remove] Drop the convention-4 importer: a contractor redrew that decade's sheets, and they are re-imported from the new set.
  8. [remove] Drop automatic "gap closing" over 2 m; it invented connections. Gaps now go to a review list.
  9. [optimise] 4000 drawings: parallel per-sheet conversion, then a global topology pass with a spatial index.
  10. [support] Coordinate system change (a local grid to a national grid) with a datum transformation table.
- **Feasibility / risks:** DXF generation is part of the build. NetTopologySuite is available via NuGet.
- **Closest OSS:** GDAL/ogr2ogr and ezdxf read DXF; FME is commercial. The difference is convention profiles, attribute mapping and network topology QA for a migration.
- **Size:** M.

---

### F. Telecom and networking

### 27. kpiforge — RAN performance counter KPI compiler
- **Pitch:** Parse 3GPP performance-measurement XML files from radio network equipment and compute KPIs from a formula language, with vendor counter mappings and per-cell reports.
- **Persona:** RAN performance engineer at a small regional mobile operator (LTE plus a growing NR layer). KPI formulas live in a vendor tool the operator is leaving, and nobody is sure the formulas match the old dashboards.
- **Stack / type:** Python 3.12, pytest; lxml. Compiler/DSL + pipeline.
- **Data:** Synthetic PM files following the measurement XML format in 3GPP TS 32.435 (specs are free from 3GPP/ETSI); realistic counter names, 15-minute granularity, two vendor naming schemes. Text/XML + time series.
- **Arc:**
  1. [add] Parse measCollec files (measInfo, measTypes, measValues per object); a long-format counter table.
  2. [add] KPI formula language: arithmetic, safe division, sums over counter families, time aggregation.
  3. [add] Compile formulas to vectorised evaluation; per-cell, per-site and network KPIs (accessibility, retainability, throughput).
  4. [add] Vendor mapping: one KPI definition, counters mapped per vendor.
  5. [fix] Cells with a missing ROP (reporting period) got zero-filled and skewed daily KPIs; distinguish missing from zero.
  6. [support] Second vendor's file flavour (the positional `p` attribute mapping vs named types); suspect-flag handling.
  7. [refactor] The formula evaluator was eval-on-strings; replace with a real parser + typed AST + evaluator, and type-check formulas against the counter dictionary.
  8. [optimise] 10k cells × 96 ROPs/day × 30 days: streaming parse and partitioned Parquet output.
  9. [refactor] The output layer is rewritten: one tidy KPI table with views, instead of a script per report.
  10. [support] Formula version history: the KPI definition changes on a date, and reports recompute per definition period.
- **Feasibility / risks:** No real operator data, but the spec gives exact structure. Feasible.
- **Closest OSS:** The search found no open-source TS 32.435 parser or KPI tool (only forum questions and vendor docs).
- **Size:** M.

### 28. splicebook — fibre splice records with offline field edits and merge
- **Pitch:** Keep fibre outside-plant records (cables, closures, trays, splices, circuits) as plain text files. Field crews edit closures offline in a terminal editor, the office merges their changesets with conflict detection, and any circuit can be traced end to end.
- **Persona:** Outside-plant records engineer at a rural fibre co-operative with three splicing crews. Splice records come back as photos and spreadsheets, often weeks late, and two crews have recorded the same closure differently.
- **Stack / type:** Go 1.23, go test; Bubble Tea for the TUI from session 3. TUI editor with sync/merge of its own files.
- **Data:** Synthetic network of feeder and distribution cables, closures and drops. The fibre colour sequence follows the published TIA-598 order. Graphs + text + geospatial (closure locations).
- **Arc:**
  1. [add] Model and text format per closure; validate fibre counts, tube and colour codes, and one splice per fibre end.
  2. [add] Circuit trace from the exchange port to the customer through every splice; loss-budget estimate.
  3. [add] TUI closure editor: tray grid, splice by tube and colour, notes.
  4. [add] Changesets: a crew exports its edits on a USB stick or by file copy; the office merges them and lists conflicts (the same fibre spliced differently).
  5. [fix] A merge accepted two splices on one fibre end; enforce invariants at merge time and add a three-way merge test suite.
  6. [refactor] Storage moves from one big JSON file to one diff-friendly text file per closure, with a migration of the existing records.
  7. [support] Import the co-op's legacy spreadsheet splice sheets, with a report of rows that do not add up.
  8. [support] Ribbon cables (12-fibre ribbons, mass fusion splices) in the model and the editor.
  9. [optimise] Tracing across 30k fibres and 2,000 closures is instant, using an index rebuilt incrementally after merges.
  10. [support] Export closure locations and routes as GeoJSON/KML files for the GIS team, plus a per-closure text splice sheet for crews.
- **Feasibility / risks:** File-based and fully testable. The merge semantics need careful design, which is the core of the product.
- **Closest OSS:** netbox-osp (a NetBox plugin with web UI; deployment unclear) and commercial OSP tools. This idea is offline, file-based, has a field-edit merge workflow and a TUI.
- **Size:** M.
### 29. ipdrift — IP address management drift reconciler
- **Pitch:** Reconcile what the network actually uses (DHCP leases, ARP/neighbour tables, DNS zones, switch MAC tables) against the documented address plan, and report drift per subnet.
- **Persona:** Network engineer at a hospital group with 6 sites. The address plan lives in a spreadsheet and an old IPAM, devices appear and disappear, and a duplicate IP took down an infusion-pump server last year.
- **Stack / type:** Rust stable, cargo test. CLI.
- **Data:** Synthetic exports in real formats: ISC Kea lease CSV, ISC dhcpd leases file, BIND zone files, `ip neigh` output, a switch `show mac address-table` text dump. Text + tabular + graphs (subnet tree).
- **Arc:**
  1. [add] Address plan import (subnets, ranges, reservations); Kea lease CSV parse; used vs planned per subnet.
  2. [support] dhcpd.leases format and BIND zone files (A/AAAA/PTR).
  3. [add] Drift report: undocumented hosts, stale reservations, DNS without a lease, PTR/A mismatches.
  4. [add] MAC correlation: ARP and switch tables give port location per MAC.
  5. [fix] IPv6 addresses compared as strings missed equivalent forms; canonicalise with a property test.
  6. [refactor] Every source was parsed into its own struct; build a common observation model with source and time.
  7. [add] History: snapshots over time; first-seen/last-seen per address.
  8. [support] Read Kea's newer lease file layout and the Windows DHCP server's CSV export.
  9. [remove] Drop the live SNMP polling prototype (needs devices, flaky); stay file-based.
  10. [support] Export a corrected plan in the old IPAM's CSV import format with a dry-run diff.
- **Feasibility / risks:** All file-based. Feasible.
- **Closest OSS:** NetBox, phpIPAM (IPAM systems with web UIs), netbox-sync/Nautobot SSoT (syncing into an IPAM). The difference is an offline, file-based drift reconciler with no server.
- **Size:** M.

### 30. linkpath — licensed microwave link path checker
- **Pitch:** For a planned point-to-point microwave link, build the terrain profile, check Fresnel-zone clearance with earth curvature, and screen it against existing licensed links nearby for frequency conflicts.
- **Persona:** RF engineer at a rural wireless internet provider that is adding licensed 11/18 GHz backhaul. Each path study is done in a free desktop tool, and the licence-database check is done by hand.
- **Stack / type:** Rust stable, cargo test. CLI.
- **Data:** **Real:** SRTM 1-arc-second elevation tiles (public domain; ~25 MB per tile, so pick 2–4 tiles) and FCC ULS microwave licence data (public; the full weekly files are large, so extract one region's records once as a fixture). Geospatial + tabular.
- **Arc:**
  1. [add] Read SRTM HGT tiles; elevation at a point with bilinear interpolation; profile between two points.
  2. [add] Clearance: k-factor earth bulge, first Fresnel zone at frequency, antenna heights; report the worst obstruction.
  3. [add] Minimum antenna heights to reach a clearance criterion (e.g. 60% F1 at k=4/3).
  4. [add] Import ULS link records (paths, frequencies, coordinates) for the region; nearby links within a radius.
  5. [fix] Profiles crossing tile boundaries used the wrong tile at the seam; fix tile selection and add a seam fixture.
  6. [add] Frequency screening: co-channel and adjacent-channel links with paths that point toward the planned link.
  7. [refactor] Geodesy helpers duplicated; a geodesy module with great-circle, bearing and intermediate points tested against known values.
  8. [optimise] Screening a whole county of links: spatial index on link midpoints and paths.
  9. [optimise] Cache profile sampling per tile, so re-screening a 300-link plan takes seconds.
  10. [support] Licence data refresh: diff two ULS extracts and re-screen only affected planned links.
- **Feasibility / risks:** Data sizes need curation. The product is a screening aid; it must not claim to be a formal coordination study.
- **Closest OSS:** SPLAT! (terrain and Fresnel analysis; licence restricts closed-source reuse), rfl, Radio Mobile (freeware). The search found nothing that combines path profiles with licence-database screening.
- **Size:** M.

### 31. chanplan — underground mine radio channel planner
- **Pitch:** Plan channels for a private LTE network in an underground mine. Model propagation along tunnels, build the interference graph, assign channels with the fewest changes when a new drive opens, and calibrate the model from walk-test logs.
- **Persona:** Communications engineer at an underground metal mine. The tunnel network grows every month, and each new cell has been planned by trial and error with handheld scanners.
- **Stack / type:** C++20, CMake + CTest, doctest. Planner/optimiser CLI with plan versions.
- **Data:** Synthetic tunnel networks (polyline graphs with levels and ramps), cell sites, and synthetic walk-test logs (RSRP along a route). Graphs + geospatial + tabular.
- **Arc:**
  1. [add] Tunnel network file and cell sites; path loss along tunnels using a simple distance-plus-bends model.
  2. [add] Interference graph between cells from predicted overlap above a threshold.
  3. [add] Channel assignment by DSatur colouring over the available channels; conflict report.
  4. [add] Plan versions and what-if: a new drive or a moved cell, re-planned with the fewest channel changes.
  5. [refactor] The propagation model goes behind an interface, so a second, measurement-calibrated model can be added.
  6. [fix] Loss at tunnel bends and junctions was undercounted, so plans were too optimistic; add a bend-loss term fitted to measurements.
  7. [optimise] Tabu search improves minimum reuse distance; 500 cells planned in under 5 seconds.
  8. [remove] Drop the 3D rock-attenuation option: no data supports it and it slowed every run.
  9. [remove] Drop 2.4 GHz Wi-Fi planning; the mine moved fully to private LTE. Old plans are converted and the Wi-Fi channel sets are removed.
  10. [support] Import walk-test CSV logs and calibrate model parameters per tunnel class.
- **Feasibility / risks:** The tunnel propagation model is simplified and calibrated, not physical. Graph colouring and local search are well understood.
- **Closest OSS:** The search found patents and vendor tools only, no open-source channel planner for private LTE. General graph-colouring libraries exist.
- **Size:** M.
### 32. relayd — store-and-forward telemetry relay for constrained links
- **Pitch:** A daemon at remote sites that accepts telemetry over a simple framed TCP protocol, buffers to disk, and forwards over an intermittent, metered satellite link with priorities, deduplication and byte budgets.
- **Persona:** SCADA telecom engineer at a pipeline operator with 40 remote valve and compressor sites on VSAT. When the link drops, data is lost. When it returns, the backlog saturates the link and alarms arrive behind hours of trend data.
- **Stack / type:** Elixir 1.17 / OTP 27, ExUnit. Daemon (TCP, non-HTTP).
- **Data:** Synthetic telemetry generators (alarms, events, trend samples) and a link simulator process that drops, delays and caps throughput. Binary framing + time series.
- **Arc:**
  1. [add] Framed TCP ingest (length-prefixed records with site, priority, timestamp); acknowledgements.
  2. [add] Disk-backed queue per priority; survives restart; forwarder to an upstream relay.
  3. [add] Link simulator; forwarding with ack/retry and an in-flight window.
  4. [add] Priority scheduling: alarms first, then events, then trend data; starvation limits.
  5. [fix] After a long outage, duplicate records were forwarded because acks were lost on reconnect; idempotent sequence numbers and an upstream dedupe window.
  6. [add] Daily byte budget per site; trend data downsampled when the budget is short.
  7. [refactor] One GenServer did everything; restructure into a supervision tree (ingest, store, scheduler, link) with clear restart semantics.
  8. [optimise] 40 sites × a week-long outage backlog: segment files and batch compaction; replay time measured.
  9. [fix] Sites without working time sync sent records that sorted wrongly upstream; carry a monotonic sequence plus receive time.
  10. [support] Protocol v2 with a schema version field; v1 sites keep working during a staged upgrade.
- **Feasibility / risks:** Elixir and OTP install from packages; all testable on localhost. Good fit for the language.
- **Closest OSS:** Fluent Bit and Vector have disk buffering; MQTT brokers with persistence. Those are general log/telemetry shippers; this is a purpose-built relay with priority classes, byte budgets and downsampling under backlog.
- **Size:** M.

---

### G. Healthcare data (non-clinical-decision)

### 33. blockplan — operating theatre block-time planner
- **Pitch:** Plan which surgical service gets which theatre sessions each week. Track real block utilisation and released time, and try reallocations as saved what-if plans before the quarterly theatre meeting.
- **Persona:** Perioperative services analyst at a 14-theatre district hospital. Block allocation is a spreadsheet that has not been rebalanced in three years, and every service claims it is the busiest.
- **Stack / type:** Java 21, Gradle, JUnit 5; Lanterna TUI. TUI planner with saved plan versions.
- **Data:** Synthetic case history (scheduled/actual start and end, service, theatre, turnover) and session templates. Scheduling data only; no patient data, no clinical content. Tabular + time series.
- **Arc:**
  1. [add] Theatres, sessions, services and the block template; case history import; utilisation per block.
  2. [add] Release rules (e.g. unused time released 72 hours ahead) and accounting for released time picked up by other services.
  3. [add] TUI week grid: edit allocations and see utilisation per block.
  4. [add] What-if: reallocate blocks and project utilisation from historical demand.
  5. [refactor] Utilisation was computed separately in the TUI and in reports; one metrics module with documented definitions (raw vs adjusted utilisation).
  6. [fix] Turnover time counted as idle time, so some services looked under-used; add per-specialty turnover allowances.
  7. [add] Quarterly plan versions; diff between versions with hours gained or lost per service.
  8. [remove] Surgeon-level blocks go away (the hospital moved to service-level blocks); history is migrated to the service level.
  9. [support] Read the theatre system's new export format alongside the old one.
  10. [add] Suggested allocation from a small integer program, honouring blocks the persona locks.
- **Feasibility / risks:** Scheduling data only, so no clinical decisions. Feasible.
- **Closest OSS:** The search found commercial products, a free Excel tool and academic models, but no open-source block planner.
- **Size:** M.
### 34. trayflow — sterile services tray turnaround scheduler
- **Pitch:** From tomorrow's theatre lists, work out which instrument trays are needed when. Plan washer and steriliser loads to meet start times from the live tray state, and re-plan when a steriliser goes down.
- **Persona:** Decontamination services engineer (technical lead) at a central sterile services unit supplying three hospitals. Shortfalls are discovered at 7 a.m., and loads are planned by whoever is on shift.
- **Stack / type:** Go 1.23, go test. Scheduler CLI with saved state and what-if runs.
- **Data:** Synthetic tray catalogue, procedure-to-tray mappings, theatre lists, machine capacities and cycle times. Tabular + time series.
- **Arc:**
  1. [add] Tray catalogue and inventory, procedure-to-tray mapping, demand from tomorrow's lists.
  2. [add] Process model: decontamination → wash → inspect and pack → sterilise → cool → transport, with capacity per machine.
  3. [add] Scheduler: assign trays to loads so they are ready for theatre start times; shortfall report.
  4. [add] Saved state: the plan continues from the current tray-status file.
  5. [add] What-if: a steriliser out of service, an extra list, a late return; compare plans.
  6. [fix] Cooling time was ignored for heavy orthopaedic trays, so trays were issued warm; add per-tray cooling rules.
  7. [refactor] Hard-coded passes per stage become one event-driven simulation core shared by planning and what-if.
  8. [optimise] Three hospitals with 1,500 trays a day are planned in under 2 seconds.
  9. [support] Loan sets from suppliers with arrival windows and extra inspection time.
  10. [remove] Drop staff allocation (the roster system handles it); keep per-shift capacity as an input.
- **Feasibility / risks:** Operational logistics only. Fully synthetic and testable.
- **Closest OSS:** The search found only commercial tray-tracking systems and no open-source sterile-services scheduler.
- **Size:** M.
### 35. analyzerlink — laboratory instrument middleware (ASTM)
- **Pitch:** A daemon that talks to lab analysers over the ASTM E1381/E1394 low-level and record protocols, applies rerun and autoverification-hold rules, and hands results to the LIS as files, with a full audit trail.
- **Persona:** Lab informatics engineer at a private pathology lab with 12 analysers. The middleware vendor is being dropped, and two older chemistry analysers only speak ASTM over serial.
- **Stack / type:** TypeScript 5.6 / Node 22, node:test; serial via a pseudo-terminal in tests. Daemon (TCP/serial, non-HTTP).
- **Data:** Synthetic analyser simulators (part of the tests) sending H/P/O/R/C/L records; result and order files. Text protocol + tabular.
- **Arc:**
  1. [add] ASTM E1381 low-level: ENQ/ACK/NAK/EOT, frames with checksums and frame numbers, over TCP.
  2. [add] E1394 record parsing (header, patient, order, result, comment, terminator); results to an outbox file.
  3. [add] Host query: the analyser asks for orders; the middleware answers from an order file.
  4. [add] Rules: hold results outside a range for review, flag reruns, dilution handling. These are holds for human review, not clinical decisions.
  5. [fix] Messages longer than 240 characters split across frames were reassembled wrongly at the ETB/ETX boundary; fix and add fuzz tests.
  6. [support] Serial transport (a pty pair in tests) with the same protocol stack.
  7. [refactor] One state machine per analyser type with copy-paste; a shared protocol engine with per-analyser dialect configs.
  8. [remove] Drop the auto-release of "normal" results added in session 4 after a review: all releases go through the LIS.
  9. [fix] One analyser resent a result after a NAK with a different frame number; add a per-dialect retransmit rule and tests.
  10. [support] Audit and restart: replay unacknowledged results after a crash, with a per-sample history query in the CLI.
- **Feasibility / risks:** Must be framed as transport and workflow, not clinical judgement. Protocol specs are paid (CLSI), but the record and framing structure is widely documented.
- **Closest OSS:** UniversaLIS (C#, ASTM-to-database bridge), senaite.lis2a (import only, no transport), small Python libraries. The difference is middleware rules, host query and a durable outbox. Moderate overlap.
- **Size:** M.

---

### H. Legal, compliance, public sector

### 36. cfrwatch — regulation text change tracker
- **Pitch:** Keep a local versioned mirror of selected CFR parts from official bulk XML, produce section-level redlines between dates, and map changes to the company's tagged obligations.
- **Persona:** Regulatory affairs engineer at a medical-device maker. She tracks about 12 CFR parts and today finds out about changes from newsletters. Each change has to be mapped to internal procedures.
- **Stack / type:** Go 1.23, go test. CLI.
- **Data:** **Real:** eCFR / govinfo bulk XML for chosen titles (public domain; downloaded once as fixtures, not scraped by the product). Text/XML + graphs (cross-references).
- **Arc:**
  1. [add] Parse the eCFR XML hierarchy (title/part/subpart/section/paragraph) into a normalised tree.
  2. [add] Store versions by date; section-level diff with word-level redline output (text).
  3. [add] Obligation tags: the persona tags paragraphs to internal procedure IDs; the change report lists affected procedures.
  4. [add] Cross-reference graph: "see §820.30" references resolved; changes ripple to referencing sections.
  5. [fix] Paragraph renumbering made whole sections look rewritten; align paragraphs by content similarity before diffing.
  6. [support] An older annual-edition XML (different schema) for history before the eCFR versions.
  7. [refactor] The diff engine and the XML model were coupled; a text-tree diff library separate from CFR specifics.
  8. [remove] Drop the "summary in plain English" heuristic (poor quality); keep factual redlines only.
  9. [support] Store migration: per-version XML copies become a content-addressed section store, with two years of history converted.
  10. [support] Tag migration: when a section moves, carry obligation tags to the new location with a review list.
- **Feasibility / risks:** Data is public and moderate. No network use by the product.
- **Closest OSS:** The eCFR site itself offers point-in-time comparison (web), and there are various scrapers/clients. The difference is offline versioning plus obligation tagging and change impact.
- **Size:** M.

### 37. pactd — contract obligations daemon with a query language
- **Pitch:** A local daemon that watches a folder of structured contract records, computes every notice, renewal and review deadline (with business-day and holiday rules), answers questions in its own query language, and drops reminders into files and the local mail spool.
- **Persona:** Legal operations engineer at an engineering consultancy with about 900 client and supplier contracts. Auto-renewals have been missed twice, and today the "contract register" is a shared spreadsheet.
- **Stack / type:** Python 3.12, pytest; watchfiles. Daemon with its own query language (no HTTP).
- **Data:** Synthetic contract records (YAML per contract, amendments as separate files) and holiday calendars for three jurisdictions. Text + tabular.
- **Arc:**
  1. [add] Contract record format and validation; deadline calculation for notice periods (calendar vs business days, end-of-month rules).
  2. [add] Query language: `due within 60d where counterparty.kind = supplier and auto_renew`, with sorting and grouping.
  3. [add] Daemon: watch the folder, recompute deadlines, write reminder files and hand mail to local sendmail.
  4. [add] Amendments: later documents override clauses from an effective date, with full history.
  5. [fix] Business-day notice periods ignored the governing jurisdiction's holidays; add per-contract holiday calendars and tests.
  6. [refactor] The query evaluator was an `eval` hack; replace it with a parser, AST, simple planner and readable errors.
  7. [optimise] Recompute only the changed files and index deadlines by date; queries over 900 contracts and 5,000 amendments return instantly.
  8. [remove] Drop free-text clause search (poor results; people use grep); keep structured fields only.
  9. [support] Schema v2 (obligations as a list, with an owner each), plus a migration tool for every record.
  10. [support] Export each owner's obligations as ICS calendar files.
- **Feasibility / risks:** Feasible and testable. Records are entered by people, so no document understanding is attempted.
- **Closest OSS:** Contract lifecycle management systems (web-based, mostly commercial). Not web-checked; I am not aware of a local daemon with a deadline query language.
- **Size:** S–M.
### 38. retainrule — records retention schedule engine
- **Pitch:** Encode a public body's records retention schedule as rules, classify file-share and email-export metadata against it, apply legal holds, and produce disposal lists with approvals.
- **Persona:** Records and information manager (technical, ex-sysadmin) at a mid-size city council. Storage keeps growing because nothing is ever deleted, and the auditors want evidence of lawful disposal.
- **Stack / type:** C# 12 / .NET 8, xUnit. Compiler/DSL (rules) + CLI.
- **Data:** Synthetic file-share listings (path, owner, dates, extension, size) and email export metadata; the retention schedule modelled on publicly published local-government schedules. Tabular + text.
- **Arc:**
  1. [add] Rule language: record class, trigger (created, closed, last modified, event date), retention period, action.
  2. [add] Classifier: path patterns and metadata to record classes; unclassified report.
  3. [add] Disposal list per month with reasons; approvals recorded.
  4. [add] Legal holds: by class, path or custodian; holds override disposal with a hold report.
  5. [fix] "Closed + 6 years" on folders with no closure date was computed from creation; missing triggers now block disposal.
  6. [refactor] The classifier and rule evaluation were intertwined; compile rules to a decision table and evaluate separately with explain output.
  7. [support] Schedule revision: a new version of the schedule takes effect, with transitional rules for records already in progress.
  8. [remove] Remove the "delete files directly" action (too dangerous); output disposal manifests for the storage team instead.
  9. [remove] Remove the email-export classifier; email moves to a separate archive with its own retention, and existing classifications are exported to it.
  10. [support] Certificate of destruction export and an import of the storage team's confirmation, closing the loop.
- **Feasibility / risks:** All synthetic. Feasible.
- **Closest OSS:** Enterprise content management systems with records modules (e.g. Alfresco's records management, open-source edition status unclear to me). No standalone rules-over-metadata tool that I know of.
- **Size:** M.

### 39. spendpub — council spending transparency publisher
- **Pitch:** Turn a council's ledger extract into the monthly "spend over £500" open data file: apply the publication rules, redact personal data, classify, validate, and handle corrections to past months.
- **Persona:** Finance systems analyst at an English district council. Publication is a manual Excel process, and last year a sole trader's name and home address were published by mistake.
- **Stack / type:** Python 3.12, pytest. Data pipeline.
- **Data:** **Real:** published council spend CSVs (Open Government Licence; verify per council) as the target shape and as realistic value distributions; synthetic ledger extracts. Tabular.
- **Arc:**
  1. [add] Ledger extract → publication schema; threshold and VAT handling; CSV out.
  2. [add] Redaction: sole traders and individuals (by supplier type flags and patterns), with "REDACTED PERSONAL DATA" and a redaction log.
  3. [add] Expense type and service area classification via mapping tables.
  4. [add] Validation report: totals reconcile to the ledger, no future dates, supplier IDs consistent.
  5. [fix] Credit notes were dropped by the threshold filter, so totals didn't reconcile; fix the netting rule and test.
  6. [support] Corrections: republish a past month with a change log, keeping old versions.
  7. [refactor] Rules spread across functions; a declarative publication profile per council (thresholds, columns, redaction policy).
  8. [remove] Drop the "merchant category from card transactions" feature; card data now goes to a separate publication.
  9. [fix] Supplier IDs reused after a ledger migration merged two suppliers in published history; add a supplier mapping by period.
  10. [support] A second council (shared-service arrangement) with a different ledger export and column naming.
- **Feasibility / risks:** Real public files exist widely. Feasible.
- **Closest OSS:** I know of none specific; general data-cleaning tools exist. Councils use their finance system plus spreadsheets.
- **Size:** S–M.

---

### I. Media and broadcast

### 40. playlog-royalty — radio music log royalty reporter
- **Pitch:** Turn a radio group's playout logs into the quarterly music-use reports that rights organisations ask for: matched recordings, play durations, census vs sample reporting.
- **Persona:** Broadcast systems engineer at a group of four regional radio stations. Each station's playout system exports logs differently, track metadata is messy, and the rights reports are assembled by hand each quarter.
- **Stack / type:** TypeScript 5.6 / Node 22, node:test; better-sqlite3. Data pipeline.
- **Data:** **Real:** MusicBrainz data (core data CC0) for a few thousand recordings as a reference catalogue (the full dump is large, so extract a subset once). Synthetic playout logs in three formats with realistic errors (truncated titles, "feat." variations, live edits). Text + tabular.
- **Arc:**
  1. [add] Parse two playout log formats; play events with start, duration, cart number, title, artist.
  2. [add] Station music library import; match plays to library items by cart number.
  3. [add] Match library items to reference recordings (ISRC where present, else fuzzy title/artist/duration).
  4. [add] Quarterly report in a configured column layout; totals per recording and station.
  5. [fix] Segues logged as one long item double-counted duration; split by cue markers and add a fixture.
  6. [support] Third station's log format (fixed-width text from an older automation system).
  7. [refactor] Matching heuristics accreted in one function; a candidate generator + scorer with an explain mode.
  8. [support] A fourth station joins whose log has only cart numbers; join it through a library export.
  9. [optimise] A year of logs for four stations (~1M plays): cached normalisation and indexed matching.
  10. [support] Report format version change by one rights organisation; both versions produced during the transition.
- **Feasibility / risks:** Data curation for MusicBrainz is a one-off. Feasible.
- **Closest OSS:** Radio automation systems (e.g. Rivendell) have logs and reports; MusicBrainz tooling does matching. I know of no open-source royalty-report pipeline for playout logs.
- **Size:** M.

### 41. asrun — TV as-run reconciliation and make-goods
- **Pitch:** Reconcile what a TV channel actually aired (as-run logs) against the traffic schedule, find missed and misplaced commercials, and propose make-good slots under the advertiser's constraints.
- **Persona:** Broadcast operations engineer at a small group of regional TV channels. Master control's as-run logs and the traffic system's schedules disagree every day, and sales finds out about missed spots from angry advertisers.
- **Stack / type:** Kotlin/JVM, Gradle; Lanterna or Mordant for a terminal view. TUI + CLI.
- **Data:** Synthetic schedules and as-run logs (XML/CSV modelled on broadcast exchange formats; the actual SMPTE standard is paid, so the format is invented but realistic), with timing drift, overruns, dropped breaks. Tabular + time series.
- **Arc:**
  1. [add] Import schedule and as-run; match events by house ID and time window; aired/missed/early/late.
  2. [add] Break-level reconciliation: spots in a break reordered or truncated; duration mismatches.
  3. [add] TUI: day view of discrepancies, filter by advertiser.
  4. [add] Make-good proposals: same daypart, product-category separation, no competitor adjacency.
  5. [fix] Midnight-crossing programmes in "broadcast day" time (06:00–05:59) were reconciled against the wrong date; fix the broadcast-day model.
  6. [support] A second channel's as-run log format from different playout software.
  7. [refactor] The matching code duplicated across spot, programme and promo types; one event matcher with type policies.
  8. [remove] Remove auto-booking of make-goods into the schedule; proposals only, sales confirms.
  9. [refactor] The event model is rewritten around broadcast-day timelines, and old reconciliation files are converted.
  10. [support] Affidavit export per advertiser (proof of airing) with a stable format version.
- **Feasibility / risks:** Synthetic formats only, so realism depends on the persona's examples.
- **Closest OSS:** I know of no open-source as-run reconciliation tool; traffic systems are commercial.
- **Size:** M.

### 42. wiredesk — news wire ingest (NewsML-G2)
- **Pitch:** A daemon that watches wire-feed drop folders, parses NewsML-G2 and a legacy text wire format, tracks versions of each story, enforces embargoes and kill notices, and writes clean items for the newsroom system.
- **Persona:** Newsroom systems engineer at a regional newspaper group. Three wire services deliver by drop folder; an embargoed story once went live early, and kills and corrections are handled by someone noticing.
- **Stack / type:** TypeScript 5.6 / Node 22, node:test; fast-xml-parser. Daemon (folder watcher) + CLI.
- **Data:** **Real:** IPTC NewsML-G2 specification and example items (published by IPTC). Synthetic wire streams with updates, embargoes, kills and corrections; a legacy text-wire format (ANPA-1312-like, invented details). Text/XML.
- **Arc:**
  1. [add] Parse NewsML-G2 newsItem: guid, version, headline, body, subjects, embargo.
  2. [add] Story versioning: updates replace earlier versions by guid; history kept.
  3. [add] Embargo hold: items held until embargo time, released by a scheduler; a held-items listing.
  4. [add] Kills and corrections: a kill removes the item from the outbox and raises a notice file; corrections link to originals.
  5. [fix] Embargo times with timezone offsets were compared as local time; normalise to UTC and add DST fixtures.
  6. [support] The legacy text wire format with its own header block; mapped to the same model.
  7. [support] A third agency on a different NewsML-G2 version with its own subject codes; code mapping tables.
  8. [remove] Drop the photo-caption extraction attempt (photos come through a separate system).
  9. [optimise] Election night: 20k items/hour; journaled processing with batch writes and no file-watch storms.
  10. [support] Output format for a second newsroom system; deduplicate the same story from two agencies by similarity.
- **Feasibility / risks:** Feasible. No network: drop folders only.
- **Closest OSS:** IPTC's python-newsmlg2 library (document handling), Superdesk (a full newsroom web system, not wanted here). The search found no embargo-aware ingest daemon.
- **Size:** M.

---

### J. Agriculture

### 43. harvestsim — harvest logistics simulator and crew planner
- **Pitch:** Simulate harvest days (combines, chaser bins, trucks and grain receival queues) to compare fleet mixes. Plan tomorrow's crew assignments from saved state, and give dispatchers a scored practice mode.
- **Persona:** Operations planner at an agricultural contracting company running harvest crews across 40 farms. Every season they argue about whether a third truck or a second chaser bin would have saved more combine idle time.
- **Stack / type:** C# 12 / .NET 8, xUnit; Spectre.Console for tables and the practice mode. Simulation + planner.
- **Data:** Synthetic farms, field sizes, yields, distances and receival-site queue behaviour. Weather windows from a synthetic daily series (a public weather station CSV could be swapped in). Tabular + time series.
- **Arc:**
  1. [add] Discrete-event core: combines harvest at a rate and fill hoppers, chaser bins transfer, trucks cycle to the receival site and queue there.
  2. [add] Scenario files and KPIs (combine idle time, truck utilisation, tonnes per hour).
  3. [add] Batch what-ifs: compare fleet mixes over many replications; results table with confidence intervals.
  4. [add] Day planner: assign crews to farms for tomorrow, save the plan, re-plan from actual progress.
  5. [fix] Combines could unload "on the go" with no bin alongside; fix the state machine and add invariant checks.
  6. [refactor] Entity logic in one big switch becomes component-based entities with a deterministic RNG stream per entity.
  7. [optimise] 200 replications of a full season in under a minute, using parallel replications.
  8. [support] Weather and moisture windows: rain stops harvest, dew delays morning starts.
  9. [remove] Drop the animated text "map view"; nobody watched it, and it slowed every run.
  10. [add] Dispatcher practice mode: the user makes truck dispatch decisions turn by turn and is scored against the built-in heuristic.
- **Feasibility / risks:** Pure simulation. Results must be checked by invariants and known simple cases (one combine, one truck).
- **Closest OSS:** The search found academic discrete-event and agent-based models of grain transport, none released as a tool, and no open-source harvest logistics planner.
- **Size:** M.
### 44. grainsettle — grain elevator settlement
- **Pitch:** From scale tickets and grade samples, compute grain settlements for a farmer co-op: moisture shrink, drying and handling charges, quality discounts, storage, and contract application.
- **Persona:** Business systems developer at a farmer-owned grain co-op with four elevators. The settlement system is a 20-year-old program nobody can change, and discount schedules change every harvest.
- **Stack / type:** Kotlin/JVM, Gradle, kotlin.test. CLI / batch.
- **Data:** Synthetic scale tickets, grades and contracts. Official US grain standards (USDA, public) for grade factors; discount schedules invented. Tabular.
- **Arc:**
  1. [add] Scale tickets (gross/tare/net), grade samples; net bushels by commodity test weight.
  2. [add] Moisture shrink tables and drying charges; foreign material and damage discounts from a schedule.
  3. [add] Contracts: cash, forward, basis; apply delivered bushels FIFO to contracts; settlement statement.
  4. [add] Storage charges and delayed pricing (price-later) with daily accrual.
  5. [fix] Shrink was applied to already-shrunk bushels for re-graded loads; fix the order of operations and add worked examples.
  6. [support] Discount schedule versions by crop year; old settlements reproduce exactly.
  7. [refactor] Settlement arithmetic was spread across statement printing; a pure calculation module with a ledger output.
  8. [remove] Drop the "auto-apply to the best-priced contract" option (members disputed it); application order is explicit.
  9. [remove] Remove storage-charge calculation: the co-op dropped paid storage this season, and old statements still reproduce from archived versions.
  10. [support] Import tickets from the old system's fixed-width export; reconcile old vs new settlements for last season.
- **Feasibility / risks:** Pure business logic with plenty of real-world edge cases. Feasible.
- **Closest OSS:** I know of none; commodity accounting packages are commercial.
- **Size:** M.

---

### K. Science labs and environment

### 45. msqueue — mass spectrometry core run-queue scheduler
- **Pitch:** Turn sample submissions from many research groups into instrument run lists that respect method changeovers, QC and blank injection rules, calibration windows, priorities and fair share. The queue state is kept as runs complete, and new urgent batches can be tested as what-ifs.
- **Persona:** Technical manager of a university LC-MS core facility with three instruments. Run lists are built by hand each morning, and column changes and QC spacing go wrong when she is away.
- **Stack / type:** Python 3.12, pytest. Scheduler CLI with saved state.
- **Data:** Synthetic submissions, instrument configurations, method catalogue and instrument run logs. Tabular + time series.
- **Arc:**
  1. [add] Submissions, instruments and methods; FIFO run lists with a QC injection every 10 samples.
  2. [add] Changeover cost model (column, ion mode, LC method); batching to cut changes.
  3. [add] Fair share and priority: per-group share, deadlines, and an urgent-batch what-if.
  4. [add] Saved state: the queue advances as instrument logs show completed runs.
  5. [refactor] Scheduling heuristics become pluggable strategies with deterministic tie-breaking and golden tests.
  6. [support] Run lists exported in two instrument-style sequence CSV layouts (invented but realistic).
  7. [remove] Remove the per-user booking slots left over from the old open-access model (the core is now full-service); history is migrated into queue records.
  8. [fix] QC spacing reset at batch boundaries, so QC gaps doubled; count spacing per instrument.
  9. [remove] Drop email notifications; status files only.
  10. [optimise] Local search improves the plan for 2,000 queued samples in under 5 seconds.
- **Feasibility / risks:** Fully synthetic. Feasible.
- **Closest OSS:** MASTR-MS (an open-source LIMS for metabolomics) and Apache-licensed proteomics core queue tools from an academic paper. Those are LIMS and queue tracking rather than changeover-aware run-list optimisation. The overlap is moderate; I did not check how far their queue tools go.
- **Size:** M.
### 46. ratingshift — stream-gauge rating curve and shift manager
- **Pitch:** Maintain stage-discharge rating curves for a network of river gauges, apply time-varying shifts from field measurements, recompute discharge, and track provisional vs approved data.
- **Persona:** Hydrographer at a regional water authority with 45 gauging stations. Ratings and shifts live in spreadsheets, and every revised rating means recomputing months of flow by hand.
- **Stack / type:** C11, CMake + CTest; a curses TUI for reviewing shifts from session 6. TUI + CLI.
- **Data:** **Real:** USGS NWIS stage (gage height), discharge and field-measurement data for a few public sites (public domain; downloaded once as fixtures). Time series + tabular.
- **Arc:**
  1. [add] Rating tables (stage-discharge points) with log-log interpolation and offsets (gauge height of zero flow).
  2. [add] Compute discharge series from stage; compare with published discharge for a real site.
  3. [add] Field measurements vs rating: percent deviation; shifts defined at dates, interpolated over time.
  4. [add] Provisional/approved periods; approval locks a period.
  5. [fix] Shift interpolation crossed a rating change boundary; reset shift interpolation at rating changes and add a fixture.
  6. [add] TUI: review measurement deviations and the shift timeline per station.
  7. [refactor] Rating, shift and series code shared globals; separate modules with explicit time-indexed structures.
  8. [refactor] Second pass: series storage moves to an append-only file per station, so approvals are auditable.
  9. [optimise] 45 stations × 15-minute data × 20 years: recompute only from the earliest changed date.
  10. [support] Import a second agency's rating table format and export approved series in a common exchange CSV.
- **Feasibility / risks:** Real data available. Domain conventions should follow public USGS techniques documents.
- **Closest OSS:** R packages for Bayesian rating curve fitting (e.g. bdrc); commercial hydrometric systems. The search was not run for this one specifically; I believe no open-source operational shift-management tool exists, but I am not sure.
- **Size:** M.

### 47. chromqc — chromatography batch QC
- **Pitch:** Read chromatograms from a QC lab's instruments (ANDI netCDF), integrate peaks, build calibration curves, compute system suitability, and produce a batch QC report with pass/fail against method limits.
- **Persona:** QC chemist who programs, at a contract testing lab for nutritional supplements. Each batch report is assembled from the instrument software's printouts, and method limits are checked by eye.
- **Stack / type:** C++20, CMake + CTest; netCDF-C library. CLI.
- **Data:** Synthetic chromatograms (Gaussian/exponentially-modified-Gaussian peaks, baseline drift, noise) written as ANDI/AIA netCDF files (the format is netCDF with a published variable layout; the ASTM standard itself is paid). Signal + tabular.
- **Arc:**
  1. [add] Read ANDI chromatography netCDF (ordinate values, sampling interval, metadata); write CSV.
  2. [add] Peak detection and integration (baseline, start/end, area, height, retention time).
  3. [add] Peak identification by retention-time windows; calibration curves (linear, weighted) from standards; quantitation.
  4. [add] System suitability: resolution, tailing factor, plate count, %RSD of replicate injections.
  5. [fix] Tailing factor used the width at half height instead of at 5% height (pharmacopoeia definition); fix and re-baseline fixtures.
  6. [support] Sequences: bracketing standards, check standards and blanks, with sequence-level rules.
  7. [refactor] Integration parameters were global; per-method integration events (timed changes of thresholds).
  8. [optimise] Peak detection reworked into a single smoothed-derivative pass; integrating 300 injections drops from minutes to seconds.
  9. [optimise] 300 injections in a batch: parallel integration and cached calibration.
  10. [support] Method versions: limits and calibration models change by date; old batches re-report under their original method.
- **Feasibility / risks:** netCDF-C is in apt. Integration algorithms are well documented. Feasible.
- **Closest OSS:** chromConverter (R, reads ANDI), OpenChrom (Java desktop). The search found no tool that combines ANDI parsing with system suitability and batch QC.
- **Size:** M.

---

### L. Education operations

### 48. articulate — transfer credit articulation engine
- **Pitch:** Encode course-equivalency agreements between a university and its partner colleges as rules, evaluate student transcripts against them, and explain every credit decision.
- **Persona:** Registrar systems analyst at a public university that takes 3,000 transfer students a year. Equivalencies sit in a spreadsheet with 40k rows and many exceptions, and students appeal decisions nobody can explain.
- **Stack / type:** Haskell (GHC 9.6, cabal), hspec + QuickCheck. Compiler/DSL.
- **Data:** Synthetic course catalogues, agreements and transcripts. Tabular + rules text.
- **Arc:**
  1. [add] Rule language: one-to-one, many-to-one ("A + B = X"), grade minimums, credit conversions (quarter ↔ semester).
  2. [add] Evaluate a transcript: matched rules, credits awarded, unmatched courses.
  3. [add] Effective dating: agreements valid for terms; the student's term taken decides.
  4. [add] Explanations: for every awarded/denied course, the rule and facts used.
  5. [fix] Overlapping rules double-awarded credit for a course used in two combinations; add a resource-consumption model so each course is used once, and test it with QuickCheck.
  6. [support] Import the legacy spreadsheet into rules, with a report of rows that would not translate.
  7. [refactor] The evaluator was greedy; restructure as search over rule applications that maximises awarded credit, with a deterministic tie-break.
  8. [remove] Drop the "similar course title" suggestion feature (inaccurate, raised false hopes).
  9. [fix] Quarter-to-semester conversion rounded per course instead of per total, which an appeal exposed; fix it and re-evaluate stored decisions.
  10. [support] Degree-requirement mapping: show which programme requirements transferred credit satisfies (a second, smaller rule set).
- **Feasibility / risks:** Haskell toolchain install via ghcup is a little heavy but standard. Pure logic, very testable.
- **Closest OSS:** I know of no open-source articulation engine; student information systems include equivalency tables.
- **Size:** M.

---

### M. Retail / e-commerce

### 49. ossreturn — EU VAT one-stop-shop return builder
- **Pitch:** From an online shop's order and refund exports, build the quarterly EU VAT one-stop-shop return: destination country, rate category, currency conversion, and corrections to earlier quarters.
- **Persona:** Finance engineer at a mid-size online retailer (outdoor gear) shipping to all EU countries. The return is built in a spreadsheet each quarter, and a corrected return last year took a week.
- **Stack / type:** TypeScript 5.6 / Node 22, node:test; decimal.js. CLI.
- **Data:** Synthetic orders and refunds; **real:** ECB euro reference rates (free reuse with attribution) and EU VAT rates per country (published by the European Commission; check the reuse terms). Tabular.
- **Arc:**
  1. [add] Order import; destination country by delivery address; standard rate per country; return lines per country and rate.
  2. [add] Product tax categories with reduced rates per country (books, children's clothing...); a rate table with dates.
  3. [add] Currency: non-EUR sales converted at the ECB rate of the last day of the period, per the rule.
  4. [add] Refunds and credit notes in later quarters as corrections to the original period.
  5. [fix] Shipping charges were taxed at the standard rate when the order contained only reduced-rate goods; apply the follow-the-principal-supply setting and add tests.
  6. [refactor] The rate lookup and period logic were duplicated between returns and corrections; one tax-determination service.
  7. [support] Rate changes mid-quarter (a country changes its rate on a date).
  8. [remove] Drop the "estimate the threshold" calculator for small sellers (not relevant to this business).
  9. [support] Import from the second sales channel (marketplace settlement reports).
  10. [support] Export in the XML layout one member state's portal accepts for upload (file only, no web submission), alongside CSV.
- **Feasibility / risks:** VAT rules are complex; scope to the persona's goods. The tool should not claim to be tax advice.
- **Closest OSS:** VAT-rate lookup libraries and APIs exist; I know of no open-source OSS-return builder.
- **Size:** M.

---

### N. Security / devtools with a twist

### 50. blueroom — SOC investigation training simulator
- **Pitch:** An original, terminal-based training simulator. It generates a realistic month of logs for a fictional hospital network, hides scripted attack storylines in them, and lets trainee analysts investigate with a built-in query language, timed and scored.
- **Persona:** SOC lead at a regional healthcare network who trains junior analysts. Production logs cannot be used for training, and the online labs do not look like her environment.
- **Stack / type:** Rust stable, cargo test; ratatui for the TUI. Simulation / training tool with its own query language and scenario DSL.
- **Data:** Entirely generated: an asset model plus background generators for authentication, DNS, firewall and process events with daily rhythms; deterministic seeds. Time series + text.
- **Arc:**
  1. [add] Network and asset model; background log generators with daily and weekly rhythms; seeded and reproducible.
  2. [add] Query language: filters, `where`, `stats by`, time buckets over the generated store.
  3. [add] Scenario language: storyline steps (phishing click → credential use → lateral movement → data staging) injected into the stream.
  4. [add] TUI with query pane, results, notes and timed questions with scoring.
  5. [fix] Injected events had clean timestamps and no noise, so trainees spotted them instantly; add jitter and benign look-alike events.
  6. [optimise] 30 days × 2,000 hosts (about 100M events): columnar, time-partitioned storage; queries under 1 second.
  7. [refactor] Each generator wrote its own format; a common event schema with renderers to syslog-style and CEF-like raw text.
  8. [add] Instructor mode: live scenario timeline, hints, and scoring of several trainees from local result files.
  9. [remove] Remove the pre-built alert layer: it made exercises too easy, and trainees now hunt in raw data.
  10. [support] Scenario pack format v2 with versioned packs; v1 packs still load.
- **Feasibility / risks:** Generator realism is the hard part. Event volume needs care on a small box (configurable scale).
- **Closest OSS:** Commercial training platforms (SOC simulators on online learning sites), a browser-based open-source forensics simulator, and log generators like flog. The search found nothing offline and terminal-based with a scenario DSL and query language.
- **Size:** M–L.
---

## 4. Risky / might drop

Still risky from v1:
- **12 cobmig (Zig):** Zig is not yet at 1.0, so the toolchain may change between sessions. The idea is also close to Cobrix, JRecord and pycobol2csv. Fallback: C or Go.
- **13 portcalls, 30 linkpath, 9 accumulate:** the real public data is large (AIS daily files, ULS weekly files, flood layers). Fixtures must be cut down before session 1.
- **35 analyzerlink and 15 adtrack:** they sit next to safety-relevant work (lab results, aircraft maintenance). Both are framed as transport and records tools with human review.
- **48 articulate (Haskell):** the ghcup install and compile times are heavy on a small box.
- **Near open source:** 18 wafersort (several STDF readers with wafer maps), 25 faultrep (COMTRADE parsers exist; the analysis is the difference), 28 splicebook (netbox-osp covers OSP records in a web UI).

New in v2:
- **7 collateralloc:** the exact solver is the risk. OR-Tools' Java artifact bundles native libraries, which may be awkward on the box; a hand-written branch-and-bound fallback is slower and harder to build.
- **21 furnaced:** the pyrometry standard is paid, so furnace classes and tolerances are generic. The thermal model is simplified, and reviewers may find "simulated furnace" less real than the file-based ideas.
- **22 switchdrill:** this is power-system switching. It is framed as training and desk-checking only, but a reviewer may still be uneasy. Check the terms of the IEEE test feeders before using them as fixtures.
- **50 blueroom:** generator realism and event volume (about 100M events) on a small box. The scale must be configurable from session 1.
- **45 msqueue:** an academic proteomics queue tool and MASTR-MS exist. I did not check how far their queue features go.
- **31 chanplan:** the tunnel propagation model is a calibrated simplification; checks must rely on invariants and calibration fixtures, not physics claims.
- **Shape trade-off:** v2 has fewer binary industry formats (6, down from 12), since most of the format-heavy ideas were the weak reconcilers.

**Not web-checked individually:** for 2, 3, 4, 8, 10, 17, 19, 26, 29, 32, 36, 37, 38, 39, 40, 41, 44, 46, 48, 49, the "closest OSS" note comes from my own knowledge, marked where I am unsure. Worth a quick GitHub search before carding. All 12 v2 additions except 37 were searched.

**Dropped during v1 research (never in the list):** an OCPP charge-point conformance tool (WebSocket, so it breaks the no-web rule), a miniSEED station QC tool (EarthScope's ISPAQ and ObsPy cover it), a PLCopen XML differ, a CMM/SPC watcher, an ESL price-sync audit, and an ICD-10-CM value-set updater.

## 5. Changes from v1

v1 is saved as `NEW50_PROPOSAL.v1.md`. In v2, 12 ideas were swapped and each replacement kept the slot number, language and domain group, so the language and domain tables did not change.

| Slot | Dropped (v1) | Why | Added (v2) | New shape |
|---|---|---|---|---|
| 7 | deltascreen, sanctions delta rescreening (Java) | near OpenSanctions yente/nomenklatura; reconciler | **collateralloc**, daily collateral allocation planner | optimiser + what-if + saved state, TUI |
| 16 | tachohours, tachograph hours checker (C++) | self-generated format, large, file checker | **yardplan**, container depot yard stacking planner | TUI planner, replay what-ifs |
| 21 | lineboot, TFTP provisioning server (Go) | near tftp servers / FOG | **furnaced**, heat-treat recipe controller and pyrometry register (C) | daemon with recipe DSL + simulated plant |
| 22 | cemssub, Part 75 emissions substitution (Python) | intricate regulation, risk of wrong rules, checker | **switchdrill**, switching schedule editor and training simulator | training simulation, TUI |
| 28 | ratedeck, voice rate-deck desk (Go) | near LCR tools; reconciler | **splicebook**, fibre splice records with offline edit + merge | TUI editor with sync/merge |
| 31 | otdrcmp, OTDR trace compare (C++) | reverse-engineered paid format; file compare | **chanplan**, underground mine radio channel planner | optimiser with plan versions |
| 33 | hl7regress, HL7 v2 regression differ (Java) | near HAPI file diff; differ | **blockplan**, operating theatre block-time planner | TUI planner, saved versions |
| 34 | xptcompare, SAS XPORT compare (C) | near readstat/xport; differ | **trayflow**, sterile services tray scheduler (Go) | scheduler with saved state + what-if |
| 37 | prodset, litigation production builder (Python) | Enron corpus real-person data; batch tool | **pactd**, contract obligations daemon with query language | daemon with own query language |
| 43 | isoreconcile, ISOXML reconciler (C#) | paid format; most redundant reconciler | **harvestsim**, harvest logistics simulator and crew planner | simulation + planner + practice mode |
| 45 | eddcheck, environmental EDD checker (Python) | redundant checker | **msqueue**, mass-spec core run-queue scheduler | scheduler with saved state |
| 50 | bundlescrub, support-bundle scrubber (Rust) | near must-gather-clean / troubleshoot | **blueroom**, SOC investigation training simulator | training simulation with query language + scenario DSL |

Languages moved with their slots, except two inside the same totals: slot 21 went from Go to C and slot 34 from C to Go. The language counts are unchanged.

Other v2 edits:
- **Arcs re-tagged in 38 kept ideas** (one or two beats each), so they no longer all have one each of fix, refactor, optimise and remove. Examples: 3 retires its BAI2 parser (second removal, no optimise); 18 gets a second refactor and optimise instead of a support beat; 15 gets a three-year records migration; 10, 19, 26, 38 and 44 gain a second removal; 1, 8, 12, 17, 20, 25, 32, 35, 39 and 48 gain a second fix.
- **Section 2:** new product-shape table, updated product-type, data-shape and public-data counts, and the arc mix.
- **Header notes:** the no-web line no longer mentions TFTP.
