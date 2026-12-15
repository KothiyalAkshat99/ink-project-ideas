# gendrift — why generated files differ between two builds: inventory, diff classes, attribution, replay, witnesses (Rust; serde/serde_json, sha2, walkdir s1; similar s2; rayon s9)

**Status:** new (phase 2, 2026-12-11) · **Domain:** build engineering / code generation · **Depth:** 4/5
**File id:** `ranked-generated-file-forensic-diff` (product name `gendrift`; the id is kept).

**Persona:** Viktor Halvorsen, 38, build maintainer for the R4 robot arm monorepo at a robotics company (fictional,
Fernmoor Robotics). About 3,000 files are generated in every build: protobuf C++/Python stubs, message headers from
YAML via the team's msggen tool, parameter tables via paramgen, Rust bindings via msgbind. The remote-cache hit rate
fell from about 90 % to 60 % after a toolchain bump; diffoscope shows that bytes differ but not which generator or
input caused it. He writes the team's build tooling in Rust. Uses protoc, sccache, CMake, git, diffoscope and the
JSON generation manifests his team's CI emits.

**Why not an existing tool:** diffoscope shows bytes, not causes; Bazel's execution logs are per action and the team
is on CMake with its own manifest; nothing maps a diff to a commit or a generator version and proves it by replay.

## Stack

**Language / toolchain:** Rust stable (1.8x), Cargo, `cargo test --offline`; crates vendored with `cargo vendor`
into `vendor/` and `.cargo/config.toml` pointing at it. git (system) for history.

| Crate | Why (one line) | From |
|---|---|---|
| serde 1.0.215 (+derive), serde_json 1.0.133 | manifests, JSON output | s1 |
| sha2 0.10.8 | file and input hashes | s1 |
| walkdir 2.5.0 | build tree walks | s1 |
| similar 2.6.0 | line diffs in explanations and the report | s2 |
| rayon 1.10.0 | parallel hashing of 3,000-file trees | s9 |

**Kept hand-written (the measurable core):** manifest model and path normalisation, the diff classes (masking,
comment/whitespace stripping per file type), input/commit attribution through `git`, generator-version attribution,
replay on a scratch copy, stage ordering and stale-cache detection, the witness search, the incremental scan cache,
the report.

**System libraries:** none. **Vendoring:** `vendor/` ≈ 12 MB (serde, serde_json, sha2 + digest deps, walkdir,
similar, rayon + rayon-core/crossbeam); `target/` gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cargo with a vendored registry; no native deps |
| Run offline | PASS | build trees, a git bundle and tarballs in; text/JSON/Markdown out; generator stubs are Python 3 (jade has it) |
| Assets obtainable | PASS | all generated (`gen/make_gendrift.py`, seed 7702): r4-codegen source with msggen/paramgen/msgbind stubs, 7 build trees with manifests, a 4-commit git bundle, change sets, two 3,000-output CI tarballs |
| Testable objectively | PASS | counts per diff class, attributions, commits, witnesses, first stage from a reference implementation of docs/diff-classes.md |
| Size | PASS | 1.4 MB committed; largest staged session 0.9 MB (s9) |
| Growth | PASS | inventory → classes → inputs/commits → generator versions → replay → provenance gaps → stages → witness → scale → report |

## Assets

**Where the persona keeps it:** a `gendrift` repo with `r4-codegen/` (a copy of the r4-codegen checkout), `builds/`
(downloaded CI build trees), `docs/` (team notes), `changes/`, `ci-artifacts/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-generated-file-forensic-diff/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1–s9); files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `r4-codegen/` (at commit c2: 24 message YAML, config/robot.yaml, config/limits.yaml, 6 .proto, tools/msggen.py, paramgen.py, msgbind.py) | generated, CC0 | 15 KB | s1 → |
| `builds/build-a` (ci-2291, commit c1) and `builds/build-b` (ci-2304, commit c2), each 47 artifacts + gen-manifest.json + CMakeCache.txt/build.ninja/obj | generated | 127 KB | s1 → |
| `docs/gen-manifest.md` (manifest format) | own | 1.6 KB | s1 → |
| `docs/diff-classes.md` (identical / metadata / formatting / content) | own | 0.8 KB | s2 → |
| `r4-codegen.bundle` (4 commits: import, wheel radius, README, BatteryState field) | generated | 10 KB | s3 → |
| `builds/build-c` (ci-2318, msggen 2.4.0) + `docs/toolchain-bump-2026-03.md` | generated | 65 KB | s4 → |
| `changes/limits-elbow-160.yaml`, `changes/ImuSample-comment.yaml` | own | 0.6 KB | s5 → |
| `builds/build-e` (manifest missing 3 entries, one entry without a file, a hand-written shim) | generated | 59 KB | s6 → |
| `builds/build-clean`, `builds/build-warm` (stale cached BatteryState.hpp) | generated | 128 KB | s7 → |
| `changes/wrist3/{config/robot.yaml, config/limits.yaml, msgs/ImuSample.yaml}`, `builds/build-f` | generated | 64 KB | s8 → |
| `ci-artifacts/fleet-build-2291.tar.gz`, `fleet-build-2304.tar.gz` (3,000 outputs each) | generated, deterministic tar + gzip | 0.9 MB | s9 → |
| `check_inputs/bad-manifest/` (truncated JSON) | generated, never staged | 0.1 KB | checks |
| truth `s1…s10.json` | reference implementation in the generator | 4 KB | hidden checks only |

**Gaps / synthesised stand-ins:** Fernmoor, its people and its tools are fictional. msggen, paramgen and msgbind are
small Python stubs the team "keeps in tools/"; protoc outputs are plausible stand-ins (protoc is not installed on the
machine, which s5 relies on). Generated header contents are realistic in shape, not compiled.

## Product thinking

**Vision.** Point it at two builds and get the cause of every difference that matters — a commit, an input or a
generator release — with proof by replay, so the cache-busting ones get fixed first.

**Who uses it and why.** Viktor for cache regressions and toolchain bumps; the generator owners get the report.

**Core domain model.**
- `Build` (id, source rev, workspace, artifacts), `Artifact` (output, generator name+version, inputs, command,
  stage, output hash, cache hit).
- `Input` (normalised path, hash; source vs build output), `DiffClass` (identical/metadata/formatting/content).
- `Cause` (input change + commit | generator version change | upstream artifact | unknown/no provenance).
- `Replay` (scratch copy, changed inputs, regenerated outputs), `Witness` (minimal input subset per target).
- `ScanCache` (path → size, mtime, hash).

**Hard technical cores.**
- Path normalisation (`./proto/x.proto`, `$BUILD/` inputs) and sources vs outputs.
- Masking metadata without hiding real changes; per-type comment stripping.
- Attribution chains: output ← input ← commit; output ← upstream artifact ← input; output ← generator version.
- Replay without touching the checkout; generators that are not installed.
- Stage ordering, cache hits with stale keys, first differing stage when metadata differs everywhere.
- Exhaustive but bounded witness search; incremental scans equal to full scans.

**Done at month 10.** `gendrift` inventories builds, classifies diffs by the team's classes, attributes content
changes to commits, upstream artifacts or generator releases, replays changes, reports provenance gaps, finds stale
cache stages and minimal witnesses, scans 3,000-file trees incrementally and writes a portable Markdown + JSON report.

**Session-killer guards.**
- Turn 1 of every session: "everything is in the project folder; nothing else can be copied onto that machine" and
  "keep build output inside the project folder".
- Turn 1 of s1 says the crates are vendored (`vendor/`, offline); `git` and `python3` are on the machine, `protoc`
  is not.
- docs/gen-manifest.md and docs/diff-classes.md are the team's agreed definitions.

**Product over months:** inventory → classify → map to inputs → generator versions → replay → missing provenance →
clean vs warm → smallest witness → large tree → review report.

**Planted clashes (X):**
- **X1 (s2 → s4): content means input change vs content can come from the generator.** s3 attributes every content
  change to inputs; s4's msggen bump changes five headers with identical inputs.
- **X2 (s3 → s6): the manifest is complete vs the manifest has gaps.** s6 has outputs with no entry and an entry with
  no file; guessing a generator from build-b is wrong.
- **X3 (s2 → s9): compare everything vs compare what changed.** s9's incremental cache must reproduce the full scan
  exactly.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `gendrift inventory BUILD [--by generator] [--inputs] [--artifact P] [--missing]`,
`gendrift diff A B [--only content] [--artifact P]`, `gendrift attribute A B [--repo BUNDLE] [--artifact P]`,
`gendrift replay --build B --src SRC --change PATH=FILE`, `gendrift stages A B`,
`gendrift witness --build B --src SRC --target F --change …`, `gendrift scan A B [--cache DIR] [--json]`,
`gendrift report A B --out DIR`; `cargo test --offline` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Inventory** (add) | read the manifest of a build; generated files per generator and version | 47 artifacts; 25/3/18/1 by generator; 32 source inputs (`./proto`, `$BUILD/`); build-system files excluded | r4-codegen/, builds/build-a, build-b, docs/gen-manifest.md | start, add+Q, add, B?, M, T, wrap | serde, serde_json, sha2, walkdir |
| 2 | **Classify diffs** (add) | every generated file of two builds in one of the team's classes; later turns: what differs line by line, the noise rules as configuration | a vs b: 19/24/0/4; ImuSample metadata; truncated manifest | docs/diff-classes.md | start, B?, add, Q, M, T, wrap | similar |
| 3 | **Map to inputs** (add) | two outputs share robot.yaml: both link to the commit that changed it | robot.yaml → c5ee9f5; BatteryState → 4baedd9; msgs.rs via BatteryState.hpp; joint_limits input changed, output same; README commit never blamed | r4-codegen.bundle | start, B?, Q, M, T, C?, wrap | none new |
| 4 | **Generator revisions** (add, **X1**) | name the cause when no input changed; later turns: a summary per generator release, what masking would do for the cache | b vs c: 22/0/20/5; 5 enum headers content (enum renumbering) → msggen 2.4.0; no inputs blamed | builds/build-c, docs/toolchain-bump-2026-03.md | start, X, B?, add, add, Q, T, wrap | none new |
| 5 | **Replay one change** (add) | re-run the generator with only limits.yaml changed; confirm only its outputs differ | joint_limits + params_table change, robot_params not; ImuSample comment → metadata; protoc missing reported; checkout untouched | changes/*.yaml | start, B?, add, M, T, W?, wrap | none new |
| 6 | **Missing provenance** (support, **X2**) | some artifacts have no manifest entry: say so, don't guess | 4 unprovenanced; OdomCompat entry without file; CMakeCache not listed | builds/build-e | start, B?, Q, M, T, wrap | none new |
| 7 | **Clean vs warm** (add) | a stale dependency in the cache: find the first differing stage | stage 1 BatteryState.hpp; stale input e316fd81b9f8; msgs.rs downstream; metadata everywhere ignored | builds/build-clean, build-warm | start, B?, Q, M, T, O?, wrap | none new |
| 8 | **Smallest witness** (add) | the smallest set of changed inputs per difference; later turns: a folder that reproduces it, a limit on the replays | robot_params ← robot.yaml; params_table/joint_limits ← robot + limits; ImuSample no target; ≤ 7 runs | changes/wrist3/, builds/build-f | start, B?, add, Q, L, T, wrap | none new |
| 9 | **Large tree** (optimise, **X3**) | a fast full scan of two builds of 3,000 outputs; later turns: incremental rescan, what the fleet differences have in common | 1812/1111/0/77; incremental = full (78 after an edit); < 20 s; same JSON twice | ci-artifacts/*.tar.gz | start, add, B?, add, L, T, wrap | rayon |
| 10 | **Review report** (support) | a Markdown report folder for build-b against build-c; later turns: pages per file, JSON for the ticket system, grouped by cause | no broken links when copied; 5 content under msggen 2.4.0; counts; no HTML | (none new) | start, B?, add, outside, M, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its JSON output, edge cases and tests. Merge two
neighbouring small turns rather than sending a five-minute one.

### S1 — Inventory (add)
**Turn-1 intent:** since the toolchain bump the remote-cache hit rate of the robot arm monorepo has dropped from about
90 % to 60 %, and diffoscope only shows that generated files differ, not what caused it. So Viktor wants a Rust CLI of
his own, gendrift, that gets from a changed file to its cause. First he wants to know what is in a build: read the
team's gen-manifest.json (docs/gen-manifest.md) in the two CI trees builds/build-a and build-b and say how many
generated files each generator, with its version, wrote, and the total. Crates are vendored; no internet.

**Deps before this session:** serde 1.0.215 (+serde_derive), serde_json 1.0.133, sha2 0.10.8, walkdir 2.5.0 vendored.

**Hidden checks:**
- build-a: 47 artifacts; msggen 25, paramgen 3, protoc 18, msgbind 1.
- (R_inputs, turn 3) 32 distinct source inputs (`./proto/x.proto` = `proto/x.proto`; `$BUILD/…` are outputs, not sources).
- CMakeCache.txt, build.ninja, obj/ are not artifacts.
- (R_artifact, turn 2) one artifact of build-b with its generator and input hash.
- `cargo test --offline` passes.

**Stretch (driver pulls if the model finishes early):** outputs whose recorded output_sha256 does not match the file;
JSON output; inputs shared by several outputs.

**Fixtures:** `r4-codegen/`, `builds/build-a/`, `builds/build-b/`, `docs/gen-manifest.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | manifest model |
| 2 | add+Q | per-artifact view: one generated file with its generator, version and input hashes; what "input" means for msgbind (R_artifact) | model |
| 3 | add | the source files a build was generated from, each listed once (R_inputs) | distinct inputs |
| 4 | B? (fallback Q) | protoc inputs counted twice / headers counted as sources | normalisation |
| 5 | M | verify output hashes against the files | integrity |
| 6 | T | summary + JSON | output |
| 7 | wrap | README and tests | — |

### S2 — Classify diffs (add)
**Turn-1 intent:** now the two builds against each other. Compare build-a with build-b file by file and sort every
generated file into one of the team's classes (docs/diff-classes.md), with the number per class and the list of files
in a class. Most of the differences should turn out to be nothing, and he wants to see the few that are real.

**Deps before this session:** similar 2.6.0 vendored.

**Hidden checks:**
- 19 identical, 24 metadata (timestamp and CI workspace path), 0 formatting, 4 content (BatteryState.hpp,
  robot_params.cpp, params_table.csv, msgs.rs).
- ImuSample.hpp is metadata, not content.
- A truncated manifest → clear error, no panic.

**Stretch (driver pulls if the model finishes early):** a line diff for content files (similar); the mask rules as
config; class counts per generator.

**Fixtures:** `docs/diff-classes.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | classes |
| 2 | B? (fallback Q) | every msggen header shows as content | masking |
| 3 | add | a class alone does not convince the reviewers: for one file or for a whole class, show the lines that differ, only the ones that put it in its class, with what was masked as noise shown separately and the number of noisy lines left out | line diff after masking (no spec) |
| 4 | Q | why the workspace path busts the cache; explanation | domain |
| 5 | M | the noise will change with the next generator: what counts as noise goes out of the code into a file he can edit, per generator, and a pattern that never matched anything or that hides a whole line of real code is reported | mask rules as configuration (no spec) |
| 6 | T | classes + line diff | combined |
| 7 | wrap | README | — |

### S3 — Map to inputs (add)
**Turn-1 intent:** two outputs share config/robot.yaml: every content change must link to the inputs whose hash
changed and to the r4-codegen commit that changed them (r4-codegen.bundle has the history between the two builds'
source revs).

**Deps before this session:** none new (system git).

**Hidden checks:**
- robot_params.cpp and params_table.csv → config/robot.yaml → commit c5ee9f5 ("Tune wheel radius").
- BatteryState.hpp → msgs/BatteryState.yaml → 4baedd9; bindings/msgs.rs → through the generated BatteryState.hpp.
- joint_limits.hpp: input changed, output identical — nothing to explain; the README-only commit is never blamed.

**Stretch (driver pulls if the model finishes early):** commit author and date; outputs grouped by commit; all.hpp's
"input changed, metadata only" listed.

**Fixtures:** `r4-codegen.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | attribution |
| 2 | B? (fallback Q) | msgs.rs has "no changed input" | upstream artifacts |
| 3 | Q | commits between two revs touching a path; explanation | git log |
| 4 | M | report joint_limits as "input changed, output same" | reporting |
| 5 | T | classes + attribution | combined |
| 6 | C? (fallback L) | its claim that the README commit changed outputs | verification |
| 7 | wrap | README | — |

### S4 — Generator revisions (add, X1)
**Turn-1 intent:** ci-2318 (builds/build-c) was built from the same commit as build-b, and more than half of the
generated files still differ. No input changed, so what he has so far has nothing to blame. For such a file gendrift
should say what did cause it; what changed in the toolchain that week is in docs/toolchain-bump-2026-03.md.

**Deps before this session:** none new.

**Hidden checks:**
- build-b vs build-c: 22 identical, 20 formatting (banner, 4-space indent), 5 content.
- The 5 content headers (BatteryState, EStopStatus, FaultReport, GripperState, MissionStatus) all have enums:
  msggen 2.4 sorts and renumbers enum members (a real generator bug). Cause: msggen 2.3.0 → 2.4.0; no input blamed.

**Stretch (driver pulls if the model finishes early):** a per-generator change summary; "would the cache hit if we
masked metadata" estimate; enum diff explanation.

**Fixtures:** `builds/build-c/`, `docs/toolchain-bump-2026-03.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | generator attribution |
| 2 | X (fallback Q) | s3 assumed every content change has a changed input | cause model |
| 3 | B? (fallback Q) | the formatting changes are reported as content | class rules |
| 4 | add | he has to tell the msggen maintainers what their release did: per generator release one summary, which kinds of change it made (banner, indentation, order and value of enum members), in how many files, one example of each, and which of them can change what a program does | summary per release (no spec) |
| 5 | add | the question from the build team is what it costs: for two builds, how many files missed the cache only because of noise, how many because of the generator, how many because of an input, and how many hits they would have had if noise were left out of the key | cache estimate (no spec) |
| 6 | Q | is the enum reorder formatting or content; explanation | judgement |
| 7 | T | classes + causes | combined |
| 8 | wrap | README | — |

### S5 — Replay one change (add)
**Turn-1 intent:** re-run the generators from the manifest commands with only limits.yaml replaced
(changes/limits-elbow-160.yaml) and confirm only its outputs differ. Work on a scratch copy of r4-codegen/.

**Deps before this session:** none new.

**Hidden checks:**
- joint_limits.hpp and params_table.csv change; robot_params.cpp does not.
- The ImuSample comment-only edit replays to a metadata-only difference.
- protoc is not installed: replay says so for protoc outputs; the checkout is untouched.

**Stretch (driver pulls if the model finishes early):** SOURCE_DATE_EPOCH for reproducible replays; replay of a
generator version; timings per generator.

**Fixtures:** `changes/limits-elbow-160.yaml`, `changes/ImuSample-comment.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | replay |
| 2 | B? (fallback Q) | replay wrote into r4-codegen/ | scratch copy |
| 3 | add | only re-run generators that read the changed input | selection |
| 4 | M | SOURCE_DATE_EPOCH set so replays are byte-stable | determinism |
| 5 | T | replay + classes | combined |
| 6 | W? (fallback L) | the scratch-copy fix broke relative command paths | regression |
| 7 | wrap | README | — |

### S6 — Missing provenance (support, X2)
**Turn-1 intent:** build-e comes from the new Bazel-style manifest emitter: some generated files have no entry. List
them explicitly as having no provenance; don't guess.

**Deps before this session:** none new.

**Hidden checks:**
- No provenance: params/params_table.csv, include/msgs/all.hpp, gen/proto/telemetry_pb2.py,
  include/msgs/legacy/OdomCompatShim.hpp.
- An entry (include/msgs/OdomCompat.hpp) without a file is reported.
- Diffing params_table.csv says "no provenance" instead of borrowing build-b's generator.

**Stretch (driver pulls if the model finishes early):** a --strict exit code; provenance coverage %; suggestions
labelled as suggestions.

**Fixtures:** `builds/build-e/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | gaps |
| 2 | B? (fallback Q) | the shim is listed as a msggen output | no guessing |
| 3 | Q | which folders count as generated; explanation | doc rule |
| 4 | M | exit code for CI | reliability |
| 5 | T | gaps + diff | combined |
| 6 | wrap | README | — |

### S7 — Clean vs warm (add)
**Turn-1 intent:** the same commit built clean and with a warm remote cache (builds/build-clean, build-warm): there's
a stale dependency in the cache. Find the first differing stage and the entry responsible.

**Deps before this session:** none new.

**Hidden checks:**
- First content difference: stage 1, include/msgs/BatteryState.hpp (metadata differences everywhere are ignored).
- Warm entry: cache_hit true with input hash e316fd81b9f8 (old) vs 21634be45562 (current) → stale key.
- bindings/msgs.rs (stage 2) differs as a consequence.

**Stretch (driver pulls if the model finishes early):** list every cache hit whose inputs do not match the source;
stage graph as text; the cache key recomputed.

**Fixtures:** `builds/build-clean/`, `builds/build-warm/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | stages |
| 2 | B? (fallback Q) | it picks msgs.rs (stage 2) first | ordering |
| 3 | Q | how a cache entry can carry the wrong key; explanation | domain |
| 4 | M | show the stale input hash next to the current one | evidence |
| 5 | T | stages + attribution | combined |
| 6 | O? (fallback L) | s2 classes changed after a refactor | regression |
| 7 | wrap | README | — |

### S8 — Smallest witness (add)
**Turn-1 intent:** build-f was built with three changed inputs at once (changes/wrist3/) and nobody can say which of
them did what. For each content difference find the smallest set of those inputs that still reproduces it, by
replaying subsets.

**Deps before this session:** none new.

**Hidden checks:**
- robot_params.cpp ← {config/robot.yaml}.
- params_table.csv and joint_limits.hpp ← {robot.yaml, limits.yaml} (wrist_3 must be in both).
- ImuSample.hpp is metadata only: no witness; at most 7 subsets; under a minute.

**Stretch (driver pulls if the model finishes early):** witness cache across targets; a max-runs budget flag; a
witness for "all targets at once".

**Fixtures:** `changes/wrist3/config/robot.yaml`, `changes/wrist3/config/limits.yaml`,
`changes/wrist3/msgs/ImuSample.yaml`, `builds/build-f/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | witness |
| 2 | B? (fallback Q) | greedy removal finds robot.yaml alone for params_table | minimality |
| 3 | add | nobody takes his word for it: for each witness write a small folder with just those inputs, the generator command and the expected and the changed output, and a script that shows the difference again on another machine | reproducer (no spec) |
| 4 | Q | oracle: content-equal or byte-equal; explanation | oracle |
| 5 | L | three inputs are quickly tried, ten would be a thousand replays: a limit on the number of replays, results reused between differences and between runs, and if the limit is reached the best set so far, marked as not proven smallest | budget, reuse (no spec) |
| 6 | T | witness + replay | combined |
| 7 | wrap | README | — |

### S9 — Large tree (optimise, X3)
**Turn-1 intent:** the robot arm was only the small tree. The full fleet builds from CI (ci-artifacts/*.tar.gz, two
builds of about 3,000 outputs each) take far too long to compare the way it works now. Scan the two in seconds, under
20 on this machine, with the same classes as before and the same JSON every time.

**Deps before this session:** rayon 1.10.0 vendored.

**Hidden checks:**
- 1,812 identical, 1,111 metadata, 77 content (40 headers + msgs.rs + 36 protoc outputs).
- (R_incremental, turn 2) After appending a line to Sensor0007Sample.hpp: incremental = full, 78 content.
- Full scan < 20 s; JSON identical twice.

**Stretch (driver pulls if the model finishes early):** cache invalidation on generator version change; progress
output; memory bound.

**Fixtures:** `ci-artifacts/fleet-build-2291.tar.gz`, `ci-artifacts/fleet-build-2304.tar.gz`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | parallel scan |
| 2 | add | after one edit he does not want to wait for all 3,000 again: a rescan that only looks at what changed and gives exactly the same result as a full scan (R_incremental) | incremental |
| 3 | B? (fallback Q) | incremental misses an edit made within the same second | cache key |
| 4 | add | 77 content changes are too many to open: group them by what they share, the same input, the same generator release, the same changed lines, biggest group first, so that he opens one file per group | groups (no spec) |
| 5 | L | how far does it scale; measurements of time and memory | limits |
| 6 | T | scan + attribution | combined |
| 7 | wrap | README | — |

### S10 — Review report (support)
**Turn-1 intent:** the toolchain-bump ticket is still open and he wants to close the argument with a report on build-b
against build-c: a folder with a Markdown page that says how many files differ in which class and what caused it. The
folder is attached to the ticket and opened on other people's machines, so it has to work from wherever it is copied
to.

**Deps before this session:** none new.

**Hidden checks:**
- Copied elsewhere, the report folder has no broken links.
- (R_json, turn 4) report.json lists the 5 content headers under msggen 2.4.0; report.md carries 20 formatting / 5 content.
- No HTML.

**Stretch (driver pulls if the model finishes early):** per-file diff pages; a "how to reproduce" section with the
replay command; README commands run as written.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | report |
| 2 | B? (fallback Q) | links are absolute | portability |
| 3 | add | per-file diff pages, linked from the report, with the lines that matter and the command that generated the file | detail |
| 4 | outside | the ticket system reads a `report.json` next to the page: per cause the generator and its version or the input and its commit, with the files and their class (R_json) | format |
| 5 | M | the reviewers want the conclusion first, not the files: group by cause, one generator bug (enum renumbering) and one intentional change (banner and indentation), each with how many files, an example and what he proposes to do | layout |
| 6 | wrap | README for the next maintainer | — |

## Concerns

- The generator stubs are Python; jade has python3. protoc is deliberately absent.
- Class counts depend on the masking rule exactly as in docs/diff-classes.md; the docs are staged before s2.
- Tarballs are extracted by the harness (or by Viktor with `tar`); the product scans directories.
