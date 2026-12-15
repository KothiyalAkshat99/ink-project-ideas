# tracegate — traceability gate for pull requests in a medical-device firmware code base (Go 1.27, cobra from s1, stdlib otherwise, offline, CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept as
`ranked-review-code-change-alignment`; the teammate's Python/loopback template became the approved Go CLI) ·
**Domain:** regulated software quality (IEC 62304 change control) · **Depth:** 3/5

**Persona:** Orla Fitzgerald, 39, software quality engineer at an infusion-pump maker in Galway, Ireland (the company
and its VP-300 volumetric pump are fictional). The pump firmware is bare-metal C on an STM32L4; host unit tests are
Unity/CMock run by Ceedling on Jenkins, coverage comes from gcovr, requirements live in Polarion and are exported to
CSV. Every pull request needs a change-impact record: which requirements the change touches, which tests verify them,
whether those tests ran and passed and whether the changed lines were executed. Today that record is assembled by hand
in a Word template, and at the last notified-body audit the auditor found two changes with no linked verification.
Orla maintains the team's CI tooling in Go (a Jenkins log scraper and a release-notes tool), so she wants one static
binary for the Jenkins agents and the reviewers' laptops. Fluent in the QMS side (IEC 62304, ISO 13485), careful
about evidence and wording; competent but not expert in Go, still learning how to keep a growing CLI tidy.

**Why not an existing tool:** diff-cover answers "were the changed lines covered" but knows nothing about
requirements, Verifies tags or bench protocols; Polarion's own traceability matrix works on requirement links, not on
what a pull request actually changed; commercial ALM plug-ins need a hosted instance and a licence the team does not have.
She needs a gate that reads the files CI already produces (diff, JUnit, Cobertura, SRS export) and applies the
team's coding standard and the QA rules the same way on every PR, offline.

## Stack

**Language / toolchain:** Go 1.27 (go directive 1.22), modules vendored, `CGO_ENABLED=0` (Jenkins agents are
linux/amd64, two reviewers use Apple-silicon laptops). Tests with `go test ./...`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| github.com/spf13/cobra v1.8.1 (+ spf13/pflag v1.0.5, inconshreveable/mousetrap v1.1.0) | `functions`, `impact`, `exception`, `batch`, `report` subcommands with shared flags | `vendor/` | s1 |

**Kept hand-written (the measurable core):** the unified-diff parser (renames, new/deleted files, `\ No newline`),
the C function locator (the CS-7 layout rule), the tag parser (continuation lines), the SRS CSV reader (BOM, CRLF,
quoted titles), JUnit and Cobertura readers (`encoding/xml`), the status rules, the exception store, the amendment
logic, the batch runner with its progress file, and the Markdown report writer. All stdlib (`encoding/xml`,
`encoding/csv`, `encoding/json`, `regexp`, `os/signal`, `sort`).

**Vendoring:** `go mod tidy && go mod vendor` before the session; in the session
`GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local GOCACHE=$PWD/.gocache`. `vendor/` and `.gocache/` gitignored;
`go.mod`/`go.sum` tracked. No new module after s1; every later prompt says the vendored set is all there is.

**Size:** `vendor/` ≈ 3 MB; tracked repo < 2 MB. Orla's `evidence/` folder (0.5 MB, 323 files) sits inside the
project, gitignored; the s9 release set (7.4 MB apparent, 3,962 files) is generated at session setup and gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cobra is a plain Go module, vendored; nothing needs cgo |
| Run offline | PASS | local files only; no Jenkins, Polarion or git host is contacted (CI already wrote the files) |
| Assets obtainable | PASS | a fictional pump-firmware C code base rendered by a seeded model (`gen/fw.py`); every diff is real `git diff -M` output from a throw-away repository; JUnit in Ceedling's junit_tests_report layout; Cobertura in gcovr 7.2 layout with line hits consistent with the rendered code |
| Testable objectively | PASS | every rule is stated by Orla (the CS-7 excerpt in her folder and the turn facts); truth computed by reference implementations of those rules (`gen/ref.py`) on the files as written |
| Size | PASS | committed assets 0.6 MB (largest file 33 KB); release set 7.4 MB generated (well under the 300 MB staging cap) |
| Growth | PASS | three planted clashes (path identity vs renames, one passing test vs generic tests, one review vs amended PRs) land in s5, s6 and s8 |

## Assets

**Where the persona keeps it:** `evidence/` inside the project (gitignored): `srs/srs_export_2026-11-18.csv`
(Polarion export), `notes/CS-7_traceability_tags.md` (the coding-standard excerpt on tags and layout),
`prs/pr412/` (the PR's diff, both revisions as exported by `git worktree`, JUnit and gcovr files), `prs/pr412/v2/`
(the amended PR, s8), `prs/pr418/` (the test move, s5), `manual/test_protocols.csv` (bench protocol list, s7) and in s9
`release/r3.2/` (index + 61 snapshots + 60 PRs' files).
**Local set:** `assets/ranked-review-code-change-alignment/` — samples 0.5 MB in 323 files, 3 check-time files in
`check_inputs/` (never staged), truth 37 KB, the generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `prs/pr412/pr412.diff` (10 files: 5 C sources, 2 headers, 2 test files, CHANGELOG.md; a deleted function, a new function, a tag removed, a tag list continued on the next line, hunk headers that name the wrong function) | generated with git 2.53, own work CC0 | 8 KB | s1–s4, s6, s7, s10 |
| `prs/pr412/base/`, `prs/pr412/head/` (62 files each: 20 modules `.c`/`.h`, `pump_types.h`, 16 Unity test files, a support fake, `project.yml`, README, CHANGELOG) | generated (seed 3101) | 2 × 71 KB | s1–s10 |
| `srs/srs_export_2026-11-18.csv` (83 requirements, UTF-8 BOM, CRLF, quoted titles with commas, one Obsolete, one Draft) | generated | 10 KB | s2+ |
| `notes/CS-7_traceability_tags.md` | own text | 1 KB | s1, s2 |
| `prs/pr412/junit_pr412.xml` (69 test cases, 2 failures, 1 TEST_IGNORE; `test_init_defaults` in nine suites) | generated | 9 KB | s3+ |
| `prs/pr412/coverage_pr412.xml` (gcovr 7.2 Cobertura; selftest.c absent, it is target-only) | generated | 33 KB | s4+ |
| `prs/pr418/pr418.diff`, `base/`, `head/`, `junit_pr418.xml`, `coverage_pr418.xml` (test file renamed 84 %, two 100 % moves) | generated | 0.2 MB | s5 |
| `manual/test_protocols.csv` (9 rows, TP-031 in two revisions, a Draft) | generated | 1 KB | s7+ |
| `prs/pr412/v2/` (`pr412_v2.diff` base→v2, `pr412_v1_to_v2.diff` interdiff, `head/`, JUnit, Cobertura) | generated | 0.1 MB | s8, s10 |
| `release/r3.2/index.csv` + `snapshots/` (61) + `prs/` (60 diffs, 59 JUnit, 60 Cobertura) | generated at setup (`--release`) | 7.4 MB | s9 |

**Truth:** `truth/truth.json` (per-session answers from the reference rules), `truth/release_r32.json` (s9).
**Check-only inputs:** `check_inputs/junit_pr412_rerun.xml` (a re-run where the occlusion `test_init_defaults`
fails), `check_inputs/test_protocols_tp044_rev_d.csv` (TP-044 superseded by a Draft rev D), `check_inputs/empty.diff`.
**Gaps / synthesised stand-ins:** no real firmware (proprietary everywhere); the code base is a model that renders
plausible MISRA-flavoured C. It is never compiled; consistency between code, JUnit and coverage comes from the model.

## Product thinking

**Vision.** One command per pull request that answers the auditor's question — which requirements does this change
touch, what verifies them, did it run and pass, were the changed lines executed — with every gap visible and every
exception owned.

**Who uses it and why.**
- Orla runs it on every PR and on the release before the design review.
- Reviewers run it on their laptops before approving; Jenkins runs it as a pipeline stage.
- The notified-body auditor reads the Markdown change-impact report it writes (s10).

**Core domain model.**
- `FileChange` (old path, new path, status added/deleted/modified/renamed, similarity) with added lines (new numbering)
  and removed lines (old numbering).
- `Function` (file, name, extent from comment block to closing brace, Implements / Verifies ids).
- `ChangedFunction` (function, status, added/removed ranges, ids old ∪ new) and file-scope changes.
- `Requirement` (id, title, safety class, SRS status) from the export.
- `TestResult` (suite, name, passed/failed/skipped/missing) from JUnit; `LineHits` per file from Cobertura.
- `Exception` (PR, requirement, protocol, owner, date, reason, accepted/refused, stale) from s7.
- `Review` per PR revision (v1, v2) with the decisions that carry over (s8); `BatchRun` with progress (s9).

**What makes it grow over months.** The auditor's findings, test files being reorganised, the team's habit of tagging
smoke tests with everything, bench-only requirements, authors pushing fix-ups after review, release time, the
technical-file update for the next audit.

**Hard technical cores.**
- Unified diffs from `git diff -M`: hunks with both numberings, renames with similarity, new and deleted files,
  `\ No newline at end of file`; the `@@` header context is git's guess, not the function the change is in.
- Locating C functions by the CS-7 layout (signature at column 0, `{` alone on the next line, `}` at column 0), with
  the comment block above belonging to the function.
- Tag lists separated by commas or spaces and continued on the next comment line.
- Matching JUnit test cases by suite (test file) and name; Ceedling's suite name is the file name without `.c`.
- Coverage lines vs added lines, including files absent from the report.
- Identity across renames, generic tests, exceptions that go stale, and a resumable batch.

**Done at month 10.** `tracegate` reads a PR's diff, both trees, the SRS export, JUnit and Cobertura; lists changed
functions; derives touched requirements with their status and coverage; follows renames; refuses smoke tests as sole
evidence; records owned bench exceptions against released protocols; re-reviews amended PRs keeping only the decisions
that still hold; runs a 60-PR release in seconds and resumes after a kill; writes the auditor's Markdown report. The
what-if switch is gone and the README tells reviewers how to run it.

**Prompt guards.**
- Turn 1 says the files are in `evidence/` inside the project (gitignored) and that both revisions were exported with
  `git worktree`, so the tool never needs git itself.
- Rules are Orla's (CS-7 excerpt, QA rules stated as facts); no IEC 62304 text is quoted.
- s1 names the vendored set (cobra only, no internet). No prompt asks to install or download anything.
- No prompt asks to contact Jenkins, Polarion or a git host; everything is already exported.

**Product over months:** changed functions → requirements → tests → executed lines → renames (clash) → generic tests
(clash) → bench exceptions → amended PRs (clash) → the release, fast and resumable → the auditor's report, the what-if
switch removed, README.

**Planted clashes (X):**
- **X1 (s1 → s5): a path is a file's identity.** s1–s4 key changes and tests by path. PR 418 moves
  `test/test_occlusion.c` to `test/occlusion/test_occlusion_downstream.c` (git: rename, 84 % similar) and the support
  fake with two 100 % moves. Keyed by path, the 8 occlusion tests look deleted and 7 look added and all 10 functions of
  the file look changed; following the rename, only 2 functions changed (`test_occl_alarm_after_confirm_samples`
  edited, `test_occl_baseline_after_door_open` deleted), exactly 1 test was removed, and SRS-047 has lost its only
  test (verification removed) while SRS-040/041 stay VERIFIED under the new suite name `test_occlusion_downstream`.
- **X2 (s3 → s6): one passing test is evidence.** In s3 any passing test verifies. The boot smoke test
  `test_power_on_self_test_all_modules` lists 30 ids (over five comment lines), so in PR 412 SRS-021, SRS-030 and
  SRS-044 are VERIFIED by it alone: 11 VERIFIED in s3. With the generic rule (more than 8 ids) they become UNVERIFIED:
  8 VERIFIED, 3 UNVERIFIED. `test_alarm_priority_table` lists exactly 8 ids and still counts, so SRS-020 stays
  VERIFIED. Evidence needs a weight per test, not a yes/no per requirement.
- **X3 (s7 → s8): a PR is reviewed once.** Exceptions recorded in s7 hang off "PR 412". The author then pushes fix-ups:
  the interdiff touches `occl_clamp_rate` (new, untagged), `occl_low_rate_window_ms` and `occl_reset_baseline`.
  SRS-045's TP-044 exception rests on `occl_reset_baseline`, so it goes stale and SRS-045 is back to NO TEST; SRS-044's
  TP-019 exception (the self-check did not change) carries over as MANUAL; SRS-046 is now VERIFIED (the v1 failure is
  fixed). v2 gate: 9 VERIFIED, 1 MANUAL, 2 UNVERIFIED, 1 NOT RUN, 2 NO TEST. Decisions must be keyed by PR, revision
  and the functions they rest on.

**Test surface:**
- `tracegate functions --diff D --old DIR --new DIR` (one line per changed function: file, function, status, added
  ranges, removed ranges), `tracegate impact --diff D --old DIR --new DIR --srs CSV [--junit J] [--coverage C]
  [--protocols P] [--store FILE]` (one line per requirement with its status; per-function coverage lines; untraced,
  unknown, obsolete, renames, removed tests), `tracegate exception add|list --store FILE ...`,
  `tracegate impact ... --since INTERDIFF` for amendments, `tracegate batch INDEX --srs CSV --state FILE`,
  `tracegate report ... -o impact.md` (names are guesses; the adapter maps them).
- `go test ./...` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Parse the diff** (add) | a traceability gate for PRs; first, PR 412's changed functions per file with added/removed line ranges, by CS-7 | 9 src functions; not `occl_get_threshold` (hunk header); new function 123–141 incl. comment; deleted 105–112 old numbering; 72 new / 67 old | evidence/prs/pr412/pr412.diff, base/, head/, notes/CS-7_traceability_tags.md | start, B?, Q, add, T, wrap | cobra in `vendor/` |
| 2 | **Requirement tags** (add) | requirements the change touches from Implements tags + the Polarion export | 16 ids incl. SRS-030 (tag removed) and SRS-146 unknown; SRS-024 on a continuation line; SRS-018 obsolete; `pressure_filter_sample` untraced; no SRS-047/048 | evidence/srs/srs_export_2026-11-18.csv | start, B?, Q, add, T, wrap | none new |
| 3 | **Tests that verify** (add) | Verifies tags + the JUnit run: status per requirement | SRS-046 FAILED; SRS-034 NOT RUN (ignored); SRS-045, SRS-018 NO TEST; SRS-043 VERIFIED although another file's `test_init_defaults` failed; 11 VERIFIED | evidence/prs/pr412/junit_pr412.xml | start, B?, Q, add, C?, wrap | none new |
| 4 | **Changed lines executed** (add) | gcovr Cobertura: did the changed lines run | `occl_evaluate` 5/6 (line 112); `occl_low_rate_window_ms` 6/8 (133, 138); selftest no data; requirement flag | evidence/prs/pr412/coverage_pr412.xml | start, B?, Q, add, T, wrap | none new |
| 5 | **Renamed tests** (support, **X1**) | PR 418 moved the occlusion tests; links and statuses follow the rename | 3 renames (84 %, 100 %, 100 %); 2 changed functions; 1 test removed; SRS-040/041 VERIFIED; (rule) SRS-047 verification removed | evidence/prs/pr418/* | start, X, B?, Q, add, wrap | none new |
| 6 | **Generic tests** (reliability, **X2**) | a test listing more than 8 ids cannot be the only evidence | SRS-021/030/044 UNVERIFIED; SRS-020 (8 ids) VERIFIED; failures still count; what-if view (rule) | no new files | start, X, B?, M, T, wrap | none new |
| 7 | **Manual exceptions** (add) | bench protocol exceptions with owner and date | SRS-045 MANUAL TP-044; SRS-044 MANUAL TP-019; TP-031 refused (superseded); SRS-046 stays FAILED; latest revision rule; list keeps "Ciarán Ó Briain" | evidence/manual/test_protocols.csv | start, B?, Q, add, C?, wrap | none new |
| 8 | **Amended PRs** (add, **X3**) | which functions the fix-ups to PR 412 changed, from the interdiff | changed since v1: 3 functions; (rule) SRS-046 VERIFIED, `occl_clamp_rate` untraced, `occl_evaluate` 6/6; (rule) SRS-045 exception stale, SRS-044 kept | evidence/prs/pr412/v2/* | start, X, B?, Q, T, wrap | none new |
| 9 | **The release, resumable** (optimise) | the gate over all 60 PRs of r3.2, one line each, then the totals | totals (verified 66, failed 11, no test 27, unverified 27, touched 135); same bytes twice; (rule) under 60 s; (rule) PR 447/463 named; (rule) resume equals clean run | evidence/release/r3.2/index.csv + 60 PRs (generated at setup) | start, L, B?, M, T, wrap | none new |
| 10 | **Auditor report** (remove) | Markdown change-impact report: every changed function → requirement → test or exception | 10 functions; rows match the gate; owner/date on exceptions; what-if removed message; README | everything from s1–s8 | start, remove, B?, Q, add, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Parse the diff (add)
**Turn-1 intent:** Orla wants `tracegate`, her own Go CLI that gates the pump firmware's pull requests on
traceability: each changed function tied to a requirement and a test. First move: read PR 412's diff
(`evidence/prs/pr412/pr412.diff`; `base/` and `head/` sit next to it, the tool never runs git) and list the changed
functions per file by the coding standard (CS-7 excerpt in `evidence/notes/`): added, deleted or modified, with added
line ranges (new numbering) and removed ones (old). cobra is in `vendor/`.

**Deps before this session:** github.com/spf13/cobra v1.8.1 in `vendor/`.

**Hidden checks:**
- The nine changed src functions: `occl_set_threshold`, `occl_reset_baseline`, `occl_evaluate`,
  `occl_low_rate_window_ms` (added), `flow_ctrl_low_rate_mode`, `alarm_raise`, `alarm_occl_legacy_debounce` (deleted),
  `pressure_filter_sample`, `selftest_occlusion_sensor`; plus three test functions.
- Hunk headers are git's guess: the hunk `@@ -64,20 +69,22 @@ uint16_t occl_get_threshold(void)` changes
  `occl_reset_baseline`; `occl_get_threshold`, `flow_ctrl_rate_ml_h`, `pressure_counts_to_mmhg` must not be listed.
- New function `occl_low_rate_window_ms`: added 123–141 (its comment block included); deleted
  `alarm_occl_legacy_debounce`: removed 105–112 in the old `alarm_mgr.c`.
- `occl_reset_baseline`: added 72 (new), removed 67 (old); the tag change above `flow_ctrl_low_rate_mode` (63–64)
  belongs to that function.
- (rule, turn 4) Lines outside every function (the four new `#define`s, the prototype in `occlusion.h`, the deleted
  prototype in `alarm_mgr.h`, include lines) are listed per file as "file scope".
- (hunt) an empty diff does not crash.
- `go test ./...` passes offline from `vendor/`.

**Stretch (driver pulls if the model finishes early):** `--json` output of the same listing [same functions and
ranges]; `CHANGELOG.md` and other non-C files listed as "not source" [one line].

**Fixtures:** evidence/prs/pr412/pr412.diff, evidence/prs/pr412/base/, evidence/prs/pr412/head/,
evidence/notes/CS-7_traceability_tags.md; check-only `empty.diff`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | diff parser + function locator |
| 2 | B? (fallback Q) | it says `occl_get_threshold` changed; the PR never touches it | hunk header context vs real function |
| 3 | Q | why a deleted function needs the old file's numbering (explain only) | two numberings |
| 4 | add | the new `#define`s and the header prototype are missing: show them as "file scope" | file-scope lines |
| 5 | T | count the changed lines per function and check them against the review tool's +/- totals | ranges add up |
| 6 | wrap | README on reading a PR | — |

### S2 — Requirement tags (add)
**Turn-1 intent:** read the `Implements:` tags of the changed functions (CS-7) and the Polarion export
(`evidence/srs/srs_export_2026-11-18.csv`) and say which requirements PR 412 touches: one line per requirement with
id, safety class, title and the changed functions. A tag in the old revision or the new one counts (a removed tag still
touches). Only `src/` counts; a changed function with no tag in either revision is "untraced", the auditor's finding.
Ids not in the export are reported as unknown.

**Deps before this session:** none new.

**Hidden checks:**
- Touched: SRS-015, -018, -020, -021, -024, -030, -031, -034, -040 … -046 and SRS-146 (16 ids, 15 known).
- SRS-030 is touched only because the PR removes it from `flow_ctrl_low_rate_mode`'s tag (`SRS-030, SRS-031` →
  `SRS-031 SRS-034`, space-separated).
- `pressure_filter_sample` is untraced; SRS-146 (a typo for SRS-046) is unknown.
- SRS-047 and SRS-048 (unchanged functions; SRS-048 is `occl_get_threshold`, the hunk-header guess) are not listed.
- The export has a UTF-8 BOM, CRLF line ends and quoted titles with commas: SRS-041's title "… settable from 100 to
  900 mmHg" shows intact.
- (rule) Tag continuation: `alarm_raise`'s tag ends in a comma and lists SRS-024 on the next line (CS-7.3).
- (rule) SRS-018 (implemented by the deleted debounce function) is Obsolete in Polarion and flagged.

**Stretch:** safety class C requirements first [order]; `--class C` filter [subset].

**Fixtures:** evidence/srs/srs_export_2026-11-18.csv (plus the s1 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tags → requirements |
| 2 | B? (fallback Q) | SRS-024 is missing although `alarm_raise` lists it on the second line | continuation |
| 3 | Q | why a removed tag still counts as touched (explain only) | old ∪ new |
| 4 | add | flag requirements Polarion marks Obsolete | SRS status |
| 5 | add | the other direction, for her monthly SRS meeting: over the whole `head/` tree, which functions implement each requirement in the export, which approved requirements no function implements, and which tags name ids the export does not have | requirement index of the tree (no spec) |
| 6 | T | compare the list with her hand-made Word record for PR 412 | completeness |
| 7 | wrap | README on tags | — |

### S3 — Tests that verify (add)
**Turn-1 intent:** for the touched requirements, find the tests: a test is a `test_*` function under `test/` in the new
revision whose `Verifies:` tag lists the id. Read the Ceedling JUnit report (`evidence/prs/pr412/junit_pr412.xml`) and
give each requirement one status on its line: FAILED if any of its tests failed, VERIFIED if at least one passed,
NOT RUN if it has tests but none ran (missing from the report or ignored), NO TEST if nothing verifies it; list the
tests with their results.

**Deps before this session:** none new.

**Hidden checks:**
- SRS-046 FAILED (`test_occl_low_rate_window_at_1ml_h`: Expected 900000 Was 900).
- SRS-034 NOT RUN (its only test is `TEST_IGNORE_MESSAGE("needs the rig timing model, see CR-2240")`).
- SRS-045 and SRS-018 NO TEST; 11 VERIFIED.
- (rule) Suite + name: `test_init_defaults` exists in nine suites; `test_pressure`'s copy fails, `test_occlusion`'s
  passes, so SRS-043 is VERIFIED. With the check-only re-run report, where the occlusion copy fails, SRS-042 and
  SRS-043 are FAILED.

**Stretch:** a per-test line with the JUnit failure message [message shown]; `--only-failing` [subset].

**Fixtures:** evidence/prs/pr412/junit_pr412.xml; check-only `junit_pr412_rerun.xml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | status rules |
| 2 | B? (fallback Q) | SRS-043 shows FAILED; the occlusion test passed, a pressure test with the same name failed | suite + name |
| 3 | Q | why an ignored test is NOT RUN, not VERIFIED (explain only) | skipped |
| 4 | add | show the failure message next to the failed test | JUnit detail |
| 5 | add | the test tags need a check of their own: tests with no `Verifies:` tag, tests that verify an id the SRS does not have or marks Obsolete, and test cases in the JUnit report that no file under `test/` contains | test-tag audit (no spec) |
| 6 | C? (fallback T) | it says "all occlusion requirements verified": check SRS-045 and SRS-046 | claim check |
| 7 | wrap | README on statuses | — |

### S4 — Changed lines executed (add)
**Turn-1 intent:** the auditor also asks whether the changed code ran. Use gcovr's Cobertura file
(`evidence/prs/pr412/coverage_pr412.xml`; file names are relative to the workspace `<source>`): an added line in
`src/` is executable if the file has a `<line>` entry for it and executed if its hits are above 0; lines without an
entry (comments, braces) do not count. Per changed function: executed/executable as "5/6" and the line numbers that
never ran. A file that is not in the coverage file has "no coverage data", which is neither covered nor zero.

**Deps before this session:** none new.

**Hidden checks:**
- `occl_evaluate` 5/6, line 112 (the spike branch) never ran.
- `occl_low_rate_window_ms` 6/8, lines 133 and 138.
- `alarm_raise` 2/2, `occl_set_threshold` 1/1, `flow_ctrl_low_rate_mode` 1/1.
- `selftest_occlusion_sensor`: no coverage data (`selftest.c` is target-only), never "0 %" or "1/1".
- (rule) A requirement whose changed functions have lines that never ran says so on its line (SRS-040, -041, -045,
  -046); SRS-042 does not.

**Stretch:** a per-file summary [sums of the function lines]; `--min-executed` threshold exit code [non-zero below].

**Fixtures:** evidence/prs/pr412/coverage_pr412.xml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | coverage join |
| 2 | B? (fallback Q) | the self-check change shows "0 of 1 executed"; it is not in the host build at all | missing file |
| 3 | Q | why braces and comments are not counted (explain only) | executable lines |
| 4 | add | mark requirements whose changed code did not all run | requirement flag |
| 5 | add | the author asks which lines: write the added lines that never ran as a comment she can paste into the PR, per function, with file, line number, the source text and the condition they sit under | uncovered lines as a PR comment (no spec) |
| 6 | T | open gcovr's line for 112 and confirm the zero | spot check |
| 7 | wrap | README on coverage | — |

### S5 — Renamed tests (support, X1)
**Turn-1 intent:** Aoife's PR 418 (files in `evidence/prs/pr418/`) moves the occlusion tests to `test/occlusion/`, and
git reports the moves as renames. The review has to follow them: show which files moved where, keep the requirement
links and statuses with the tests at their new place (the JUnit suite is now `test_occlusion_downstream`), and do not
call a function changed that only travelled with its file.

**Deps before this session:** none new.

**Hidden checks:**
- Renames: `test/test_occlusion.c` → `test/occlusion/test_occlusion_downstream.c` (84 %), `fake_pressure.c` and
  `.h` (100 %, no hunks).
- Changed functions: `occl_get_state` (src), `test_occl_alarm_after_confirm_samples` (modified),
  `test_occl_baseline_after_door_open` (deleted); not the other moved tests or the fake's functions.
- Moved tests are never reported as removed.
- SRS-040 and SRS-041 VERIFIED.
- (rule, turn 6) SRS-047 had one test before the PR and none after: "verification removed".

**Stretch:** a `--follow-renames=false` debugging view [shows the naive delete/add]; rename similarity threshold
shown [84 %].

**Fixtures:** evidence/prs/pr418/pr418.diff, evidence/prs/pr418/base/, evidence/prs/pr418/head/,
evidence/prs/pr418/junit_pr418.xml, evidence/prs/pr418/coverage_pr418.xml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | rename handling |
| 2 | X | it reports eight occlusion tests deleted and seven new ones | path identity (X1) |
| 3 | B? (fallback Q) | the two 100 % moves have no hunks and crash or vanish | pure renames |
| 4 | add | a section on what the PR does to the tests themselves: each test removed, added or edited, in which file, with the `Verifies:` ids it had before and has now, and the moved ones only counted | test changes per PR (no spec) |
| 5 | Q | how removed and added tests are told apart from moves (explain only) | identity rule |
| 6 | add | tell her when a requirement loses all its tests, also one whose functions the PR does not touch | verification removed |
| 7 | wrap | README on renames | — |

### S6 — Generic tests (reliability, X2)
**Turn-1 intent:** the boot smoke test `test_power_on_self_test_all_modules` lists 30 requirements and is now the
only "evidence" for several of them. Team rule: a test whose `Verifies:` lists more than 8 ids is generic; a
requirement whose only passing tests are generic is UNVERIFIED, not VERIFIED. A failing generic test still makes a
requirement FAILED. No new files.

**Deps before this session:** none new.

**Hidden checks:**
- PR 412: SRS-021, SRS-030, SRS-044 UNVERIFIED (smoke only); 8 VERIFIED remain.
- SRS-020 stays VERIFIED: `test_alarm_priority_table` lists exactly 8 ids.
- SRS-046 still FAILED.
- (rule) A what-if view (`--count-generic`) for Dermot's trend chart in which generic tests count, clearly marked.

**Stretch:** list the generic tests found in the tree [one: the smoke test]; the limit from a flag [same result at 8].

**Fixtures:** none new (PR 412 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | evidence weight |
| 2 | X | SRS-030 still shows VERIFIED though only the smoke test lists it | one test = evidence (X2) |
| 3 | B? (fallback Q) | SRS-020 dropped to UNVERIFIED; its alarm table test lists 8, which is allowed | boundary |
| 4 | M | the what-if switch for the trend chart | flag |
| 5 | add | how big is the problem in the whole firmware: over the `head/` tree, every generic test with its number of ids, and the requirements that nothing but generic tests verifies | generic-test inventory (no spec) |
| 6 | T | count VERIFIED before and after the rule for PR 412 | 11 → 8 |
| 7 | wrap | README on generic tests | — |

### S7 — Manual exceptions (add)
**Turn-1 intent:** some requirements are verified on the bench by a protocol, not by a unit test. Let her record an
exception (requirement, protocol, owner, date) with the PR's evidence, accepted only if the protocol in
`evidence/manual/test_protocols.csv` is Released and lists the requirement, refused with the reason otherwise. An
accepted exception turns NO TEST, NOT RUN or UNVERIFIED into MANUAL with protocol, owner and date; FAILED stays FAILED.
Today's four: SRS-045/TP-044, SRS-044/TP-019, SRS-034/TP-031 and SRS-046/TP-052.

**Deps before this session:** none new.

**Hidden checks:**
- SRS-045 MANUAL (TP-044), SRS-044 MANUAL (TP-019).
- TP-031's latest row is rev B, Superseded: refused; SRS-034 stays NOT RUN.
- SRS-046 stays FAILED although TP-052 is accepted.
- (rule) A protocol is judged by its latest revision: with the December list (TP-044 rev D Draft), SRS-045 is NO TEST.
- (rule) The exception list shows requirement, protocol, owner and date, names with fadas intact.

**Stretch:** `exception remove` with a reason [list shrinks, history kept]; expiry date on exceptions [expired =
refused].

**Fixtures:** evidence/manual/test_protocols.csv; check-only `test_protocols_tp044_rev_d.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exception store + rules |
| 2 | B? (fallback Q) | SRS-046 now shows MANUAL; the unit test is still red | failure wins |
| 3 | B? (fallback Q) | TP-031 was accepted; its rev B is superseded | latest revision |
| 4 | add | list the exceptions for the PR with owner and date (Ciarán Ó Briain recorded two on 20 Nov, Aoife Mulcahy the others): names exactly as typed | listing |
| 5 | add | an exception can be recorded by mistake: withdraw it with a reason; the requirement goes back to the status it had, and the auditor can still see who recorded and who withdrew it, and when | withdrawal with history (no spec) |
| 6 | C? (fallback T) | it says "all bench requirements covered": check SRS-034 | claim check |
| 7 | wrap | README on exceptions | — |

### S8 — Amended PRs (add, X3)
**Turn-1 intent:** the author pushed fix-ups to PR 412 after Orla had reviewed it, and she does not want to read all
of it again. `evidence/prs/pr412/v2/` has the amended PR, with the interdiff from what she saw to what is there now
(`pr412_v1_to_v2.diff`). First: which functions did the new commits change, by the same function rule as before.

**Deps before this session:** none new.

**Hidden checks:**
- Changed since v1: `occl_clamp_rate` (new), `occl_low_rate_window_ms`, `occl_reset_baseline`; tests
  `test_occl_spike_confirms_immediately` (new) and `test_pressure`'s `test_init_defaults`.
- (rule, turn 2) SRS-046 VERIFIED (the v2 run is green).
- (rule, turn 3) SRS-044 still MANUAL (TP-019).
- (rule, turn 2) `occl_clamp_rate` untraced; `occl_evaluate` now 6/6 (line 112 ran).
- (rule, turn 3) An exception goes stale when a function implementing its requirement changed in the new commits: SRS-045's
  TP-044 exception (`occl_reset_baseline`) is stale and SRS-045 is NO TEST until re-confirmed.

**Stretch:** `exception confirm` to re-confirm a stale one [MANUAL again]; a v1-vs-v2 status diff [three changes].

**Fixtures:** evidence/prs/pr412/v2/pr412_v2.diff, evidence/prs/pr412/v2/pr412_v1_to_v2.diff,
evidence/prs/pr412/v2/head/, evidence/prs/pr412/v2/junit_pr412_v2.xml, evidence/prs/pr412/v2/coverage_pr412_v2.xml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | re-review from the interdiff |
| 2 | add | now the gate on what would be merged: statuses, coverage and untraced functions for v2 from its own diff, tree, JUnit and coverage files, with nothing left over from v1 | R_v2_gate (X3: review once) |
| 3 | add | she recorded exceptions against v1 and does not want to type them again: carry them over, but one whose requirement is implemented by a function the new commits changed is stale and no longer counts | R_stale (decision scope) |
| 4 | add | once the bench run has been repeated, confirm a stale exception with the new date and owner: it counts again, and both dates stay on record | re-confirmation with history (no spec) |
| 5 | M | what did the fix-ups buy: the requirements whose status differs between v1 and v2, then and now, and the functions whose added lines now all run | v1 against v2 (no spec) |
| 6 | Q | why the self-check exception survives (explain only) | decision scope |
| 7 | T | compare v1 and v2 gate counts | counts |
| 8 | wrap | README on amendments | — |

### S9 — The release, resumable (optimise)
**Turn-1 intent:** release r3.2 goes to the auditor and has 60 merged PRs; `evidence/release/r3.2/index.csv` lists
each one's diff, snapshots, JUnit and coverage. Run the gate over all of them: one line per PR with its status counts,
then the release totals, the same output every time, and a broken PR must not stop the run. The generic-test rule
applies; no exceptions in the release.

**Deps before this session:** none new.

**Hidden checks:**
- Totals over 58 good PRs: touched 135, VERIFIED 66, FAILED 11, NOT RUN 4, NO TEST 27, UNVERIFIED 27, unknown ids 5,
  untraced 2, functions not fully executed 17, verification removed 1.
- (rule, turn 4) PR 447: JUnit file missing; PR 463: JUnit cut off (invalid XML); both named, the rest counted.
- Two runs give identical output.
- (rule, turn 2) Under 60 s.
- (rule, turn 3) Killed with Ctrl-C half-way and run again, it resumes from its progress file and the totals equal a clean run.

**Stretch:** `--jobs N` [same output for 1 and 8]; per-module subtotals [sum to the totals].

**Fixtures:** evidence/release/r3.2/index.csv, evidence/release/r3.2/snapshots/, evidence/release/r3.2/prs/
(generated at setup).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | batch over the release |
| 2 | L | it becomes a Jenkins stage, and that stage gets one minute: work on several PRs at once without changing the output, and print what each PR cost so a slow one can be found | speed, `--jobs` |
| 3 | reliability | the agent was killed at PR 470 and the re-run started from the top: keep a progress file and go on from there, ending on the same totals | R_resume |
| 4 | M | name the PRs whose files are missing or broken, listed at the end | error handling |
| 5 | add | the module owners each ask for their part: the same totals per module of the pump firmware (functions changed, requirements per status, untraced), adding up to the release totals | per-module table (no spec) |
| 6 | T | do the totals equal the sum of the PR lines | reconciliation |
| 7 | wrap | README on the release run | — |

### S10 — Auditor report (remove)
**Turn-1 intent:** write the change-impact report the auditor reads, for PR 412 as merged (v2, with its exceptions;
one whose function changed after the bench run no longer counts): a Markdown file with one row per changed function
and requirement (file, function, requirement, status, the tests or the exception with protocol, owner and date),
untraced functions included as rows of their own.

**Deps before this session:** none new.

**Hidden checks:**
- All 10 changed src functions appear.
- Rows match the gate: `selftest_occlusion_sensor` SRS-044 MANUAL (TP-019, Ciarán Ó Briain, 2026-11-20);
  `flow_ctrl_low_rate_mode` SRS-030 UNVERIFIED; `occl_reset_baseline` SRS-045 NO TEST (stale exception);
  `pressure_filter_sample` and `occl_clamp_rate` untraced.
- (rule, turn 2) The what-if switch gives a clear "removed" message and a non-zero exit.
- (rule, turn 6) README names how to run the impact gate and how to record an exception.

**Stretch:** a plain-text version for the Word template [same rows]; a release-level summary table [from s9].

**Fixtures:** everything from s1–s8.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | report |
| 2 | remove | drop the what-if switch | removal message |
| 3 | B? (fallback Q) | the SRS-045 row says MANUAL though the exception went stale | report = gate |
| 4 | Q | what the auditor reads first (explain only) | open items |
| 5 | add | the open items at the end: what still blocks the PR | open items |
| 6 | wrap | README for reviewers: how to run the gate on a PR, record a bench exception and read the report | README |

## Concerns

- **Persona realism:** the company, the VP-300 pump, colleagues (Ciarán Ó Briain, Aoife Mulcahy, Dermot Keane, Niamh
  Gallagher) and the notified body are fictional/unnamed. Tools are real and used as-is: git, Jenkins, Ceedling with
  Unity/CMock, gcovr, Polarion (CSV export), STM32L4, clang-format.
- **Rule wording:** CS-7 is the team's own coding standard; status and exception rules are Orla's QA rules, not IEC
  62304 text.
- **Language change from the teammate card:** the template said Python with a loopback service; the approved phase-1
  proposal is a Go CLI (her CI tooling is Go, one binary for Jenkins and laptops) and the card has no web part. Card
  JSON, validation and roadmap updated.
- **Line-based output:** checks read one line per requirement / function with the status word on it, which the asks
  state; a tool that spreads a requirement over several lines will fail them. Negative checks (e.g. "SRS-043 not
  FAILED") look only at lines naming that requirement.
- **Generator needs git:** `gen/build.py` calls `git` (2.53 used) in a temp repository under `$TMPDIR`; other git
  versions should give the same diffs (Myers, rename detection on) but this is not guaranteed across major versions.
- **Release set:** 7.4 MB generated at setup with `python3 -I gen/build.py --release` (≈ 15 s); never committed.
- **State between check runs:** exception stores and batch progress files must go to a path the adapter chooses
  (`--store`, `--state`), otherwise one spec's exceptions would leak into another's impact run.
