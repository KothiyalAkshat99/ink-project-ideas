# shoreline rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_loss | s1 | Turn 2: a run can take a loss trace (notes/simulated_link.txt, links/*.trace); lost datagrams are sent again, and two identical runs print the same. | s1.lossy_photo, s1.repeatable |
| R_stats | s1 | Turn 4: every simulated run ends with the one-line key=value stats of notes/simulated_link.txt. | s1.honours_rate, s1.stats_line |
| R_report | s2 | Turn 2: the queue report shows each item's queued time in Chile time and groups the items by Chile date (notes/outbox_and_bill.txt). | s2.chile_time, s2.chile_date_groups |
| R_bill | s2 | Turn 4: each transfer and each day gets its estimated airtime cost in pesos, written $ 12.345 (notes/outbox_and_bill.txt). | s2.pesos |
| R_parity | s2 | Turn 5: one PARITY datagram after every 8 DATA chunks, as in wire_v1.txt (live until s8). | s2.parity_on, s2.parity_intact |
| R_outage | s3 | Turn 3: a transfer waits out an outage of minutes and goes on soon after the link is back, without starting again. | s3.outage, s3.outage_time |
| R_send_v2 | s7 | Turn 3: the ship sends in v2 and falls back to v1 when the receiver answers that it does not speak v2. | s7.v2_sim |
| R_mtime | s7 | Turn 4: the received file keeps the modification time of TLV 1 in the v2 HELLO. | s7.v2_mtime |

Specs per session: s1 6, s2 7, s3 6, s4 4, s5 6, s6 4, s7 7, s8 5, s9 7, s10 5 (total 57).
