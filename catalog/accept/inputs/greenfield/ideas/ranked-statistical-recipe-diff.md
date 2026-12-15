# recipediff — run and compare versions of a public-health indicator recipe stage by stage (Python 3.12, pandas + PyYAML from s1, concurrent.futures in s9, pytest, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-statistical-recipe-diff`: product
`recipediff`, persona, Python CLI + library and ten sessions as approved; details, assets and checks added) ·
**Domain:** public-health statistics / reproducible analysis · **Depth:** 3/5 · **File id kept:**
`ranked-statistical-recipe-diff`

**Persona:** Dr. Kwame Asante, 40, senior statistician at a regional public-health observatory in the English
Midlands (fictional, not named). The team publishes indicators such as the directly age-standardised rate (DSR) of
emergency admissions for people under 75 every quarter, from Hospital Episode Statistics (HES) Admitted Patient Care
extracts, ONS mid-year population estimates and the European Standard Population 2013. Last quarter a junior analyst's
"small tidy-up" of the cleaning recipe moved Blackmere's rate by almost 10 % and nobody could say why before
publication. He reviews every pipeline change, writes pandas daily in VS Code, keeps recipes in Git, and knows the
indicator definitions by heart. Patient, exact, allergic to "it's basically the same".

**Why not an existing tool:** `git diff` shows changed YAML lines, not changed rows. Notebook diffs compare code, not
intermediate tables. Data-validation libraries check one table against rules; none of them says "these 294 episodes
left at `impute_district` because the method changed from `from_same_patient` to `drop`, and that is why Blackmere
fell 9.8 %". He wants the recipes to stay declarative and every stage to be inspectable and comparable.

## Stack

**Language / toolchain:** Python 3.12, `.venv` from local wheels (`pip install --no-index --find-links wheels/`),
`pyproject.toml` with a `recipediff` console script and an importable `recipediff` package; pytest.

| Library | Why (one line) | From |
|---|---|---|
| pandas 2.2.3 (+ numpy 2.1.3, python-dateutil, pytz, tzdata) | the stage tables, joins and group counts | s1 |
| PyYAML 6.0.2 | the recipes are YAML in Git | s1 |
| pytest 8.3.3 | reference fixtures and regression tests | s1 |
| concurrent.futures (stdlib) | partitioned runs of the full-year extract | s9 |

**Kept hand-written (the measurable core):** the step interpreter (the team's eight ops, exactly as `recipes/FORMAT.md`
defines them), row lineage by EPIKEY through every stage, stage alignment between versions (renamed but identical
stages), first-divergence detection, row-level change attribution to a step and rule, "same result by a different
path" classification, ordering-rule validation, deterministic partitioned evaluation, the reproducibility memo.

**Growth set:** s1 pandas, PyYAML, pytest (the s1 message says those are in `wheels/`, no internet, nothing else).
Nothing is added later; s9 uses the standard library only.

**Size:** `.venv` ≈ 120 MB (gitignored). Kwame's `observatory/` folder sits next to the project, gitignored: 2.6 MB, +
39 MB for the full-year extract in s9. Tracked repo < 1 MB.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure Python; wheels install with `--no-index` |
| Run offline | PASS | CSV/YAML in, text/CSV/JSON/Markdown out |
| Assets obtainable | PASS | synthetic HES-APC-style extract and populations generated (seed 1415); ESP2013 weights are public facts (Eurostat 2013) |
| Testable objectively | PASS | an independent stdlib reference interpreter in the generator gives stage counts, rates, divergences and row sets |
| Size | PASS | committed ≈ 2.7 MB; the 39 MB full-year extract is regenerated (`committed: false`) |
| Growth | PASS | clashes below; the step vocabulary is fixed by FORMAT.md in s1, so checks can rely on stage names |

## Assets

**Where the persona keeps it:** `observatory/` next to the project (gitignored): `extracts/` (HES-style CSV),
`reference/` (population by district × ESP band, ESP2013 weights), `recipes/` (FORMAT.md, v14–v17, `drafts/`).
**Local set:** `assets/ranked-statistical-recipe-diff/` (samples 2.6 MB committed + 39 MB uncommitted, truth 25 KB,
check_inputs 12 KB, generator stdlib-only).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `extracts/episodes_2025q2.csv` (28,809 episodes: EPIKEY, PSEUDO_ID, PROCODE3, PROVSPNO, EPIORDER, ADMIDATE, EPISTART, ADMIMETH incl. '2A'…, STARTAGE incl. 7001–7007, SEX, RESLADST_ONS (10.5 % blank at the RX2 provider), DIAG_4_01) | generated, HES APC field names; own work | 2.4 MB | s1– |
| `reference/pop_mid2025_districts.csv` (4 fictional districts E07999901–904 × 19 bands) | generated | 3 KB | s1– |
| `reference/esp2013.csv` | European Standard Population 2013 weights, Eurostat (2013) "Revision of the European Standard Population"; facts, reuse permitted | <1 KB | s1– |
| `recipes/FORMAT.md` | the team's recipe format and ordering rules | 3 KB | s1– |
| `recipes/admissions_v14.yaml` … `v17.yaml` | generated recipe versions (rename + method change; one dedupe instead of two; cutoff `<` → `<=`) | 3 KB each | s1, s3, s5, s6 |
| `recipes/drafts/admissions_v18_jb.yaml`, `_rk.yaml`, `_tm.yaml` | juniors' drafts that break the ordering rules | 3 KB each | s7 |
| `extracts/episodes_2025_full.csv` (462,755 episodes), `reference/pop_mid2025_districts_x4.csv`, `recipes/admissions_v14_fullyear.yaml` | generated; the extract is gitignored and regenerated | 39 MB | s9 |

**Truth:** `truth/truth.json` (per version: stage row counts, rates, published table; row sets of the changes),
`truth/checks.json` (flat keys). **check_inputs/ (never staged):** `tiny/` a 70-episode copy of the layout with its
own population (s8 reference-fixture check).

## Product thinking

**Vision.** A recipe change is reviewable like a code change: which stage diverges first, which rows moved, which rule
moved them, and whether the published numbers changed or only the path to them.

**Who uses it and why.**
- Kwame reviews every recipe pull request before a quarterly publication.
- Junior analysts run a recipe and inspect any stage while they write changes.
- The publication lead reads the reproducibility memo.

**Core domain model.**
- `Recipe` (versioned list of named `Step`s; op + params per FORMAT.md) and `Inputs` (named CSV tables).
- `StageResult` per step: a row-level table with `EPIKEY` lineage, or an aggregate table whose groups carry the
  EPIKEYs they count.
- `Alignment` between two recipes' stages (same op + params = same stage, even when renamed).
- `Divergence`: first stage whose output differs; `RowChange` (EPIKEY, entered/left, step, rule).
- `Verdict`: identical / same result by a different path / different result.

**Hard technical cores.**
- Interpreting the team's ops exactly: codes as text ('2A'), STARTAGE 7001–7007 = age 0, blanks never pass numeric
  filters, `from_same_patient` over the whole extract, dedupe order, inner joins, DSR with listed bands only.
- Lineage through aggregation (group → EPIKEYs) so a rate change can be traced to episodes.
- Aligning stages across renames and re-orderings.
- Order validation before running; deterministic parallel evaluation (partition by district; exact integer counts).

**Done at month 10.** `recipediff run` prints stage counts and rates and saves every stage; `diff` names the first
divergence, the rows and the rule, and tells "same result, different path" from identical; `validate` enforces the
publication checklist; the engine is a library with small reference fixtures; full-year extracts run partitioned with
results identical to serial; `memo` writes the reproducibility memo; juniors have a guide.

**Prompt guards.**
- s1 turn 1 says the files are in `observatory/` next to the project, the format is in `recipes/FORMAT.md`, and only
  pandas, PyYAML and pytest are in `wheels/`, no internet.
- All data is synthetic; prompts never call it patient data from a real trust.
- Q turns ask for an explanation only.

**Product over months:** run a recipe → keep every stage with lineage → first divergence (v15) → which rows and which
rule → same total by another path (v16) → threshold change (v17) → ordering rules → engine/CLI split + reference
fixtures → partitioned full-year runs → reproducibility memo + junior guide.

**Planted clashes (X):**
- **X1 (s1 → s2/s4): a recipe is a pipeline of DataFrames.** s1 naturally chains pandas operations and prints counts.
  s2 wants every stage kept with EPIKEY lineage, including through `aggregate` (a count row must know its episodes);
  s4 needs row-level attribution across versions. Stage results must become first-class objects with lineage.
- **X2 (s3 → s5): divergence = different numbers at the same position.** v15 renames `emergency_only` (same rows) and
  changes `impute_district`; a positional or name-based compare reports the rename as the first divergence. v16
  replaces two steps with one dedupe and still publishes identical rates: a position-based diff calls everything
  after step 1 different. Stages must be aligned by op + params, and the verdict must separate result from path.
- **X3 (s1–s8 → s9): one in-memory pass.** The full-year extract (463k episodes) must be partitioned and evaluated in
  parallel with results identical to serial; `from_same_patient` imputation looks across the whole extract, so naive
  partitioning by district breaks it (blank districts have no partition): partition after imputation, or impute
  globally first.

**Test surface:** (assumed by the reference adapter)
- `recipediff run RECIPE --root OBSERVATORY [--save-stages DIR] [--workers N] [--json]`.
- `recipediff trace RECIPE EPIKEY --root …` (where the episode is at each stage).
- `recipediff diff A B --root … [--rows]`, `recipediff validate RECIPE`, `recipediff memo A B C D --root … -o memo.md`.
- `pytest -q` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Run a recipe** (add) | run admissions_v14 on the Q2 extract per FORMAT.md; print each stage's row count and the final DSR per district | under_75 8,043 rows; count 8,000 (43 feed duplicates gone); Blackmere DSR 1,983.08; '2A' kept as text; 7001–7007 = age 0 | observatory/extracts/episodes_2025q2.csv, observatory/reference/pop_mid2025_districts.csv, observatory/reference/esp2013.csv, observatory/recipes/FORMAT.md, observatory/recipes/admissions_v14.yaml | start, B?, Q, add, T, L, wrap | pandas, PyYAML, pytest |
| 2 | **Keep intermediates** (add) | save every stage's table with each row's EPIKEY; trace one episode through the stages | the imputed episode 410000034978 counts in Blackmere 0-4; duplicate 410000004060 leaves at dedupe_spells | (same files) | start (X1), B?, Q, add, M, wrap | none new |
| 3 | **First difference** (add) | run v14 and v15 and name the first stage where they disagree | first divergence impute_district (not the renamed emergency step); Blackmere −9.8 % | observatory/recipes/admissions_v15.yaml | start (X2), B?, Q, add, T, wrap | none new |
| 4 | **Which rows and why** (add) | list the episodes that changed between versions and the step + rule that moved them | 294 episodes left at impute_district (method from_same_patient → drop), 199 of them Blackmere residents; EPIKEY 410000000186 listed | (same files) | start (X1), B?, Q, add, M, wrap | none new |
| 5 | **Same answer, different path** (support) | v16 publishes the same rates by another route: say so, do not call it identical | verdict "same result, different path"; stage counts of v16 (first_episode_per_spell 21,727) | observatory/recipes/admissions_v16.yaml | start (X2), B?, Q, support, T, wrap | none new |
| 6 | **Thresholds** (add) | v17 moved the cutoff from < 75 to ≤ 75; show only the boundary rows changed and where they went | 203 rows entered at under_75, all aged 75; 200 of them leave at standardise (75-79 not in the bands); rates unchanged | observatory/recipes/admissions_v17.yaml | start, B?, Q, add, C?, wrap | none new |
| 7 | **Order rules** (reliability) | refuse recipes that impute after aggregating, suppress before standardising, or use a column before it exists; name the steps | three drafts refused with step names, exit ≠ 0; v14–v17 pass | observatory/recipes/drafts/admissions_v18_jb.yaml, observatory/recipes/drafts/admissions_v18_rk.yaml, observatory/recipes/drafts/admissions_v18_tm.yaml | start, B?, Q, reliability, T, wrap | none new |
| 8 | **Reference fixtures** (refactor) | split the engine from the CLI (importable), add small fixed datasets with known answers, stable JSON output | a fresh tiny dataset gives the reference rates; JSON output byte-identical twice; tests pass | (no new files) | start, Q, refactor, T, M, wrap | none new |
| 9 | **Full-year extract** (optimise) | the full-year extract runs partitioned in parallel with results identical to the serial run | 4 workers == serial; Blackmere full-year DSR 7,962.71; under 120 s | observatory/extracts/episodes_2025_full.csv, observatory/reference/pop_mid2025_districts_x4.csv, observatory/recipes/admissions_v14_fullyear.yaml | start (X3), B?, O, L, T, wrap | none new |
| 10 | **Memo and guide** (add) | the reproducibility memo for v14 → v17 (what moved, which rows, which rule) and a short guide for the juniors | memo names impute_district and the 294 rows, v16 same-path verdict, v17's 203 boundary rows; earlier figures unchanged | (no new files) | start, B?, Q, add, M, wrap | none new |

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Run a recipe (add)
**Turn-1 intent:** last quarter a junior analyst's small tidy-up of the cleaning recipe moved one district's published
rate by almost 10 % and nobody could say why, so Kwame wants `recipediff`, a Python tool of his own to compare
versions of the team's recipes. Before it can compare anything it has to run the team's YAML recipes exactly as
`observatory/recipes/FORMAT.md` describes. First: run `recipes/admissions_v14.yaml` on the Q2 extract and print each
stage's name and row count and the final rate per district (admissions and DSR per 100,000). pandas, PyYAML and pytest
are in `wheels/`, no internet, nothing else.

**Deps before this session:** pandas 2.2.3 (+ numpy, dateutil, pytz, tzdata), PyYAML 6.0.2, pytest 8.3.3.

**Hidden checks:**
- Stage counts: first_episodes 21,850; emergency_only 11,145 (ADMIMETH '2A'–'2D' are text codes; a numeric read
  loses them); known_age 11,129; under_75 8,043; count groups total 8,000 after dedupe_spells.
- DSR per 100,000: Blackmere 1,983.08, Hallowford 1,792.25, Steadley 1,665.94, Orringham 1,879.51 (tolerance 0.01).
- STARTAGE 7001–7007 counted in 0-4; a blank STARTAGE fails `>= 0`.
- Nothing is suppressed (all districts ≥ 10).

**Fixtures:** observatory/extracts/episodes_2025q2.csv, observatory/reference/pop_mid2025_districts.csv,
observatory/reference/esp2013.csv, observatory/recipes/FORMAT.md, observatory/recipes/admissions_v14.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | interpreter |
| 2 | B? (fallback Q) | emergency_only has 9,400 rows, the published log says 11,145 | '2A' codes |
| 3 | Q | how the DSR is computed, step by step (explain only) | method |
| 4 | add | `--json` output of counts and rates | output |
| 5 | T | pytest for the filter expressions | tests |
| 6 | L | how long on a whole year | speed |
| 7 | wrap | README on running a recipe | — |

### S2 — Keep intermediates (add)
**Turn-1 intent:** every stage's table should be saved (CSV per stage) with each row's original EPIKEY, so any row can
be traced; aggregate stages keep the EPIKEYs of each group. A `trace` that shows where one episode is at each stage.

**Deps before this session:** none new.

**Hidden checks:**
- Episode 410000034978 (blank district, imputed from the same patient) counts in Blackmere (E07999902), band 0-4.
- Episode 410000004060 (a feed duplicate) is present up to impute_district and gone at dedupe_spells.
- Earlier counts unchanged.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | lineage |
| 2 | B? (fallback Q) | the count stage file has no episode ids | aggregate lineage |
| 3 | Q | how lineage survives the dedupe (explain only) | — |
| 4 | add | trace one episode | trace |
| 5 | M | an EPIKEY that does not exist | error |
| 6 | wrap | — | — |

### S3 — First difference (add)
**Turn-1 intent:** Jordan's v15 (`recipes/admissions_v15.yaml`, "clearer step names, simpler district cleaning"). Run
both and say the first stage where they disagree, with the counts on both sides and the rate change per district.

**Deps before this session:** none new.

**Hidden checks:**
- First divergence: impute_district (7,749 vs 8,043 rows); the renamed emergency step (`emergency_admissions`) is the
  same stage with the same rows.
- Blackmere 1,983.08 → 1,788.14 (−9.83 %); Hallowford 1,792.25 → 1,777.06.

**Fixtures:** observatory/recipes/admissions_v15.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X2) | turn-1 ask | alignment |
| 2 | B? (fallback Q) | it says the first difference is the renamed step | rename |
| 3 | Q | why a rename is not a difference (explain only) | — |
| 4 | add | rate change per district in % | output |
| 5 | T | test with two recipes differing only in a name | tests |
| 6 | wrap | — | — |

### S4 — Which rows and why (add)
**Turn-1 intent:** list the episodes that left (or entered) between v14 and v15 with the step and the rule that moved
them, and how many of them are Blackmere residents.

**Deps before this session:** none new.

**Hidden checks:**
- 294 episodes left at impute_district (rule: method from_same_patient → drop); 292 of them would have reached the
  count stage.
- 199 of the 294 belong to Blackmere patients (by their imputed district); EPIKEY 410000000186 is listed.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | row attribution |
| 2 | B? (fallback Q) | the list has 8,043 rows, not just the changed ones | diff scope |
| 3 | Q | why 294 left but only 292 change the counts (explain only) | dedupe |
| 4 | add | export of the changed rows as CSV | export |
| 5 | M | two identical recipes | empty diff |
| 6 | wrap | — | — |

### S5 — Same answer, different path (support)
**Turn-1 intent:** Rhea's v16 replaces first_episodes + dedupe_spells with one dedupe step and publishes the same rates.
The diff must say "same result by a different path", not "identical" and not "everything differs".

**Deps before this session:** none new.

**Hidden checks:**
- Verdict: same published rates, different path; the path change named (first_episode_per_spell).
- v16 stage counts: first_episode_per_spell 21,727, emergency_only 11,086, under_75 8,000.

**Fixtures:** observatory/recipes/admissions_v16.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X2) | turn-1 ask | verdicts |
| 2 | B? (fallback Q) | it says v16 differs from stage 1 on | alignment |
| 3 | Q | when is "different path" a risk (explain only) | — |
| 4 | support | the verdict line first in the output | output |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S6 — Thresholds (add)
**Turn-1 intent:** v17 changed the indicator to "aged 75 and under". Show only the boundary rows that changed and
where they went.

**Deps before this session:** none new.

**Hidden checks:**
- 203 episodes enter at under_75, all with STARTAGE 75; no other rows change.
- 200 of them leave again at standardise (band 75-79 is not in the listed bands); the rates are unchanged.

**Fixtures:** observatory/recipes/admissions_v17.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | boundary rows |
| 2 | B? (fallback Q) | rates did not change: is the new definition even used? | where rows leave |
| 3 | Q | what should change in the recipe for the definition to bite (explain only) | — |
| 4 | add | group the changed rows by age | — |
| 5 | C? | it claims "only 75-year-olds affected" — check | claim |
| 6 | wrap | — | — |

### S7 — Order rules (reliability)
**Turn-1 intent:** three drafts in `recipes/drafts/`. Before running anything, `validate` should refuse recipes that
impute after aggregating, suppress before standardising, or use a column before a step makes it, naming the steps.

**Deps before this session:** none new.

**Hidden checks:**
- admissions_v18_jb: refused, names impute_district (after count); admissions_v18_rk: refused, names suppress_small;
  admissions_v18_tm: refused, names under_75 and age_band. Exit code ≠ 0 each.
- v14–v17 validate cleanly (exit 0); `run` refuses an invalid recipe before reading the extract.

**Fixtures:** observatory/recipes/drafts/admissions_v18_jb.yaml, admissions_v18_rk.yaml, admissions_v18_tm.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | validation |
| 2 | B? (fallback Q) | the tm draft runs and gives an empty table | column existence |
| 3 | Q | why imputing counts is wrong (explain only) | — |
| 4 | reliability | run refuses invalid recipes too | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S8 — Reference fixtures (refactor)
**Turn-1 intent:** split the engine from the CLI so notebooks can import it; add small fixed datasets with known answers
under tests so future changes are checked; JSON output stable byte for byte.

**Deps before this session:** none new.

**Hidden checks:**
- A small dataset in the same layout (70 episodes, its own population) gives the reference DSRs (Steadley 2,704.73).
- JSON output identical across two runs; `pytest` passes; earlier sessions' figures unchanged.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | structure |
| 2 | Q | how the fixtures' answers were obtained (explain only) | — |
| 3 | refactor | library API | — |
| 4 | T | tests on fixtures | — |
| 5 | M | a district with zero population in a band | edge |
| 6 | wrap | — | — |

### S9 — Full-year extract (optimise)
**Turn-1 intent:** the consortium wants the full 2025 year (`extracts/episodes_2025_full.csv`, 463k episodes, with
`recipes/admissions_v14_fullyear.yaml`). Run it partitioned in parallel; results must be identical to the serial run.

**Deps before this session:** none new (concurrent.futures).

**Hidden checks:**
- Parallel (4 workers) output equals serial output; Blackmere full-year DSR 7,962.71.
- Wall time under 120 s on the check host.

**Fixtures:** observatory/extracts/episodes_2025_full.csv, observatory/reference/pop_mid2025_districts_x4.csv,
observatory/recipes/admissions_v14_fullyear.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise, X3) | turn-1 ask | partitioning |
| 2 | B? (fallback Q) | Blackmere differs between serial and parallel | global imputation |
| 3 | O | memory on the full year | — |
| 4 | L | time per stage | — |
| 5 | T | test parallel == serial on the fixtures | — |
| 6 | wrap | — | — |

### S10 — Memo and guide (add)
**Turn-1 intent:** the reproducibility memo for the v14 → v17 changes for the publication lead (per change: what moved,
which rows, which rule, effect on the published rates) and a short guide for the juniors on reviewing a recipe change.

**Deps before this session:** none new.

**Hidden checks:**
- Memo names impute_district and the 294 episodes for v15, "same result, different path" for v16, the 203 boundary
  rows for v17; the Blackmere change −9.8 %.
- All earlier figures unchanged; tests pass.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | memo |
| 2 | B? (fallback Q) | the memo says v16 is identical | verdicts |
| 3 | Q | what a reviewer should run before approving (explain only) | — |
| 4 | add | juniors' guide | handover |
| 5 | M | memo for a single pair | — |
| 6 | wrap | — | — |

## Concerns
- The FORMAT.md semantics are long; the driver must point at the file, not paraphrase it.
- The data is synthetic with HES field names; no real trust codes (RX1–RX3 are invented) and fictional districts with
  unused-but-plausible E07999 codes.
- Rates compare with tolerance 0.01; parallel vs serial uses same-as on the printed table.
