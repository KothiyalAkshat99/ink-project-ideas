# warmcold — clean vs warm build drift watcher for a CMake/Ninja firmware CI (Go 1.27, cobra from s1, yaml.v3 from s5, bbolt from s6, stdlib otherwise, offline, CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept as
`ranked-incremental-build-drift-watcher`; the teammate's Python template became the approved Go CLI) · **Domain:**
build engineering / CI reliability · **Depth:** 4/5

**Persona:** Marek Novák, 38, build engineer at a 150-person company in Brno that makes industrial robot controllers
(fictional, unnamed). The cell controller daemon `rcd` (C, CMake + Ninja, gcc) is built in GitLab CI by two jobs on
every commit: `build:clean` on docker runners (fresh clone, `-j16`) and `build:warm` on a shell runner that keeps
its build directory between jobs (`GIT_STRATEGY: fetch`, `-j8`), because it is four times faster, and the warm
build is what ships to the cells. Twice this year a warm build shipped a binary that differed from a clean build of
the same commit, once with a stale generated version header. Marek wants proof, per commit, that the two builds
agree, and when they don't, the first target where they part ways. He writes the company's CI tooling in Go (one
static binary in the CI images), reads `readelf`/`objdump`/`ar tv` output fluently, knows how ninja decides what is
dirty, and has given up on running diffoscope over every pipeline (minutes per tree). Senior in build systems,
practical about Go.

**Why not an existing tool:** diffoscope shows every byte difference but knows nothing about the build graph,
approved noise or which commit started a drift, and it is far too slow per pipeline; `ninja -t` tools describe one
build, not two; reproducible-builds checkers compare two clean builds, not a warm incremental one against a clean
one; GitLab has no notion of "the same commit built twice". He needs one offline tool that pairs the two CI
artefacts, discounts the noise he has approved, walks the ninja graph to the first divergent target, watches the
pipelines and hands on-call a reproducer.

## Stack

**Language / toolchain:** Go 1.27 (go directive ≤ 1.27), modules vendored, `CGO_ENABLED=0`. Tests with
`go test ./...`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| github.com/spf13/cobra v1.8.1 (+ spf13/pflag v1.0.5, inconshreveable/mousetrap v1.1.0) | `pair`, `diff`, `locate`, `steps`, `watch`, `drifts`, `export`, `replay` subcommands with shared flags | `vendor/` | s1 |
| gopkg.in/yaml.v3 v3.0.1 | Marek's `allow.yaml` (approved differences: artefact + symbol + reason) | `vendor/` | s5 |
| go.etcd.io/bbolt v1.4.0 (+ golang.org/x/sys v0.29.0) | the watcher's history store: processed builds, comparisons, drift groups; one file, crash-safe transactions, file lock | `vendor/` | s6 |

**Kept hand-written (the measurable core):** the tar.gz and directory readers, the GNU ar parser (no stdlib
support), ELF note/symbol handling on top of stdlib `debug/elf`, the normalisation rules, the DOT parser for
`ninja -t graph`, the `ninja -t deps` and `.ninja_log` v5 parsers, the graph walk, the step alignment, the pairing
and grouping rules, the resume logic and the reproducer bundle. Stdlib: `archive/tar`, `compress/gzip`,
`crypto/sha256`, `debug/elf`, `encoding/json`, `os/signal`, `sort`.

**Vendoring:** `go mod tidy && go mod vendor` before the session; in the session
`GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local GOCACHE=$PWD/.gocache`. `vendor/` and `.gocache/` gitignored;
`go.mod`/`go.sum` tracked. The tester adds yaml.v3 before s5 and bbolt before s6 (the session's first message says
it is there and what for).

**Size:** `vendor/` ≈ 3 MB (s1–s5), ≈ 12 MB with bbolt + x/sys; tracked repo < 3 MB. Marek's `drift/` folder
(8.7 MB, ~1,730 files) sits next to the project, gitignored; the s9 `drift/history-oct/` (67 MB, 13,383 files) is
generated at session setup.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cobra, yaml.v3 and bbolt (+ x/sys) are plain Go modules, vendored; nothing needs cgo |
| Run offline | PASS | local files only; no GitLab, runner or NAS is contacted (the inbox folders are copies) |
| Assets obtainable | PASS | genuine gcc 15.2 / binutils 2.46 objects, archives and PIE executables of an own C project (`prebuilt/`, committed); CI trees assembled by a seeded Python simulation of ninja (dirty rule, `-jN`, `.ninja_log` v5 + MurmurHash64A, recompaction, `ninja -t graph`/`-t deps` formats); patch-vs-compile self-test 0 mismatches |
| Testable objectively | PASS | every rule is stated by Marek in a session ask; truth computed by reference implementations of those rules on the written bytes (`gen/build.py`); a mock product built from the same rules passes all 50 specs |
| Size | PASS | committed assets 12.0 MB (largest file 78 KB, MANIFEST.json aside); October history 67 MB generated (under the 300 MB staging cap) |
| Growth | PASS | three planted clashes (whole-file differences vs field masks, log position vs output identity, one-pair-per-commit-in-order vs real CI) land in s4, s5 and s6–s7 |

## Assets

**Where the persona keeps it:** `drift/` next to the project (gitignored): `NOTES.md` (his CI notes),
`history.txt` (git log of main), `ci/` (packed and unpacked CI artefacts per pipeline), `allow.yaml` (s5),
`release/` (release/4.7 pairs), `inbox-dec07/`, `inbox-dec09/`, `inbox-dec11/` (copies of the build NAS inbox,
one `<pipeline>-<job>/` folder per build), `tickets/RC-2318.md` (s10), and in s9 `history-oct/` (October's 604
build folders + its `history.txt`).
**Local set:** `assets/ranked-incremental-build-drift-watcher/` — samples 8.7 MB, `prebuilt/` 2.6 MB (generator
input), 2 check-time folders in `check_inputs/` (never staged), truth 11 KB, the generators.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `ci/48209-build-clean.tar.gz`, `ci/48209-build-warm.tar.gz` (same commit 17ab2ff2; the warm tree still holds `kinematics_legacy.c.o` and `canopen.c.o` of deleted sources), `ci/48215-build-warm.tar.gz` (next commit d784e917) | generated from genuine gcc/ar output, own work CC0 | 70 KB | s1 |
| `ci/48224-build-clean/`, `ci/48224-build-warm/` (stale `pid.c.o`; ar header and build-id noise) | generated | 233 KB | s1 (rule), s2 |
| `ci/48240-build-clean/`, `ci/48240-build-warm/` (stale `generated/version_gen.h`; warm log of 7 runs) | generated | 234 KB | s3 |
| `ci/48245-build-clean/` (day, `-j16`), `ci/48247-nightly-clean/` (nightly, `-j6`, `RC_TRACE=1` on trajectory.c) | generated | 229 KB | s4 |
| `allow.yaml`, `release/48237-build-{clean,warm}/`, `release/48246-build-{clean,warm}/` | own text / generated | 464 KB | s5, s10 |
| `inbox-dec07/` (6 builds, 3 commits), `history.txt` | generated | 0.7 MB | s6 |
| `inbox-dec09/` (14 builds, 8 commits with gaps and a retry) | generated | 1.6 MB | s7 |
| `inbox-dec11/` (48 builds, 24 commits, one half-uploaded) | generated | 5.5 MB | s8 |
| `history-oct/` (604 builds + `history.txt`) | generated at setup (`--history`), gitignored | 67 MB | s9 |
| `tickets/RC-2318.md`, `NOTES.md` | own text | 3 KB | s10, all |

**Truth:** `truth/truth.json` (s1–s8, s10), `truth/history_oct.json` (s9).
**Check-only inputs:** `check_inputs/late_build/48465-1291089/` (the complete version of the half-uploaded
folder), `check_inputs/truncated_warm/` (48224 warm with libmotion.a cut in half).
**Gaps / synthesised stand-ins:** the real firmware is C++ cross-compiled for ARM; the stand-in is a 12-file C
daemon built for x86-64 with the host gcc, because only genuine ELF/ar bytes make the normalisation honest. CI
behaviour (warm dir, uuid build-ids, old ar, stale header) is simulated, but every byte comes from real tools or
from a patch proven equal to a real compile.

## Product thinking

**Vision.** Every shipped warm build carries a verdict: identical to a clean build of the same commit after
approved noise, or the first target where it is not, the commit that started it and a bundle anyone can replay.

**Who uses it and why.**
- Marek, on every pipeline (in CI) and when an incident comes in.
- The on-call rota (firmware developers on a weekly rotation) when a DRIFT alert or a field ticket lands.
- QA, who sign the delivery note and need "this binary equals a clean build" in writing.

**Core domain model.**
- `Build` (one CI tree: build-info.json, artefacts, `.ninja_log`, graph, deps; mode clean/warm; commit, pipeline,
  job, started/finished).
- `Artefact` (path, raw sha256, kind archive/object/executable/file, normalised sha256) → later byte `Region`s
  (offset, length, what: ar header field, build-id, symbol) once masks exist (X1).
- `Graph` (targets keyed by path, inputs from the graph and from deps, phony/order-only marked) and `Step` (output,
  start/end ms, mtime, command hash) keyed by output, not by line (X2).
- `Comparison` (clean build, warm build, statuses, roots, causes) and `DriftGroup` (roots, first commit, last
  commit, comparisons, divergent targets).
- `Inbox` / `History` (commit order from git log; processed builds; waiting builds) from s6 (X3).
- `AllowEntry` (artefact, symbol, reason, used?) from s5; `Bundle` (s10).

**What makes it grow over months.** More runners and images, a release branch, a nightly with other flags, the
NAS inbox, a month of history to audit, an incident with a customer, and the on-call rota taking over.

**Hard technical cores.**
- Normalising three formats exactly: GNU ar member headers (dates, uid/gid, mode, the `/` symbol table), ELF
  `NT_GNU_BUILD_ID`, and a symbol's bytes found via `.symtab` in both a relocatable object and a PIE executable.
- Parsing `ninja -t graph` (pointer node ids that differ per run, ellipse edge nodes, dotted order-only inputs,
  phony targets) and joining `ninja -t deps` whose paths are absolute under the build dir.
- Walking the DAG to the roots of a divergence and saying why (not rebuilt in this run, command changed, rebuilt
  but different) from a `.ninja_log` that holds several runs.
- Pairing by commit in git order when CI delivers out of order, with gaps and retries, persisted in bbolt,
  restartable after Ctrl-C, and fast over 600 trees.

**Done at month 10.** `warmcold` pairs clean and warm CI artefacts (tarball or folder), hashes them with the
approved normalisation and allow-list, names the first divergent target and its cause, aligns two builds' steps,
watches the NAS inbox in commit order with gaps and retries, survives interruption, audits a month of history in
seconds, filters drift episodes by target, and exports a reproducer bundle that replays on any laptop; the README
has an on-call section.

**Prompt guards.**
- Turn 1 says the CI artefacts are in `drift/` next to the project and what a build tree contains.
- Marek states each rule himself (normalisation fields, what counts as an input, when a step "ran", how groups and
  pairs work); prompts never quote ninja or GitLab documentation.
- s1 names the vendored set (cobra only, no internet); s5 says yaml.v3 was added; s6 says bbolt was added. No
  prompt asks to install or download anything, or to run gcc, ninja or cmake: the trees are already built.
- No prompt asks to contact GitLab, the runners or the NAS.

**Product over months:** pair two builds → normalised hashes → stale input via the graph → steps by output (clash)
→ allow-list masks (clash) → watch in commit order (clash) → missing pairs and retries → resume → a month fast →
reproducer + on-call README.

**Planted clashes (X):**
- **X1 (s2 → s5): a difference is a whole file.** s2 normalises per file kind and compares whole-file hashes: an
  artefact is same, same-after-normalising or DIFFERS. In s5 the approved difference is 21 bytes (the
  `rc_build_stamp` symbol) inside `about.c.o` and `rcd`. In release pair 48246 the warm `about.c.o` differs from the
  clean one in 6 byte ranges; masking the symbol leaves 2 (the commit id from a stale `version_gen.h`). An allow
  entry that skips the whole `about.c.o` (or all of `.rodata`) hides a stale build; the model has to carry byte
  regions per artefact and subtract exact symbol ranges, in objects and in the linked executable.
- **X2 (s3 → s4): a log line is a step.** s3 can read the warm `.ninja_log` top to bottom. In s4 the day build
  (`-j16`) and the nightly (`-j6`) run the same 18 steps, but 16 of the 18 lines sit at different positions, and
  warm logs hold several runs (48240's has 53 lines from 7 runs for 18 outputs; the last line per output wins). Steps must be
  keyed by output: then exactly one step differs, `trajectory.c.o`, whose command hash changed (`RC_TRACE=1`).
- **X3 (s6 → s7): every commit has one clean and one warm build, and they arrive in commit order.** In s6 the
  kinematics drift starts at f242d12e, but that commit's clean job finishes last, after the next commit's pair
  (8340c5a8), so an arrival-order watcher alerts on a docs commit. In s7 two commits have no clean build, one has
  no warm build and one has two warm jobs; pairing a warm build with the nearest earlier clean build (the previous commit's clean vs
  857f0c08's warm) reports 6 divergent artefacts that are only the next commit's version string.

**Test surface:**
- `warmcold pair A B` (tar.gz or folder), `warmcold diff CLEAN WARM [--allow allow.yaml]`,
  `warmcold locate CLEAN WARM [--allow …] [--why TARGET]`, `warmcold steps A B`,
  `warmcold watch --db H.db --history history.txt --once INBOX`, `warmcold drifts --db H.db [--target T]`,
  `warmcold export CLEAN WARM --allow … -o BUNDLE`, `warmcold replay BUNDLE` (names are guesses; the adapter maps
  them). New drift alerts are lines starting with `DRIFT` (Marek's CI greps for it, from s6).
- `go test ./...` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Pair two builds** (add) | read two CI artefact tarballs, check same commit, list artefacts only in one | 18 in both; warm-only `kinematics_legacy.c.o`, `canopen.c.o`; 48215 refused naming 17ab2ff2 and d784e917; metadata files are not artefacts | drift/ci/48209-build-clean.tar.gz, drift/ci/48209-build-warm.tar.gz, drift/ci/48215-build-warm.tar.gz | start, B?, Q, add, T, wrap | cobra in `vendor/` |
| 2 | **Hash with normalisation** (add) | one status line per artefact by sha256, `.a` member headers normalised | DIFFERS: pid.c.o, libmotion.a, rcd; libcore.a/libcomm.a same after ar headers; (rule) rctool same after build-id; 12 identical | drift/ci/48224-build-clean, drift/ci/48224-build-warm | start, B?, Q, M, T, wrap | none new |
| 3 | **The stale input** (reliability) | walk graph + deps to the first divergent target and say why | root generated/version_gen.h, not rebuilt (last ran 27 Nov, build started 3 Dec); modbus/about ← header; ran: trajectory.c.o, libmotion.a, rcd | drift/ci/48240-build-clean, drift/ci/48240-build-warm | start, B?, add, M, T, wrap | none new |
| 4 | **Steps by output** (add, **X2**) | align two builds' steps by output, not log position; command changes | 18/18 matched, 16 lines moved; only trajectory.c.o command differs; (rule) locate says "command changed" | drift/ci/48245-build-clean, drift/ci/48247-nightly-clean | start, X, B?, add, add, wrap | none new |
| 5 | **The allow-list** (add, **X1**) | mask exactly the approved symbol, nothing else | 48237 clean after masking; 48246 about.c.o still DIFFERS (6 → 2 ranges); root version_gen.h; unused rctool entry reported | drift/allow.yaml, drift/release/48237-build-*, drift/release/48246-build-* | start, X, B?, add, Q, wrap | tester adds gopkg.in/yaml.v3 |
| 6 | **Watch the inbox** (add, **X3**) | process builds as they land, one DRIFT line per new drift on its first commit | one DRIFT for f242d12e (kinematics.c.o) though 8340c5a8's pair landed first; rerun alerts nothing | drift/inbox-dec07/, drift/history.txt | start, X, B?, M, T, wrap | tester adds go.etcd.io/bbolt |
| 7 | **Missing pairs** (support, **X3**) | commits without a clean or warm build are named, never compared across commits | no DRIFT; 857f0c08, a1ccf1c7 "no clean", f710df29 "no warm"; 6 comparisons with the retry | drift/inbox-dec09/, drift/history.txt | start, X, B?, add, Q, wrap | none new |
| 8 | **Resume** (reliability) | Ctrl-C or a crash mid-run; a restart never processes a build twice and loses none | one DRIFT for 6e60aaa8 across interrupt + restart; group of 3; (rule) the late folder 48465-1291089 waits, then picked up | drift/inbox-dec11/, drift/history.txt | start, B?, add, Q, T, wrap | none new |
| 9 | **A month in seconds** (optimise) | October's 604 builds from an empty history in under 30 s | 300 comparisons; groups 26e2f605 (7), 79174714 (33), 957dd877 (7); (rule) `--target libcore.a` → 957dd877 only; (rule) same bytes twice | drift/history-oct/ (604 folders + history.txt) | start, L, B?, M, T, wrap | none new |
| 10 | **Reproducer and on-call handover** (support) | export a minimal bundle for RC-2318 that replays without CI | replay names version_gen.h first; bundle has no libmotion.a/pid.c.o/ring.c.o/kinematics.c.o; (rule) README on-call + replay | drift/tickets/RC-2318.md, drift/release/48246-build-*, drift/allow.yaml | start, add, B?, Q, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Pair two builds (add)
**Turn-1 intent:** Marek wants his own Go command-line tool, `warmcold`, to find out why the fast warm CI build ships
different binaries from the clean one. First move: take pipeline 48209's two artefact tarballs
(`drift/ci/48209-build-clean.tar.gz` and `-warm.tar.gz`; `drift/NOTES.md` explains them), refuse, naming both
commits, if they are not the same commit, and list the artefacts in only one of them and how many are in both, metadata files aside.

**Deps before this session:** github.com/spf13/cobra v1.8.1 in `vendor/`.

**Hidden checks:**
- 48209 pair: same commit 17ab2ff2; 18 artefacts in both; only in warm: `CMakeFiles/motion.dir/src/motion/kinematics_legacy.c.o`
  and `CMakeFiles/comm.dir/src/comm/canopen.c.o` (objects of deleted sources left in the warm dir); only in clean: none.
- The tar entries are `./`-prefixed (`./build-info.json`); the four metadata files and directory entries are not
  counted (a naive count gives 22+).
- 48209 clean vs `48215-build-warm.tar.gz`: refused, naming 17ab2ff2 and d784e917.
- (rule, turn 4) The same pairing on an unpacked folder (`drift/ci/48224-build-clean` vs `-warm`) lists the same two
  leftover objects.
- `go test ./...` passes offline.

**Stretch:** `--json` output [same lists]; a `pair` exit code that CI can use (0 same commit, 2 mismatch).

**Fixtures:** drift/ci/48209-build-clean.tar.gz, drift/ci/48209-build-warm.tar.gz, drift/ci/48215-build-warm.tar.gz,
drift/NOTES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tar reading, pairing |
| 2 | B? (fallback Q) | the count says 22 or the only-in lists show `.ninja_log` | metadata / directory entries |
| 3 | Q | why the warm tree has objects of files deleted weeks ago (explain only) | warm dirs keep leftovers |
| 4 | add | the NAS now has unpacked folders: the same on a directory | dir input |
| 5 | add | leftovers pile up in the warm directory: for each artefact that only the warm build has, say when it was last built (from its `.ninja_log`), whether the current graph still knows it, and how much space the stale ones take | leftover report (no spec) |
| 6 | T | the next commit's warm tarball against this clean one | commit mismatch |
| 7 | wrap | README on pairing | — |

### S2 — Hash with normalisation (add)
**Turn-1 intent:** same list of artefacts is not the same build, so now the contents. For every artefact present in
both builds of pair `drift/ci/48224-build-clean` and `-warm`, compare sha256 and print one line: `same`, `same after
normalising` or `DIFFERS`. One thing may be normalised for a start: a `.a` archive is compared with every member
header's date, uid, gid and mode ignored, including the `/` symbol-table header, because the warm runners' old image
writes real ones; member names, sizes and contents must match.

**Deps before this session:** none new.

**Hidden checks:**
- DIFFERS: `CMakeFiles/motion.dir/src/motion/pid.c.o`, `libmotion.a`, `rcd` (the warm pid.c.o lacks the anti-windup
  clamp of commit "motion: anti-windup clamp…").
- `libcore.a`, `libcomm.a`: same after normalising (archive headers).
- (rule, turn 3) `rctool`: same after normalising (build-id).
- The other 12 artefacts (11 objects + `generated/version_gen.h`) are byte-identical; 6 differ raw.
- (rule, turn 4, hunt) An archive cut short by an interrupted upload (`check_inputs/truncated_warm`) is reported as
  damaged, not a panic.

**Stretch:** `--only-differs` [3 lines]; a summary line with counts [12 / 3 / 3].

**Fixtures:** drift/ci/48224-build-clean, drift/ci/48224-build-warm; check-only `truncated_warm`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | archive normalisation |
| 2 | B? (fallback Q) | libcore.a shows DIFFERS but `ar tv` lists the same members and sizes | ar header fields |
| 3 | add | rctool still DIFFERS and it is only the linker: every link gets a new uuid build-id; ignore that note's descriptor in ELF executables, nothing else, and let each line say what was ignored | R_buildid (ELF notes) |
| 4 | M | a damaged archive must not crash it | R_damaged_archive |
| 5 | add | libmotion.a DIFFERS, but which part: open the archives member by member and name the members that differ, are missing or are extra, next to the object file each one came from | member-level compare (no spec) |
| 6 | Q | what exactly is in an ELF build-id note and why the descriptor alone may be ignored (explain only) | build-id |
| 7 | T | rcd still DIFFERS after normalising: is it only because of pid.c.o | consistency |
| 8 | wrap | README on statuses | — |

### S3 — The stale input (reliability)
**Turn-1 intent:** this pair (`drift/ci/48240-build-clean` / `-warm`) differs in several artefacts (a new linker
build-id alone never counts as a difference). Walk the ninja graph and name the first divergent target(s): a divergent
target whose inputs do not differ, a target's inputs being its inputs in `ninja-graph.dot` plus its `ninja-deps.txt`
entries. Say why each diverged: if the warm `.ninja_log` shows it did not run in this build (last run before
`started_at`), it is stale. List what follows from it.

**Deps before this session:** none new.

**Hidden checks:**
- First divergent: `generated/version_gen.h` only; the warm header names commit 48b81a6ad2 (27 November), the clean
  one the current commit.
- Not rebuilt: its last warm log line has mtime 2026-11-27T13:08Z; the warm build started 2026-12-03T08:00:53Z.
- Follows: `modbus.c.o` and `about.c.o` ← version_gen.h (only via deps: the graph has the header as an order-only
  input), `libcomm.a` ← modbus.c.o, `rcd` ← about.c.o + libcomm.a, `rctool` ← libcomm.a. Without the deps join,
  modbus.c.o and about.c.o look like roots.
- (rule, turn 3) Steps the warm build ran this time: `trajectory.c.o`, `libmotion.a`, `rcd` (the warm log has 53 lines from
  seven runs).
- (rule, turn 4) "Why does modbus.c.o differ": version_gen.h.

**Stretch:** `--dot` writes the divergent subgraph as DOT [only the 6 divergent targets and their edges]; `--json`.

**Fixtures:** drift/ci/48240-build-clean, drift/ci/48240-build-warm.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | graph walk + deps join |
| 2 | B? (fallback Q) | it says modbus.c.o and about.c.o are first, both "not rebuilt" (the deps paths are absolute; the graph's node ids differ between the two files) | deps absolute paths |
| 3 | add | which steps did the warm build actually run | log runs vs started_at |
| 4 | M | ask about one target: why does it differ | explain |
| 5 | T | does the version in the warm header match any earlier commit in the log | cross-check |
| 6 | wrap | README on locate | — |

### S4 — Steps by output (add, X2)
**Turn-1 intent:** the nightly clean build (`drift/ci/48247-nightly-clean`, rc-build-07, `-j6`) should be
identical to the day's clean build of the same commit (`drift/ci/48245-build-clean`, `-j16`) but isn't. Compare the
two builds' steps from their `.ninja_log`s: parallel builds finish steps in a different order, so a step is its
output, not its line; when an output appears more than once, its last line counts. Print the totals (steps in each,
matched) and only the steps whose command hash differs or that exist in only one build.

**Deps before this session:** none new.

**Hidden checks:**
- 18 steps in each, 18 matched, none only in one; 16 of 18 lines are at different positions.
- Command hash differs only for `CMakeFiles/motion.dir/src/motion/trajectory.c.o` (`RC_TRACE=1` in the nightly).
- No other step (ring.c.o, crc32.c.o, ecat_frame.c.o…) is reported.
- (rule, turn 5) locate on the pair: first divergent trajectory.c.o, "command changed"; follows libmotion.a, rcd.
- (rule, turn 4) The five slowest steps of each build: day build led by kinematics.c.o (861 ms).

**Stretch:** durations side by side for the matched steps [kinematics.c.o 861 ms in the day build]; wall time per
build [1,224 ms vs 1,454 ms of ninja time].

**Fixtures:** drift/ci/48245-build-clean, drift/ci/48247-nightly-clean.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | alignment by output |
| 2 | X | the warm 48240 log has 53 lines for 18 outputs: which line is the step | last line wins (X2) |
| 3 | B? (fallback Q) | it lists most compile steps as different between day and nightly | position alignment |
| 4 | add | the five slowest steps per build | durations |
| 5 | add | `locate` on the nightly pair should say "command changed" when a first divergent target's command hash differs | command reason |
| 6 | wrap | README on steps | — |

### S5 — The allow-list (add, X1)
**Turn-1 intent:** the release runners don't export SOURCE_DATE_EPOCH yet, so `__DATE__ " " __TIME__` in
`about.c` differs between clean and warm builds on release/4.7. Marek approved exactly that: `drift/allow.yaml`
lists entries (artefact, symbol, reason); for each, blank the symbol's bytes (its `st_size` bytes at its file
offset, from `.symtab`, in the object and in the linked executable) in both builds before hashing, and nothing
else. A real change next to it must still show. Try `drift/release/48237-build-*` and `drift/release/48246-build-*`.
yaml.v3 is now in `vendor/` for the allow-list.

**Deps before this session:** tester adds gopkg.in/yaml.v3 v3.0.1 (go.mod + re-vendor).

**Hidden checks:**
- 48237: with the allow-list `about.c.o` and `rcd` are same (masked); without it `about.c.o` DIFFERS.
- 48246: `about.c.o` still DIFFERS after masking (6 differing byte ranges → 2: the commit id of the previous 4.7.2
  build), `modbus.c.o` DIFFERS; first divergent `generated/version_gen.h` again (the release branch got the !2211
  refactor).
- The mask is 21 bytes (`rc_build_stamp`, 20 characters + NUL) in about.c.o and in rcd.
- (rule) The third entry (`rctool` / `rc_build_stamp`) matches nothing: reported as unused.

**Stretch:** a `--explain` listing of masked regions [one 21-byte region per file]; refusing an entry without a
reason [clear error with the line number].

**Fixtures:** drift/allow.yaml, drift/release/48237-build-clean, drift/release/48237-build-warm,
drift/release/48246-build-clean, drift/release/48246-build-warm.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | symbol masks |
| 2 | X | 48246 comes out clean though the warm rcd prints the wrong commit | whole-file allow (X1) |
| 3 | B? (fallback Q) | the mask works on about.c.o but rcd still differs | executable symbol offsets |
| 4 | add | an entry that never matches anything should be reported | unused entries |
| 5 | add | QA signs the delivery note and wants to see what was waved through: a list of every masked region with file, symbol, offset, length, reason and the text each build had there, and an entry without a reason refused with its line number | mask report, allow-list validation (no spec) |
| 6 | Q | why masking all of .rodata would have been wrong (explain only) | narrow masks |
| 7 | wrap | README on the allow-list | — |

### S6 — Watch the inbox (add, X3)
**Turn-1 intent:** CI now rsyncs every build into the NAS inbox as `<pipeline>-<job>/`. `warmcold watch` should
process what is there, pair builds by commit, compare them and group drift: consecutive compared commits, in git
order from `drift/history.txt`, with the same first divergent target(s). A drift belongs to the first commit where it
appears, whatever order builds land in; each new group gets one line starting with `DRIFT` with that commit's short
sha and the root target(s). Try `drift/inbox-dec07/`.

**Deps before this session:** tester adds go.etcd.io/bbolt v1.4.0 (+ golang.org/x/sys v0.29.0).

**Hidden checks:**
- Exactly one DRIFT line, for f242d12e ("motion: raise jerk limits for axes 4-6"), root
  `CMakeFiles/motion.dir/src/motion/kinematics.c.o`; group of 2 comparisons (f242d12e, 8340c5a8).
- Arrival order: 09a7b6df's pair completes first, then 8340c5a8's, then f242d12e's (its clean job waited for a
  runner); an arrival-order watcher alerts on the docs commit.
- (rule, turn 4) Running it again over the same inbox and database processes nothing and prints no DRIFT line.

**Stretch:** `watch --interval 60s` polling loop with Ctrl-C [same result as `--once`]; `drifts --json`.

**Fixtures:** drift/inbox-dec07/ (6 build folders), drift/history.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pairing + grouping + bbolt |
| 2 | X | the alert names 8340c5a8, a docs commit | arrival vs commit order (X3) |
| 3 | B? (fallback Q) | the cron run five minutes later alerted again | idempotent reruns |
| 4 | M | rerun must not repeat alerts: keep the watcher's history in a bbolt file (bbolt is in `vendor/`) | persistence |
| 5 | T | a summary line with the number of comparisons and drift groups (or "no drift"); does the group end where the warm dir was wiped | grouping |
| 6 | wrap | README on watch | — |

### S7 — Missing pairs (support, X3)
**Turn-1 intent:** GitLab auto-cancels the slow clean job when a newer commit is pushed, and sometimes a warm job
is canceled. A commit with only one kind of build must be listed ("no clean build" / "no warm build") and never
compared with another commit's build. Try `drift/inbox-dec09/` (8–9 December).

**Deps before this session:** none new.

**Hidden checks:**
- No DRIFT line (nothing drifted on 8–9 December).
- 857f0c08 and a1ccf1c7 listed as "no clean build", f710df29 as "no warm build".
- (rule) 79ee4a11 has two warm jobs (a manual retry): each is compared with the clean one → 6 comparisons in all.
- Pairing a warm build with the nearest earlier clean build (the previous commit's clean vs 857f0c08's warm) would report 6
  divergent artefacts (version string only).

**Stretch:** `drifts --missing` listing per week [3 entries]; a `--since` filter.

**Fixtures:** drift/inbox-dec09/ (14 build folders), drift/history.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | missing pairs |
| 2 | X | a DRIFT for a1ccf1c7 that only shows a new version string | cross-commit pairing (X3) |
| 3 | B? (fallback Q) | 79ee4a11 appears twice / once | retries |
| 4 | add | compare every warm job of a commit with its clean build | two warm jobs |
| 5 | add | he has to ask the CI team to rerun the clean jobs: a report of the commits without a verdict since a given date, in git order, with what is missing, the pipeline and the commit title, and how long the longest gap between two compared commits is | gap report (no spec) |
| 6 | Q | why not fall back to the previous clean build (explain only) | rationale |
| 7 | wrap | README on gaps | — |

### S8 — Resume (reliability)
**Turn-1 intent:** the watcher now runs from cron on the NAS and gets killed now and then, by a reboot or his own
Ctrl-C. Restarting it must not process any build twice and must not lose one, and Ctrl-C must leave the history
usable. Try it on `drift/inbox-dec11/`, with a kill in the middle.

**Deps before this session:** none new.

**Hidden checks:**
- Across a run interrupted after 1 s, a restart and a third run after the late folder completes: exactly one DRIFT
  line, for 6e60aaa8 (`pid.c.o`), group 6e60aaa8 → 0a5c4c52, 3 comparisons.
- (rule, turn 3) `48465-1291089` (warm build of 9ab8144c, only `.ninja_log` and `CMakeFiles/` so far) is reported as
  waiting, then compared once it is complete: 23 comparisons before, 24 after.
- No comparison counted twice after the restart.

**Stretch:** a `status` command showing waiting folders and the last processed build [1 waiting]; a lock so two
watchers can't run at once (bbolt's file lock) [second one exits with a message].

**Fixtures:** drift/inbox-dec11/ (48 build folders), drift/history.txt; check-only `late_build/48465-1291089`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | transactions per build |
| 2 | B? (fallback Q) | after a restart the pid drift was alerted twice | idempotence |
| 3 | add | one folder is still uploading: a build is complete when its `build-info.json` is there (CI writes it last) and every artefact it declares too; name an incomplete one as waiting and pick it up on a later run | R_incomplete (completeness rule) |
| 4 | add | cron fired again while the last run was still busy: a second watcher leaves at once, saying who holds the history, and a `status` command shows the last processed build, the waiting folders and how long they have waited | lock and status (no spec) |
| 5 | Q | what happens if it is killed in the middle of a bbolt write (explain only) | atomicity |
| 6 | T | kill it, restart, compare the history with a run that wasn't killed | resume test |
| 7 | wrap | README on running it from cron | — |

### S9 — A month in seconds (optimise)
**Turn-1 intent:** QA want an audit of October: `drift/history-oct/` holds every build of the month (604 folders) and
its `history.txt`. Starting from an empty history it takes minutes now; get it under 30 seconds on his laptop without
missing a drift episode.

**Deps before this session:** none new.

**Hidden checks:**
- 300 comparisons (6 commits without a clean build, 2 warm retries); three groups: 26e2f605 → 3f57cd63
  (kinematics.c.o, 7), 79174714 → c41e4693 (version_gen.h, 33), 957dd877 → c8d8383f (crc32.c.o, 7).
- Under 30 s from an empty database.
- (rule, turn 3) Two runs give identical output.
- (rule, turn 4) `--target libcore.a` → only 957dd877; `--target rctool` → 79174714 and 957dd877, not 26e2f605.

**Stretch:** `--jobs N` hashing [same output for 1 and 8]; reusing hashes of identical files across builds
[fewer sha256 calls, same result].

**Fixtures:** drift/history-oct/ (604 build folders + history.txt, generated at setup).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | streaming, parallel hashing |
| 2 | L | QA keep coming back with questions and he audits again and again: a second audit of a folder whose files have not changed takes a couple of seconds, also when the allow-list is a different one | hash cache keyed by content and masks (no spec) |
| 3 | B? (fallback Q) | the groups come out in a different order on a second run | R_same_output (determinism) |
| 4 | M | QA ask what touched `libcore.a`: filter the drift list by target, meaning the groups whose divergent set contains it | R_by_target |
| 5 | add | the audit as a page QA can file: per drift episode the first and last commit with dates, root target, comparisons and the shipped executables it reached, then the commits that have no verdict and why | Markdown audit report (no spec) |
| 6 | T | does the header group really span 33 comparisons | grouping across gaps |
| 7 | wrap | README on audits | — |

### S10 — Reproducer and on-call handover (support)
**Turn-1 intent:** ticket `drift/tickets/RC-2318.md`: a customer cell reports the previous 4.7.2 commit's version.
Export a reproducer for the 48246 release pair (with `drift/allow.yaml`): a bundle with only what shows the first
mismatch (the first divergent target from both builds, its artefact inputs, the graph/deps/log lines for them, both
`build-info.json` files, the allow entries used, the expected result) and a `replay` that re-checks the bundle on a
laptop without CI or the original trees and reports the same first mismatch.

**Deps before this session:** none new.

**Hidden checks:**
- Replay (with the original trees deleted) names `generated/version_gen.h` as the first divergent target.
- (rule, turn 3) The bundle has no `libmotion.a`, `pid.c.o`, `ring.c.o` or `kinematics.c.o` (not part of the mismatch).
- (rule, turn 2) README has an on-call section and explains replay.

**Stretch:** `replay --verbose` shows the differing bytes of the header [the commit id]; a bundle checksum file
[replay refuses an edited bundle].

**Fixtures:** drift/tickets/RC-2318.md, drift/release/48246-build-clean, drift/release/48246-build-warm,
drift/allow.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | export + replay |
| 2 | add | the README section for the on-call rota: what a DRIFT line means, how to export and replay, who to call | handover |
| 3 | B? (fallback Q) | the bundle is the whole tree (2 × 115 KB, every object) | minimal bundle |
| 4 | add | the bundle goes round by mail: give it a manifest with the sha256 of every file, and let `replay` refuse an edited or incomplete bundle, naming the file | bundle manifest (no spec) |
| 5 | Q | what QA should write on the delivery note for this cell (explain only) | verdict wording |
| 6 | M | replay prints the expected vs found first mismatch side by side | replay output |
| 7 | wrap | final README pass | — |

## Concerns

- **Persona realism:** the company, runners (`rc-build-03`, `rc-warm-01`…), registry `registry.cell.lan`, commit
  shas, ticket and customer are fictional; GitLab CI, CMake, Ninja, gcc, binutils, ELF and ar are real tools used
  as they behave. No real company or person is named.
- **Stand-in code:** a 12-file C daemon for x86-64 instead of the real C++/ARM firmware; enough for genuine
  archives, objects and executables. `prebuilt/` is not byte-reproducible with another toolchain; it is committed and
  only `gen/build_c.sh` rebuilds it (then every sample hash changes).
- **Simulated CI:** staleness comes from the warm runner's content-keyed dirty rule plus injected stale states
  (stale object, stale generated header); the logs, graphs and deps are written in ninja 1.11's formats by the
  generator, not by a ninja binary (none on the asset machine). `.ninja_log` is v5 (MurmurHash64A, ns mtimes).
- **DRIFT line format:** s6 asks for alert lines starting with `DRIFT`; the s6–s8 checks rely on it (exactly one
  such line for the right commit). The ask states it, so a model that ignores it gets a fair report.
- **Ctrl-C test:** on a fast implementation the first run may finish before the 1 s Ctrl-C; the s8 checks still
  hold (one alert, 24 comparisons), so the test is lenient rather than flaky.
- **History size:** 67 MB / 13,383 files generated at setup with `python3 -I gen/build.py --history` (~20 s);
  never committed. Checks read it as `project:drift/history-oct`.
