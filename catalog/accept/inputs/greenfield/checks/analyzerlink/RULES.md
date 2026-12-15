# analyzerlink rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_noise | s1 | Turn 3-5: a frame with a bad checksum is NAKed and the analyser's re-sent frame is accepted once; nothing lost or doubled. | s1.line_noise, s1.noise_no_doubles |
| R_delims | s2 | Turn 2-4: the delimiters come from each message's H record; IMM-04 uses | ! ~ \. | s2.learn_delims_imm |
| R_version_stamp | s4 | Turn 4: each result is judged with the rule set in force at its time and stamped with that version. | s4.versions, s4.boundary_cases |
| R_reruns | s4 | Turn 3: dilution reruns above the measuring range, rerun flags outside the critical limits, haemolysed samples held. | s4.decisions |
| R_retransmit_count | s5 | Turn 3: the traffic statistics count retransmitted frames per analyser. | s5.stats |
| R_no_autorelease | s6 | Turn 2-4: no result is released by the middleware any more; its hold/rerun flags go to the LIS as information. | s6.no_autorelease, s6.no_release_decision |
| R_stat | s7 | Turn 3: a STAT order is flagged as STAT (priority S) in the order record of the answer. | s7.stat_priority |
| R_replay | s9 | Turn 3: `replay --from` re-sends the hand-offs from a given time and nothing earlier. | s9.replay_from, s9.replay_rows |
