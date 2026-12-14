# i18nmod rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dry | s1 | Turn 2: --dry-run prints what would change and leaves every file as it is. | s1.dry_run |
| R_shim | s2 | Turn 3: files with dynamic keys keep t from the compat shim at packages/shared/src/lang-compat.ts (notes/katalog_dinamis.md). | s2.dynamic_example |
| R_stats | s4 | Turn 1: --stats prints how many files the run parsed. |  |

Specs per session: s1 5, s2 7, s3 3, s4 3, s5 4, s6 3, s7 5, s8 5, s9 3, s10 2 (total 40).
