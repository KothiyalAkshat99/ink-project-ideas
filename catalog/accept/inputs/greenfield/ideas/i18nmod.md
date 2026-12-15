# i18nmod — codemod engine moving a Jakarta marketplace monorepo from its in-house i18n API to an ICU one: formatting-preserving rewrites, catalogs, incremental reruns, explanations (TypeScript, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#28`; audit KEEP: jscodeshift and
ts-morph are engines, not this migration; Indonesian has no plural forms (a trap); H18 made concrete as 50,000
files under a counted parse bound; no wall-clock checks) · **Domain:** developer tooling / codemods (dev · CLI) ·
**Depth:** 4/5 · **Card id:** `i18nmod`

**Persona:** Arif Setiawan (he), 38, staff engineer on the platform team of a Jakarta online marketplace (the
company, its teams and its code are fictional). He has spent ten years on large TypeScript codebases: the web
monorepo, the build, the CI. His team owns the in-house i18n library that 5,000 files call, and the new ICU-based one
that replaces it. He writes clear TypeScript and reviews hard. Engineers across Jakarta, Surabaya and Makassar will
read every diff this tool produces. His weak spots:

- Earlier migrations were sed scripts and regexes, so his first rewriter matches `t(` as text. It touches comments,
  strings, `tracker.t(...)` and a callback parameter named `t`.
- He assumes the Indonesian catalog mirrors the English one, so he expects .one/.other everywhere.
- He keys caches by file timestamp, the way his build scripts do. That is useless after a fresh CI checkout.

**Why not an existing tool:** jscodeshift (with recast) and ts-morph are engines for writing codemods, and
ast-i18n or ember-i18n-to-intl-migrator do one-off migrations for other libraries. None of them knows this API pair,
the catalogs, the barrels, the compat shim or the conflicts. None explains each change or reruns incrementally from
CI. recast's reprinting also changes quotes and parentheses in places reviewers notice. The migration has to be
written either way, and Arif wants it as a tool the platform team can rerun for the next two migrations.

**How Jakarta shapes the product:**
- Indonesian has no grammatical plural. The English catalog needs ICU plural forms; the Indonesian one needs a
  single form, and translators wrote it three different ways.
- Indonesia has three time zones (WIB, WITA, WIT). The date migration must turn implicit WIB and zone codes into
  explicit IANA zones (Asia/Jakarta, Asia/Makassar, Asia/Jayapura).
- The Surabaya team works on Windows, which brings CRLF files and BOMs that must survive byte for byte.
- Code comments, notes and catalog texts are in Indonesian. The merger with a logistics app makes the 50,000-file
  repo.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node.js 24 (`node:test`, `node:fs`, `node:crypto`). The `typescript`
package is also the runtime parser: its scanner and AST give exact positions, and rewrites are in-place text edits
at those positions. No recast and no ts-morph, because reprinting is what loses formatting. One CLI (`i18nmod run |
explain | unused-keys`), compiled with `tsc` to `dist/`.

| Library (pinned) | Why (one line) | From |
|---|---|---|
| typescript 5.6.3 | compiler and the runtime parser (positions for in-place edits) | s1 |
| @types/node 22.10.2 (pulls undici-types 6.20.0) | Node typings (dev) | s1 |

**Offline:** `vendor/npm-cache/` holds the three packages before s1. No prompt asks to install anything.

**Kept hand-written (the measurable core):** binding resolution (imports, aliases, shadowing, barrels, require,
namespaces), the edit plan per rule, in-place splicing that keeps quotes, line endings and BOM, the catalog
migration, the content-hash cache and dependency graph, explain, the mapping data, the unused-keys report.

**System libraries:** none. **Size:** node_modules ≈ 30 MB; dist < 1 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-14 (tsc on the fixture repo not run locally: no TypeScript offline here; see
Concerns).

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | three npm packages from the vendored cache (Node 24 on jade) |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | everything generated: monorepo slice, catalogs, three more repos, edits, the 50k repo |
| Testable objectively | PASS | every file's expected rewrite is built with the file, so hash lists are exact. H2 and H18 use the product's own parse counter with fixed bounds. H17 uses tsc's exit code |
| Size | PASS | 6.4 MB committed (the 5,003-file slice is 2.4 MB of source, truth 2.5 MB, MANIFEST 1.3 MB); the 50k repo is generated (23.6 MB, not committed) |
| Growth | PASS | one package → the slice → field report → CI reruns → explain → CommonJS → mapping as data → shim removal → 50k → unused keys |

## Assets

**Where the persona keeps it:** `repo/`, `repo-mitra/`, `repo-backoffice/`, `repo-laporan/`, `notes/` in the
project folder; `repo-50k/` generated for s9.
**Local set:** `assets/i18nmod/` (see `ASSETS.md`). Regenerate with `python3 -I gen/build_all.py [--big]` (stdlib,
~8 s; `--big` ~25 s).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `repo/`: 5,003-file slice of kedai-web (10 packages, 3 barrels, 67 dynamic-key files), tsconfig, type stubs for @kedai/lang and @kedai/i18n, `locales/en.json`, `locales/id.json` | generated | 2.4 MB | s1– |
| `repo-mitra/` (120 .ts/.tsx, aliases, shadowed t, JSX, CRLF, BOM) | generated | 0.5 MB | s3, s5, s7 |
| `repo-backoffice/` (80 .js/.ts, require, namespaces) | generated | 0.3 MB | s6 |
| `repo-laporan/` (60 files, fmtDate with WIB/WITA/WIT) | generated | 0.3 MB | s7 |
| `repo-50k/` (50,015 files) | generated, not committed | 23 MB | s9 |
| Arif's notes: migration rules, catalogs and dynamic keys, Dimas's report, CI reruns, explain, backoffice, dates, shim removal, scale, unused keys | written for the card | 10 KB | s1–s10 |
| `check_inputs/edits/` (three merged files), `check_inputs/bad/repo-rusak/` | generated, never staged | 3 KB | s1, s4 |
| `truth/` (hash lists for the B and C states, example files, ICU catalogs, explain tables, unused keys, digests) | reference (built with the fixtures) | 2.5 MB | all checks |

## Product thinking

**Vision.** Every engineer opens the migration PR for their package and sees only the lines that had to change.
Each change has a rule they can ask about, every rerun is cheap, and the tool is ready for the next two migrations.

**Who uses it and why.**
- Arif writes and runs it.
- Package owners review its diffs and ask `explain`.
- CI reruns it on every merge.
- Translators get the catalogs and the unused-keys list.

**Core domain model.**
- `Repo`, `SourceFile` (text, EOL, BOM, hash), `Binding` (imported name, local name, source module, kind).
- `CallSite` (callee binding, arguments, positions), `Rule` (id, match, edit), `Edit` (span, replacement).
- `Mapping` (old export → new export, argument transform; data from s7).
- `Catalog` (locale, keys, plural groups), `Cache` (content hash, dependencies, result).
- `Explanation` (location → rule, reason), `Stats` (files parsed).

**Hard technical cores.**
- Binding-aware rewriting with byte-exact preservation.
- Catalog semantics across languages.
- A correct incremental cache with dependency invalidation.
- Explanations tied to original lines.
- Removing a compatibility layer without breaking the type check.
- Single-parse scaling to 50,000 files.

**Done at month 10.** `i18nmod` migrates any package or the merged repo in one parse per file. It keeps every byte
it does not need to change, explains every line, reruns in seconds from CI, has migrated dates from the mapping data,
has removed the shim, and reports dead catalog keys.

**Prompt guards.** Turn 1 of every session names the fixture folders and the build commands. Prompts quote what Arif
sees (a reviewer's comment, a diff full of CRLF changes, CI parsing 5,000 files, a tsc error), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s8): the compat shim.** Dynamic keys stay on a shim so @kedai/lang can be dropped from package.json.
  The registry deletion removes the shim and its last callers.
- **X2 (s1 → s3): text-level matching.** Passes on promo's clean files, fails on mitra's aliases, shadowing and
  CRLF.
- **X3 (s2 → s4): mtime cache.** Looks fine locally, reparses everything in CI.
- **X4 (s1 → s7): rules in code.** Fine for one migration; the date migration needs the mapping as data.

**Test surface (GUESSES until built):**
- `node dist/cli.js run <path> --repo <repo> [--dry-run] [--cache D] [--stats]`
- `node dist/cli.js explain <repo> <path>:<line>`
- `node dist/cli.js unused-keys <repo> --csv`
- `node --test dist/`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **One package, formatting kept** (add; X2, X4 planted) | rewrite promo in place; a dry run and a per-rule summary follow in later turns | promo byte-exact; example exact; dry run no-op; broken files | `repo/`, `notes/migrasi.md` | B comment rewritten, B quotes changed | typescript, @types/node |
| 2 | **Plurals, catalogs and dynamic keys** (add; X1, X3 planted) | plurals and barrels over the whole slice; the ICU catalogs and the shim for dynamic keys follow in later turns | slice exact; plural/dynamic examples; catalogs exact; dropped listed | `repo/locales/*.json`, `notes/katalog_dinamis.md` | B Indonesian .one kept | none |
| 3 | **The mitra-app report** (reliability; X2) | fix what the mitra report lists (aliases, shadowing, JSX, CRLF/BOM); the slice unchanged | mitra byte-exact; slice unchanged | `repo-mitra/`, `notes/dimas_mitra_2025-09-03.txt` | B BOM lost, B (t) => rewritten | none |
| 4 | **Reruns from CI** (optimise, **H2**; X3) | a content-keyed cache for CI reruns, --stats with the number of files parsed | rerun = full run; parses ≤ 3 + 146 | `notes/rerun_ci.md` | B mtime cache, B barrel change missed | none |
| 5 | **Why did this line change** (add, **H13**) | explain a line: the rule id first, then a short reason | 19 locations give the right rule | `notes/explain.md` | B line numbers after the rewrite | none |
| 6 | **CommonJS and namespaces in backoffice** (support) | require and namespace forms | backoffice byte-exact; slice unchanged | `repo-backoffice/`, `notes/backoffice.txt` | B {t: ...}.t touched | none |
| 7 | **The mapping as data, and dates** (refactor; X4) | the old-to-new mapping as data, today's migration unchanged; fmtDate → formatDate as the first new entry follows in a later turn | laporan exact; slice and mitra unchanged | `repo-laporan/`, `notes/tanggal.md` | B WITA as Jakarta | none |
| 8 | **The shim goes** (remove, **H17**; X1) | msgDynamic; delete shim; tsc passes | slice exact (C); no shim; tsc 0 | `notes/shim.md` | O template literal keys | none |
| 9 | **The merged 50,000-file repo** (optimise, **H18**) | one parse per file | digest exact; parses ≤ files | `repo-50k/` (generated), `notes/skala.md` | B graph pass reparses | none |
| 10 | **Keys nobody uses** (add) | the catalog keys no code uses, as a report | report exact | `notes/kunci_tak_terpakai.md` | B dynamic prefixes ignored | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job.

### S1 — One package, formatting kept (add; X2, X4 planted)
**Turn-1 intent:** About 5,000 files of the web monorepo still call the in-house `@kedai/lang`, and the platform
team has the ICU-based `@kedai/i18n` ready to replace it. Arif starts `i18nmod`, a TypeScript CLI, so that every
call can move without wrecking anyone's diff. First move: it rewrites the promo package of the kedai-web slice
(`repo/packages/promo`) from `@kedai/lang` to `@kedai/i18n` by `notes/migrasi.md` (R1–R3). Only callee names and
imports change, and everything else stays byte for byte. The TypeScript compiler and Node typings are in
`vendor/npm-cache/`.

**Hidden checks:** promo byte-exact (308 of 500 files change). One example file exactly. Turn 2: a dry run changes
nothing. Hunt: a cut-off file and a binary file do not crash the run.

**Fixtures:** `repo/`, `notes/migrasi.md`; check-only `check_inputs/bad/repo-rusak/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rewrite promo | byte-exact |
| 2 | add | --dry-run | R_dry |
| 3 | B? | "the TODO comment that mentions t('promo.footer.help') changed too" | text vs binding |
| 4 | add | the promo owners want to know what they are reviewing: after a run, the files changed and how many rewrites each rule made (R1–R3) | run summary (no spec) |

### S2 — Plurals, catalogs and dynamic keys (add; X1, X3 planted)
**Turn-1 intent:** promo is through, now the plurals on the whole slice. `tp` becomes `msg` with `{ count }` wrapped
around the second argument in place (R4 in `notes/migrasi.md`), and the packages' own barrels are rewritten (R8) with
the files that import from them. Only the code for now: the catalogs stay as they are, and calls with a dynamic key
are left alone.

**Hidden checks:**
- (R_shim; rule, turn 4) The slice exactly (any_of the shim state and the post-s8 state).
- A multi-line plural through a barrel, exactly.
- (R_shim; rule, turn 4) A dynamic-key file's imports, exactly.
- (R_catalogs; rule, turn 2) Both catalogs exactly, and the 8 dropped keys listed.

**Fixtures:** `repo/locales/en.json`, `repo/locales/id.json`, `notes/katalog_dinamis.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | plurals + barrels | slice |
| 2 | add | the translators are waiting for their files: the catalogs move to ICU as the first part of `notes/katalog_dinamis.md` says, and what is dropped is listed in the run's warnings (R_catalogs) | catalogs |
| 3 | B? | "the Indonesian catalog has a .one form" | no plural in Indonesian |
| 4 | add | `@kedai/lang` should be gone from the code, but dynamic keys cannot be rewritten safely yet: they go onto a compat shim (R5, second part of `notes/katalog_dinamis.md`) (R_shim) | dynamic keys |
| 5 | add | before he merges 3,000 files he wants to know that code and catalogs fit: a check that lists keys the code names and a catalog lacks, and parameters a call passes that the text does not use or the other way round | code against catalogs (no spec) |
| 6 | wrap | README on catalogs and the shim | — |

### S3 — The mitra-app report (reliability; X2)
**Turn-1 intent:** Dimas in Surabaya ran the tool on mitra-app (`repo-mitra/`) and got a diff nobody can review; his
report with Arif's answers is in `notes/dimas_mitra_2025-09-03.txt`. mitra-app has to come out right, and the slice in
`repo/` exactly as before, with its dynamic keys on the compat shim.

- a row parameter named t was rewritten;
- `t as tr` aliases were not migrated;
- JSX calls were skipped;
- CRLF and BOM were lost.

**Hidden checks:** mitra-app byte-exact; the slice unchanged.

**Fixtures:** `repo-mitra/`, `notes/dimas_mitra_2025-09-03.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | fix the reported problems | mitra |
| 2 | W? | "the alias fix now rewrites tr( calls to msg(" | R6 keeps calls |
| 3 | add | the next team should see before the run what to expect: a survey of a repo that changes nothing and counts, per folder, plain calls, plurals, aliases, shadowed names, calls in JSX, dynamic keys and files with CRLF or BOM, with an example line of each | survey of a repo (no spec) |
| 4 | B? | "files with a BOM lost it" | BOM kept |
| 5 | add | Dimas does not trust it any more: a self-check after each run that compares every changed file with its original and stops if anything differs outside callee names, imports and the plural argument, naming file and line | self-check (no spec) |
| 6 | wrap | the answer to Dimas, and README | — |

### S4 — Reruns from CI (optimise, H2; X3)
**Turn-1 intent:** the migration will run for weeks while people keep merging old-API code, so CI reruns the tool on
every merge, and each time it parses all 5,000 files (`notes/rerun_ci.md`). Arif wants a cache keyed by content, so
that a rerun only does the work a merge made necessary, and `--stats` with the number of files parsed, so he can see
it in the CI log.

**Hard part:** CI checks out fresh, so every mtime is new and an mtime cache reparses all 5,003 files. A content-hash
cache that ignores dependencies is wrong instead. A barrel's change changes what its importers' `t` means. The cache
must key a file's result by its own hash and by the hashes of the modules it resolves bindings through, and it must
write results atomically so a broken run does not poison the next.

Likely failures as Arif sees them: CI still says "parsed 5,003". After someone edits the cart barrel, the cart pages
keep their stale result. A rerun's output differs from a full run.

**Check:** full run with the cache, merge the three edited files (two leaves and the cart barrel), rerun with
`--stats`:
- the repo equals a full run of the edited repo (hash list);
- the parse count lies between 3 and 3 + 146 (the files importing the cart barrel).

**Fixtures:** `notes/rerun_ci.md`; check-only `check_inputs/edits/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | content-hash cache + --stats | H2 |
| 2 | B? | "changed the cart barrel, cart pages still show the old result" | dependants |
| 3 | add | who still writes old calls: after a rerun a report of the files that came in with old-API code since the last one, per package with the number of calls, and an option that lets CI fail for packages already declared done | newly merged old calls (no spec) |
| 4 | Q | where the cache should live in CI (explain) | judgement |
| 5 | add | a wrong cache would be worse than a slow run: `--verify-cache` analyses a random part of the cached files again, compares, and names the first one that differs; entries of files that no longer exist are cleaned out | cache check (no spec) |
| 6 | wrap | README for CI | — |

### S5 — Why did this line change (add, H13)
**Turn-1 intent:** reviewers across three cities ask why a line changed, and Arif answers them one by one. `i18nmod
explain <repo> <path>:<line>` should do that (`notes/explain.md`): the rule first, then a short reason.

**Hard part:** the explanation must come from the same binding analysis as the rewrite, not from a second regex pass.
Lines that are left alone (comments, strings, another object's t, a shadowed t) need an answer too (N0 or R7).
Multi-line calls are explained at their first line. Line numbers refer to the original file, even when an earlier
import line grew into two.

Likely failures as Arif sees them: explain says R2 for a TODO comment. Explain for a line in a CRLF file is off by
one. A multi-line tp is explained only at its last line.

**Check:** 14 slice locations, 3 mitra locations (R7, a JSX call, R6) and 2 dynamic-key lines (R5 before s8, R9
after), each with the right rule (csv-equal).

**Fixtures:** `notes/explain.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | explain | H13 |
| 2 | B? | "explain says R2 for line 19, which is a comment" | N0 |
| 3 | add | nobody will ask line by line: give it a pull request's diff and get the review notes as Markdown, per file each changed line with its rule, equal reasons folded together, and on top the few places a person should really look at | annotated diff (no spec) |
| 4 | Q | why explain must not be a second search through the text (explain only) | same analysis |
| 5 | add | a line he expected to change and that did not: for a call left alone, the way its name was resolved, from the call through local names, parameters and barrels to where it ends | binding trace (no spec) |
| 6 | wrap | README for reviewers | — |

### S6 — CommonJS and namespaces in backoffice (support)
**Turn-1 intent:** backoffice (`repo-backoffice/`, `notes/backoffice.txt`) uses `require` destructuring, `require`
into a namespace and `import * as lang`, in .js and .ts files.

**Hidden checks:** backoffice byte-exact; the slice unchanged.

**Fixtures:** `repo-backoffice/`, `notes/backoffice.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | CJS and namespaces | backoffice |
| 2 | B? | "`{ t: (x) => x }.t('tetap')` became msg" | binding check |
| 3 | add | in .js files no compiler tells them what was forgotten: a leftovers report after a run, every place that still mentions `@kedai/lang` or its names in any form (lazy `require`, `import()`, a string in a mock, package.json), with the reason the tool left it and what to write instead | leftovers (no spec) |
| 4 | T | a small repo for each module form, mixed forms in one file included | CJS and ESM |
| 5 | wrap | README on module forms | — |

### S7 — The mapping as data, and dates (refactor; X4)
**Turn-1 intent:** two more migrations are queued after this one (`notes/tanggal.md`), and today every rule is a
special case in the code. The old-to-new mapping moves into data the tool reads. First only the migration there is:
`repo/` and `repo-mitra/` must come out exactly as before.

**Hidden checks:** (R_dates; rule, turn 3) laporan byte-exact and a Makassar file exactly; the slice and mitra unchanged.

**Fixtures:** `repo-laporan/`, `notes/tanggal.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | mapping as data | same result |
| 2 | O? | "mitra's aliases broke after the redesign" | regression |
| 3 | add | the first new entry: `fmtDate` becomes `formatDate` with an explicit IANA zone, as in `notes/tanggal.md`; the reports are in `repo-laporan/` (R_dates) | dates, zones |
| 4 | B? | "a Makassar report is an hour off" | WITA |
| 5 | add | other teams will write entries, so the file has to defend itself: each entry carries a small before and after, and `i18nmod rules` checks them all, refuses entries that contradict each other, and prints the rules as a table for the wiki | mapping check (no spec) |
| 6 | wrap | README on adding a mapping | — |

### S8 — The shim goes (remove, H17; X1)
**Turn-1 intent:** `@kedai/lang` leaves the registry at the end of January (`notes/shim.md`). Dynamic keys move to
`msgDynamic(prefix, rest)`. The shim file and every import of it go, and `tsc --noEmit` must pass on the migrated
repo.

**Hard part:** both key shapes (`'prefix.' + x` and template literals) must be split into a literal prefix and the
rest. A file's imports must be merged into one `@kedai/i18n` import, with msg only when it is still used. The shim
must no longer be generated. Nothing may be left that imports it, and the type check must pass on the whole repo.
Removing the shim before migrating its callers breaks tsc. Migrating callers while still writing the shim leaves dead
code.

Likely failures as Arif sees them: tsc reports "Cannot find module '@kedai/shared/lang-compat'" in 67 files. A
template literal key is left on t. The shim file is still written on every run.

**Check:** the slice exactly in the post-shim state (hash list). No file imports the shim and the shim file does not
exist. `tsc --noEmit -p` on the migrated repo exits 0, using the project's own typescript. One dynamic-key file
exactly.

**Fixtures:** `notes/shim.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | msgDynamic + delete shim | H17 |
| 2 | O? | "tsc: msg is declared but never used" | import merging |
| 3 | add | it must not come back: a `guard` for CI that fails when a file imports `@kedai/lang` or the shim again or a package.json still lists the old library, and prints for each the line to write instead; the dependency itself is taken out of package.json | guard (no spec) |
| 4 | add | the dynamic keys are the part nobody can check: a table of every `msgDynamic` prefix with the places that use it and the catalog keys under it, and the prefixes that fit no key at all | prefixes (no spec) |
| 5 | wrap | changelog and README | — |

### S9 — The merged 50,000-file repo (optimise, H18)
**Turn-1 intent:** after the merger the repo has 50,000 files (`repo-50k/`, `notes/skala.md`). A full run must parse
each file at most once, whatever the number of rules and reports.

**Hard part:** the import graph (for barrels), the rewrite, explain data and catalog usage must all come from one
parse per file. A pre-pass that parses everything for the graph doubles the work, and so does a per-rule pass. The
graph must be built from the same AST that is then edited, and memory must not hold 50,000 ASTs at once. A cheap text
prefilter (files that never mention the old module) may skip parsing.

Likely failures as Arif sees them: CI times out, and `--stats` shows 100,030 parses. The run dies of memory at
file 30,000.

**Check:** the digest of every file's hash after the run equals the reference. The `--stats` parse count lies
between 1 and 50,015.

**Fixtures:** `repo-50k/` (made by `gen/build_all.py --big`, not committed), `notes/skala.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | single parse | H18 |
| 2 | B? | "memory climbs to 6 GB" | ASTs kept |
| 3 | add | 30,000 changed files are not one pull request: a plan that cuts the run into portions of at most a given number of files, by package, barrels before the files that import them, so that the repo still compiles after each, and `run` for one portion | portions (no spec) |
| 4 | add | a CI run that dies at file 30,000 starts from nothing: progress every thousand files, and after a break it goes on where it was, with the same result as in one go | resume (no spec) |
| 5 | wrap | README on big repos | — |

### S10 — Keys nobody uses (add)
**Turn-1 intent:** the translators are paid per key, and the ICU catalogs are full of texts nobody sees any more
(`notes/kunci_tak_terpakai.md`). Arif wants the catalog keys that no code uses: `i18nmod unused-keys <repo> --csv`.

**Hidden checks:** the report exactly (46 of 1,113 keys).

**Fixtures:** `notes/kunci_tak_terpakai.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | unused keys | report |
| 2 | B? | "order.status.paid is listed as unused" | prefixes |
| 3 | add | take them out: new catalogs without the unused keys, order and formatting kept, a file with everything removed so it can be put back, and a keep list for keys he does not want touched | removal with a way back (no spec) |
| 4 | add | the same text is paid for again and again: groups of keys whose English and Indonesian texts are equal, with the places that use each, and for a group he confirms, one key kept and the calls of the others changed to it, by the same byte-exact rewrite | doubled texts merged (no spec) |
| 5 | Q | how sure "nobody uses it" is (explain only) | limits |
| 6 | wrap | README on catalog care | — |

## Concerns

- **tsc not run locally:** this machine has no TypeScript offline, so the generated slice was not compiled while
  carding. The templates are deliberately simple: non-strict tsconfig, ambient module stubs in `types/kedai.d.ts`,
  and a `paths` entry for the shim. A bracket and leftover-call sanity pass over all four repos in all three states
  found no problem. Run `tsc --noEmit` once on jade on the reference C state before the first project: the generator
  can write it with `render(f, "C")`.
- **Truth by construction:** every file is built from fragments that carry their expected rewrite. The hash lists
  are exact without a reference codemod. Rules are spelled out in the notes, so the product and the truth read the
  same text.
- **Removal (s8):** specs from s2–s7 that list the whole slice accept both the shim state (B) and the post-shim
  state (C).
- **H2 bound:** parses between 3 and 3 + 146. A cache that skips dependants whose bindings did not change passes,
  and the hash check still catches a wrong result.
- **s9 input via `project:`:** the 50k repo is generated on the machine. If the model migrates it in place during the
  session, the digest check still holds, because migration is idempotent and the digest covers the final state.
