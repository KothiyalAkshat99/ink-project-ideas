# screenlab rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_big | s9 | Turn 4 (optimise): the full-width scan in prepress/scans/big/ is measured in under 30 s, with the same care as a small one. | s9.big |
| R_no_jpeg | s10 | Turn 2 (remove): whatever still reads or offers JPEG goes, and so does the hand-typed --dpi for scans; scans are TIFF with a resolution tag. | s10.jpeg_removed |

Specs per session: s1 4, s2 1, s3 3, s4 1, s5 2, s6 2, s7 2, s8 1, s9 3, s10 4
