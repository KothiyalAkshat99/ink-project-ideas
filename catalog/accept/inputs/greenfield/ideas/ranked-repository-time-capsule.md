# npmcapsule — offline capsules of old releases of a Node/TypeScript repo (TypeScript on Node 22, commander + tar 7 + vitest s1, semver s3, system git, npm for `npm ci --offline`)

**Status:** new (phase 2, 2026-12-11) · **Domain:** developer experience / release support · **Depth:** 4/5
**File id:** `ranked-repository-time-capsule` (product name `npmcapsule`; the id is kept).

**Persona:** Elena Petrova, 38, developer-experience lead at a 60-developer company (fictional, Corvane) that ships
a TypeScript SDK and CLI to enterprise customers. Customers stay on releases two years old; support tries to
reproduce their bugs, but packages were unpublished, the internal Verdaccio was migrated and wiped, and
`npm install` on old tags fails. She writes the company's internal tooling in TypeScript and knows npm lockfiles,
Git LFS and Verdaccio from the inside.

**Why not an existing tool:** `npm pack` packs one package; `git archive` packs a tree without its dependencies or
LFS objects; registry mirrors keep packages but not "what release 2.3.0 needed, verified". She wants one file per
release that support can open on a laptop with no network.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22 (jade), npm with an offline cache (`npm ci --offline` from
`vendor/npm-cache`), vitest, `tsc` to `dist/`, `bin` entry `npmcapsule`. System `git` via `child_process` from s1;
system `npm` is what support runs on opened capsules (s9).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| commander 12.1.0 | `create`, `collect`, `toolchain`, `fixtures`, `diff`, `verify`, `open`, `publish` | npm cache | s1 |
| tar 7.4.3 | writing and reading the capsule .tgz (and npm package tarballs) | npm cache | s1 |
| vitest 2.1.8, typescript 5.6.3, @types/node 22.10.2 | tests, compile | npm cache | s1 |
| semver 7.6.3 (+ @types/semver 7.5.8) | engines vs .nvmrc, bump kinds in the diff | npm cache | s3 |

**Kept hand-written (the measurable core):** tag peeling and tree listing through git, the lockfile readers for
lockfileVersion 1/2/3 (nested `dependencies`, `packages` paths, workspace links), SRI integrity (sha512 and sha1 via
node:crypto), source selection (Verdaccio storage, salvaged tarballs, decoys), toolchain facts, the LFS pointer
parser and object store lookup, rename detection, the capsule manifest and verify, the offline npm cache set-up on
open, LFS smudging, the release index.

**System libraries:** none. `git` and `npm` are present on jade.

**Vendoring:** `vendor/npm-cache/` (≈ 30 MB with vitest's tree) + committed package-lock.json; `node_modules/`,
`dist/`, `capsules/` gitignored.

**Growth set:** commander, tar, vitest, typescript at s1; semver at s3.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | npm cache with the exact lockfile; Node 22 + npm on jade |
| Run offline | PASS | the generator itself proves the end state: v2.3.0 installs with `npm ci --offline` from a cache filled only with the capsule's tarballs and its 5 tests pass (npm 9 and 10) |
| Assets obtainable | PASS | all generated (`gen/make_npmcapsule.py`, seed 3807): a 7-commit SDK repo bundle with fixed ids, 18 own-made npm packages, Verdaccio storage, salvaged tarballs, an LFS object store |
| Testable objectively | PASS | commit/tree ids, integrity strings, object ids, lists of gaps, npm test output |
| Size | PASS | 2.1 MB samples |
| Growth | PASS | pin → packages → toolchain → old lockfiles → LFS → diff → slim → verify → open → index |
| Vendored weight | PASS | ≈ 30 MB |

## Assets

**Where the persona keeps it:** the tool's repo with `repos/corvane-sdk.bundle` (a bundle of the SDK repository,
cloned for work), `mirror/storage/` (what was rescued of the old Verdaccio), `salvage/` (tarballs off a build
agent), `fixture-store/lfs/` (the old Git server's LFS objects), `support/` notes.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-repository-time-capsule/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s5, s9, s10); earlier files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `repos/corvane-sdk.bundle`: 7 commits 2023-02 … 2025-11; tags v1.0.0, v1.4.0 (lightweight), v2.0.0, v2.3.0, v3.0.0 (annotated); lockfileVersion 1/1/2/2/3; .nvmrc missing / lts/hydrogen / 18.19.0 / v22.11.0; LFS pointers from v2.0.0; docs + example webapp with PNGs; workspaces in v3 | generated with git (fixed identities and dates) | 1.8 MB | s1 → |
| `mirror/storage/` (Verdaccio storage layout: `@scope/name/package.json` + `name-x.y.z.tgz`), log 2.2.0 truncated, argv-lite 0.3.2 and tint 0.2.1 absent | generated, own-made packages, MIT | 13 KB | s2 → |
| `salvage/build-agent-07-2024/` (log 2.2.0 and argv-lite 0.3.2 good; a rebuilt http-core 2.0.1 with a different hash) | generated | 3 KB | s2 → |
| `fixture-store/lfs/objects/<2>/<2>/<oid>` (the v2.3.0 sample, the edited main sample, the ledger; legacy-export.csv never uploaded) | generated | 0.3 MB | s5 → |
| `support/RUNBOOK-reproduce.md` | own | 0.5 KB | s9 |
| `support/checklist-from-support.txt` | own | 0.5 KB | s10 |
| `check_inputs/truncated.capsule.tgz` | generated, never staged | 83 B | s8 check |
| truth `s1…s10.json` | the generator (git output, hashes, a real `npm ci --offline` run) | 7 KB | hidden checks only |

**Gaps / synthesised stand-ins:** all packages are tiny own-made CommonJS modules under invented scopes
(`@corvane`, `@mosswork`); the registry host `npm.corvane.internal` does not exist. Lockfile shapes follow npm's
documented lockfileVersion 1/2/3 formats; LFS pointers follow the Git LFS pointer spec. The bundle's bytes are
stable for a given git version (`pack.threads=1`); commit ids are stable always.

## Product thinking

**Vision.** One file per release that brings back the exact tree, every package tarball, the fixtures and the
toolchain facts, checks itself after copying, and opens into a folder where `npm ci --offline && npm test` works.

**Who uses it and why.** Elena builds capsules for each release; support opens them on an air-gapped laptop to
reproduce customer bugs; the platform team reads the gaps.

**Core domain model.**
- `Revision`: tag (annotated or lightweight), peeled commit, tree id, tag notes, file list.
- `LockEntry`: node_modules path, name, version, resolved URL, integrity (sha512 or sha1); `Source`: mirror,
  salvage, with verified hash; `Gap`: what is missing and whether it blocks install.
- `Toolchain`: .nvmrc (version or alias), engines, packageManager, lockfileVersion → implied npm.
- `LfsPointer`: path, oid, size, object present.
- `Capsule`: manifest (revision, files with sha256, packages with integrity, fixtures, toolchain, gaps, optional
  content left out).

**Hard technical cores.**
- Annotated tags must be peeled (the tag object id is not the commit).
- lockfileVersion 1 nesting vs v2/v3 `packages` paths and workspace links; sha1 vs sha512 integrity.
- Choosing a source by integrity: a salvaged rebuild with the same name is not the same package.
- LFS: the tag's pointer decides the object; renames that `git log --follow` misses.
- Opening for `npm ci --offline`: a cache keyed by integrity, LFS smudged, nothing from the network.

**Done at month 10.** `npmcapsule` creates verified capsules for every release, explains toolchains and gaps,
slims optional content, diffs a release against today, opens capsules for offline reproduction and publishes the
release index support works from.

**Session-killer guards.**
- Turn 1 of every session: "the repo bundle and the rescued folders are in the project; nothing else can be copied
  onto that machine" and "keep build output and capsules inside the project folder".
- Turn 1 of s1 names the vendored set (npm cache; no internet) and that the system git is there.
- Capsules are never written into the cloned SDK repo.

**Product over months:** pin a revision → tarballs → toolchain → old lockfiles → fixtures → diff → optional content
→ transfer check → offline open → index and handover.

**Planted clashes (X):**
- **X1 (s1 → s5): the tree is the release vs the tree points at the release.** s1 copies the tree; in s5 three of
  its files are LFS pointers whose real content lives elsewhere, and in s9 the pointers must be replaced to run.
- **X2 (s2 → s4): one lockfile format vs three.** s2 reads v2 `packages`; s4 brings v1 nesting with sha1, s3/s6
  meet v3 workspaces with links that are not packages.
- **X3 (s1 → s7): everything vs what is needed.** s1 says "every file"; s7 leaves docs and the example app out —
  except the example config the tests read.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `npmcapsule create REPO TAG --out FILE [--mirror DIR] [--salvage DIR] [--lfs-store DIR]
[--with-docs]`, `collect|toolchain|fixtures REPO TAG`, `diff REPO TAG REF`, `verify FILE`, `open FILE DIR`,
`publish REPO --out DIR`. The capsule is one `.tgz` with `manifest.json` at its top listing every file with its
sha256; `npx vitest run` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Pin a revision** (add) | one file per release for support; first `create` a capsule of v2.3.0: the files of the tag, and manifest.json with commit, tree, tag notes and date | commit 714488f (not tag object a2c9c47); tree 0c49f12; notes; lightweight v1.4.0 → 4f65329; README sha256 | repos/corvane-sdk.bundle | start, B?, add+Q, M, T, wrap | commander, tar, vitest, typescript |
| 2 | **Tarballs from the lockfile** (add) | collect the packages of a tag from the rescued Verdaccio storage, checked against the lockfile; the salvaged tarballs later | 9 packages; log 2.2.0 corrupt in mirror → salvage; argv-lite only in salvage; salvaged http-core rebuild rejected; 0 missing | mirror/storage/, salvage/ | start, B?, Q, M, T, wrap | none new |
| 3 | **Toolchain facts** (add) | Node and npm per tag, declared vs implied | v2.3.0 18.19.0 / >=18.17 <21; lts/hydrogen = 18; v1.0.0 undeclared, npm 5/6; v3 cli >=22.12 vs v22.11.0 | (none new) | start, B?, add+Q, M, T, wrap | semver |
| 4 | **Old lockfiles** (support, **X2**) | v1.x tags with lockfileVersion 1 | v1.4.0: 7 packages, nested http-core 1.2.0 under auth; tint 0.2.1 missing; v1.0.0 sha1 integrity | (none new) | start, B?, Q, M, T, wrap | none new |
| 5 | **Fixtures and renames** (add, **X1**) | include the LFS objects the tag's tests need; the fixture moved since | object 004a9fa4… (tag) not 2f48fe09… (main); legacy-export.csv object missing; renamed in 2ca084b, missed by --follow | fixture-store/lfs/ | start, X, B?, Q, M, T, wrap | none new |
| 6 | **What changed since** (add) | dependencies of v2.3.0 vs today's main; the README later | kv-cache added; auth, jsonpath-mini removed; schema major, log minor, retry patch; README Support section | (none new) | start, B?, add+Q, M, T, wrap | none new |
| 7 | **Optional content** (remove, **X3**) | leave docs and example apps out, keep what the tests need; `--with-docs` and the list of what was left out later | docs/ and examples/webapp/ gone (1.36 MB); examples/basic/config.json kept (the test reads it) | (none new) | start, B?, remove, M, T, wrap | none new |
| 8 | **Transfer check** (reliability) | `verify` after copying: find the one altered file | changed byte in src/index.js named; damaged package tarball named; truncated capsule reported, no stack trace | (none new) | start, B?, W?, M, T, wrap | none new |
| 9 | **Offline open** (add, **X1**) | `open` a capsule so `npm ci --offline && npm test` works on the support laptop | `# 5 tests passed` with network off and empty HOME; LFS pointer smudged; v1.4.0 says tint is missing up front | support/RUNBOOK-reproduce.md | start, L, B?, M, T, O?, wrap | none new |
| 10 | **Index and handover** (support) | one line per release with capsule, date and gaps; what blocks install and the page for support later | 5 tags; tint blocks v1.x; LFS gap harmless; same bytes twice; Markdown/CSV | support/checklist-from-support.txt | start, B?, add, outside, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its report output, edge cases and vitest tests.
Merge two neighbouring small turns rather than sending a five-minute one.

### S1 — Pin a revision (add)
**Turn-1 intent:** Corvane's enterprise customers stay on SDK releases that are two years old, and support cannot
rebuild those any more to reproduce a bug: packages were unpublished, the old registry was wiped. Elena wants a
TypeScript CLI, `npmcapsule`, that packs one release into one file support can open on a laptop with no network. First
`npmcapsule create`: given the SDK repository (clone `repos/corvane-sdk.bundle`) and a release tag, write a .tgz
capsule with the release's files and a `manifest.json` at its top that says what it is: the commit, its tree id, the
tag's notes and date. Start with v2.3.0, the release most customers run. commander, tar, vitest and typescript are in
the npm cache; git is on the machine; no internet.

**Deps before this session:** commander 12.1.0, tar 7.4.3, vitest 2.1.8, typescript 5.6.3, @types/node 22.10.2 in `vendor/npm-cache` with a committed package-lock.json.

**Hidden checks:**
- v2.3.0: commit 714488fc35…, tree 0c49f12760…; the annotated tag object a2c9c47b… is not reported as the commit.
- Tag notes first line "2.3.0 - the release most enterprise customers run", tagger date 2024-09-20 16:30 +02:00.
- (rule, turn 4) 26 files in the manifest with sha256 (README.md = c776a936…).
- (rule, turn 3) Lightweight v1.4.0 → commit 4f653295…, 7 files.
- `npx vitest run` passes offline.

**Stretch (driver pulls if the model finishes early):** capsule file name
with tag and short commit; refusing a dirty working tree.

**Fixtures:** `repos/corvane-sdk.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | create + manifest |
| 2 | B? (fallback Q) | the manifest's commit is the tag object id | peeling |
| 3 | add+Q | v1.4.0 was tagged without notes (a lightweight tag) and some customers still run it: `create` has to work for it too; asks what "tag notes" means there | both tag kinds |
| 4 | M | support wants to see which file differs, so the manifest lists every file with its sha256, not one hash for the tarball | per-file hashes |
| 5 | add | `--list`: the release tags with commit and date, so support can pick one without git (no spec) | tag list |
| 6 | T | create + list tags | combined |
| 7 | wrap | README and tests | — |

### S2 — Tarballs from the lockfile (add)
**Turn-1 intent:** the capsule must carry the package tarballs that the tag's package-lock.json names, or nobody can
install it later. The old Verdaccio is gone; what was rescued of its storage is in mirror/storage/. First step:
collect a tag's packages from there, check each against the lockfile's integrity, and list what is missing or corrupt.

**Deps before this session:** none new.

**Hidden checks:**
- v2.3.0: 9 packages (lockfile v2 `packages` paths incl. the nested http-core under auth).
- (rule R_salvage, turn 3, also the next three points) @corvane/log 2.2.0 in the mirror is truncated (integrity fails) → the salvaged copy.
- @mosswork/argv-lite 0.3.2 missing in the mirror → the salvaged copy.
- The salvaged corvane-http-core-2.0.1.tgz has a different hash → rejected, the mirror copy used.
- Nothing missing; the manifest keeps each package's integrity string.

**Stretch (driver pulls if the model finishes early):** `--json` report; which source each package came from in the
manifest; the Verdaccio package.json metadata cross-checked.

**Fixtures:** `mirror/storage/`, `salvage/build-agent-07-2024/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | collect + verify |
| 2 | B? (fallback Q) | the log tarball is in the capsule but npm says integrity mismatch | verifying, not copying |
| 3 | add | two packages are missing or broken in the mirror; a colleague saved some tarballs off a build agent in salvage/: take from there what matches the lockfile, nothing else, and say for each package which source it came from (R_salvage) | second source, decoy |
| 4 | Q | which source wins if both match; explanation only | source order |
| 5 | add | the capsule should explain itself: `create` collects in the same go, and the manifest lists every package with version, path in the tree, source and integrity string, and the gaps if there are any (R_manifest) | collect and create combined |
| 6 | T | collect + create in one go | combined |
| 7 | wrap | README | — |

### S3 — Toolchain facts (add)
**Turn-1 intent:** record which Node and npm a release was built with: .nvmrc, engines, packageManager, and what
the lockfile version implies; say clearly when something is not declared and only guessed. semver is vendored now.

**Deps before this session:** semver 7.6.3, @types/semver 7.5.8 added to the npm cache.

**Hidden checks:**
- v2.3.0: .nvmrc 18.19.0, engines node ">=18.17 <21", npm ">=8"; 18.19.0 satisfies engines.
- v2.0.0: .nvmrc "lts/hydrogen" = the Node 18 LTS line (an alias, not a version).
- v1.0.0: no .nvmrc → undeclared; lockfile v1 → npm 5 or 6.
- v3.0.0: packages/cli engines ">=22.12" but .nvmrc v22.11.0 → mismatch reported.

**Stretch (driver pulls if the model finishes early):** a table of all tags; `v` prefix normalised; packageManager
vs lockfile version cross-check.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | toolchain facts |
| 2 | B? (fallback Q) | lts/hydrogen reported as an invalid version | aliases |
| 3 | add+Q | workspace packages' engines too; which one wins | v3 |
| 4 | add | support handles several customers at once: one table with the toolchain of every release tag, declared and implied in separate columns, and a mark where packageManager, engines and the lockfile version contradict each other (no spec) | all tags, cross-check |
| 5 | T | toolchain in the capsule manifest | combined |
| 6 | wrap | README | — |

### S4 — Old lockfiles (support, X2)
**Turn-1 intent:** a customer still runs a 1.x release, and the tool cannot read its lockfile: the 1.x tags have the
old form (lockfileVersion 1). First step: a capsule for v1.4.0 works the same way as for the later tags, and what
cannot be found anywhere is reported as a gap.

**Deps before this session:** none new.

**Hidden checks:**
- v1.4.0: 7 packages, http-core 1.4.2 at the top and 1.2.0 nested under auth; both collected.
- @mosswork/tint 0.2.1 is nowhere → a gap, not a crash.
- (rule R_sha1, turn 4) v1.0.0: sha1 integrity verified with sha1 (4 packages).

**Stretch (driver pulls if the model finishes early):** lockfile version per tag in one table; nested paths shown;
`--allow-gaps` to write a capsule anyway.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | v1 reader |
| 2 | B? (fallback Q) | only one http-core in the capsule | nesting |
| 3 | Q | what to do when a package exists nowhere; explanation | gaps |
| 4 | support | v1.0.0 is older still: some of its lockfile entries have only a sha1 integrity; check those with sha1 and mark them as weaker in the manifest (R_sha1) | algorithms |
| 5 | add | a capsule with a hole must not look whole: the manifest and the last lines of `create` name each gap and what needs the package, and `create --strict` writes nothing when there is one (no spec) | gaps as a result |
| 6 | T | v1 + v2 tags in one run | combined |
| 7 | wrap | README | — |

### S5 — Fixtures and renames (add, X1)
**Turn-1 intent:** since 2.0 the test fixtures are Git LFS pointers; the copy of the old LFS object store is in
fixture-store/lfs/. The capsule must include the object each pointer at the tag names. The sample fixture has since
been moved to test/data/ and edited; she wants the history shown.

**Deps before this session:** none new.

**Hidden checks:**
- fixtures/sample.json at v2.3.0 → object 004a9fa465ea…, not main's 2f48fe0999b0….
- fixtures/legacy-export.csv's object was never uploaded → gap.
- Moved to test/data/sample.json in 2ca084b (2025-02-03); `git log --follow` does not see it (pointer changed too).
- fixtures/ledger-2024.json (270 KB object) included.

**Stretch (driver pulls if the model finishes early):** pointer size vs object size checked; objects deduplicated;
fixtures used by tests vs others.

**Fixtures:** `fixture-store/lfs/objects/…`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | LFS objects |
| 2 | X | the capsule from s1 has 130-byte "fixtures" | pointer vs content |
| 3 | B? (fallback Q) | the sample fixture is today's version | tag's pointer |
| 4 | Q | how to find the rename when git doesn't; explanation | rename detection |
| 5 | M | missing objects as gaps, not errors | gaps |
| 6 | T | fixtures + create | combined |
| 7 | wrap | README | — |

### S6 — What changed since (add)
**Turn-1 intent:** support asks "what is different between the customer's 2.3.0 and today". First step: the
dependencies, from the capsule against today's main: which packages were added, which removed, which upgraded and
whether that is a major, minor or patch step.

**Deps before this session:** none new.

**Hidden checks:**
- Added @mosswork/kv-cache; removed @corvane/auth, @mosswork/jsonpath-mini (and the nested http-core 1.2.0).
- @corvane/schema 3.2.4 → 4.0.0 major; @corvane/log 2.2.0 → 2.3.1 minor; @mosswork/retry 1.1.3 → 1.1.4 patch.
- main is a workspace repo: the workspace links are not packages.
- (rule R_readme, turn 3) README gained a "Support" section.

**Stretch (driver pulls if the model finishes early):** `--json`; the fixture difference (one invoice's currency);
diff between two capsules.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | dependency diff |
| 2 | B? (fallback Q) | @corvane/sdk shows as an added package | workspace links |
| 3 | add+Q | the README too: its changed sections from the capsule to today, short enough to read on the phone; how much text to show (R_readme) | text diff |
| 4 | add | next month the question will be 2.0.0 against 2.3.0: the same comparison between two capsules, with no repository at hand, and the toolchain changes next to the dependencies (no spec) | capsule against capsule |
| 5 | wrap | README | — |

### S7 — Optional content (remove, X3)
**Turn-1 intent:** the capsules are too big to mail: most of it is docs images and the example web app. First step:
leave docs/ and examples/ out of a capsule; anything the tests need stays.

**Deps before this session:** none new.

**Hidden checks:**
- Default v2.3.0 capsule has no docs/ (8 files) and no examples/webapp/ (5 files): 1.36 MB less.
- examples/basic/config.json stays (test/run.js reads it).
- (rule R_with_docs, turn 3) `--with-docs` puts them back.
- (rule R_left_out, turn 4) The manifest lists the optional files left out.

**Stretch (driver pulls if the model finishes early):** sizes before/after; a `--keep` glob; required files found
by scanning tests for paths [= examples/basic/config.json].

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | exclusion |
| 2 | B? (fallback Q) | the opened capsule's test fails: no example config | required file |
| 3 | add | one customer asks about the guide of his version: `--with-docs` puts docs and examples back (R_with_docs) | option |
| 4 | M | whoever opens a slim capsule must not think files were lost: the manifest lists what was left out, with sizes, and no longer promises "every file" (R_left_out) | transparency |
| 5 | add | support wants to know what a capsule is made of before sending it: a size report per folder and per package, largest first, with what each option would save (no spec) | size report |
| 6 | T | slim capsule + verify | combined |
| 7 | wrap | README | — |

### S8 — Transfer check (reliability)
**Turn-1 intent:** the support share has silently truncated files before, and a customer got half a capsule. First
step: `verify` a capsule after copying: every file of the tree against the manifest, what is wrong by name, and a
clear message when the capsule itself is cut short.

**Deps before this session:** none new.

**Hidden checks:**
- One byte changed in src/index.js inside the capsule → non-zero exit naming src/index.js.
- (rule R_tarball, turn 3) A damaged argv-lite tarball inside the capsule → named.
- An untouched capsule → exit 0.
- A truncated capsule → non-zero exit with a clear message, no stack trace.

**Stretch (driver pulls if the model finishes early):** `--json`; verify of a capsule directory; timing on the 1.4 MB
capsule.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | verify |
| 2 | B? (fallback Q) | a truncated file crashes the tool | stream errors |
| 3 | add | the package tarballs inside count as well: check each against its integrity string and name a damaged one, and what depends on it (R_tarball) | completeness |
| 4 | add | nobody runs it by hand every week: `verify` takes a whole folder of capsules, one line each, with exit codes a script can use for whole, damaged and unreadable (no spec) | batch, contract |
| 5 | T | verify + open refuses a damaged capsule | combined |
| 6 | wrap | README | — |

### S9 — Offline open (add, X1)
**Turn-1 intent:** support's runbook (support/RUNBOOK-reproduce.md): `npmcapsule open <capsule> <dir>`, then
`cd <dir> && npm ci --offline && npm test` must work on a laptop with no network and no access to any registry, from
the capsule alone, with the packages from the mirror and from salvage in it; LFS fixtures must be real files there.

**Deps before this session:** none new.

**Hidden checks:**
- v2.3.0 opened → `npm ci --offline` succeeds with an empty HOME and the network off; `npm test` prints
  `# 5 tests passed`.
- fixtures/sample.json in the opened folder is the JSON, not the pointer.
- v1.4.0 → says before npm runs that @mosswork/tint 0.2.1 is missing.

**Stretch (driver pulls if the model finishes early):** `open --check` dry run; the Node version from .nvmrc printed
as a warning when it differs; open time.

**Fixtures:** `support/RUNBOOK-reproduce.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | offline install |
| 2 | L | how long and how big the opened folder is | limits |
| 3 | B? (fallback Q) | npm tries to reach npm.corvane.internal | cache keyed by integrity |
| 4 | add | the laptops in support have all sorts of Node versions: `open --check` unpacks nothing and says whether this machine can do it, the Node and npm against what the release was built with, free space, and known gaps (no spec) | dry run |
| 5 | T | open + verify first | combined |
| 6 | O? (fallback L) | the slim capsule from s7 fails its test | regression |
| 7 | wrap | README | — |

### S10 — Index and handover (support)
**Turn-1 intent:** support should find the right capsule without asking: an index with one line per release tag, its
capsule, date and known gaps, published as plain files next to the capsules. That is the first point of their
checklist (support/checklist-from-support.txt); only that one for now.

**Deps before this session:** none new.

**Hidden checks:**
- All five tags listed; v1.0.0 and v1.4.0: tint 0.2.1 missing, blocks npm ci; v2.0.0–v3.0.0: legacy-export.csv
  LFS object missing, does not block install.
- Published twice → identical files.
- Markdown and CSV only.

**Stretch (driver pulls if the model finishes early):** capsule sizes; a re-check of all capsules on the share in one
command; the index sorted by release date.

**Fixtures:** `support/checklist-from-support.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | index |
| 2 | B? (fallback Q) | the index says v1.4.0 is complete | gaps carried |
| 3 | add | a gap does not say how bad it is: for each, whether it blocks `npm ci` or just one fixture, and what still works without it (R_blocking) | classification |
| 4 | add | support prints it: a one-page "how support uses this" in plain Markdown, with where capsules live and how to verify after copying, and the index as CSV beside it (R_plain) | format |
| 5 | add | the share gets a new capsule with every release: one command checks all capsules on it, rebuilds the index, and says which tags have none or a damaged one (no spec) | upkeep |
| 6 | wrap | README for support | — |

## Concerns

- s9 depends on npm behaviour (integrity-keyed cache lookups with `--offline`); verified with npm 9.2 while
  generating; jade's npm 10 behaves the same for `npm cache add` + `npm ci --offline`.
- The rename trap relies on git's default rename threshold (the edited pointer is under 50 % similar).
- Package contents are trivial on purpose; the product is about provenance, not about the packages.
