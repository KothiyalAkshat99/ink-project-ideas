# cookhouse rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_inspect | s1 | Turn 2: an inspect command for cooked meshes (counts, bounds). |  |
| R_lod | s2 | Turn 3: auto LOD1 for every mesh (Genevieve's request, notes/auto_lod.md). | s2.lod |
| R_hook | s6 | Turn 1: a kill hook (environment variable) that stops the cooker in the middle of writing the k-th cache entry. |  |
| R_explain | s9 | Turn 2: cookhouse cache explain <entry> prints the v2 header. |  |

Specs per session: s1 5, s2 4, s3 8, s4 6, s5 7, s6 6, s7 3, s8 5, s9 5, s10 2 (total 51).
