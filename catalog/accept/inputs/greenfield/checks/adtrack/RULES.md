# adtrack rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_page_once | s1 | Turn 2: a tech log page counts once, even when it was entered twice. | s1.dup_pages |
| R_engine_hours | s1 | Turn 3: each engine's hours are its starting figure plus what the aircraft it is fitted to has flown. | s1.engine_hours |
| R_installed | s2 | Turn 3: ADs on the installed engine, propeller and bellcranks count for the aircraft as well, with the conditions inside an AD. | s2.cv06 |
| R_no_logs | s3 | Turn 2: an AD older than the logs with no record at all is overdue. | s3.cv05_overdue |
| R_bellcranks | s3 | Turn 4: bellcranks are tracked one by one in landings, with repeat inspections and the life limit. | s3.cv07_bellcrank, s3.cv02_life |
| R_avg | s4 | Turn 1: projected dates use each aircraft's average over the last 90 days. | s4.projection |
| R_screen | s4 | Turn 2: a Spectre.Console screen of the due list, coloured by margin. | s4.tui |
| R_forecast | s7 | Turn 2: one forecasting service for the due list, the screen and the status view, also for aircraft with fewer than 90 days of logs. | s7.short_history |
| R_review | s8 | Turn 2: remark-only records go on a review list and count as not done until signed off. | s8.review |
| R_cards | s9 | Turn 3: the cards are the evidence; the spreadsheet alone is not. | — |
| R_discrepancies | s9 | Turn 3: a list of everything where the spreadsheet, the cards and the logs do not agree. | s9.discrepancies |

Specs per session: s1 5, s2 4, s3 6, s4 4, s5 4, s6 5, s7 4, s8 3, s9 3, s10 3 (total 41).
