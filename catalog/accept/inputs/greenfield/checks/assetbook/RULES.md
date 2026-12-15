# assetbook rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad_rows | s1 | Turn 4: bad purchase rows are listed with their line and reason, in a dry run and when the file is booked. | s1.bad_additions |
| R_catchup | s2 | Turn 4: closing a month after a skipped one posts the missing months together in that journal. | s2.catchup |
| R_xero | s2 | Turn 2: a closed month is exported as the Xero manual-journal CSV the accountant imports, by the layout note. | s2.xero_file |
| R_opening | s3 | Turn 4: an opening report per category tied to the trial balance, with the number imported, the sold rows listed and the scrapped ones flagged. | s3.opening_ties, s3.sold_excluded, s3.scrapped_flagged |
| R_transfers | s4 | Turn 3: transfers between cost centres are booked, and a transfer month is split by days. | s4.rig_transfer |
| R_partial | s4 | Turn 5: part-disposals take their share of cost, residual and accumulated depreciation, and January to June is closed with them. | s4.partial, s4.h1_net, s4.june_total |
| R_estimates | s5 | Turn 3: a month without a reading is estimated from the previous three, flagged, listed, and trued up at the next reading. | s5.estimate_trueup, s5.estimates_listed |
| R_periods | s7 | Turn 3: `periods` shows each month's state, and combined journals in the history are tagged. | s7.periods |
| R_resolutions | s8 | Turn 4: resolutions (relocate, write-off, register) are applied with an audit trail. | s8.resolved |
| R_difference | s10 | Turn 3: a 2025 difference report per category sets the book against the second book. | s10.rig |

Specs per session: s1 5, s2 5, s3 6, s4 6, s5 5, s6 6, s7 4, s8 5, s9 5, s10 4 (total 51).
