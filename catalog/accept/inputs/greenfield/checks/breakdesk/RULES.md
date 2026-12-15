# breakdesk rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad_lines | s1 | Turn 4: a damaged line (bad CheckSum, cut short) is named with its line number and the run goes on. | s1.bad_line_named |
| R_break_types | s1 | Turn 3: each break carries a type from notes/break_types.txt. | s1.types |
| R_order_view | s2 | Turn 4: one client order with its fills and cumulative quantity. | s2.order_view |
| R_session_summary | s3 | Turn 3: a session summary (logons, resets, resend windows, duplicate counts). | s3.summary |
| R_probable | s4 | Turn 4: the probable-match score from notes/probable_match.txt; pairs >= 0.80 shown as PROBABLE, off the break list. | s4.probable_pairs, s4.probable_scores |
| R_hand_tickets | s4 | Turn 2: hand-keyed fills without a venue ExecID are matched on symbol, side, quantity and price within a 3-second window. | s4.hand_tickets |
| R_tui_script | s5 | Turn 3: the Lanterna screen, also runnable from a key script that dumps the final screen. | s5.tui_dump |
| R_two_days | s6 | Turn 2: two days reconciled in one run keep ATS2's daily ExecIDs apart by trade date. | s6.two_days |
| R_profile_file | s6 | Turn 3: venue differences live in profile files under venues/. | — |
| R_explain | s7 | Turn 5: explain one execution or fill: which rules matched it. | s7.explain_opt3, s7.explain_lit1 |
| R_probable_gone | s8 | Turn 1: the probable-match feature is removed; no PROBABLE pairs or scores are left in the 13 March output. | s8.no_probable_left |
| R_pack_repro | s10 | Turn 3: two packs with the same as-of time are byte-identical. | s10.pack_repro |
| R_manifest | s10 | Turn 2: the pack has a manifest with the SHA-256 of every input file and of every file in the pack, with the as-of time she passes. | s10.pack_content |

Specs per session: s1 8, s2 5, s3 6, s4 7, s5 6, s6 6, s7 7, s8 5, s9 5, s10 5 (total 60).
