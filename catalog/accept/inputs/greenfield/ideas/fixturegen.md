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
| 1 | **The draw and the checker** (add) | — | season folder, circle-method draw; later turn: check of a given schedule | pilot and 5-team draws; too many rounds; bad schedule rows; Graham's draft | docs/SEASON.md, docs/DRAW.md, docs/SCHEDULE.md, docs/CHECK.md, season/, schedules/draft-pilot.csv, notes/zone-brief.txt | xunit, test SDK, FSharp.Core |
| 2 | **Travel and a first schedule** (add) | — | `fg check` learns travel, early starts, linked teams and cost; later turns: seeded search, several seeds, cost breakdown | travel rows and cost; own schedule hard 0, complete, repeatable | docs/TRAVEL.md, docs/SEARCH.md, exports/travel-2026.csv, exports/linked-2026.csv, notes/bridge-and-north.txt | — |
| 3 | **A language for the clubs' requests** (add) | H8 | .fgc files: show and check, error line and column; later turns: --constraints on check, on schedule, report per rule | 5 show truths; 32 malformed files; macron column; C/W rows | docs/CONSTRAINTS.md, constraints/pilot-2026.fgc, notes/constraints-wishlist.txt | — |
| 4 | **What the zone meeting asked for** (support (Northland centre delegates)) | — | automatic washouts, status column; later turns: travel sheet and club printout, pins | sheets; washouts moved/postponed; statuses; pins | docs/REPORTS.md, docs/WASHOUT.md, notes/zone-meeting-april.txt, washouts/2026-05-16.csv | — |
| 5 | **The whole zone** (optimise) | H18 | 801 games, hard 0, under 400,000 nodes for any seed; later turns: cost < 75,000, --budget, re-plan from a date | own check hard 0; ids; nodes ≤ bound for 2 seeds; cost; budget; hand draft judged exactly | season-2026/, constraints/zone-2026.fgc, schedules/hand-draft-2026.csv, notes/full-season.txt | — |
| 6 | **The registration export** (reliability (field report of 11 May)) | — | read the registration export as it comes: same draw, check, schedule, travel sheets; later turns: typed names, the Mac zone file, comparing two exports | draw/check/travel/club equal the clean season; NFD constraint file; columns in code points | exports/teams-2026-05.csv, exports/zone-2026-mac.fgc, notes/field-report-may.txt | — |
| 7 | **Saturday requests in an editor** (add) | H1 | `fg edit` on a script: edits, refusals with code, undo/redo; later turns: the prompt, finding games and free slots, explained refusals | lines; files after undo 3, undo all (bytes), undo/redo, swap undo, refused-then-undo | docs/EDITOR.md, notes/editing.txt | — |
| 8 | **Catch-ups go back to a convenor** (remove) | — | washouts postpone only; later turns: --candidates, proposals in the editor, call sheet per club | all postponed; candidates; editor places from candidates | docs/CANDIDATES.md, notes/catch-ups-incident.txt | — |
| 9 | **Two convenors, one schedule** (support (the joint convenor in Whangārei)) | H7 | `fg merge` of two copies against the published one, same either way; later turns: settling conflicts, change list per club | 3 cases × both orders: merged and conflicts equal truth; lines | docs/MERGE.md, notes/second-convenor.txt | — |
| 10 | **Wednesday grades** (refactor (growth: the secondary schools' competition)) | — | the draw on each grade's weekday; later turns: checker for 40-minute Wednesday games, one slot model, scheduling both days, travel and washouts | midweek draw; 40-minute overlaps; schedule hard 0; travel sheet | docs/MIDWEEK.md, season-midweek/, notes/midweek-term3.txt | — |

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
**Turn-1 intent:** Graham is writing `fg`, the zone's fixture tool, because the committee wants the pilot grades drawn and placed by March, with problems caught before the clubs see them (notes/zone-brief.txt); F# on .NET 8, offline, packages from packages/, no CSV libraries. First slice: read a season folder as docs/SEASON.md says and `fg draw --season DIR --out FILE` as docs/DRAW.md says, with its summary line and the refusal of a grade that does not fit. season/ is the pilot.
**Deps:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400.
**Fixtures:** docs/SEASON.md, docs/DRAW.md, docs/SCHEDULE.md, docs/CHECK.md, season/, schedules/draft-pilot.csv, notes/zone-brief.txt.
**Hidden checks:** the pilot draw (pairings, home teams, Matariki Saturday skipped, Year 10 off in the school holidays, ids, byes) and a five-team two-leg draw equal truth; a grade needing 18 rounds on 17 Saturdays is refused with exit 2; (R_check; rule, turn 3) a clean schedule gives `check hard=0`; a bad schedule (2 missing, an unknown id, a bye id, home/away swapped, a duplicate, a Matariki date, a moved date making a team play twice, court 9, an 08:00 start, `9am`, a venue that does not exist, Senior A Central at the arena, a double-booked court) gives exactly the truth's rows and count; Graham's draft gives its two rows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | season, draw |
| 2 | B? | Year 10 has a round on 4 July, the first Saturday of the holidays | school terms |
| 3 | add | his own hand draft (schedules/draft-pilot.csv) needs checking: `fg check --season DIR --schedule FILE --report OUT` as docs/SCHEDULE.md and docs/CHECK.md say, every problem as a row and the `check hard=H soft=S cost=C` line (R_check) | checker |
| 4 | B? | a game moved onto another team's court at the same hour is not reported | COURT |
| 5 | Q | why the 9-team grade has a bye row every round (explain only) | byes |
| 6 | T | xUnit tests for the circle method and every check code | tests |
| 7 | wrap | README: the folder, the commands, the codes | — |

### S2 — Travel and a first schedule (add)
**Turn-1 intent:** exports/travel-2026.csv and linked-2026.csv go into season/ as travel.csv and linked.csv (the
zone's own driving sheet, notes to himself in notes/bridge-and-north.txt), and `fg check` learns the travel rules and
the cost of docs/TRAVEL.md, because a draft that looks tidy can still put a Kaitāia team on the road at five in the
morning.
**Fixtures:** docs/TRAVEL.md, docs/SEARCH.md, exports/travel-2026.csv, exports/linked-2026.csv, notes/bridge-and-north.txt.
**Hidden checks:** the clean schedule's cost line; a rough schedule's TRAVEL (a Kaitāia club game in Albany), EARLY (a 09:00 premier start for Kaitāia) and LINK rows and line equal truth; (R_schedule; rule, turn 3) the product's own pilot schedule has `check hard=0` by its own check, contains exactly the 190 draw games, is byte-identical for the same seed, and prints `scheduled fixtures=190 hard=0`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | travel rules, cost, search |
| 2 | B? | the cost charges the bridge for a 14:00 game | bridge before 11 |
| 3 | add | now the tool places the games itself: `fg schedule --season DIR --seed N --out FILE` with `--stats`, as docs/SEARCH.md says, no hard rows and as little cost as it can (R_schedule) | search |
| 4 | B? | two runs with seed 7 gave different files | determinism |
| 5 | add | one seed is one opinion: run a range of seeds in one go, keep the cheapest legal schedule and print a line per seed with its cost and nodes (no spec) | multi-start |
| 6 | add | where the cost comes from: a breakdown of any schedule's cost by grade and by Saturday, the bridge surcharge on its own, and the ten dearest games, so he knows what to argue about (no spec) | cost report |
| 7 | Q | why the search places the most constrained games first (explain only) | design |
| 8 | T | tests: every schedule the search writes passes the checker | tests |
| 9 | wrap | README: travel and the search | — |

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
**Turn-1 intent:** the clubs' requests (notes/constraints-wishlist.txt) become a small constraint language: `fg
constraints check` and `fg constraints show` read a .fgc file by the tokens, grammar and show format of
docs/CONSTRAINTS.md, with a hand-written tokenizer and parser (no parser libraries), and either say what each line
means or point at the first mistake by line and column. This step is only the language; nothing uses the rules yet. He
tests it with a folder of good files and a folder of broken ones; constraints/pilot-2026.fgc is his first file.
**Fixtures:** docs/CONSTRAINTS.md, constraints/pilot-2026.fgc, notes/constraints-wishlist.txt.
**Hidden checks:** show of five valid files equals truth; the valid folder's `constraints ok` lines; 32 malformed files give the truth's line, column and code (E_CHAR, E_STRING, E_TIME, E_DATE, E_RANGE, E_UNKNOWN for a club without its macron, a misspelt venue, holiday, region and team, E_DUPLICATE, E_SYNTAX at end of line and at extra tokens, E_EMPTY, tokens before grammar); the macron, BOM/CRLF and token-first files on their own; (R_rules_check; rule, turn 3) the rough and clean pilot schedules with the pilot rules give the truth's rows and line; (R_rules_schedule; rule, turn 5) a schedule made with the rules has no hard rows by the product's own check.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | language, show, errors, --constraints |
| 2 | B? | an error after "Ōtāhuhu" points four columns too far right | code-point columns |
| 3 | add | the checker obeys the file: `--constraints FILE` on `fg check`, with the C and W rows, the soft count and the weights in the cost as the meaning part of docs/CONSTRAINTS.md says (R_rules_check) | C and W rows |
| 4 | B? | `a + b & c` kept premier teams from Auckland out | precedence |
| 5 | add | the search obeys it too: `--constraints FILE` on `fg schedule`, hard rules never broken, soft ones weighed against the minutes (R_rules_schedule) | search with rules |
| 6 | B? | King's Birthday weekend came out as only the Monday | weekend of holiday |
| 7 | add | clubs ask what became of their request: a report for a schedule and a rules file with one line per rule, how many games it touched, how many broke it and what that cost, and the rules that never matched any game marked as such (no spec) | rule report |
| 8 | T | a folder of broken files with their expected error lines | tests |
| 9 | wrap | README: the language with examples | — |

### S4 — What the zone meeting asked for (support (Northland centre delegates))
**Turn-1 intent:** the zone meeting of 8 April voted for rained-off games to be rescheduled automatically, first free
slot on the catch-up Saturdays. Schedule files get a status column (MOVED, POSTPONED), and `fg washout --season DIR
--schedule FILE --washed WASHED --out NEW [--constraints FILE]` places the washed games as the first two parts of
docs/WASHOUT.md say, keeping the travel rules and the clubs' hard rules (the rules file `fg check --constraints`
reads). washouts/2026-05-16.csv is the first one.
**Fixtures:** docs/REPORTS.md, docs/WASHOUT.md, notes/zone-meeting-april.txt, washouts/2026-05-16.csv.
**Hidden checks:** (R_reports; rule, turn 3) the pilot travel sheet and two club printouts (with byes) equal truth; an unknown club is refused; two washout files (13 June at Pōhutukawa and the Mānuka afternoon; a May washout plus late-season closures where one game cannot be placed) give the truth's schedule and line (after s8: all postponed); statuses (a POSTPONED game skipped, MOVED to a spare Saturday fine, MOVED to Matariki Saturday a DATE problem); (R_pins; rule, turn 5) pins shown and checked; a pin of a game not in the draw refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | washouts, status column |
| 2 | B? | a washed game went to a court that was itself washed out | washed slots |
| 3 | add | the Northland delegates' asks: `fg travel` (a sheet per team) and `fg club` (every game and bye of a club's teams, an unknown club refused) as docs/REPORTS.md says (R_reports) | reports |
| 4 | B? | the club printout leaves out byes | byes |
| 5 | add | the regional channel streams two premier games a month: `pin` rules as docs/WASHOUT.md says (R_pins) | pins |
| 6 | Q | how many catch-up Saturdays each grade has left (read, explain) | use |
| 7 | T | tests for the washout order and the status rules | tests |
| 8 | wrap | README: reports and washouts | — |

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
**Turn-1 intent:** now the whole zone: season-2026/ (ten grades, 120 teams, 801 games) with constraints/zone-2026.fgc,
where the pilot search walked in and did not come back. `fg schedule --constraints` must place all 801 games with no
hard rows, the two games pinned for the regional channel's stream (`pin` lines, docs/WASHOUT.md) included, in at most
400,000 nodes as `--stats` counts them, whatever the seed. `fg check` should go on judging it:
schedules/hand-draft-2026.csv is his own legal draft.
**Fixtures:** season-2026/, constraints/zone-2026.fgc, schedules/hand-draft-2026.csv, notes/full-season.txt.
**Hidden checks:** product schedule (seed 1) with zone-2026.fgc: `check hard=0` by its own check, the 801 ids, nodes ≤ 400,000 (seed 1 and 2), (R_cost_target; rule, turn 3) cost < 75,000; byte-identical twice; (R_budget; rule, turn 4) `--budget 20000` reports ≤ 20,000 nodes; the hand draft's line is exactly `check hard=0 soft=173 cost=78817`; a slipped copy's report equals truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | search at zone size |
| 2 | B? | seed 2 used 3 million nodes on 13 June | bound for every seed |
| 3 | L | legal is not good enough: his hand draft costs 78,817 and took two weekends; the search must come in under 75,000 within the same node limit (notes/full-season.txt) (R_cost_target) | cost target |
| 4 | add | some evenings he only wants a quick look: `--budget N` stops at N nodes and writes the best it has, exit 3 if that still has hard rows (R_budget) | budget |
| 5 | B? | the budget run printed nodes=20003 | budget |
| 6 | add | the season has started: take an existing schedule and a date, leave every game before that date exactly where it is and search only the rest, so he can redo the second half in June (no spec) | re-plan from a date |
| 7 | Q | which games make 13 June hard (explain only) | design |
| 8 | T | a test that runs the zone and asserts the targets | tests |
| 9 | wrap | README: targets and how the search meets them | — |

### S6 — The registration export (reliability (field report of 11 May))
**Turn-1 intent:** the zone office now sends teams.csv straight from the registration system,
exports/teams-2026-05.csv, and will every month. Put in as season-2026/teams.csv it broke things on the first try:
every Whangārei and Kaitāia team got TRAVEL rows in the check of his hand draft and the `fg travel` sheets
(docs/REPORTS.md) were off. `fg` must read that file as it comes, whatever the registration system does to it, and
give the same draw, check line, schedule and travel sheets as his own clean teams.csv.
**Fixtures:** exports/teams-2026-05.csv, exports/zone-2026-mac.fgc, notes/field-report-may.txt.
**Hidden checks:** with the export as teams.csv: the draw, the hand draft's check line, the travel sheet and (R_typed_names; rule, turn 3) two club printouts (a name with trailing spaces, a name typed in NFC) equal the clean season's truth; the zone schedule still has no hard rows; (R_mac_file; rule, turn 4) the NFD zone file shows exactly like the NFC one; an NFD file's error column counts decomposed letters as two; a misspelt venue in an NFD file is found at its column.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | robust reading, NFC |
| 2 | B? | "Glenfield Ruru Netball " has no teams | trimming |
| 3 | add | typed names next: `fg club` for Ōtāhuhu came out empty when he typed the name himself; a name typed on the command line finds its club however the macrons are stored, spaces or not (R_typed_names) | NFC on the command line |
| 4 | support | the secretary re-saved his zone file on a Mac (exports/zone-2026-mac.fgc) and it gave E_UNKNOWN on Kōwhai Arena: it must mean the same as the original, error columns still counted in characters as written in the file (notes/field-report-may.txt) (R_mac_file) | NFC in the language |
| 5 | B? | the Mac file's error column is now right but its names are unknown | NFC in the language |
| 6 | add | before he swaps in next month's export he wants to see what the office changed: compare two teams.csv files, teams added, gone, renamed, moved to another grade, club or base, real changes only and not the spelling of macrons, and which grades' draws that would alter (no spec) | compare exports |
| 7 | T | tests with the export and an NFD constraint file | tests |
| 8 | wrap | README: what files the tool accepts | — |

### S7 — Saturday requests in an editor (add)
**Hard part:** every edit and its undo must leave exactly the schedule it should, and Graham tests that by bytes.
He sees it fail as: undoing a swap puts back one game and leaves the other in its new slot; undoing a move of a
postponed game leaves it MOVED instead of POSTPONED; `undo` after a refused edit takes back the edit before it; a
new edit after an undo and then `redo` puts back the old edit on top; undoing everything gives a file with the
rows in another order or the status column dropped. The check runs scripts of a Saturday's requests on the zone
schedule with zone-2026.fgc: the printed lines, the file after the edits, after undo 3, after undo 99 (equal to the
starting file byte for byte), after undo 5 and redo 2, after a swap and its undo, and after a refused edit and an
undo.
**Turn-1 intent:** every Saturday morning a dozen requests come in and he has been editing the CSV by hand and
breaking things. `fg edit` replays a script of edits on a schedule: `fg edit --season DIR --schedule FILE
[--constraints FILE] --script FILE --out FILE`, with the commands of docs/EDITOR.md and one line per command. An edit
that would add a hard row is refused, and edits can be undone and redone, undoing everything giving back the starting
file byte for byte. Scripts only for now; that is how he tests.
**Fixtures:** docs/EDITOR.md, notes/editing.txt.
**Hidden checks:** the Saturday script's 14 lines (a court clash refused, the far-north `not after 13:00` rule C19, court 7 of a six-court venue, an unknown game, undo 2 over a postpone-and-move, redo 0 after a new edit, a travel rule C20 on a swap, a swap with a postponed game) and its file; undo 3; undo 99 equals the starting file exactly; undo 5 + redo 2; swap + undo; refused + undo.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | editor, script mode, undo/redo |
| 2 | B? | undo of a swap left one game moved | whole edits |
| 3 | add | now he wants to sit at it: without `--script` a `fg> ` prompt with the same commands plus `check`, `save FILE` and `quit` (docs/EDITOR.md), and a warning when he quits with unsaved edits (no spec) | interactive mode |
| 4 | B? | undo after a refused move took back the move before | refused not on the stack |
| 5 | add | a club rings and says "our ten o'clock at Mānuka", not an id: in the editor, list the games of a team, club, date or venue with their ids, and the free slots on a date and venue (no spec) | finding games and slots |
| 6 | add | a refusal should say what is in the way: which game holds the court or which rule and line, and the nearest slots on that date where the move would go through (no spec) | explained refusals |
| 7 | Q | what the editor will say to moving C1-06-1 to 14:00 (read, explain) | use |
| 8 | T | property test: any script followed by undo-all gives the start back | tests |
| 9 | wrap | README: the editor | — |

### S8 — Catch-ups go back to a convenor (remove)
**Turn-1 intent:** after 13 June the automatic reschedule put four Senior A North games on 15 August without asking
anyone; one club only saw it on the printout and defaulted. The board decided that catch-ups are agreed by a convenor,
so the automatic moving comes out of `fg washout` from 1 August: every washed game is marked POSTPONED in its old
slot, nothing moves, and the line reads `washout washed=W moved=0 postponed=W`. The convenor places a postponed game
with `move` in the editor. Schedules that already have MOVED games must stay valid.
**Fixtures:** docs/CANDIDATES.md, notes/catch-ups-incident.txt.
**Hidden checks:** the 13 June washout postpones all four games; the two-date washout's line; (R_candidates; rule, turn 3) candidates for both washouts equal truth (one per start and venue, washed slots never offered); a script placing three postponed games from their first candidates gives ok, ok, refused (two proposals shared a court).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | postpone and propose |
| 2 | B? | the README still describes automatic rescheduling | remove fully |
| 3 | add | the convenor should not start from a blank page: `--candidates OUT` proposes up to three slots per postponed game as docs/CANDIDATES.md says (R_candidates) | proposals |
| 4 | B? | the candidates offered court 1, 2 and 3 of the same slot | one per start and venue |
| 5 | add | in the editor: ask for the proposals of one postponed game, worked out against the schedule as it is at that moment, and place the one both clubs agreed to; it undoes like any other edit (no spec) | candidates in the editor |
| 6 | add | the phone round: a sheet per club of its postponed games, the other club and the proposed slots with when the team would have to leave home, so he can ring both sides with it in hand (no spec) | call sheet |
| 7 | T | a test that no washout ever changes a date or a court | tests |
| 8 | wrap | README: catch-ups | — |

### S9 — Two convenors, one schedule (support (the joint convenor in Whangārei))
**Hard part:** two people edit copies of the published schedule all week and merge on Friday, and the result must
not depend on whose copy is "ours". Graham sees it fail as: the merge keeps Mereana's version of a game they both
moved (or his, depending on the order); two games moved into the same free court both kept; reverting one
conflicting game into its old slot silently double-books the game that took that slot, so the conflict list misses
the chain; the same team given two games on a catch-up Saturday by two different postponements. The check builds
both copies with the editor from the same base and scripts, merges in both orders, and compares the merged schedule
and the conflict list with truth for a clean case, a mixed case (EDIT, an identical edit, COURT, TEAM, disjoint
edits) and a revert cascade.
**Turn-1 intent:** Mereana in Whangārei is joint convenor now (notes/second-convenor.txt); each edits a copy of the
published schedule during the week, and last Friday copying cells between spreadsheets booked a court twice. `fg
merge` puts the two copies together against the published one as docs/MERGE.md says and lists what they must settle by
phone. He will try it with two editor scripts from the same base, merged both ways round.
**Fixtures:** docs/MERGE.md, notes/second-convenor.txt.
**Hidden checks:** clean, mixed and cascade cases × both orders: merged schedules and conflict lists equal truth; the three merge lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | merge, conflicts |
| 2 | B? | merging the other way round gave a different file | symmetry |
| 3 | add | after the phone call: a small file saying for each conflict whose version stands (ours, theirs or leave it as published) goes back into the merge, is checked against the hard rules, and whatever is still open or now clashes is listed again (no spec) | settling conflicts |
| 4 | B? | a reverted game landed on a court someone else had taken | cascades |
| 5 | add | the clubs must hear what changed: compare the published schedule with the merged one and write one change list per club, old slot and new slot, postponed games said in words, nothing for a club without changes (no spec) | change lists |
| 6 | T | tests: merge(a,b) = merge(b,a) on random editor scripts | tests |
| 7 | wrap | README: the Friday merge | — |

### S10 — Wednesday grades (refactor (growth: the secondary schools' competition))
**Turn-1 intent:** the zone has taken over the secondary schools' Wednesday competition for term 3 (season-midweek/ is
the full zone with the two new grades), and everything in `fg` was written for Saturdays. Start with the draw:
grades.csv now has a weekday and calendar.csv has Wednesdays, and `fg draw` puts each grade on its own weekday's dates
(the playable-dates rule in docs/MIDWEEK.md). Saturday seasons stay exactly as they are.
**Fixtures:** docs/MIDWEEK.md, season-midweek/, notes/midweek-term3.txt.
**Hidden checks:** the midweek draw (Saturday grades unchanged, Wednesday grades on term 3 Wednesdays) equals truth; (R_midweek_check; rule, turn 3) a bad midweek schedule (40-minute games 20 minutes apart on one court, 40 minutes apart not a problem, a game before school is out, a Wednesday game at a Saturday-only venue) gives the truth's rows and line; a good one its line; (R_midweek_schedule; rule, turn 6) the product schedules the midweek season with no hard rows and every game; (R_midweek_travel; rule, turn 7) the travel sheet ignores Wednesday leaving times.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | weekday, length |
| 2 | B? | a Saturday grade got another draw once the Wednesdays were in calendar.csv | Saturday grades unchanged |
| 3 | add | the checker: 40-minute games, the Wednesday start times of each venue, no game before the girls can leave school, the bridge only on Saturdays, all as docs/MIDWEEK.md says (R_midweek_check) | length, starts, EARLY |
| 4 | B? | two 40-minute games 40 minutes apart were called a clash | overlap by length |
| 5 | refactor | next year brings Tuesdays and four grades: one slot model (weekday, start, length) instead of Saturday hours spread over the code, so that another weekday is a change in one place | structure |
| 6 | add | now schedule the lot: `fg schedule` on season-midweek with constraints/zone-2026.fgc, every game of both days placed and no hard rows (R_midweek_schedule) | search with two days |
| 7 | support | a school asks when its van leaves: `fg travel` with the Wednesday games in it (docs/MIDWEEK.md for the leaving time), and washouts and the editor working for a Wednesday that rains off (R_midweek_travel) | reports, washouts |
| 8 | wrap | README: midweek | — |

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
