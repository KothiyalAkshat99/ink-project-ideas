# portcalls rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dup | s1 | Turn 2: a second row for the same vessel and timestamp is dropped, the first kept. | s1.dropped_dup, s1.positions |
| R_vessels | s1 | Turn 3: a list of the vessels with the positions kept for each. | s1.per_vessel |
| R_open | s3 | Turn 2: calls cut by the start or end of the data are marked open, without dwell. | s3.open |
| R_occupancy | s3 | Turn 3: berth occupancy in hours per UTC day. | s3.occupancy, s3.occupancy_more |
| R_jump | s4 | Turn 2: a position that implies more than 40 kn from the previous one is a jump and is dropped. | s4.jump, s4.track_counts |
| R_reason | s7 | Turn 2: every event of a vessel's timeline carries its reason, including visits that were ignored as too short. | s7.reason |
| R_index | s9 | Turn 1: an edit to one berth should not re-read every file. | s9.rerun, s9.others_unchanged |

Specs per session: s1 3, s2 3, s3 4, s4 4, s5 3, s6 2, s7 3, s8 3, s9 2, s10 3 (total 30).
