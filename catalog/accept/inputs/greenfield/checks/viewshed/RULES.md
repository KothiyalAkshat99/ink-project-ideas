# viewshed rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_zvi | s2 | Turn 3: the ZVI grid at 500 m as an ESRI ASCII file (docs/zvi.txt). | s2.zvi_revB |
| R_score | s2 | Turn 4: the consultancy's 2024 weighted score (docs/score.txt, weights.csv; live until s8). | s2.score |
| R_threads | s4 | Turn 5: a --threads N option on visibility and zvi (notes/threads.txt comes in s5; here only the option, any result order). | — |
| R_turbines | s4 | Turn 3: the per-turbine table of notes/hub_and_turbines.txt, receptors and heritage receptors per turbine. | s4.turbines |
| R_stats | s6 | Turn 6: --stats prints 'stats: tiles recomputed N', 'stats: tiles reused N' and 'stats: terrain tests N' (docs/stats.txt). | — |
| R_zvi_voids | s6 | Turn 4: the ZVI follows the void rule as well; a point without a height is NODATA (docs/voids.txt). | s6.zvi_patch |

Specs per session: s1 3, s2 5, s3 3, s4 3, s5 5, s6 4, s7 3, s8 3, s9 3, s10 2 (total 34).
