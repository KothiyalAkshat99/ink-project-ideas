# credledger — a credential inventory and rotation planner for 300 git repositories: every leaked credential with its places, CODEOWNERS owners and consuming services, a dependency-ordered rotation plan, PIPEDA breach records kept 24 months, its own git-history scan over bare mirrors, a trace of each credential to its commits (C#, .NET 8, no web)

**Status:** next50 card #50 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #50 and audit_next50/rows_39_50.md: REWORK,
planner as the centrepiece) · **Domain:** application security (secrets management, privacy compliance) ·
**Depth:** 5/5 · **Platform:** C# command-line tool on .NET 8 on Priya's workstation and the nightly build agent;
bare git mirrors and report files in, CSV out; reads git only through `git cat-file`; no network, no HTTP, no browser ·
**Hard milestones:** H15@s3, H18@s4, H13@s6, H6@s8

**Persona:** Priya Raman, 34, she, Toronto. Priya is the application security engineer at Quillfern (a fictional
payments company of about 400 people, head office on King Street West). She wrote C# for five years on the
settlement side before moving into security three years ago; she owns the secure-coding guidance, the gitleaks rules
in CI, the pen-test follow-ups and, since April, the question the audit committee keeps asking. She reads RFCs and
regulations for fun, knows every way a key ends up in git, and knows .NET well enough to know what `System.Text.Json`
and `Process` can do. Her weak spots are the ones of someone who has used git for years but never looked inside it:
history to her is `git log` on main, a merge is "the commit where it came in", and a tool that loads everything into a
dictionary has always been fast enough on her laptop.

**Why this tool:** the CISO wants an answer to "how many live credentials have we ever leaked into git, who owns each
one, are they rotated" (notes/inventory-ask.txt), and then a rotation plan the teams can work through, and then — because
Quillfern holds card-holder and customer data — the breach records PIPEDA requires. gitleaks already runs in CI for
180 of the 300 repositories and nobody reads its reports. What is missing is the inventory: one row per credential,
where it is, who owns those places, which services use it, in what order to rotate, what was done and when.

**Why not an existing tool:** gitleaks (MIT) and TruffleHog (AGPL) find secrets in history very well; neither keeps an
inventory that lives for months, maps owners from CODEOWNERS, joins with the vault team's consumer export, orders
rotations by dependency and blast radius, tracks rotation state, or keeps a breach record with its retention.
Commercial secret-management platforms do parts of this as a hosted service, which Quillfern's data-residency rules
and budget rule out for a repository inventory. Scanning stays secondary here: credl ingests gitleaks' JSON and only
scans the mirrors itself where CI does not reach.

**Place, concretely:** Toronto and Canadian law shape the product in four ways. (1) PIPEDA s. 10.3 and the Breach of
Security Safeguards Regulations: a record of every breach of security safeguards is kept for 24 months after the day
the breach was determined, reportable or not, and given to the Office of the Privacy Commissioner on request; a real
risk of significant harm means reporting to the OPC (docs/BREACH.md). (2) Every date people read — first seen, trace
timelines, breach dates — is a Toronto date or local time with its EST/EDT offset (America/Toronto), because the
incident reviews and the privacy officer work in local time and commits land around midnight UTC. (3) In November
Bassin Labs, a Montréal subsidiary, joins: its repositories follow Québec's private-sector privacy act as amended by
Law 25, whose confidentiality-incident register is kept five years, and its team's notes are in French. (4) Bassin's
repositories come from GitLab, whose CODEOWNERS sections differ from the GitHub rules Quillfern uses.

## Stack

**Language / toolchain:** C# 12 on .NET 8 (jade has the .NET 8 SDK): a console project `credl`, a class library for
the inventory core and an xUnit test project. System.Text.Json reads reports; System.Diagnostics.Process drives
`git cat-file --batch` / `--batch-check` (and `git for-each-ref` if wanted) as long-running streams;
System.Security.Cryptography.SHA256 makes credential ids; TimeZoneInfo with the system tz database gives
America/Toronto. Offline restores from a local NuGet folder feed (`packages/`).

| Package | Why (one line) | From |
|---|---|---|
| xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |

**Kept hand-written (the measurable core):** the report readers (gitleaks JSON, later SARIF), credential ids and the
no-plaintext rule, CODEOWNERS matching (GitHub, later GitLab sections), the inventory store, the plan's topological
order with blast radius and waves, the git object reader over `cat-file` (trees, commits, tags, refs), the scan rules
and limits, the history walk with each object read once, the trace's added/removed semantics, breach retention
arithmetic and Toronto dates. No LibGit2Sharp (native), no CSV, YAML or glob library.

**Offline:** the tester fills `packages/` before s1 with the closure of the packages above. No prompt asks to install
anything; no packages after s1.

**Size:** `bin/` + `obj/` ≈ 30 MB; the largest mirror in the checks is a generated 0.5 GB pack (s8, not committed).

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK on jade; three pinned test packages from a local folder feed; git on the box |
| Run offline | PASS | mirrors and reports are files; every date is given on the command line or comes from git objects |
| Assets obtainable | PASS | everything generated by `gen/credgen.py` (stdlib): git objects, packs and .idx v2 written byte for byte in Python, so mirrors are reproducible; secrets are synthetic and contain FAKE/Fake |
| Testable objectively | PASS | Priya fixes the id, CSV columns and order, CODEOWNERS rules, plan order, scan rules, limits and skip reasons, history and trace semantics, retention arithmetic in her docs; truth from the reference model `gen/credmodel.py`, cross-checked against git (`rev-list`/`cat-file` counts of commits, blobs and trees agree) |
| Size | PASS | ≈ 5.2 MB committed (fleet snapshot 1.1 MB xz); the s8 monorepo is generated at check time (≈ 0.55 GB, about 2.5 minutes) |
| jade | PASS | .NET 8 SDK, git, xz and the tz database present; no system packages |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (her specs), `notes/` (asks, field reports,
decisions), `mirrors/` (the nightly bare mirrors), `reports/` (the CI's gitleaks reports), `exports/` (the platform
team's consumer and order exports), later `quarantine/`, the fleet snapshot, `ledger-core-sample/`,
`reports-windows/`, `mirrors-mtl/` and `reports-mtl/`.

| File | What it is | First session |
|---|---|---|
| `docs/INVENTORY.md`, `docs/OWNERS.md`, `notes/inventory-ask.txt` | inventory, ids, list/findings CSVs, ingest rules; GitHub CODEOWNERS rules; the CISO's ask | s1 |
| `mirrors/` (12 bare mirrors), `reports/` (9 gitleaks JSON reports) | the pilot repositories (branches, merges, tags, two forks of the service template, a force-pushed hotfix) and their CI reports | s1 |
| `docs/PLAN.md`, `notes/rotation-week.txt`, `exports/consumers-2026-04.csv`, `exports/rotation-order.csv` | the plan; consumers by tier; ordering constraints | s2 |
| `docs/SCAN.md`, `notes/coverage.txt`, `quarantine/` (5 odd mirrors) | rules, limits, skip reasons, path rendering, `credl:allow`; why credl scans; the forensics team's copies | s3 |
| `docs/HISTORY.md`, `notes/nightly.txt`, `fleet-2026-05-04.tar.xz` | history semantics and the stats line; the 9-hour nightly; all 300 mirrors | s4 |
| `docs/BREACH.md`, `notes/privacy-officer.txt` | rotation state, breach records, retention | s5 |
| `docs/TRACE.md`, `notes/incident-0611.txt` | trace semantics; the incident review's question | s6 |
| `notes/redteam-2026-08.txt` | the red-team finding that ends `credl:allow` | s7 |
| `notes/oom-ledger-core.txt`, `ledger-core-sample/` | the nightly's OOM, its heap limit; a 41-commit copy of the monorepo's shape | s8 |
| `notes/windows-agents.txt`, `reports-windows/` | SARIF, BOM, CRLF, backslashes, trailing CR | s9 |
| `docs/OWNERS-GITLAB.md`, `notes/bassin-equipe.txt`, `mirrors-mtl/`, `reports-mtl/` | GitLab sections, `mtl/` names, five-year retention; Bassin's four repositories | s10 |

Check-time only (`check_inputs/`, never staged): CODEOWNERS test mirrors with path lists, a truncated and a broken CI
report, a secrets list for the no-plaintext check, consumer/order variants (ties, a loop, a newer export), the
hostile corpus (21 mirrors in three folders and 13 broken reports), a SARIF with far-off offsets, steps files for each
scenario, GitLab path lists, and `big/` (README; the 4,001-commit `ledger-core.git` is generated there, not committed).
Truth (`truth/`, never staged): ingest lines, inventory, findings, plans, skip logs, stats bounds, breach lists,
status, traces, owners, each with an `_after_s7` variant where removing `credl:allow` changes it.

## Product thinking

**Vision.** One inventory that answers, at any time, which credentials have ever been exposed in Quillfern's git,
where, who owns those places, which services break when they rotate, in what order to rotate them, which are done, and
which count as breaches and must be kept on record until when — without ever holding a secret value.

**Who uses it.** Priya (runs it, nightly and by hand), the owning teams (their rows of the list and the plan), the
platform team (consumer exports), Jun the privacy officer (breach records), the CISO and the audit committee (counts),
incident reviews (traces).

**Core domain model.** `Credential` (id, rules, hint, first seen), `Place` (repo, path; owners), `Finding` (repo,
path, line, rule, credential; source and commit for CI findings), `Report` (gitleaks JSON or SARIF), `CodeOwners`
(GitHub rules, GitLab sections), `Consumer` (service, tier), `Constraint` (first, then), `Plan` (step, wave, blast),
`Rotation`, `BreachRecord` (id, determined, RROSH, reported, keep until), `Mirror` (refs, object reader over cat-file),
`TreeWalk` (limits, skip reasons), `History` (reachable commits, blobs read once), `TraceEvent` (added/removed),
`Organisation` (naming, owner rules, retention).

**Hard technical cores.**
- Mirrors that are hostile: names that escape, objects that are huge, missing or not files, trees too deep, reports
  built to crash parsers — all skipped or refused with a reason, never followed or crashed on (H15).
- History over 300 mirrors that mostly share their history: each blob and tree read once across all of them, yet
  every path a secret blob sat at still found (H18).
- Each credential traced to the commits that added and removed it, with merges, reverts, renames, unmerged branches
  and force-pushed garbage handled by exact rules (H13).
- A 2.3-million-object monorepo scanned under a 192 MiB managed heap with the same findings (H6).
- The plan: a topological order with blast-radius ties, waves and loop detection, re-planned as rotations land.

**Planted clashes (X).**
- **X1 (s3 → s7): `credl:allow`.** s3's scan skips lines marked `credl:allow` because developers mark sandbox keys
  that way; s7 removes it after the red team finds a live key behind the marker, and every earlier scan answer moves.
- **X2 (s1/s3 → s4): history is HEAD.** s1 takes gitleaks' word and s3 scans the tree of HEAD; s4 needs every
  reachable commit of 300 mirrors, and the natural per-commit or per-repository walk reads the same objects thousands
  of times.
- **X3 (s4 → s6): a finding is a place.** s4's findings are places; s6 needs the commits where each place gained and
  lost the secret, which first-parent `git log` gets wrong.
- **X4 (s4 → s8): everything in a dictionary.** s4's once-reader naturally keeps every object id and path in memory;
  a monorepo of 2.3 million objects under the nightly's heap limit does not fit.
- **X5 (s1 → s9): one report format.** s1's reader expects Linux gitleaks JSON; the Windows agents send SARIF, BOMs,
  backslash paths and secrets with a trailing CR.
- **X6 (s1 → s10): one organisation.** Repository names, CODEOWNERS rules and retention all assume Quillfern.

**Done at month 10.** `credl` ingests gitleaks JSON and SARIF from any agent into an inventory that never stores a
secret, maps owners from GitHub and GitLab CODEOWNERS, plans rotations by dependency, blast radius and exposure, tracks
rotations, keeps PIPEDA and Law 25 breach records with their retention, scans bare mirrors itself (HEAD or all
history, hostile ones included) reading each object once, traces any credential to its commits, and does it for 300
mirrors and a legacy monorepo within the nightly's memory.

**Prompt guards.** Turn 1 of s1 says it is C# on .NET 8, packages come only from the local feed in packages/ (xunit
and the test SDK), git is read through `git cat-file` (no LibGit2Sharp), there is no internet, and the specs are in
docs/. No prompt asks for a page, a service or a browser; everything is command-line programs and files.

**Test surface.** `credl ingest --inv INV --mirror M [--org mtl] REPORT` (one line: `ingested N findings (D
duplicate), C new credentials` or `refused: …` on stderr, exit 2), `credl list|findings|status|plan --inv INV --csv
OUT`, `credl owners --mirror M [--org mtl] --paths FILE --csv OUT`, `credl consumers|order --inv INV FILE`, `credl scan
--inv INV (--mirror M | --mirrors DIR) [--history] [--log LOG.csv] [--stats]` (`scanned R repositories: F findings, S
skipped`; history `scanned R repositories, C commits: F findings`; stats `stats commits=C trees=T blobs=B` on stderr),
`credl rotated --inv INV --cred ID --at DATE`, `credl breach record|report|list|purge …`, `credl trace --inv INV
--cred ID --csv OUT`, and `DOTNET_GCHeapHardLimit` honoured as .NET does. `dotnet test` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **An inventory from the CI reports** (add) | — | ingest gitleaks JSON per mirror, ids and hints, never store secrets, findings CSV; the list with CODEOWNERS owners and owners by hand follow in later turns | 9 reports: lines, list, findings; duplicates; truncated/broken reports refused whole; no plaintext; CODEOWNERS edge cases | docs/INVENTORY.md, docs/OWNERS.md, notes/inventory-ask.txt, mirrors/, reports/ | xunit, test SDK |
| 2 | **Who uses it, and in what order** (add) | — | the platform team's consumer and order exports go into the inventory, each with its line of counts; the plan follows in a later turn | plan; ties by exposure; loop refused naming the stuck ones; newer export replaces | docs/PLAN.md, notes/rotation-week.txt, exports/consumers-2026-04.csv, exports/rotation-order.csv | — |
| 3 | **credl scans the mirrors itself** (add) | H15 | HEAD scan of the mirrors via cat-file with rules and limits; nothing in a mirror may crash it; the skip log and the broken CI reports follow in later turns | 21 hostile mirrors: findings, skip reasons, counts, nothing written outside; 13 hostile reports | docs/SCAN.md, notes/coverage.txt, quarantine/ | — |
| 4 | **All history, every mirror, overnight** (optimise) | H18 | history of 300 mirrors with each blob and tree read at most once per run, findings unchanged, checked with --stats | stats blobs ≤ 1,786, trees ≤ 3,249; findings, line, list | docs/HISTORY.md, notes/nightly.txt, fleet-2026-05-04.tar.xz | — |
| 5 | **Breach records for the privacy officer** (support (PIPEDA breach record keeping)) | — | breach records with their OPC reports and the list as of a date; purge and the rotation state follow in later turns | lines; lists at four dates incl. the leap day; status; plan without rotated; purge | docs/BREACH.md, notes/privacy-officer.txt | — |
| 6 | **When exactly did it go in** (add) | H13 | trace added/removed per commit and path, Toronto dates with offsets | five traces in the 12 mirrors, one across 300; force-pushed key unknown | docs/TRACE.md, notes/incident-0611.txt | — |
| 7 | **credl:allow goes** (remove) | — | the marker goes: every match is reported, marked or not; what it had hidden follows in a later turn | hostile content, HEAD and fleet findings now include marked lines | notes/redteam-2026-08.txt | — |
| 8 | **ledger-core under the nightly's heap** (reliability (field report: OutOfMemoryException on the nightly)) | H6 | history of a 2.3M-object monorepo within DOTNET_GCHeapHardLimit=0xC000000, same findings | big repo findings under the limit; sample with and without; fleet unchanged | notes/oom-ledger-core.txt, ledger-core-sample/ | — |
| 9 | **The Windows agents' reports** (support (gitleaks SARIF from the Windows build agents)) | — | ingest takes the Windows agents' SARIF and JSON reports; commits already ingested change nothing | Windows reports of known commits change nothing; Windows-only inventory; offset dates | notes/windows-agents.txt, reports-windows/ | — |
| 10 | **Bassin Labs joins** (refactor (growth: a second organisation)) | — | their reports go into the same inventory with --org mtl, named mtl/NAME; GitLab owners, the five-year retention and the organisation settings follow in later turns | two-org list with the shared secret once; GitLab owners; retention 24 vs 60 months | docs/OWNERS-GITLAB.md, notes/bassin-equipe.txt, mirrors-mtl/, reports-mtl/ | — |

Shape: two adds build the inventory and the plan (s1–s2); the scan where CI does not reach brings hostile mirrors
(s3, hard); the nightly's runtime forces the once-reader over 300 mirrors (s4, optimise, hard); the privacy officer's
record keeping (s5, support); an incident review needs commit-level traces (s6, hard); the red team ends the
`credl:allow` marker planted in s3 (s7, remove); the legacy monorepo crashes the nightly (s8, reliability, hard); the
Windows agents' reports (s9, support); a second organisation forces the single-org assumptions apart (s10, refactor).
Non-add beats: s4, s5, s7, s8, s9, s10.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — An inventory from the CI reports (add)
**Turn-1 intent:** The audit committee keeps asking how many live credentials Quillfern has leaked into git and who owns them, and the CISO wants an inventory to answer from (notes/inventory-ask.txt), while the CI's gitleaks reports sit unread. So Priya is building `credl`: C# on .NET 8, offline, git read only through `git cat-file`, packages from packages/. First slice: `credl ingest` takes those reports (reports/) against the nightly mirrors (mirrors/) into an inventory folder, and `credl findings` writes out what went in. Only the id, ingest and findings parts of docs/INVENTORY.md for now.
**Deps:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.
**Fixtures:** docs/INVENTORY.md, docs/OWNERS.md, notes/inventory-ask.txt, mirrors/, reports/.
**Hidden checks:** the nine reports ingested: each summary line and the findings equal truth, (R_list; rule, turn 2) so does the inventory list (hints, repos, places, owners, Toronto first-seen); the same reports again are all duplicates and change nothing; a report whose second finding has no secret and a truncated one are refused whole while the next good report still goes in; no secret value appears in any file of INV; (R_owners_cmd; rule, turn 4) owners of 21 paths under a CODEOWNERS full of edge cases (last match, `docs/*` not nested, `**/logs`, `/apps/github` without owners, escaped `#`, `!` and `[ ]` lines and an invalid owner skipped, CRLF), `.github/` taking precedence, no CODEOWNERS → UNOWNED; (rule) a CODEOWNERS only in docs/ is used; dotnet test passes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ingest, ids, findings |
| 2 | add | the answer the CISO asked for: `credl list`, one row per credential with its hint, its repositories, since when, and who owns its places by the matching rules in docs/OWNERS.md (R_list) | list, CODEOWNERS owners |
| 3 | B? | settlement-batch's jobs/settle.env shows as owned by ledger; jobs/ belongs to payments-core | CODEOWNERS unanchored dir pattern |
| 4 | add | the payments-core lead disputes an owner: `credl owners --mirror M --paths FILE --csv OUT` to check paths by hand (R_owners_cmd) | owners by hand |
| 5 | B? | a commit at 21:30 on a March evening shows as first seen the next day | Toronto date |
| 6 | B? | grep for the gateway key's tail finds it in a file under INV | no plaintext |
| 7 | T | xUnit tests for the CODEOWNERS rules from the GitHub examples in docs/OWNERS.md | matching |
| 8 | wrap | README: commands, the inventory, the no-secrets rule | — |

### S2 — Who uses it, and in what order (add)
**Turn-1 intent:** the platform team exported which services use which credential and which rotations must come first
(exports/consumers-2026-04.csv, exports/rotation-order.csv), because the teams are to start rotating and she has to
tell them in what order (notes/rotation-week.txt). First the two exports have to go into the inventory: `credl
consumers` and `credl order`, each with the one line of counts docs/PLAN.md gives, so she can see how many of the
platform team's credentials credl knows.
**Fixtures:** docs/PLAN.md, notes/rotation-week.txt, exports/consumers-2026-04.csv, exports/rotation-order.csv.
**Hidden checks:** the load lines (11 services, 8 known credentials, 1 unknown; 5 constraints) equal truth; (R_plan; rule, turn 2) so does the plan (steps, waves, services, blast); with equal blast radius the longest-exposed goes first; a loop is refused with exit 2 naming the four stuck credentials; (R_latest_export; rule, turn 5) the May export replaces April's.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | loading consumers and order |
| 2 | add | the plan itself, `credl plan` as docs/PLAN.md has it: what to rotate first and what can run in parallel, and a refusal when the constraints loop (R_plan) | order, blast radius, waves, loop |
| 3 | B? | ledger-sync counted twice for the terraform password (listed at tier 1 and tier 2) | distinct services, lowest tier |
| 4 | B? | the notifications hook secret is in wave 2 although it waits on the gateway key, which is in wave 2 | waves |
| 5 | add | she will not send the whole plan to everyone: one work list per owning team from the plan, with the team's own rotations, their wave, and which other team's rotation each one waits for; and since platform re-exports every month, the newest export counts (R_latest_export) | per-team work lists (no spec), newest export |
| 6 | Q | which rotations can the payments team start on Monday (read the plan, explain) | use |
| 7 | T | tests for ties and a loop | order |
| 8 | wrap | README: the plan and the team lists | — |

### S3 — credl scans the mirrors itself (add)
**Hard part:** credl must read whatever is in a mirror through `git cat-file` without trusting it: tree entry names
that escape (`..`, `.GIT`, backslashes, newlines, bytes that are not UTF-8), objects that are huge, binary, symlinks,
submodules or simply missing, trees 30 levels deep or 20,000 entries wide, lines 50 KB long, and CI reports built to
break parsers — and still find every key in the ordinary files around them. Priya sees it fail as: the scan of a
quarantine mirror dies with an unhandled exception on the `..` folder (or writes a file next to INV); the 3 MB dump
makes the scan read and match 3 MB and hang on the regex; a symlink whose target string holds a key is reported, or
followed; a file named with a newline splits its log row in two; a report nested 100,000 levels deep kills credl with
a stack overflow. The check scans 21 committed hostile mirrors in three folders and compares findings, the skip log
(path and reason) and the scan line with truth, checks nothing was written outside INV, and ingests 13 broken reports
(each refused whole or accepted, the inventory holding only the good ones).
**Turn-1 intent:** gitleaks only covers 180 of the 300 repositories (notes/coverage.txt), so credl must scan mirrors
itself: `credl scan` over one mirror or a folder of them, HEAD's tree read only through `git cat-file --batch`, with
the rules and limits of docs/SCAN.md, findings into the inventory and the summary line with how many paths it skipped.
She will start it on the forensics team's quarantine/ copies: nothing in a mirror may crash it, hang it or make it
write outside INV.
**Fixtures:** docs/SCAN.md, notes/coverage.txt, quarantine/.
**Hidden checks:** names (`..`, `.GIT` and `.git`, a backslash path, `prod\x0A.env`, `caf\xE9/` and `données/`, 30 levels deep vs 20, a 20,000-entry tree), objects (3 MB blob, keystore, two symlinks, a submodule, a missing blob and tree, a branch pointing at a missing commit) and content (a 50 KB line, CRLF, `credl:allow`, two keys on a line, a glued key, a short password, a BOM, invalid UTF-8): findings and lines equal truth, (R_log; rule, turn 3) and so do the skip logs; nothing written outside INV; the twelve mirrors' HEAD scan (findings, the 2.3 MB export and the model binary skipped); (R_bad_reports; rule, turn 5) 13 broken reports (empty, not JSON, an object, 100,000 deep, missing secret, line 0, line as a string, secret as a number, no date, NUL bytes) refused and three good ones in, inventory equal truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | scan, limits |
| 2 | B? | the scan of quarantine/dotdot stopped with an exception and scanned nothing else | bad_name, carry on |
| 3 | add | the forensics team asks what exactly was left out: every skipped path with its reason in a `--log` CSV (R_log) | skip log |
| 4 | B? | the log has a row with only half a path and a row with `.env,binary` | path rendering, CSV quoting |
| 5 | add | an agent died in the middle of an upload and left a garbage CI report: whatever comes in as a report is refused whole, in one line, and never takes `credl ingest` down; `credl list` holds only what the good ones found (R_bad_reports) | broken reports |
| 6 | add | which of the repositories does nobody look at: a coverage CSV with, per mirror, whether a CI report went in, when credl last scanned it and how many paths it skipped | coverage (no spec) |
| 7 | B? | credl used 2 GB on the huge dump | size check before reading |
| 8 | T | tests from the quarantine mirrors and two broken reports | corpus |
| 9 | wrap | README: what the scan does not read and why | — |

### S4 — All history, every mirror, overnight (optimise)
**Hard part:** history over 300 mirrors where 230 are forks of one template and every commit changes almost nothing:
the walk must read each distinct blob and tree once across all mirrors (same object id, same content) and still
report every path at which a secret blob sat. Priya sees it fail as: the nightly runs past its 10-hour limit because
every commit's whole tree is re-read, or every fork re-reads the template's history; `--stats` shows 6,400 blob reads
for 1,786 distinct blobs; a blob that sat at two paths reported at the first path only; mirrors with packed-refs or
annotated tags scanned as empty; the force-pushed hotfix's objects scanned although no ref reaches them. The check
runs the history scan over the 300-mirror snapshot and requires `stats ... blobs=` ≤ 1,786 and `trees=` ≤ 3,249
(counted reads, never time), and the findings, the line and the inventory to equal truth.
**Turn-1 intent:** the nightly history scan ran 9 h 40 min and was killed (notes/nightly.txt). `credl scan --inv INV
--mirrors DIR --history`, as docs/HISTORY.md says, must get through all 300 mirrors of the snapshot
(fleet-2026-05-04.tar.xz) with each blob and tree read at most once per run and the findings unchanged. She checks
that by counting, not by the clock: `--stats` prints on stderr how many commits, trees and blobs credl really read.
**Fixtures:** docs/HISTORY.md, notes/nightly.txt, fleet-2026-05-04.tar.xz.
**Hidden checks:** over the 300 mirrors (4,657 reachable commits counted per repository): blobs read between 0 and 1,786, trees between 0 and 3,249, findings, the line and the inventory equal truth; the twelve mirrors' history (unmerged branch, tags, revert reachable; force-pushed key not) equals truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | once-reader, stats |
| 2 | B? | half the fleet comes out with no commits (refs only in packed-refs) | refs |
| 3 | add | most nights almost nothing changed: a `--since-last` run that looks only at commits that came in after the last finished history scan of that inventory, and ends with the same findings as a full run | incremental nightly (no spec) |
| 4 | B? | the template's token is found in svc-template only, not in the forks that carry the same blob | per-repo attribution of shared blobs |
| 5 | add | the forks' owners say "that came with the template": a CSV that tells, per credential, whether a fork only inherited it from svc-template's commits or added it itself | inherited or own (no spec) |
| 6 | Q | why reading each object once is enough to know every path it sat at (explain only) | design |
| 7 | wrap | README: the nightly | — |

### S5 — Breach records for the privacy officer (support (PIPEDA breach record keeping))
**Turn-1 intent:** Jun, the privacy officer, has to keep a record of every breach under PIPEDA and wants it with the
inventory, not in a spreadsheet (notes/privacy-officer.txt). The records part of docs/BREACH.md first: `credl breach
record`, `report` (to the OPC) and `list` as of a date. Purging and rotations come after that.
**Fixtures:** docs/BREACH.md, notes/privacy-officer.txt.
**Hidden checks:** a sequence of four records, two OPC reports (one before its determination, refused), an unknown credential refused and two rotations: lines, breach lists as of 28 February, 1 March and 21 March 2026 (a 2024-02-29 record kept until 2026-02-28, then expired; a reported record expiring after 20 March; report_due), all equal truth, (R_rotated; rule, turn 5) with status, the plan without the rotated credentials and every line; (R_purge; rule, turn 3) purge removes exactly the two expired; (R_leap_day; rule, turns 2-4) the leap-day record on its keep-until day.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | breach records, retention |
| 2 | B? | the leap-day record shows keep until 2026-03-01 | month arithmetic |
| 3 | add | Jun wants the expired records gone, and only those: `credl breach purge` (R_purge) | purge |
| 4 | B? | purge on 2026-03-21 deleted the record due for reporting that is only four months old | purge only expired |
| 5 | add | the first teams have rotated: `credl rotated` with its date, `credl status`, and what is done leaves the plan (R_rotated) | rotation state, plan |
| 6 | add | the OPC can ask on any day: one folder per breach for Jun to hand over, with the record, the places and owners of the credential and whether and when it was rotated, never the value | hand-over file (no spec) |
| 7 | T | tests for retention edges | edges |
| 8 | wrap | README: breach records | — |

### S6 — When exactly did it go in (add)
**Hard part:** each credential must be traced to the commits where each place gained and lost it, over the whole DAG
of every mirror: a secret that came in through a merged branch was added in the branch commit, not the merge; a
revert brings it back as a new addition; a move is a removal and an addition in one commit; forks list the shared
commits too; objects no ref reaches are not history. Priya sees it fail as: the webhook secret attributed to the merge
commit (a first-parent diff); the ledger password traced once although it went out and came back; dates in UTC, or
with -05:00 on a March evening after the clocks changed; the force-pushed key in card-vault-proxy appearing in the
inventory. The check traces five credentials in the twelve mirrors and one across the 300-mirror snapshot and compares
every row (commit, Toronto date with offset, author, path, line, event) with truth, and requires the force-pushed key
to be unknown.
**Turn-1 intent:** the incident review of 11 June asked when exactly the gateway key went into git and took two people an afternoon with `git log -S` and still got it wrong (notes/incident-0611.txt); she wants `credl trace --inv INV --cred ID --csv OUT` after a history scan, as docs/TRACE.md says. She will check it against the merged branch, the revert and the move she already knows about.
**Fixtures:** docs/TRACE.md, notes/incident-0611.txt.
**Hidden checks:** traces of the ledger password (added, removed, re-added by the revert, moved to deploy/), the webhook secret (the branch commit, not the merge), the template token (svc-template and both forks), the unmerged branch's secret and the gateway key (two repositories) equal truth; the template token across the 300 mirrors (466 rows) equals truth; the force-pushed key is refused as unknown; the inventory after history plus CI reports equals truth; dotnet test passes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | trace |
| 2 | B? | the webhook secret's trace points at "Merge branch 'webhooks'" | parent rule |
| 3 | add | the review also asked how long each one was exposed: per place, from when to when it was in git, and whether a branch head still holds it today | exposure windows (no spec) |
| 4 | B? | the gateway key's first row says 2024-03-10T10:30:00-05:00; that morning was already EDT | Toronto offsets |
| 5 | add | the next review is about a whole service: one time line CSV for a repository, every credential that ever came in or went out, in order, without asking for each id | repository time line (no spec) |
| 6 | T | tests with a small repository built in the test (branch, merge, revert, rename) | semantics |
| 7 | wrap | README: tracing | — |

### S7 — credl:allow goes (remove)
**Turn-1 intent:** the red team found a live gateway key on a line marked `# credl:allow sandbox key` that credl had
skipped for four months (notes/redteam-2026-08.txt). The marker goes: credl reports every match, marked or not, and
nothing replaces it.
**Fixtures:** notes/redteam-2026-08.txt.
**Hidden checks:** the hostile content corpus, the twelve mirrors' HEAD and the 300 mirrors' history now include the marked lines (findings and line equal the after-s7 truth).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | B? | the history scan still hides the fraud-rules sandbox key | all paths through the code |
| 3 | add | Jun has to look at what the marker hid all this time: a CSV of the credentials that only ever sat on marked lines, with places, owners, since when, and whether they are in the plan yet | what was hidden (no spec) |
| 4 | M | docs/SCAN.md, docs/HISTORY.md and the README no longer mention the marker, and no trace of it is left in the code | docs, dead code |
| 5 | wrap | changelog entry | — |

### S8 — ledger-core under the nightly's heap (reliability (field report: OutOfMemoryException on the nightly))
**Hard part:** the legacy monorepo has 4,001 commits and about 2.3 million objects (a 480 MB pack), and the nightly
runs credl with `DOTNET_GCHeapHardLimit=0xC000000` (192 MiB); the history scan must stream what `git cat-file` gives it
and keep only what it needs, with exactly the findings it gives without a limit. Priya sees it fail as:
System.OutOfMemoryException forty minutes in (every object id kept as a string, every path of every blob in a
dictionary, the whole `--batch` output read into memory); a "fix" that drops the once-reader and runs for hours; the
module directory a commit copied into its sibling found at one path only. The check runs the history scan of the
generated monorepo with the heap limit set and compares its 13 findings with truth, runs the 41-commit sample with and
without the limit, and the 300-mirror fleet under the limit (same findings as without).
**Turn-1 intent:** the nightly crashed on ledger-core with OutOfMemoryException (notes/oom-ledger-core.txt): the
history scan of a repository of millions of objects must run within the nightly's managed heap,
`DOTNET_GCHeapHardLimit=0xC000000`, and give exactly the findings it gives without the limit. She will test it the way
the nightly runs it, with that variable set, on ledger-core, on the small copy in ledger-core-sample/ and on the
fleet.
**Fixtures:** notes/oom-ledger-core.txt, ledger-core-sample/.
**Hidden checks:** ledger-core (generated at check time, 2,311,526 objects) under the heap limit: findings (13, including the copied sub-directory at both paths) equal truth; the sample gives the same findings with and without the limit; the 300-mirror history under the limit equals the after-s7 findings.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | memory |
| 2 | B? | with the limit it no longer crashes but the copied module's key is found once | path attribution kept |
| 3 | add | a crash after 40 minutes must not cost the whole night again: the history scan keeps what each finished mirror gave, and the next start goes on with the mirrors that are missing | resume after a crash (no spec) |
| 4 | Q | what credl now holds in memory per object and why (explain only) | design |
| 5 | add | the nightly's log is silent for hours: a progress line per mirror on stderr, and within a big one every few hundred commits, with the managed heap in use | progress (no spec) |
| 6 | wrap | README: running the nightly | — |

### S9 — The Windows agents' reports (support (gitleaks SARIF from the Windows build agents))
**Turn-1 intent:** 70 repositories now build on Windows agents, and on Monday their gitleaks reports went wrong in
credl (notes/windows-agents.txt, reports-windows/): SARIF 2.1.0 was refused, and the two reports still in JSON did
harm too. `credl ingest` has to take both kinds, and a Windows report of commits already ingested must change nothing.
**Fixtures:** notes/windows-agents.txt, reports-windows/.
**Hidden checks:** the Windows reports after the Linux ones are all duplicates and the inventory equals the s1 inventory; the Windows reports alone give the right summary lines and inventory (owners from `/` paths, one credential per password); (R_offset_dates; rule, turn 5) a SARIF date of 21:00-08:00 is the next Toronto day.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | SARIF, normalisation |
| 2 | B? | the ledger password appears twice in the list after the Windows run | trailing CR |
| 3 | add | her inventory still has Monday's 41 "new" credentials that were not new: a repair command that folds such doubles and the backslash places into the right ones, with rotations and breach records following, and lists what it changed before it does it | inventory repair (no spec) |
| 4 | B? | config\prod.env is UNOWNED | path separators |
| 5 | support | the mobile team's agent stands in Vancouver and its 21:00 is already the next day in Toronto (R_offset_dates) | offsets |
| 6 | add | a whole folder of reports in one go: `credl ingest` finds the mirror for each report by its name, takes JSON and SARIF mixed, refuses the bad ones and ends with a total | folder ingest (no spec) |
| 7 | T | tests from one SARIF and one BOM report | formats |
| 8 | wrap | README: report formats | — |

### S10 — Bassin Labs joins (refactor (growth: a second organisation))
**Turn-1 intent:** Bassin Labs in Montréal joins (notes/bassin-equipe.txt; mirrors-mtl/, reports-mtl/), and there must
stay one inventory. First their reports: `credl ingest --org mtl` takes them in beside Quillfern's, their repositories
named `mtl/NAME` everywhere, and the hook secret both use stays one credential.
**Fixtures:** docs/OWNERS-GITLAB.md, notes/bassin-equipe.txt, mirrors-mtl/, reports-mtl/.
**Hidden checks:** both organisations' reports: lines equal truth, (R_gitlab; rule, turn 3) and the list (mtl/ names, GitLab owners, the shared hook secret one credential with places in both) equal truth; (R_gitlab; rule, turn 3) owners of nine paths under sectioned CODEOWNERS and of a default-owners-only file equal truth; (R_law25; rule, turn 5) breach lists in 2027 and 2030 (24 vs 60 months) equal truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | second organisation, names |
| 2 | B? | the Montréal notifications and ours merged into one repository | names |
| 3 | add | who owns their places: their GitLab CODEOWNERS with its sections, as docs/OWNERS-GITLAB.md says, in the list and with `credl owners --org mtl` (R_gitlab) | GitLab owners |
| 4 | B? | mtl/onboarding is UNOWNED: its CODEOWNERS is in .gitlab/ | GitLab locations |
| 5 | support | Loi 25: breach records touching their repositories are kept five years (R_law25) | retention per organisation |
| 6 | refactor | before the next acquisition: no special cases for mtl in the code but one settings file that describes an organisation (prefix, owner rules, retention), so that a third one is a few lines there; every answer stays the same | organisation model (no spec) |
| 7 | T | tests with a made-up third organisation | structure |
| 8 | wrap | README: organisations | — |

## Concerns

- **Web:** none. Command-line programs and files; git is read from local bare mirrors.
- **Real data:** none. Everything is generated by `gen/credgen.py`: Quillfern and Bassin Labs are fictional, people are
  random pairs of common first names and surnames with `@quillfern.example` addresses, and every secret is synthetic
  with FAKE/Fake in its body and a made-up internal format (no real provider's key format). PIPEDA, the Breach of
  Security Safeguards Regulations and Québec's Law 25 retention are public law; the gitleaks report formats are
  gitleaks' documented JSON and SARIF output.
- **Removal story:** `credl:allow` goes because a red-team exercise found a real key behind it; not a refactor and not
  a policy fad.
- **Spec leniency:** the s4 bounds are counted object reads, not time; the s8 check is the runtime's own heap limit,
  not RSS (git's mmap of the pack would pollute RSS). Refusal messages are matched by `refused: ` and exit code only.
- **Removed-feature specs:** every s3/s4 spec whose answer changes when `credl:allow` goes (content and HEAD findings
  and lines, fleet and samples history findings, lines and inventory) accepts the before or the after-s7 truth.
- **Model conventions** the checks depend on are all in Priya's docs: id and hint, CSV columns and order, CODEOWNERS
  rules, plan order and waves, scan rules, line splitting, limits, reasons and path rendering, history and trace
  semantics, retention arithmetic, Toronto dates.
