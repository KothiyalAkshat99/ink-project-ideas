# voicebank rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_report | s1 | Turn 4: the per-language report of notes/ledger_v1.txt (clips, durations, speakers, open and research time). | s1.report |
| R_twice | s1 | Turn 5: ingesting the same batch a second time leaves the report as it was. | s1.idempotent |
| R_cache | s2 | Turn 1: the normalised copy cache in cache/norm (live until s8). | s2.cache |

Specs per session: s1 4, s2 4, s3 7, s4 9, s5 4, s6 7, s7 7, s8 4, s9 5, s10 6 (total 57).
