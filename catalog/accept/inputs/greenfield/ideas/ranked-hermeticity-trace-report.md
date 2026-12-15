# leakcheck — undeclared build inputs from strace logs, per Ninja target (Go 1.27, stdlib; errgroup s9; offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of `ranked-hermeticity-trace-report`;
the file id is kept, the product is `leakcheck`) · **Domain:** build reproducibility / release engineering ·
**Depth:** 3/5 · **Platform:** CLI (text and JSON outputs)

**Persona:** Aditi Rao, 36, release engineer for the C firmware SDK of an industrial-sensor maker (invented), built
with CMake 3.30 + Ninja on GitLab CI runners. Two "identical" CI builds produced different `sensord` binaries; the
diffoscope output pointed at a compile flag nobody had set, and it turned out the vendor's `vcc` compiler wrapper
quietly reads `~/.config/vendor-cc/defaults.ini` on the runner. Bazel-style sandboxing is not an option for this
codebase, so she wants proof of which target reads what. She writes Go for the team's CI helpers. Tools: strace,
Ninja (`ninja -t commands`, `.ninja_log`), CMake, ccache, GitLab CI, diffoscope.

**Why not an existing tool:** `ninja -t deps` only shows what the depfiles declared, never what was really read.
Bazel/BuildXL sandboxes need a different build system. `strace` shows every open but not which Ninja edge it belongs
to, and not whether it was declared. Tup-style tracking needs a FUSE layer the runners do not have.

## Stack

**Language / toolchain:** Go 1.27 (`GOTOOLCHAIN=local`), modules vendored (`go mod vendor`), `CGO_ENABLED=0`,
`go test ./...`. One static binary for the runners.

**Kept hand-written (the measurable core):** the strace line parser (pid/time prefix, unfinished/resumed joining,
quoted strings with escapes), the process tree (clone3/vfork/execve, inherited cwd), target attribution, path
normalisation and symlink resolution from the runner's list, read classification, coverage of cut traces, the index.

**System libraries:** none.

**Vendoring:** the tester runs `go mod vendor` before s9 (errgroup); nothing before.

**Growth set:** s1–s8 standard library only; s9 `golang.org/x/sync v0.10.0` (errgroup).

**Size:** vendor < 1 MB; Go build cache ≈ 200 MB. Aditi's `traces/` folder: 0.5 MB s1–s8, 138 MB from s9 (big trace
generated at staging).

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | stdlib through s8; one vendored module at s9 |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | `gen/tracegen.py` (stdlib, seed 3091) simulates the builds and renders strace 6.x text; strace itself is not on the asset machine (proposal said "captured"; see Concerns) |
| Testable objectively | PASS | every read's target, path as written, cwd and real path are known from the simulation |
| Size | PASS | 0.52 MB committed; the 138 MB s9 set is gitignored with a make command |
| Growth | PASS | X1 (a path is its spelling), X2 (everything a target reads is an input), X3 (a trace is complete) land on real asks |

## Assets

**Where the persona keeps it:** `traces/` next to the project (gitignored): one `.strace` per captured build and a
`<name>_build/` folder beside it (`build.ninja` excerpt, `ninja -t commands` output, `.ninja_log`, depfiles);
`runner_symlinks.txt` (find output from runner gl-sdk-03); `README_leakcheck.txt` with how she captured them and her
rules for what counts. From s9, `traces/big/` holds the full SDK trace (133 MB, 1.09 M lines) and its command list.

**Local set:** `assets/ranked-hermeticity-trace-report/` (this repo): 95 committed files, 0.52 MB; 2 uncommitted
(s9 big set, `committed: false`, made by `gen/tracegen.py --big`).

**Truth:** opens of the s1 trace; reads per target; undeclared reads per trace; cache reads per target; runner diff;
partial/complete targets of the cut trace; the s10 chain (pids, images, command); reads of three queried targets in
the big trace (computed without generating it).

**Gaps:** simulated traces (no real strace run); no `chdir` in children; no O_RDWR reads.

## Product thinking

**Vision.** Aditi points `leakcheck` at a trace and the build folder and gets, per Ninja target, every file it read
that the build graph does not know about, as real paths, with the process chain that read it — and a diff between two
runners that shows only real differences. The evidence goes straight into the ticket for the vendor.

**Who uses it and why.**
- Aditi, after any build whose output differs between runners.
- Other SDK developers checking that a new target declares its inputs.
- The vendor's support desk, who receive the evidence (command, path, parent chain).

**Core domain model.**
- `Event` (pid, time, syscall, args, result; joined from unfinished/resumed).
- `Process` (pid, parent, images execed, cwd, exited?).
- `Target` (ninja output, its root process, declared inputs from build.ninja + depfile).
- `Read` (target, pid, path as written, real path, class: source/system/toolchain/cache/temp).
- `Coverage` (complete / partial / not started per target), `Index` (byte offsets per target).

**Hard technical cores.**
- strace text: interleaved `<unfinished ...>` / `<... X resumed>` lines; quoted strings; a cut last line.
- Attributing processes: clone3 with CLONE_VFORK from ninja, vfork in gcc, execve replacing images under one pid.
- Path identity: relative to cwd, `..` and `./`, depfile spellings, symlinked toolchain and config dirs.
- Classification: ccache's own reads of the source are inputs, its cache files are not; temp files the target wrote.
- Scale: 133 MB in seconds; index results identical to a scan.

**Done at month 10.** `leakcheck` reads strace logs, rebuilds the tree, attributes reads to Ninja targets, compares
with build.ninja and depfiles, resolves aliases and symlinks, classifies cache traffic, diffs two runners, reports
partial coverage of cut traces, indexes multi-GB traces, and exports the evidence chain; README on capturing traces.

**Prompt guards.**
- Turn 1 says the traces are in `traces/` next to the project; how they were captured and the counting rules are in
  `traces/README_leakcheck.txt`; prompts point there.
- No internet: stdlib only until s9; the errgroup module is vendored by the tester.
- Q turns ask for an explanation only, no changes.
- Outputs are text and JSON on stdout or in files; no viewer, no web.

**Product over months:** parse → process tree → declared inputs → aliases (clash) → symlinks → cache vs input (clash)
→ two runners → cut traces (clash) → big traces → evidence.

**Planted clashes (X):**
- **X1 (s2 → s4/s5): a path is its spelling.** s1–s3 compare paths as written (joined with cwd). In s4 the same
  header is `../include/sdk/hal.h`, `/work/sdk/include/sdk/hal.h`, `./../include/...` and `include/sdk/../sdk/...`,
  and depfiles mix forms; in s5 the compiler runs from `/work/sdk/toolchain` (a link to `/opt/...`) and the config dir
  is a link to `/srv/runner-config`. Identity becomes the normalised, resolved real path, while the evidence keeps
  the spelling.
- **X2 (s3 → s6): everything a target's processes read is an input.** With ccache in front, ccache reads its config
  and manifest/result files (cache, not inputs) but also hashes the source and every header itself (inputs). On a hit
  the wrapper never runs, so the config read disappears from those targets: reads gain a class.
- **X3 (s2 → s8): a trace is complete.** The process tree assumes every process exits. CI killed strace mid-build: two
  compiles have no `+++ exited`, the link never started, and the last line is cut mid-string. Targets gain a coverage
  state and undeclared reads for partial targets are marked as a lower bound.

**Fixtures:** `gen/tracegen.py` (seed 3091) writes the folder and the truth.

**Test surface:**
- `leakcheck opens TRACE [--json]`.
- `leakcheck reads|undeclared|coverage TRACE --ninja F --commands F --depfiles DIR [--symlinks F] [--classify] [--json]`.
- `leakcheck diff TRACE_A TRACE_B --a-build DIR --b-build DIR [--json]`.
- `leakcheck index TRACE --commands F -o IDX`; `leakcheck reads --target T (--index IDX | TRACE --commands F)`.
- `leakcheck chain TRACE --path P --target T [--json]`.
- `go test ./...` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Parse strace** (support) | a CLI that shows from strace logs what the build reads behind Ninja's back; first list every open in the one-object trace with pid, syscall, flags, result | 48 opens exact incl. 3 split lines; ENOENT kept | traces/adc_o.strace, traces/README_leakcheck.txt | start, Q, B?, add, add, T, wrap | Go stdlib |
| 2 | **Process tree** (add) | several jobs at once: list the files each ninja target read, as full paths | 129 (target, path) reads exact; s1 unchanged | traces/build_small.strace, traces/build_small_build/ | start, B?, Q, add, add, T, wrap | none new |
| 3 | **Declared inputs** (add) | compare with build.ninja and the depfiles; only undeclared reads | defaults.ini ×5 + memory_override.ld only; hidden -j4 trace | (build_small) | start, B?, Q, M, add, add, T, wrap | none new |
| 4 | **Path aliases** (add, **X1**) | relative, absolute, `./` and `..` spellings of one file collapse | relpaths: only defaults.ini ×6 + ld script | traces/build_relpaths.strace, traces/build_relpaths_build/ | start, X, B?, Q, add, add, wrap | none new |
| 5 | **Symlinks** (add, X1) | show the resolved real path read; toolchain via a link is still the toolchain | config at /srv/runner-config/...; nothing from /work/sdk/toolchain | traces/build_symlinked.strace, traces/runner_symlinks.txt | start, B?, Q, add, add, T, wrap | none new |
| 6 | **Cache vs input** (add, **X2**) | ccache: cache traffic separate from real source reads | undeclared only on the 2 misses + link; cache reads 3/1/3/3/1 | traces/build_ccache.strace, traces/build_ccache_build/ | start, X, B?, Q, add, add, wrap | none new |
| 7 | **Two environments** (add) | same build on two runners; diff without false positives from roots/TMPDIR | 6 rows, all defaults.ini, only on B | traces/runnerA_build.strace, traces/runnerB_build.strace | start, B?, Q, M, add, T, wrap | none new |
| 8 | **Truncated traces** (support, **X3**) | CI killed strace; report partial coverage instead of guessing | log.c.o + main.c.o partial; 6 complete; cut line no crash | traces/build_truncated.strace, traces/build_truncated_build/ | start, X, B?, add, support, Q, wrap | none new |
| 9 | **Big traces** (optimise) | index the full SDK trace so per-target queries are quick and match a scan | 3 targets' reads exact; index = scan; index ≤ 30 s | traces/big/ | start, B?, Q, add, optimise, M, T, wrap | golang.org/x/sync |
| 10 | **Evidence for the ticket** (support) | proof for the vendor ticket: for one read, the file, the target and the process chain from ninja down, as text | chain has ninja pid, wrapper pid, vcc image, path; (rule, turn 4) JSON has command | (build_small, big) | start, B?, Q, add, add, support, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Parse strace (support)
**Turn-1 intent:** two "identical" CI builds gave different `sensord` binaries because the vendor's compiler wrapper
quietly read a config file on one runner. She wants `leakcheck`, a Go CLI that shows from strace logs what the SDK
build reads behind Ninja's back. Start with `traces/adc_o.strace` (strace of building one object): list every path
opened, with pid, syscall, flags and result. How she captured it is at the top of `traces/README_leakcheck.txt`; the
counting rules there are for later. No internet; standard library only.

**Deps before this session:** Go 1.27 stdlib.

**Hidden checks:**
- The 48 openat calls exact (pid, path, flags, result), including the 3 split across `<unfinished ...>` /
  `<... openat resumed>` lines (unmissable).
- ENOENT probes kept with their errno.
- `go test` passes.

**Stretch:** `--json`; quoted paths with `\"` escapes; execve shown as a read of the binary.

**Fixtures:** traces/adc_o.strace, traces/README_leakcheck.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | line parser |
| 2 | Q | what `<unfinished ...>` means and why strace splits lines (explain only) | strace -f |
| 3 | B? (fallback M) | the resumed openat lines are missing from the list | joining |
| 4 | add | what the compiler searched for: group the failed opens by the file that was wanted, with the directories tried in order and where it was found in the end | (no spec) |
| 5 | add | the programs the trace started: pid, program, full arguments and exit status, one line each | (no spec) |
| 6 | T | a table test with a quoted path holding a comma and an escaped quote | parser |
| 7 | wrap | README | — |

### S2 — Process tree (add)
**Turn-1 intent:** one object was the easy case: in `traces/build_small.strace` ninja runs several jobs at once, and
the compiler driver forks cc1 and as. For every ninja target, list the files it read, as full paths; which reads
count and whose they are is in the README, and `traces/build_small_build/` has the `ninja -t commands` output and
the build.ninja excerpt.

**Deps before this session:** none new.

**Hidden checks:**
- The 129 unique (target, path) reads exact (unmissable); ninja's own reads not attributed.
- s1 opens unchanged.

**Stretch:** a tree view per target; time spent per target from the trace.

**Fixtures:** traces/build_small.strace, traces/build_small_build/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tree + attribution |
| 2 | B? (fallback Q) | reads of crc.c.o show up under board.c.o (jobs interleave) | pid tracking |
| 3 | Q | how clone3 with CLONE_VFORK differs from vfork here (explain only) | domain |
| 4 | add | show one target as a tree: each process with the programs it turned into, its working directory, how long it ran and how many files it read | (no spec) |
| 5 | add | ask the other way round: for a path, every target and process that read it, and the files that all targets read | (no spec) |
| 6 | T | a test for a pid whose image changes three times (sh → vcc → gcc) | execve |
| 7 | wrap | README | — |

### S3 — Declared inputs (add)
**Turn-1 intent:** compare each target's reads with what it declared: its inputs in build.ninja plus its depfile.
Report only the undeclared ones; system and pinned toolchain paths and temp files the target wrote itself do not
count (rules in the README).

**Deps before this session:** none new.

**Hidden checks:**
- build_small: exactly `defaults.ini` for the 5 objects and `ld/memory_override.ld` for the link (unmissable).
- A hidden -j4 trace of other sources gives the right rows per target.

**Stretch:** count of declared-but-unread inputs; `--json` with the class of each skipped read.

**Fixtures:** (build_small).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | comparison |
| 2 | B? (fallback M) | the `/tmp/cc*.s` files show as undeclared | write-then-read |
| 3 | Q | why the linker script INCLUDE is a real leak (explain only) | domain |
| 4 | M | grouped by path with the targets listed | output |
| 5 | add | a file of known leaks, each with a reason, so a CI job fails only when a new one appears and says which known ones are gone | (no spec) |
| 6 | add | the other direction: what a target declares but never reads, so stale dependencies can be cleaned up | (no spec) |
| 7 | T | tests from a hand-written three-line trace | fixtures |
| 8 | wrap | README | — |

### S4 — Path aliases (add, X1)
**Turn-1 intent:** another configuration (`traces/build_relpaths.strace`) runs commands with relative paths and its
depfiles are half relative: `../include/x.h`, `/work/sdk/include/x.h`, `./../include/x.h` are one file. Collapse them
so only real leaks remain.

**Deps before this session:** none new.

**Hidden checks:**
- build_relpaths: only `defaults.ini` for the 6 objects and the ld script (unmissable).
- build_small unchanged.

**Stretch:** the spellings seen per file listed in `--json`.

**Fixtures:** traces/build_relpaths.strace, traces/build_relpaths_build/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | normalisation |
| 2 | X | the s3 comparison used strings; identity must be normalised everywhere | clash |
| 3 | B? (fallback Q) | depfile paths relative to the build dir not resolved | depfile cwd |
| 4 | Q | why not call os.Stat on the paths (explain only) | trace vs live fs |
| 5 | add | for one file, every spelling it goes by and where each comes from (which process, which depfile, build.ninja); the report itself keeps the spelling seen first | evidence (no spec) |
| 6 | add | explain a single read: for a target and a path, say why it is reported or not (which declared entry it matched, or which rule leaves it out) | (no spec) |
| 7 | wrap | README | — |

### S5 — Symlinks (add, X1)
**Turn-1 intent:** on runner gl-sdk-03 the toolchain dir in the workspace is a link to `/opt/...` and the vendor-cc
config dir is a link too (`traces/runner_symlinks.txt`). Show the real path that was read, and treat the toolchain
reached through the link as the toolchain.

**Deps before this session:** none new.

**Hidden checks:**
- build_symlinked: `/srv/runner-config/vendor-cc/defaults.ini` for the 5 objects + the ld script; nothing under
  `/work/sdk/toolchain` (unmissable).

**Stretch:** both the link path and the real path in the evidence; a chain of two links.

**Fixtures:** traces/build_symlinked.strace, traces/build_symlinked_build/, traces/runner_symlinks.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | resolution |
| 2 | B? (fallback M) | a relative link target (`x86_64-sensor-linux-cc`) resolved against the wrong dir | link semantics |
| 3 | Q | why the trace alone cannot show links (explain only) | domain |
| 4 | add | for each leak show the path as the compiler opened it, every link on the way and the real file at the end, so the runner's admin sees which link to look at | (no spec) |
| 5 | add | make the link list itself: a command that walks given directories on a runner and writes it in the format of `runner_symlinks.txt`, to run in the CI job next to strace | (no spec) |
| 6 | T | test for a link to a link | resolution |
| 7 | wrap | README | — |

### S6 — Cache vs input (add, X2)
**Turn-1 intent:** the team put ccache in front (`traces/build_ccache.strace`). ccache reads its own dir constantly;
classify cache traffic separately from real source reads, and keep showing the real leaks.

**Deps before this session:** none new.

**Hidden checks:**
- Undeclared: `defaults.ini` only for the 2 misses (board, log) + the ld script (unmissable).
- Cache reads per target: adc 3, board 1, crc 3, i2c 3, log 1.

**Stretch:** hit/miss per target from the trace; ccache's own hashing reads listed as inputs, not cache.

**Fixtures:** traces/build_ccache.strace, traces/build_ccache_build/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | classes |
| 2 | X | "every read is an input" no longer holds; reads gain a class | clash |
| 3 | B? (fallback Q) | the three hit targets lose their source reads (ccache read them itself) | attribution |
| 4 | Q | why a hit hides the defaults.ini leak (explain only) | domain |
| 5 | add | say per target whether ccache hit or missed, from the trace alone, and how many source, cache and toolchain files were read | (no spec) |
| 6 | add | a hit hides a leak: take an earlier trace without ccache (`build_small`) and warn for each hit target that leaked there | (no spec) |
| 7 | wrap | README | — |

### S7 — Two environments (add)
**Turn-1 intent:** the same build ran on two runners (`traces/runnerA_build.strace`, `traces/runnerB_build.strace`)
with different workspace roots and TMPDIR. Diff their undeclared reads without false positives from the renamed roots.

**Deps before this session:** none new.

**Hidden checks:**
- 6 rows, all `defaults.ini`, all only on B (A's open is ENOENT) (unmissable).

**Stretch:** root detection from build.ninja instead of a flag; diff of declared inputs too.

**Fixtures:** traces/runnerA_build.strace, traces/runnerB_build.strace, traces/runnerA_build_build/,
traces/runnerB_build_build/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | diff |
| 2 | B? (fallback M) | every header shows as different (roots not mapped) | normalisation |
| 3 | Q | why A's ENOENT on defaults.ini matters for the incident (explain only) | domain |
| 4 | M | probes that differ listed separately | evidence |
| 5 | add | compare what ninja was told as well: for each target the command and the declared inputs on A and B, with the roots mapped, so a different flag is ruled out or found | (no spec) |
| 6 | T | test with swapped A/B | symmetry |
| 7 | wrap | README | — |

### S8 — Truncated traces (support, X3)
**Turn-1 intent:** CI killed strace mid-build (`traces/build_truncated.strace`). Report which targets have partial
coverage instead of guessing; a cut last line must not crash.

**Deps before this session:** none new.

**Hidden checks:**
- Partial: log.c.o, main.c.o (unmissable); complete: the other 6 objects; the link not started.
- No crash on the cut line.

**Stretch:** undeclared reads of partial targets marked as a lower bound; exit code 3 on partial coverage.

**Fixtures:** traces/build_truncated.strace, traces/build_truncated_build/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | coverage |
| 2 | X | the tree assumed every process exits; targets gain a state | clash |
| 3 | B? (fallback Q) | a target whose last process exited but whose parent sh did not is reported complete | tree |
| 4 | add | carry the state into the leak report: what a partial target leaked is marked as a lower bound, targets that never started are listed, and the exit code tells CI that the answer is incomplete | (no spec) |
| 5 | support | a trace whose first lines are missing too | robustness |
| 6 | Q | could ninja's .ninja_log tell what finished (explain only) | domain |
| 7 | wrap | README | — |

### S9 — Big traces (optimise)
**Turn-1 intent:** the full SDK trace is huge (`traces/big/sdk_full.strace`, 133 MB here; 3 GB on the release
branch). Index it once so per-target queries are quick, and the answers match a direct scan exactly.

**Deps before this session:** golang.org/x/sync v0.10.0 (errgroup), vendored.

**Hidden checks:**
- Reads of adc_00.c.o, watchdog_317.c.o and sensord_v639 exact (unmissable).
- Index and scan give the same rows; indexing ≤ 30 s.
- build_small unchanged.

**Stretch:** memory stays flat (streamed); parallel parsing by byte ranges with errgroup.

**Fixtures:** traces/big/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | index |
| 2 | B? (fallback M) | a split call whose resume lands in another chunk is lost | chunking |
| 3 | Q | why repeated pids across the 640 builds do or do not matter here (explain only) | domain |
| 4 | add | questions about the whole build from the index: which targets read a given path, and the paths read by the most targets | (no spec) |
| 5 | optimise | the trace grows or is replaced after indexing: notice it, and index only the new part when the old part is unchanged | (no spec) |
| 6 | M | progress on stderr | UX |
| 7 | T | test: index vs scan on the small traces | equality |
| 8 | wrap | README | — |

### S10 — Evidence for the ticket (support)
**Turn-1 intent:** she is opening the ticket with the vendor and needs proof they cannot argue with: for the
defaults.ini read in crc.c.o (`build_small`), show as text which file was read, for which target, and every process
from ninja down to the one that read it, each with pid and program.

**Deps before this session:** none new.

**Hidden checks:**
- Text shows ninja's pid 48214, the reading pid 48224 with image `.../bin/vcc`, and the path (unmissable).
- (rule, turn 4) JSON has the target's command.
- `go test` passes.

**Stretch:** evidence for every undeclared read in one file; the strace line numbers of each event.

**Fixtures:** (build_small, big).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | evidence |
| 2 | B? (fallback Q) | the chain shows gcc as the reader (last image, not the image at the read) | image timeline |
| 3 | Q | what the vendor can reproduce from this (explain only) | handover |
| 4 | add | the same evidence as JSON, for one read or for every leak of a build in one file, each with the target's ninja command and the lines of the trace it comes from | command in the JSON (R_evidence) |
| 5 | add | a CI mode: one line per leak for the job log, the evidence file written next to it, and a failing exit code when there is a leak | (no spec) |
| 6 | support | a guide for capturing a trace on a runner: the strace flags, which build files to keep with it, where to put them | docs |
| 7 | wrap | README | — |

## Concerns

- **Simulated traces:** the proposal planned traces captured with real strace; strace is not on the asset machine
  (no sudo), so the generator renders strace 6.x text from a model build. Quirks included: clone3/vfork, execve image
  changes, ENOENT probes, unfinished/resumed splits, a cut line.
- **Normalised results:** the adapter maps `--json` output to fixed CSVs (actions.yaml); target names are ninja
  outputs exactly as in build.ninja.
- **Big trace:** 133 MB at staging, not 3 GB; the per-session staging cap (300 MB) rules out more.
- **Go version:** 1.27 instead of the proposal's 1.22, to match the other Go cards on jade; nothing depends on it.
- **Real tool names** (strace, Ninja, CMake, ccache, GitLab CI, diffoscope) are background only; the SDK, toolchain,
  vendor and company are invented.
- **Persona** is technical (release engineer writing Go).
