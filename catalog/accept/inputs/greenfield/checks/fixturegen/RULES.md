# fixturegen rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_check | s1 | Turn 3: `fg check --season DIR --schedule FILE --report OUT` checks a given schedule as docs/SCHEDULE.md and docs/CHECK.md say, one row per problem, and prints `check hard=H soft=S cost=C`. | s1.check_clean, s1.check_bad_report, s1.check_bad_line, s1.check_draft |
| R_schedule | s2 | Turn 3: `fg schedule --season DIR --seed N --out FILE [--stats]` places every game as docs/SEARCH.md says, no hard rows, low cost, same seed same bytes. | s2.schedule_valid, s2.schedule_complete, s2.schedule_repeatable, s2.stats_line |
| R_rules_check | s3 | Turn 3: `fg check` takes `--constraints FILE`: C and W rows, soft count and weights in the cost as docs/CONSTRAINTS.md says. | s3.check_rough_report, s3.check_rough_line, s3.check_clean_report |
| R_rules_schedule | s3 | Turn 5: `fg schedule` takes `--constraints FILE` and breaks no hard rule of it. | s3.schedule_with_rules |
| R_reports | s4 | Turn 3: `fg travel` (a sheet per team) and `fg club` (every game and bye of a club's teams; an unknown club refused) as docs/REPORTS.md says. | s4.travel_report, s4.club_kotare, s4.club_otahuhu, s4.club_unknown |
| R_pins | s4 | Turn 5: `pin` rules fix a streamed game to its court and time, as docs/WASHOUT.md says. | s4.pins_show, s4.pins_check, s4.pin_unknown |
| R_cost_target | s5 | Turn 3: the zone schedule costs under 75,000 (his hand draft costs 78,817) within the same node limit. | s5.full_cost |
| R_budget | s5 | Turn 4: `--budget N` stops the search at N nodes and writes the best it has. | s5.budget_respected |
| R_typed_names | s6 | Turn 3: names typed on the command line (`fg club`) are matched after NFC and trimming. | s6.rego_club, s6.rego_club_nfd |
| R_mac_file | s6 | Turn 4: the zone file re-saved on a Mac (NFD, CRLF) means the same as the original; error columns count code points as written. | s6.nfd_zone_show, s6.nfd_error_column, s6.nfd_unknown_venue |
| R_candidates | s8 | Turn 3: `fg washout --candidates OUT` writes up to three proposals per postponed game as docs/CANDIDATES.md says. | s8.candidates_w1, s8.candidates_w2 |
| R_midweek_check | s10 | Turn 3: `fg check` handles game length, Wednesday starts, the after-school EARLY and no bridge surcharge on Wednesdays, as docs/MIDWEEK.md says. | s10.check_bad_report, s10.check_bad_line, s10.check_clean_line |
| R_midweek_schedule | s10 | Turn 6: `fg schedule` places the midweek season, every game, no hard rows. | s10.schedule_midweek, s10.schedule_midweek_complete |
| R_midweek_travel | s10 | Turn 7: `fg travel` counts the Wednesday games; the earliest leaving time looks at Saturdays only. | s10.travel_midweek |

