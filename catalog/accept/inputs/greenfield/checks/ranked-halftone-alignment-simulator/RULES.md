# screenlab rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_proof | s10 | Turn 1: proof TIFF + CSV reproducible from the settings file; JPEG input removed. | s10.proof, s10.proof_csv, s10.jpeg_removed |

Specs per session: s1 4, s2 1, s3 3, s4 1, s5 2, s6 2, s7 2, s8 1, s9 3, s10 4
