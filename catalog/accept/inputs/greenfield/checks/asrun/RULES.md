# asrun rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unscheduled | s1 | Turn 2: commercials that played but match nothing in the schedule are listed as unscheduled with their house ID and time. | s1.unscheduled |
| R_same_bytes | s1 | Turn 5: reconciling the same day twice gives a byte-identical file. | s1.same_bytes |
| R_mtr_week | s2 | Turn 2: the whole week of Motoring reconciles in one run; no night is reported missed. | s2.mtr_day |
| R_short_copy | s3 | Turn 2-4: a spot whose copy is 10 seconds shorter than booked is reported as short copy, not as a truncation. | s3.mtr_short_copy |
| R_book | s4 | Turn 4: accepted proposals are written straight into a traffic import file in the traffic system's format. | s4.book |
| R_day_view | s4 | Turn 2: a terminal day view of one channel's day grouped by advertiser with the discrepancies, and a --snapshot mode that prints one frame. | s4.day_view |
| R_programme | s6 | Turn 2: the proposals file names the programme each proposed break sits in. | s6.proposals_file |
| R_total | s7 | Turn 2-4: the money-at-risk report ends with the week's total. | s7.total |
| R_promos | s8 | Turn 3: promos reconcile too, by the promo rules in notes/promos-and-billboards.txt (aired within 5 minutes, beyond that moved, else missed). | s8.promos |
| R_affidavit | s9 | Turn 2: affidavits of broadcast per advertiser per week in the v1 layout of docs/affidavit-v1.md. | s9.affidavit_meridian, s9.affidavit_ironbridge |
