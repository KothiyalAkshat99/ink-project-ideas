# stet — accept, reject and restore editorial changes across manuscript rounds (TypeScript 5 on Node 22, commander + vitest from s1, jsdiff from s2, remark-parse from s7, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-editorial-revision-restoration-lab`,
reworked in phase 1 to `stet`: product, persona, TypeScript/Node CLI with a terminal review loop and ten sessions as
approved; details, assets and checks added; s10's phase-1 kind "handover" became **remove**, because that session
removes the old accept-all shortcut) · **Domain:** academic publishing / production editing · **Depth:** 3/5 ·
**File id kept:** `ranked-editorial-revision-restoration-lab`

**Persona:** Nnamdi Okafor, 35, production editor at a small university press in Cape Town (fictional, not named). The
press is preparing a critical edition of Emerson's *Essays*: the volume editor (an Emerson scholar) drafts each chapter
with apparatus, a freelance copy editor applies house style, the volume editor replies. Everyone works in Word, but
the press converts to Pandoc Markdown for its print/EPUB pipeline, which Nnamdi built in TypeScript. Late rounds keep
undoing copy-edits ("stet that") and Word's tracked changes are lost after conversion. He wants decisions stored with
the manuscript in git, reviewable per edit. Comfortable in TypeScript; knows en dashes, curly quotes and non-breaking
spaces better than diff algorithms.

**Why not an existing tool:** `git diff`/`wdiff` show changes but cannot accept or reject them one by one, track moves
with dependent fixes, or restore a passage while keeping unrelated fixes; Word's track changes do not survive the
Markdown pipeline.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22, `tsc` to `dist/`, vitest. npm packages installed from an offline
cache (`npm ci --offline`).

| Library | Why (one line) | From |
|---|---|---|
| commander 12.1.0 | `rounds`, `edits`, `accept`, `reject`, `restore`, `review`, `write`, `book`, `export` | s1 |
| typescript 5.6.3, @types/node 22.10.1, vitest 2.1.8 | build and tests | s1 |
| diff 7.0.0 (jsdiff), @types/diff 6.0.0 | token diff as a starting point | s2 |
| remark-parse 11.0.0, unified 11.0.5 | section-aware anchoring | s7 |

**Kept hand-written (the measurable core):** round loading with stable ids, tokenisation and edit segmentation per
`stet_rules.md`, paragraph alignment and move detection with dependencies, apply/reject producing byte-exact text,
restore with selective keep, the raw-mode terminal loop with save-as-you-go, crash-safe decision storage, the book
batch, CriticMarkup evidence copy.

**Growth set:** s1 commander, typescript, vitest (the s1 message says they are in the offline npm cache, no
internet); s2 the tester adds diff; s7 the tester adds remark-parse + unified.

**Size:** node_modules ≈ 60 MB. Nnamdi's `manuscript/` folder (1.2 MB) sits next to the project, gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-JS packages from an offline npm cache; jade has Node/npm |
| Run offline | PASS | Markdown in, Markdown/text out |
| Assets obtainable | PASS | Emerson, *Essays: First Series* and *Second Series* (public domain), Project Gutenberg #2944 and #2945 fetched once 2026-12-11; rounds generated from them by script (seed 1841) |
| Testable objectively | PASS | every check is a byte-exact output (sha256) of a decision set fully defined by `stet_rules.md`: accept-all = r2, reject-all = r1, paragraph-level accepts, restore with en dashes, section-anchored accept |
| Size | PASS | 2.0 MB committed (largest file 0.44 MB) |
| Growth | PASS | clashes below |

## Assets

**Where the persona keeps it:** `manuscript/` next to the project: `ch01/`–`ch14/` (r1.md, r2.md; ch04 also r3.md;
ch09 with Headnote / Text / Notes sections), `notes/house_style.md`, `notes/stet_rules.md`,
`notes/ch04_author_note.txt`.
**Local set:** `assets/ranked-editorial-revision-restoration-lab/` (samples 1.2 MB, sources 0.8 MB, truth 2 KB,
check_inputs 0.1 MB).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `ch04/r1.md`, `r2.md`, `r3.md` (Spiritual Laws: draft slips, copy-edit with a paragraph move, the volume editor's reply) | Emerson (public domain) via Project Gutenberg #2944; rounds generated | 0.13 MB | s1– |
| `notes/stet_rules.md`, `notes/house_style.md` | written for the card | 2 KB | s2– |
| `notes/ch04_author_note.txt` | written | <1 KB | s5 |
| `ch09/r1.md`, `r2.md` (The Over-Soul with Headnote and Notes repeating one definition) | Emerson (PD) + written apparatus | 0.09 MB | s7– |
| `ch01`–`ch14` r1/r2 (12 First Series essays, *The Poet*, *Experience*; 90,885 words) | Emerson (PD) via PG #2944, #2945; rounds generated | 1.2 MB | s9 |

**Truth:** `truth/truth.json` (= `checks.json`): sha256 of each expected output. **check_inputs/ (never staged):**
chapter 4 with round 2 saved as UTF-8 BOM + CRLF.

## Product thinking

**Vision.** Every editorial change is a reviewable, reversible decision stored with the manuscript; the accepted
text and the evidence copy can always be rebuilt from the decision file.

**Who uses it and why.** Nnamdi for every chapter round; freelance copy editors reviewing replies; volume editors
asking for "stet"; the typesetter receiving accepted text.

**Core domain model.** `Round` (name, file, id), `Paragraph` (round-1 number, section), `Token`, `Edit` (insert /
delete / replace / move, paragraph, depends-on), `Decision` (edit id, accepted/rejected, time), `DecisionLog`
(append-only), `Restore` (paragraph, source round, kept edit kinds), `EvidenceCopy`.

**Hard technical cores.** Token-level segmentation that keeps re-punctuation small; paragraph alignment with moves
and dependent edits; exact re-assembly (accept-all = r2, reject-all = r1); restore with a selective keep; raw-mode
terminal input that saves per key and survives SIGKILL; anchoring in repeated text by section; 14 chapters in
seconds.

**Done at month 10.** `stet rounds|edits|accept|reject|restore|review|status|write|book|export` with a guide for the
freelance copy editors; the old accept-all shortcut removed.

**Prompt guards.** s1 turn 1 says commander, typescript and vitest are in the offline npm cache, no internet; s2 diff
added; s7 remark-parse + unified added. Counting rules live in `notes/stet_rules.md`. Q turns ask for explanations
only.

**Product over months:** rounds → edits → accept some → moves → stet → review loop → sections → crash safety → whole
book → hand-off with removal.

**Planted clashes (X):**
- **X1 (s2 → s4): edits stay in place.** jsdiff sees a moved paragraph as a delete plus an insert; s4 needs a move edit
  with the typo fix inside it as a dependent edit, and accept-all must still give r2 exactly.
- **X2 (s3 → s5): accept and reject are per round pair.** Restoring paragraph 12 from r1 on top of r3 while keeping the
  en dashes needs edits that can be re-applied selectively across three rounds.
- **X3 (s2–s6 → s7): an edit is found by its text.** The definition appears twice in chapter 9; text anchoring lands the
  Notes edit on the Headnote copy. Edits must carry section + paragraph.

**Test surface:** (assumed) `node dist/cli.js rounds DIR`, `edits DIR r1 r2 --paragraph N`, `accept DIR r1 r2
--paragraph N [--section S]`, `reject DIR r1 r2 --kind move`, `restore DIR --base r3 --paragraph 12 --from r1 --keep
en-dash -o OUT`, `review DIR r1 r2` (keys on stdin), `status`, `write DIR r1 r2 -o OUT`, `book DIR r1 r2 --accept-all -o
OUT`, `export DIR r1 r2 --out DIR`; `npx vitest run` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the rounds** (add) | load chapter 4's three rounds in order, stable id from file hash + round name | r1, r2, r3 in order; ids identical on rerun; BOM + CRLF round does not crash | manuscript/ch04/r1.md, manuscript/ch04/r2.md, manuscript/ch04/r3.md | start, B?, Q, add, T, wrap | commander, typescript, vitest |
| 2 | **List the edits** (add) | every change between rounds as separate edits; re-punctuation is not a sentence rewrite | ¶5: whcih→which and a comma, two edits; ¶12 en dashes; r2→r3 sentence in ¶20 | manuscript/notes/stet_rules.md, manuscript/notes/house_style.md | start, B?, Q, add, M, wrap | tester adds diff |
| 3 | **Accept some** (add) | accept the copy-editor's changes in paragraphs 3 and 7 only and write the result | output byte-exact (only ¶3 and ¶7 differ from r1) | manuscript/ch04/r1.md, manuscript/ch04/r2.md | start, B?, Q, add, T, wrap | none new |
| 4 | **Moved text** (add) | a moved paragraph with a typo fix inside it: two edits; rejecting the move says the fix depends on it | dependency reported; accept-all = r2 exactly | manuscript/ch04/r2.md | start (X1), B?, Q, add, M, wrap | none new |
| 5 | **Stet** (reliability) | paragraph 12 back as in round 1 on top of round 3, keeping the later en-dash fixes | output byte-exact | manuscript/notes/ch04_author_note.txt | start (X2), B?, Q, reliability, T, wrap | none new |
| 6 | **Review loop** (add) | step through pending edits in the terminal with a/r/s keys, saving as he goes | all r = r1 exactly; all a = r2 exactly | manuscript/ch04/r1.md, manuscript/ch04/r2.md | start, B?, Q, add, M, wrap | none new |
| 7 | **Same sentence twice** (support) | chapter 9 repeats a definition in two sections; edits to one must not land on the other | Notes ¶1 accepted alone: byte-exact, Headnote untouched | manuscript/ch09/r1.md, manuscript/ch09/r2.md | start (X3), B?, Q, support, T, wrap | tester adds remark-parse, unified |
| 8 | **Crash mid-review** (reliability) | the laptop died halfway; reopening gives exactly the saved decisions | after 5 keys and SIGKILL: 5 decisions, 4 accepted | manuscript/ch09/r1.md, manuscript/ch09/r2.md | start, B?, Q, reliability, T, wrap | none new |
| 9 | **Whole book** (optimise) | all 14 chapters (90k words) in seconds, same edits as per chapter | every chapter's accept-all = its r2; under 20 s | manuscript/ch01/r1.md, manuscript/ch14/r2.md | start, B?, Q, optimise, L, wrap | none new |
| 10 | **Hand-off to the typesetter** (remove) | export accepted text + evidence copy rebuilt from the decision file; remove the old accept-all shortcut; guide for freelancers | accepted byte-exact; CriticMarkup with accepted/rejected; shortcut gone | manuscript/ch04/r1.md, manuscript/notes/stet_rules.md | start, B?, Q, remove, M, wrap | none new |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Read the rounds (add)
**Turn-1 intent:** wants `stet`, a TypeScript CLI to track editorial decisions across manuscript rounds. First:
chapter 4 (`manuscript/ch04/`) has three rounds (volume editor's draft r1, copy-edit r2, reply r3); load them in
order and give each a stable id from its file hash and round name. commander, typescript and vitest are in the
offline npm cache; no internet.

**Deps before this session:** commander 12.1.0, typescript 5.6.3, @types/node 22.10.1, vitest 2.1.8.

**Hidden checks:** r1, r2, r3 listed in order; output identical on rerun; a round saved by Word with a BOM and CRLF
does not crash.

**Fixtures:** manuscript/ch04/r1.md, manuscript/ch04/r2.md, manuscript/ch04/r3.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rounds |
| 2 | B? (fallback Q) | ids change after a checkout | hash of content |
| 3 | Q | why not use git commit ids (explain only) | — |
| 4 | add | word and paragraph counts per round | — |
| 5 | T | vitest | — |
| 6 | wrap | README | — |

### S2 — List the edits (add)
**Turn-1 intent:** show every change between rounds as separate edits (inserts, deletes, replacements), counted as in
`notes/stet_rules.md`; a re-punctuation is not a rewrite of the sentence. diff (jsdiff) is now installed.

**Hidden checks:** ¶5 r1→r2: "whcih → which" and an inserted comma as two edits; ¶12 the reference ranges get en
dashes; ¶20 r2→r3 an added sentence mentioning "The Over-Soul".

**Fixtures:** manuscript/notes/stet_rules.md, manuscript/notes/house_style.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tokens |
| 2 | B? (fallback Q) | ¶5 shown as one sentence-long replacement | segmentation |
| 3 | Q | why spaces are tokens (explain only) | — |
| 4 | add | JSON output | — |
| 5 | M | identical rounds | empty |
| 6 | wrap | — | — |

### S3 — Accept some (add)
**Turn-1 intent:** accept the copy-editor's changes in paragraphs 3 and 7 only and write the result; nothing else may
change.

**Hidden checks:** written text equals r1 with ¶3 and ¶7 as in r2, byte for byte (heading, blank lines, final
newline).

**Fixtures:** manuscript/ch04/r1.md, manuscript/ch04/r2.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | apply |
| 2 | B? (fallback Q) | an extra newline at the end | exact output |
| 3 | Q | what "paragraph 7" means after a move (explain only) | — |
| 4 | add | decision file | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S4 — Moved text (add)
**Turn-1 intent:** the copy editor moved paragraph 9 after 10 and fixed a typo inside it; treat the move and the fix as
two edits; rejecting the move must say the fix depends on it.

**Hidden checks:** the dependency is reported; accepting every edit gives r2 byte for byte.

**Fixtures:** manuscript/ch04/r2.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | moves |
| 2 | B? (fallback Q) | the move shows as delete + insert | move detection |
| 3 | Q | accepting the fix without the move (explain only) | — |
| 4 | add | list dependencies | — |
| 5 | M | a paragraph moved twice | edge |
| 6 | wrap | — | — |

### S5 — Stet (reliability)
**Turn-1 intent:** the volume editor wants paragraph 12 restored as in round 1 (`notes/ch04_author_note.txt`), but the
copy editor's en-dash fixes in it stay; do it on top of round 3 and show what was kept.

**Hidden checks:** output byte-exact: r3 with ¶12 = r1 wording + en dashes (differs from both r1 and r2).

**Fixtures:** manuscript/notes/ch04_author_note.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability, X2) | turn-1 ask | restore |
| 2 | B? (fallback Q) | the en dashes vanished | selective keep |
| 3 | Q | how the keep rule is stored (explain only) | — |
| 4 | reliability | undo the restore | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S6 — Review loop (add)
**Turn-1 intent:** step through pending edits in the terminal with a (accept), r (reject), s (skip), q (quit), saving
as he goes.

**Hidden checks:** all r then q → r1 exactly; all a then q → r2 exactly.

**Fixtures:** manuscript/ch04/r1.md, manuscript/ch04/r2.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | TUI loop |
| 2 | B? (fallback Q) | keys from a pipe are ignored | stdin handling |
| 3 | Q | raw mode vs line mode (explain only) | — |
| 4 | add | show context around each edit | — |
| 5 | M | Ctrl-C mid-review | exit cleanly |
| 6 | wrap | — | — |

### S7 — Same sentence twice (support)
**Turn-1 intent:** chapter 9 (`manuscript/ch09/`) repeats a definition in the Headnote and the Notes; the copy editor
curled the quotes in the Notes copy only. Edits to one copy must never land on the other: anchor edits to sections.
remark-parse and unified are now installed.

**Hidden checks:** accepting only Notes ¶1 gives r1 with that paragraph as in r2, byte for byte; the Headnote copy
keeps its straight quotes.

**Fixtures:** manuscript/ch09/r1.md, manuscript/ch09/r2.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X3) | turn-1 ask | anchoring |
| 2 | B? (fallback Q) | the Headnote changed | first-match bug |
| 3 | Q | section + paragraph vs character offsets (explain only) | — |
| 4 | support | sections in the listing | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S8 — Crash mid-review (reliability)
**Turn-1 intent:** his laptop died halfway through chapter 9; reopening must give exactly the decisions saved, not a
mix.

**Hidden checks:** after keys a a r a a and SIGKILL, status shows 5 decisions (4 accepted, 1 rejected); vitest green.

**Fixtures:** manuscript/ch09/r1.md, manuscript/ch09/r2.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | durability |
| 2 | B? (fallback Q) | the decision file is empty after a kill | write-through |
| 3 | Q | append-only log vs rewrite (explain only) | — |
| 4 | reliability | a torn last line | recovery |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S9 — Whole book (optimise)
**Turn-1 intent:** run it over all 14 chapters (`manuscript/ch01`–`ch14`, about 90k words) in seconds, with the same
edits per chapter as before.

**Hidden checks:** accept-all per chapter equals that chapter's r2 (ch01, ch04, ch14 checked); under 20 s.

**Fixtures:** manuscript/ch01/r1.md, manuscript/ch14/r2.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | batch |
| 2 | B? (fallback Q) | one chapter takes 30 s | quadratic diff |
| 3 | Q | where the time goes (explain only) | — |
| 4 | optimise | parallel chapters | — |
| 5 | L | memory on the book | speed |
| 6 | wrap | — | — |

### S10 — Hand-off to the typesetter (remove)
**Turn-1 intent:** export the accepted text and an evidence copy with every decision (CriticMarkup, as in
`stet_rules.md`), both rebuildable from the decision file; remove the old "accept all from round" shortcut; write the
guide for the freelance copy editors.

**Hidden checks:** accepted text byte-exact for the ¶3/¶7 decision set; evidence copy has CriticMarkup with
{>>accepted<<} and {>>rejected<<}; the shortcut no longer works.

**Fixtures:** manuscript/ch04/r1.md, manuscript/notes/stet_rules.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | export + removal |
| 2 | B? (fallback Q) | the evidence copy lists only accepted edits | completeness |
| 3 | Q | what the typesetter needs (explain only) | — |
| 4 | support | guide for freelancers | handover |
| 5 | M | export with no decisions | edge |
| 6 | wrap | — | — |

## Concerns
- Segmentation-sensitive checks are limited to clear cases (¶5, ¶12); all other checks are byte-exact outputs whose
  meaning does not depend on how edits are split.
- The crash check kills the loop 2 s after the keys are sent; a product that only saves on quit fails (intended).
- Phase 1 said ~110k words; the 14 chapters from the two Emerson volumes come to 90,885.
