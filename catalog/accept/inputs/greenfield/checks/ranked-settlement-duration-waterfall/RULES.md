# ranked-settlement-duration-waterfall rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_by_uetr | s1 | Turn 3: the same timeline when she gives the gpi UETR instead of the invoice number. | s1.by_uetr |
| R_day_list | s1 | Turn 4: every payment of the day with its route (FPS, SEPA, SEPA Instant, SWIFT gpi) and last status. | s1.day_routes, s1.day_all |
| R_all_csv | s2 | Turn 3: the waterfall for every payment of the day as CSV, one row per payment, phases in seconds. | s2.all_csv |
| R_sepa | s2 | Turn 4: a SEPA payment from the Irish entity, whose debit is booked the next morning. | s2.sepa_clearing, s2.sepa_total |
| R_rejected | s3 | Turn 3: a held payment the bank then rejected (RJCT) shows as rejected, with no credit phase. | s3.rejected, s3.rejected_no_crash |
| R_hold_list | s3 | Turn 4: all held payments of the day with hold time and reason. | s3.hold_list |
| R_london_display | s4 | Turn 3: show every time in London time with its offset, whatever the file used. | s4.timeline_london |
| R_statement_charges | s5 | Turn 3: total bank charges on the USD account in April from the camt.053 statement. | s5.usd_charges |
| R_net_received | s5 | Turn 4: what the beneficiary actually received after charges deducted on the way (gpi). | s5.net_received |
| R_gpi_fps | s6 | Turn 3: the same comparison for SWIFT gpi against Faster Payments. | s6.gpi_fps, s6.fps_median |
| R_open_totals | s7 | Turn 3: open items totalled per currency. | s7.totals |
| R_debit_unknown | s7 | Turn 4: payments whose debit notification was in the broken file still show, debit marked unknown. | s7.debit_unknown |
| R_p2 | s8 | Turn 3: rule P2, a bank booking at exactly 00:00:00, takes the pain.002 ACSC time as the debit time. | s8.p2_applied |
| R_policy_report | s8 | Turn 4: one report listing every payment a policy rule changed, with the rule id and both times. | s8.report |
| R_fast | s9 | Turn 2: the August month runs in under 20 seconds. | s9.timing |
| R_cancelled | s9 | Turn 4: cancelled payments counted per week, kept out of the durations. | s9.cancelled |
| R_reproducible | s10 | Turn 2: the bridge lists the input files with their SHA-256, and a rerun on the same files gives identical bytes. | s10.same_bytes, s10.input_hashes |
| R_bridge_policy | s10 | Turn 4: the bridge states the policy and its version. | s10.policy |
| R_howto | s10 | Turn 7: a how-to for the treasury manager to rerun the bridge. | s10.howto |

Specs per session: s1 7, s2 10, s3 10, s4 7, s5 6, s6 7, s7 9, s8 6, s9 8, s10 7 (total 77).
