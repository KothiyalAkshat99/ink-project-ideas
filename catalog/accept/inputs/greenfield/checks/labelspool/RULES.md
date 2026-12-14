# labelspool rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unknown | s1 | Turn 2: an order with an unknown test code is refused with the code named; the rest of the file still renders. | s1.unknown_test |
| R_copy | s2 | Turn 2: urgent ward orders print a COPIA SALA set on the ward's printer (Dr. Salas's request). | s2.streams |
| R_hook | s3 | Turn 1: an environment-variable test hook that kills the spooler at journal step k. |  |
| R_drain | s4 | Turn 2: a drain command that waits until every queued label has been sent. |  |

Specs per session: s1 4, s2 4, s3 8, s4 5, s5 4, s6 3, s7 3, s8 2, s9 3, s10 3 (total 39).
