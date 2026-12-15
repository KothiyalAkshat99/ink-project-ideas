# loreledger — who-knows-what continuity checker for Yarn Spinner dialogue (C# 12 / .NET 8, YamlDotNet + xUnit s1, Avalonia 11 headless window from s8)

**Status:** new (phase 2, 2026-12-11) · **Domain:** game narrative tooling · **Depth:** 4/5
**File id:** `ranked-scene-order-consequence-mapper` (product name `loreledger`; the id is kept).

**Persona:** Maren Duarte, 34, narrative designer at a 20-person indie studio (fictional) making a branching
detective game in Unity, "The Ashcombe Ledger". The writers keep dialogue in Yarn Spinner `.yarn` files in the game
repo and tag lines `#reveals:ledger_forged` and `#uses:ledger_forged`; continuity bugs ("how does the Nephew know
about the ledger?") keep reaching QA. She writes C# editor scripts already and wants a checker she can later reuse
inside Unity. Uses Unity, Yarn Spinner, VS Code, git, YAML, and CSV exports for QA's Jira imports.

**Why not an existing tool:** Yarn Spinner's compiler checks syntax and variables, not who knows what; articy:draft
does not read their tag convention; spreadsheets drift from the script.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK; `LoreLedger.sln` with Core, Cli, Tests (App from s8); xUnit; a local
NuGet flat feed `vendor/nuget` and a `nuget.config` that points only at it.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| YamlDotNet 16.2.1 | facts.yaml, route files, the locked plan | nupkg in vendor/nuget | s1 |
| xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 | tests | nupkg | s1 |
| Avalonia 11.2.3 (+ Desktop, Themes.Fluent, Fonts.Inter, Skia, Headless, Headless.XUnit), SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9, HarfBuzzSharp.NativeAssets.Linux 7.3.0.3 | the characters × scenes timeline window, rendered headless to PNG | nupkg | s8 |

**Kept hand-written (the measurable core):** the Yarn subset parser (headers, `---`/`===`, options with indented
blocks, `<<if>>/<<elseif>>/<<else>>/<<endif>>`, `<<set>>`, `<<jump>>`, comments, hashtags), the knowledge
propagation per play order and per route, targeted reveals, the teaching-scene search, day-range ambiguity,
plan diffs, the grid model behind the window, the QA report and the locked plan. No YarnSpinner compiler package
(it compiles; it does not answer knowledge questions).

**System libraries:** none (Avalonia headless renders through Skia's bundled native assets).

**Vendoring:** `vendor/nuget/` flat feed with transitive packages: ≈ 9 MB before s1, + ≈ 38 MB before s8.

**Growth set:** YamlDotNet + xUnit s1; the Avalonia set s8.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 on jade; NuGet flat feed; same Avalonia pins already used on jade-tested cards |
| Run offline | PASS | files in, text/JSON/CSV/PNG out |
| Assets obtainable | PASS | all own writing and generated (`gen/make_loreledger.py`, seed 5150) |
| Testable objectively | PASS | the reference engine in the generator computes knowledge tables, warnings, ambiguities and diffs from the written files |
| GUI headless | PASS | Avalonia.Headless: `--headless --dump-grid` JSON + `--png` |
| Size | PASS | 71 KB samples |
| Growth | PASS | facts → knowledge → reorders → slips → branches → ranges → rewrites → plans + window → whole game → handover |

## Assets

**Where the persona keeps it:** a `loreledger` repo next to the game repo with a copy of `dialogue/` (chapter
folders of .yarn files, facts.yaml, the studio's YARN-SUBSET.txt), `plans/`, `notes/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-scene-order-consequence-mapper/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1–s9 except s7's rewrite goes to its own folder);
later dialogue files add to or replace earlier ones as the writers' commits did.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `dialogue/ch2/{library,dinner,cellar,study}.yarn`, `dialogue/facts.yaml` (6 characters, 8 facts), `dialogue/YARN-SUBSET.txt` | own writing, CC0 | 6 KB | s1 → |
| `plans/order.txt` (shipped chapter 2 order) | own | 0.1 KB | s2 → |
| `plans/cellar-early.txt` | own | 0.1 KB | s3 |
| `dialogue/ch2/conservatory.yarn` (three slips + a commented-out line), `plans/order-with-conservatory.txt` | own | 1 KB | s4 → |
| `dialogue/ch3/{station,gatehouse,drawing_room,kitchen}.yarn` (options, `<<if>>`, `<<set>>`, `<<jump>>`), `plans/route-ticket.yaml`, `plans/route-alibi.yaml` | own | 4 KB | s5 → |
| `dialogue/ch2/{cellar,study}.yarn`, `dialogue/ch3/station.yarn` with `day: 2-3` style ranges, `notes/dates-from-the-bible.txt` | own | 2 KB | s6 → |
| `dialogue-rewrite/ch2/*.yarn` (prose rewritten, nodes and tags kept, lines moved) | generated | 4 KB | s7 |
| `plans/plan-a.txt`, `plans/plan-b.txt` | own | 0.2 KB | s8 → |
| `game/dialogue/ch1…ch6/*.yarn` (180 nodes, 18 files), `game/facts.yaml` (90 facts), `game/order.txt` — one real slip, three decoys | generated | 57 KB | s9 |
| `check_inputs/broken/` (unterminated node, unknown fact id) | generated, never staged | 2.5 KB | s1 check |
| truth `s1…s10.json` | reference engine | 15 KB | hidden checks only |

**Gaps / synthesised stand-ins:** the game, studio and characters are invented; the whole-game script is
template text. Yarn Spinner syntax is the real Yarn 2 format (custom headers `characters:` and `day:` are allowed by
Yarn); `#line:` ids follow Yarn's localisation convention.

## Product thinking

**Vision.** Tag a line once; know at every scene who knows what, in any play order and on any route, and catch
every line where someone says what they cannot know — before QA does.

**Who uses it and why.** Maren for every reorder proposal; writers before committing; QA imports the report.

**Core domain model.**
- `Node`: title, file, header (characters, day or day range), body lines with file:line.
- `Fact`: id, summary; `Reveal`: fact, node, line, targets (all present or `@who`); `Use`: fact, speaker, line.
- `Plan`: ordered node titles; `Route`: start node + option choices; `Knowledge`: character → fact → where learned.
- `Warning`: node, file:line, character, fact, teaching scene or "never".

**Hard technical cores.**
- The Yarn subset: options with indented blocks, nested conditionals, jumps, comments, tags after text.
- Knowledge propagation with targeted reveals and the "into the scene" vs "inside the scene" distinction.
- Routes: only the chosen option and the true branch count; state carries from chapter 2 into chapter 3.
- Day ranges: report the orderings that are not fixed and matter, never pick one silently.
- Stable links across prose rewrites (node titles and tags, not line numbers).

**Done at month 10.** `loreledger` lists facts and reveals, answers "what does X know going into Y" per plan and
route, flags slips with the scene that would teach them, compares plans, shows the grid in a small window, checks
the whole game in under two seconds and hands QA a CSV and writers a locked plan.

**Session-killer guards.**
- Turn 1 of every session: "the dialogue copy and the plans are in the project folder; nothing else can be copied
  onto that machine" and "keep build output inside the project folder".
- Turn 1 of s1 names the vendored set (YamlDotNet + xUnit in vendor/nuget; no internet).
- The window must have a headless mode (grid JSON + PNG); no screen on the build machine.

**Product over months:** facts → knowledge per scene → reorders → slips → branches → fuzzy days → rewrites →
plans and window → whole game → handover.

**Planted clashes (X):**
- **X1 (s2 → s5): a play order is a list vs a play order is a route.** s2–s4 take a list of scenes; s5's chapter 3
  branches by options and variables, and knowledge must follow the route taken (one slip exists only on one route).
- **X2 (s2 → s6): scenes have a position vs scenes have a day range.** s6 makes some orderings unknowable; the tool
  must say which ones matter instead of picking.
- **X3 (s1 → s7): a reveal is a file:line vs a reveal is a tagged line in a node.** Line numbers are how s1 reports;
  s7's rewrite moves every line and the knowledge must not change.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `loreledger facts|knows|reorder|check|route|ambiguity|diff|report|lock|reload --dialogue DIR
--plan FILE [--route FILE] [--at SCENE --who CHAR] [--json]`, `loreledger window --headless --dump-grid FILE --png
FILE`; locations as `ch2/cellar.yarn:10`; `dotnet test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Facts and where they come from** (add) | why continuity bugs reach QA; list each revealed fact with the scene and line where it is first revealed | ledger_forged Cellar ch2/cellar.yarn:10; key_missing library.yarn:9; train_ticket, varga_alibi_false never; #line ids ignored; broken file reported | dialogue/ch2/*.yarn, dialogue/facts.yaml, YARN-SUBSET.txt | start, B?, add never-revealed facts, add unknown ids and broken files, M, add per-scene summary, wrap | YamlDotNet, xUnit |
| 2 | **Knowledge per scene** (add) | what a named character knows going into a named scene of order.txt | Julian into Study: decanter_laced, julian_debts, not key_missing; Pell never ledger_forged (@hale); Hale 5 facts into Study | plans/order.txt | start, B?, Q, add table of all characters, add where a fact was learned, T, wrap | none new |
| 3 | **Move a reveal** (add) | try the cellar-early order without touching the dialogue | Dinner and Cellar change; Study unchanged; Hale knows the ledger at dinner | plans/cellar-early.txt | start, add change report, B?, add+Q move by name, add every position, T, wrap | none new |
| 4 | **Impossible references** (add) | flag lines that use what the speaker cannot know; point at the teaching scene | conservatory.yarn:8, :9, :10; letter_burned taught later in Study; others never; commented line 12 ignored; clean order clean | dialogue/ch2/conservatory.yarn, plans/order-with-conservatory.txt | start, B?, Q, M, T, C?, wrap | none new |
| 5 | **Branches** (add, **X1**) | chapter 3 branches; knowledge follows the route | ticket route: drawing_room.yarn:22 + kitchen.yarn:6; alibi route: kitchen only; Edith learns the alibi only on the alibi route | dialogue/ch3/*.yarn, plans/route-*.yaml | start, X, B?, Q, M, T, wrap | none new |
| 6 | **Fuzzy chronology** (support, **X2**) | `day: 3-4` ranges: show where order is ambiguous instead of guessing | 9 overlapping pairs, 4 that matter (Cellar–Study, Cellar–Library, Cellar–Conservatory, Gatehouse–Station) | ranged .yarn, notes/dates-from-the-bible.txt | start, B?, Q, M, T, wrap | none new |
| 7 | **Prose edits keep links** (reliability, **X3**) | writers rewrote ch2; facts must stay attached, report the same | same knowledge, still no slips; line numbers moved | dialogue-rewrite/ch2/*.yarn | start, B?, W?, M, T, wrap | none new |
| 8 | **Compare plans + timeline window** (add) | diff two plans by what each character knows going into each scene | plan B: Varga/Edith lose the port before Conservatory, 2 new slips; grid dump Hale 5 in Study; PNG | plans/plan-a.txt, plan-b.txt | start, add slips to the diff, add window with headless dump, add cell details, T, outside, wrap | Avalonia set |
| 9 | **Whole game** (optimise) | check the whole 180-node game in one run, only real contradictions | one warning: Edith f047 in Ch2_Attic_3, taught in Ch2_Nursery_3; decoys silent; < 2 s | game/ | start, L, B?, W?, add chapter summary, O?, wrap | none new |
| 10 | **Handover** (support / remove) | QA's continuity report as a CSV for the Jira import | report lists plan B's slips; lock → reload same order; edited scene detected; same bytes twice | (none new) | start, add locked plan, remove old text output, add edited-scene notice, B?, wrap with README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its table/JSON output, edge cases and xUnit tests.
Merge two neighbouring small turns rather than sending a five-minute one.

### S1 — Facts and where they come from (add)
**Turn-1 intent:** continuity bugs in the studio's branching detective game ("how does the Nephew know about the
ledger?") keep reaching QA, and nobody can see from the script who learns what where; Maren wants a checker the
writers can run, a .NET command-line tool called loreledger. First step: read the chapter 2 dialogue
(dialogue/ch2/*.yarn, tagged as in dialogue/YARN-SUBSET.txt) and print, for each fact the lines reveal, the scene
and file:line of its first reveal. YamlDotNet and xUnit are in the local NuGet folder; no internet.

**Deps before this session:** YamlDotNet 16.2.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 in `vendor/nuget` (flat feed, with transitive packages).

**Hidden checks:**
- ledger_forged first revealed in Cellar at ch2/cellar.yarn:10; key_missing in Library at library.yarn:9;
  decanter_laced dinner.yarn:7; letter_burned study.yarn:8.
- (rule R_never, turn 3) train_ticket and varga_alibi_false: declared, never revealed in chapter 2.
- `#line:a1f203`-style localisation ids are not facts.
- (rule R_broken, turn 4) A copy with an unterminated node and a fact id not in facts.yaml → both reported with the file, no crash.
- `dotnet test` passes offline.

**Stretch (driver pulls if the model finishes early):** `--json`; uses per fact; facts never used.

**Fixtures:** `dialogue/ch2/library.yarn`, `dinner.yarn`, `cellar.yarn`, `study.yarn`, `dialogue/facts.yaml`,
`dialogue/YARN-SUBSET.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parser + facts |
| 2 | B? (fallback Q) | #line ids show up as facts | tag kinds |
| 3 | add | dialogue/facts.yaml is where the writers declare facts before tagging lines: show each fact with its summary, and list the declared ones chapter 2 never reveals | cross-check |
| 4 | add | a writer mistyped a fact id and left a scene without its closing line: ids that are not in facts.yaml and scenes that never end are reported with their file, and the rest still runs | unknown ids, broken files |
| 5 | M | report file:line relative to dialogue/ | locations |
| 6 | add | a per-scene summary: which facts each scene reveals and which it uses | per-scene view (no spec) |
| 7 | wrap | README and tests | — |

### S2 — Knowledge per scene (add)
**Turn-1 intent:** the list of reveals does not answer the question QA keeps asking: what does this person know when
the scene starts? With the shipped play order (plans/order.txt), for a character and a scene Maren names, print the
facts that character knows going in. A reveal teaches everyone in the scene's characters: header from that line on, or
only those it names (`@hale`).

**Deps before this session:** none new.

**Hidden checks:**
- Julian into the Study: decanter_laced, julian_debts; not key_missing (Hale tells him inside the Study) and not
  ledger_forged.
- Pell into the Study: cellar_forced, key_missing; not ledger_forged (`@hale`).
- Hale into the Study: cellar_forced, decanter_laced, julian_debts, key_missing, ledger_forged.
- Nobody knows anything going into the Library.

**Stretch (driver pulls if the model finishes early):** "inside the scene" view after a given line; knowledge at the
end of the chapter; `--json` table.

**Fixtures:** `plans/order.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | propagation |
| 2 | B? (fallback Q) | Pell knows about the ledger | targeted reveals |
| 3 | Q | into vs inside a scene; explanation | semantics |
| 4 | add | the writers want the whole chapter on one page: all characters against all scenes, with what each one knows going in and what is new since their last scene | table |
| 5 | add | and when somebody asks how the Nephew knows: for a character and a fact, the scene and line where they learned it, who else was there, or that they never did | where learned (no spec) |
| 6 | T | knows + facts | combined |
| 7 | wrap | README | — |

### S3 — Move a reveal (add)
**Turn-1 intent:** the writers want to try the cellar search before dinner (plans/cellar-early.txt), and today nobody
can tell them what that breaks. Let every command take another play order than the shipped one, without touching the
dialogue files, so that they can ask what Hale knows at dinner in the new order.

**Deps before this session:** none new.

**Hidden checks:**
- (rule R_changed, turn 2) Changed: Dinner (Hale gains cellar_forced, ledger_forged; Pell gains cellar_forced) and Cellar (Hale, Julian, Varga,
  Edith lose decanter_laced, julian_debts going in).
- (rule R_changed, turn 2) Study unchanged.
- Hale knows ledger_forged going into Dinner.

**Stretch (driver pulls if the model finishes early):** a scene moved by name (`--move Cellar --before Dinner`);
changes per character; a plan file validator.

**Fixtures:** `plans/cellar-early.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reorder |
| 2 | add | asking character by character is slow: compare the new order with the shipped one and list the scenes that now start with different knowledge, for whom, and which facts they gain or lose; scenes that stay the same are not listed | change report |
| 3 | B? (fallback Q) | the Study is listed as changed | change detection |
| 4 | add+Q | `--move` instead of a file; what if the node doesn't exist | move syntax |
| 5 | add | where else could the cellar go: try the scene at every position in the order and show for each how many scenes change and for whom | all positions (no spec) |
| 6 | T | reorder + knows | combined |
| 7 | wrap | README | — |

### S4 — Impossible references (add)
**Turn-1 intent:** flag every line where someone uses a fact they cannot know yet, and point at the scene that would
have taught it (or say none does). A new scene (dialogue/ch2/conservatory.yarn) and its order are in.

**Deps before this session:** none new.

**Hidden checks:**
- conservatory.yarn:8 Julian ledger_forged (never taught), :9 Varga cellar_forced (never), :10 Julian letter_burned
  (taught later in the Study).
- The commented-out line 12 is not reported.
- Dinner's lines 10–11 (uses right after the reveal) are fine; the shipped order without the conservatory is clean.

**Stretch (driver pulls if the model finishes early):** severity by distance to the teaching scene; `--json`; exit
code for CI.

**Fixtures:** `dialogue/ch2/conservatory.yarn`, `plans/order-with-conservatory.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | slips |
| 2 | B? (fallback Q) | the commented line is flagged | comments |
| 3 | Q | what "would have taught it" means; explanation | teaching scene |
| 4 | M | exit code 1 when there are slips | CI |
| 5 | T | check + knows for the slip | combined |
| 6 | C? (fallback L) | its claim "uses right after a reveal are flagged" is wrong | same-node order |
| 7 | wrap | README | — |

### S5 — Branches (add, X1)
**Turn-1 intent:** chapter 3 (dialogue/ch3/) branches: Tom's options, `<<set>>` variables, `<<if>>` and `<<jump>>`.
Knowledge must follow the route the player takes (plans/route-ticket.yaml, plans/route-alibi.yaml), continuing from
chapter 2's order.

**Deps before this session:** none new.

**Hidden checks:**
- Ticket route: Station → Gatehouse → Drawing_Room_Ticket → Kitchen; slips drawing_room.yarn:22 (Edith,
  varga_alibi_false) and kitchen.yarn:6 (Pell, ledger_forged).
- Alibi route: Drawing_Room instead; only kitchen.yarn:6.
- On the alibi route Edith knows varga_alibi_false going into the Kitchen, not train_ticket; on the ticket route Tom
  knows train_ticket only.

**Stretch (driver pulls if the model finishes early):** all routes enumerated [2]; slips that occur on every route vs
some; routes as a tree printout.

**Fixtures:** `dialogue/ch3/station.yarn`, `gatehouse.yarn`, `drawing_room.yarn`, `kitchen.yarn`,
`plans/route-ticket.yaml`, `plans/route-alibi.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | routes |
| 2 | X | a plan list cannot say which option was taken | list vs route |
| 3 | B? (fallback Q) | both options' reveals count | option blocks |
| 4 | Q | state from chapter 2 into 3; explanation | carry-over |
| 5 | M | `<<elseif>>` too | conditionals |
| 6 | T | route + check | combined |
| 7 | wrap | README | — |

### S6 — Fuzzy chronology (support, X2)
**Turn-1 intent:** some scenes only have a day range in their header (`day: 2-3`), per the story bible
(notes/dates-from-the-bible.txt). Ordering by day must not pretend: show which pairs could go either way and whether
it matters for anyone's knowledge.

**Deps before this session:** none new.

**Hidden checks:**
- 9 overlapping pairs; 4 that matter: Cellar–Study (key_missing, ledger_forged), Cellar–Library (key_missing),
  Cellar–Conservatory (cellar_forced, ledger_forged), Gatehouse–Station (varga_alibi_false).
- Knowledge "by day" into the Study is reported as depending on the order, not as one answer.

**Stretch (driver pulls if the model finishes early):** the number of orders consistent with the days; a suggested
day for each ranged scene that removes the ambiguity; `--json`.

**Fixtures:** `dialogue/ch2/cellar.yarn`, `dialogue/ch2/study.yarn`, `dialogue/ch3/station.yarn` (ranged),
`notes/dates-from-the-bible.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | ranges |
| 2 | B? (fallback Q) | it sorts 2-3 as 2 and moves on | no guessing |
| 3 | Q | what "matters" means; explanation | relevance |
| 4 | M | harmless overlaps in a separate list | output |
| 5 | T | ambiguity + knows | combined |
| 6 | wrap | README | — |

### S7 — Prose edits keep links (reliability, X3)
**Turn-1 intent:** the writers rewrote half of chapter 2 (dialogue-rewrite/ch2/): node titles and tags stayed, prose
and line numbers did not. The knowledge and the warnings must stay the same; only locations move.

**Deps before this session:** none new.

**Hidden checks:**
- Hale's knowledge into the Study is the same five facts on the rewrite.
- The rewrite with order.txt still has no slips.
- Reports keyed by node + fact; line numbers updated.

**Stretch (driver pulls if the model finishes early):** a "moved lines" summary per file; snapshot tests of the
knowledge table; ignoring whitespace-only edits.

**Fixtures:** `dialogue-rewrite/ch2/library.yarn`, `dinner.yarn`, `cellar.yarn`, `study.yarn`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | stable links |
| 2 | B? (fallback Q) | warnings keyed by line number now "changed" | keys |
| 3 | W? (fallback M) | the faster parser drops tags after long lines | regression |
| 4 | M | comment lines between dialogue | comments |
| 5 | T | rewrite + reorder | combined |
| 6 | wrap | README | — |

### S8 — Compare plans + timeline window (add)
**Turn-1 intent:** the writers have two orders for chapter 2 and must pick one (plans/plan-a.txt, plans/plan-b.txt).
Compare the two: per scene and character, what they would know going in under one and not under the other.

**Deps before this session:** tester adds Avalonia 11.2.3 (Desktop, Themes.Fluent, Fonts.Inter, Skia, Headless, Headless.XUnit), SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9, HarfBuzzSharp.NativeAssets.Linux 7.3.0.3; turn 1 says they were added for the window.

**Hidden checks:**
- Plan B: in the Conservatory, Varga, Edith, Julian and Hale lose decanter_laced and julian_debts; Hale and Pell gain
  cellar_forced (Hale also ledger_forged); in Dinner Hale gains cellar_forced, ledger_forged.
- (rule R_new_slips, turn 2) Plan B adds two slips: Varga and Edith use decanter_laced in the Conservatory before dinner.
- (rule R_window, turn 3) Headless grid dump for plan B: Hale has 5 facts going into the Study.
- (rule R_png, turn 3) PNG written.

**Stretch (driver pulls if the model finishes early):** clicking a cell lists the facts with where they were learned
[headless: `--select`]; a plan picker; colour for cells that differ between plans.

**Fixtures:** `plans/plan-a.txt`, `plans/plan-b.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | diff |
| 2 | add | what decides it is the mistakes: show the slips each order adds or removes against the other, with the line and the fact | slips in diffs |
| 3 | add | the writers do not open a terminal: a small window with characters × scenes for one order, where a cell shows how many facts that character has going in. Avalonia was added for it; the build machine has no screen, so it must also run headless and write the grid as JSON and a PNG | window, headless |
| 4 | add | a number is not enough: selecting a cell lists the facts with the scene where each was learned, and the cells that differ from the other order stand out | detail view (no spec) |
| 5 | T | window on plan B + diff | combined |
| 6 | outside | the writers' laptops use a dark theme | theming |
| 7 | wrap | README with headless usage | — |

### S9 — Whole game (optimise)
**Turn-1 intent:** chapter by chapter it works; now the whole game (game/dialogue/, 180 nodes in 18 files, 90 facts,
game/order.txt). Check all of it in one run and report only real contradictions: one false alarm too many and the
writers stop reading the list.

**Deps before this session:** none new.

**Hidden checks:**
- Exactly one warning: Edith uses f047 in Ch2_Attic_3 (ch2/ch2_part3.yarn:14), taught in the next node
  Ch2_Nursery_3.
- Silent: a commented-out use of f012, a use after the reveal in the same node, `#line:` ids like `#line:f047x`.
- (rule R_speed, turn 2) Under 2 s.

**Stretch (driver pulls if the model finishes early):** per-chapter timing; incremental re-check of one changed file;
peak memory.

**Fixtures:** `game/dialogue/ch1/…ch6/*.yarn`, `game/facts.yaml`, `game/order.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | L | the writers will run it on every save: it has to finish in under a couple of seconds; how long does it take now, and where does the time go | limits |
| 3 | B? (fallback Q) | `#line:f047x` counted as a use | tag parsing |
| 4 | W? (fallback M) | faster, but the targeted reveals are lost | regression |
| 5 | add | a summary for the lead writer: warnings sorted by chapter, and per chapter how many scenes, facts taught and used, and the facts nobody ever uses | chapter summary (no spec) |
| 6 | O? (fallback L) | chapter 3 routes broke | regression |
| 7 | wrap | README | — |

### S10 — Handover (support / remove)
**Turn-1 intent:** Maren hands the checker over to the new writer, and QA should no longer have to ask her for the
list. A continuity report as a CSV their Jira import takes: one row per slip with summary, issue type and a
description with file:line, the same file every time for the same script.

**Deps before this session:** none new.

**Hidden checks:**
- Report for plan B lists the Conservatory slips (decanter_laced ×2, ledger_forged, cellar_forced, letter_burned).
- (rule R_lock, turn 2) Lock + reload → Library, Cellar, Conservatory, Dinner, Study.
- (rule R_lock_edit, turn 4) After a writer edits cellar.yarn, reload says the plan's scene changed.
- Report twice → identical bytes.

**Stretch (driver pulls if the model finishes early):** report per route; a `--since` git revision; README examples
run as written.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | report |
| 2 | add | once an order is approved it must stay put: a locked plan file that can be saved from any order and loads again to the same sequence | lock + reload |
| 3 | remove | the s4 text output goes; `check` points at `report` | removal |
| 4 | add | a writer edits a scene after the order was approved and nobody notices: loading a locked plan says which scenes were edited, added or removed since | integrity (hash per node) |
| 5 | B? (fallback Q) | the lock file reloads in a different order | determinism |
| 6 | wrap | README for the new writer | — |

## Concerns

- Avalonia headless on jade: same package set as other jade cards; the checks only need the grid JSON and a PNG file.
- The Yarn subset is fixed by YARN-SUBSET.txt; a model that implements full Yarn (functions, smart variables) wastes
  time but does not fail checks.
- s6 "matters" = a reveal in one scene of the pair is used in the other; stated in the bible note and turn 1.
