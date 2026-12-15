# warmcold assets — Marek's `drift/` folder (ranked-incremental-build-drift-watcher)

Everything is own work (CC0). The binary artefacts are **genuine** gcc/ar/ld output of a small C project written for
this card (`gen/c_project.py`: the "rcd" robot-cell daemon, 12 C files in three static libraries and two
executables, plus a generated version header), compiled on the asset machine with gcc 15.2.0 (Ubuntu
15.2.0-16ubuntu1) and GNU Binutils 2.46 for x86-64 into `prebuilt/` (25 code states + 2 legacy objects). The CI
build trees are then assembled from `prebuilt/` by a pure-Python, seeded generator that simulates the two CI jobs:
a fresh clean build per commit and a persistent warm build dir (ninja's dirty rule on content keys, `-jN`
scheduling, `.ninja_log` v5 with ninja's MurmurHash64A command hashes and log recompaction, `ninja -t graph` DOT in
ninja's own graphviz layout, `ninja -t deps` from the real gcc `-MD` depfiles). Per build it patches in the version
string (`4.8.0+g<sha10>`), the `__DATE__ " " __TIME__` stamp and a uuid-style ELF build-id; `gen/build_c.py`'s
self-test compiles one state with real values and proves the patched bytes are identical (0 mismatches). Warm
runner archives get GNU ar U-mode member headers (real dates, uid/gid 0, mode 100644), as the old CI image's
non-deterministic binutils writes them. The company, runners, registry (`registry.cell.lan`), commits and tickets
are fictional.

Regenerate (from this folder):
```
python3 -I gen/build.py             # samples/ (committed part), check_inputs/, truth/truth.json      ~3 s
python3 -I gen/build.py --history   # + samples/drift/history-oct/ (604 trees, 67 MB, gitignored) + truth/history_oct.json   ~20 s
sh gen/build_c.sh                   # ONLY to rebuild prebuilt/ with the host gcc/ar (changes every hash below)   ~40 s
```
`prebuilt/` is a committed artefact, rebuilt by `gen/build_c.sh` (non-reproducible across toolchains: another
gcc/binutils/glibc gives other bytes). It is byte-reproducible on the same toolchain (checked twice).
`prebuilt/TOOLCHAIN.txt` records the toolchain, the self-test result and the sha256 of every prebuilt file.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/drift/NOTES.md` | Marek's notes on the two CI jobs, runners, images, `GIT_CLONE_PATH`, what an artefact contains | all | own text | CC0 | 2 KB | literal in `build.py` |
| `samples/drift/history.txt` | `git log --first-parent --format='%H %cI %s' main`, 20 Nov – 11 Dec 2026, newest first (Prague offsets) | s6–s8 | generated | CC0 | 5 KB | `main_history()` |
| `samples/drift/ci/48209-build-clean.tar.gz`, `48209-build-warm.tar.gz`, `48215-build-warm.tar.gz` | packed CI artefacts (`./` entries, GNU tar, gzip mtime 0): same-commit pair (warm has 2 leftover objects of deleted sources) + a warm build of the next commit | s1 | generated from prebuilt | CC0 | 70 KB | `make_tar` |
| `samples/drift/ci/48224-build-{clean,warm}/` | pair where the warm `pid.c.o` is stale (real) and the archives/rctool differ only by ar headers / build-id (noise) | s1 rule, s2 | generated | CC0 | 233 KB | `run_history` (warm state `m02_stalepid`) |
| `samples/drift/ci/48240-build-{clean,warm}/` | pair where the warm `generated/version_gen.h` was not regenerated (CMake refactor !2211); warm `.ninja_log` holds 7 runs (53 lines) | s3 | generated | CC0 | 234 KB | `run_history` (`hdr: stale`) |
| `samples/drift/ci/48245-build-clean/`, `48247-nightly-clean/` | day build `-j16` vs nightly `-j6` with `RC_TRACE=1` on trajectory.c: same 18 steps in a different log order, one command hash differs | s4 | generated | CC0 | 229 KB | `BuildDir` + `schedule` |
| `samples/drift/allow.yaml` | Marek's allow-list: `rc_build_stamp` in about.c.o and rcd, plus a stale rctool entry | s5, s10 | own text | CC0 | 1 KB | literal |
| `samples/drift/release/48237-build-{clean,warm}/` | release/4.7 pair, warm runner without SOURCE_DATE_EPOCH: only the stamp (and noise) differs | s5 | generated | CC0 | 231 KB | `release_history()` |
| `samples/drift/release/48246-build-{clean,warm}/` | release/4.7 pair: stamp + stale version header (real change under the approved field) | s5, s10 | generated | CC0 | 232 KB | `release_history()` |
| `samples/drift/inbox-dec07/` (6 build folders `<pipeline>-<job>/`) | 3 commits on 7 Dec; the warm kinematics.c.o goes stale at the 2nd commit and stays stale; the 2nd commit's clean job finishes last | s6 | generated | CC0 | 0.7 MB | `inbox()` |
| `samples/drift/inbox-dec09/` (14 folders) | 8 commits: 2 without clean build (auto-canceled), 1 without warm, 1 with two warm jobs; no drift | s7 | generated | CC0 | 1.6 MB | `inbox()` |
| `samples/drift/inbox-dec11/` (48 folders) | 24 commits, pid.c.o drift at commits 15–17, last warm folder half-uploaded (no build-info.json, only `.ninja_log` + `CMakeFiles/`) | s8 | generated | CC0 | 5.5 MB | `inbox(incomplete=…)` |
| `samples/drift/tickets/RC-2318.md` | field-service incident: cell 4 reports the previous 4.7.2 commit's version | s10 | own text | CC0 | 1 KB | template in `build.py` |
| `samples/drift/history-oct/` (604 folders + `history.txt`) | October 2026: 304 commits, 6 without clean build, 2 warm retries = 300 comparisons; 3 drift episodes (kinematics.c.o ×7, version header ×33, crc32.c.o ×7); two warm-dir wipes | s9 | generated, **gitignored** (`committed: false`) | CC0 | 67 MB, 13,383 files | `build.py --history` |
| `prebuilt/<state>/…` (25 states + `legacy/`) | genuine gcc -O2 objects (+ `.d` depfiles), ar archives, PIE executables with placeholder version/stamp/build-id | generator input | gcc 15.2 / binutils 2.46 build of own C code | CC0 | 2.6 MB | `gen/build_c.sh` |
| `check_inputs/late_build/48465-1291089/` | the complete version of the half-uploaded warm folder (never staged) | s8 check | generated | CC0 | 115 KB | `inbox()` |
| `check_inputs/truncated_warm/` | the 48224 warm tree with libmotion.a cut in half (interrupted upload; never staged) | s2 hunt | generated | CC0 | 115 KB | `build.py` |
| `truth/truth.json` | per-session answers from the reference rules (pairing, normalised status, roots and causes, aligned steps, allow masks, watch groups, missing pairs, resume counts, bundle exclusions) | checks s1–s8, s10 | generator | — | 8 KB | `compare`, `locate`, `watch` in `build.py` |
| `truth/history_oct.json` | October comparisons, groups (first/last commit, count, targets), per-target group lists | checks s9 | generator | — | 3 KB | `build.py --history` |

Notes:
- No file under `samples/` carries an answer: statuses, roots, groups and counts exist only in `truth/`. Commit
  titles are ordinary commit messages; the NOTES describe the CI setup, not any drift.
- `gen/c_project.py` holds the C sources (rendered per code state), the CMake-style compile/archive/link command
  lines used for `.ninja_log` hashes and the 25 code states; `gen/binfmt.py` the ELF64/ar parsing, patching and the
  reference normalisation; `gen/build.py` the CI simulation and truth.
- Rules the truth implements (Marek states each in a session ask): artefact = any file except `build-info.json`,
  `.ninja_log`, `ninja-graph.dot`, `ninja-deps.txt`; `.a` normalisation blanks every member header's date, uid, gid
  and mode; executables blank the `NT_GNU_BUILD_ID` descriptor; masks blank `st_size` bytes of the named symbol;
  target inputs = graph inputs that are not order-only and not phony + `ninja -t deps` entries with the build dir
  prefix removed; a step ran in a build if its last `.ninja_log` line's mtime is at or after `started_at`; drift
  groups = consecutive compared commits (history order, oldest first) with the same root set.
