# fixturegen — a fixture scheduler for a regional netball zone: round-robin draws, a checker for any draft, travel and the harbour bridge, a small constraint language with exact error positions, a whole-zone search under a counted node budget, washouts, an editor with undo, and merging two convenors' copies (F#, .NET 8, no web)

**Status:** next50 card #39 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #39 and audit_next50/rows_39_50.md: REWORK
applied: zone level, not a national federation; televised games only as two pinned slots) · **Domain:** community
sport administration (fixtures) · **Depth:** 5/5 · **Platform:** F# command-line tool and a line editor on .NET 8;
files in, files out; no network, no HTTP, no browser · **Hard milestones:** H8@s3, H18@s5, H1@s7, H7@s9

**Persona:** Graham Whitcombe, 67, he, Auckland (Mount Albert). Graham spent thirty years as an operations
researcher: crew rostering for a regional transport operator, then berth and gang planning at a port, all of it
mixed-integer models written in a commercial modelling language and solved overnight. Since retiring he has been the
volunteer fixtures convenor of the Te Raki Netball Zone (fictional), which runs the inter-centre premier and club
grades for the Northland and Auckland centres: about 120 teams, five venues from Whangārei to Māngere, Saturdays
from May to August. He writes careful F# at home (he learnt it for the type system and units of measure), tests
everything with scripts, and knows search, bounds and why a greedy rule can paint itself into a corner. His weak
spots are a modeller's: he trusts the model over the people (an automatic reschedule is "obviously" better than a
convenor's phone call), he thinks of input data as clean because his models always had clean data, and he edits CSV
files by hand when he is in a hurry.

**Why this tool:** the zone's draws were done in a spreadsheet: last year one went out with a Year 10 game in the
school holidays and two premier games on court 4 of a three-court arena. The committee wants a draw that is checked
before the clubs see it, travel that is fair to the far north, and a way to keep the season alive through washouts
and a dozen change requests every Saturday morning, with a second convenor in Whangārei from August.

**Why not an existing tool:** round-robin generators exist (matchgen, research codes) and competition platforms
(PlayHQ, GameDay) are commercial and closed. None keeps a season alive: none has a constraint file the zone can
read, a checker that explains each problem, washout rescheduling to the zone's own rules, undo, or a merge of two
people's edits. A general solver would also hide the rules Graham has to explain to 22 clubs.

**Place, concretely:** New Zealand shapes the product in five ways. (1) The calendar: NZ public holidays, with
Matariki (a moving holiday since 2022; Friday 10 July in 2026) whose long weekend the zone does not play, King's
Birthday (Monday 1 June) whose weekend it does; ANZAC Day on a Saturday in 2026. (2) The 2026 state school terms
(term 2 ends Friday 3 July, term 3 starts Monday 20 July): school grades do not play in the holidays, and from term 3
the secondary schools' Wednesday competition starts after school. (3) Travel: Northland distances (Kaitāia is two
hours from Whangārei and three and a half from Albany), the Auckland Harbour Bridge on a Saturday morning, a
30-minute warm-up and nobody leaving home before 7. (4) Te reo Māori names with macrons in clubs, venues, bases and
regions (Pōhutukawa Courts, Kōwhai Arena, Ōtāhuhu, Waitākere, Kaitāia): a club typed without its macron is unknown,
an error column counts characters not bytes, and the registration export stores the macrons decomposed (NFD).
(5) Outdoor courts get rained off in an Auckland winter.

## Stack

**Language / toolchain:** F# 8 on .NET 8 (jade has the .NET 8 SDK, F# included): a console project `fg`, a class
library for the domain and an xUnit test project. Everything else is the base class library: System.IO,
System.Text (including `String.Normalize` for NFC), System.Globalization. Offline restores from a local NuGet
folder feed (`packages/`).

| Package | Why (one line) | From |
|---|---|---|
| xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| FSharp.Core 8.0.400 | the F# runtime library (also in the SDK; pinned in the feed) | s1 |

**Kept hand-written (the measurable core):** the CSV reader, the calendar rules, the circle-method draw, every check
rule and the cost, the constraint language (tokens, grammar, positions, meaning), the search and its node counter,
washout placement and candidates, the editor with undo/redo, the 3-way merge, the reports. No FParsec, no CSV
package, no solver.

**Offline:** the tester fills `packages/` before s1 with the closure of the packages above. No prompt asks to
install anything; no packages after s1.

**Size:** `bin/` + `obj/` ≈ 40 MB; the largest input is the zone season (801 games); the largest check runs the
search on it.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK with F# on jade; four pinned packages from a local folder feed |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | everything generated by `gen/fggen.py` (seeded, stdlib): fictional clubs and venues at real towns, travel minutes from approximate coordinates; NZ holidays and 2026 school terms are public facts |
| Testable objectively | PASS | exact truth wherever the result is fixed by Graham's docs (draw, check report on a GIVEN schedule, constraint show and error positions, washout placement and candidates, editor results, merge); the search is judged by the product's own validated check (hard = 0), completeness, a counted node bound, a cost target and same-seed repeatability, never by one exact schedule |
| Size | PASS | ≈ 0.3 MB staged per session at most; check inputs ≈ 2 MB committed |
| jade | PASS | .NET 8 SDK present; no system packages |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (his specs), `notes/` (letters, minutes,
field reports, his own notes), `season/` (the pilot), `season-2026/` (the zone, from s5), `exports/` (files from
the zone office), `schedules/` (drafts), `constraints/` (.fgc files) and `washouts/`.

| File | What it is | First session |
|---|---|---|
| `docs/SEASON.md`, `docs/DRAW.md`, `docs/SCHEDULE.md`, `docs/CHECK.md`, `season/`, `schedules/draft-pilot.csv`, `notes/zone-brief.txt` | the season folder and calendar rules, the circle method and ids, schedule files, the check rules; the pilot (4 grades, 32 teams, 3 venues); Graham's hand draft; the committee's brief | s1 |
| `docs/TRAVEL.md`, `docs/SEARCH.md`, `exports/travel-2026.csv`, `exports/linked-2026.csv`, `notes/bridge-and-north.txt` | travel rules and cost, the search command, seed and node count; the travel matrix and linked teams | s2 |
| `docs/CONSTRAINTS.md`, `constraints/pilot-2026.fgc`, `notes/constraints-wishlist.txt` | the constraint language; the pilot rules; the clubs' requests | s3 |
| `docs/REPORTS.md`, `docs/WASHOUT.md`, `notes/zone-meeting-april.txt`, `washouts/2026-05-16.csv` | travel sheet and club printout; schedule v2, automatic washout rescheduling, pins; the zone meeting | s4 |
| `season-2026/`, `constraints/zone-2026.fgc`, `schedules/hand-draft-2026.csv`, `notes/full-season.txt` | the whole zone (10 grades, 120 teams, 5 venues, 801 games); its rules; Graham's legal hand draft (cost 78,817); the targets | s5 |
| `exports/teams-2026-05.csv`, `exports/zone-2026-mac.fgc`, `notes/field-report-may.txt` | the registration export (BOM, CRLF, NFD, quoted, reordered); the zone file re-saved on a Mac; the field report | s6 |
| `docs/EDITOR.md`, `notes/editing.txt` | the editor and its script mode | s7 |
| `docs/CANDIDATES.md`, `notes/catch-ups-incident.txt` | washouts postpone and propose; the board's decision after 13 June | s8 |
| `docs/MERGE.md`, `notes/second-convenor.txt` | the 3-way merge; the joint convenor | s9 |
| `docs/MIDWEEK.md`, `season-midweek/`, `notes/midweek-term3.txt` | Wednesday grades, game lengths, after-school starts; the zone with the secondary schools' grades | s10 |

Check-time only (`check_inputs/`, never staged): seasons (pilot with and without travel, a five-team season, a
season that cannot fit, the zone, the zone with the registration export, the midweek zone), given schedules (clean,
bad, rough, statuses, the base for washouts and the editor, the hand draft and a slipped copy, midweek good and bad),
5 valid and 32 malformed constraint files plus pin and NFD files, two washout files, six editor scripts and the
candidate placement script, three pairs of convenor scripts. Truth (`truth/`, never staged): draws, check reports
and lines, show outputs and error lines, travel sheets, club printouts, washout results and candidates, editor
lines and files, merged schedules and conflict lists, fixture id lists.

## Product thinking

**Vision.** One season folder and a few text files are the whole truth about a season: the draw follows from them,
any schedule can be checked against them with a reason for every problem, the rules clubs ask for are lines anyone
can read, the search finds a legal and cheaper schedule within a stated effort, and every later change (rain,
requests, a second convenor) goes through tools that refuse to break a rule and can be taken back.

**Who uses it.** Graham (draws, rules, search, the editor), Mereana the joint convenor from August, centre
delegates (travel sheets), club secretaries (printouts), the zone committee and board (rules and decisions).

**Core domain model.** `Season` (grades, teams, venues, calendar, holidays, terms, travel, linked), `Grade` (legs,
school, max travel, later weekday and length), `Draw`/`Fixture` (id, round, date, home, away; byes), `Slot` (date,
start, venue, court), `Schedule` (fixtures with slot and status), `Problem` (code, fixture, team, detail), `Rule`
(line, weight, kind, teams, venues, dates), `Search` (seed, node counter, budget), `Washout`, `Edit` and its inverse,
`Merge` (base, ours, theirs, conflicts).

**Hard technical cores.**
- A constraint language with a hand-written lexer and parser that reports the first error at the exact line and
  character column, and set and date expressions with exact meaning (H8).
- A search over a whole zone season that stays under a counted node bound with zero hard problems, below a cost
  target, repeatable by seed (H18).
- Edits and undo/redo that restore the schedule byte for byte, statuses included (H1).
- A 3-way merge that is the same either way round and lists exactly the conflicts, including the reverts they cause
  (H7).

**Planted clashes (X).**
- **X1 (s4 → s8): automatic washout rescheduling.** The April zone meeting votes for the tool to move rained-off
  games into catch-up Saturdays by itself; after the 13 June washout the automatic move puts four Senior A North
  games on 15 August without asking the clubs, one defaults, and the board decides a convenor places catch-ups.
- **X2 (s1 → s6): clean names.** Everything in s1–s5 is clean NFC UTF-8 typed by Graham; the registration export is
  not.
- **X3 (s2 → s5): a search that only has to work on the pilot.** Greedy placement in id order leaves six zone games
  unplaced; plain backtracking does not finish.
- **X4 (s1/s2 → s10): Saturdays and 60 minutes.** Every rule assumes Saturday slots of one hour until the
  secondary schools' Wednesday grades arrive.

**Done at month 10.** `fg` draws a season, checks any schedule with a reason for each problem, reads the zone's
constraint file and points at mistakes exactly, schedules the whole zone within a node budget, reports travel and
club printouts, postpones washed-out games and proposes slots, edits with undo/redo, merges two convenors' copies,
and handles Wednesday grades with 40-minute games.

**Prompt guards.** Turn 1 of s1 says it is F# on .NET 8, packages only from the local feed in packages/ (xunit, the
test SDK, FSharp.Core), no parser or CSV libraries, no internet, and the specs are in docs/. No prompt asks for a
page, a service or a browser.

**Test surface.** `fg draw --season S --out F` (`draw grades= fixtures= byes=`; `error: grade G needs R rounds, has D
dates`, exit 2), `fg check --season S --schedule F [--constraints C] --report R` (`check hard=H soft=S cost=C`;
report `code,fixture,team,detail`), `fg schedule --season S --seed N --out F [--constraints C] [--stats] [--budget N]`
(`scheduled fixtures=F hard=H cost=C`, `stats nodes=N`, exit 3 when hard > 0), `fg constraints check|show --season S
FILE` (`constraints ok rules=R sets=S` / rule lines / `error line=L col=C code=CODE: ...`, exit 2), `fg travel`,
`fg club` (`error: no club NAME`, exit 2), `fg washout ... --washed W --out N [--candidates C]` (`washout washed=
moved= postponed=`), `fg edit ... --script F --out N` (one line per command), `fg merge --base B --ours O --theirs T
--out M --conflicts C` (`merge fixtures= changed= conflicts=`). `dotnet test` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **The draw and the checker** (add) | — | season folder, circle-method draw, check of a given schedule | pilot and 5-team draws; too many rounds; bad schedule rows; Graham's draft | docs/SEASON.md, docs/DRAW.md, docs/SCHEDULE.md, docs/CHECK.md, season/, schedules/draft-pilot.csv, notes/zone-brief.txt | xunit, test SDK, FSharp.Core |
| 2 | **Travel and a first schedule** (add) | — | TRAVEL/EARLY/LINK and cost; seeded search with --stats | travel rows and cost; own schedule hard 0, complete, repeatable | docs/TRAVEL.md, docs/SEARCH.md, exports/travel-2026.csv, exports/linked-2026.csv, notes/bridge-and-north.txt | — |
| 3 | **A language for the clubs' requests** (add) | H8 | .fgc files: show, check, error line and column; --constraints | 5 show truths; 32 malformed files; macron column; C/W rows | docs/CONSTRAINTS.md, constraints/pilot-2026.fgc, notes/constraints-wishlist.txt | — |
| 4 | **What the zone meeting asked for** (support (Northland centre delegates)) | — | travel sheet, club printout, automatic washouts, status column, pins | sheets; washouts moved/postponed; statuses; pins | docs/REPORTS.md, docs/WASHOUT.md, notes/zone-meeting-april.txt, washouts/2026-05-16.csv | — |
| 5 | **The whole zone** (optimise) | H18 | 801 games under 400,000 nodes, hard 0, cost < 75,000, --budget, same seed | own check hard 0; ids; nodes ≤ bound for 2 seeds; cost; budget; hand draft judged exactly | season-2026/, constraints/zone-2026.fgc, schedules/hand-draft-2026.csv, notes/full-season.txt | — |
| 6 | **The registration export** (reliability (field report of 11 May)) | — | read the export: BOM, CRLF, quotes, column order, trailing spaces, NFC everywhere | draw/check/travel/club equal the clean season; NFD constraint file; columns in code points | exports/teams-2026-05.csv, exports/zone-2026-mac.fgc, notes/field-report-may.txt | — |
| 7 | **Saturday requests in an editor** (add) | H1 | `fg edit` with script mode; move/swap/postpone; refusals with code; undo/redo | lines; files after undo 3, undo all (bytes), undo/redo, swap undo, refused-then-undo | docs/EDITOR.md, notes/editing.txt | — |
| 8 | **Catch-ups go back to a convenor** (remove) | — | washouts postpone only; --candidates; place in the editor | all postponed; candidates; editor places from candidates | docs/CANDIDATES.md, notes/catch-ups-incident.txt | — |
| 9 | **Two convenors, one schedule** (support (the joint convenor in Whangārei)) | H7 | `fg merge` 3-way, symmetric, conflicts CSV | 3 cases × both orders: merged and conflicts equal truth; lines | docs/MERGE.md, notes/second-convenor.txt | — |
| 10 | **Wednesday grades** (refactor (growth: the secondary schools' competition)) | — | weekday and game length per grade, Wednesday starts, after-school EARLY | midweek draw; 40-minute overlaps; schedule hard 0; travel sheet | docs/MIDWEEK.md, season-midweek/, notes/midweek-term3.txt | — |

Shape: two adds build the draw, the checker and a first search (s1–s2); the clubs' requests become a language
(s3, hard); the April zone meeting asks for sheets, printouts, pins and automatic washouts (s4, support); the whole
zone breaks the pilot search (s5, optimise, hard); the registration export breaks the readers (s6, reliability);
Saturday requests need an editor with undo (s7, hard); the 13 June incident takes automatic catch-ups away (s8,
remove); a joint convenor needs merges (s9, support, hard); the secondary schools' grades force the Saturday/60-minute
assumptions out (s10, refactor). Non-add beats: s4, s5, s6, s8, s9, s10.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The draw and the checker (add)
**Turn-1 intent:** wants the zone's fixture tool written in F# on .NET 8 as a command-line program `fg`: read a season folder as docs/SEASON.md says (CSV by header name, the calendar rules for Matariki weekend and school holidays), `fg draw --season DIR --out FILE` with the circle method, ids and byes of docs/DRAW.md (printing `draw grades=G fixtures=F byes=B`, refusing a grade that does not fit with `error: grade G needs R rounds, has D dates` and exit 2), and `fg check --season DIR --schedule FILE --report OUT` that checks a given schedule (docs/SCHEDULE.md) and writes every problem as docs/CHECK.md says, printing `check hard=H soft=S cost=C`. season/ is the pilot and schedules/draft-pilot.csv his hand draft. Packages only from the local feed in packages/ (xunit, the test SDK, FSharp.Core); no parser or CSV libraries; no internet.
**Deps:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400.
**Fixtures:** docs/SEASON.md, docs/DRAW.md, docs/SCHEDULE.md, docs/CHECK.md, season/, schedules/draft-pilot.csv, notes/zone-brief.txt.
**Hidden checks:** the pilot draw (pairings, home teams, Matariki Saturday skipped, Year 10 off in the school holidays, ids, byes) and a five-team two-leg draw equal truth; a grade needing 18 rounds on 17 Saturdays is refused with exit 2; a clean schedule gives `check hard=0`; a bad schedule (2 missing, an unknown id, a bye id, home/away swapped, a duplicate, a Matariki date, a moved date making a team play twice, court 9, an 08:00 start, `9am`, a venue that does not exist, Senior A Central at the arena, a double-booked court) gives exactly the truth's rows and count; Graham's draft gives its two rows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | season, draw, check |
| 2 | B? | Year 10 has a round on 4 July, the first Saturday of the holidays | school terms |
| 3 | B? | a game moved onto another team's court at the same hour is not reported | COURT |
| 4 | Q | why the 9-team grade has a bye row every round (explain only) | byes |
| 5 | T | xUnit tests for the circle method and every check code | tests |
| 6 | wrap | README: the folder, the commands, the codes | — |

### S2 — Travel and a first schedule (add)
**Turn-1 intent:** exports/travel-2026.csv and linked-2026.csv go into season/ as travel.csv and linked.csv; he wants the travel rules of docs/TRAVEL.md in `fg check` (TRAVEL, EARLY with the 30-minute warm-up and 07:00, LINK within the hour, and the cost: minutes plus 20 for the harbour bridge before 11) and `fg schedule --season DIR --seed N --out FILE` as docs/SEARCH.md says: every game placed with no hard rows and as little cost as it can, printing `scheduled fixtures=F hard=H cost=C` (exit 3 if hard rows remain), the same bytes for the same seed, and `--stats` printing `stats nodes=N` where a node is one attempt to put a game in a slot, because he wants to watch the effort.
**Fixtures:** docs/TRAVEL.md, docs/SEARCH.md, exports/travel-2026.csv, exports/linked-2026.csv, notes/bridge-and-north.txt.
**Hidden checks:** the clean schedule's cost line; a rough schedule's TRAVEL (a Kaitāia club game in Albany), EARLY (a 09:00 premier start for Kaitāia) and LINK rows and line equal truth; the product's own pilot schedule has `check hard=0` by its own check, contains exactly the 190 draw games, is byte-identical for the same seed, and prints `scheduled fixtures=190 hard=0`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | travel rules, cost, search |
| 2 | B? | the cost charges the bridge for a 14:00 game | bridge before 11 |
| 3 | B? | two runs with seed 7 gave different files | determinism |
| 4 | L | why the search places the most constrained games first (explain only) | design |
| 5 | T | tests: every schedule the search writes passes the checker | tests |
| 6 | wrap | README: travel and the search | — |

### S3 — A language for the clubs' requests (add)
**Hard part:** the clubs' requests must become a small language that Graham, and later a secretary, can write at
11 pm, and the tool must be exact both about what a line means and where a mistake is. Graham sees it fail as: an
error after "Ōtāhuhu Ngā Hau e Whā" reported four columns too far right (bytes, not characters), or one column off
after a tab; `grade "P" + grade "C1" & region "Northland"` read left to right so every premier team outside Northland
is dropped; "weekend of holiday King's Birthday" taken as the Monday only, or `in school holidays` including the
Matariki Saturday that is not a season date anyway; `"Kotare Netball Club"` without its macron silently matching
nothing instead of E_UNKNOWN; a stray `;` at the end of a line reported as an unknown set because parsing started
before tokenising finished. The check reads `show` for five valid files (sets, dates, layout with BOM/CRLF/tabs,
apart rules, the pilot file) against truth, runs 32 malformed files for the exact `line`, `col` and `code`, and
checks the C and W rows and cost on given schedules.
**Turn-1 intent:** the clubs' requests (notes/constraints-wishlist.txt) as a constraint language exactly as docs/CONSTRAINTS.md says, with a hand-written tokenizer and parser (no parser libraries): `fg constraints check --season DIR FILE` printing `constraints ok rules=R sets=S` or the first error as `error line=L col=C code=CODE: message` with exit 2 (columns in characters as written), `fg constraints show --season DIR FILE` printing one canonical line per rule with teams, venues and season dates expanded, and `--constraints FILE` on check (C and W rows, soft weights in the cost) and schedule. He tests it with a folder of good files and a folder of broken ones; constraints/pilot-2026.fgc is his first file.
**Fixtures:** docs/CONSTRAINTS.md, constraints/pilot-2026.fgc, notes/constraints-wishlist.txt.
**Hidden checks:** show of five valid files equals truth; the valid folder's `constraints ok` lines; 32 malformed files give the truth's line, column and code (E_CHAR, E_STRING, E_TIME, E_DATE, E_RANGE, E_UNKNOWN for a club without its macron, a misspelt venue, holiday, region and team, E_DUPLICATE, E_SYNTAX at end of line and at extra tokens, E_EMPTY, tokens before grammar); the macron, BOM/CRLF and token-first files on their own; the rough and clean pilot schedules with the pilot rules give the truth's rows and line; a schedule made with the rules has no hard rows by the product's own check.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | language, show, errors, --constraints |
| 2 | B? | an error after "Ōtāhuhu" points four columns too far right | code-point columns |
| 3 | B? | `a + b & c` kept premier teams from Auckland out | precedence |
| 4 | B? | King's Birthday weekend came out as only the Monday | weekend of holiday |
| 5 | T | a folder of broken files with their expected error lines | tests |
| 6 | wrap | README: the language with examples | — |

### S4 — What the zone meeting asked for (support (Northland centre delegates))
**Turn-1 intent:** the April zone meeting's actions (notes/zone-meeting-april.txt): `fg travel` (a sheet per team) and `fg club` (every game and bye of a club's teams, `error: no club NAME` exit 2) as docs/REPORTS.md says; schedule files get a status column (MOVED, POSTPONED) and `fg washout --season DIR --schedule FILE --washed WASHED --out NEW [--constraints FILE]` reschedules rained-off games automatically into the catch-up Saturdays, first slot that breaks no hard rule, else POSTPONED, printing `washout washed=W moved=M postponed=P`, as the delegates voted and docs/WASHOUT.md says; and `pin` rules for the two streamed premier games.
**Fixtures:** docs/REPORTS.md, docs/WASHOUT.md, notes/zone-meeting-april.txt, washouts/2026-05-16.csv.
**Hidden checks:** the pilot travel sheet and two club printouts (with byes) equal truth; an unknown club is refused; two washout files (13 June at Pōhutukawa and the Mānuka afternoon; a May washout plus late-season closures where one game cannot be placed) give the truth's schedule and line (after s8: all postponed); statuses (a POSTPONED game skipped, MOVED to a spare Saturday fine, MOVED to Matariki Saturday a DATE problem); pins shown and checked; a pin of a game not in the draw refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | sheets, printouts, washouts, pins |
| 2 | B? | a washed game went to a court that was itself washed out | washed slots |
| 3 | B? | the club printout leaves out byes | byes |
| 4 | Q | how many catch-up Saturdays each grade has left (read, explain) | use |
| 5 | T | tests for the washout order and the status rules | tests |
| 6 | wrap | README: reports and washouts | — |

### S5 — The whole zone (optimise)
**Hard part:** the zone season is 801 games of 120 teams in ten grades on five venues with the zone's rules
(school grades done by 12, closures, far north teams home by dark, shared coaches, two pinned streams), and the
pilot's search either leaves games unplaced or never finishes. Graham sees it fail as: six Year 9 and Year 11 games
with no slot left before noon (2 and 16 May, 13 June when Rānui is closed) because the search placed them last in
id order; a backtracking search whose node count passes
millions on the first Saturday; a schedule that is legal but costs more than his own hand draft; a different file
every run with the same seed. The check runs the product's search on the zone with zone-2026.fgc for two seeds and
judges it by the product's own check (validated in s1–s4 and here on his hand draft and a slipped copy, exactly),
completeness, `stats nodes` ≤ 400,000, cost < 75,000, same bytes for the same seed, and a budget of 20,000 nodes
being respected.
**Turn-1 intent:** the whole zone (season-2026/, constraints/zone-2026.fgc, notes/full-season.txt): `fg schedule` must place all 801 games with no hard rows, cost under 75,000 (his legal hand draft schedules/hand-draft-2026.csv costs 78,817), at most 400,000 nodes as `--stats` prints them (`stats nodes=N`, a node is one attempt to put a game in a slot) for any seed, the same bytes for the same seed, and a new `--budget N` that stops at N nodes and writes the best it has (exit 3 if hard rows remain).
**Fixtures:** season-2026/, constraints/zone-2026.fgc, schedules/hand-draft-2026.csv, notes/full-season.txt.
**Hidden checks:** product schedule (seed 1) with zone-2026.fgc: `check hard=0` by its own check, the 801 ids, nodes ≤ 400,000 (seed 1 and 2), cost < 75,000, byte-identical twice; `--budget 20000` reports ≤ 20,000 nodes; the hand draft's line is exactly `check hard=0 soft=173 cost=78817`; a slipped copy's report equals truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | search at zone size |
| 2 | B? | seed 2 used 3 million nodes on 13 June | bound for every seed |
| 3 | B? | the budget run printed nodes=20003 | budget |
| 4 | L | which games make 13 June hard (explain only) | design |
| 5 | T | a test that runs the zone and asserts the three targets | tests |
| 6 | wrap | README: targets and how the search meets them | — |

### S6 — The registration export (reliability (field report of 11 May))
**Turn-1 intent:** the zone office now sends teams.csv straight from the registration system (exports/teams-2026-05.csv; notes/field-report-may.txt): UTF-8 BOM, CRLF, every field quoted, columns in another order with extra ones, trailing spaces, blank lines, macrons decomposed (NFD); with it as season-2026/teams.csv every Whangārei and Kaitāia team got TRAVEL rows and the Ōtāhuhu printout was empty, and his zone file re-saved on a Mac (exports/zone-2026-mac.fgc) gave E_UNKNOWN. Every name from any file or the command line is compared after NFC and trimming; error columns still count code points as written.
**Fixtures:** exports/teams-2026-05.csv, exports/zone-2026-mac.fgc, notes/field-report-may.txt.
**Hidden checks:** with the export as teams.csv: the draw, the hand draft's check line, the travel sheet and two club printouts (a name with trailing spaces, a name typed in NFC) equal the clean season's truth; the zone schedule still has no hard rows; the NFD zone file shows exactly like the NFC one; an NFD file's error column counts decomposed letters as two; a misspelt venue in an NFD file is found at its column.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | robust reading, NFC |
| 2 | B? | "Glenfield Ruru Netball " has no teams | trimming |
| 3 | B? | the Mac file's error column is now right but its names are unknown | NFC in the language |
| 4 | T | tests with the export and an NFD constraint file | tests |
| 5 | wrap | README: what files the tool accepts | — |

### S7 — Saturday requests in an editor (add)
**Hard part:** every edit and its undo must leave exactly the schedule it should, and Graham tests that by bytes.
He sees it fail as: undoing a swap puts back one game and leaves the other in its new slot; undoing a move of a
postponed game leaves it MOVED instead of POSTPONED; `undo` after a refused edit takes back the edit before it; a
new edit after an undo and then `redo` puts back the old edit on top; undoing everything gives a file with the
rows in another order or the status column dropped. The check runs scripts of a Saturday's requests on the zone
schedule with zone-2026.fgc: the printed lines, the file after the edits, after undo 3, after undo 99 (equal to the
starting file byte for byte), after undo 5 and redo 2, after a swap and its undo, and after a refused edit and an
undo.
**Turn-1 intent:** Saturday morning requests (notes/editing.txt): `fg edit --season DIR --schedule FILE [--constraints FILE]` as docs/EDITOR.md says: interactive with a `fg> ` prompt, and a script mode `--script FILE --out FILE` (he tests with scripts) that prints exactly one line per command (`ok move ID`, `ok swap A B`, `ok postpone ID`, `refused move ID code=CODE`, `error unknown fixture ID`, `undone K`, `redone K`); moves, swaps and postpones refused when they add a hard row (code of the first new row), undo/redo of whole edits restoring status too, and undoing everything giving back the starting file byte for byte.
**Fixtures:** docs/EDITOR.md, notes/editing.txt.
**Hidden checks:** the Saturday script's 14 lines (a court clash refused, the far-north `not after 13:00` rule C19, court 7 of a six-court venue, an unknown game, undo 2 over a postpone-and-move, redo 0 after a new edit, a travel rule C20 on a swap, a swap with a postponed game) and its file; undo 3; undo 99 equals the starting file exactly; undo 5 + redo 2; swap + undo; refused + undo.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | editor, script mode, undo/redo |
| 2 | B? | undo of a swap left one game moved | whole edits |
| 3 | B? | undo after a refused move took back the move before | refused not on the stack |
| 4 | Q | what the editor will say to moving C1-06-1 to 14:00 (read, explain) | use |
| 5 | T | property test: any script followed by undo-all gives the start back | tests |
| 6 | wrap | README: the editor | — |

### S8 — Catch-ups go back to a convenor (remove)
**Turn-1 intent:** after 13 June (notes/catch-ups-incident.txt: the automatic reschedule put four Senior A North games on 15 August without asking; one club defaulted) the board decided catch-ups are agreed by a convenor: from 1 August `fg washout` moves nothing, marks every washed game POSTPONED and prints `washout washed=W moved=0 postponed=W`, and `--candidates OUT` proposes up to three slots per game as docs/CANDIDATES.md says; the editor's `move` places a postponed game.
**Fixtures:** docs/CANDIDATES.md, notes/catch-ups-incident.txt.
**Hidden checks:** the 13 June washout postpones all four games; the two-date washout's line; candidates for both washouts equal truth (one per start and venue, washed slots never offered); a script placing three postponed games from their first candidates gives ok, ok, refused (two proposals shared a court).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | postpone and propose |
| 2 | B? | the candidates offered court 1, 2 and 3 of the same slot | one per start and venue |
| 3 | B? | the README still describes automatic rescheduling | remove fully |
| 4 | wrap | README: catch-ups | — |

### S9 — Two convenors, one schedule (support (the joint convenor in Whangārei))
**Hard part:** two people edit copies of the published schedule all week and merge on Friday, and the result must
not depend on whose copy is "ours". Graham sees it fail as: the merge keeps Mereana's version of a game they both
moved (or his, depending on the order); two games moved into the same free court both kept; reverting one
conflicting game into its old slot silently double-books the game that took that slot, so the conflict list misses
the chain; the same team given two games on a catch-up Saturday by two different postponements. The check builds
both copies with the editor from the same base and scripts, merges in both orders, and compares the merged schedule
and the conflict list with truth for a clean case, a mixed case (EDIT, an identical edit, COURT, TEAM, disjoint
edits) and a revert cascade.
**Turn-1 intent:** Mereana in Whangārei is joint convenor (notes/second-convenor.txt): `fg merge --season DIR --base B --ours O --theirs T --out MERGED --conflicts CONFLICTS` as docs/MERGE.md says: per-game 3-way, then COURT and TEAM groups reverted to base until nothing changes, conflicts CSV `id,kind,with`, the line `merge fixtures=N changed=X conflicts=K`, and the same output whichever copy is ours. He tests it by running two editor scripts from the same base and merging both ways.
**Fixtures:** docs/MERGE.md, notes/second-convenor.txt.
**Hidden checks:** clean, mixed and cascade cases × both orders: merged schedules and conflict lists equal truth; the three merge lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | merge, conflicts |
| 2 | B? | merging the other way round gave a different file | symmetry |
| 3 | B? | a reverted game landed on a court someone else had taken | cascades |
| 4 | T | tests: merge(a,b) = merge(b,a) on random editor scripts | tests |
| 5 | wrap | README: the Friday merge | — |

### S10 — Wednesday grades (refactor (growth: the secondary schools' competition))
**Turn-1 intent:** the zone has taken over the secondary schools' Wednesday competition for term 3 (notes/midweek-term3.txt; season-midweek/): grades get a weekday and a game length (40 minutes), venues Wednesday start times every 20 minutes, the calendar Wednesdays, and EARLY after school, as docs/MIDWEEK.md says; the code assumes Saturdays and 60 minutes in many places, and next year brings Tuesdays and more grades. Everything about Saturday seasons stays exactly as it is.
**Fixtures:** docs/MIDWEEK.md, season-midweek/, notes/midweek-term3.txt.
**Hidden checks:** the midweek draw (Saturday grades unchanged, Wednesday grades on term 3 Wednesdays) equals truth; a bad midweek schedule (40-minute games 20 minutes apart on one court, 40 minutes apart not a problem, a game before school is out, a Wednesday game at a Saturday-only venue) gives the truth's rows and line; a good one its line; the product schedules the midweek season with no hard rows and every game; the travel sheet ignores Wednesday leaving times.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | weekday, length |
| 2 | B? | two 40-minute games 40 minutes apart were called a clash | overlap by length |
| 3 | B? | the bridge was charged on a Wednesday | Saturday only |
| 4 | refactor | one slot model (weekday, start, length) instead of Saturday hours | structure |
| 5 | wrap | README: midweek | — |

## Concerns

- **Web:** none. Command-line programs and files.
- **Real data:** none. Everything is generated by `gen/fggen.py`: the zone (Te Raki Netball Zone), its 22 clubs and
  five venues are fictional; town and suburb names are real places used as travel origins; travel minutes are
  computed from approximate coordinates, not taken from a map service. Netball Northern Zone (the real body at this
  level) is not named, per the fictional-organisations rule. The people named (Graham, Mereana) are fictional. NZ
  public holidays 2026 and the 2026 state school terms are public facts.
- **Removal story:** automatic washout rescheduling (planted at the April zone meeting in s4) goes after the
  13 June incident: an automatic move nobody agreed to, a default, a club driving three hours; the board decides a
  convenor places catch-ups with the tool's proposals. Not a policy rewrite: an incident and a human review.
- **Spec leniency:** the search is never compared with one schedule: it is judged by the product's own check (whose
  exactness is tested on given schedules in s1–s6), completeness, the node bound, the cost target and determinism.
  Node counting is the product's own report against a definition in docs/SEARCH.md.
- **Removed-feature specs:** s4's washout schedule and line specs accept the s4 result or the s8 one (all
  postponed); notes on the specs name s8.
- **Model conventions** the checks depend on are all in Graham's docs: the circle method and ids, report rows and
  order, travel and cost, the language with error positions and `show`, washout order, editor lines, merge rules.
