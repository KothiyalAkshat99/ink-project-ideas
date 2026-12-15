# pincheck — pin runnable review checks to patch lines and carry them across amended git series (TypeScript / Node 20+, node:test + tsc from s1, jsdiff from s3, tar-stream from s7, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal, reworked there from a review-website idea to a local git
CLI) · **Domain:** developer tooling / code review · **Depth:** 3/5 · **Card id:**
`ranked-code-review-experiment-attachment` (product name pincheck)

**Persona:** Hamid Karimi, 41, senior engineer at a fictional parcel-delivery company in Dublin ("Fenlane"), reviewing
patches for the routing core shared by the dispatch service and the driver app (ESM JavaScript with JSDoc types,
type-checked by tsc). The team inherited a mailing-list flow: authors send `git format-patch` series to a review queue
and resend v2, v3 after comments. He reviews a dozen series a week and keeps writing "this breaks when the stop list is
empty, try X", then cannot tell whether v3 fixed it. Uses git (format-patch, am, rebase, range-diff), Node 20,
`node:test`, VS Code, plain JSON fixtures. Terse, exact about line numbers, allergic to tools that guess.

**Why not an existing tool:** review comments are prose; CI runs the author's tests, not the reviewer's probes;
`git range-diff` shows what changed between versions but not whether a given concern still applies or passes.

## Stack

**Language / toolchain:** TypeScript 5.6 compiled with `tsc` to `dist/`, Node 20 or newer, tests with `node:test`
(`npm test` = build + `node --test`). git is called through `child_process` (no git library). npm installs only from
the local cache `npm-cache/` (`npm install --offline`).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| typescript 5.6.3 (Apache-2.0) + @types/node 20.17.6 (MIT) | compiler and Node types | npm cache tarballs | s1 |
| diff 8.0.2 (jsdiff, BSD-3-Clause) | line diff between versions for re-anchoring and the re-anchor report | npm cache | s3 |
| tar-stream 3.1.7 (MIT) + @types/tar-stream 3.1.3 | write and read the share bundle | npm cache | s7 |

**Kept hand-written (the measurable core):** unified-diff and mbox patch parsing (hunks, new-file line numbers), the
anchor (text window) and its matching rule, check runner and output comparison, manifest and history store, redaction,
missing-prerequisite detection, change queue, evidence export.

**System:** git 2.x, tar (only for the checks). **Size:** npm cache ≈ 30 MB, node_modules ≈ 40 MB (gitignored);
fixtures 0.2 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | npm cache with five packages; tsc |
| Run offline | PASS | git and node only; checks are node scripts run in the reviewed repo |
| Assets obtainable | PASS | an original small routing repo, four versions of a 4-patch series made with real `git format-patch`, review checks, an archived review |
| Testable objectively | PASS | anchors follow a stated rule (trimmed line ± 2 trimmed lines, exact); the generator computes every anchor, and runs every check on every version with node to fix the pass/fail truth |
| Size | PASS | 0.2 MB |
| Growth | PASS | pin → run → follow → ambiguity → stale → history → share → missing → queue → evidence |

## Assets

**Where the persona keeps it:** `review/` (the reviewed repo as `routeplanner-base.bundle` at its base commit, and
`series-v1/` … `series-v3/` as the author sent them), `review-checks/` (his checks: `<name>.mjs`, `fixtures/`,
`expected/`, `<name>.check.json`), `archive/` (an old review). **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-code-review-experiment-attachment/`. **Placement:**
`samples/<dir>/<file>` copied into the project as `<dir>/<file>` before the session that names it. No QA measurers;
the adapter clones the bundle, applies a series with `git am` and lists bundles with `tar`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `review/routeplanner-base.bundle` (routeplanner 0.14.0: geo, stops, eta, route) | own work (generator), CC0 | 2 KB | s1+ |
| `review/series-v1/` (4 patches: merge duplicate stops; name the service term; return to depot when full; tests) | `git format-patch`, own work | 12 KB | s1 |
| `review/series-v2/` (strict-mode guard inserted above the pinned line) | same | 12 KB | s3 |
| `review/series-v2.1/` (the capacity loop copied into a cargo-bike variant) | same | 13 KB | s4 |
| `review/series-v3/` (service term changed, capacityLegs moved, empty list fixed) | same | 12 KB | s5 |
| `review-checks/` empty-stops, service-time, capacity-split (+ fixtures, expected) | hand-written in the generator | 4 KB | s1 |
| `review-checks/staging-call.*` (fixture with a staging API token) | same | 1 KB | s7 |
| `archive/2026-08-zones/` (one-patch series, zone-split check without its fixture) | same | 3 KB | s8 |
| `review-checks/pins30.csv` (30 pins on v1 hunk lines) | seed 909 | 2 KB | s9 |
| truth `truth/pincheck.json` (anchors per version, run outcomes per version, queue) | generator | 20 KB | hidden checks |

## Product thinking

**Vision.** A review concern is a runnable thing that travels with the series: it follows the code it is about,
refuses to guess, and says plainly whether v3 fixed it.

**Who uses it and why.** Hamid pins and re-runs; authors receive a bundle they can run; the team lead reads the
evidence before merging.

**Core domain model.** `Series` (version, patches), `Patch` (files, hunks), `Hunk` (old/new ranges, lines), `Anchor`
(file, line, text window), `Pin` (name, check, anchor per version, status moved / unchanged / stale / ambiguous),
`Check` (command, files, expected), `Run` (version, commit, outcome, output), `Bundle`, `Evidence`.

**Hard technical cores.** Mapping a patch line to a new-file line; a deterministic anchor rule with ambiguity;
distinguishing moved from stale; running check scripts with exact comparison and crash detection; state that
survives rebases (no commit-id keys); redaction that keeps a check runnable; rescans that apply each series once.

**Done at month 10.** Every review he does carries pins; `pincheck export` goes into the reply to each series; authors
run his bundles before resending.

**Session-killer guards.** Turn 1 of every session: the material is in `review/`, `review-checks/` and `archive/`;
the reviewed repo is a git bundle to clone; npm installs only from `npm-cache/`; checks are node scripts and run with
the reviewed repo as the working directory. The anchor rule (trimmed line plus two trimmed lines above and below,
exact match; one match = follow, none = stale, several = ambiguous) is stated in s3 turn 1. Prompts quote what Hamid
sees (a pin on the wrong line, a stale pin that should not be), never truth.

**Planted clashes (X):**
- **X1 (s1 → s3/s5): line numbers vs text.** s1 pins by line number; s3 needs the text to follow, s5 needs changed text
  to go stale and moved text to follow.
- **X2 (s3 → s4): follow eagerly vs never guess.** The s3 matcher that finds "the" line must learn to say ambiguous
  and stop running.
- **X3 (s2 → s7): reproducible vs shareable.** The replay manifest copies fixtures verbatim; the share bundle must drop
  the token and still pass.

**Test surface:** inside the reviewed repo: `pincheck add NAME --series DIR --patch NNNN --file F (--line N | --match
TEXT) --check C.check.json`, `pincheck list`, `pincheck run NAME`, `pincheck run --all`, `pincheck replay NAME`,
`pincheck reanchor --series DIR`, `pincheck history NAME [--json]`, `pincheck bundle NAME --out TAR`,
`pincheck replay-bundle TAR`, `pincheck doctor`, `pincheck import CSV --series DIR --root DIR`, `pincheck queue`,
`pincheck export` (GUESSES until built); `npm test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Pin a check** (add, X1) | he cannot tell whether v3 fixed what he complained about; first pin one check to a patch line and list pins with their hunk (by text turn 3, refuse unseen lines turn 4) | route.mjs 36 in `@@ -3,12 +3,39 @@`; eta.mjs 20; by text; outside-hunk refused | `review/routeplanner-base.bundle`, `review/series-v1/`, `review-checks/` (3 checks) | B patch-file lines, by text, refuse | typescript, @types/node |
| 2 | **Offline replay** (add, X3) | run and compare (manifest and replay turn 3) | empty-stops FAIL (TypeError), service-time PASS 1513; replay | no new files | B crash = pass, replay, Q sandbox | none new |
| 3 | **Re-anchor after insertion** (add, X1) | pins follow their text into v2 (report of stayed, moved, not found turn 3) | 36 → 39, not stale; eta stays 20; report; still fails | `review/series-v2/` | B stayed on 36, report, Q whitespace | diff |
| 4 | **Duplicate matches** (support, X2) | ambiguous, both places | capacity-split ambiguous 21 / 41; empty-stops → 59; not run | `review/series-v2.1/` | B silent jump, no run, Q choose | none new |
| 5 | **Amended series** (add, X1) | only changed text goes stale | service-time stale; capacity → 50, empty-stops → 19; run all | `review/series-v3/` | B all stale, run all, Q re-pin | none new |
| 6 | **History** (add) | outcomes per commit | fail v1, fail v2, pass v3 with commits; JSON | no new files | B wiped, JSON, Q prune | none new |
| 7 | **Share bundle with redaction** (add, X3) | a pin as a tar bundle that replays elsewhere (token redaction turn 2, list of redactions turn 3) | no token bytes; replays PASS; redaction listed | `review-checks/staging-call.*` | add redaction, add list, W empty token | tar-stream |
| 8 | **Missing fixtures** (reliability) | missing prerequisite reported | fixtures/zones.json named; not pass; no crash; doctor | `archive/2026-08-zones/` | B silent pass, doctor, O regression | none new |
| 9 | **Stale queue** (optimise) | import 30 pins, rescan, queue of the changed ones (reasons turn 3, speed turn 4) | 17 queued (pin12 stale), 13 not; < 60 s; reasons | `review-checks/pins30.csv` | C all queued, reason, L speed | none new |
| 10 | **Review evidence** (support) | evidence export, byte-identical (cover-letter text turn 3, README at the end) | empty-stops verified, service-time unverified; v3; same bytes; README | no new files | B stale shown verified, add cover-letter text, Q cover letter, README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + node:test test); merge small neighbours.

### S1 — Pin a check (add, X1)
**Turn-1 intent:** Hamid reviews a dozen patch series a week, keeps writing "this breaks when the stop list is empty,
try X", and then cannot tell whether v3 fixed it; so he wants a TypeScript CLI, `pincheck`, that pins a small runnable
check to a line of a patch and keeps it with the review (tsc, node:test; typescript and @types/node in `npm-cache/`).
The routing repo is `review/routeplanner-base.bundle` (clone it; patches apply with `git am`), the author's series is
`review/series-v1/`. First step: pin his check `review-checks/empty-stops.check.json` (command, files, expected
output) to line 36 of `src/route.mjs` as the new file shows it in patch 0003; keep pins under `.pincheck/` in the
reviewed repo; `list` shows each pin with its file, line, the line's text and the hunk header.

**Hidden checks:** list shows empty-stops, `src/route.mjs`, 36, `@@ -3,12 +3,39 @@`, the text `const first =
stops[0];`; `.pincheck/` holds the state; a second pin on src/eta.mjs line 20 (patch 0002); (R_by_text, turn 3) pin by
text lands on 36; (R_outside_hunk, turn 4) src/eta.mjs line 1 in patch 0002 is refused with a reason.

**Fixtures:** `review/routeplanner-base.bundle`, `review/series-v1/`, `review-checks/` empty-stops, service-time,
capacity-split.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | patch parsing, pin store |
| 2 | B? (fallback Q) | the pin counts lines of the patch file | new-file line numbers |
| 3 | add | pin by text | match |
| 4 | add | refuse a line no hunk shows | validation |

### S2 — Offline replay (add, X3)
**Turn-1 intent:** a pinned check that nobody runs is only a note. Run a pin's check in the checked-out reviewed repo
(the node script with its fixture; working directory = repo root), compare what it prints with the expected file, and
say pass or fail; a failure shows what came out against what was expected, and a script that exits non-zero has
failed.

**Hidden checks:** empty-stops FAIL on v1 (TypeError: reading 'lat' of undefined) with expected vs actual or the
error; never PASS; service-time PASS (1513); (R_replay, turn 3) replay gives the same failure.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | runner |
| 2 | B? | crash printed nothing and passed | crash |
| 3 | add | the author says it works on his machine, and by then the reviewed repo has moved on: every run saves a manifest (command, hashes of the files it used, what was expected), and `replay` runs the pin again from that alone, without naming the series, and says if one of the files is no longer the same | R_replay: manifest |
| 4 | Q | containers; explanation only | sandbox |

### S3 — Re-anchor after insertion (add, X1)
**Turn-1 intent:** v2 is in `review/series-v2/`, and a guard inserted at the top of a function has pushed his pinned
line down, so the pin now points at something else. `reanchor` moves every pin to the same text in the new version:
the trimmed pinned line with two trimmed lines above and below (blank beyond the file ends) must match exactly. jsdiff
is in the cache.

**Hidden checks:** empty-stops on 39 and not stale; service-time still 20; (R_reanchor_report, turn 3) "empty-stops 36 → 39";
the check still fails on v2.

**Fixtures:** `review/series-v2/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | anchoring |
| 2 | B? | pin stayed on 36 | follow |
| 3 | add | he has to tell the author what became of each remark: per pin whether it stayed, moved, with the old and the new line, or is stale because its text is no longer there, and for a stale one what the patch now has in that place, as a diff against what he had pinned | R_reanchor_report: report; diff for stale pins (no spec) |
| 4 | Q | whitespace-only changes; explanation only | rule |

### S4 — Duplicate matches (support, X2)
**Turn-1 intent:** `review/series-v2.1/` copies the capacity loop into `capacityLegsByWeight`; his capacity-split pin
(made on v2, line 21) now matches twice. Do not guess: mark it ambiguous and show both places.

**Hidden checks:** capacity-split ambiguous with lines 21 and 41; empty-stops (unique) on 59; (R_no_run_ambiguous)
the ambiguous pin is not run and never reported as passed; v2 behaviour unchanged.

**Fixtures:** `review/series-v2.1/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | ambiguity |
| 2 | B? | jumped to the bike copy | no guessing |
| 3 | add | do not run ambiguous pins | runner |
| 4 | Q | let him choose; explanation only | resolve |

### S5 — Amended series (add, X1)
**Turn-1 intent:** `review/series-v3/` changes the service-time line, moves `capacityLegs` below `planRoute` and fixes
the empty list. Only pins whose own text changed may go stale.

**Hidden checks:** service-time stale; empty-stops and capacity-split not stale; capacity-split on 50; empty-stops on
19; (R_run_all) run all on v3: empty-stops PASS, service-time stale and not run.

**Fixtures:** `review/series-v3/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | stale vs moved |
| 2 | B? | all three stale | precision |
| 3 | add | run all | batch |
| 4 | Q | re-pin by hand; explanation only | workflow |

### S6 — History (add)
**Turn-1 intent:** keep every run with series version, commit id and outcome; `history NAME` shows them in order.

**Hidden checks:** empty-stops fail (v1), fail (v2), pass (v3) in order; commit ids shown; (R_history_json) JSON with
an outcome field.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | history |
| 2 | B? | re-anchor wiped the history | persistence |
| 3 | add | JSON | format |
| 4 | Q | pruning; explanation only | retention |

### S7 — Share bundle with redaction (add, X3)
**Turn-1 intent:** the author cannot reproduce a failure from a mail. `bundle NAME --out file.tar` packages a pin
(check, fixtures, expected, anchor) into one file he can send, and `replay-bundle` runs it on the other side. He tries
it with his staging-call check (`review-checks/staging-call.*`). tar-stream is in the cache.

**Hidden checks:** (R_redact, turn 2) the token string appears in no file of the tar; replay-bundle on v1 PASS; script and fixture inside;
(R_redaction_list, turn 3) a redaction record naming apiToken in staging-call.json; the plain local run still passes.

**Fixtures:** `review-checks/staging-call.check.json`, `staging-call.mjs`, `fixtures/staging-call.json`,
`expected/staging-call.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | bundle |
| 2 | add | just before sending it he sees that the fixture holds the staging API token: secrets must never leave in a bundle, whichever field of a fixture they sit in, and the bundle still has to reproduce (the check only needs a non-empty token); his own files stay as they are | R_redact: redaction |
| 3 | add | list what was redacted | record |
| 4 | W? | empty token, bundle no longer passes | reproducible |

### S8 — Missing fixtures (reliability)
**Turn-1 intent:** `archive/2026-08-zones/` is an old review of Tomasz's zones patch; its zone-split check lost
`fixtures/zones.json` in the move. Running it must report the missing prerequisite instead of crashing or passing.

**Hidden checks:** run names fixtures/zones.json as missing; not PASS; no crash; (R_check_prereqs) `doctor` lists it
without running; ordinary checks unchanged.

**Fixtures:** `archive/2026-08-zones/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | prerequisites |
| 2 | B? | silent pass | outcome |
| 3 | add | doctor | listing |
| 4 | O? | ordinary checks refuse to run | regression |

### S9 — Stale queue (optimise)
**Turn-1 intent:** three pins were easy to keep an eye on, thirty are not: `review-checks/pins30.csv` holds thirty on
v1 (name, patch, file, line, check). Import them, rescan them against v3 and put the ones whose anchor changed in a
queue, so he only looks at those.

**Hidden checks:** queue = the 17 changed pins (16 moved, pin12 stale), none of the 13 unchanged; import + rescan
≤ 60 s (R_fast, turn 4); (R_queue_reason, turn 3) pin12 marked stale in the queue.

**Fixtures:** `review-checks/pins30.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | queue |
| 2 | C? | all thirty queued | precision |
| 3 | add | he works through the queue over two evenings: each entry says why it is there (moved, stale, ambiguous) with old and new line, stale ones first, and one he has looked at can be ticked off with a remark and stays off until its anchor changes again | R_queue_reason: reason; tick off (no spec) |
| 4 | L | the rescan applies the whole series again for every pin; it should take seconds | R_fast: speed |

### S10 — Review evidence (support)
**Turn-1 intent:** saying that v3 is fine should rest on more than his memory. `export` writes the evidence for the
current series: the version, and each pin with its status (verified = passed on this version; unverified = stale,
ambiguous, failed or not run) and why. The same review exported twice is byte-identical (no wall-clock times;
`SOURCE_DATE_EPOCH` if a date is wanted).

**Hidden checks:** empty-stops verified, service-time unverified (stale); mentions v3; same bytes twice; (R_readme, turn 5)
README; history unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | stale pin shown verified from v1 | status |
| 3 | add | nobody on the list opens an attachment: the same evidence as a short text to paste under the cover letter, per patch of the series what he had complained about, in which version it was fixed or that it is still open, and the line in the current patch to look at | text for the reply (no spec) |
| 4 | Q | attach to the cover letter; explanation only | workflow |
| 5 | wrap | README for the team | R_readme |

## Concerns

- The anchor rule is stated by the persona in s3; a tool with a fuzzier rule (e.g. similarity scores) would disagree
  with the truth on purpose-built cases (the s4 copy and the s5 changed line); the persona steers.
- Check scripts are trusted node scripts in the persona's own folder; no sandbox is asked for (s2 turn 4 is a
  question only).
- Commit ids differ between machines unless the committer identity and date are fixed; the adapter fixes them and the
  checks only require that ids are shown.
- The CLI flags in the test surface are guesses; the adapter maps abstract steps to them.
