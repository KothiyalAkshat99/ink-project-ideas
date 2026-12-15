# switchsheet — switching schedule desk-checker for an 11 kV network (Python 3.12, pytest, Textual from s5, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#22`, audit v3 verdict PASS) ·
**Domain:** electricity distribution operations · **Depth:** 4/5 · **Card id:** `switchsheet`

**Persona:** Hamza Siddiqui, 36, outage planning engineer in a distribution network operator's control room (fictional,
unnamed). He was a protection engineer and writes Python for the team's reporting. Every week he desk-checks about
thirty switching schedules written by field planners against a printed diagram. Last month one would have closed a
ring main unit onto a section still earthed from the day before; the field crew's own check caught it. He wants a tool
that replays each schedule on the network model and catches what a tired eye misses. Careful, procedural, allergic to
tools that pretend to know more than the diagram.

**Why not an existing tool:** commercial switching management lives inside the control system (and is being
procured, see s8); OpenDSS and load-flow tools simulate power flow, not procedure. Hamza wants a desk-check aid over the
schedules as planners write them.

**Framing:** a desk-check aid, never used to operate anything.

## Stack

**Language / toolchain:** Python 3.12, pytest; a package `switchsheet` run as `python -m switchsheet`. Pure standard
library until s5; Textual for the TUI from s5. Wheels provided offline.

| Package (pinned) | Why (one line) | From |
|---|---|---|
| `pytest 8.3.3` | tests | s1 |
| `textual 0.86.2` (+ `rich 13.9.4`, `markdown-it-py 3.0.0`, `mdurl 0.1.2`, `pygments 2.18.0`, `platformdirs 4.3.6`, `typing_extensions 4.12.2`) | TUI to step through a schedule | s5 |

**Kept hand-written (the measurable core):** the network and schedule parsers, connectivity (union-find, later
incremental), the four safety rules, the outage register state, cross-schedule merge, the OpenDSS reader and mapping
report, exercise scoring, the suggestion planner (until s8).

**System libraries:** none. **Size:** venv ≈ 25 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Python on jade; Textual and pytest as wheels |
| Run offline | PASS | text files in, text out; the TUI has a headless snapshot mode for checks |
| Assets obtainable | PASS | real IEEE feeders from the OpenDSS test repository (BSD-3-Clause style licence, recorded); the rest generated |
| Testable objectively | PASS | the generator's network model gives customers off, dead nodes and rule hits per step |
| Size | PASS | 2.6 MB committed |
| Growth | PASS | network → replay → rules → OpenDSS → TUI → register + cross-check + suggest → source identity → suggest removed → training → scale |

## Assets

**Where the persona keeps it:** `networks/` (GIS exports he tidies), `schedules/<month>/` (as planners send them),
`register/` (planned outages), `notes/`, `opendss/`, `training/`.
**Local set:** `assets/switchsheet/`: 2.6 MB committed; truth 10 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| IEEE 13, 34 and 123-bus test feeders (OpenDSS format) + `License.txt` | `dss-extensions/electricdss-tst` (master, `Version8/Distrib/IEEETestCases/`), BSD-3-Clause style; URLs and sha256 in ASSETS.md | 52 KB | s4 |
| Coldharbour/Eastfield network, Southmoor update, 20k-node region | generated (CC0) | 2.5 MB | s1-s10 |
| Schedules (June, July, week 33), outage register, exercises | generated in the planners' format (CC0) | 17 KB | s2-s10 |
| Notes (formats, rules, mapping, source identity, ADMS) | generated in Hamza's voice (CC0) | 3 KB | s1-s8 |
| `check_inputs/` malformed network and schedule | generated, never staged | <1 KB | hunts |
| `truth/switchsheet.json` | generator | 10 KB | all checks |

## Product thinking

**Vision.** Drop in the week's schedules: each is replayed on the network from that day's state, every step shows what
is live and who is off, every breach of the standing orders is named with its step, and schedules on the same day are
checked together. Seniors turn checked schedules into exercises for new control engineers.

**Who uses it and why.** Hamza and two other outage planners daily; field planners get the reports back; senior
control engineers use the exercises.

**Core domain model.**
- `Network` (busbars with switchboard groups, sources, breakers, switches with type, earth switches, loads with
  customer counts), `State` (open/closed, earths applied).
- `Schedule` (id, date, steps: time, action, device or node, role), `Replay` (state and customers off per step),
  `RuleHit` (schedule, step, rule).
- `OutageRegister` (date, outage, device, state), `Exercise` (scenario, model answer, scoring).

**Hard technical cores.** Connectivity per step with earths and sources; four rules with exact semantics; starting
state from a register; merging two schedules in time order; reading real OpenDSS files with redirects and
continuations; incremental connectivity for 20k nodes.

**Done at month 10.** `switchsheet` checks the week's 30 schedules on the full region in under two seconds, from each
day's outage state and against each other, imports OpenDSS feeders for testing, has a TUI to step through, scores
training exercises, and leaves schedule generation to the control room's ADMS.

**Prompt guards.** Turn 1 of every session says where the files are and that pip installs come from the offline
wheels. Prompts quote what Hamza sees (a schedule step, a standing order), never truth.

**Planted clashes (X):**
- **X1 (s6 → s8): suggested schedules.** In s6 Hamza wants the tool to propose an isolation schedule for a node so
  planners start from something checked. In s8 the control room's new ADMS takes over schedule generation (it works from
  the live model and the local operating notes); all generated schedules must come from one place, so the suggest
  feature goes and the checker stays.
- **X2 (s3 → s7): "different sources".** s3's rule is written loosely; a Southmoor schedule paralleling two transformers
  on one switchboard shows what it must mean.

**Test surface (GUESSES until built):** `python -m switchsheet state NET [--open D] [--close D]`, `replay NET SCH
[--register R]`, `check NET SCH... [--register R]`, `day NET --date D SCH...`, `dss import|state FILES [--open S]`,
`suggest NET NODE`, `tui NET SCH [--headless-snapshot --steps N]`, `exercise score NET EX ANSWER`, `week NET DIR`;
`pytest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **The network and what is live** (add) | why the desk check needs a tool; parse his network format; what is live in the normal state and who is off | normal state: nobody off of 8,430; CB-F3 open → 879 off, F3 nodes dead | `networks/coldharbour_11kv.net`, `notes/network_format.txt` | B busbar groups, add open/close devices, add dead nodes, wrap | pytest |
| 2 | **Replaying a schedule** (add) | read a schedule, carry out its switching on the network, print the state it leaves | SS-0611-01 ends with 335 off at N-F2-3/4; 0 after step 2, 335 after step 3 | `schedules/2025-06/SS-0611-01_F2_cable_joint.sch`, `notes/schedule_format.txt` | add per-step view, B prove_dead on a node, add schedule check, add loads lost and restored, Q unknown devices | none new |
| 3 | **Safety rules** (add) | a desk check with the first standing order: an earth applied to live equipment | each of four schedules hit with the right rule; SS-0612-04 at step 5; SS-0611-01 clean | `schedules/2025-06/SS-0612-02_F4_pole_change.sch`, `SS-0612-04_F1_cable_repair.sch`, `SS-0613-01_F5_disconnector.sch`, `SS-0613-03_F6_F7_transfer.sch`, `notes/safety_rules.txt` | add close onto earth with steps, add disconnector breaking load, B load-break switches, add paralleling sources, add planner report per folder, Q what is "different sources" | none new |
| 4 | **IEEE feeders from OpenDSS** (support) | import the 13-bus OpenDSS feeder as a network and open its switch | 13-bus: 671692 open → 692 and 675 (4 loads); capacitors/regcontrols reported; 123-bus: Sw3 → 16 loads | `opendss/*`, `notes/opendss_mapping.txt` | B phase suffixes, add mapping report, add 123-bus with redirects, B redirect files, add export to his network format, Q normally-open stubs | none new |
| 5 | **A TUI to step through** (add) | a terminal screen to walk through a schedule step by step, also printed as plain text for tests | step 3 of SS-0611-01 shows 335 off; step 5 of SS-0612-04 shows the rule | — | B snapshot without a terminal, add rule hits per step, add trial switching, add schedule list, Q showing earths | textual |
| 6 | **Outages already in place** (add) | desk-check a schedule from its date's state in the planned-outage register | SS-0614-02 closes onto PO-118's earth; SS-0621-02 onto SS-0621-01's earth; alone it is clean; suggestion for N-F4-3 | `register/planned_outages_2025-06.csv`, `schedules/2025-06/SS-0614-02_F5_F6_tail.sch`, `SS-0621-01_F3_overhead.sch`, `SS-0621-02_F4_F3_backfeed.sch` | add same-day merge, B register date, add suggest, add what is still off normal in the evening | none new |
| 7 | **One switchboard, two transformers** (reliability, fix) | Southmoor has two transformers on one switchboard: different sources means different busbar groups | SS-0703-01 not flagged; interconnector SS-0703-02 still flagged | `networks/coldharbour_11kv_2025-07.net`, `schedules/2025-07/*`, `notes/source_identity.txt` | O s3, add supply path of a node, add comparison of two network files, Q groups missing in old files | none new |
| 8 | **Suggestions come from the ADMS** (remove) | remove the suggest feature (the ADMS generates schedules now); the desk check stays | the help no longer offers suggest; rules unchanged | `notes/adms_generator.txt` | O shared helpers, add sign-off record, refactor to one switching state, wrap | none new |
| 9 | **Training exercises** (add) | score a trainee's answer to the first exercise by customer minutes lost from the trip until 16:00 | trainee A 72,632 min, no hits; trainee B earth on live, 45,727; model 52,976 | `training/EX-01_F2_fault.txt`, `training/EX-01_model_answer.sch`, `training/answers/*` | add rule breaches as faults, B minutes from the fault time, add debrief table, add exercise from a schedule, Q ranking | none new |
| 10 | **The week on the full network** (optimise) | the full region and week 33's 30 schedules in one run under two seconds, same hits | right hits on the schedules; under 3 s wall time | `networks/region_20k.net`, `schedules/2025-08-week33/` | B recompute per step, add week sheet, L screen on the full region, O results changed, add changes since the last check | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a parser, a rule, a view, with pytest cases).

### S1 — The network and what is live (add)
**Turn-1 intent:** every week Hamza desk-checks about thirty switching schedules against a printed diagram, and
last month one would have closed a ring main unit onto a section still earthed from the day before; he wants a
Python 3.12 tool, `switchsheet`, that replays schedules on the network model and catches what a tired eye misses.
First step, the network alone: parse his network format (`networks/coldharbour_11kv.net`, described in
`notes/network_format.txt`), trace from the sources what is energised in the normal state, and print how many of
the connected customers are off supply.

**Hidden checks:**
- Normal state: 0 customers off out of 8,430.
- (rule R_devices, turn 2) CB-F3 open: 879 off.
- (R_dead_nodes) N-F3-1 to N-F3-6 listed dead, no F4 node.
- (hunt) a malformed network file gives an error, not a traceback.

**Fixtures:** `networks/coldharbour_11kv.net`, `notes/network_format.txt`; check-only `check_inputs/bad_network.net`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parser, traversal |
| 2 | add | open or close named devices from the normal state (CB-F3, say) and see how many customers go off | state |
| 3 | add | the state should also name every dead node, not only give a customer count | output |
| 4 | B? | "a typo in the export crashes it" | errors |
| 5 | wrap | README | — |

### S2 — Replaying a schedule (add)
**Turn-1 intent:** the planners send a switching schedule as a text file (`notes/schedule_format.txt`), and Hamza
still moves the open points by hand to see where it ends. Read one, carry out its switching on the network from the
normal state, and print the state it leaves behind: what is dead and how many customers are off. Start with
`schedules/2025-06/SS-0611-01_F2_cable_joint.sch`.

**Hidden checks:**
- After SS-0611-01, 335 customers off: N-F2-3 and N-F2-4.
- (R_per_step, turn 2) 0 off after step 2 (F1 backfeed closed first), 335 after step 3.
- (hunt) a malformed schedule gives an error, not a traceback.

**Fixtures:** `schedules/2025-06/SS-0611-01_F2_cable_joint.sch`, `notes/schedule_format.txt`; check-only
`check_inputs/bad_schedule.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | replay | steps |
| 2 | add | the end state hides what happens on the way: print the state after every step, time and device with the customers off at that moment | per-step view |
| 3 | B? | "prove_dead on a node crashed" | node vs device |
| 4 | add | planners mistype: go over a schedule before it is replayed and list, all at once with their step, devices or nodes the network does not have, times that run backwards, and steps that change nothing (opening what is already open) | schedule check (no spec) |
| 5 | add | customer letters go out from this: for each step name the loads that lose supply and the ones that get it back, with their customers, and for the whole schedule how long each was off | who is off and how long (no spec) |
| 6 | Q | what a replay should do at an unknown device, stop or go on (explain only) | validation |

### S3 — Safety rules (add; X2 planted)
**Turn-1 intent:** now the reason for all this: a desk check that reads a schedule against the control room's standing
orders (`notes/safety_rules.txt`). One order at a time, the worst first: an earth applied to something still live.
SS-0612-02 (`schedules/2025-06/SS-0612-02_F4_pole_change.sch`) from last week does exactly that; SS-0611-01 is clean
and should say so.

**Hidden checks:**
- (R_four_rules, turn 5) SS-0612-02 earth on the live side; SS-0612-04 close onto earth; SS-0613-01 disconnector breaking load; SS-0613-03
  paralleling Coldharbour with Eastfield.
- (R_step_numbers, turn 2) SS-0612-04's hit is at step 5.
- SS-0611-01 is clean.

**Fixtures:** `schedules/2025-06/SS-0612-02_F4_pole_change.sch`, `schedules/2025-06/SS-0612-04_F1_cable_repair.sch`,
`schedules/2025-06/SS-0613-01_F5_disconnector.sch`, `schedules/2025-06/SS-0613-03_F6_F7_transfer.sch`,
`notes/safety_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rules | semantics |
| 2 | add | next order: closing a switch onto an earth, as `schedules/2025-06/SS-0612-04_F1_cable_repair.sch` does when it restores before the earth is off; the planner needs the step number of every hit to find it | close onto earth, steps |
| 3 | add | breaking load on a disconnector: `schedules/2025-06/SS-0613-01_F5_disconnector.sch` opens one that carries customers | disconnector rule |
| 4 | B? | "load-break switches flagged as disconnectors" | types |
| 5 | add | the last order: joining two live parts fed from different sources; `schedules/2025-06/SS-0613-03_F6_F7_transfer.sch` closes NOP-67 between Coldharbour and Eastfield | paralleling, all four orders |
| 6 | add | the report goes back to the planners: check a whole folder in one go, and for each hit say why in words, with the earth, the live side or the customers that make it a breach; clean schedules listed at the end | planner report (no spec) |
| 7 | Q | what "different sources" means (explain only) | definition |

### S4 — IEEE feeders from OpenDSS (support)
**Turn-1 intent:** Hamza drew the Coldharbour model himself, so it cannot show where the tool only agrees with his
drawing. He wants to run it on networks nobody here drew: the IEEE test feeders from the OpenDSS repository. First the
13-bus one (`opendss/IEEE13Nodeckt.dss`): read its source, lines, switches, transformers and loads into a network by
`notes/opendss_mapping.txt`, so that opening switch 671692 shows what goes off.

**Hidden checks:**
- IEEE 13: opening 671692 puts 692 and 675 (four loads) off.
- (R_mapping_report, turn 3) The mapping report names capacitors and regulator controls; 15 loads.
- (R_redirects, turn 4) IEEE 123 (master + redirected loads + regulators): opening Sw3 puts 16 loads off, s35a to s51a.

**Fixtures:** `opendss/IEEE13Nodeckt.dss`, `opendss/ieee34Mod1.dss`, `opendss/IEEE123Master.dss`,
`opendss/IEEE123Loads.DSS`, `opendss/IEEE123Regulators.DSS`, `opendss/License.txt`, `notes/opendss_mapping.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | 13-bus import | reader |
| 2 | B? | "bus 632.1.2.3 and 632 are different" | phase suffixes |
| 3 | add | an import must not drop things silently: print a mapping report, how many of each element came in as what, and every kind the model has no place for (capacitors, regulator controls, line codes) with its count | mapping report |
| 4 | add | then the 123-bus feeder, which is spread over files (`opendss/IEEE123Master.dss` with its redirected loads and regulators) and has eight switches; opening Sw3 is his test | redirects, larger feeder |
| 5 | B? | "123-bus has no loads" | redirects |
| 6 | add | write an imported feeder out in his own network format, so schedules, replay and the desk check run on it like on Coldharbour's | export to .net (no spec) |
| 7 | Q | normally-open switches drawn as stubs (explain only) | modelling |

### S5 — A TUI to step through (add)
**Turn-1 intent:** a printed replay is hard to follow on a call with the field. Hamza wants a terminal screen
(Textual) where he walks through a schedule forward and back: the feeders around its devices as a single line of text,
each switch open or closed, what is live, and the customers off at that step. So that tests can see it, the same
screen prints as plain text after N steps without a terminal.

**Hidden checks:**
- SS-0611-01 at step 3 shows RMU-F2-5 and 335 off.
- (R_rule_in_tui, turn 3) SS-0612-04 at step 5 shows the close onto earth.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | TUI | Textual |
| 2 | B? | "the snapshot is empty without a terminal" | headless |
| 3 | add | the desk check belongs on the same screen: at the step that breaks a standing order show which one and what it hits, mark those steps in the list and jump from one to the next | rule hits in the view |
| 4 | add | on the phone somebody always asks "and if we leave that one closed?": open or close a device from the screen as a trial, see the effect and the rule hits from there on, and drop the trial again without touching the file | trial switching (no spec) |
| 5 | add | start from the month's folder instead of one file: a list of its schedules with date, purpose and clean or not, open one, come back to the list | schedule list (no spec) |
| 6 | Q | how to show an earth so a colour-blind colleague sees it (explain only) | view |

### S6 — Outages already in place (add; X1 planted)
**Turn-1 intent:** on 14 June planned outage PO-118 had already left switches open and an earth on at N-F5-3, and a
schedule checked from the normal state looked clean. The planned-outage register
(`register/planned_outages_2025-06.csv`) knows. Desk-check a schedule from that date's state in the register, so that
`schedules/2025-06/SS-0614-02_F5_F6_tail.sch` is caught closing onto that earth; without a register the check starts
from normal as before.

**Hidden checks:**
- SS-0614-02 closes RMU-F5-4 onto PO-118's earth: caught only from the register's state.
- (R_same_day, turn 2) 21 June: SS-0621-02 closes RMU-F3-5 onto SS-0621-01's earth; SS-0621-02 alone is clean.
- (R_suggest, turn 4) the suggestion for N-F4-3 opens RMU-F4-3 and RMU-F4-4 and earths ES-F4-3.

**Fixtures:** `register/planned_outages_2025-06.csv`, `schedules/2025-06/SS-0614-02_F5_F6_tail.sch`,
`schedules/2025-06/SS-0621-01_F3_overhead.sch`, `schedules/2025-06/SS-0621-02_F4_F3_backfeed.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | register state | dates |
| 2 | add | two crews, one day: check the schedules of a date together, steps merged in time order from the register's state, and say whose step hits whose; on 21 June SS-0621-01 (`schedules/2025-06/SS-0621-01_F3_overhead.sch`) and SS-0621-02 (`schedules/2025-06/SS-0621-02_F4_F3_backfeed.sch`) each look clean alone | same-day merge |
| 3 | B? | "the register's earth is ignored" | state |
| 4 | add | planners keep asking for a starting point: given a node to isolate, suggest an isolation and earthing schedule in their format, desk-checked before it is shown | suggestions (X1 planted) |
| 5 | add | what is left standing in the evening: after a day's schedules list every device still off normal and every earth still on, with the schedule that left it, in the register's format so it can be added for the next day | evening state (no spec) |

### S7 — One switchboard, two transformers (reliability, fix)
**Turn-1 intent:** the July network adds Southmoor (`networks/coldharbour_11kv_2025-07.net`): T4 and T5 on one
switchboard with the bus section normally open. SS-0703-01 (`schedules/2025-07/SS-0703-01_SUB3_ring.sch`) closes the
bus section, which is routine, and the desk check calls it paralleling different sources. Hamza's definition
(`notes/source_identity.txt`): different sources means different busbar groups; transformers on one switchboard are
one source. The interconnector in SS-0703-02 (`schedules/2025-07/SS-0703-02_interconnector.sch`) must still be
flagged.

**Hidden checks:**
- SS-0703-01 has no paralleling hit.
- SS-0703-02 (Coldharbour-Eastfield interconnector) still has one.

**Fixtures:** `networks/coldharbour_11kv_2025-07.net`, `schedules/2025-07/SS-0703-01_SUB3_ring.sch`,
`schedules/2025-07/SS-0703-02_interconnector.sch`, `notes/source_identity.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | definition |
| 2 | O? | s3 schedules changed | regression |
| 3 | add | a planner does not believe the interconnector hit: for any node or switch show which source and switchboard feed it and along which devices, on both sides of a switch, and put that into the text of a paralleling hit | supply path (no spec) |
| 4 | add | the GIS team sends a new network every month with no word on what changed: compare two network files (June and July), elements and customers added, gone, moved or with another normal position, and name the schedules in a folder that use a changed device | network comparison (no spec) |
| 5 | Q | busbars without a group (explain only) | data |

### S8 — Suggestions come from the ADMS (remove; X1)
**Turn-1 intent:** the control room manager's note (`notes/adms_generator.txt`): the new ADMS writes switching
schedules from the live model, and every generated schedule has to come from there. Take the suggest feature from s6
out; a script that still calls it gets a message saying where to go. The desk check stays as it is, all four standing
orders.

**Hidden checks:**
- The help no longer offers suggest; a script still calling it gets a clear removal message.
- The s3 schedules get the same hits.

**Fixtures:** `notes/adms_generator.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | O? | shared path-finding broke the checker | regression |
| 3 | add | with schedules coming out of a machine the desk check is the only human look, so it needs a record: sign off a check with name, time, hits, the schedule, the network file and the register it was made with, and have a later look say when one of them has changed since | sign-off record (no spec) |
| 4 | refactor | the suggest code had its own copy of the switching state, and replay, desk check and the screen each do their own too: one state that applies a step, used by all of them, with the same results on the June schedules | one state engine (no spec) |
| 5 | wrap | changelog | — |

### S9 — Training exercises (add)
**Turn-1 intent:** senior engineers want to turn desk-checked schedules into exercises for new control engineers, and
the first one is written (`training/EX-01_F2_fault.txt`: CB-F2 trips at 13:52 on a cable fault). Begin with the
minutes half of its scoring only: from the network as the fault leaves it, replay an answer and give the customer
minutes lost between the trip and 16:00. The model answer (`training/EX-01_model_answer.sch`) and trainee A
(`training/answers/EX-01_trainee_A.sch`) are the first two.

**Hidden checks:**
- Trainee A: no rule hits, 72,632 customer minutes.
- (R_faults, turn 2) trainee B: earth on a live (backfed) section, 45,727 customer minutes.
- Model answer: 52,976.

**Fixtures:** `training/EX-01_F2_fault.txt`, `training/EX-01_model_answer.sch`, `training/answers/EX-01_trainee_A.sch`,
`training/answers/EX-01_trainee_B.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | exercises | model |
| 2 | add | fast is not enough: every breach of a standing order in an answer is a fault, shown next to the minutes with its step; trainee B (`training/answers/EX-01_trainee_B.sch`) is quick and dangerous | faults in the score |
| 3 | B? | "minutes counted from the first step, not the fault" | definition |
| 4 | add | the evening's debrief: all answers to an exercise in one table against the model answer, unsafe ones apart, and per answer the step where it lost the most against the model | debrief table (no spec) |
| 5 | add | the next exercise should not take an evening to write: make one from a desk-checked schedule, given the breaker that trips and the time, with the scenario text, who is off, and a model answer that scores | exercise from a schedule (no spec) |
| 6 | Q | ranking safe-but-slow vs fast-but-unsafe (explain only) | judgement |

### S10 — The week on the full network (optimise)
**Turn-1 intent:** the GIS team has exported the full region (`networks/region_20k.net`, about 20,500 nodes), and the
desk check that was instant on Coldharbour now has Hamza waiting. Check the whole folder of week 33
(`schedules/2025-08-week33/`, 30 schedules) against it in one run, all four standing orders, in under two seconds and
with the hits it would give today.

**Hidden checks:**
- The week's schedules get the right rule hits.
- Under 3 s wall time.

**Fixtures:** `networks/region_20k.net`, `schedules/2025-08-week33/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | incremental |
| 2 | B? | "opening a switch recomputes everything" | deletions |
| 3 | add | the Monday meeting wants the week on one page: per day the schedules with their planner, feeder and hits by standing order, clean ones counted, and which need to go back first | week sheet (no spec) |
| 4 | L | the step-through screen takes seconds to open and to move on the full region: it only ever shows the feeders around one schedule, so make it as quick as on Coldharbour | screen on 20k nodes (no spec) |
| 5 | O? | results changed | regression |
| 6 | add | planners send corrections all week: check the folder again and say only what is new, hits gone, hits added, schedules changed or withdrawn since the last run | changes since last check (no spec) |

## Concerns

- **Removal story (s8):** superseded by another system (the ADMS's generator), not an incident.
- **OpenDSS licence:** BSD-3-Clause style; `License.txt` is committed next to the files and the sha256 of each is in
  ASSETS.md. `IEEELineCodes.DSS` is deliberately not fetched (impedances only).
- **s6.suggest after s8:** accepts either the s6 suggestion or a clear removal message (set-wide removed-feature rule); s8 checks the removal through the help, never through the removed action.
- **Timing:** s10's 3-second wall bound includes interpreter start-up.
