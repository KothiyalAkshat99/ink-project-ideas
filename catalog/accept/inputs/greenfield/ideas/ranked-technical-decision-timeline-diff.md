# adrtrail — architecture decision records, the assumptions they rest on, and when one stopped holding, from git history (Go 1.23, cobra + yaml.v3 from s1, goldmark s3, bbolt s9, system git, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal, reworked there from vague "deck versions" into ADRs in a
repo with linked evidence) · **Domain:** software architecture governance / git tooling · **Depth:** 3/5 · **Card id:**
`ranked-technical-decision-timeline-diff` (product name adrtrail)

**Persona:** Adebayo Ogunleye, 41, staff engineer and platform lead at a payments company in Lagos (company, people and
repositories fictional). The platform repo has 80 ADRs since 2019, Nygard-style until 2022 and MADR since 2023; half of
them say things like "Postgres handles our write load (see bench-2021)". After a near-outage the CTO asked which
decisions still rest on that 2021 benchmark. He writes Go every day, runs the architecture guild, and likes boring
tools that live in the repo and run in CI.

**Why not an existing tool:** adr-tools and log4brains create and render ADRs; none of them track assumptions by id,
follow evidence through git history (moves, re-runs, branches) or answer "what rests on A-12".

## Stack

**Language / toolchain:** Go 1.23, module `adrtrail` with `cmd/adrtrail`, `go test`. Git history through the system
`git` binary (log, show, cat-file, for-each-ref). Offline module cache (`gomodcache/`, GOPROXY=off, GOSUMDB=off).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| cobra 1.8.1 (+ pflag, mousetrap) (Apache-2.0 / BSD-3-Clause) | CLI commands | module cache | s1 |
| gopkg.in/yaml.v3 3.0.1 (MIT / Apache-2.0) | MADR front matter | module cache | s1 |
| goldmark 1.7.8 (MIT) | Markdown AST for ADR sections (fenced blocks) | module cache | s3 |
| bbolt 1.3.11 (+ golang.org/x/sys) (MIT / BSD-3-Clause) | the index for the monorepo | module cache | s9 |

**Kept hand-written (the measurable core):** ADR discovery and both templates, assumption / to-verify parsing,
link resolution, the normalisation rule, status history from commits, chains and the in-force rule, the impact
closure, branch comparison, rename following, as-of resolution, the index and its incremental update, the export.

**Size:** module cache ≈ 25 MB, binary ≈ 15 MB, clones ≈ 60 MB (gitignored); fixtures 0.4 MB committed + 9.1 MB
regenerated (monorepo bundle).

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go 1.23 on jade; four small modules from a local cache, CGO off |
| Run offline | PASS | git bundles cloned locally; text / JSON / Markdown out |
| Assets obtainable | PASS | both repositories generated as git fast-import streams with fixed dates, so commit ids are stable; 9 MB monorepo bundle regenerated in seconds |
| Testable objectively | PASS | every rule is stated in an ask; truth from the generator's model, cross-checked against git (log, show, rev-parse); commit ids, blob ids and dates checked exactly |
| Size | PASS | 0.4 MB committed, 9.1 MB regenerated |
| Growth | PASS | list → links → revisions → chains → impact → branches → open items → time travel → scale → export |

## Assets

**Where the persona keeps it:** `repos/` (git bundles of his repositories) and `notes/`. **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-technical-decision-timeline-diff/`. **Placement:** `samples/<dir>/<file>`
copied into the project as `<dir>/<file>` before the session that names it; the monorepo bundle is regenerated with
`python3 -I gen/build_all.py` first (not committed). **QA measurer (never staged):** `check_inputs/logcheck.py`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `repos/platform.bundle` (705 commits on main + two branches; 80 ADRs; evidence in bench/, incidents/, loadtests/) | generated (seed 1031), CC0 | 0.3 MB | s1+ |
| `notes/cto-question.txt` | hand-written | 1 KB | s1 |
| `repos/monorepo.bundle` (1,400 ADRs, 20,000 commits) | generated (seed 1400), not committed | 9.1 MB | s9 |
| truth `truth/adrtrail.json` | generator + git | 19 KB | hidden checks |

## Product thinking

**Vision.** Any engineer can ask "what rests on this?" and "what did we believe then?" of the decision log, and get an
answer pinned to commits that holds up in a post-mortem.

**Who uses it and why.** Adebayo runs impact queries when evidence changes; the guild reviews open to-verify items
monthly; CI fails on broken evidence links; the CTO gets the exported decision log.

**Core domain model.** `ADR` (id, file, format, title, status, date, depends, supersedes / superseded by, sections),
`Assumption` (id, text, needs, evidence links), `VerifyItem` (id, done, link), `Revision` (commit, date, ADR snapshot),
`StatusChange` (commit, date, from, to, subject), `Mark` (assumption, contradicted by, when), `Index` (per-commit ADR
snapshots and edges).

**Hard technical cores.** Two templates (and CRLF) parsed through a Markdown AST; link resolution (relative, root,
anchors); reading history efficiently through git plumbing; a stated normalisation rule; chains whose head was
withdrawn; transitive closure over two edge types; remote-tracking branches; rename following; resolving files at a
past commit; an index that stays equal to the full scan and updates incrementally.

**Done at month 10.** CI runs `adrtrail links --broken` on every pull request; the guild's monthly review uses `open`;
two post-mortems cite `adrtrail impact` output; the CTO's decision log is regenerated each quarter.

**Session-killer guards.** Turn 1 of every session: the bundles are in `repos/` (clone them anywhere); modules only
from the local cache; git through the binary. Every rule is stated where it first appears: ADR files are
`docs/adr/NNNN-*.md` on main (templates and READMEs are not ADRs); status and date from the Status section / Date line
or the MADR front matter; assumptions are `A-n` items of the Assumptions section, 'needs A-n' inside an item is a
dependency; links outside docs/adr/ are evidence (relative to the ADR, `/` = repo root, `#anchor` ignored); the
normalisation rule (s3); status dates are commit dates; in-force rule (s4); impact counts only Assumptions items and
Depends on / depends-on (s5); as-of a date = the last commit on or before that day; pins are `COMMIT:PATH` with the
commit of the ADR's current revision. Prompts quote what Adebayo sees (the CTO's mail, a guild comment), never truth.

**Planted clashes (X):**
- **X1 (s1 → s3): a line splitter vs real Markdown.** A fenced example containing '## Assumptions' in one revision
  breaks the quick parser; s3 moves to goldmark and keeps the old one behind a flag.
- **X2 (s2 → s7/s8): HEAD vs history.** s2 calls moved files broken; s7 must follow the renames and s8 must read
  files as they were, including a benchmark re-run in place.
- **X3 (s3 → s10): two parsers vs one.** The regex parser kept in s3 is removed in s10 with a clean refusal, and the
  tests that used it go too.

**Test surface:** `adrtrail list [--parser regex]`, `links [--broken]`, `diff ADR [--from REV --to REV]`, `chain ADR`,
`chains`, `history ADR`, `mark A-n --contradicted-by FILE`, `impact A-n [--no-index]`, `branches ADR`, `open`,
`show ADR --as-of DATE|COMMIT`, `index [--stats]`, `export --out DIR`, each with `--repo DIR` (GUESSES until built);
`go test ./...`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the ADRs** (add, X1) | list id, status, date, title, assumptions | 0031 accepted 2021-11-08 A-12/13/19; 0044 deprecated; CRLF 0009; no templates | `repos/platform.bundle`, `notes/cto-question.txt` | B CRLF, counts, format | cobra, yaml.v3 |
| 2 | **Evidence links** (add, X2) | resolve and flag broken | 0018 typo, 0035 and 0064 moved, 0064 deleted; anchors and / ok | no new files | B root links, links to a path, count, B anchors | none new |
| 3 | **Assumptions across revisions** (add, X1, X3) | reworded vs changed | 4 revisions; A-12 reworded; A-13 changed; A-19 added; A-14 removed; no A-99 | no new files | B fence, --parser regex, range | goldmark |
| 4 | **Supersession** (add) | git-dated status history; later turns: supersession chains and the decision in force | 0005→0027→0044; 0027 in force; 0044 dates; 0005 superseded 2021-09-13 | no new files | B Date line, add chains and in force, subjects | none new |
| 5 | **What depends on what** (add) | mark A-12, impact | 6 ADRs, A-31, A-57; not 0076 | no new files | B prose, paths, list marks | none new |
| 6 | **Same ADR, two branches** (support) | branch variants of 0077 | both branches and choices; main proposed; no leak | no new files | B origin/*, assumptions, base | none new |
| 7 | **Open questions** (add, X2) | to-verify across renames | V-3, V-7 moved; V-9 deleted; V-4/V-8 ticked; 5 open | no new files | B renames, counts, deletion | none new |
| 8 | **As it was then** (reliability, X2) | ADR-0031 as of 2022-01-17 | 'under 2 s'; A-14; blob 20c6b77a8a (4,200 writes/s) | no new files | B working tree, by commit, Q deleted | none new |
| 9 | **Big repo** (optimise) | index the monorepo | index < 5 min; query < 2 s; A-9 → 37; = full scan; 1,400 | `repos/monorepo.bundle` | B stale index, incremental, stats | bbolt |
| 10 | **Decision log for the CTO** (support, X3) | JSON export with pinned evidence; later turns: Markdown log, drop regex parser, guide | 80 entries; pin 2b7b80e…:bench/…; statuses; same bytes; flag gone | no new files | B HEAD pins, Markdown log, remove regex parser, O tests, guide | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + go tests); merge small neighbours.

### S1 — Read the ADRs (add, X1)
**Turn-1 intent:** after a near-outage the CTO asked Adebayo which architecture decisions still rest on a 2021
benchmark, so he wants a Go CLI, `adrtrail`, that can answer such questions (modules only from `gomodcache/`). It
starts by reading the decisions: his platform repo is `repos/platform.bundle`; clone it and list every ADR on main
under `docs/adr/` (files `NNNN-title.md`; Nygard until 0040, MADR with YAML front matter from 0041): one line per ADR
with id (ADR-NNNN), status, date (Date line or front matter), title and the assumption ids (`A-n` items under `##
Assumptions`).

**Hidden checks:** ADR-0031 accepted 2021-11-08 with A-12, A-13, A-19 (not A-14); ADR-0044 deprecated 2024-04-10;
ADR-0005 superseded by ADR-0027; ADR-0009 (CRLF) parses; ADR-0058 proposed; no template / branch content;
(R_status_counts) 74 accepted; (R_format) Nygard / MADR per ADR.

**Fixtures:** `repos/platform.bundle`, `notes/cto-question.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | two templates |
| 2 | B? (fallback Q) | ADR-0009 has no title | CRLF |
| 3 | add | counts per status | summary |
| 4 | add | template per ADR | format |

### S2 — Evidence links (add, X2)
**Turn-1 intent:** ADRs link to their evidence in bench/, incidents/ and loadtests/, and some of it has been renamed
since. First step: resolve every link that points outside docs/adr/ against the files at HEAD and report the broken
ones per ADR (`--broken` shows only those).

**Hidden checks:** ADR-0018 bench/2020-09-fx-cache.json; ADR-0035 loadtests/2022-q3.csv; ADR-0064 restore drill and
restore timing; no false alarm on 0052 (root link) or 0076 (anchor); (R_broken_count) 4.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | resolution |
| 2 | B? | /bench links broken | root |
| 3 | add | somebody wants to tidy loadtests/ next week: ask the other way round, `links --to PATH` names every ADR and line that cites a file or anything under a folder, and files in the evidence folders that nobody cites; a count of broken links under the report (R_broken_count) | reverse lookup, summary |
| 4 | B? (fallback add) | anchors broken | fragments |

### S3 — Assumptions across revisions (add, X1, X3)
**Turn-1 intent:** ADR-0031 was edited three times; `diff ADR` shows assumption changes between consecutive revisions
(commit, date): same id and equal after normalising (drop Markdown links, lowercase, non-alphanumerics to spaces,
collapse spaces) = reworded; same id, different = changed premise; plus added / removed. Parse sections from the
goldmark AST.

**Hidden checks:** dates 2021-11-08, 2022-01-17, 2022-06-20, 2024-01-15; A-12 reworded; A-13 changed; A-19 added;
A-14 removed; no A-99; (R_regex_kept) `list --parser regex` works; (R_range) revisions 2→3 only.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | history, rule |
| 2 | B? | phantom A-99 from a fenced block | AST |
| 3 | add | he does not trust the new parser yet: keep the old line splitter as `--parser regex`, and a comparison over all ADRs and their revisions that lists where the two read something different (R_regex_kept) | flag, parser comparison |
| 4 | add | two given revisions | range |

### S4 — Supersession (add)
**Turn-1 intent:** the Date line in an ADR says when somebody typed it, not when the decision changed. `history ADR`
lists each status change of an ADR with the date of the commit that made it, over all its revisions.

**Hidden checks:** (R_chain; rule, turn 3) 0005 → 0027 → 0044; 0027 in force; 0044 proposed 2023-02-06, accepted 2023-02-20, deprecated
2024-04-10; 0005 superseded 2021-09-13; (R_all_chains) `chains`; (R_history_reason) commit subject 'withdraw'.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | status history |
| 2 | B? | Date line used | git dates |
| 3 | add | what is in force today? `chain ADR` follows the 'Superseded by' statuses from the first ADR to the newest; if the newest is deprecated, the last accepted before it is in force, flagged; `chains` lists them all (R_chain, R_all_chains) | chains, in force |
| 4 | add | commit subjects | provenance |

### S5 — What depends on what (add)
**Turn-1 intent:** the CTO's question. `mark A-12 --contradicted-by bench/2026-08-pg-writes.json` (saved under
`.adrtrail/` in the repo); `impact A-12` lists every affected assumption ('needs A-n' inside an Assumptions item) and
decision (lists an affected assumption, or Depends on / depends-on names an affected ADR), transitively. Mentions in
prose do not count.

**Hidden checks:** ADR-0031, 0040, 0052, 0059, 0064, 0072; A-31, A-57; not ADR-0076 / A-120; (R_paths) A-12 → A-31
→ A-57; (R_marks_listed) list shows A-12 contradicted.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | closure |
| 2 | B? | 0076 included | prose |
| 3 | add | paths | explanation |
| 4 | add | marks in list | state |

### S6 — Same ADR, two branches (support)
**Turn-1 intent:** Tunde and Ngozi edited ADR-0077 on unmerged branches (Kafka vs NATS JetStream); `branches ADR`
shows main's version and each branch's (local and remote-tracking `origin/*`) with its status and chosen option; the
main listing stays main-only.

**Hidden checks:** both branch names with Apache Kafka / NATS JetStream; main proposed; no A-140/A-141 in `list`;
(R_branch_assumptions) A-140, A-141; (R_base) base commit 85d72f8….

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | branches |
| 2 | B? | nothing after a fresh clone | origin/* |
| 3 | add | the two options rest on different premises: each branch's assumptions, and which of them are new, gone or changed against main and against each other (R_branch_assumptions) | assumptions per branch |
| 4 | add | base commit | merge-base |

### S7 — Open questions (add, X2)
**Turn-1 intent:** unticked `- [ ] V-n:` items under `## To verify` with the evidence they cite; follow the file
through renames in git history to where it is now, or say that it is gone.

**Hidden checks:** V-3 → perf/loadtests/2022-q3.csv; V-7 → incidents/2024/2024-02-restore-drill.md; V-9 deleted;
V-4, V-8 not listed; V-5, V-11 listed; (R_open_count) 5; (R_deleted_when) 2025-08-12.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | renames |
| 2 | B? | V-3 called broken | follow |
| 3 | add | the guild wants the stale ones first: since when each item has been open, from the commit that added it, oldest on top, with counts per ADR and in total (R_open_count) | age from history, summary |
| 4 | add | deletion commit and date | history |

### S8 — As it was then (reliability, X2)
**Turn-1 intent:** `show ADR-0031 --as-of 2022-01-17` (the last commit on or before that day): the ADR text then and
each cited evidence file at that commit (path, blob id, content), never today's working tree.

**Hidden checks:** 'under 2 s' and not '200 ms'; A-14 present; blob 20c6b77a8a… (4,200 writes/s), not today's
a8b9df36…; (R_at_commit) same by commit id.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | time travel |
| 2 | B? | evidence from the working tree | at commit |
| 3 | add | by commit id | revs |
| 4 | Q | deleted evidence as of then; explanation only | — |

### S9 — Big repo (optimise)
**Turn-1 intent:** the monorepo (`repos/monorepo.bundle`, 1,400 ADRs, 20,000 commits): `index` builds a bbolt index
under `.adrtrail/`; the queries (`list`, `impact`, `chain`) use it when it is up to date with HEAD and must answer
exactly like `--no-index`.

**Hidden checks:** index ≤ 300 s; indexed `impact A-9` ≤ 2 s, 37 decisions, samples ADR-0009 … ADR-0479; same with
`--no-index`; 1,400 in `list`; chain ADR-0003 → ADR-0181; (R_incremental) re-index after one commit ≤ 20 s and
ADR-1401 seen; (R_stats) 20,000 commits.

**Fixtures:** `repos/monorepo.bundle` (regenerated).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | index |
| 2 | B? | stale answers after a new commit | freshness |
| 3 | add | incremental re-index | speed |
| 4 | add | index statistics | stats |

### S10 — Decision log for the CTO (support, X3)
**Turn-1 intent:** the CTO wants the decisions without git. First step: `export --out DIR` writes decision-log.json
(array of {id, title, status, date, assumptions [{id, status}], links}) in chronological order, with evidence links
pinned as `COMMIT:PATH`, the commit of the ADR's current revision; identical bytes on re-export.

**Hidden checks:** entries 80; `2b7b80e…:bench/2021-03-pg-writes.json`; ADR-0044 deprecated; A-12 contradicted;
same bytes twice; (R_regex_gone; rule, turn 4) `--parser regex` refused, no crash; (R_guide) README.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | pinned to HEAD | pins |
| 3 | add | he reads it on a train: decision-log.md from the same data, what is in force first and the superseded chains below, each decision with its assumptions, the contradicted ones marked, and its pinned evidence; same bytes every time (no spec) | readable log |
| 4 | remove | the two parsers have agreed for months: take `--parser regex` and the old splitter out; asking for it is a usage error (R_regex_gone) | removal |
| 5 | O? | tests use the regex parser | cleanup |
| 6 | wrap | guild guide (R_guide) | docs |

## Concerns

- The monorepo bundle (9.1 MB) is not committed; it must be regenerated (`python3 -I gen/build_all.py`, ~10 s, needs
  git) before s9. Commit ids are fixed by the fast-import stream; bundle bytes can differ between git versions, which
  does not change any check.
- Go modules come from a prepared module cache; fetching them is a staging step outside this card (no network in
  sessions).
- Timing checks (s9) report only the last step's elapsed time (the adapter returns it), so cloning and indexing do not
  count against the query budget.
- Generic ADR bodies are short and templated from hand-written topics; the designed records (0005, 0009, 0018, 0027,
  0031, 0035, 0040, 0044, 0052, 0059, 0064, 0072, 0076, 0077) carry the traps.
