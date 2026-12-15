# treatyrec rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_motor | s1 | Turn 2: the MOTOR programme's claims too, by its own lines in the register. | s1.motor_order |
| R_totals | s1 | Turn 4: totals per programme and underwriting year: the incurred each cover takes over all its claims. | s1.pr1_total |
| R_qs_premium | s1 | Turn 5: the quota share's ceded premium and ceding commission per programme and year, from register/premium_2024_2025.csv. | s1.qs_premium |
| R_reinst | s2 | Turn 2: each event carries the reinstatement premium per cat layer (C1 pro rata as to amount, C2 as to amount and time; one reinstatement, events in date order). | s2.ilse |
| R_ibnr | s3 | Turn 5: quarterly statements carry an estimated IBNR recoveries line from the factors file. | s3.ibnr |
| R_rp_example | s4 | Turn 2: she runs the letter's worked example through the tool itself (a loss of 4,000,000 to C2 on 1 March 2025) and expects the letter's figure. | s4.worked_example, s4.worked_example_deposit_gone |
| R_audit | s5 | Turn 2: every queue status change is kept in an audit trail. | s5.audit_trail |
| R_q3 | s5 | Turn 3: open and disputed items carry forward into the next quarter's matching; items that now agree are settled. | s5.q3_carried |
| R_internal | s6 | Turn 3: the internal recovery report shows reserving's IBNR figures, labelled as reserving's. | s6.internal |
| R_2026 | s8 | Turn 2: the 2026 programmes are built from the 2026 slip, with a report of the changes against 2025. | s8.build_2026 |
| R_commute | s9 | Turn 2: the 2024 cat layers are commuted: the payment settles them, later movements are retained, and the queue closes the commuted items. | s9.commutation, s9.queue_closed |

Specs per session: s1 6, s2 4, s3 5, s4 6, s5 6, s6 4, s7 5, s8 3, s9 4, s10 4 (total 47).
