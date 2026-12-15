# adrtrail assets (card ranked-technical-decision-timeline-diff) — Adebayo's repos/ (git bundles) and notes/

Everything is generated (own work, CC0) by `gen/build_all.py` (Python stdlib + the git binary). Both repositories are
written as `git fast-import` streams with fixed authors, messages and dates (+0100), so commit ids are the same on
every run; bundles are packed with `pack.threads=1`. The company (Ferrylink Payments), people, services, benchmarks and
incidents are fictional; ADR topics are typical payments-platform decisions (hand-written in `gen/content.py`) rendered
as Nygard records (ADR-0001…0040) and MADR records with YAML front matter (ADR-0041…0080) by `gen/adr.py`. Truth is
computed from the model and cross-checked against git (log, show, rev-parse) inside the generator.

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 10 s; needs git 2.30+).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/repos/platform.bundle` | platform repo, 705 commits on main 2019-02 … 2026-08 plus branches feat/event-bus-kafka and feat/event-bus-nats; 80 ADRs; evidence in bench/, incidents/, loadtests/; ADR-0009 CRLF; ADR-0031 four revisions (cosmetic A-12 rewording, A-13 premise change, fenced '## Assumptions' example in rev 3); chain 0005→0027→0044 with 0044 withdrawn; A-12 → A-31 → A-57 needs-graph and depends-on chain 0052→0059→0072; ADR-0076 mentions A-12 in prose only; loadtests and the restore drill moved in 2025, a restore timing file deleted; the 2021 benchmark re-run in place in 2023; new benchmark bench/2026-08-pg-writes.json | s1+ | generated (seed 1031) | CC0 | 0.3 MB | build_all |
| `samples/notes/cto-question.txt` | the CTO's question | s1 | hand-written | CC0 | 1 KB | build_all |
| `samples/repos/monorepo.bundle` | 1,400 ADRs (600 Nygard, 800 MADR), 20,000 commits 2017-01 … 2026-09, random needs-graph, depends-on edges, supersessions, deprecations, to-verify items | s9 | generated (seed 1400) | CC0 | 9.1 MB (not committed) | build_all |
| `truth/adrtrail.json` | per-session answers: ADR table at HEAD, broken links, ADR-0031 revisions, status histories, impact sets, branch commits, open items, as-of blobs, export pin, monorepo counts and impact | s1–s10 | build_all (model + git) | — | 19 KB | build_all |
| `check_inputs/logcheck.py` | QA measurer (never staged): summary of an export folder | s10 | hand-written | CC0 | 2 KB | hand-written |

Totals: committed ≈ 0.4 MB; uncommitted 9.1 MB (`samples/repos/monorepo.bundle`, gitignored; regenerate before s9).

Truth notes: status dates are commit dates (committer date, +0100). The impact rule counts only Assumptions-section
items and Depends on / depends-on lines; ADR-0076's prose is a trap. Normalisation for "reworded": drop Markdown links,
lowercase, non-alphanumerics to spaces, collapse spaces — A-12's 2022-01-17 edit is equal under it, A-13's 2022-06-20
edit is not. The monorepo answers (A-9 impact, 37 decisions; chain ADR-0003 → ADR-0181) come from the model; commit
count is checked with git.
