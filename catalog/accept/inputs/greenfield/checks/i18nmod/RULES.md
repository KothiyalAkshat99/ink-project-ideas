# i18nmod rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dry | s1 | Turn 2: --dry-run prints what would change and leaves every file as it is. | s1.dry_run |
| R_catalogs | s2 | Turn 2: the run writes the ICU catalogs locales/en.icu.json and id.icu.json and lists dropped Indonesian .one keys (notes/katalog_dinamis.md). | s2.catalog_en, s2.catalog_id, s2.dropped |
| R_shim | s2 | Turn 4: files with dynamic keys keep t from the compat shim at packages/shared/src/lang-compat.ts (notes/katalog_dinamis.md). | s2.repo, s2.dynamic_example |
| R_stats | s4 | Turn 1: --stats prints how many files the run parsed. |  |
| R_dates | s7 | Turn 3: fmtDate becomes formatDate with an explicit IANA zone (WIB, WITA, WIT; no code means Jakarta), as an entry of the mapping. | s7.laporan, s7.example |

Specs per session: s1 5, s2 7, s3 3, s4 3, s5 4, s6 3, s7 5, s8 5, s9 3, s10 2 (total 40).
