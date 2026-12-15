# credledger rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_list | s1 | Turn 2: `credl list` writes one row per credential as docs/INVENTORY.md says, owners from CODEOWNERS by docs/OWNERS.md. | s1.inventory_list, s1.reingest_list, s1.bad_reports_nothing_kept |
| R_owners_cmd | s1 | Turn 4: `credl owners --mirror M --paths FILE --csv OUT` prints path,owners for each path of the file, by the rules in docs/OWNERS.md. | s1.owners_patterns, s1.owners_precedence, s1.owners_none |
| R_docs_codeowners | s1 | Turn 4-6: a CODEOWNERS file kept only in docs/ is used (docs/OWNERS.md lists it third). | s1.owners_docs_folder |
| R_plan | s2 | Turn 2: `credl plan --inv INV --csv OUT` writes the rotation plan as docs/PLAN.md says, and refuses when the constraints loop. | s2.plan, s2.plan_ties, s2.plan_cycle_refused |
| R_latest_export | s2 | Turn 5: a newer consumers export replaces the previous one; it is not merged. | s2.plan_latest_export |
| R_log | s3 | Turn 3: `--log LOG.csv` on the scan writes every skipped path with its reason, as docs/SCAN.md says. | s3.names_skips, s3.objects_skips, s3.content_skips, s3.head_skips |
| R_bad_reports | s3 | Turn 5: a cut-off or garbage CI report is refused whole and never crashes credl, however it is broken. | s3.reports_refused, s3.reports_list |
| R_leap_day | s5 | Turn 2-4: a record determined on 29 February is kept until the last day of February 24 months later. | s5.breaches_on_leap_keep_day |
| R_purge | s5 | Turn 3: `credl breach purge` deletes the expired records as of a date and nothing else. | s5.purge_lines, s5.after_purge |
| R_rotated | s5 | Turn 5: `credl rotated` records a rotation with its date, `credl status` shows it, and a rotated credential leaves the plan. | s5.lines, s5.status, s5.plan_after_rotation |
| R_offset_dates | s9 | Turn 5: a report date with an offset is converted to the Toronto date of that instant, not read off the string. | s9.offset_dates |
| R_gitlab | s10 | Turn 3: owners in the mtl repositories follow their GitLab CODEOWNERS (locations, sections, default owners) as docs/OWNERS-GITLAB.md says. | s10.two_orgs_list, s10.owners_gitlab_sections, s10.owners_gitlab_default_only |
| R_law25 | s10 | Turn 5: a breach record touching an mtl repository is kept five years, all others 24 months. | s10.breach_two_years, s10.breach_five_years |
