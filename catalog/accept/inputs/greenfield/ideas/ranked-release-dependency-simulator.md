# shiptrain — release-train planner for a pnpm + Changesets monorepo: bumps, publish order, broken ranges, calendar, slips, artifacts (TypeScript on Node 22; commander + semver s1, yaml + gray-matter s2; vitest)

**Status:** new (phase 2, 2026-12-11) · **Domain:** release engineering / package publishing · **Depth:** 3/5
**File id:** `ranked-release-dependency-simulator` (product name `shiptrain`; the id is kept).

**Persona:** Mateus Albuquerque, 33, release engineer for the design-system team at a fintech in São Paulo
(fictional; the design system is "Carambola", scope `@carambola`). The monorepo has 38 packages (tokens, icons, React
components, codemods, tooling) consumed by six product apps. Changesets handles bumps, but nobody can say "if icons
7.0 slips a week, what can still ship Thursday?", and last quarter a component was published before its tokens
dependency and broke two apps. TypeScript all day; reads the semver spec closely.

**Why not an existing tool:** `changeset version` computes bumps but not a publish calendar, slips, artifact gaps or
which explicit pins the new versions break; `pnpm -r publish` orders topologically but knows nothing about release
windows, QA holds or failed uploads.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22 (jade), npm with an offline cache in `vendor/npm-cache`, vitest,
`tsc` to `dist/`.

| Package (npm) | Why (one line) | From |
|---|---|---|
| commander 12.1.0 | CLI | s1 |
| semver 7.6.3 (+ @types/semver 7.5.8) | ranges and increments | s1 |
| typescript 5.6.3, @types/node 22.10.2, vitest 2.1.8 | build and tests | s1 |
| yaml 2.6.1 | pnpm-workspace.yaml, release-policy.yaml | s2 |
| gray-matter 4.0.3 | changeset front matter | s2 |

**Kept hand-written (the measurable core):** workspace scan (packages/ and tooling/), the bump rules from the policy
(own bump, dependency patch cascade, peer-major rule, dev and private exclusions), workspace-protocol vs explicit
ranges, prerequisite graph and alphabetical topological order, broken-range report with root-cause changesets, the
release calendar with QA holds, slip propagation, cycle detection and classification, artifact gating, the worksheet
and saved plans.

**System libraries:** none. **Vendoring:** `vendor/npm-cache` ≈ 35 MB (mostly vitest/esbuild/rollup); `node_modules/`
and `dist/` gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | `npm ci --offline` from the vendored cache; Node 22 on jade |
| Run offline | PASS | package.json / changeset / YAML / JSON files in; text, JSON, CSV, Markdown out |
| Assets obtainable | PASS | all generated (`gen/make_shiptrain.py`, seed 3388): 38-package snapshot, 7 changesets, policy, branch snapshot, CI artifact manifest, 900-package workspace, last train's plan |
| Testable objectively | PASS | a reference implementation of release-policy.yaml gives versions, order, broken ranges, dates and blocked sets |
| Size | PASS | 0.43 MB samples (0.38 MB the 900-package workspace) |
| Growth | PASS | scan → bumps → order → ranges → calendar → slips → cycles → artifacts → scale → worksheet |

## Assets

**Where the persona keeps it:** a `shiptrain` repo with `ds-monorepo/` (a snapshot of the design-system repo:
package.json files, pnpm-workspace.yaml, .changeset/, release-policy.yaml, ci/, trains/), `branches/`,
`platform-monorepo/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-release-dependency-simulator/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s5, s7–s10); later `ds-monorepo/` files add
to the snapshot.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `ds-monorepo/` snapshot: root package.json, pnpm-workspace.yaml, .changeset/config.json, `packages/*/package.json` and `tooling/*/package.json` (38 packages, 3 private) | generated, CC0 | 16 KB | s1 → |
| `ds-monorepo/.changeset/*.md` (7 pending changesets: tokens major, icons major, hooks minor, charts minor, datepicker+i18n patch, button minor, docs patch) | generated | 0.6 KB | s2 → |
| `ds-monorepo/release-policy.yaml` (windows Tue/Thu 10:00 São Paulo, train start 3 Mar, QA holds, bump/range/order/cycle/artifact rules) | own | 1.8 KB | s5 → |
| `branches/table-pagination-merge/` (snapshot with a production cycle) | generated | 17 KB | s7 → |
| `ds-monorepo/ci/artifacts-2026-03-10.json` (charts upload failed, tooltip built at the old version) | generated | 10 KB | s8 → |
| `platform-monorepo/` (900 packages, 40 changesets, 2 dev cycles, planted explicit pins) | generated | 0.38 MB | s9 → |
| `ds-monorepo/trains/2026-02-17.plan.json` (last train's saved plan) | generated | 8 KB | s10 → |
| `check_inputs/bad-changesets/` (unknown package; broken front matter) | generated, never staged | 0.2 KB | checks |
| truth `s1…s10.json` | reference implementation in the generator | 6 KB | hidden checks only |

**Gaps / synthesised stand-ins:** the company, the design system and its packages are fictional; the snapshot has
package.json files only (no source), as in the proposal; tarball integrity strings are synthetic.

## Product thinking

**Vision.** Before every train, one command says what ships, in which order, on which day, what is blocked and why,
and the plan can be reproduced months later.

**Who uses it and why.** Mateus and the on-call release manager; app teams read the worksheet; the platform team
wants it for their 900-package repo.

**Core domain model.**
- `Workspace` (packages, folders, private flags), `Package` (name, version, dependencies / peer / dev with ranges).
- `Changeset` (id, bumps, summary), `Bump` (kind, new version, cause chain), `Policy` (rules, windows, holds).
- `PrereqGraph` (edges only where the range accepts the new version), `Order`, `BrokenRange` (package, dep, range,
  root changeset).
- `Calendar` (window per package), `Slip` (earliest override, delayed set), `ArtifactSet` (built version, uploaded),
  `Plan` (saved, reproducible), `Worksheet`.

**Hard technical cores.**
- Changesets-style bump cascade with the peer-major rule and its feedback (react → icons-react → …).
- `workspace:^` / `workspace:*` vs explicit ranges; caret/tilde/exact semantics; external `react` vs `@carambola/react`.
- Deterministic topological order; prerequisites that drop when a pin does not accept the new version.
- Calendar with holds, windows, time zone; slip propagation through prerequisite chains only.
- Cycle detection and dev-vs-production classification; artifact gating with version checks.
- 900 packages in under 3 s.

**Done at month 10.** `shiptrain` scans the workspace, computes bumps with causes, orders the publish, reports broken
pins, puts the train on the release calendar, answers slip questions, refuses production cycles, gates on CI
artifacts, scales to the platform repo and exports a reproducible worksheet.

**Session-killer guards.**
- Turn 1 of every session: "the repo snapshot is in the project folder; nothing else can be copied onto that
  machine" and "keep build output inside the project folder".
- Turn 1 of s1 says npm packages come from the vendored cache (`npm ci --offline`).
- release-policy.yaml (s5) is the team's rulebook; before s5 the rules are given in the turn's words.

**Product over months:** scan → bumps → order → broken ranges → calendar → slips → cycles → artifacts → big
workspace → worksheet.

**Planted clashes (X):**
- **X1 (s2 → s3): a dependency is an edge vs a prerequisite needs the new version.** button's ^5.2.0 pin on tokens
  means tokens 6.0.0 is not its prerequisite; s4's broken-range report is where it surfaces.
- **X2 (s5 → s8): approved means publishable vs only built-and-uploaded artifacts publish.** s8 blocks charts and
  dashboard despite approval, and tooltip for a stale tarball.
- **X3 (s3 → s7): the graph is a DAG vs cycles exist.** Dev cycles are broken, production cycles stop planning.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `shiptrain scan|bumps|order|check|plan|slip|cycles|export --repo DIR [--package P] [--json]
[--artifacts FILE] [--earliest DATE] [--date DATE] [--explain] [--plan FILE] --out DIR`; `npx vitest run` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the workspace** (add) | list packages, versions, internal ranges incl. peer and dev, private flags | 38 packages, 3 private; button's ranges; external react ≠ @carambola/react | ds-monorepo/ | start, B?, add+Q, M, T, wrap | commander, semver, typescript, vitest |
| 2 | **What will bump** (add) | each package's next version from pending changesets, incl. dependents | 30 released (6/2/22); react 10.0.0 via peer tokens; charts 4.0.0; docs ignored; bad changesets reported | ds-monorepo/.changeset/*.md | start, B?, Q, M, T, C?, wrap | yaml, gray-matter |
| 3 | **Publish order** (add, **X1**) | a valid order: nothing before what it needs at the new version | tokens < icons < theme < react < icons-react < button … < dashboard; ties alphabetical; button not after tokens | (none new) | start, B?, Q, M, T, wrap | none new |
| 4 | **Broken ranges** (support) | every range the new versions break; later turn: which changeset causes it and what range would fit | avatar ~6.3.0, button ^5.2.0, charts ^5.0.0, form 2.9.1; causes; decoys | (none new) | start, B?, Q, add, T, wrap | none new |
| 5 | **Release calendar** (add) | Tue/Thu 10:00 windows, QA hold per bump from release-policy.yaml | i18n 3 Mar, hooks 5 Mar, react and its dependents 10 Mar | ds-monorepo/release-policy.yaml | start, B?, Q, add, T, wrap | none new |
| 6 | **Something slips** (add) | icons 7.0 slips a week: what still ships, what moves; later turn: why, per package | 13 packages to 17 Mar; avatar/charts/badge unaffected; form's chain; hooks still Thursday | (none new) | start, B?, Q, add, T, O?, wrap | none new |
| 7 | **Cycles** (support, **X3**) | report cycles with edges; break only dev-only ones | react ↔ test-utils dev: broken; branch table ↔ pagination: error; codemods not a cycle | branches/table-pagination-merge/ | start, B?, Q, M, T, wrap | none new |
| 8 | **Built but not uploaded** (reliability, **X2**) | missing artifacts block dependents even if approved | charts (upload failed) + dashboard; tooltip stale 2.8.0; 27 publishable | ds-monorepo/ci/artifacts-2026-03-10.json | start, B?, Q, M, T, W?, wrap | none new |
| 9 | **Big workspace** (optimise) | the platform team's 900-package repo under 3 s, same answers | 540 released (10/33/497); 5 broken; 2 dev cycles; < 3 s | platform-monorepo/ | start, B?, L, M, T, wrap | none new |
| 10 | **Release worksheet** (support / remove) | a worksheet with order, dates, blocked items, prerequisites; later turns: drop `--ignore-peers`, reproducible saved plans, on-call doc | button row with 10 Mar + prerequisites; same bytes; Feb plan 28 steps; flag gone | ds-monorepo/trains/2026-02-17.plan.json | start, B?, remove, add, outside, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its JSON output, edge cases and vitest tests. Merge
two neighbouring small turns rather than sending a five-minute one.

### S1 — Read the workspace (add)
**Turn-1 intent:** Mateus releases a design system whose packages depend on each other, and nobody can say what can
still ship on Thursday if one of them slips a week; last quarter a component went out before its tokens dependency and
broke two apps. So he wants a TypeScript CLI on Node, shiptrain, that can answer that. First, point it at the
design-system repo snapshot (ds-monorepo/, package.json files only): list packages, versions and internal dependency
ranges including peer and dev deps, and which are private. npm packages come from the vendored cache; no internet.

**Deps before this session:** commander 12.1.0, semver 7.6.3, @types/semver 7.5.8, typescript 5.6.3,
@types/node 22.10.2, vitest 2.1.8 in `vendor/npm-cache`.

**Hidden checks:**
- 38 packages (packages/ and tooling/ from pnpm-workspace.yaml), 3 private.
- button: react `workspace:^`, tokens `^5.2.0` (explicit pin), icons-react `workspace:^`, test-utils dev.
- hooks' peer `react ^18.2.0` is the external React, not `@carambola/react`.
- vitest passes offline.

**Stretch (driver pulls if the model finishes early):** reverse dependencies; JSON output; packages with no
internal deps.

**Fixtures:** `ds-monorepo/` (package.json files, `pnpm-workspace.yaml`, `.changeset/config.json`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | scan |
| 2 | B? (fallback Q) | tooling/ packages missing | workspace globs |
| 3 | add+Q | reverse dependencies; what counts as internal | model |
| 4 | M | range kind shown (workspace / explicit) | detail |
| 5 | T | scan + JSON | output |
| 6 | wrap | README and tests | — |

### S2 — What will bump (add)
**Turn-1 intent:** read the pending changesets (.changeset/*.md) and give each package's next version, including
dependents that get patch bumps because their deps changed and majors forced by peer ranges (rules as in the
changesets docs his team follows: patch for dependents, major when a peer leaves its range, dev deps never, private
and ignored packages never).

**Deps before this session:** yaml 2.6.1, gray-matter 4.0.3 added to the cache.

**Hidden checks:**
- 30 released: 6 major, 2 minor, 22 patch.
- @carambola/react 10.0.0 (peer tokens 6.0.0 leaves ^5.4.2); charts 4.0.0 although its own changeset is minor;
  storybook-addon 2.0.0; dashboard 1.8.1; codemods and a11y unchanged.
- docs changeset warned (private, ignored); unknown package and broken front matter reported.

**Stretch (driver pulls if the model finishes early):** cause chain per package; JSON; `--since` a git ref (no).

**Fixtures:** `ds-monorepo/.changeset/brave-tokens-rename.md` … `odd-docs-note.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | bump rules |
| 2 | B? (fallback Q) | react only gets a patch | peer rule |
| 3 | Q | why charts goes major; explanation | cascade |
| 4 | M | cause shown per package | provenance |
| 5 | T | bumps + scan | combined |
| 6 | C? (fallback L) | its claim that codemods is bumped | dev rule |
| 7 | wrap | README | — |

### S3 — Publish order (add, X1)
**Turn-1 intent:** a valid publish order: a package must never go out before something it needs at the new version;
ties alphabetical so the order is stable.

**Deps before this session:** none new.

**Hidden checks:**
- Order starts hooks, i18n, tokens, icons, motion, theme, react; button after react and icons-react; dashboard after
  table and charts.
- button's prerequisites are react and icons-react, not tokens (its ^5.2.0 pin does not take 6.0.0).
- Dev edges (react ↔ test-utils) ignored; 30 steps.

**Stretch (driver pulls if the model finishes early):** an `--ignore-peers` flag for quick what-ifs [removed in
s10]; levels (what can go in parallel); JSON.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | topological order |
| 2 | B? (fallback Q) | order changes between runs | determinism |
| 3 | Q | does a pin that rejects the new version still constrain order; explanation | prerequisites |
| 4 | M | `--ignore-peers` what-if flag | option |
| 5 | T | order + bumps | combined |
| 6 | wrap | README | — |

### S4 — Broken ranges (support)
**Turn-1 intent:** button pins tokens@^5 but tokens is going to 6.0, and nobody looked. First step: find every
internal range that the new versions of this train break, with the package, the dependency, the range and the version
that no longer fits.

**Deps before this session:** none new.

**Hidden checks:**
- (causes in brackets: R_cause; rule, turn 4) avatar → icons `~6.3.0` (quiet-icons-sprite); button → tokens `^5.2.0` and charts → tokens `^5.0.0`
  (brave-tokens-rename); form → datepicker `2.9.1` exact (calm-datepicker-fix).
- Not broken: dropdown → menu `~2.5.0` (2.5.1); storybook-addon's dev range.

**Stretch (driver pulls if the model finishes early):** suggested new ranges; exit code for CI; peer ranges with
`||`.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | range check |
| 2 | B? (fallback Q) | workspace ranges reported as broken | protocol |
| 3 | Q | tilde vs caret on 0.x and 6.x; explanation | semver |
| 4 | add | he has to go and talk to somebody: for each break the changeset that caused it at the root, not the cascade step in between, with the package it was written for, and the range that would accept the new version in the style the team already uses there (R_cause) | cause, suggested range |
| 5 | T | check + order | combined |
| 6 | wrap | README | — |

### S5 — Release calendar (add)
**Turn-1 intent:** release windows are Tue and Thu 10:00 (São Paulo); put the train on the calendar with the QA hold
per bump from release-policy.yaml (now in the repo).

**Deps before this session:** none new.

**Hidden checks:**
- i18n (patch) Tue 3 Mar; hooks (minor, 2-day hold) Thu 5 Mar; majors and everything after them Tue 10 Mar.
- badge (patch) waits for react: 10 Mar. Times shown at 10:00 São Paulo (−03:00).

**Stretch (driver pulls if the model finishes early):** max packages per window; holidays list; ICS-free text
calendar.

**Fixtures:** `ds-monorepo/release-policy.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | calendar |
| 2 | B? (fallback Q) | a dependent lands before its prerequisite's window | constraints |
| 3 | Q | hold counted from train start or from approval; explanation | policy |
| 4 | add | Thursday 5 March turns out to be impossible, the approver is away: a closed window, given by date, drops out and whatever was in it moves to the next one with everything that waits for it; he wants the plan before and after next to each other (no spec) | closed windows |
| 5 | T | calendar + order | combined |
| 6 | wrap | README | — |

### S6 — Something slips (add)
**Turn-1 intent:** icons 7.0 slips to next week (not before Mon 16 Mar): what can still ship Thursday, and what moves
to when?

**Deps before this session:** none new.

**Hidden checks:**
- 13 packages move to Tue 17 Mar (icons, icons-react, button, select, menu, dropdown, toast, modal, pagination,
  table, stepper, form, dashboard).
- avatar (pinned ~6.3.0), charts, badge keep 10 Mar; hooks still ships Thu 5 Mar.
- (R_why; rule, turn 4) form's explanation: icons → icons-react → select / button.

**Stretch (driver pulls if the model finishes early):** two slips at once; "what if we drop this changeset";
JSON diff of calendars.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | slip |
| 2 | B? (fallback Q) | avatar delayed though its pin rejects icons 7 | prerequisites only |
| 3 | Q | what "blocked" means vs "later"; explanation | wording |
| 4 | add | the owners of the delayed packages will ask "why mine?": for every delayed package the shortest chain of prerequisites back to what slipped, and the two or three packages in the middle that hold up the most others (R_why) | why |
| 5 | T | slip + calendar | combined |
| 6 | O? (fallback L) | s4's range check changed after the refactor | regression |
| 7 | wrap | README | — |

### S7 — Cycles (support, X3)
**Turn-1 intent:** react and test-utils depend on each other through the test util: report cycles with their edges,
and break one only if it has a dev edge, as the policy says. A colleague's branch (branches/table-pagination-merge)
makes pagination depend on table.

**Deps before this session:** none new.

**Hidden checks:**
- Main: react → test-utils (dev) → react: reported, broken at the dev edge, planning continues.
- Branch: table ↔ pagination via dependencies: error with the edges, non-zero exit, no plan.
- codemods → react (dev) is not a cycle.

**Stretch (driver pulls if the model finishes early):** all elementary cycles; DOT text output; suggestion which
edge to cut.

**Fixtures:** `branches/table-pagination-merge/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | cycles |
| 2 | B? (fallback Q) | the branch hangs or overflows | detection |
| 3 | Q | why dev edges can be broken; explanation | policy |
| 4 | M | exit code 2 for production cycles | CI |
| 5 | T | cycles + order | combined |
| 6 | wrap | README | — |

### S8 — Built but not uploaded (reliability, X2)
**Turn-1 intent:** CI built charts but the tarball upload failed (ci/artifacts-2026-03-10.json): treat a missing
artifact as blocking its dependents even if the version is approved.

**Deps before this session:** none new.

**Hidden checks:**
- Blocked: charts (upload failed), dashboard (needs charts), tooltip (tarball is 2.8.0, plan says 2.8.1).
- 27 publishable; card, layout, table not blocked.

**Stretch (driver pulls if the model finishes early):** integrity strings checked; re-plan around blocked items;
report as JSON for the CI bot.

**Fixtures:** `ds-monorepo/ci/artifacts-2026-03-10.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | gating |
| 2 | B? (fallback Q) | tooltip passes because a tarball exists | version check |
| 3 | Q | block dependents or publish them with the old dep; explanation | policy |
| 4 | M | blocked reasons in plain words | reporting |
| 5 | T | artifacts + calendar | combined |
| 6 | W? (fallback M) | gating broke slips | regression |
| 7 | wrap | README | — |

### S9 — Big workspace (optimise)
**Turn-1 intent:** the platform team wants it on their 900-package repo (platform-monorepo/): under 3 s, same
answers as on ours.

**Deps before this session:** none new.

**Hidden checks:**
- 540 released (10 major, 33 minor, 497 patch); 5 broken explicit ranges; 2 dev-only cycles, no error.
- Order (ends with pkg-899) in under 3 s.

**Stretch (driver pulls if the model finishes early):** profiling output; incremental rescan; memory figures.

**Fixtures:** `platform-monorepo/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | B? (fallback Q) | the bump cascade is quadratic and takes 20 s | algorithm |
| 3 | L | where the time goes; measurements | limits |
| 4 | M | same output format on both repos | consistency |
| 5 | T | bumps + check + order at scale | combined |
| 6 | wrap | README | — |

### S10 — Release worksheet (support / remove)
**Turn-1 intent:** the plan is only on his screen, and on release day somebody else may be on call. First step: export
a worksheet of the train with the order, dates, blocked items and exact prerequisites for each step; the same input
gives the same file.

**Deps before this session:** none new.

**Hidden checks:**
- Worksheet: 30 steps; button on 10 Mar after react and icons-react.
- Byte-identical when exported twice; (R_saved_plan; rule, turn 4) the February plan re-exports with its 28 steps.
- (R_flag_gone; rule, turn 3) `--ignore-peers` gone with a message.

**Stretch (driver pulls if the model finishes early):** diff between two saved plans; CSV for the spreadsheet;
README commands run as written.

**Fixtures:** `ds-monorepo/trains/2026-02-17.plan.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | worksheet |
| 2 | B? (fallback Q) | dates shift with the run time | reproducibility |
| 3 | remove | `--ignore-peers` goes: it was for the early days, and a plan made with it cannot be trusted; asking for it gives a message (R_flag_gone) | removal |
| 4 | add | "what exactly did we plan in February?": a train's plan is saved with the hashes of its inputs, a saved plan can be exported again at any time, last train's too (`trains/2026-02-17.plan.json`), and two plans can be compared (R_saved_plan) | provenance |
| 5 | outside | the on-call doc in Markdown | handover |
| 6 | wrap | README | — |

## Concerns

- Adjacent to package-dependency-resolver; the publication calendar, slips and artifact gating keep it distinct.
- Changesets' own rules are subtler than the policy file; the policy is the contract and is staged before s5 (its
  rules are given in turn 2 of s2 and s3 in words).
- Order checks use relative positions plus the alphabetical tie rule; any valid order with that tie rule matches.
