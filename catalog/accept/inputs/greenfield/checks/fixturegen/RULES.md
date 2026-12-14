# fixturegen rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_check | s1 | Turn 3: `fg check --season DIR --schedule FILE --report OUT` checks a given schedule as docs/SCHEDULE.md and docs/CHECK.md say, one row per problem, and prints `check hard=H soft=S cost=C`. | s1.check_clean, s1.check_bad_report, s1.check_bad_line, s1.check_draft |
| R_reports | s4 | Turn 3: `fg travel` (a sheet per team) and `fg club` (every game and bye of a club's teams; an unknown club refused) as docs/REPORTS.md says. | s4.travel_report, s4.club_kotare, s4.club_otahuhu, s4.club_unknown |
| R_pins | s4 | Turn 5: `pin` rules fix a streamed game to its court and time, as docs/WASHOUT.md says. | s4.pins_show, s4.pins_check, s4.pin_unknown |

