# skylane rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cancel | s1 | Turn 3: CANCEL removes an accepted reservation, so a later request can have the slot; an unknown id answers UNKNOWN. | s1.decisions |
| R_stats | s5 | Turn 1: --stats prints 'stats: queries=Q visits_p50=A visits_p99=B visits_max=C'. | — (s5.visits_p99 is not gated: the turn-1 intent names the format) |

Specs per session: s1 5, s2 4, s3 11, s4 10, s5 3, s6 6, s7 8, s8 2, s9 5, s10 5 (total 59).
