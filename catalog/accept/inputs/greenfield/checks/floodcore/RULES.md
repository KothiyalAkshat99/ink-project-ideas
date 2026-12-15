# floodcore rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_abi | s2 | Turn 2: the library `floodkern` exports exactly the old floodkern.h, and ffdrive runs against it unchanged. | s2.legacy_driver, s2.c_caller |
| R_python | s2 | Turn 4: the students' ctypes script runs unchanged against the new library. | s2.python_script |
| R_ensemble | s5 | Turn 3: the ensemble entry point of the v2 draft, many members in one call. | s5.v2_caller |
| R_migrate | s9 | Turn 2: floodcore migrate converts an old cusec config and its boundary to SI, with a report of each value. | s9.migration_report, s9.migrated_routes |

Specs per session: s1 3, s2 5, s3 3, s4 4, s5 5, s6 4, s7 4, s8 4, s9 5, s10 2 (total 39).
