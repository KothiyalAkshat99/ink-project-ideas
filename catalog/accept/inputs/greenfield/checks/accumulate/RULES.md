# accumulate rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_geocoder | s2 | Turn 1: policies without coordinates are placed with her street-range table. | s2.geocoded |
| R_whatif | s3 | Turn 3: the same footprint with the track moved. | s3.shifted |
| R_unmapped | s4 | Turn 1: zone totals reconcile to the book total. | — |
| R_ungeocoded | s9 | Turn 1: policies without coordinates are listed, not placed. | s9.ungeocoded_listed |
| R_validate | s10 | Turn 3: the export is validated against her OED field list. | s10.validate_bad |

Specs per session: s1 4, s2 5, s3 4, s4 3, s5 3, s6 3, s7 3, s8 3, s9 3, s10 4 (total 35).
