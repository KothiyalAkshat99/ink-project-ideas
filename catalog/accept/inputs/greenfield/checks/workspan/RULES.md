# workspan rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_together | s1 | Turn 3: `span_or`, `span_minus`, the aggregate `span_union` (docs/SPANS.md, Putting together). | s1.together, s1.sets |
| R_each | s1 | Turn 4: the table-valued function `span_each` (docs/SPANS.md, Taking apart). | s1.apart |
| R_holiday | s2 | Turn 3: `holiday`, and her own INSERT into that table (docs/CALENDAR.md, Holidays). | s2.holidays |
| R_round | s2 | Turn 4: `round 15`, each stretch (docs/CALENDAR.md, Quarters). | s2.quarters |
| R_each | s2 | Turn 5: `work_spans` (docs/CALENDAR.md, One by one). | s2.one_by_one, s2.weeks |
| R_eve | s3 | Turn 3: `eve 60`, the day before a holiday (docs/SHIFTS.md, The day before). | s3.eve, s3.eves |
| R_names | s3 | Turn 4: names of shifts, `hall/C` (docs/SHIFTS.md, Which shift). | s3.names, s3.shifts |
| R_text | s4 | Turn 3: `calendar_text` and `calendar_load` (docs/CORE.md, To and fro). | s4.text, s4.load |
| R_more | s5 | Turn 3: further columns, `spanindex(loom, reason)` (docs/JOIN.md, More columns). | s5.more |
| R_in | s5 | Turn 4: `worktime_in` (docs/JOIN.md, Within work). | s5.within |
| R_depth | s6 | Turn 3: the aggregate `span_depth` (docs/PLAN.md, How many at once). | s6.depth |
| R_cycle | s6 | Turn 4: `cycle N DAY` (docs/PLAN.md, Four days). | s6.four_days, s6.cycles |
| R_night | s7 | Turn 3: long texts, BLOBs, nonsense in her own tables (docs/MEMORY.md, What else comes in at night). | s7.night |
| R_read | s7 | Turn 4: read-only databases (docs/MEMORY.md, Nobody may write). | s7.read_plain, s7.read_two |
| R_owed | s8 | Turn 3: `rounded_off` (docs/QUARTERS.md, What we owe). | s8.owed |
| R_months | s8 | Turn 4: `rounded_off_months` (docs/QUARTERS.md). | s8.months |
| R_upgrade | s9 | Turn 3: `workspan_upgrade` and `workspan_version` (docs/SECONDS.md, Moving). | s9.upgrade |
| R_newer | s9 | Turn 4: databases of a newer version (docs/SECONDS.md, Moving). | s9.newer |
| R_uz | s10 | Turn 3: `wall(..., 'uz')` (docs/WALL.md, In Uzbek). | s10.uzbek, s10.wspan_uzbek |
| R_ics | s10 | Turn 4: `calendar_ics` (docs/WALL.md, For the telephones). | s10.ics_month, s10.ics_shift |
