# overs — a ball-by-ball scoring REPL for a Lahore club cricket league: corrections with undo, season figures, the league office's scoresheets, merging two scorers' books, a query language, interruptions and revised targets (TypeScript on Node 24, no runtime packages, CLI, no web)

**Status:** next50 card #29 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #29 and audit_next50/rows_27_38.md: KEEP) ·
**Domain:** sport administration (club cricket scoring) · **Depth:** 4/5 · **Platform:** Node 24 command line on a
scorer's laptop at the boundary; no network, no HTTP, no browser · **Hard milestones:** H1@s3, H7@s5, H8@s6, H3@s9

**Persona:** Tariq Hameed, 66, he, Lahore. Tariq spent thirty-one years testing telecom billing and switching software
for a Lahore software house (fictional, unnamed), the last ten as QA lead, and retired in 2023. Since then he has been
the honorary scorer of Mozang Gymkhana in the Ravi Club Cricket League (RCCL, fictional: thirty clubs in three
divisions, 30-over hardball matches on Sunday mornings, 25 overs in Division C). He did the scorers' course, knows the
Laws better than most umpires in the league, and still thinks like a tester: every session should be replayable from a
file, every rule should have a case that breaks it. He taught himself TypeScript in 2024 writing tests for his
grandson's school project and likes that it runs on the old laptop he takes to the ground. His weak spot is design, not
cricket: he thinks of a scorebook as a list of lines and of "undo" as deleting the last one, and he trusts what he typed
more than what the program works out from it (who is on strike, whether the next ball is a free hit), which is exactly
where a scoring program goes wrong.

**Why this tool:** the league runs on paper. Each club brings a scorer (Law 3), the two books rarely agree, and every
Wednesday evening someone sits at the league office with two scorebooks going ball by ball. Three clubs never send a
book at all, only a scoresheet the office types into its own CSV. Season figures are added up on paper for the
newsletter. Tariq wants one notation he can type at the boundary, a book file that is just those lines, and a program
that holds him to the Laws, takes corrections without losing track, merges the two books, and answers the questions
people ask at the league meeting.

**Why not an existing tool:** the phone scoring apps other clubs use are closed, need an account and a connection at
the ground, keep the data on someone else's system and cannot merge two scorers' records; the open-source scorers he
found score one book at a time, without undo history or a query language. Nothing he found keeps the league's
own playing conditions (the free hit after every no-ball, the bowler limit, the smog and Ramadan interruption rules).

**Place, concretely:** Lahore shapes the product in four ways. (1) Names are written in Roman Urdu by different hands:
Muhammad, M., Mohammad, Muhammed, Mhd; Abdul Rehman and Abdur Rehman; so the league register's aliases decide who is who
when books are merged or the office's sheets are imported. (2) Winter smog stops matches (visibility under 100 m) and
the league has no DLS software, so its 2026 playing conditions use an average-run-rate revised target computed in
balls. (3) Ramadan fixtures (18 February to 19 March 2026) start in the afternoon with an iftar interval at sunset that
must not count as overs lost. (4) The Wednesday reconciliation at the league office is the merge use case, and the
office's CSV for clubs without a laptop is a second input format. Times in books are Pakistan time, as on the umpires'
sheets.

## Stack

**Language / toolchain:** TypeScript 5.8 on Node 24 (jade has Node 24 and npm 11). One package, `src/` compiled to
`dist/` with `tsc`; the CLI is `overs` (`node dist/cli.js`). Tests with Node's built-in `node:test`. Terminal input with
`node:readline`; files with `node:fs`. No runtime dependencies.

| Package | Why (one line) | From |
|---|---|---|
| typescript 5.8.3 (dev) | the compiler | s1 |
| @types/node 24.0.10 (dev) | Node 24 type definitions | s1 |

**Kept hand-written (the measurable core):** the notation reader and the scoring engine (strike, free hits, bowler
limits, maidens, extras, Law 18.11), undo/redo history, the book merge and its alignment, the register and alias
matching, the Cricsheet and office importers, the query language (tokenizer, parser with positions, evaluator), the
version 2 format and migration, the league's revised-target rule, and the archive index.

**Offline:** the tester fills npm's cache before s1 (`npm ci --offline` works); turn 1 says so and that nothing else can
be installed. No packages after s1.

**Size:** `node_modules/` ≈ 25 MB (typescript + types); `dist/` < 2 MB; books are a few KB each.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | two dev packages from the npm cache |
| Run offline | PASS | files in, files out; the REPL has a scripted mode from s1 |
| Assets obtainable | PASS | seven Cricsheet T20 files (ODC-BY 1.0, names replaced); everything else generated by `gen/oversgen.py` (seeded, stdlib) |
| Testable objectively | PASS | Tariq fixes the notation, the book format, the scorecard columns, the merge's dispute columns and the query language in his own notes; truth comes from the reference model `gen/model.py` |
| Size | PASS | ≈ 0.6 MB staged per session; 3 MB more when the archive arrives in s10 |
| jade | PASS | Node 24 present; no system packages |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (his notation and later his query and version 2
notes), `league/` (playing conditions, clubs, from s4 the register), `books/` (his books: `2025/` the season he typed
over the winter, `2026/` this season's), `cricsheet/` and later `cricsheet-2026/`, `league-office/`, `merge/`, `notes/`
and, in s10, `archive/`.

| File | What it is | First session |
|---|---|---|
| `docs/NOTATION.md` | his notation, the book format (version 1), the rules he wants enforced, the scorecard columns | s1 |
| `league/playing-conditions-2025.txt`, `league/clubs.csv` | the league's 2025 playing conditions (overs, bowler limits, free hits); the thirty clubs | s1 |
| `books/2025/` (45 books) | every Division A match of 2025, typed by Tariq from the paper books; his club's books carry zones; one has a `retired` | s2 |
| `cricsheet/t20-*.json` (4), `notes/README-cricsheet.txt` | franchise T20 matches played in Lahore, from Cricsheet, names replaced | s2 |
| `league/register.csv` (450 players), `league-office/FORMAT.txt`, `league-office/scoresheets/*.csv` (3) | the register with aliases; the office's scoresheet format and three typed matches | s4 |
| `merge/RCCL-2026-A-R03-M1-tariq.book`, `merge/RCCL-2026-A-R03-M1-amjad.book`, `notes/merge-wednesday.txt` | the two scorers' books of round 3 and his note | s5 |
| `docs/QUERIES.md` | the query language he wants | s6 |
| `notes/umpires-report-R05.txt`, `books/2026/RCCL-2026-A-R05-M2-mozang-v-sanda.book`, `cricsheet-2026/t20-*.json` (3) | penalty runs, an injured bowler, a retired hurt | s7 |
| `notes/scorers-feedback.txt` | why zones go | s8 |
| `docs/NOTATION-v2.md`, `league/playing-conditions-2026.txt`, `books/2026/*-v2.book` (2) | version 2, the smog and Ramadan rules, a smog-shortened chase and an iftar match | s9 |
| `archive/SEASON/DIVISION/` (1,350 books), `notes/archive-volunteers.txt` | ten seasons typed by volunteers | s10 |

Check-time only (`check_inputs/`, never staged): REPL scripts (`scripts/s1_*.txt`, `scripts/s3_*.txt`: whole matches
with wrong entries, undo, redo and edit), the queries (`queries/*.q`, three of them malformed), a merge resolution file in
two orders and a book of another match, an office sheet with a guest player, a version 2 book with a retired out, a
version 3 book, and a corrected archive book. Truth (`truth/`, never staged): scorecards, season figures, disputes,
query results, `facts.json`.

## Product thinking

**Vision.** The book is what the scorer typed and nothing else; everything on the scorecard is worked out from it, so
any correction, merge or migration can be checked by replaying the book. The program refuses what the Laws and the
league's conditions forbid, at the moment it is typed.

**Who uses it.** Tariq at the boundary every Sunday; the other club's scorer when the books are compared on Wednesday;
the league office for paper-only clubs; the newsletter and the league meeting for figures; later the archive
volunteers.

**Core domain model.** `Book` (version, header: match, date, ground, competition, teams, toss, overs, scorer; body
lines), `Entry` (delivery, bowl, in, swap, retired, pen, stop/restart, end), `Delivery` (runs off the bat, extras kind
and runs, boundary, wicket: how, who, fielder), derived `InningsState` (batters, striker, bowler, legal balls, over,
free hit, need-new-batter, target), `Scorecard`, `History` (accepted entries, redo stack), `Register` (player id, name,
club, aliases), `Dispute` (innings, over, ball, scorer, entry), `Query` (kind, conditions, groups, columns, sort, top),
`ArchiveIndex`.

**Hard technical cores.**
- A derived-state engine where strike, free hits, bowler limits and innings ends follow from the lines alone.
- Undo/redo over compound entries, and in-place edits that recompute everything after them (H1).
- Aligning two independent records of the same match by over and legal ball, symmetric in its inputs (H7).
- A small query language with positions in its errors and ball-level filters over the same engine (H8).
- A second book version with interruptions and an integer revised-target rule, loading the first unchanged (H3).
- An archive large enough that queries must not open books they do not need.

**Planted clashes (X).**
- **X1 (s1 → s3): typed lines vs derived state.** s1's book is a list of lines and its state is computed as it goes.
  Undo and edit make it obvious that state must always be recomputable from the surviving lines; anything cached
  (free hit, the bowler's overs, who is on strike) goes stale.
- **X2 (s2 → s8): the club's wagon wheel.** s2 asks for zones in the notation and a zone table; s6's queries can see them.
  The scorers' feedback takes them out everywhere, while old books must still load.
- **X3 (s1/s7 → s9): what a book means.** Version 1's `retired` was ambiguous and nothing could record lost overs; version
  2 must give old books the meaning the league always gave them and refuse a newer version rather than guess.

**Done at month 10.** `overs` scores a match ball by ball with the Laws enforced, takes corrections with undo, redo and
edit, writes scorecards and season figures, imports Cricsheet files and the office's scoresheets with register names,
merges two scorers' books into a dispute list and a settled book, answers league questions in its own query language
with honest `--stats`, records interruptions and revised targets in version 2 books while still reading version 1, and
answers ten seasons' questions without opening every book.

**Prompt guards.** Turn 1 of s1 says the npm cache has typescript and @types/node and nothing else, that there is no
internet, and that his notation is in docs/NOTATION.md. No prompt asks for a page, a service or a browser; everything
is the CLI and files.

**Test surface.** `overs score BOOK [--script FILE]`, `card BOOK --csv DIR` (batting.csv, bowling.csv, summary.csv,
result.txt), `season DIR --csv DIR` (season_batting.csv, season_bowling.csv), `zones DIR --player NAME` (until s8),
`import-cricsheet FILE --out BOOK`, `import-office CSV --register FILE --out BOOK`, `merge A B --register FILE --out
MERGED --disputes CSV`, `resolve MERGED --innings I --over O --ball B --take SCORER`, `query TEXT|--file Q --books DIR
[--stats]`, `migrate BOOK --out NEW`. `npm test` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **The scorer's REPL** (add) | — | his notation typed ball by ball: the score after every entry, the saved book, the result line; `--script` feeds the same entries from a file | whole match card; four wrong entries refused and skipped; result line | docs/NOTATION.md, league/playing-conditions-2025.txt, league/clubs.csv | typescript 5.8.3, @types/node 24.0.10 |
| 2 | **Last season in numbers** (add) | — | season figures over his 45 books; later turns: Cricsheet import, the club's zone table | one book's card; season batting/bowling; 2 decimals half up; four Cricsheet cards; zone table | books/2025/, cricsheet/, notes/README-cricsheet.txt | — |
| 3 | **Corrections at the boundary** (add) | H1 | undo, undo N, redo; everything derived follows | undo 3; across a caught + `in`; across an over end; across the innings break; redo; redo dropped; edits and a refused parity edit; free hit after undo; 520-line session | — | — |
| 4 | **The office's scoresheets and the register** (support) | — | import the office CSV with register names; later turn: aliases in the REPL | three imported cards equal the matches; aliases folded; no-ball byes; guest player named | league/register.csv, league-office/FORMAT.txt, league-office/scoresheets/ | — |
| 5 | **Two scorers, one book** (add) | H7 | merge two books by over and legal ball; dispute list | disputes equal truth in both orders; no spelling disputes; resolved card equal in both orders and resolution orders; other match refused | merge/RCCL-2026-A-R03-M1-tariq.book, merge/RCCL-2026-A-R03-M1-amjad.book, notes/merge-wednesday.txt | — |
| 6 | **Questions to the books** (add) | H8 | his query language over a folder of books, typed on the command line; errors with line and column | 7 truth queries; 3 malformed with positions; stats line | docs/QUERIES.md | — |
| 7 | **Penalty runs and an injured bowler** (reliability (fix from an umpires' report and new Cricsheet files)) | — | penalty runs and a bowler replaced mid-over in the club's book; the three Cricsheet files later | club book with penalties and a split over; three Cricsheet cards | notes/umpires-report-R05.txt, books/2026/RCCL-2026-A-R05-M2-mozang-v-sanda.book, cricsheet-2026/ | — |
| 8 | **Zones go** (remove) | — | remove zones from the notation, the table and queries; old books load | zone books load unchanged; zone query refused saying so; zone table gone | notes/scorers-feedback.txt | — |
| 9 | **Book version 2** (support (the league's 2026 playing conditions)) | H3 | read version 2: stops and restarts, revised targets, retired hurt/out; v1 unchanged, newer versions refused | smog target 197; iftar no revision; retired out counted; v1 corpus unchanged; migrate report + same card; v3 refused | docs/NOTATION-v2.md, league/playing-conditions-2026.txt, books/2026/RCCL-2026-A-R02-M1-mozang-v-krishan-v2.book, books/2026/RCCL-2026-A-R07-M4-samanabad-v-mozang-v2.book | — |
| 10 | **Ten seasons** (optimise) | — | the archive: queries open only the books they need; corrections seen | three archive queries; books_read ≤ 60 for one season and division; replaced book seen; same bytes twice | archive/, notes/archive-volunteers.txt | — |

Shape: two adds build the scorer and its figures (s1–s2), the first hard beat comes from the first real Sunday (undo,
s3), a second input source arrives with the office's register (s4, support), the Wednesday merge (s5) and the league
meeting's questions (s6) follow, an umpires' report brings events nobody had typed yet (s7, reliability), the scorers'
feedback removes s2's zones (s8), the league's new playing conditions force a second book version (s9, support), and
the volunteers' archive forces the queries to stop reading everything (s10, optimise). Non-add beats: s4, s7, s8, s9,
s10.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The scorer's REPL (add)
**Turn-1 intent:** Tariq scores his club's Sunday matches in a Lahore league on paper, the two clubs' books rarely
agree, and every Wednesday somebody at the league office goes through both ball by ball. He wants `overs`, a
TypeScript (Node 24) scorer he types into at the boundary in his own notation. First step: `overs score BOOK`, a
prompt that takes the book lines, deliveries and wickets of docs/NOTATION.md, shows the score after every entry, saves
the book and gives the result line when the match is over; `--script FILE` feeds it the same entries from a file,
because that is how he tests. Only the scoring for now: the scorecard files, the zones and the refusing of wrong
entries in that note can wait. Offline; node:test for tests.
**Deps:** typescript 5.8.3, @types/node 24.0.10.
**Fixtures:** docs/NOTATION.md, league/playing-conditions-2025.txt, league/clubs.csv.
**Hidden checks:** the scripted round-1 match (Mozang 195 all out in 26.5, Ichhra 201/6 in 27) gives the result `Ichhra Sports won by 4 wickets`; (rule, turn 3) batting, bowling and summary CSVs equal to truth/s1_full_*; (rule, turn 5) the same match with four wrong entries planted (the previous over's bowler again, a seventh over, `W b` on a free hit, a run before `in`) gives exactly the clean card; (rule, turn 5) the free-hit refusal says so.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | notation, engine, script mode, result |
| 2 | B? | after a caught, the new batter was put at the non-striker's end | Law 18.11 |
| 3 | add | the score is right, now the card: `overs card BOOK --csv DIR` writes the scorecard files of his note (batting, bowling, summary, result) | card files |
| 4 | B? | a wide that went for four counted 4 wides, not 5 | extras |
| 5 | add | he makes mistakes at the ground: an entry the Laws or league/playing-conditions-2025.txt forbid is refused, with the reason in the words he would use there, leaves nothing in the book, and he carries on | refusals, reasons |
| 6 | add | at drinks the captain asks who has overs left: typing `card` at the prompt shows the innings so far, batters and bowlers, without touching the book (no spec) | card in the REPL |
| 7 | T | tests for the strike rules with his own awkward overs | node:test |
| 8 | wrap | README: the notation and the card files | — |

### S2 — Last season in numbers (add)
**Turn-1 intent:** over the winter he typed all 45 Division A books of 2025 into books/2025/ from the paper books, as
his test corpus; `overs card` has to read every one of them. He wants last season in numbers: `overs season DIR --csv
OUT` writing season_batting.csv (columns in this order: player team inns runs balls outs fours sixes avg sr) and
season_bowling.csv (player team balls overs runs wkts wides noballs econ avg), with the meanings of his scorecards.
**Fixtures:** books/2025/, cricsheet/, notes/README-cricsheet.txt.
**Hidden checks:** the card of RCCL-2025-A-R01-M1 equals truth; season_batting and season_bowling equal truth (rows any order); (rule) no rate with more than two decimals; (R_cricsheet; rule, turn 3) the four Cricsheet imports give batting / bowling / summary equal to truth computed from the recorded batter and bowler (a non-boundary four, run outs, a wide to the boundary); (R_zones; rule, turn 6) the zone table for Moeez Gill equals truth/s2_zones.csv (after s8: the command says zones have gone).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | season figures |
| 2 | add | averages and rates with two decimals, halves up, a dash for not-out-only batters | rounding |
| 3 | add | he wants known-good data for the engine: `overs import-cricsheet FILE --out BOOK` for the Cricsheet T20 files in cricsheet/ (names replaced, batter and bowler recorded on every ball) (R_cricsheet) | import |
| 4 | B? | the import charged a bowler with leg byes in a franchise match | bowler runs |
| 5 | B? | a four the batters ran is counted in the fours column | boundary flag |
| 6 | add | his club marks where each scoring shot went like the old paper wagon wheel (`4@cover`): `overs zones DIR --player NAME` printing zone,runs for all eight zones (R_zones) | zones |
| 7 | Q | how the importer decides who is on strike when the file already says (explain only) | design |
| 8 | wrap | README: season figures and the import | — |

### S3 — Corrections at the boundary (add)
**Turn-1 intent:** the first real Sunday showed it: he types a single and the umpire signals leg byes; a catch is
given and then the fielder says he grassed it. First step: `undo` (the last delivery and everything typed after it,
the screen exactly as before), `undo N`, and `redo`, at the prompt and in --script mode. Everything worked out from
the book (strike, free hits, what is refused, the card files) must follow.
**Fixtures:** —
**Hidden checks:** `undo 3` mid-innings, an undo right after a caught and the `in` that followed it, `undo 2` across an over end, `undo 5` back across the innings break, `undo 4` then `redo` twice, and `undo 2` + a new ball + `redo` each give the card of exactly the surviving entries (truth/s3_*); edits 1→3 and a new catcher are applied while a 2→1 edit is refused; after undoing a no-ball typed by mistake, a bowled on the next ball is accepted; a 520-line session with random undo/redo equals the replay of what survived. (rule, turn 3) marks the two edit specs.
**Hard part:** undo is not "delete the last line". A delivery can carry a wicket and the `in` after it, an over end swaps the strike and frees the bowler, a no-ball makes the next ball a free hit, and the bowler's over limit depends on completed overs; edits must recompute everything after them. What Tariq is likely to see: (1) after undoing a dropped catch, the new batter is still at the crease and the old one is still out; (2) after undoing across the end of an over, the wrong batter is facing and the bowler he wants is refused as "bowled the last over" or "seventh over"; (3) after taking back a no-ball he typed by mistake, the next ball is still a free hit and a clean bowled is refused; and redo after a new ball brings back the ball it replaced. Check method: scripted sequences through --script and the 520-line random session, each compared as card CSVs with the reference model's replay of the entries that survive (H1: state after undo N equals the state before those N deliveries; redo after a branch is refused).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | undo, redo, edit |
| 2 | B? | redo after a new ball brought back the ball he had replaced | redo dropped |
| 3 | add | six balls later the umpire says the single was a three: `edit OVER.N ENTRY` fixes an earlier entry in place and everything after it is worked out again (R_edit) | edit in place |
| 4 | B? | he undid a dropped catch and the new batter was still in | compound undo |
| 5 | add | an edit that would move the strike, the ball count or a wicket must be refused with "undo back to it", and say what would have changed (R_edit_parity) | edit rules |
| 6 | T | a test that replays a book with random undos and compares with the clean replay | property test |
| 7 | wrap | README: corrections | — |

### S4 — The office's scoresheets and the register (support)
**Turn-1 intent:** three Division A clubs have no laptop; the league office types their paper books into its own scoresheet CSV (league-office/FORMAT.txt), names spelled as the scorer wrote them, and now publishes the league register (league/register.csv). He wants `overs import-office CSV --register league/register.csv --out BOOK` turning a sheet into a normal book with register names; league-office/scoresheets/ has the three from round 2.
**Fixtures:** league/register.csv, league-office/FORMAT.txt, league-office/scoresheets/.
**Hidden checks:** the three imported matches give batting/bowling/summary equal to truth/s4_* (aliases folded to one player; wides as 1 + runs; no-ball byes not the bowler's; non-striker run outs); (rule) a sheet with a guest player not in the register names `Shahzaib Anwar` in the import output.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | office import, register |
| 2 | add | list the names the register does not know, with the rows they appear in | unknown names |
| 3 | B? | 'M. Asif Kazmi' and 'Muhammad Asif Kazmi' came out as two bowlers | aliases |
| 4 | B? | the office's ball numbers count wides; the import thought a wide was a new ball | over numbering |
| 5 | add | the register wherever names are typed: the REPL accepts an alias and writes the register name | register in the REPL |
| 6 | wrap | README: importing the office's sheets | — |

### S5 — Two scorers, one book (add)
**Turn-1 intent:** Wednesday at the league office (notes/merge-wednesday.txt): his and Amjad's books of round 3
disagree. First step: the list of what they wrote differently.
`overs merge A B --register league/register.csv --out MERGED --disputes D.csv` lines the books up ball by ball (a wide
or no-ball goes with the legal ball after it) and over by over for the bowler; D.csv is
innings,over,ball,scorer,entry, one row per scorer per disputed ball, ball 0 for the bowler, entry as written in
register names or `none`. Spellings are not disputes; the order of the books must not matter.
**Fixtures:** merge/RCCL-2026-A-R03-M1-tariq.book, merge/RCCL-2026-A-R03-M1-amjad.book, notes/merge-wednesday.txt.
**Hidden checks:** disputes.csv equals truth/s5_disputes.csv (6 disputed balls, 12 rows: a 1 against a 2, a four against leg-bye four, a wide only Tariq has, the catcher, a 2 against a 3, the bowler of over 9) whether Tariq's or Amjad's book is given first; no alias spelling appears; after the resolutions in check_inputs, the merged card equals truth/s5_resolved_*, and the same with the books swapped and the resolutions in reverse order; a book of R03-M2 is refused. The resolve specs wait for (rule, turn 4), the refusal of other matches for (rule, turn 5).
**Hard part:** the two books are independent records, not two edits of one file. One scorer's missed wide adds a delivery to that over in one book only, so lining up by position goes wrong for the rest of the over; names differ by spelling; a disputed 1-or-2 changes who faces every later ball in the merged book; and the result has to be symmetric in its inputs. What Tariq and Amjad would see: (1) Amjad runs it with his book first and gets a different list; (2) one missed wide puts every later ball of over 22 into dispute; (3) half the list is "M. Usman" against "Muhammad Usman"; and after settling the 1-or-2 the next ball's runs go to the wrong batter. Check method: merge in both orders, dispute sets compared with truth; resolutions applied in file order and in reverse with the books swapped, both cards compared with the reference model's resolved book (H7).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | merge, disputes, resolve |
| 2 | B? | Amjad's laptop gives a different list with his book first | symmetry |
| 3 | B? | everything after the missed wide in over 22 is listed | alignment |
| 4 | add | now they settle them: `overs resolve MERGED --innings I --over O --ball B --take SCORER` settles one ball, the list gets shorter, and the rest of the innings follows the decision (R_resolve) | resolve, derived state |
| 5 | add | a volunteer merged round 3 with round 4 and got 200 disputes: refuse books of two different matches, and say which matches they are (R_other_match_refused) | match id |
| 6 | Q | what happens to the strike after a settled 1-or-2 (explain only) | derived state |
| 7 | wrap | README: Wednesday at the office | — |

### S6 — Questions to the books (add)
**Turn-1 intent:** at the league meeting people ask "who scored most against Ichhra?" or "who bowls the death overs
best?". He has written the query language he wants in docs/QUERIES.md. First step: `overs query 'TEXT' --books DIR`
answers a query typed on the command line, the result as CSV with the meanings of his scorecards; a mistake exits
non-zero with the line and column where the bad token starts.
**Fixtures:** docs/QUERIES.md.
**Hidden checks:** seven queries over books/2025 equal truth/s6_* (top ten run-scorers sorted; wickets at Shadman Oval; overs 26–30 only; bowling by team; a five-line query by ground with a date and a `!=`; second-innings bowling; Mozang batters against two named bowlers with `in`); `runz` on line 1 is reported at 1:15 with a nonzero exit; (rule, turn 3, also the five-line query) an unterminated string on line 2 at 2:16 and an unknown column on line 3 at 3:14; (rule, turn 5) `--stats` reports books_read.
**Hard part:** the language sits on top of an engine that so far only produced whole cards. Ball conditions (over, bowler, innings) must filter deliveries, not matches; outs include non-striker run outs on counted balls; rates round half up to two places with a dash for nothing to divide by; positions must survive multi-line files. What Tariq would see: (1) a typo error pointing one column off, or at line 1 of a five-line file; (2) "overs between 26 and 30" giving whole-match runs for anyone who batted then; (3) averages that differ in the second decimal from his season sheet, or a batter run out at the other end still "not out". Check method: truth queries from the reference evaluator (ordered where the query sorts) and three malformed queries whose line and column are fixed by the tokens (H8).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, evaluator, stats |
| 2 | B? | death-over runs include runs from earlier overs | ball filters |
| 3 | add | the long ones do not fit on a command line: `overs query --file Q.q --books DIR` reads a query over several lines, and an error on line 3 is reported on line 3 (R_multiline_errors) | query files, positions |
| 4 | B? | the error for a typo on line 3 of his file says line 1 | positions |
| 5 | add | as with every tool he has tested he wants to see the work: `--stats` on stderr, `books_read=N deliveries=M` (R_query_stats); and `overs query --list DIR` runs all the saved queries of a folder into one CSV each for the newsletter, going on when one is wrong (the folder run: no spec) | stats, batch of queries |
| 6 | add | sort ties by name so the newsletter list is stable | ties |
| 7 | T | tests that every query in QUERIES.md parses and every bad one fails where he expects | node:test |
| 8 | wrap | README: the query language | — |

### S7 — Penalty runs and an injured bowler (reliability (fix from an umpires' report and new Cricsheet files))
**Turn-1 intent:** field report: the umpires' report of round 5 (notes/umpires-report-R05.txt) gave five penalty runs
(Law 28.3.2) and a bowler left with a hamstring after two balls, his over finished by another (Law 17.8). Tariq's book
of the match (books/2026/RCCL-2026-A-R05-M2-mozang-v-sanda.book) uses `pen 5 batting` and a second `bowl` line
mid-over, and the program refuses both. First step: that book loads and its card is right.
**Fixtures:** notes/umpires-report-R05.txt, books/2026/RCCL-2026-A-R05-M2-mozang-v-sanda.book, cricsheet-2026/.
**Hidden checks:** the R05 book's summary has penalties 5 and the right total; (rule) its bowling card splits over 7 between the injured bowler and his replacement; batting unchanged by the penalty; the three Cricsheet imports equal truth/s7_* (penalty summary; retired hurt not out; the replaced bowler's balls). The three Cricsheet imports wait for (rule, turn 3).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask (the umpires' report + three files) | penalties, split overs, retired hurt |
| 2 | B? | the replacement bowler was refused as "not the start of an over" | mid-over bowl |
| 3 | add | the league analyst sent three Cricsheet files (cricsheet-2026/) to import with `overs import-cricsheet FILE --out BOOK`: one has a penalty, one a bowler replaced mid-over, one a retired hurt; season figures and queries agree with the imported cards (R_cricsheet_2026) | import |
| 4 | add | the over limit still counts the split over for the bowler who finished it | limits |
| 5 | B? | the retired hurt batter counts in the side's wickets after import | retired hurt |
| 6 | wrap | README: penalties and injuries | — |

### S8 — Zones go (remove)
**Turn-1 intent:** the scorers' group (notes/scorers-feedback.txt): the zone after @ slows everyone down, only Mozang
ever filled it in, and the office counts 1,190 zoned deliveries out of 41,000. Tariq agrees. First step: the @zone
part of the notation, the `zones` command and the zone field in queries go, with the code behind them. Whoever still
types `overs zones` is told that zones were removed. Old books with zones must still load (the zone is dropped).
**Fixtures:** notes/scorers-feedback.txt.
**Hidden checks:** RCCL-2025-A-R01-M1 (zoned) still gives the s2 card; season figures unchanged; a `where zone = 'cover'` query exits nonzero naming zone; (rule) the message says zones were removed; the zone table says it has gone (s2's zone spec accepts that message).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | add | Saleem typed a query with `zone` and thought he had mistyped it: it must say that zones were removed, and so must an entry with @ at the prompt, with what to type instead (R_zone_query_says_gone) | message |
| 3 | B? | a 2025 book with zones no longer opens | old books |
| 4 | add | Mozang want to keep what they typed: one last export from the old books, the raw @ marks per player and match as CSV, as a separate script outside the program, so that the engine stays free of zones (no spec) | data rescued, code gone |
| 5 | wrap | README: what changed for scorers | — |

### S9 — Book version 2 (support (the league's 2026 playing conditions))
**Turn-1 intent:** two January matches were stopped by smog and one by bad light, Ramadan fixtures have an iftar
interval, and the 2026 playing conditions (league/playing-conditions-2026.txt) separate retired hurt from retired out.
Book version 2 is in docs/NOTATION-v2.md. First step: score and read version 2 books, the two in books/2026/ to begin
with, with the revised target right. Version 1 books load with the same meaning (a v1 `retired` is retired hurt), and
a version 3 book is refused.
**Fixtures:** docs/NOTATION-v2.md, league/playing-conditions-2026.txt, books/2026/RCCL-2026-A-R02-M1-mozang-v-krishan-v2.book, books/2026/RCCL-2026-A-R07-M4-samanabad-v-mozang-v2.book.
**Hidden checks:** the smog match's result is `Mozang Gymkhana won by 22 runs` with revised target 197 (245 × 144 / 180 → 196 + 1) and its summary equals truth; the iftar match is won by 2 wickets with no revision; a retired out counts in the side's wickets, not the bowler's; a query shows him out; the 2025 season figures over the v1 books are unchanged; migrating the 2025 book with `retired Zain Saleem` reports it as retired hurt; the migrated book says `overs-book 2` and gives the same card; a version 3 book is refused with a nonzero exit. The migrate specs wait for (rule, turn 2), the query on retired out for (rule, turn 4).
**Hard part:** two formats live in one loader with different meanings for the same word, and the new rule is integer arithmetic in balls that is easy to do in overs. What Tariq would see: (1) last season's books stop opening, or a 2025 `retired` turns into an out and someone's average changes; (2) the smog match's target comes out as 246 (no revision), 198 (rounded up) or 196 (no plus one), or the iftar interval is treated as lost overs; (3) a book from a newer copy of the program opens with its unknown lines skipped and a wrong result. Check method: the v1 corpus re-checked through season figures, migration report and same-card comparison, the v2 fixtures against the reference model, and a committed version 3 book that must be refused (H3).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | v2 reader, rules, migration |
| 2 | add | he does not want two kinds of book in one season: `overs migrate BOOK --out NEW` writes version 2 and prints one line per change (`retired Zain Saleem -> retired hurt Zain Saleem`, zones dropped) (R_migration_report) | migration, report |
| 3 | B? | the smog match's target is one run too many | clause 12.4 |
| 4 | add | a batter who walked off keeps his average: a retired out counts as an out in queries and season figures, never as the bowler's wicket (R_retired_out_counts) | queries |
| 5 | T | tests that every 2025 book gives the same card before and after migration | corpus test |
| 6 | wrap | README: version 2 | — |

### S10 — Ten seasons (optimise)
**Turn-1 intent:** eight volunteers have typed the league's paper books from 2016 to 2025 into
archive/SEASON/DIVISION/ (1,350 books; notes/archive-volunteers.txt). Queries over all of it now take long enough that
people give up at the meeting, yet most questions name a season or a division. First step: such a question opens only
the books it needs, whatever he does to get there (an index next to the archive is fine), and `--stats` shows it. A
book that a volunteer replaces counts in the very next query.
**Fixtures:** archive/, notes/archive-volunteers.txt.
**Hidden checks:** three archive queries equal truth/s10_* (2019 Division B top ten; Division C 2023 overs 21–25; Mozang by season); `--stats` books_read for the one-season-one-division queries is at most 60 (45 matching books); after replacing RCCL-2019-B-R01-M1 with a corrected copy (a single that was a three) the 2019 Division B list shows Umair Bhatti's 204; (rule) the same query twice gives the same bytes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | selective reading |
| 2 | B? | a corrected 2019 book did not change the answer | stale index |
| 3 | add | rows in the same order every run | determinism |
| 4 | L | how many books a whole-archive question still opens | stats |
| 5 | add | eight people typed these books and nobody has looked at them all: `overs archive check` lists, per season and division, books that do not load, matches that are missing or there twice, and names the register does not know (no spec) | the whole archive as data |
| 6 | wrap | README: the archive | — |

## Concerns

- **Web:** none. A CLI and files; the REPL is a terminal program with a scripted mode.
- **Real data:** seven Cricsheet T20 files (ODC-BY 1.0, attribution in notes/README-cricsheet.txt and ASSETS.md); all
  player, team, official and event names replaced with invented ones, deliveries unchanged. Everything else is
  generated: the league, clubs, grounds, players and scorers are fictional (common Pakistani given names and surnames
  combined at random).
- **Removal story:** zones go after the scorers' feedback (a simplification after user feedback), not after an incident.
- **Spec leniency:** cards and query results are compared as CSV rows (order kept only for sorted queries); messages by
  regex. The merge is judged on the dispute set and the settled card, not on the merged file's layout.
- **Removed-feature specs:** s2's zone table accepts either the table or a "zones have gone" message after s8; the
  zones action returns the product's message as its result.
- **Engine conventions** that the checks depend on are all in Tariq's notes (NOTATION.md, QUERIES.md, NOTATION-v2.md):
  Law 18.11 for the new batter after a caught, wides not balls faced, the bowler limit, edit numbering, the dispute
  columns, query semantics and clause 12.4.
