# ranked-transfer-buffer-sensitivity-lab rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_calendar_dates | s1 | Turn 3: a feed with calendar_dates.txt only, no calendar.txt, is read too. | s1.dates_only_feed |
| R_days | s1 | Turn 3: which days a route runs in a month, with calendar_dates taken into account. | s1.service_days |
| R_train_number | s1 | Turn 4: trains are shown by their train number, as passengers know them. | s1.train_number |
| R_chart | s3 | break rates per connection as an SVG chart file | s3.chart |
| R_stalled | s6 | the stalled re-sent snapshots | s6.stalled |
| R_dates | s7 | the outage only applies in its dates | s7.before_outage |
| R_memory | s9 | peak memory for the year | s9.memory |
| R_plain | s10 | plain files only | s10.no_html |

Specs per session: s1 6, s2 5, s3 6, s4 3, s5 4, s6 5, s7 5, s8 4, s9 5, s10 5 (total 48).
