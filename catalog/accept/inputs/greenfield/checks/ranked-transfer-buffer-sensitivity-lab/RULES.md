# ranked-transfer-buffer-sensitivity-lab rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_calendar_dates | s1 | Turn 3: a feed with calendar_dates.txt only, no calendar.txt, is read too. | s1.dates_only_feed |
| R_days | s1 | Turn 3: which days a route runs in a month, with calendar_dates taken into account. | s1.service_days |
| R_train_number | s1 | Turn 4: trains are shown by their train number, as passengers know them. | s1.train_number |
| R_chart | s3 | Turn 3: the break rates per connection as an SVG chart file. | s3.chart |
| R_riders | s4 | Turn 4: passengers lost per option, from the riders in the transfer survey and notes/MODEL.txt. | s4.compare_lost, s4.unsurveyed_zero |
| R_quantiles | s5 | Turn 3: a summary of the extra wait, median and 90th percentile. | s5.quantiles |
| R_stalled | s6 | Turn 4: the stalled re-sent snapshots are noticed and reported, not read as news. | s6.stalled |
| R_at_risk | s6 | Turn 3: at risk = could break once the uncertainty is counted, worst case both ways; first time per connection. | s6.at_risk_count |
| R_dates | s7 | Turn 5: the lift to platform 2 is out from 20 April to 15 May; the step-free answer follows the date. | s7.step_free_impossible, s7.one_way_gate, s7.count, s7.before_outage |
| R_replay | s8 | Turn 5: a scenario file can also ask for a plain replay of the month (scenarios/replay-415.yaml). | s8.replay_matches_compare |
| R_memory | s9 | Turn 2: the year fits in 1 GB of memory. | s9.memory |
| R_minute | s9 | Turn 2: the year in under a minute on the planning PC. | s9.speed |
| R_per_station | s9 | Turn 5: observed and broken connections per interchange. | s9.per_station |
| R_plain | s10 | Turn 5: Markdown and CSV only, plain files, no HTML. | s10.no_html |
| R_old_avl | s10 | Turn 3: the single-file --avl reliability path from s3 goes; the daily folder replaced it, and the old flag says so. | s10.old_flag_gone |

Specs per session: s1 6, s2 5, s3 6, s4 3, s5 4, s6 5, s7 5, s8 4, s9 5, s10 5 (total 48).
