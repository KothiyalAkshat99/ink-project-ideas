# harvestsim rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_queue | s1 | Turn 3: two combines share the semis; at the elevator one truck per pit, first come first served; elevator_wait_min per truck. | s1.elevator_line, s1.repeatable |
| R_bad_scenario | s1 | Turn 5: a scenario with an impossible value (tank 0) or a missing section is refused with a message naming the key, never a hang or a crash. | s1.zero_tank_refused, s1.missing_field_refused |
| R_ci_zero | s2 | Turn 2-4: a scenario with no random numbers gives a confidence interval of width zero (no NaN, no fake spread). | s2.ci_zero_width |
| R_seeded | s2 | Turn 2-3: compare with the same seed gives the same table. | s2.seeded_repeatable |
| R_watch | s2 | Turn 3: a live text map from the map block; --at MIN --once prints one frame with the machines labelled by id and the elevator code. | s2.watch_frame |
| R_compare | s2 | Turn 2: compare runs each scenario N times with a seed and prints mean and 95 % confidence interval of combine idle and finish time per file. | s2.fleet_base_band, s2.cart_beats_truck |
| R_midnight | s3 | Turn 2-3: a Time Out earlier than Time In is past midnight if that gives at most 180 minutes; more than 180 is an error, excluded and listed. | s3.turnaround, s3.midnight_ticket_kept |
| R_listed | s3 | Turn 2-3: rows that cannot be used (0 hours, "--", impossible turnaround) are listed with what identifies them, never dropped silently. | s3.unusable_machine_rows_listed, s3.excluded_tickets_listed |
| R_tickets | s3 | Turn 2: elevator turnaround from the four ticket logs: per elevator tickets, used, excluded, mean_min, p90_min (nearest rank) and net_bu (net lb / 60). | s3.net_bushels |
| R_clock | s4 | Turn 2-3: a move takes miles/25 mph + 1 h and occupies the crew in time; plan rows carry clock start and end times. | s4.clock_times |
| R_replan | s4 | Turn 3-4: re-plan the rest of the day from mid-day progress; a crew on the road is free when it arrives. | s4.replan_1400 |
| R_season | s4 | Turn 4-5: season: plan day after day from the season start until every field is cut; print each farm's finish date. | s4.season_ample |
| R_impossible | s5 | Turn 2-3: log rows that cannot be true (a combine UNLOAD while the cart is not out at it) are reported with time and unit and left out of the comparison. | s5.impossible_rows |
| R_geo_optional | s5 | Turn 1-2: a field without length_ft / staging_offset_ft behaves exactly as before (fixed cart travel). | s5.no_geometry_unchanged |
| R_check | s5 | Turn 3-4: --check asserts the invariants (no unload without the cart alongside, tanks within capacity, bushels conserved) and says so. | s5.invariants_cart, s5.invariants_ostrander |
| R_validate | s5 | Turn 2: validate SCEN --log LOG puts the logged idle minutes per combine (state IDLE_FULL) next to the model's. | s5.logged_idle |
| R_crn | s6 | Turn 2: each entity draws from its own random stream (seed, entity id); adding a machine never changes anybody else's draws. | s6.parked_truck_same_t2, s6.parked_truck_same_c1 |
| R_types | s6 | Turn 3: an unknown machine type is refused naming it. | s6.unknown_type |
| R_hired | s6 | Turn 3: hired straight trucks (400 bu) only work their start_min-end_min window and take no new grain after it. | s6.hired_window |
| R_threads | s7 | Turn 3: results are identical whatever the thread count (each replication has its own streams; results are combined in replication order). | s7.eight_threads_identical |
| R_percentiles | s7 | Turn 4: the season summary gives finish-day P50 and P90. | s7.percentiles |
| R_start_clock | s8 | Turn 1-2: start 14:00 the day after >= 12.7 mm, 11:00 after heavy dew (RHMX >= 90), else 10:00; empty start on a no-cutting day. | s8.start_times |
| R_wx_plans | s8 | Turn 3: plans and seasons take the weather file and use its hours. | s8.season_with_weather |
| R_wx_flags | s8 | Turn 2-4: a missing value or a QC flag is reported with its date and element. | s8.flags_reported |
| R_map_warn | s9 | Turn 3: a map block in an old scenario file is ignored with a one-line warning, never an error. | s9.map_block_warns |
| R_summary | s9 | Turn 2: summary SCEN writes a short Markdown day summary with the same numbers as the KPIs. | s9.summary_markdown |
| R_decisions | s10 | Turn 2: one decision per semi departure (a semi leaves only when full, except the last load). | s10.fourteen_decisions |
| R_closed | s10 | Turn 3: a move to an elevator that is closed when the semi would arrive is refused, naming the elevator and that it is closed. | s10.ford_after_closing |
| R_heuristic | s10 | Turn 2: `--export-heuristic FILE` writes the built-in rule's own moves in the moves-file format; played back they score 100. | s10.heuristic_scores_100 |
