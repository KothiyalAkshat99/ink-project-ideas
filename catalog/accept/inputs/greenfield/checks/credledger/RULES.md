# credledger rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_list | s1 | Turn 2: `credl list` writes one row per credential as docs/INVENTORY.md says, owners from CODEOWNERS by docs/OWNERS.md. | s1.inventory_list, s1.reingest_list, s1.bad_reports_nothing_kept |
| R_owners_cmd | s1 | Turn 4: `credl owners --mirror M --paths FILE --csv OUT` prints path,owners for each path of the file, by the rules in docs/OWNERS.md. | s1.owners_patterns, s1.owners_precedence, s1.owners_none |
| R_docs_codeowners | s1 | Turn 4-6: a CODEOWNERS file kept only in docs/ is used (docs/OWNERS.md lists it third). | s1.owners_docs_folder |
| R_latest_export | s2 | Turn 2-4: a newer consumers export replaces the previous one; it is not merged. | s2.plan_latest_export |
| R_leap_day | s5 | Turn 2-4: a record determined on 29 February is kept until the last day of February 24 months later. | s5.breaches_on_leap_keep_day |
| R_offset_dates | s9 | Turn 2-4: a report date with an offset is converted to the Toronto date of that instant, not read off the string. | s9.offset_dates |
