# shoreline rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_parity | s2 | Turn 1: one PARITY datagram after every 8 DATA chunks, as in wire_v1.txt (live until s8). | s2.parity_on, s2.parity_intact |

Specs per session: s1 6, s2 7, s3 6, s4 4, s5 6, s6 4, s7 7, s8 5, s9 7, s10 5 (total 57).
