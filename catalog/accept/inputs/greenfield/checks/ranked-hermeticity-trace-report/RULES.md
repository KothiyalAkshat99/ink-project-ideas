# leakcheck rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_evidence | s10 | Turn 1: export command, path and parent chain as JSON + text. | s10.chain, s10.chain_json |

Specs per session: s1 3, s2 2, s3 2, s4 2, s5 1, s6 2, s7 1, s8 3, s9 4, s10 3
