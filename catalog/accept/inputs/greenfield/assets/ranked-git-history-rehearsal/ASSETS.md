# backportctl assets — Tamar's `backport/` folder (ranked-git-history-rehearsal)

Everything is made by `gen/build.py` (Python 3 stdlib + the system `git`; truth computed with git 2.53.0) with fixed
author/committer names, e-mails and dates, `core.abbrev=7` and `pack.threads=1`, so every commit, tree and blob id and
every bundle byte is the same on each run. The C driver (`ksusb`, the fictional Kestrel KS-U3 USB device controller) is
own code written for this card in kernel style; its files carry `SPDX-License-Identifier: GPL-2.0-only` as an
out-of-tree kernel module would. Companies (Carmelix Embedded, Kestrel Silicon), the SoC, the gateways, the mailing
list and all people are fictional. No file was fetched from the network.

Regenerate (from this folder):
```
python3 -I gen/build.py      # samples/, check_inputs/, truth/truth.json   ~6 s, needs git >= 2.40 on PATH
```
The generator asserts the planted rehearsal statuses, the patch-9 pick set and the stale-resolution behaviour; a git
version that behaves differently makes it fail loudly instead of writing different truth.

History it builds (one repo, then bundled):
- upstream `main`: initial import (2024-03) → C1 → tag v2.1 → C2, C3 → v2.2 → C4, C5 → v2.3 (2025-05) → K1 (Kconfig),
  N1a + N1b (debugfs series), N2 (trace) → P1..P12 (the v2 series, committed 2026-11-24) → X1 (README).
- `bsp-5.15` from v2.3: V2 KG-300 VBUS quirk (core.c), V1 200 ms endpoint stop timeout (gadget.c), V3 rate-limited ep0
  message (ep0.c), V4 DEVTEN mask on disconnect (gadget.c), V5 Kconfig default.
- `bsp-5.10` from v2.2: W1 VBUS quirk (old style), W2 ep0 stall logging.
- check-only: `bsp-5.15` + V6 (Omer, BSP-1460: stop timeout as a module parameter).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/backport/ksusb.bundle` | her team's repo: `bsp-5.15` (HEAD), `bsp-5.10`, tags v2.1–v2.3; no upstream commits after v2.3 | s1–s10 | generated with git | own work; code GPL-2.0-only (as labelled), bundle CC0 | 16 KB | `build_history` + `git bundle create` |
| `samples/backport/series/ksusb-ep0-gadget-fixes-v2.mbox` | the v2 series as a list thread (mboxrd): cover letter with `base-commit:`, 12 patches (10/12 before 9/12, folded subjects, RFC 2047 sender, in-body `From:`), one quoted-printable `Re: [PATCH v2 07/12]` review reply | s1–s10 | `git format-patch --stdout -v2 --cover-letter --base --from`, rewritten to thread form | own work | 31 KB | `build_mbox` |
| `samples/backport/upstream/ksusb-upstream-2026-11-30.bundle` | upstream `main` with the debugfs/trace commits the series sits on | s4, s5 | generated with git | own work | 22 KB | `git bundle create` |
| `samples/backport/handfix/0005-gadget.c` | her hand resolution of patch 5 on bsp-5.15 (upstream's `readl_poll_timeout_atomic()`, Carmelix's 200 ms) | s7, s10 | generated | own work, GPL-2.0-only header | 6 KB | `HANDFIX_EDITS` on the bsp-5.15 file |
| `check_inputs/ksusb-bsp-1460.bundle` | the repo one vendor commit later (V6 changes the line under the saved resolution) → stale resolution, replay mismatch (never staged) | s7, s10 checks | generated with git | own work | 16 KB | `MOVED` commit + bundle |
| `check_inputs/partial_0004_core_h.diff` | the core.h half of patch 4, staged by the checker to simulate a crash in the middle of patch 4 (never staged) | s9 check | cut from patch 4 | own work | 0.4 KB | `build.py` |
| `truth/truth.json` | per-session answers from the reference rules: s1 base states, s2 statuses/tree/quick, s3 hunk edges with lines, s4 upstream ranges, s5 pick sets/trees, s6 conflict and no-apply origins (blame), s7 resolution trees (approved, moved, forced), s8 bsp-5.10, s9 resume tree, s10 replay trees; every commit id + subject | checks s1–s10 | generator | — | 37 KB | `run()` in `build.py` |

Reference rules implemented in the generator (the same wording Tamar uses in the idea file):
- **Base state** of a file diff: `tip` if the blob at that path on bsp-5.15 starts with the index-line id; `history` if
  a blob reachable from bsp-5.15 does; `series` if an earlier patch's post-image id equals it; else `missing`.
- **Rehearsal:** detached worktree at the branch; per patch in number order: `git apply --check` passes → clean
  (`apply --index`, commit); else `git apply --3way` with no unmerged paths → 3-way (commit); else fail (reset, go on).
- **Dependencies:** for each hunk of patch B, its context and removed lines are blamed at B^ on upstream; a line
  introduced by earlier series patch A makes a `line` dependency (removed) or a `context` one; A's line numbers are
  blame's original numbers (A's post-image).
- **Upstream range** for a missing base: X = first upstream commit whose blob at the path is the base; Y = newest
  ancestor of X touching the path whose blob is reachable from bsp-5.15; range = `git rev-list Y..X -- path`.
- **Pick:** transitive closure over line + context edges, in series order; rehearsed alone.
- **Resolution:** key = blob of the path at the rehearsal HEAD right before the patch; reused only on an equal key.

Notes:
- No file under `samples/` carries an answer: statuses, trees, edges and ranges exist only in `truth/`.
- `check_inputs/` files are fed by the checks only; Tamar never sees them.
- Determinism: two consecutive runs give byte-identical files (verified with `rehash.py`).
