# ranked-volunteer-pickup-dependency-planner rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_messy_cells | s1 | Turn 2 (B?): one ready time is typed as text, chilled is Y/y/Yes, and two offers share a merged store cell. | (none) |
| R_withdrawn | s1 | Turn 3 (B?): withdrawn rows are listed with their status (and later never planned). | s1.withdrawn |
| R_best | s2 | Turn 3: with only six offers, try every assignment and order and keep the least driving. | s2.best_drive, s2.tiny_day |
| R_timeline | s2 | Turn 1: work out arrival, start and departure per stop from the matrix, 10 min loading, 15 min unloading, waiting for ready times and windows (ROUTING_NOTES.md). | s2.whiteboard_timeline |
| R_plan | s2 | Turn 3: the tool plans the day itself, every offer collected and no rule broken. | s2.plan_keeps_rules |
| R_reason | s3 | Turn 3 (B?): every unserved offer has a reason code. | s3.unserved |
| R_two_windows | s3 | Turn 1: pantries can have two windows (10-11 and 14-15); a drop may wait for the later one. | s3.best_rest |
| R_nothing | s4 | Turn 1: the driver still stopped (10 min), carries nothing for that offer, and its drop is skipped. | s4.after_status |
| R_diff | s5 | Turn 4 (add): show what changed per driver. | (none) |
| R_insert | s5 | Turn 1: keep other routes in order; insert the cancelled driver's offers one at a time (offer id order) at the cheapest place that keeps every rule (ties: driver name, then earliest positions). | s5.replan |
| R_split | s6 | Turn 1 (facts in partial_offers_note.txt): a full van-load now (largest ambient van working that day), the rest as <id>-R ready 14:00, status open. | s6.split |
| R_dock | s7 | Turn 1: two bays, 20 min per van at the depot, first come first served (same minute: alphabetical by driver). | s7.dock |
| R_earliest | s8 | Turn 1 (facts in priorities_note.txt): earliest delivery = lowest sum over drops of the unload finish time in minutes after midnight. | s8.objectives |
| R_consent | s9 | Turn 1: recipient phones only if "Phone on driver sheet?" is yes; no other driver mobiles; the hidden Private notes column never leaves the workbook. | s9.no_private_phones |
| R_reconcile | s10 | Turn 2 (M): offered = collected + not collected for every offer, withdrawn ones included. | (none) |
| R_recipient | s10 | Turn 3: crates delivered per recipient. | s10.by_recipient |

Specs per session: s1 3, s2 5, s3 4, s4 3, s5 3, s6 3, s7 2, s8 3, s9 3, s10 3
