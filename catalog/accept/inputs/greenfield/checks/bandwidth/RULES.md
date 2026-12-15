# bandwidth rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unknown | s1 | Turn 2: flowsets whose template has not arrived yet are counted and reported at the end, not silently dropped. |  |
| R_tz | s2 | Turn 1: dates and the night window are Nepal time (UTC+05:45), from the flow's end. |  |
| R_lost | s3 | Turn 1: lost datagrams per router, a restarted router is not a loss. | — |
| R_serve | s3 | Turn 3: a daemon on UDP 2055, and a replay command that sends a capture to it. | s3.live |
| R_rollover | s4 | Turn 2: the rollover rule from the board's Ashar decision (notes/bs_billing.md). | s4.bills_rollover |
| R_hook | s5 | Turn 2: the collector survives a kill at any moment; an environment variable test hook kills it right after datagram k is stored. | s5.kill_1, s5.kill_9000, s5.kill_17873 |
| R_progress | s9 | Turn 2: progress on stderr every million records while reading a capture. |  |

Specs per session: s1 4, s2 2, s3 7, s4 6, s5 5, s6 5, s7 3, s8 4, s9 3, s10 3 (total 42).
