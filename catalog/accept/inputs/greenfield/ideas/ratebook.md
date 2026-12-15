# ratebook — a rate-table language, effective dating and in-force impact studies for small-business package policies (TypeScript 5.6 / Node 22, node:test, hand-written parser, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#8`, audit verdict PASS) · **Domain:**
commercial insurance pricing / rate filings · **Depth:** 4/5 · **Card id:** `ratebook`

**Persona:** Erin Matsuda, 36, pricing systems developer at a fictional farm-and-town mutual insurer in Illinois
that writes a businessowners package (BOP: property + liability) for offices, shops, cafés, small contractors and
wholesalers. She spent six years on the policy-admin system before moving to the pricing team. The actuaries send
rate changes as CSV exports of their spreadsheets; the rating itself lives in an old workbook nobody wants to touch,
and nobody can say which policies a proposal hits until renewals go out. Erin writes TypeScript daily, reads the rate
manual literally, and wants every premium to come with a worksheet a filing reviewer could follow line by line.

**Why not an existing tool:** OpenL Tablets and commercial rating engines are general rules platforms with servers and
licences; the actuaries want plain text tables they can diff, effective dating, a whole-book impact study and capping,
in one CLI that runs on Erin's laptop.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22 (ES modules), `node:test` for tests, `tsc` to `dist/`. npm
installs from an offline cache only. CSV reading is hand-written (the actuaries' exports are simple).

| Library | Why (one line) | From |
|---|---|---|
| typescript 5.6.3 | compiler | s1 |
| @types/node 22.9.0 | Node typings | s1 |

**Kept hand-written (the measurable core):** the rate-table language (lexer, parser, then from s6 a typed IR and a
compile step), the CSV import of actuary tables, effective-date resolution, the rating worksheet, decimal arithmetic
(no floats for money: integer cents or a small decimal type), log interpolation, the impact and capping studies over
50 000 policies, the legacy import with its round-trip check, the filing export.

**System libraries:** none. **Size:** node_modules ≈ 30 MB (gitignored); her files 5.3 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Node 22 on jade; two npm packages from a cache |
| Run offline | PASS | CSV in, worksheets/CSV/text out |
| Assets obtainable | PASS | fully synthetic (no public BOP rate manual is usable; ISO's is licensed); `gen/build_all.py` rates every probe with `decimal` |
| Testable objectively | PASS | premiums are whole dollars, factors three decimals, totals exact integers |
| Size | PASS | 5.3 MB of samples; the largest file (the 50 000-policy book) 4.1 MB |
| Growth | PASS | one quote → versions → whole book → capping → new limits → compiler → legacy import → a removal → a filing objection → three states |

## Assets

**Where the persona keeps it:** a pricing share copied into the project: `tables/<effective date>/` (actuary CSVs;
a later folder may hold only the tables that change), `proposals/`, `book/`, `quotes/`, `manual/`, `filing/`,
`notes/`, `legacy/rating_workbook_2024/`, `tables_multistate/`.
**Local set:** `assets/ratebook/` (this repo), everything committed.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `tables/2025-01-01/` (base rates for 14 classes, IL territory factors, deductible, protection class, increased limits, minimum premium by class group) and `tables/2025-07-01/` (base rates and IL territories only) | generated, CC0 | 5 KB | s1–s10 |
| `quotes/quote_requests_2025-06.csv` (3 quotes with agency tier) | generated | 1 KB | s1, s2, s6, s7, s8 |
| `manual/bop_rating_steps_2025.txt`, `manual/rule_4C_increased_limits.txt` | written by the generator | 2 KB | s1, s5 |
| `book/inforce_2025-09-30.csv` (50 000 IL policies with agency tier, renewal date, expiring premium) | generated (seed 3) | 4.1 MB | s3, s4, s8, s9 |
| `proposals/2026-01-01/` (base rates, a new 10 000 deductible) | generated | 2 KB | s3, s4, s9, s10 |
| `notes/agency_commission_request.txt` (the tier factor request, planted) | generator | 1 KB | s3 |
| `book/new_limit_options_2025-10.csv` (6 000 policies incl. 750 000 and 1 500 000 limits), `filing/DOI_objection_2025-10-21.txt` | generated | 0.5 MB | s5 |
| `legacy/rating_workbook_2024/` (wide CSV export, CRLF, limit keys with thousands separators) | generated | 3 KB | s7 |
| `filing/compliance_memo_commission_2025-11.txt` | generator | 1 KB | s8 |
| `filing/DOI_objection_2025-12-09.txt` (Rule 11 wording) | generator | 1 KB | s9 |
| `tables_multistate/2026-01-01/` (IL, IN, WI territories), `book/inforce_multistate_2025-12-31.csv` (9 000) | generated | 0.7 MB | s10 |
| `check_inputs/book_with_errors.csv`, `check_inputs/proposal_with_errors/` | generated, never staged | 3 KB | s1, s5, s6 |
| `truth/ratebook.json` | generator (`decimal`) | 8 KB | all checks |

## Product thinking

**Vision.** A pricing analyst writes or imports tables as text, asks "what does this proposal do to the book?", and
gets an answer by policy, by band and in total, with every premium explainable from the manual.

**Who uses it and why.** Erin runs it; the actuaries read impact studies; underwriting managers read capping
exhibits; compliance and the state's filing reviewers read worksheets and filing exports.

**Core domain model.** `Table` (kind, keys, factor columns, rounding), `TableVersion` (effective date, tables),
`RateBook` (versions resolved as of a date), `Policy` (class, territory, exposures, limits, deductible, protection
class, agency tier until s8, renewal date, expiring premium), `Worksheet` (steps with inputs and results), `Study`
(current vs proposed per policy, bands, totals), `CapRule` (±15 %, transition years).

**Hard technical cores.** Exact money arithmetic and rounding at each manual step; effective dating with partial
versions; a small language with good error messages; log interpolation; rating 50 000 policies twice fast enough to
iterate (seconds, not minutes); transition capping across years; a typed compile step that catches table errors
before a long run; importing a wide legacy layout and proving the round trip; a diff of table versions for a filing.

**Done at month 10.** Three states' tables in text, versioned; any quote or policy rated with a worksheet; impact
and capping studies re-runnable from saved definitions; the agency factor gone with a migration warning; filing
exports generated from the table history.

**Prompt guards.** Files are in the project folder; npm only from the cache; no network. Prompts quote what Erin sees
(a worksheet line, a reviewer's sentence, an actuary's email), never truth.

**Planted clashes (X):**
- **X1 (s1 → s2): one set of tables.** s1's natural design loads one folder. July's folder holds only two tables;
  versions must merge by table and resolve by date.
- **X2 (s3 → s8): the agency tier factor.** Sales asks for a tier factor in s3 and it flows into every premium and
  study; compliance removes it in s8 and wants to know which table files used it.
- **X3 (s4 → s9): capping and the minimum premium.** s4 asks for ±15 % capping without saying how it meets the
  minimum premium; the reviewer quotes the filed Rule 11 in s9 and the saved studies must be re-run.

**Test surface (GUESSES until built):** `ratebook import <csv dir> --into <tables>`, `ratebook rate --tables T
(--quotes F | --book F) --id X --as-of D --worksheet`, `ratebook impact --current T --proposed T --book F`,
`ratebook capping ... --year 2026|2027`, `ratebook check --tables T`, `ratebook import-legacy DIR --round-trip`,
`ratebook filing-export --from T --to T`; `npm test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Rate tables in a language of her own** (add) | rate one quote from the actuaries' CSVs with a worksheet for the manual's steps 1-3; later turns: minimum premium, the text table language, the import, a whole file | Q-25-0412 property 3 427.08, liability 3 915.60, 7 343; Q-25-0413 lifted to the 500 minimum; 1.180 ILF for 2M | `tables/2025-01-01/`, `quotes/quote_requests_2025-06.csv`, `manual/bop_rating_steps_2025.txt` | B rounding per step, add minimum premium, add table language, add import, Q syntax, add whole file | typescript, @types/node |
| 2 | **Effective dates** (add) | versions of each table by effective date; rate as of a date; renewals vs new business | 30 June vs 1 July for the restaurant (7 343 vs 7 963); the July folder holds only two tables | `tables/2025-07-01/` | B whole-version replace, Q date rules | none new |
| 3 | **Impact study, by agency tier** (add, X2 planted) | re-rate the book under current vs proposed; distribution of change; sales' agency tier factor in the premium and the study by tier | totals and change %; the count of unchanged policies; tier B current total | `book/inforce_2025-09-30.csv`, `proposals/2026-01-01/`, `notes/agency_commission_request.txt` | L speed, add bands, add tier factor | none new |
| 4 | **Renewal capping with a transition** (add, X3 planted) | cap renewals to ±15 % of expiring; second year keeps moving toward target | 4 probe renewals capped right for 2026 and 2027 | same book | B cap against target vs expiring, Q exhibit | none new |
| 5 | **New limit options and Rule 4.C** (fix) | 750 000 and 1 500 000 limits arrive; the reviewer says the filed sample quotes do not follow Rule 4.C | ILF 0.958 and 1.105 (log), not 0.950/1.090; sample premiums; 5M referred | `book/new_limit_options_2025-10.csv`, `filing/DOI_objection_2025-10-21.txt`, `manual/rule_4C_increased_limits.txt` | C? "linear is close enough", add referral | none new |
| 6 | **Check the tables before rating** (refactor) | tables have grown (three versions, more limits); a typo in a proposal surfaced mid-study; typed IR + compile step | a bad proposal stopped with all three errors named; earlier numbers unchanged | `check_inputs/proposal_with_errors/` (check-only) | O a version stopped loading, Q error format | none new |
| 7 | **The 2024 workbook export** (support) | import the old workbook's CSV export with a round-trip check, so 2024 renewals can be re-rated | 2024 premiums 7 188 / 12 183 (with tier) or 7 047 / 11 771; limit keys with commas | `legacy/rating_workbook_2024/` | B wide layout, B "2,000,000", add round trip | none new |
| 8 | **Take the agency factor out** (remove, X2) | compliance memo: remove the tier factor from rating, warn on table files that used it, re-run studies | tier B quote 7 963 not 8 122; impact totals without it | `filing/compliance_memo_commission_2025-11.txt` | B studies cached, Q keep the column?, wrap | none new |
| 9 | **Rule 11: minimum after the cap** (fix, X3) | the second objection quotes Rule 11 as filed; resubmit the capping exhibit; re-run saved studies | order-sensitive renewals at the minimum; corrected total | `filing/DOI_objection_2025-12-09.txt` | O s4 probes, Q saved-study versions | none new |
| 10 | **Three states and the filing export** (support) | territory tables per state (IN, WI were on IL's); filing export of every changed row | IN/WI premiums with own territories; export lists 7 classes, the new deductible, 13 new territories, nothing unchanged | `tables_multistate/`, `book/inforce_multistate_2025-12-31.csv` | B state prefix, add export, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (language feature or study + worksheet/report + tests).

### S1 — Rate tables in a language of her own (add)
**Turn-1 intent:** the insurer's rating lives in an old workbook nobody wants to touch, and nobody can say which
policies a rate change hits until the renewals go out, so Erin wants `ratebook`, a TypeScript command-line tool the
pricing team owns, where every premium comes with a worksheet a filing reviewer can follow. First: rate one quote from
`quotes/quote_requests_2025-06.csv`, straight from the actuaries' CSV exports in `tables/2025-01-01/`, and print its
worksheet line by line. Steps 1 to 3 of `manual/bop_rating_steps_2025.txt` are enough for now.

**Deps before this session:** typescript 5.6.3, @types/node 22.9.0.

**Hidden checks:**
- Q-25-0412 (restaurant, IL-03): property 3 427.08, liability 3 915.60, premium 7 343.
- (R_minimum; rule, turn 3) Q-25-0413 (contents-only office): property 0, liability 165.98, lifted to the 500 office minimum.
- Q-25-0419: ILF 1.180 for the 2 000 000 limit, liability 11 718.81, premium 12 265.
- (R_whole_file; rule, turn 7; hunt) an unknown class code in a book is named, no crash.
- `npm test` passes.

**Fixtures:** `tables/2025-01-01/`, `quotes/quote_requests_2025-06.csv`, `manual/bop_rating_steps_2025.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reader + worksheet |
| 2 | B? (fallback Q) | the cafe's premium is off by a dollar | rounding per step |
| 3 | add | minimum premium by class group | Rule 3 |
| 4 | add | the tables kept as text files in a small language of her own that the team can review line by line: lookup tables, factor columns, rounding rules; rating reads those | language (no spec) |
| 5 | add | an import that writes those files from an export folder the actuaries send, so nobody retypes a factor | import (no spec) |
| 6 | Q | why her own language rather than JSON (explain only) | design |
| 7 | add | a whole file in one go, one worksheet per row; a row that cannot be rated is named and the rest carries on | many rows, unknown class code |
| 8 | wrap | README with a language reference | — |

### S2 — Effective dates (add, X1)
**Turn-1 intent:** the actuaries' July change (`tables/2025-07-01/`) only re-issues base rates and IL territories.
Each table versioned by effective date; rate as of a date; new business by quote date, renewals by renewal date.

**Hidden checks:**
- Q-25-0412 on 30 June 7 343, on 1 July 7 963.
- (R_partial_version) Q-25-0419 on 1 July 12 243: deductible and ILF still from January.

**Fixtures:** `tables/2025-07-01/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | versions |
| 2 | B? | July quotes lose the deductible factor | partial versions |
| 3 | add | list which version each worksheet line used | provenance |
| 4 | Q | renewal on the effective date itself (explain only) | boundary |

### S3 — Impact study, by agency tier (add, X2 planted)
**Turn-1 intent:** the 2026 proposal (`proposals/2026-01-01/`): re-rate the whole in-force book
(`book/inforce_2025-09-30.csv`, 50 000 policies) under current and proposed tables and show the distribution of
premium change. Also sales' request (`notes/agency_commission_request.txt`): an agency tier factor (A 1.000, B 1.020,
C 1.035) applied before the minimum premium, carried in the tables, and the study by tier.

**Hidden checks:**
- Current and proposed totals (with the tier factor) and the overall change %.
- (R_buckets) bands of change; the count of unchanged policies.
- Tier B's current total.

**Fixtures:** `book/inforce_2025-09-30.csv`, `proposals/2026-01-01/`, `notes/agency_commission_request.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | study |
| 2 | L? | the study takes minutes | performance |
| 3 | add | bands of change | distribution |
| 4 | add | tier factor in the language and the by-tier study | planted feature |

### S4 — Renewal capping with a transition (add, X3 planted)
**Turn-1 intent:** underwriting wants no renewal to move more than ±15 % from its expiring premium
(`prior_premium`), and policies far from the new target to keep moving toward it at later renewals. A capping
exhibit for the 2026 renewals and a 2027 projection under the same tables.

**Hidden checks:**
- Four probe renewals capped right for 2026 and 2027 (chosen so the cap/minimum order does not matter yet).
- (R_transition) 2027 is capped against the 2026 capped premium, not the original expiring one.

**Fixtures:** the s3 book and proposal.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | capping |
| 2 | B? | 2027 capped against 2025's premium | transition |
| 3 | add | capped up/down counts in the exhibit | report |
| 4 | Q | capping new business? (explain only) | scope |

### S5 — New limit options and Rule 4.C (fix)
**Turn-1 intent:** liability limits of 750 000 and 1 500 000 are now sold (`book/new_limit_options_2025-10.csv`), and
the state's reviewer objects (`filing/DOI_objection_2025-10-21.txt`) that the filed sample quotes (made in the old
workbook) do not follow Rule 4.C (`manual/rule_4C_increased_limits.txt`: log interpolation, three decimals, above the
table refer). Rate them by the rule and produce the sample premium exhibit.

**Hidden checks:**
- ILF 0.958 (750 000) and 1.105 (1 500 000), not the linear 0.950/1.090.
- The three probe policies' premiums.
- (hunt) a 5 000 000 limit is referred, not extrapolated.

**Fixtures:** `book/new_limit_options_2025-10.csv`, `filing/DOI_objection_2025-10-21.txt`,
`manual/rule_4C_increased_limits.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | interpolation |
| 2 | C? | "linear is close enough, nobody will notice" | filed rule |
| 3 | add | referral above the table | Rule 4.C.C |
| 4 | add | the exhibit as CSV | output |

### S6 — Check the tables before rating (refactor)
**Turn-1 intent:** the tables have grown (three versions, new limits, tier factor) and a typo in an actuary proposal
only surfaced forty minutes into a study. The interpreter walks raw parse nodes; introduce a typed intermediate form
and a compile step that checks every table (duplicate keys, missing values, bad numbers, references) before any
rating, with all numbers unchanged.

**Hidden checks:**
- `check_inputs/proposal_with_errors/`: duplicate RT-215 row, missing WH-520 liability rate, a "0,880" deductible
  factor for 2 500, all named, nothing rated.
- July quote and the 1 500 000 factor unchanged.

**Fixtures:** none new (check-only bad proposal).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | IR + compile |
| 2 | O? | a 2025 version no longer loads | regression |
| 3 | Q | error messages with file and line (explain only) | usability |
| 4 | add | a `check` command for the actuaries | entry point |

### S7 — The 2024 workbook export (support)
**Turn-1 intent:** renewals still under 2024 rates must be re-rated; the old workbook was exported as CSV
(`legacy/rating_workbook_2024/`, wide layout, territory factors repeated on every class row, limit keys like
"1,000,000"). Import it into her language with a round-trip check (every value read back equals the export).

**Hidden checks:**
- Q-25-0412 as of 2024-06-01: 7 188 (with tier factor) or 7 047; Q-25-0419 12 183 or 11 771.
- (R_round_trip) the import reports the comparison.

**Fixtures:** `legacy/rating_workbook_2024/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | legacy import |
| 2 | B? | the 2M quote fails: no ILF row | key parsing |
| 3 | B? | territory factors taken per class | wide layout |
| 4 | wrap | README | — |

### S8 — Take the agency factor out (remove, X2)
**Turn-1 intent:** compliance (`filing/compliance_memo_commission_2025-11.txt`): the tier factor she added in s3 is
unfiled rating; remove it from rating completely, warn when a table file still uses it (with what to do), list which
files used it, re-run the studies.

**Hidden checks:**
- Q-25-0412 on 1 July 7 963 (not 8 122), Q-25-0419 12 243.
- (R_warning) a table folder still carrying the agency tier factor (check_inputs/tables_with_agency_tier, in the actuaries' CSV layout) loads with a migration warning.
- The impact study totals without the factor.

**Fixtures:** `filing/compliance_memo_commission_2025-11.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | studies still show tier columns from a cache | stale data |
| 3 | Q | keep `agency_tier` in the book file? (explain only) | data |
| 4 | wrap | changelog | — |

### S9 — Rule 11: minimum after the cap (fix, X3)
**Turn-1 intent:** the second objection (`filing/DOI_objection_2025-12-09.txt`) quotes Rule 11 as filed: the minimum
premium applies after the ±15 % limitation, and the exhibit shows renewals below the minimum. Make capping follow the
filed wording, re-run the saved capping and impact studies and resubmit the exhibit.

**Hidden checks:**
- Order-sensitive renewals (400 in the book) come out at the filed-order premium (e.g. 500, 1 000).
- The corrected exhibit's total.
- s4's probe renewals unchanged.

**Fixtures:** `filing/DOI_objection_2025-12-09.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | order |
| 2 | add | which renewals changed vs the first exhibit | diff |
| 3 | Q | versioning saved studies (explain only) | design |

### S10 — Three states and the filing export (support)
**Turn-1 intent:** Indiana and Wisconsin policies were rated with the Illinois territory table (a known shortcut);
from 2026 each state has its own (`tables_multistate/2026-01-01/`, codes with state prefix). Rate the multistate book
(`book/inforce_multistate_2025-12-31.csv`) and write a filing export listing every table row that changed between the
filed tables and the 2026 filing.

**Hidden checks:**
- IN/WI probe premiums with their own territories.
- (R_export) 7 changed class rows, the new 10 000 deductible, 13 new IN/WI territories; RT-201 (unchanged) absent.

**Fixtures:** `tables_multistate/2026-01-01/`, `tables_multistate/README.txt`, `book/inforce_multistate_2025-12-31.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | states |
| 2 | B? | IN-03 rated with IL-03 | lookup key |
| 3 | add | the filing export | diff |
| 4 | wrap | README | — |

## Concerns

- **Synthetic only:** classes, rates and rules are invented (no ISO material); the manual excerpts are written for
  this card. Probes are rated by the generator with `decimal`; there is no second implementation; Q-25-0412 was
  re-computed independently from the sample CSVs (3 427.08 / 3 915.60 / 7 343).
- **Removal planted:** the tier factor is in s3's turn-1 intent with its own request note.
- **No fix presumes a bug:** s5 brings new limit options and the reviewer's objection about quotes from the old
  workbook; s9 brings the filed Rule 11 wording, and s4's checks avoid the 400 order-sensitive renewals, so a model
  that picked the filed order in s4 still has the exhibit and study re-runs to do.
- **The s6 refactor** responds to growth (three versions, a mistyped proposal found late), with a check-only fixture.
- The R_warning spec (s8) feeds the factor in the actuaries' CSV layout; a product that only ever stored the factor in its own table language may answer with a parse error instead, which the spec does not accept: dry-run it.
