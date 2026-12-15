# skylane rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cancel | s1 | Turn 3: CANCEL removes an accepted reservation, so a later request can have the slot; an unknown id answers UNKNOWN. | s1.decisions |
| R_nofly | s4 | Turn 3: routes over a no-fly zone are refused and the zone is named. | s4.airport, s4.government_quarter |
| R_umuganda | s4 | Turn 4: no routine flights on Umuganda mornings; medical flights fly. | s4.umuganda, s4.medical_flies |
| R_priority | s4 | Turn 5: a medical request bumps routine reservations that have not started yet. | s4.decisions, s4.bump, s4.no_bump_in_flight |
| R_stats | s5 | Turn 1: --stats prints 'stats: queries=Q visits_p50=A visits_p99=B visits_max=C'. | — (s5.visits_p99 is not gated: the turn-1 intent names the format) |
| R_block | s10 | Turn 2: the authority's closures are loaded as BLOCK requests, with the medical exemption. | s10.closures, s10.blocked, s10.medical_exempt |

Specs per session: s1 5, s2 4, s3 11, s4 10, s5 3, s6 6, s7 8, s8 2, s9 5, s10 5 (total 59).
