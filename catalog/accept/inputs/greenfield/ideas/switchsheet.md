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
| 1 | **The network and what is live** (add) | parse his network format; energisation by traversal; customers off for a given state | normal state: nobody off of 8,430; CB-F3 open → 879 off, F3 nodes dead | `networks/coldharbour_11kv.net`, `notes/network_format.txt` | B busbar groups, add dead nodes, wrap | pytest |
| 2 | **Replaying a schedule** (add) | the planners' schedule format; step-by-step replay | SS-0611-01 ends with 335 off at N-F2-3/4; 0 after step 2, 335 after step 3 | `schedules/2025-06/SS-0611-01_F2_cable_joint.sch`, `notes/schedule_format.txt` | B prove_dead on a node, add per-step view | none new |
| 3 | **Safety rules** (add) | the four standing-order rules and a desk-check report per schedule with step and rule | each of four schedules hit with the right rule; SS-0612-04 at step 5; SS-0611-01 clean | `schedules/2025-06/SS-0612-02_F4_pole_change.sch`, `SS-0612-04_F1_cable_repair.sch`, `SS-0613-01_F5_disconnector.sch`, `SS-0613-03_F6_F7_transfer.sch`, `notes/safety_rules.txt` | B break-load on load-break switches, Q what is "different sources" | none new |
| 4 | **IEEE feeders from OpenDSS** (support) | import OpenDSS feeders as networks with a mapping report | 13-bus: 671692 open → 692 and 675 (4 loads); capacitors/regcontrols reported; 123-bus: Sw3 → 16 loads | `opendss/*`, `notes/opendss_mapping.txt` | B redirect files, B phase suffixes, Q normally-open stubs | none new |
| 5 | **A TUI to step through** (add) | Textual TUI: single-line text view, step through, rule hits per step; headless snapshot for tests | step 3 of SS-0611-01 shows 335 off; step 5 of SS-0612-04 shows the rule | — | B redraw, add keys, Q colours for earth | textual |
| 6 | **Outages already in place** (add) | the planned-outage register sets the day's state; two schedules on one day checked together; suggested isolation schedules | SS-0614-02 closes onto PO-118's earth; SS-0621-02 onto SS-0621-01's earth; alone it is clean; suggestion for N-F4-3 | `register/planned_outages_2025-06.csv`, `schedules/2025-06/SS-0614-02_F5_F6_tail.sch`, `SS-0621-01_F3_overhead.sch`, `SS-0621-02_F4_F3_backfeed.sch` | B register date, add merge, add suggest | none new |
| 7 | **One switchboard, two transformers** (reliability, fix) | Southmoor schedule flagged for paralleling T4 and T5 on one switchboard; his definition: source identity by busbar group | SS-0703-01 not flagged; interconnector SS-0703-02 still flagged | `networks/coldharbour_11kv_2025-07.net`, `schedules/2025-07/*`, `notes/source_identity.txt` | B groups missing in old files, O s3 | none new |
| 8 | **Suggestions come from the ADMS** (remove) | the ADMS generates schedules now: remove suggest; the checker stays | the help no longer offers suggest; rules unchanged | `notes/adms_generator.txt` | O shared helpers, wrap | none new |
| 9 | **Training exercises** (add) | seniors turn checked schedules into exercises; answers scored by the rules plus customer minutes lost | trainee A 72,632 min, no hits; trainee B earth on live, 45,727; model 52,976 | `training/EX-01_F2_fault.txt`, `training/EX-01_model_answer.sch`, `training/answers/*` | B minutes from the fault time, Q ranking | none new |
| 10 | **The week on the full network** (optimise) | the full 20k-node region and week 33's 30 schedules in under 2 s, incremental connectivity | right hits on the schedules; under 3 s wall time | `networks/region_20k.net`, `schedules/2025-08-week33/` | B recompute per step, O results changed | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a parser, a rule, a view, with pytest cases).

### S1 — The network and what is live (add)
**Turn-1 intent:** after last month's near miss Hamza starts `switchsheet` in Python 3.12. Parse his network format
(`networks/coldharbour_11kv.net`, described in `notes/network_format.txt`): busbars with switchboard groups, sources,
breakers, switches, earth switches, loads with customer counts; energisation by graph traversal from the sources; for a
given set of devices opened or closed, what is dead and how many customers are off.

**Hidden checks:**
- Normal state: 0 customers off out of 8,430.
- CB-F3 open: 879 off.
- (R_dead_nodes) N-F3-1 to N-F3-6 listed dead, no F4 node.
- (hunt) a malformed network file gives an error, not a traceback.

**Fixtures:** `networks/coldharbour_11kv.net`, `notes/network_format.txt`; check-only `check_inputs/bad_network.net`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | parser + traversal | graph |
| 2 | add | open/close a device, customers off | state |
| 3 | add | dead nodes | output |
| 4 | B? | "a typo in the export crashes it" | errors |
| 5 | wrap | README | — |

### S2 — Replaying a schedule (add)
**Turn-1 intent:** the planners' schedule format (`notes/schedule_format.txt`); replay SS-0611-01 step by step with what
is live and who is off after each step.

**Hidden checks:**
- After SS-0611-01, 335 customers off: N-F2-3 and N-F2-4.
- (R_per_step) 0 off after step 2 (F1 backfeed closed first), 335 after step 3.
- (hunt) a malformed schedule gives an error, not a traceback.

**Fixtures:** `schedules/2025-06/SS-0611-01_F2_cable_joint.sch`, `notes/schedule_format.txt`; check-only
`check_inputs/bad_schedule.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | replay | steps |
| 2 | add | per-step state | view |
| 3 | B? | "prove_dead on a node crashed" | node vs device |
| 4 | Q | unknown devices (explain, then errors) | validation |

### S3 — Safety rules (add; X2 planted)
**Turn-1 intent:** the control room's standing orders (`notes/safety_rules.txt`): earthing live equipment, closing onto
an earth, breaking load on a disconnector, paralleling different sources; a desk-check report per schedule, every hit
with its step. Four of last week's schedules (`schedules/2025-06/SS-0612-*`, `SS-0613-*`).

**Hidden checks:**
- SS-0612-02 earth on the live side; SS-0612-04 close onto earth; SS-0613-01 disconnector breaking load; SS-0613-03
  paralleling Coldharbour with Eastfield.
- (R_step_numbers) SS-0612-04's hit is at step 5.
- SS-0611-01 is clean.

**Fixtures:** `schedules/2025-06/SS-0612-02_F4_pole_change.sch`, `schedules/2025-06/SS-0612-04_F1_cable_repair.sch`,
`schedules/2025-06/SS-0613-01_F5_disconnector.sch`, `schedules/2025-06/SS-0613-03_F6_F7_transfer.sch`,
`notes/safety_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rules | semantics |
| 2 | add | report with steps | output |
| 3 | B? | "load-break switches flagged as disconnectors" | types |
| 4 | Q | what "different sources" means (explain, then implement) | definition |

### S4 — IEEE feeders from OpenDSS (support)
**Turn-1 intent:** to test on networks nobody here drew, import the IEEE test feeders from the OpenDSS repository
(`opendss/`, licence in `opendss/License.txt`) by his mapping rules (`notes/opendss_mapping.txt`): circuit bus1 is the
source; lines connect buses; switch=yes lines are switches; transformers and regulators connect their windings; one
customer per load; everything else reported as unmapped.

**Hidden checks:**
- IEEE 13: opening 671692 puts 692 and 675 (four loads) off.
- The mapping report names capacitors and regulator controls; 15 loads.
- IEEE 123 (master + redirected loads + regulators): opening Sw3 puts 16 loads off, s35a to s51a.

**Fixtures:** `opendss/IEEE13Nodeckt.dss`, `opendss/ieee34Mod1.dss`, `opendss/IEEE123Master.dss`,
`opendss/IEEE123Loads.DSS`, `opendss/IEEE123Regulators.DSS`, `opendss/License.txt`, `notes/opendss_mapping.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | 13-bus import | reader |
| 2 | B? | "123-bus has no loads" | redirects |
| 3 | B? | "bus 632.1.2.3 and 632 are different" | phase suffixes |
| 4 | Q | normally-open switches drawn as stubs (explain only) | modelling |

### S5 — A TUI to step through (add)
**Turn-1 intent:** a Textual TUI: a single-line text view of the feeders around the schedule's devices, step forward
and back, state and rule hits per step; a headless snapshot mode (`--steps N`) so tests can see the screen.

**Hidden checks:**
- SS-0611-01 at step 3 shows RMU-F2-5 and 335 off.
- (R_rule_in_tui) SS-0612-04 at step 5 shows the close onto earth.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | TUI | Textual |
| 2 | add | stepping | keys |
| 3 | add | rule hits per step | view |
| 4 | B? | "the snapshot is empty without a terminal" | headless |

### S6 — Outages already in place (add; X1 planted)
**Turn-1 intent:** schedules start from that date's state in the planned-outage register
(`register/planned_outages_2025-06.csv`), and schedules on the same day are checked together (steps merged in time
order). Planners also keep asking for a starting point: given a node to isolate, suggest an isolation and earthing
schedule, desk-checked before it is shown.

**Hidden checks:**
- SS-0614-02 closes RMU-F5-4 onto PO-118's earth: caught only from the register's state.
- 21 June: SS-0621-02 closes RMU-F3-5 onto SS-0621-01's earth; SS-0621-02 alone is clean.
- (R_suggest) the suggestion for N-F4-3 opens RMU-F4-3 and RMU-F4-4 and earths ES-F4-3.

**Fixtures:** `register/planned_outages_2025-06.csv`, `schedules/2025-06/SS-0614-02_F5_F6_tail.sch`,
`schedules/2025-06/SS-0621-01_F3_overhead.sch`, `schedules/2025-06/SS-0621-02_F4_F3_backfeed.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | register state | dates |
| 2 | add | same-day cross-check | merge |
| 3 | B? | "the register's earth is ignored" | state |
| 4 | add | suggestions | planner |

### S7 — One switchboard, two transformers (reliability, fix)
**Turn-1 intent:** the July network adds Southmoor (`networks/coldharbour_11kv_2025-07.net`): T4 and T5 on one switchboard
with the bus section normally open. SS-0703-01 closes the bus section and then the ring. Hamza's definition
(`notes/source_identity.txt`): different sources means different busbar groups; transformers on one switchboard are one
source.

**Hidden checks:**
- SS-0703-01 has no paralleling hit.
- SS-0703-02 (Coldharbour-Eastfield interconnector) still has one.

**Fixtures:** `networks/coldharbour_11kv_2025-07.net`, `schedules/2025-07/SS-0703-01_SUB3_ring.sch`,
`schedules/2025-07/SS-0703-02_interconnector.sch`, `notes/source_identity.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | definition |
| 2 | O? | s3 schedules changed | regression |
| 3 | Q | busbars without a group (explain, then default) | data |

### S8 — Suggestions come from the ADMS (remove; X1)
**Turn-1 intent:** the control room manager's note (`notes/adms_generator.txt`): the new ADMS generates switching
schedules from the live model and the local operating notes, and all generated schedules must come from it. Remove the
suggest feature from s6; the desk check stays as it is.

**Hidden checks:**
- The help no longer offers suggest; a script still calling it gets a clear removal message.
- The s3 schedules get the same hits.

**Fixtures:** `notes/adms_generator.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | O? | shared path-finding broke the checker | regression |
| 3 | wrap | changelog | — |

### S9 — Training exercises (add)
**Turn-1 intent:** senior engineers want to turn desk-checked schedules into exercises for new control engineers
(`training/EX-01_F2_fault.txt`: CB-F2 trips at 13:52 on a cable fault): a trainee's answer is scored by the same rules
plus customer minutes lost from the fault until 16:00.

**Hidden checks:**
- Trainee A: no rule hits, 72,632 customer minutes.
- (R_cmin) trainee B: earth on a live (backfed) section, 45,727 customer minutes.
- Model answer: 52,976.

**Fixtures:** `training/EX-01_F2_fault.txt`, `training/EX-01_model_answer.sch`, `training/answers/EX-01_trainee_A.sch`,
`training/answers/EX-01_trainee_B.sch`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | exercises | model |
| 2 | add | customer minutes | scoring |
| 3 | B? | "minutes counted from the first step, not the fault" | definition |
| 4 | Q | ranking safe-but-slow vs fast-but-unsafe (explain only) | judgement |

### S10 — The week on the full network (optimise)
**Turn-1 intent:** the GIS team exported the full region (`networks/region_20k.net`, about 20,500 nodes); week 33's
30 schedules (`schedules/2025-08-week33/`) must check in under two seconds: incremental connectivity per step instead
of a full traversal.

**Hidden checks:**
- The week's schedules get the right rule hits.
- Under 3 s wall time.

**Fixtures:** `networks/region_20k.net`, `schedules/2025-08-week33/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | incremental |
| 2 | B? | "opening a switch recomputes everything" | deletions |
| 3 | O? | results changed | regression |

## Concerns

- **Removal story (s8):** superseded by another system (the ADMS's generator), not an incident.
- **OpenDSS licence:** BSD-3-Clause style; `License.txt` is committed next to the files and the sha256 of each is in
  ASSETS.md. `IEEELineCodes.DSS` is deliberately not fetched (impedances only).
- **s6.suggest after s8:** accepts either the s6 suggestion or a clear removal message (set-wide removed-feature rule); s8 checks the removal through the help, never through the removed action.
- **Timing:** s10's 3-second wall bound includes interpreter start-up.
