# rescueroute — daily van routes for a food-rescue charity from its planning workbook (Python 3.12, openpyxl, pytest, CLI + XLSX driver sheets and CSV plans, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept, product renamed rescueroute) · **Domain:** charity logistics / vehicle routing · **Depth:** 3/5 · **Platform:** CLI + library, XLSX/CSV files

**Persona:** Dan Okonjo, 40, operations coordinator at a food-rescue charity in Leeds (fictional), a former logistics
analyst who writes Python. Each morning he builds the van routes on a whiteboard from the shared planning workbook
(Google Sheets exported as XLSX): which volunteer collects which supermarket's surplus and drops it at which pantry,
within ready times, pantry receiving windows and van capacities (ambient and chilled crates). When a driver drops out
at 8 am, everything is redone by phone. He made a travel-time matrix once with OSRM for all addresses. He wants a tool
he can tweak himself: no solver library, rules he can read.

**Why not an existing tool:** route planners for couriers want subscriptions, addresses geocoded live and drivers
with apps; his volunteers get a printed sheet. He needs his rules (pantry windows, chilled crates, partial offers,
dock bays, consent for phone numbers) and a re-plan that does not reshuffle everyone.

## Stack

**Language / toolchain:** Python 3.12, `openpyxl 3.1.5` from s1, `pytest 8.3.3`; stdlib otherwise. Packaging
`pyproject.toml`, `python -m rescueroute`. Routing is hand-written (exhaustive search for small days, cheapest
insertion for re-plans); no OR-Tools.

**Kept hand-written (the measurable core):** the workbook reader (merged cells, text times, Y/y/Yes), the timeline
evaluator (waits, windows, capacities), the exhaustive planner with pruning, reasons for unserved offers, status and
cancellation handling, offer splitting, dock bays, the two objectives, privacy filtering, reconciliation.

**System libraries:** none. **Vendoring:** wheels in a local wheelhouse before s1. **Size:** venv ≈ 20 MB, data 0.1 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure Python + openpyxl wheel |
| Run offline | PASS | local XLSX/CSV/text |
| Assets obtainable | PASS | generated workbooks (openpyxl) with the messiness of a shared sheet, an asymmetric matrix for 15 fictional addresses, WhatsApp-style messages |
| Testable objectively | PASS | timelines follow written rules exactly; plans are checked by the optimum value of an exhaustive search on small days (6 offers, 3 drivers) plus the product's own rule check, whose correctness is pinned by the timeline specs; the re-plan rule is deterministic |
| Size | PASS | ≈ 0.1 MB |
| Display | PASS | no GUI |

## Assets

**Where the persona keeps it:** next to the project: `planning/` (`plan_2026-03-14.xlsx` with a Whiteboard sheet,
`plan_2026-03-17.xlsx` two-window pantries, `plan_2026-03-21.xlsx` big offer, `plan_2026-03-28.xlsx` depot drops,
`ROUTING_NOTES.md`, `approved_2026-03-14.csv`, WhatsApp messages `status_2026-03-14_1034.txt` and
`cancel_2026-03-14_0805.txt`, `partial_offers_note.txt`, `dock_rules.txt`, `priorities_note.txt`, `privacy_note.txt`),
`travel/travel_minutes.csv` (+ README), `report/trustee_report_fields.csv`.
**Local set:** `assets/ranked-volunteer-pickup-dependency-planner/` (see ASSETS.md).

**Truth:** offers as read, whiteboard timeline and problems, optimum driving totals (exhaustive), unserved reasons,
timeline after a status message, deterministic re-plan, split offers, dock timeline, both objectives, phones and
consent, reconciliation. **Check-only:** `check_inputs/plan_check_tiny.xlsx` (a four-offer day with known optimum).

## Product thinking

**Vision.** `rescueroute plan` each morning gives every volunteer a sheet that keeps every rule and drives as little
as possible; a cancellation or an empty store is handled in a minute without reshuffling everyone; at the end of the
day the trustees' numbers reconcile.

**Who uses it and why.** Dan each morning; the volunteers via printed sheets; the weekend coordinator from s10.

**Core domain model.** Day → offers (store, ready, crates, chilled, recipient, status) → recipients (windows) →
drivers (van, base, shift) → vans (ambient, chilled) → routes (P/D stops) → timeline → plan → messages (status,
cancel) → handoff.

**Hard technical cores.** Spreadsheet realism; a timeline with waits and multi-window pantries; exhaustive search with
pruning (time only grows, loads must stay legal); explaining infeasibility; minimal-change re-planning; shared
resources across routes (dock bays) needing an event simulation; two objectives; privacy in hidden columns.

**Done at month 10.** Reads the workbook as people fill it, evaluates and plans days, handles empty stores and
cancellations, splits big offers, queues at the depot, offers two plans, prints privacy-safe sheets and reconciles.

**Prompt guards.**
- Turn 1 of s1 says where `planning/` and `travel/` are and that `planning/ROUTING_NOTES.md` holds the rules.
- No prompt asks to call OSRM or any online map; the matrix is given.
- Q turns ask for an explanation only.

**Product over months:** read → timeline + best plan → two windows (clash) → empty store (clash) → cancel → partial
offers (clash) → dock → two plans → privacy → handoff.

**Planted clashes (X):**
- **X1 (s1 → s3): a pantry has one receiving window.** In March 14's workbook every pantry has one window; on the
  17th three pantries receive 10-11 and 14-15. Windows become lists; a drop may wait for the second one; an offer
  ready at 14:40 can make neither and must be reported (`no_window`).
- **X2 (s2 → s4): a plan is fixed once made.** Up to s3 plans are computed and printed. At 10:34 Joan finds
  nothing at Northgate: the approved plan must be re-timed from a message (stop still costs 10 min, the drop
  disappears, later times move up).
- **X3 (s1 → s6): an offer is collected whole.** The 30-crate clearance does not fit any van; offers can be split
  into a van-load and an open remainder for the afternoon, with ids that still trace back.

**Fixtures:** see Assets; generator `gen/make_assets.py` (seeded, openpyxl) + reference `gen/rrref.py` (evaluator,
exhaustive planner, cheapest insertion).

**Test surface (guessed in `reference_adapter.py`; the model invents the real CLI):** `rescueroute offers WB
[--split]`, `timeline WB --travel M --whiteboard [--dock RULES]`, `check WB [--plan P]`, `plan WB -o P`, `summary P`,
`unserved P`, `status WB --plan P --message MSG`, `replan … --message MSG [--unplaced]`, `compare WB`, `sheets WB -o
DIR`, `handoff WB --plan P --message MSG [--by-recipient]`. `pytest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the day** (add) | why the whiteboard has to go; list today's offers from the planning workbook: store, ready time, crates, chilled, recipient, status | offers == truth; text time "9:30"; Y/y/Yes; merged store cell; withdrawn row kept with status | planning/plan_2026-03-14.xlsx, planning/ROUTING_NOTES.md, travel/travel_minutes.csv, travel/README.txt | start, B?, B?, add crates per pantry, add drivers and van space, Q, T, wrap | openpyxl 3.1.5, pytest 8.3.3 |
| 2 | **First routes** (add) | timeline of this morning's whiteboard routes, rule breaks flagged | whiteboard timeline and problems == truth (chilled in the Berlingo); best total 190 min; own plan breaks no rule; tiny check-time day optimum | none new | start, B?, add least-driving plan, add comparison, add driver sheets, T, wrap | none new |
| 3 | **Windows that cannot work** (add, **X1**) | two pantries receive 10-11 and 14-15; unserved offers with the reason | unserved == truth (no_window, chilled_too_big); best total 202 for the rest; no rule broken; Saturday unchanged | planning/plan_2026-03-17.xlsx | start, X, B?, M, T, wrap | none new |
| 4 | **Failed collection** (reliability, **X2**) | a store had nothing: re-time the approved plan from the WhatsApp message | timeline after status == truth; other messages do not crash | planning/approved_2026-03-14.csv, planning/status_2026-03-14_1034.txt | start, X, B?, Q, T, wrap | none new |
| 5 | **Driver cancels** (add) | a driver drops out: re-plan keeping the others' routes | re-plan == truth (cheapest insertion by offer id); unplaced == truth; status unchanged | planning/cancel_2026-03-14_0805.txt | start, B?, M unplaced with reason, add what changed per driver, T, wrap | none new |
| 6 | **Partial offers** (add, **X3**) | a store offers 30 crates; take a van-load, keep the rest open for the afternoon | split == truth (24 + O-0402-R 6 at 14:00); plan keeps rules; Saturday unchanged | planning/plan_2026-03-21.xlsx, planning/partial_offers_note.txt | start, X, B?, Q, T, wrap | none new |
| 7 | **Dock slots** (add) | two bays at the depot, 20 min each | dock timeline == truth (two vans wait); other days unchanged | planning/plan_2026-03-28.xlsx, planning/dock_rules.txt | start, B?, M, Q, T, wrap | none new |
| 8 | **Two plans** (add) | shortest driving vs earliest delivery, with totals | both optimum values == truth; default unchanged; ≤ 60 s | planning/priorities_note.txt | start, B?, L, Q, T, wrap | none new |
| 9 | **Privacy** (remove) | no recipients' phones without consent; strip hidden columns from printed sheets | no non-consented numbers or private notes in any sheet XML; consented number kept; plan unchanged | planning/privacy_note.txt | start, remove, B?, Q, T, wrap | none new |
| 10 | **Shift handoff** (add) | end of day: what was collected, what wasn't and why | reconciliation and per-recipient == truth; tests pass | report/trustee_report_fields.csv | start, M totals, add crates per recipient, add handoff view, Q, wrap README | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Read the day (add)
**Turn-1 intent:** every morning Dan works out on a whiteboard which volunteer's van collects which supermarket's
surplus for which pantry, and when a driver drops out at 8 am he redoes it all by phone; he wants his own Python
tool, `rescueroute`, with rules he can read and change. First step: read today's offers from the planning workbook
(`planning/plan_2026-03-14.xlsx`) and list them with store, ready time, crates, chilled or not, where each goes and
its status. openpyxl and pytest are in the wheelhouse.

**Deps before this session:** openpyxl 3.1.5, pytest 8.3.3 wheels.

**Hidden checks:** offers == truth (7 rows, including the text time, the chilled spellings and the merged store cell); (rule) the
withdrawn row listed with its status. pytest passes.

**Stretch:** the list sorted by ready time, or by pantry.

**Fixtures:** planning/plan_2026-03-14.xlsx, planning/ROUTING_NOTES.md, travel/travel_minutes.csv, travel/README.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | workbook reading |
| 2 | B? (fallback Q) | Northgate's ready time and the second Hartley's store are blank | text time, merged cells |
| 3 | B? (fallback Q) | the Brookfield row vanished | status kept |
| 4 | add | crates per pantry for the day, ambient and chilled apart, next to when each pantry receives (the Recipients sheet) | totals (no spec) |
| 5 | add | who is driving today: each driver's shift and van with its ambient and chilled space (Drivers and Vans sheets), and whether the day's crates fit in the vans at all | drivers and space (no spec) |
| 6 | Q | why not read the Google Sheet live (explain only) | — |
| 7 | T | tests with a three-row workbook made in the test | tests |
| 8 | wrap | README | — |

### S2 — First routes (add)
**Turn-1 intent:** before a tool plans anything, Dan wants to trust its clock: work out the timeline of this morning's
whiteboard routes (the Whiteboard sheet in the same workbook), stop by stop, with the matrix
(`travel/travel_minutes.csv`) and his rules (`planning/ROUTING_NOTES.md`), and flag every stop that breaks a rule.

**Deps before this session:** none new.

**Hidden checks:** (rule) whiteboard timeline == truth (waits, 10/15 min service); problems == truth (chilled crates
in the Berlingo); (rule R_best, turn 3) best plan 190 min, 6 served; (rule R_plan, turn 3) the plan passes its own check; (rule R_best) tiny check-time day optimum.

**Stretch:** `--explain` for one driver [prints each wait with its cause].

**Fixtures:** none new (the Whiteboard sheet is in the s1 workbook); check-time `check_inputs/plan_check_tiny.xlsx`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | timeline and rules |
| 2 | B? (fallback Q) | Mick arrives early at a pantry and the tool unloads straight away | waiting for the window |
| 3 | add | now let it plan the day itself: every offer collected, no rule broken, and as little driving as possible. With six offers and three drivers it can try every option | least-driving plan |
| 4 | add | show his whiteboard and the tool's plan next to each other: minutes driven per driver, the total, and which offers changed van | comparison (no spec) |
| 5 | add | the volunteers still get paper: one printable XLSX sheet per driver with the stops in order, times, crates, addresses and the phone number to call at each pantry | driver sheets (no spec) |
| 6 | T | tests for waiting, loading and unloading times | tests |
| 7 | wrap | README | — |

### S3 — Windows that cannot work (add, X1)
**Turn-1 intent:** Tuesday's workbook (`planning/plan_2026-03-17.xlsx`): three pantries only receive 10-11 and 14-15.
If an offer cannot make any window, leave it unserved with the reason; plan the rest.

**Deps before this session:** none new.

**Hidden checks:** (rule) unserved == truth (O-0332 chilled_too_big, O-0334 no_window); best total 202 for the other
five; no rule broken; Saturday's plan unchanged.

**Fixtures:** planning/plan_2026-03-17.xlsx.

### S4 — Failed collection (reliability, X2)
**Turn-1 intent:** paste the WhatsApp message (`planning/status_2026-03-14_1034.txt`): the store had nothing. The
approved plan (`planning/approved_2026-03-14.csv`) must stay valid afterwards with the space freed; show the new
times.

**Deps before this session:** none new.

**Hidden checks:** (rule) the stop still costs 10 min, the drop disappears, later times move; other messages (e.g. a
cancellation) do not crash the status command.

**Fixtures:** planning/approved_2026-03-14.csv, planning/status_2026-03-14_1034.txt.

### S5 — Driver cancels (add)
**Turn-1 intent:** a driver drops out at 08:05 (`planning/cancel_2026-03-14_0805.txt`) and the approved plan has to
hold without her. Re-plan keeping everyone else's route unchanged where possible: insert the cancelled driver's offers
one at a time (offer id order) at the cheapest place that keeps every rule.

**Deps before this session:** none new.

**Hidden checks:** re-plan == truth; unplaced == truth (none); (rule R_diff, turn 4) per-driver changes shown; status handling
unchanged.

**Fixtures:** planning/cancel_2026-03-14_0805.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | cheapest insertion |
| 2 | B? (fallback Q) | Priya's own stops were reshuffled although she only had to take Joan's offers | others keep their order |
| 3 | M | nobody has room for the last offer on a full day: list what could not be placed and which rule stopped each driver from taking it | unplaced offers (reason part no spec) |
| 4 | add | Dan has to ring only the people it touches: show per driver what changed, the new stops, the new times and the extra driving, and who has no change at all | R_diff |
| 5 | T | a cancellation when the driver had no offers, and one with a name he does not know | tests |
| 6 | wrap | README | — |

### S6 — Partial offers (add, X3)
**Turn-1 intent:** Hartley's offers 30 crates on the 21st (`planning/plan_2026-03-21.xlsx`); take a van-load and keep
the rest as an open offer for the afternoon (`planning/partial_offers_note.txt`).

**Deps before this session:** none new.

**Hidden checks:** (rule) split == truth (24 now, O-0402-R 6 crates ready 14:00, open); the plan keeps every rule;
Saturday unchanged.

**Fixtures:** planning/plan_2026-03-21.xlsx, planning/partial_offers_note.txt.

### S7 — Dock slots (add)
**Turn-1 intent:** on the 28th four vans bring everything back to the depot (`planning/plan_2026-03-28.xlsx`); only
two can unload at once, 20 minutes each (`planning/dock_rules.txt`); schedule around it.

**Deps before this session:** none new.

**Hidden checks:** (rule) dock timeline == truth (Joan and Priya wait in the yard); pantry days unchanged.

**Fixtures:** planning/plan_2026-03-28.xlsx, planning/dock_rules.txt.

### S8 — Two plans (add)
**Turn-1 intent:** the trustees asked why food isn't delivered earlier; show the shortest-driving plan and the
earliest-delivery plan side by side with totals (`planning/priorities_note.txt`).

**Deps before this session:** none new.

**Hidden checks:** (rule) both optimum values == truth (190 min; 3,969); the default plan unchanged; under 60 s.

**Fixtures:** planning/priorities_note.txt.

### S9 — Privacy (remove)
**Turn-1 intent:** driver sheets must not show recipients' phone numbers unless they agreed, nor other drivers'
mobiles, and the hidden "Private notes" column must not be in the printed workbook (`planning/privacy_note.txt`).

**Deps before this session:** none new.

**Hidden checks:** (rule) none of the four non-consented numbers or the private note in any written sheet's XML; the
consented number present; plan unchanged.

**Fixtures:** planning/privacy_note.txt.

### S10 — Shift handoff (add)
**Turn-1 intent:** the trustees' report has to show where the food went and what never left a store. At the end of the
day export every offer, withdrawn ones too, with crates offered, crates collected and the outcome, and the reason
where nothing was collected: the Collected and Not collected sections of `report/trustee_report_fields.csv`.

**Deps before this session:** none new.

**Hidden checks:** reconciliation == truth (Northgate nothing_ready, Brookfield withdrawn); (rule R_recipient, turn 3) per recipient ==
truth; tests pass.

**Fixtures:** report/trustee_report_fields.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | outcomes per offer |
| 2 | M | a totals line the treasurer can check: offered = collected + not collected, and a clear message if a day does not tie out | R_reconcile |
| 3 | add | the second half of the report: crates delivered per recipient, ambient and chilled apart, with pantries that got nothing shown as 0 | by recipient |
| 4 | add | the weekend coordinator takes over on Saturday: one command that prints the day so far for a handoff, with offers still open, who is out and what is left to phone about | handoff view (no spec) |
| 5 | Q | an offer that was collected short (explain only) | — |
| 6 | wrap | README for the weekend coordinator: a whole day from the workbook to the report | — |

## Concerns

- **Optimality checks** rely on small days and an exhaustive search; the product is asked for exhaustive search
  explicitly on six offers, so heuristics are not judged against an optimum they cannot reach.
- **Plan validity** is checked through the product's own rule check, whose correctness is pinned by exact timeline
  and problem specs on fixed routes.
- **Persona** is technical (former logistics analyst); the charity, stores, pantries and people are fictional;
  phone numbers are in Ofcom's drama ranges (0113 496 0xxx, 07700 900xxx).
