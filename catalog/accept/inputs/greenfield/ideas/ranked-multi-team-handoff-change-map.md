# handoffdiff — field-level change map for multi-team handoff documents in git (TypeScript on Node 20, yaml from s1, unified + remark-parse from s2, git via child_process, node:test, offline, no web)

**Status:** new (Phase 2 enrichment 2026-12-11 of the approved Phase 1 card; the teammate's Python/loopback-server
starter replaced by the approved TypeScript CLI) · **Domain:** engineering programme management / docs-as-code ·
**Depth:** 3/5 · **Shortlist id:** ranked-multi-team-handoff-change-map

**Persona:** Daniel Osei, 39, technical programme manager at a fictional ~150-person maker of AC wallboxes and DC
chargers in Leeds, UK. Eight years as a firmware engineer (STM32 bootloaders, OCPP) before he moved to programme work.
Hardware hands board revisions to firmware, firmware hands release candidates to the compliance test lab, and each
handoff lives as Markdown with YAML front matter in a git repo (`handoff-docs`). Teams keep acting on stale dates
because "the doc changed but nobody noticed which line"; plain `git diff` is useless because someone's editor
rewraps every paragraph. He writes the team's release scripts in TypeScript, lives in VS Code and git on the
command line, exports Jira issues to CSV, and reads KiCad schematic PDFs. Senior, precise, impatient with noise:
he wants every change attached to a commitment id and a field, never to a line number.

**Why not an existing tool:** `git diff --word-diff` still reports rewraps and moved blocks; Jira tracks tickets,
not what a team last read; wiki page history has no notion of "your team's baseline" or of which commitments rest on
an assumption. Nothing merges two branches field by field and keeps a real conflict open.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node.js 20 LTS (runs on 22), ES modules (`"type": "module"`,
`module: NodeNext`), compiled with `tsc` to `dist/`; tests with the built-in `node:test` runner (`npm test` =
`tsc -p . && node --test dist/test/`). git is called through `child_process.execFile` (no git library).

| Library | Why (one line) | Installed as | From |
|---|---|---|---|
| typescript 5.6.3, @types/node 20.17.6 | compiler and Node typings (dev) | npm offline cache | s1 |
| yaml 2.6.1 | front matter, the YAML block of every commitment, teams.yaml; YAML 1.2 core schema — the s1 `fw_version: 3.10` trap still needs care (a YAML 1.2 float) | npm offline cache | s1 |
| unified 11.0.5 + remark-parse 11.0.0 | a real Markdown AST so commitment headings inside fenced code (the appendix example) and nested fences are never blocks, with source positions for file:line links | npm offline cache | s2 |

**Kept hand-written (the measurable core):** the block model and normaliser, ack store, field-level diff, dependency
graph and impact propagation, question store and Jira CSV reader (RFC 4180 by hand: repeated headers, quoted commas,
CRLF), three-way field merge with a persistent conflict store, evidence versioning via `git cat-file`/`git ls-tree`,
and the Markdown/JSON report writer. No diff library, no CSV library, no git library (isomorphic-git, simple-git).

**System needs:** `git` ≥ 2.30 on PATH (jade has it). No native modules.

**Offline install:** the tester fills an npm cache (`npm cache add` of the pinned tarballs) before the session;
`npm ci --offline` from the committed `package-lock.json`. `node_modules/` and `dist/` gitignored. s2's packages are
added by the tester (package.json + lock + cache) before s2, and the s2 message says so.

**Growth set:** s1 typescript, @types/node, yaml. s2 unified, remark-parse (≈ 40 transitive mdast/micromark packages,
≈ 3 MB). Nothing after s2: git is the system binary, reports are Markdown/JSON files.

**Size:** `node_modules/` ≈ 25 MB (typescript is most of it), gitignored. Tracked repo < 2 MB. Daniel's
`charger-handoffs/` folder (4 MB, mostly the s10 archive bundle) sits next to the project, gitignored; the clones he
makes of the bundles live under `charger-handoffs/` too.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | five pinned npm packages + transitive mdast/micromark, all pure JS, `npm ci --offline` from a pre-filled cache |
| Run offline | PASS | local git repos cloned from bundle files; no network, no server |
| Assets obtainable | PASS | the whole history is generated: a `git fast-import` stream with fixed identities and timestamps gives the same commit ids everywhere; bundles cut per session date |
| Testable objectively | PASS | the generator holds the document model at every commit, so per-team diffs, impact sets, merges and evidence blobs are computed exactly; checks compare ids, dates, values, sha256 of extracted files |
| Size | PASS | 4 MB of samples, all committed (largest 3.9 MB) |
| Growth | PASS | remark arrives at s2 when the line-based s1 reader meets the appendix code example; three planted clashes (X1–X3) |
| No web | PASS | CLI, Markdown and JSON files only. The teammate's starter mentioned "serve only on loopback"; dropped |

**Changes from Phase 1 (approved card):** block syntax pinned (`### <ID> — title` + YAML fence + one scope paragraph,
4-backtick example block as trap); assumptions are blocks (`A-`) so impact has roots; the repo is shipped as dated git
bundles; s10 gains an L turn on a 1,900-commit archive; deps `yaml` s1, `unified`/`remark-parse` s2 as approved.

## Assets

**Where the persona keeps it:** `charger-handoffs/` next to the project (gitignored): dated bundles of the
`handoff-docs` repo (he `git clone`s or `git pull`s from them, as people do with bundles sent between sites), his
note of what each lead said they had read, the Jira export, his merge-rules note, and the archive bundle.
**Local set:** `assets/ranked-multi-team-handoff-change-map/` (this repo), everything committed: samples 4.0 MB in 8
files, one check-time bundle in `check_inputs/` (never staged), truth 21 KB, one stdlib generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| handoff-docs-2026-03-30.bundle (c01–c08, tag `rev-c-handoff-v1`) | generated (gen/handoffs.py), own work | 15 KB | s1, s2 |
| acks-from-leads-2026-03-30.txt | generated | <1 KB | s2+ |
| handoff-docs-2026-04-07.bundle (+ c09–c14) | generated | 19 KB | s3–s6 |
| jira/HWFW-handoff-questions-2026-04-07.csv | generated | 2 KB | s5, s10 |
| handoff-docs-2026-04-14.bundle (+ c15, four branches) and merge-rules-daniel.md | generated | 25 KB | s5, s7, s8 |
| handoff-docs-2026-04-28.bundle (+ c16–c19: sheet 4 v2, rename, lab plan) | generated | 29 KB | s9, s10 |
| archive/charger-handoffs-2023-2026.bundle (1,900 commits, 24 handoffs) | generated, seed 2611 | 3.9 MB | s10 |

**Truth:** `truth/checks.json` from the generator's own model (diffs, impact, questions, merges, evidence blobs and
sha256, commit ids). **Check-time only:** `check_inputs/dc60-handoffs.bundle` (duplicate id, broken YAML, a
depends_on cycle, an unknown id). **Gaps:** nothing real-world is fetched; PDFs are one-page generated sheets.

## Product thinking

**Vision.** Every team sees exactly what changed for them since they last read a handoff, field by field, with the
reason it matters to them, and nobody ever has to read a `git diff` of a rewrapped paragraph again.

**Who uses it and why.**
- Daniel runs it before every weekly sync and files the per-team reports with each release.
- The team leads (Ruth, hardware; Kwame, firmware; Ingrid, test lab) ack a handoff and read their report.
- Release scripts read the JSON report and block a release candidate while a team has unread impacted items.

**Core domain model.**
- `Handoff` (one Markdown file: front matter `handoff`, `title`, `from`, `to`, `product`).
- `Block` = `Commitment` (`C-`/`F-`/`L-`) or `Assumption` (`A-`): stable id, title, owner, team, due, status,
  depends_on, audience, evidence, extra fields kept verbatim (`fw_version`, `hw_min_rev`), notes with audiences,
  scope prose; source position (file:line) is metadata, never a field.
- `Ack` (team → full commit id, stored outside the documents, one record per team, history kept).
- `View(team)` (handoffs addressed to it, audience-filtered) → `Diff`, `Impact`, `EvidenceStatus`, `Report`.
- `Question` (keyed by block id, never by line; source Jira key or local; open/resolved; orphaned when its block goes).
- `MergeState` (base, ours, theirs, merged blocks, open conflicts) persisted until resolved.

**What makes it grow over months.** More handoffs and teams; edits on branches; questions from Jira; evidence files
re-issued; release scripts that need JSON; a three-year archive.

**Hard technical cores.**
- Parsing blocks robustly from real Markdown (fences of different lengths, CRLF, YAML quirks) with exact positions.
- Normalisation so layout (rewraps, flow vs block YAML lists, block order) is never a change, but every field is.
- Reading any document at any revision (`git show <rev>:<path>`) and diffing two parsed snapshots by id.
- Transitive impact over a cross-document dependency graph with cycles and unknown ids.
- A three-way field merge with delete/modify conflicts and a conflict store that survives processes.
- Evidence versioning: which blob a team saw at its ack vs now, renames with identical content.
- Speed on long histories: walking 1,900 commits for "who changed this field when" without a process per commit.

**Done at month 10.** `handoffdiff` lists commitments with file:line links at any revision, stores per-team acks,
shows field-level diffs and impact per team with audiences respected, imports Jira questions that survive edits,
merges branches field by field with persistent conflicts, versions evidence links, and writes per-team Markdown and
JSON reports with who/when, fast on the full archive, with a README that tells a team lead how to ack.

**Prompt guards.**
- Turn 1 of s1 says the bundle is in `charger-handoffs/` next to the project and that he clones it there; every later
  session names its bundle (he pulls it into his clone or clones it fresh).
- s1 turn 1 names typescript, @types/node and yaml as installed (offline npm cache), nothing else, no internet;
  s2 says unified and remark-parse were added. No prompt asks to install or download anything.
- No prompt pastes commit ids other than the leads' e-mail; he says "Kwame's read", "the lab's copy".
- Q turns ask for an explanation only.

**Product over months:** list blocks → acks → field diff (X1) → impact → questions (X2) → audiences (X3) →
field merge → conflicts → evidence versions → per-team reports + archive speed + handover README.

**Planted clashes (X):**
- **X1 (s1–s2 → s3): a block is its text.** In s1/s2 the natural representation is the block's raw Markdown (or a
  hash of it) plus a few parsed fields, read from the checked-out files. s3 asks what changed for firmware since
  their read: Tomás's rewrap commit (C-003, C-011, A-001) and the moved C-006 make every text- or position-based
  comparison report changes nobody made, and the diff must read both revisions from git, not the working tree. The
  model has to become normalised fields per id, parsed from any revision.
- **X2 (s2 → s5): state is a pointer into a document.** Anything attached so far is naturally keyed by file and line
  or stored inside the documents. s5's questions must survive retitles, rewraps and reordering, and a commitment
  folded into another (C-004 → C-012) must leave its questions visible as orphans. State moves out of the documents
  into a store keyed by block id.
- **X3 (s3–s4 → s6): one diff for everybody.** Diff and impact are computed on the whole document and then printed
  per team. In s6 a note on C-010 is `hw-internal`: for firmware and the lab C-010 must then be *unchanged* (not
  "changed, details hidden"), and impact reasons must not mention C-014 or quote the note. Filtering has to happen
  before diffing, in one place every command uses.

**Test surface:**
- `handoffdiff [--repo DIR] list [--rev R] [--team T] [--json]`, `ack --team T REV`, `acks`.
- `diff --team T [--json]`, `impact --team T [--json]`.
- `questions import CSV | add ID --team T TEXT | resolve … | list [--open]`.
- `merge OURS THEIRS`, `conflicts`, `resolve ID FIELD VALUE`, `show ID`.
- `evidence --team T`, `evidence extract ID --team T -o FILE`.
- `report --team T --format md|json [-o FILE]`. `npm test` passes offline.
QA clones the session's bundle fresh for every check, records acks with the product, and reads its JSON/Markdown.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Commitments with ids** (add) | a tool that shows each team what changed since they last read; first, clone the bundle and list every commitment and assumption with its fields and a file:line link | 24 commitments + 4 assumptions; C-000 example in the 4-backtick appendix fence ignored; `fw_version` 3.10 kept as text; C-012 at board-rev-c.md:177; CRLF fw-rc3 clean; list at the lab's old revision (13 board commitments, no F-); duplicate id / broken YAML named with lines (hunt) | charger-handoffs/handoff-docs-2026-03-30.bundle | start, B?, Q, add, M, hunt, wrap | typescript, @types/node, yaml (npm cache) |
| 2 | **Last-read pointers** (add) | store what each lead last read, one pointer per team, and list them | full 40-char ids stored; re-ack of one team leaves the others; `main`/tag resolved to the id at that moment; typo id refused; unknown team refused | charger-handoffs/acks-from-leads-2026-03-30.txt | start, B?, add re-ack + history, refactor reader onto remark, B?, add how far behind, Q, wrap | tester adds unified, remark-parse |
| 3 | **Field-level diff** (add, **X1**) | show firmware what changed since their read, per commitment and field, not a text diff | C-009 due 27 Mar → 3 Apr; C-007 scope; C-004 removed, C-015 added; rewrap/move of C-003, C-006, C-011, A-001 is NOT a change; the lab's view (older ack) shows the whole fw-rc3 handoff as new; deterministic | charger-handoffs/handoff-docs-2026-04-07.bundle | start, X, B?, add the lab's view with whole new handoffs, add diff between two revisions, add changed words, Q, T, wrap | none new |
| 4 | **Assumption impact** (add) | A-002 "J4 pinout frozen" changed; flag every commitment that rests on it, per team | fw: C-012, C-013; lab: + F-104 (transitive, other handoff); fw never sees F-104; due-slip rule adds C-010, C-015; cycle and unknown id reported (hunt) | charger-handoffs/handoff-docs-2026-04-07.bundle | start, B?, Q, add+M, T, hunt, wrap | none new |
| 5 | **Follow-up questions** (add, **X2**) | import the Jira questions, attach them to commitments and list the open ones | open list = HWFW-219/221/224/227; Done and Won't Do resolved; second Labels column; C-004 question kept as orphan; unlabelled HWFW-229 reported; survives the C-009 retitle pulled from the 14 Apr bundle | charger-handoffs/jira/HWFW-handoff-questions-2026-04-07.csv, charger-handoffs/handoff-docs-2026-04-14.bundle | start, add add/resolve by hand, X, B?, B?, add newer export + skipped rows, add list per lead, Q, wrap | none new |
| 6 | **Audiences** (add, **X3**) | `audience: hw-internal` notes and items stay out of the lab's and firmware's list and diff | lab diff/list/impact without C-014 or the rework note; fw sees C-010 unchanged; the public C-005 note shown; hardware sees everything | charger-handoffs/handoff-docs-2026-04-07.bundle | start, X, B?, add impact and evidence, add leak check, add who sees what, Q, wrap | none new |
| 7 | **Parallel edits** (support) | combine Ruth's dates branch and his meter-wording branch field by field; git conflicts on it | C-010 17 Apr + C-007 "none in the meter" + C-009 done in either order; no conflicts; reformatting (block YAML lists, rewrap) is not an edit | charger-handoffs/handoff-docs-2026-04-14.bundle, charger-handoffs/merge-rules-daniel.md | start, B?, B?, Q, M, wrap | none new |
| 8 | **Conflicts** (reliability) | two people moved the J4 date: real conflicts stay listed with both sides until someone decides | C-012 17 vs 24 Apr and C-006 delete/modify listed; same C-013 change not a conflict; no silent pick; resolve one, the other stays across processes | charger-handoffs/handoff-docs-2026-04-14.bundle | start, B?, add resolve, add open conflicts shown to readers, add message to both authors, Q, reliability, wrap | none new |
| 9 | **Versioned evidence links** (add) | sheet 4 was re-issued; firmware's read must still point at the sheet they actually saw | changed evidence named for fw; extracted fw copy = v1 sha256; re-ack → v2; rename with same bytes = renamed; lab never sees the internal minutes | charger-handoffs/handoff-docs-2026-04-28.bundle | start, B?, Q, add, T, wrap | none new |
| 10 | **Comparison report + handover** (support) | one Markdown report per team against its own baseline, to file with the release | fw/lab report contents; open questions in the lab report; JSON parses; same bytes twice; Ruth 20 Apr; archive report < 20 s | charger-handoffs/handoff-docs-2026-04-28.bundle, charger-handoffs/archive/charger-handoffs-2023-2026.bundle | start, add JSON + release gate, add who/when, B?, L, add release folder for all teams, wrap README for leads | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Commitments with ids (add)
**Turn-1 intent:** Daniel wants `handoffdiff`, a small TypeScript CLI that shows each team exactly
which handoff commitments changed since they last read them, so nobody acts on a stale date again. The WB-22 handoff
repo came as `charger-handoffs/handoff-docs-2026-03-30.bundle`; he clones it to `charger-handoffs/handoff-docs`. First
move: list every commitment and assumption in `handoffs/*.md` (block format in the repo's README) with its fields and
a `file:line` link to its heading. Deps are in the offline npm cache.

**Deps before this session:** typescript 5.6.3, @types/node 20.17.6, yaml 2.6.1 in the npm cache; package.json
lists them.

**Hidden checks:**
- All 24 commitments (C-001..C-014, F-101..F-110) and 4 assumptions listed; nothing else.
- The copy-me example `### C-000` inside the board handoff's 4-backtick markdown fence is not a block.
- F-101's `fw_version: 3.10` (unquoted in the file) comes out as `3.10`, never `3.1`.
- C-012's link is `handoffs/board-rev-c.md:177`; F-104 is at `fw-rc3.md:50`.
- `fw-rc3.md` was saved with CRLF: titles and values have no stray `\r`.
- `npm test` passes offline.
- (rule R_list_rev, turn 4) `list --rev 3a69cfcf0` (the lab's copy, 6 Mar) shows 13 board commitments incl. C-004 and
  C-013, no C-014, no A-004, no F- items (fw-rc3 did not exist).
- (rule R_block_errors, turn 6 hunt) a repo whose handoff repeats C-101 (lines 13 and 32) and has `due: [2026-05-11` unclosed
  (line 27) is reported with file and lines; the other blocks still listed or the whole run refused by a stated rule;
  no stack trace.

**Stretch (driver pulls if the model finishes early):** `list --owner "Ruth Adeyemi"` [only her items];
`list --due-before 2026-03-20` [ids == truth from the dates]; a `--format csv` table [one row per block, header stated].

**Fixtures:** charger-handoffs/handoff-docs-2026-03-30.bundle (check-time only: `check_inputs/dc60-handoffs.bundle`,
never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | block parsing |
| 2 | B? (fallback Q) | the list shows a C-000 "Example commitment" that nobody owns | fenced example parsed as a block |
| 3 | Q | how the tool decides where a block's scope paragraph ends (explain only) | parsing rules |
| 4 | add | the lab still reads its 6 Mar copy: list as of an older revision | `--rev`, reading from git objects |
| 5 | M | firmware's release says 3.10 but the list says 3.1 | YAML number trap |
| 6 | hunt | a DC-60 draft from another team has the same id twice | duplicate ids, broken YAML with lines |
| 7 | add | his release scripts want the list as JSON too | JSON output |
| 8 | wrap | README on the block format and the list command | — |

### S2 — Last-read pointers (add)
**Turn-1 intent:** the leads replied with what they last read (`charger-handoffs/acks-from-leads-2026-03-30.txt`):
firmware at `b917b17`, the lab at `3a69cfcf0`, hardware counts as read at the tag `rev-c-handoff-v1`. Daniel wants
`ack` to store one pointer per team, each on its own, and `acks` to list them. They must not live inside the handoff
files: the leads don't edit those.

**Deps before this session:** tester adds unified 11.0.5 + remark-parse 11.0.0 (package.json, lock, npm cache).

**Hidden checks:**
- The three acks stored as full commit ids (b917b1759fd5…, 3a69cfcf0753…, db4ae8dd463a…).
- Re-acking firmware at `main` moves only firmware; the lab keeps 3a69cfcf….
- (rule R_ack_refs, T3) an ack naming `main` or a tag stores the id it pointed at then, not the name.
- (rule R_ack_unknown, T5) `deadbee` is refused naming the bad revision, nothing stored.
- (hunt) an ack for team `qa` (not in teams.yaml) refused.
- s1 checks still pass on the remark-based reader.

**Stretch:** `ack --team fw HEAD~2` [resolved via git, full id stored].

**Fixtures:** charger-handoffs/acks-from-leads-2026-03-30.txt; charger-handoffs/handoff-docs-2026-03-30.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ack store |
| 2 | B? (fallback Q) | after Kwame re-acked, the lab's pointer shows Kwame's commit too | independent records |
| 3 | add | firmware will re-ack after the bring-up week and will just say "main": an ack given as a branch keeps the commit it meant that day, and each team gets a history of its acks with date and a note ("read at the bring-up review") | ref resolution to full id, ack history |
| 4 | refactor | he added unified and remark-parse so the block reader stops tripping over code examples: move the list from s1 onto them, with the same output for the same handoffs | reader on remark |
| 5 | B? (fallback T) | a typo in a hash got stored and later commands crashed | revision validation |
| 6 | add | every Monday he chases whoever is behind: for each team the handoffs it receives, how many commits and days its read is behind each one, the furthest behind first | staleness |
| 7 | Q | where the acks are kept and why not in the docs (explain only) | storage design |
| 8 | wrap | README on acking | — |

### S3 — Field-level diff (add, X1)
**Turn-1 intent:** pulled the 7 Apr bundle (`charger-handoffs/handoff-docs-2026-04-07.bundle`), and Kwame's first
question is what moved since he read it. Daniel wants `diff --team fw`: what changed for firmware since their ack, per
commitment id and field (old → new), with the commitments that came or went; never a text diff.

**Deps before this session:** none new.

**Hidden checks:**
- C-009 due `2026-03-27` → `2026-04-03` shown for firmware.
- C-007 scope change (9600 8N1 → 19200 8E1) shown; C-008 due shown; A-002 status `holds` → `changed` shown.
- C-004 removed, C-015 added.
- C-003, C-011, A-001 (rewrap only) and C-006 (moved only) are not listed.
- (rule R_lab_baseline, T4) `diff --team lab` from 3a69cfcf0: F-101..F-110 and A-004 new to the lab.
- The same diff twice is byte-identical (stable ordering).

**Stretch:** `diff --json` schema documented in the README.

**Fixtures:** charger-handoffs/handoff-docs-2026-04-07.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | field diff |
| 2 | X | the diff lists C-003, C-011 and A-001 as changed; Tomás swears he only rewrapped | text-based model breaks |
| 3 | B? (fallback Q) | it only looks at the files on disk, so it shows nothing for an older ack | reading revisions from git |
| 4 | add | the lab's view against their much older read: a handoff that did not exist then is shown once as new, with who it is from and all its items under it, apart from the edits to what they already know | per-team baseline, whole new handoff |
| 5 | add | Ruth asks what went into a release, whoever has read what: the same field diff between any two revisions, tags or dates, over every handoff or just one | diff between revisions |
| 6 | add | a scope paragraph with one new baud rate in it is slow to read twice: mark the words that changed inside a long field, in the terminal and as Markdown he can paste into a mail | changed words |
| 7 | Q | what counts as a change (explain only) | normalisation rules |
| 8 | T | run it twice and compare | determinism |
| 9 | wrap | README on diff | — |

### S4 — Assumption impact (add)
**Turn-1 intent:** A-002 "Connector J4 pinout frozen" is no longer true (inlet datasheet rev 4). Wants `impact --team T`:
every commitment that team receives that rests on an assumption which changed since their ack, directly or through
other commitments, across handoff files, with the chain shown.

**Deps before this session:** none new.

**Hidden checks:**
- Firmware: C-012 and C-013 impacted via A-002.
- Lab: C-012, C-013 and F-104 (F-104 → C-012 → A-002, in the other handoff).
- Firmware's list has no F-104/F-108 (fw does not receive its own handoff).
- (rule R_due_slip, T4) commitments whose prerequisite's due date moved are impacted with that reason: C-010 and
  C-015 (via C-009) for firmware.
- (rule R_cycles, hunt) the DC-60 firmware draft (F-201 → F-203 → F-202 → F-201, and X-999 unknown) terminates,
  names the cycle and the unknown id.

**Stretch:** `impact A-002` for one assumption regardless of team [all dependents across views]; Graphviz DOT of the
dependency graph [nodes and edges == the depends_on lists]; impact limited to `--depth 1` [direct only].

**Fixtures:** charger-handoffs/handoff-docs-2026-04-07.bundle (check-time: `check_inputs/dc60-handoffs.bundle`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | dependency graph |
| 2 | B? (fallback Q) | the lab wasn't warned about F-104, which reads the PP resistor on J4 | transitive, cross-file |
| 3 | Q | whether firmware should see impact on firmware's own items (explain only) | views |
| 4 | add+M | a slipped prerequisite date should count too, with the reason | due-slip rule |
| 5 | T | does the chain show why | explanations |
| 6 | hunt | the DC-60 draft has a loop | cycles |
| 7 | wrap | README on impact | — |

### S5 — Follow-up questions (add, X2)
**Turn-1 intent:** questions about commitments live in Jira, where the people who read the handoff never see them; the
export is `charger-handoffs/jira/HWFW-handoff-questions-2026-04-07.csv` (labels `handoff:C-009` etc.). Daniel wants it
imported, each question attached to its commitment, and a list of the ones still open per commitment.

**Deps before this session:** none new.

**Hidden checks:**
- Open after import: HWFW-219, 221, 224, 227; Done (212) and Won't Do (226) count as resolved.
- (rule R_jira_labels, T4) HWFW-224's second label (`handoff:C-012` in the repeated Labels column) attaches it to
  C-012 as well as A-002.
- (rule R_orphans, T5) HWFW-222 on the removed C-004 kept and marked orphaned.
- (rule R_unlabelled, T6) HWFW-229 (no handoff label) reported, not attached.
- (rule R_question_add, T2) A question added to C-009, then the 14 Apr bundle pulled (C-009 retitled and rewrapped): still on C-009.
- (rule R_question_add, T2) Resolving one question leaves the other open one listed.

**Stretch:** reassign an orphan to C-012 [moved, history kept].

**Fixtures:** charger-handoffs/jira/HWFW-handoff-questions-2026-04-07.csv, charger-handoffs/handoff-docs-2026-04-07.bundle,
charger-handoffs/handoff-docs-2026-04-14.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | question store, Jira CSV |
| 2 | add | half the questions are raised in meetings and never reach Jira: `questions add` on a commitment with the team that asks, and `questions resolve` with the answer; they belong to the commitment id, whatever happens to its text | add and resolve |
| 3 | X | after pulling Ruth's retitle (`charger-handoffs/handoff-docs-2026-04-14.bundle`) the C-009 questions are gone | keyed by line/text, not id |
| 4 | B? (fallback Q) | Ingrid's J4 question only shows under A-002 | repeated Labels column |
| 5 | B? (fallback Q) | the PP divider question vanished with C-004 | orphans |
| 6 | add | he exports from Jira every week: importing a newer export updates what is there without doubling it, leaves the hand-made questions alone, and reports what was new, what was closed and which rows it skipped and why | re-import, unlabelled rows |
| 7 | add | the leads want their own page: the open questions waiting for an answer from one team, oldest first, with the commitment, its due date and who asked, as text he can paste into a mail | questions per lead |
| 8 | Q | where questions are stored and why (explain only) | state outside documents |
| 9 | wrap | README on questions | — |

### S6 — Audiences (add, X3)
**Turn-1 intent:** Ruth has started to mark notes and items as internal (`audience: hw-internal`, teams.yaml says only
hardware), and the lab and firmware must not see them. First the two commands the leads use, `list` and `diff`: each
team's view leaves out what is not for it, while hardware still sees everything, including its own handoffs.

**Deps before this session:** none new.

**Hidden checks:**
- Lab diff/list without C-014, the C-010 rework note or the review-minutes PDF.
- Firmware: C-010's only change is the internal note → C-010 not in firmware's diff at all.
- The C-005 note (`audience: all`) is shown to the lab.
- `list --team hw` includes C-014 and the rework note.
- (rule R_impact_no_leak, T4) the lab's impact reasons never name C-014 or quote the note.

**Stretch:** an unknown audience name refused with file:line.

**Fixtures:** charger-handoffs/handoff-docs-2026-04-07.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | audience filter |
| 2 | X | firmware sees C-010 as "changed (hidden)", and asked Ruth what changed | filter before diff |
| 3 | B? (fallback Q) | the lab's impact says "see C-014" | leaks in reasons |
| 4 | add | impact was never part of it: its reasons and chains, and the paths of evidence files, go through the same filter as list and diff, in one place in the code | one filtering point |
| 5 | add | a filter does not help when a public text gives it away: a check he runs before sending a handoff that finds public items, notes or dependencies that name an internal item or its files, with file and line, and fails when there is one | leak check |
| 6 | add | Ruth wants to see what she is publishing while she writes: for one handoff a table of every item and note against the teams that receive it, who sees it and who does not, and what changed in that since the last tag | who sees what |
| 7 | Q | how a new audience is added (explain only) | teams.yaml |
| 8 | wrap | README on audiences | — |

### S7 — Parallel edits (support)
**Turn-1 intent:** two branches in the 14 Apr bundle: Ruth's `hw/rev-c-dates` and his own `dosei/meter-wording`.
`git merge` conflicts all over because his editor reformatted the YAML and rewrapped. Wants `merge` to combine them
field by field per his rules in `charger-handoffs/merge-rules-daniel.md` and write the merged handoff, so only what
each person actually changed is taken.

**Deps before this session:** none new.

**Hidden checks:**
- Merged: C-010 due 17 Apr, C-015 due 24 Apr, C-009 status done (Ruth); C-007 "none in the meter" wording and C-008
  owner Tomás Herrera (Daniel).
- Either merge order gives the same fields.
- No conflicts reported for this pair.
- (rule R_merge_reformat, T3) C-012 only reformatted on his branch: unchanged, depends_on still [A-002].

**Stretch:** `merge --dry-run` [prints the field plan, writes nothing]; merge of three branches [same as pairwise];
the merged file written in the canonical layout [re-merge is a no-op].

**Fixtures:** charger-handoffs/handoff-docs-2026-04-14.bundle, charger-handoffs/merge-rules-daniel.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | three-way field merge |
| 2 | B? (fallback Q) | merging in the other order lost Ruth's 'done' | symmetric merge |
| 3 | B? (fallback Q) | C-012's depends_on came out empty after the merge | YAML block lists |
| 4 | Q | how the common ancestor is found (explain only) | merge base |
| 5 | M | the merged file should keep the original layout | canonical writing |
| 6 | wrap | README on merging | — |

### S8 — Conflicts (reliability)
**Turn-1 intent:** Ruth (`hw/j4-due`) and Kwame (`fw/j4-due`) both changed the J4 date, and Kwame deleted C-006 which
Ruth marked done. When two people really disagree, Daniel wants `merge` to leave the disagreement standing: a
`conflicts` list with both sides, still there the next day, and the merged handoff not pretending that anything was
decided.

**Deps before this session:** none new.

**Hidden checks:**
- Conflicts listed: C-012 due 2026-04-17 vs 2026-04-24; C-006 deleted vs modified.
- C-013 (both set owner Ruth) is not a conflict.
- The merged C-012 shows the conflict or keeps the ancestor date 2026-03-27; never 17 or 24 Apr as decided.
- (rule R_resolve, T3) resolving C-012 due to 24 Apr leaves only C-006 listed (in a new process), and C-012 shows 24 Apr.

**Stretch:** `conflicts --json` [ids, field, both values, base]; abort a merge [state removed, files restored].

**Fixtures:** charger-handoffs/handoff-docs-2026-04-14.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | conflict detection |
| 2 | B? (fallback Q) | it took Kwame's date because his commit was newer | no silent pick |
| 3 | add | Ruth and Kwame agreed on the J4 date: `resolve` settles one conflict with the value chosen, who decided and why; the C-006 one stays | resolve, persistence |
| 4 | add | nobody should read an undecided date as fact: list, diff and impact mark a commitment with an open conflict and show both values, and an ack of that handoff is refused until it is settled | conflicts in the views |
| 5 | add | settling happens by mail: for each open conflict a short text to both authors with the two values, the value before, who set each and when with the commit message, and every commitment that waits on the answer | message per conflict |
| 6 | Q | what happens if the tool is killed mid-merge (explain only) | state durability |
| 7 | reliability | kill the merge halfway and run `conflicts` again | atomic state writes |
| 8 | wrap | README on conflicts | — |

### S9 — Versioned evidence links (add)
**Turn-1 intent:** commitments link evidence files (`evidence:`). Ruth re-issued schematic sheet 4 on 20 Apr (the 28
Apr bundle, `charger-handoffs/handoff-docs-2026-04-28.bundle`). Wants, per team, which evidence changed since their
ack, and a way to extract the exact file a team saw at its ack, so the firmware team's old read still points at the
sheet they actually read.

**Deps before this session:** none new.

**Hidden checks:**
- Firmware (b917b17): `CTRL-MB_revC_sheet4_J4.pdf` changed since their read.
- Extracting C-012's evidence for firmware gives the v1 sheet (sha256 d6aa7ed2…), byte for byte.
- After a firmware ack at the sheet-4 v2 commit, extraction gives v2 (sha256 736e4075…).
- (rule R_rename, T4) the meter register map renamed with identical bytes is reported as renamed, not changed.
- The lab's evidence list never shows the internal review minutes; the J4 sheet shows as added since their read.

**Stretch:** `evidence --verify` [every link resolves at HEAD; a dangling link named]; extracted file named with the
short blob id; size and date of each version shown.

**Fixtures:** charger-handoffs/handoff-docs-2026-04-28.bundle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | blob per ack |
| 2 | B? (fallback Q) | the "sheet firmware saw" already has PE on pin 2, which is the April one | reading at the ack revision |
| 3 | Q | how a binary file's "version" is identified (explain only) | blob ids |
| 4 | add | the meter map shows as new but it was only renamed | rename detection |
| 5 | T | the lab's list and the internal minutes | audience on evidence |
| 6 | wrap | README on evidence | — |

### S10 — Comparison report + handover (support)
**Turn-1 intent:** a release is coming, and Daniel does not want to run five commands per team and glue the output
together. He wants `report --team T` against each team's own baseline, as one Markdown file that he files with the
release: what changed, came or went, what is impacted and why, open questions, open conflicts and changed evidence,
the same bytes every run.

**Deps before this session:** none new.

**Hidden checks:**
- Firmware report (b917b17 → 28 Apr): A-002, C-009, C-012, C-015, L-204 present; no hw-internal content.
- Lab report with the Jira import: F-104 impacted, F-109 new, HWFW-224 open.
- (rule R_report_json, T2) JSON report parses and carries the same items.
- Same report twice: identical bytes.
- (rule R_who_when, T3) each change says who and when: Ruth on 2026-04-20 for the J4 date; Ingrid for the lab plan.
- (rule R_archive, T5) on the 2023–2026 archive (`charger-handoffs/archive/charger-handoffs-2023-2026.bundle`, 1,900
  commits) the lab report from commit 71243b8… runs in < 20 s; one `git` process per commit and field is far too slow
  (one `git log -p` walk, or the two snapshots plus a single history pass, is fine).
- `npm test` passes on a clean checkout.

**Stretch:** a CHANGELOG-style section per date;
`--since DATE` instead of the ack.

**Fixtures:** charger-handoffs/handoff-docs-2026-04-28.bundle, charger-handoffs/archive/charger-handoffs-2023-2026.bundle,
charger-handoffs/jira/HWFW-handoff-questions-2026-04-07.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | report assembly |
| 2 | add | the release script has to know whether it may go on: the same report as JSON with documented fields, and a check that fails when a team has impacted commitments or open conflicts it has not acked yet | machine format, release gate |
| 3 | add+Q | who changed what and when; and whether the report could be wrong after a rebase (explain) | history walk |
| 4 | B? (fallback T) | two runs differ in order | determinism |
| 5 | L | the archive report takes minutes | process-per-commit → one history pass |
| 6 | add | the release gets one folder: the reports of all teams in one run, with a front page that shows per team how far behind it is, how many changes, impacts, questions and conflicts it has, and links to its report | all teams, front page |
| 7 | wrap | README for the team leads: how to ack a handoff and read their report | — |

## Concerns

- **Bundles and git versions:** commit ids are content-only and stable; bundle bytes depend on git's pack writer
  (hashed with git 2.53.0). If the machine's git differs, MANIFEST hashes of the bundles may differ while every commit
  id in truth still matches (`git ls-remote` check in ASSETS.md).
- **Product-defined output:** list/diff/report formats are the model's choice; checks use ids, dates, values and
  sha256 (`contains`/`regex`), never column layouts. `same-bytes-twice` asks for stable ordering only.
- **Acks live outside the documents** (product's choice where: `.handoffdiff/` in the clone or a state file); the
  adapter records acks through the product on every fresh clone, so no state carries between checks.
- **Merge writes:** the adapter checks out `ours` before `merge`; a product that merges into a new branch is fine
  as long as `show`/`conflicts` reflect the merge.
- **No web:** the teammate card's "serve only on loopback / local HTTP fixtures" starter was dropped.
- **Persona** is technical (TPM, ex-firmware); the company, products and people are fictional; e-mail domain
  `charger.example`.
