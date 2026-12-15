# backportctl — rehearse a mailing-list patch series onto a vendor branch before touching it (Rust stable, clap + mailparse from s1, serde/serde_json from s2, similar from s3, ratatui + crossterm from s8, system git, offline, CLI + plain TUI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept as
`ranked-git-history-rehearsal`; the teammate's Python template became the approved Rust CLI) · **Domain:** embedded
Linux integration / version control · **Depth:** 4/5

**Persona:** Tamar Ben-David, 40, integration engineer at Carmelix Embedded (a fictional embedded Linux vendor in
Haifa) that ships a 5.15 board support package for its KG-300 and KG-310 industrial gateways, built on the (fictional)
Kestrel KS-U3 SoC. The USB device controller driver, `ksusb`, is out of tree: Kestrel maintains it upstream on its own
mailing list, and Carmelix carries it in a small repo with one branch per BSP (`bsp-5.15`, the older `bsp-5.10`) plus
their own fixes for the gateways' industrial hubs. Every month she backports a batch of upstream patches, usually a
series saved from the list archive. `git am -3` stops halfway, and she spends an afternoon working out which earlier
patch a hunk needed, which of her team's commits is in the way, and whether she can ship only the security fix that
product asked for. She knows git internals well (blobs, index lines, worktrees, `rerere`), writes C for the kernel and
Rust for the gateways' device daemons, and wants one tool that rehearses the whole thing in a throwaway worktree and
never moves the real branch until she says so. Her reviewer is Omer Haddad, who replays her rehearsal before the
backport is merged.

**Why not an existing tool:** `git am -3` stops at the first failure and says nothing about why; `git rerere` keys on
conflict text and silently reuses stale fixes; `git-deps` and `git range-diff` work on commits in a repo, not on an mbox
whose bases are missing; `b4` fetches and prepares series but does not rehearse them onto a diverged vendor branch or
compute a minimal subset. None of them gives her one report: status per patch, why it failed, what it needs, and a
package Omer can replay.

## Stack

**Language / toolchain:** Rust stable (edition 2021, MSRV 1.80), `cargo build --offline`, `cargo test --offline`,
crates vendored with `cargo vendor` (`.cargo/config.toml` points `crates-io` at `vendor/`). The product shells out to
the system `git` (≥ 2.40) with `std::process::Command` for worktrees, `apply`, `am`, `blame`, `cat-file`, `bundle`:
no libgit2, so its behaviour is the git she runs by hand.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| clap 4.5.23 (derive) | `inspect`, `rehearse`, `deps`, `pick`, `resolve`, `status`, `resume`, `abort`, `package`, `replay` subcommands | `vendor/` | s1 |
| mailparse 0.15.0 | the list thread mbox: RFC 2047 encoded names, folded subjects, quoted-printable reply bodies | `vendor/` | s1 |
| serde 1.0.215 (derive) + serde_json 1.0.133 | the rehearsal state file (resume, two branches) and `--json` output | `vendor/` | s2 |
| similar 2.6.0 | re-diffing hunks and file sides when explaining dependencies and conflicts | `vendor/` | s3 |
| ratatui 0.29.0 + crossterm 0.28.1 | the summary screen (patch × branch); `--dump` renders it through ratatui's `TestBackend` to plain text | `vendor/` | s8 |

**Kept hand-written (the measurable core):** mbox splitting and patch-number ordering, index-line parsing and base
classification, the rehearsal loop (direct apply → 3-way fallback → fail, continue), hunk dependency computation by
line arithmetic across the series, closure and ordering for picks, conflict explanation with blame, the resolution
store and its staleness key, the state file and crash recovery, the replay package.

**Vendoring:** `cargo vendor` before the session for the crates of that session (the tester adds the s2, s3 and s8
crates to `Cargo.toml` and re-vendors; the session message says they are there). `vendor/` and `target/` gitignored;
`Cargo.toml`/`Cargo.lock` tracked.

**Size:** `vendor/` ≈ 25 MB by s8; `target/` ≈ 400 MB debug. Tamar's `backport/` folder is 76 KB (bundles, mbox, one
hand-fixed file), next to the project, gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | five vendored crates, all pure Rust; crossterm only links libc |
| Run offline | PASS | everything is local: two git bundles, an mbox, one file; no list archive, no remote is contacted |
| Assets obtainable | PASS | a synthetic C driver repo built with real git in `gen/build.py` (fixed names and dates → fixed object ids); the series is real `git format-patch --stdout` output turned into a public-inbox style thread mbox |
| Testable objectively | PASS | statuses, tree ids, dependency edges, upstream ranges, stale resolutions all come from Tamar's stated rules, computed in the generator with the same git; checks compare tree-id prefixes, commit ids, regexes on edges |
| Size | PASS | committed assets ≈ 140 KB; nothing generated at setup |
| Growth | PASS | three planted clashes (mbox-only view vs missing bases, failed = skipped vs saved resolutions, one rehearsal in memory vs concurrent and crash-safe state) land in s4, s7, s8–s9 |

## Assets

**Where the persona keeps it:** `backport/` next to the project (gitignored): `ksusb.bundle` (her team's repo:
`bsp-5.15`, `bsp-5.10`, tags `v2.1`–`v2.3`), `series/ksusb-ep0-gadget-fixes-v2.mbox` (the v2 thread saved from the
list archive), `upstream/ksusb-upstream-2026-11-30.bundle` (s4, upstream `main` as Kestrel published it),
`handfix/0005-gadget.c` (s7, her hand resolution of patch 5). She clones the bundle to work: `git clone
backport/ksusb.bundle`.
**Local set:** `assets/ranked-git-history-rehearsal/` — samples 76 KB in 4 files, 2 check-time files in
`check_inputs/` (never staged), truth 37 KB, the generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `ksusb.bundle` — `bsp-5.15` (forked at v2.3 + 5 Carmelix commits: KG-300 VBUS quirk, 200 ms stop timeout, rate-limited ep0 message, DEVTEN mask on disconnect, Kconfig default) and `bsp-5.10` (forked at v2.2 + 2 commits) | generated with git, own code (GPL-2.0-only headers, as a kernel module would carry) | 16 KB | s1–s10 |
| `series/ksusb-ep0-gadget-fixes-v2.mbox` — cover letter, 12 patches, one quoted-printable review reply; 10/12 arrived before 9/12; folded subjects; maintainer's name RFC 2047-encoded; in-body `From:` for other authors; `base-commit:` in the cover | `git format-patch --stdout -v2 --cover-letter --base`, rewritten to mboxrd thread form | 31 KB | s1–s10 |
| `upstream/ksusb-upstream-2026-11-30.bundle` — upstream `main` incl. the debugfs/trace commits the series sits on | generated with git | 22 KB | s4, s5 |
| `handfix/0005-gadget.c` — her resolution: upstream's `readl_poll_timeout_atomic()` with Carmelix's 200 ms | generated | 6 KB | s7, s10 |

**Truth:** `truth/truth.json` (per-session answers from the reference rules, plus every commit id and subject).
**Check-only inputs:** `check_inputs/ksusb-bsp-1460.bundle` (the same repo one Carmelix commit later: Omer made the
stop timeout a module parameter, BSP-1460), `check_inputs/partial_0004_core_h.diff` (the core.h half of patch 4, staged
to simulate a crash in the middle of patch 4).
**Gaps / synthesised stand-ins:** no real kernel code (GPL text and size); the driver is own code in kernel style. The
companies, SoC, list and people are fictional; tool names (git, b4, public-inbox, xdot, ratatui) are real.

## Product thinking

**Vision.** One rehearsal that tells the truth about a series before it touches the branch: what applies, what needs
3-way, what fails and why, what depends on what, the smallest subset for a request, and a package anyone can replay to
the same tree.

**Who uses it and why.**
- Tamar runs it on every series before `git am` on a real branch, and for every cherry-pick request from product.
- Omer replays her package in a fresh clone to review the backport.
- The release manager reads the per-branch summary screen pasted into the ticket.

**Core domain model.**
- `Series` (messages → `Patch` by `[PATCH vN n/m]` number; cover letter and replies kept apart).
- `Patch` (number, subject, author from the in-body `From:` or the header, files) → `FileDiff` (path, base blob, post
  blob, hunks) → `Hunk` (pre/post line ranges, context, removed, added lines).
- `BaseState` per file diff: at the tip, in the branch history, produced by an earlier patch, missing.
- `Rehearsal` (repo, branch, worktree path, per-patch `Outcome`: clean / 3-way / failed (conflict | no base) /
  resolved / stopped; final tree id; state file).
- `Dependency` (patch, hunk, needs patch, kind line | context, lines in the needed patch's numbering).
- `Resolution` (patch, path, key = blob id of the file right before the patch, resolved content, approved tree id).
- `Package` (series bytes, plan, dependencies, resolutions, expected tree).

**What makes it grow over months.** Bigger series, missing upstream context, product's cherry-pick requests, recurring
conflicts with Carmelix's own fixes, two BSP branches, laptops that sleep mid-run, and a reviewer who must reproduce it.

**Hard technical cores.**
- A real mail thread: out-of-order arrival, folded and encoded headers, in-body authors, a reply that quotes the diff.
- Base blob classification from abbreviated index lines against branch history (not just the object database).
- The rehearsal loop with git's own semantics: a patch whose base blob was never written cannot 3-way at all.
- Hunk dependencies by line arithmetic through intermediate patches (patch 6 shifts patch 4's lines before patch 7).
- Minimal closure with context dependencies; refusing picks that need missing bases.
- Explaining conflicts with blame, including patches that cannot even try 3-way.
- Crash-safe state: resume from a worktree that has a half-applied patch staged; abort to a clean repo.

**Done at month 10.** `backportctl` lists a thread's patches with their bases, rehearses them onto any BSP branch in a
throwaway worktree (two at once), stops before patches with missing bases and names the upstream commits they need,
computes hunk dependencies and minimal picks, explains every failure with the commits on both sides, reuses approved
resolutions only while they still fit, survives a crash, shows a per-branch summary screen, and packages the rehearsal
for Omer to replay to the same tree. The quick `--no-worktree` mode from the second month is gone.

**Prompt guards.**
- Turn 1 says her files are in `backport/` next to the project and that she clones the bundle to work.
- s1 names the vendored crates (clap, mailparse; no internet); s2, s3 and s8 say which crates were added.
- No prompt asks to contact a list archive, a remote or the network; the upstream history arrives as a bundle in s4.
- Definitions (clean / 3-way / fail, line and context dependency, staleness) are stated as Tamar's own rules, never
  as "whatever git does".
- Her git identity is configured on her machine; the product must not hard-code one.

**Product over months:** read the thread → rehearse in a worktree (+ quick mode) → hunk dependencies → missing bases
(clash) → minimal pick → conflicts explained → saved resolutions (clash) → two branches + summary screen (clash) →
crash and resume → replay package, quick mode removed.

**Planted clashes (X):**
- **X1 (s1–s3 → s4): the mbox is the whole story.** Until s3 everything is computed from the mbox and her repo: patch
  3 even applies cleanly by offset on bsp-5.15 and the s2 rehearsal ends on tree `e1f2ccf`. In s4 she learns two
  bases (debugfs.c `ccd9c89` in patch 3, trace.h `6f6d2b0` in patch 8) exist nowhere in bsp-5.15: they come from
  upstream commits `627f59c` + `b77ce54` and `49872cf` that are not in the series. Patches with such bases must be
  stopped before applying (tree `0593a26`), and the upstream bundle must be read on its own: fetched into her repo, the
  extra blobs would let patches 11 and 12 "succeed" by 3-way on code they were never written for.
- **X2 (s2 → s7): a failed patch is simply skipped.** s2 continues past failures; patch 5 conflicts with Carmelix's
  200 ms stop timeout (`5db4544`). In s7 her hand resolution turns patch 5 into "resolved" (tree `f1a7f32`), so the
  rehearsal now depends on stored state. When Omer's BSP-1460 commit (`28f7f22`) changes gadget.c, reusing the
  whole-file resolution would reproduce exactly `f1a7f32` and silently drop the module parameter; the resolution is
  stale because the file it was made for is no longer byte-identical.
- **X3 (s2 → s8/s9): one rehearsal, state in memory.** s2 runs one rehearsal to the end. In s8 two run at once on one
  clone (`bsp-5.15` → `e1f2ccf`, `bsp-5.10` → `5131699`, six patches differ in status) and must not share a
  worktree, lock or state file; in s9 a run that dies after patch 3 with half of patch 4 staged must resume to
  `e1f2ccf` or abort to a clean repo. State moves from memory to a per-rehearsal file written after every patch.

**Test surface:**
- `backportctl inspect SERIES --repo R --onto BRANCH`, `rehearse SERIES --repo R --onto BRANCH [--upstream BUNDLE]
  [--stop-after N] [--store DIR]`, `deps SERIES [--dot FILE]`, `pick SERIES N`, `resolve record N PATH FILE`,
  `status --dump`, `resume`, `abort`, `package ... -o DIR`, `replay DIR --repo R` (names are guesses; the adapter
  maps them). Every check clones a bundle fresh and appends the repo's refs, worktrees and status.
- `cargo test --offline` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the series** (add) | list the thread's patches with subject, author, files and where each base blob is relative to bsp-5.15 | 12 patches in number order (10/12 arrived first), cover and reply not patches; folded subjects; (rule) encoded and in-body authors; bases: 1 tip, 3 history, 7 series, 2 missing (`ccd9c89`, `6f6d2b0`) | backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle | start, B?, Q, add, T, wrap | clap, mailparse in `vendor/` |
| 2 | **Dry run in a worktree** (add) | rehearse onto bsp-5.15 in a throwaway worktree: clean / 3-way / fail per patch, keep going, final tree; branch never moves | clean 1,3,4,6,7,9,10; 3-way 2; fail 5,8,11,12; tree `e1f2ccf`; bsp-5.15 still `b477ece`; no worktree or branch left; (rule) quick `--no-worktree` mode: 7 does not apply alone | same | start, B?, Q, add, T, wrap | tester adds serde, serde_json |
| 3 | **Hunk dependencies** (add) | which hunk of which patch needs which lines of an earlier patch | 7 needs lines 217–218 of patch 4 (in patch 4's numbering, not 214–215); (rule) dot graph: line edges 7→4, 9→7, 11→10, 12→3; no 6→4, no 10→5; (rule) context edges 4→2, 6→2, 7→2, 9→2 | same | start, B?, M, add, Q, C?, wrap | tester adds similar |
| 4 | **Missing bases** (support, **X1**) | stop before patches whose base is not in bsp-5.15 and name the upstream commits they need, from the upstream bundle | 3 and 8 stopped (tree `0593a26`); debugfs range `627f59c`, `b77ce54`; trace range `49872cf`; 2 still 3-way; (rule) upstream never fetched into her repo | + backport/upstream/ksusb-upstream-2026-11-30.bundle | start, X, B?, Q, M, wrap | none new |
| 5 | **Cherry-pick request** (add) | product wants only the security fix (patch 9): minimal set, valid order, rehearse just that | set {2,4,7,9} (line-only {4,7,9} fails), tree `adbbe7e`; patch 6 not dragged in; (rule) pick 12 blocked by 3's missing base, names `b77ce54` | same + upstream bundle | start, B?, Q, add, T, wrap | none new |
| 6 | **Conflicts explained** (add) | for each conflict, both sides with the commit that introduced every line | patch 5: ours `5db4544` (200 ms) + `64998e8` (v2.3 loop), theirs = readl_poll_timeout_atomic; (rule) patch 11 cannot 3-way: disconnect hunk vs `38c5b7c` (DEVTEN mask) | same | start, B?, Q, add, C?, wrap | none new |
| 7 | **Saved resolutions** (add, **X2**) | record her hand fix of patch 5 and use it in the next rehearsals | resolved rehearsal → `f1a7f32`; (rule) "matches approved"; (rule) on the BSP-1460 branch the resolution is stale, never `f1a7f32` | + backport/handfix/0005-gadget.c; check-only bundle | start, B?, Q, X, T, wrap | none new |
| 8 | **Two branches and a summary screen** (add, **X3**) | rehearse bsp-5.15 and bsp-5.10 at once without touching each other | trees `e1f2ccf` and `5131699`; both branch ids unchanged; one worktree after; (rule) ratatui summary screen + text dump: the dump has patch 2 as 3-way / failed on one row; same bytes twice | same | start, B?, Q, add, T, wrap | tester adds ratatui, crossterm |
| 9 | **Abort and resume** (reliability, **X3**) | stop after patch N with the state kept, resume to the same end as a straight run | stop after 6 → resume gives `e1f2ccf`; (rule) stop after 3 + half of patch 4 staged → resume same; (rule) abort → bsp-5.15 unchanged, one worktree, clean status, no rehearsal branch | same; check-only partial diff | start, B?, L?, Q, T, wrap | none new |
| 10 | **Replay package for review** (remove) | pack a rehearsal into one folder that Omer replays in a fresh clone to the approved tree | replay in a fresh clone → `f1a7f32`, branch untouched; (rule) replay on the BSP-1460 branch reports a mismatch; (rule) `--no-worktree` says it was removed; (rule) README explains replay | same + handfix; check-only bundle | start, remove, B?, Q, add, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Read the series (add)
**Turn-1 intent:** Tamar loses an afternoon every month to `git am -3` stopping halfway, and wants her own Rust
command-line tool, `backportctl`, to rehearse upstream patch series before they touch a BSP branch. First move: read
the v2 thread she saved (`backport/series/ksusb-ep0-gadget-fixes-v2.mbox`) and list its patches in number order with
subject, author and files, and where each file's base blob stands relative to `bsp-5.15` in her repo
(`backport/ksusb.bundle`).

**Deps before this session:** clap 4.5.23 (derive) and mailparse 0.15.0 in `vendor/`.

**Hidden checks:**
- 12 patches, listed 1–12 although 10/12 is before 9/12 in the file; the cover letter (00/12) and Wen-Hsuan's
  `Re: [PATCH v2 07/12]` review reply are not patches.
- Subjects unfolded and without the `[PATCH v2 nn/12]` prefix ("poll endpoint stop with readl_poll_timeout_atomic()").
- (rule, turn 4) Authors: Søren Kjærgaard decoded from `=?UTF-8?q?...?=`; patches 2/4/7/9 by Mirela Vasilescu, 5/8/10/11 by Daniel
  Okafor, 3/12 by Wen-Hsuan Lin, taken from the in-body `From:` line, not the sender.
- Bases: core.h `78ee478` (patch 4) at the tip; core.c, ep0.c, gadget.c of patches 1, 2, 5 in the history (the v2.3
  versions; Carmelix changed them since); seven produced by earlier patches (e.g. ep0.c `dfbf20d` by patch 2);
  debugfs.c `ccd9c89` (patch 3) and trace.h `6f6d2b0` (patch 8) nowhere.
- `cargo test --offline` passes.

**Stretch (driver pulls if the model finishes early):** `--json` output of the same listing [same 12 patches and
states]; reading a folder of `git format-patch` files (`0001-*.patch` …) as well as an mbox [same listing].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | mbox parsing, base classification |
| 2 | B? (fallback Q) | the list shows 13 patches, the last one with no files | reply / cover skipped |
| 3 | Q | why patch 4's ep0.c base is "from patch 2" and not missing (explain only) | series-produced bases |
| 4 | add | the author column says Søren for everything; use the real author (the in-body `From:` line), names decoded | in-body From |
| 5 | T | count the files with a base nowhere in the repo against `git cat-file -e` | missing bases |
| 6 | wrap | README on reading a series | — |

### S2 — Dry run in a worktree (add)
**Turn-1 intent:** rehearse the series onto `bsp-5.15` in a throwaway worktree, applying each patch in number order:
*clean* if it applies as it is (offsets fine, no fuzz), *3-way* if it only goes in with git's 3-way fallback,
otherwise *fail*, and the rehearsal goes on without it. One line per patch, then the final tree id. `bsp-5.15`, her
HEAD and her index must not move, and nothing the rehearsal creates outlives it.

**Deps before this session:** tester adds serde 1.0.215 (derive) and serde_json 1.0.133.

**Hidden checks:**
- Statuses: clean 1, 3, 4, 6, 7, 9, 10 (1 by offset: the KG-300 quirk added 16 lines above it; 3 by offset although
  its base is missing); 3-way 2 (Omer's rate-limited `dev_dbg` sits in its context); fail 5 (conflict with the 200 ms
  timeout), 8, 11, 12.
- Final tree `e1f2ccf1db…` (prefix checked).
- `bsp-5.15` still `b477ece107ef…`; `git status` clean in her checkout; one worktree; no new branch.
- (rule) Quick mode `--no-worktree`: each patch alone against the tip, nothing written; patches 1, 3, 10 apply, 7 does
  not (it rewrites lines patch 4 adds); still one worktree.

**Stretch:** `--keep` leaves the worktree for inspection and prints its path [one extra worktree, removed by
`rehearse --cleanup`]; `--json` statuses [same as text].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | worktree, apply/3-way/fail loop |
| 2 | B? (fallback Q) | after the dry run `git log bsp-5.15` shows commits she never made | branch untouched |
| 3 | Q | why patch 11 fails without even trying 3-way (explain only) | missing base blob of a series-produced base |
| 4 | add | a quick check without a worktree: each patch alone against the tip | R_quick_mode |
| 5 | T | compare the final tree with her own `git am -3` run, skipping what fails | tree id |
| 6 | wrap | README on rehearsals | — |

### S3 — Hunk dependencies (add)
**Turn-1 intent:** "Patch 7 fails unless patch 4 is in." Work out hunk-level dependencies across the series from the
patches themselves: hunk H of patch B *needs* an earlier patch A when H removes or changes a line that A added. Give,
per patch and hunk, the patches it needs and which of their lines, numbered as in the file right after that patch was
applied (patches in between shift lines).

**Deps before this session:** tester adds similar 2.6.0.

**Hidden checks:**
- Patch 7's only hunk needs lines 217 and 218 of ep0.c as patch 4 left them (patch 6 removed three lines above, so
  they are 214–215 in patch 7's own numbering).
- (rule, turn 4) Line edges 7→4, 9→7 (line 215), 11→10 (lines 66, 72, 125), 12→3 (lines 56–57) in the dot graph.
- (rule, turn 4) No edge 6→4 (patch 6 removes a debug line five lines above patch 4's change in the same function) and none 10→5
  (same file only).
- (rule, turn 3) Context dependencies: a line A added among H's context lines also counts, listed as "context": 4→2, 6→2,
  7→2, 9→2 (line 213, the `ksusb_ep0_stall_and_restart(ks);` call patch 2 adds).

**Stretch:** `deps --why 7 4` prints the hunk and the needed lines side by side [same lines]; dashed arrows for context
edges in the dot [still parsable].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | line arithmetic, dot |
| 2 | B? (fallback Q) | it says patch 7 needs lines 214–215 of patch 4; patch 4 has nothing there | numbering after patch 6 |
| 3 | M | patch 4 does not apply without patch 2 either: its context has the new call | R_context |
| 4 | add | she wants to look at it in xdot: a Graphviz dot file, nodes named by patch number, an arrow from a patch to each patch it needs | R_dot |
| 5 | Q | why 6 and 4 are independent though five lines apart (explain only) | definition |
| 6 | C? (fallback T) | it claims 10 needs 5 because both touch gadget.c | false edges |
| 7 | wrap | README on dependencies | — |

### S4 — Missing bases (support, X1)
**Turn-1 intent:** two patches reference blobs her repo does not have. With the upstream bundle Kestrel published
(`backport/upstream/ksusb-upstream-2026-11-30.bundle`), stop before applying any patch whose base for some file is
nowhere in `bsp-5.15` (even if it would apply by offset), and name the upstream commits it probably needs: in
upstream, the commits that changed that file after the last version `bsp-5.15` has, up to and including the commit
that produced the base. The rest of the rehearsal goes on as before.

**Deps before this session:** none new.

**Hidden checks:**
- Patches 3 and 8 are stopped, not applied; final tree `0593a26` (patch 3 no longer in).
- debugfs.c: `627f59c` "ksusb: debugfs: dump the endpoint command registers" and `b77ce54` "ksusb: debugfs: convert
  regdump to debugfs_regset32"; trace.h: `49872cf` "ksusb: trace: record length and actual in request events".
- Patch 2 still 3-way; `bsp-5.15` unchanged.
- (rule) The upstream bundle is read on its own (cloned or listed separately), never fetched into her repo: no
  `upstream/*` remote refs or new branches. (If it were fetched, patches 11 and 12 would 3-way onto code they were not
  written for.)

**Stretch:** use the cover letter's `base-commit:` to say how far behind upstream `bsp-5.15` is [names the commit];
`--upstream` accepting a directory clone as well as a bundle [same ranges].

**Fixtures:** backport/upstream/ksusb-upstream-2026-11-30.bundle, backport/series/ksusb-ep0-gadget-fixes-v2.mbox,
backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | base reachability, upstream ranges |
| 2 | X | patch 3 "applied clean" in s2 though its debugfs.c never existed here | X1: offset apply on a wrong base |
| 3 | B? (fallback Q) | the range for debugfs.c lists only one commit | range to the base-producing commit |
| 4 | M | do not fetch upstream into our repo; read the bundle on its own | R_upstream_separate |
| 5 | add | her manager asks how far behind they are: from the cover letter's `base-commit:`, list the upstream commits that `bsp-5.15` lacks, grouped by the files this series touches | backlog report (no spec) |
| 6 | Q | why patches 11 and 12 would suddenly 3-way with upstream objects around (explain only) | object database vs branch |
| 7 | wrap | README on missing bases | — |

### S5 — Cherry-pick request (add)
**Turn-1 intent:** product wants only the security fix, patch 9 ("bound the data stage by the ep0 buffer"), on
`bsp-5.15` this week. Give the minimal set of earlier patches it needs (everything it needs, transitively, by the s3
rules, context included) in a valid order, and rehearse just that set onto `bsp-5.15` with the same statuses and tree
report.

**Deps before this session:** none new.

**Hidden checks:**
- Set {2, 4, 7, 9} in that order; patch 6 not in it.
- Rehearsal of the set: 2 3-way, 4, 7, 9 clean; tree `adbbe7e`. With line dependencies only ({4, 7, 9}) nothing applies.
- Branch untouched, one worktree.
- (rule) A pick that needs a patch with a missing base says so and names the upstream commits: pick 12 needs 3, whose
  debugfs.c needs `627f59c` and `b77ce54`; no rehearsal pretends otherwise.

**Stretch:** `pick 9 11` for two targets [union {2,4,7,9,10,11}, 11 fails on the DEVTEN change]; `--format am` writes
the subset as an mbox `git am` accepts [same tree].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle,
backport/upstream/ksusb-upstream-2026-11-30.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | closure + subset rehearsal |
| 2 | B? (fallback Q) | the subset {4, 7, 9} fails on patch 4 | context deps in the closure |
| 3 | Q | why 6 is not needed though it sits between 4 and 7 (explain only) | minimality |
| 4 | add | product also asks about patch 12 | R_pick_blocked |
| 5 | T | apply the set by hand with `git am -3`: same tree? | tree id |
| 6 | wrap | README on picks | — |

### S6 — Conflicts explained (add)
**Turn-1 intent:** when a patch conflicts with Carmelix's own changes, show the conflicting block with both sides:
the lines `bsp-5.15` has, each with the commit (short id and subject) that introduced it, and the lines the patch
wants, with the patch number and subject. The rehearsal output points to it, or an `explain` view per patch.

**Deps before this session:** none new.

**Hidden checks:**
- Patch 5: ours = `timeout = jiffies + msecs_to_jiffies(200); /* KG-310 hubs, BSP-1442 */` from `5db4544` (Tamar's
  "raise endpoint stop timeout to 200 ms") and the rest of the stop loop from `64998e8` (upstream v2.3, "wait for the
  endpoint to stop before giving back"); theirs = the `readl_poll_timeout_atomic()` block.
- Patch 2 merged with 3-way and is not reported as a conflict.
- (rule) Patches git cannot even 3-way (base blob absent): show the hunk that does not match and what `bsp-5.15` has
  there; patch 11's disconnect hunk meets the two DEVTEN lines from `38c5b7c` ("mask device events on disconnect").

**Stretch:** `--diff3` showing the base side from the patch's base blob where it exists [v2.3 lines]; colour in a
terminal, plain when piped [same text].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | conflict regions + blame |
| 2 | B? (fallback Q) | every line of the block is blamed on her own commit | per-line origin |
| 3 | Q | why the conflict is only one line wide on our side but the whole loop is in the block (explain only) | merge regions |
| 4 | add | patch 11 only says "does not apply"; show where and who | R_no_base_explain |
| 5 | C? (fallback T) | it says patch 2 conflicted with Omer's change | 3-way success is not a conflict |
| 6 | wrap | README on explanations | — |

### S7 — Saved resolutions (add, X2)
**Turn-1 intent:** patch 5 will conflict with Carmelix's 200 ms every time this series is rehearsed, and she has
already fixed it by hand once (`backport/handfix/0005-gadget.c`: upstream's poll helper, our 200 ms). Record that file
as the resolution of patch 5 for `drivers/ksusb/gadget.c` in a store she keeps next to the series, and use it in the
next rehearsals: patch 5 then shows as resolved and the rest goes on from there.

**Deps before this session:** none new.

**Hidden checks:**
- Rehearsal with the resolution: 5 resolved, the rest as in s2; tree `f1a7f32`.
- (rule, turn 3) Once she has approved that tree, the next rehearsal says it matches the approved one.
- `bsp-5.15` unchanged.
- (rule, turn 4) On the branch after Omer's BSP-1460 commit (`28f7f22`, stop timeout as a module parameter) the resolution is
  reported stale and patch 5 fails again; the run never ends on `f1a7f32` (which is what pasting the old file would
  give, silently dropping the module parameter).

**Stretch:** `resolve list` / `resolve drop 5` [store shows one entry, then none]; storing the resolution as a diff
against the conflicted file instead of a whole file [same tree].

**Fixtures:** backport/handfix/0005-gadget.c, backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle;
check-only `ksusb-bsp-1460.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | resolution store |
| 2 | B? (fallback Q) | the second rehearsal stops at patch 5 again | reuse by key |
| 3 | add | she has read the result and wants to approve it: keep the approved tree id, and have every later rehearsal say whether it ends on the approved tree or, if not, which files differ | R_approved |
| 4 | M (X) | Omer moved bsp-5.15 and the old fix would wipe his module parameter: a saved fix counts only while the file it was made for is byte-identical; otherwise call it stale and stop on that patch | R_stale (X2) |
| 5 | Q | what exactly the key is and why not the conflict text (explain only) | staleness rule |
| 6 | add | she needs to see and clean the store: list every saved fix with patch, file and whether it still fits `bsp-5.15` and `bsp-5.10`, show one as a diff against the plain patch, drop one | store management (no spec) |
| 7 | T | compare the approved tree with a manual run using her file | tree id |
| 8 | wrap | README on resolutions | — |

### S8 — Two branches and a summary screen (add, X3)
**Turn-1 intent:** she rehearses the same series for `bsp-5.15` and `bsp-5.10` at once from one clone (two terminals);
they must not touch each other: separate worktrees, separate state, no shared lock that makes one fail, neither branch
moves. ratatui and crossterm are in `vendor/` now too.

**Deps before this session:** tester adds ratatui 0.29.0 and crossterm 0.28.1.

**Hidden checks:**
- Run together: `bsp-5.15` ends on `e1f2ccf` as alone; `bsp-5.10` on `5131699` (clean 1, 3; 3-way 4, 7, 9; fail 2, 5,
  6, 8, 10, 11, 12).
- Both branch ids unchanged (`b477ece`, `efcdc32`); one worktree left; clean status.
- (rule) Summary screen: rows = patches, columns = branches, cell = status; `status --dump` renders the same screen
  to plain text without a terminal (ratatui `TestBackend`), patch 2 shows 3-way and failed on one row; two dumps are
  byte-identical.

**Stretch:** arrow keys select a cell and show the reason underneath [the dump with `--select 5:bsp-5.15` shows the
conflict]; a column per stored resolution set [same layout].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | isolation, concurrency |
| 2 | B? (fallback Q) | the second run says "rehearsal already in progress" or uses the other's worktree | X3: per-rehearsal state |
| 3 | Q | why 4, 7 and 9 need 3-way on 5.10 but not on 5.15 (explain only) | older base |
| 4 | add | a screen with both branches, and a text dump for the ticket | R_screen |
| 5 | T | dump twice: identical? | determinism |
| 6 | wrap | README on the screen | — |

### S9 — Abort and resume (reliability, X3)
**Turn-1 intent:** rehearsals get long and her laptop goes to sleep or gets unplugged in the middle of them. First:
`--stop-after N` ends a rehearsal after patch N but keeps its worktree and its state on disk, and `resume` picks it up
from there in a new process and ends exactly where a straight run ends.

**Deps before this session:** none new.

**Hidden checks:**
- (rule, turn 3) Stop after 3, then half of patch 4 (its core.h part) staged in the rehearsal worktree, then `resume` → tree
  `e1f2ccf`; not core.h twice, not the half patch kept as patch 4.
- Stop after 6, `resume` → `e1f2ccf`, worktree gone afterwards.
- (rule, turn 2) `abort` after the crash: `bsp-5.15` still `b477ece`, one worktree, clean status, no rehearsal branch left.
- (rule, turn 2) `abort` after a clean stop does not crash and leaves nothing staged.

**Stretch:** `status` lists unfinished rehearsals with their last patch [one line per rehearsal]; `resume` refuses when
the branch moved since the start [clear message].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle; check-only
`partial_0004_core_h.diff`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | durable state, resume |
| 2 | add | sometimes she just wants it gone: `abort` removes a stopped rehearsal, its worktree, state and anything it created, and leaves her branch, HEAD and index alone | R_abort |
| 3 | reliability | last night the battery died in the middle of patch 4 and left it half-applied in the worktree's index: `resume` has to cope with that too | R_crash (half-applied index) |
| 4 | L? (fallback Q) | she kills it with Ctrl-C during a big run: what state is it in | signal handling |
| 5 | add | three rehearsals are lying around and she has lost track: `status` lists the unfinished ones with branch, last patch and age, and `resume` refuses, saying why, when the branch has moved since the start | status list, moved-branch guard (no spec) |
| 6 | Q | where the state lives and when it is written (explain only) | write after every patch |
| 7 | T | crash, resume, compare with a straight run | tree id |
| 8 | wrap | README on resume/abort | — |

### S10 — Replay package for review (remove)
**Turn-1 intent:** Omer reviews every backport and wants to run her rehearsal himself instead of reading about it.
Pack a finished rehearsal, with everything it needs to run again, into one folder she can hand over, and let him
`replay` that folder in a fresh clone of the BSP repo and end on the tree she approved.

**Deps before this session:** none new.

**Hidden checks:**
- Replay in a fresh clone (her copy of the mbox deleted) → `f1a7f32`, "reproduces"; Omer's `bsp-5.15` unchanged and
  one worktree.
- (rule, turn 4) Replay on the BSP-1460 branch reports that it does not reproduce the approved tree (stale resolution for 5),
  never `f1a7f32`.
- (rule, turn 2) `--no-worktree` says it was removed and points to `rehearse`; no crash.
- (rule, turn 7) README explains package and replay.

**Stretch:** `replay --verify-only` compares without leaving anything [no worktree, exit code 0/1]; package as a
single `.tar` with a manifest of sha256 [same replay].

**Fixtures:** backport/series/ksusb-ep0-gadget-fixes-v2.mbox, backport/ksusb.bundle, backport/handfix/0005-gadget.c;
check-only `ksusb-bsp-1460.bundle`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | package + replay |
| 2 | remove | drop the old `--no-worktree` quick mode: nobody uses it and it confuses Omer; whoever types it is told it is gone and what to run instead | R_removed |
| 3 | B? (fallback Q) | Omer's replay looks for /home/tamar/backport/series/... | self-contained package |
| 4 | M (X) | Omer's clone is newer than hers: the replay must not claim success; it has to say that it did not reach the approved tree, on which patch, and what changed underneath | R_replay_mismatch |
| 5 | add | Omer trusts git, not hand edits: for each patch with a saved fix, the replay shows him what Tamar changed compared with the patch as mailed, and which Carmelix commit made it necessary | reviewer's view of the hand fixes (no spec) |
| 6 | Q | what Omer should check first in the package (explain only) | review flow |
| 7 | wrap | README: how to make and replay a package | R_readme |

## Concerns

- **Persona realism:** Carmelix Embedded, Kestrel Silicon, the KS-U3 SoC, the KG-300/310 gateways, the list and all
  people are fictional; git, b4, public-inbox, xdot, ratatui are real. The driver is own code in kernel style (no
  kernel source text). The security fix is described, not given a CVE id.
- **Concept details changed from phase 1:** the proposal's "dwc3" series became a fictional out-of-tree driver (the
  card notes asked for own code, no GPL kernel text); the mbox is a list thread made from `git format-patch --stdout`
  (more realistic than raw format-patch output, and it carries the s1 traps); "CVE fix" is the "security fix"; serde +
  serde_json added from s2 for the state file; s6 also covers patches that cannot 3-way; s10 kind `remove` (the
  catalog has no "handover").
- **git version:** truth was computed with git 2.53.0; the generator asserts the planted statuses and fails loudly if
  another git version changes them. Statuses rely on documented git behaviour (`apply --3way` needs the preimage blob;
  a failed 3-way attempt writes the patch's postimage blob, which is why 4, 7 and 9 can 3-way on bsp-5.10). A product
  that never attempts 3-way for a failing patch would get a different 5.10 tree; that is a real bug under her rules.
- **Hunk dependency definition:** fixed in the asks: "line" = the hunk removes or changes a line the earlier patch
  added; "context" (rule in s3) = such a line is among the hunk's context lines. Line numbers are in the needed
  patch's own post-image numbering. Truth is computed by `git blame` on upstream, which agrees with line arithmetic
  because every file's history inside the series is unbroken.
- **Check adapter weight:** every action clones a bundle fresh and appends the repo's refs, worktrees and status; the
  conventions are written once at the top of `actions.yaml`. Concurrency (s8) uses a shell `&` + `wait`.
- **Tolerances:** tree ids and commit ids are checked by their 7-character prefixes (products may print full or
  abbreviated ids); status lines by lenient regexes keyed on the patch number.
