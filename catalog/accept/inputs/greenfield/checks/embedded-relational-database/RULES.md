# embedded-relational-database rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_left_join | s1 | Turn 2: customers without orders must be listed too (LEFT JOIN), and orders of a customer that does not exist must be findable | s1.left_join_keeps_customers, s1.orphan_orders |
| R_null_counts | s1 | Turn 3: COUNT(*) counts rows, COUNT(column) and SUM skip NULLs, the way SQLite does | s1.null_counts |
| R_keyed_edits | s1 | Turn 6: two rows with equal values under different keys: updating or deleting one by key leaves the other alone | s1.keyed_update_one_duplicate, s1.keyed_delete_keeps_twin |
| R_reject_violated_constraint | s2 | Turn 3: a new constraint that existing rows violate is refused with a clear message and nothing changes | s2.unique_rejected |
| R_explicit_null | s2 | an explicit NULL into a NOT NULL column with a default is refused | s2.not_null_enforced |
| R_reversible_migration | s2 | Turn 4: a migration that fails or is rolled back before commit leaves the previous schema and rows usable | s2.failed_migration_old_schema |
| R_range_dupes | s3 | a range over an index with many equal keys on both ends returns each row exactly once | s3.range_duplicates_once |
| R_composite | s3 | a two-column index is used for a query on its first column plus a range on the second | s3.composite_prefix |
| R_big_ledger | s3 | the 3 million row ledger imports and answers an indexed lookup in minutes, not hours | s3.big_lookup_timed |
| R_snapshot_kept | s4 | a read transaction that started before a commit keeps its snapshot until it ends | s4.old_snapshot_kept |
| R_busy_writer | s4 | Turn 3: a second writer gets a clear busy/locked error instead of hanging or corrupting data | s4.second_writer_busy |
| R_index_after_crash | s5 | after recovery the indexes agree with the table and an integrity check passes | s5.integrity_after_crash |
| R_ddl_crash | s5 | a crash during ALTER TABLE reopens with either the old or the new schema, all rows intact | s5.crash_during_alter |
| R_having | s6 | Turn 4: HAVING filters groups by their aggregate | s6.having |
| R_group_expression | s6 | Turn 3: GROUP BY an expression (the month part of the date) | s6.big_by_month |
| R_group_big | s6 | Turn 6: grouping the 3 million row ledger stays fast | s6.three_million_grouped |
| R_index_after_compact | s7 | Turn 3: indexes still find the right rows after compaction | s7.index_agrees_after_compact |
| R_compact | s7 | Turn 3: `.compact` shrinks the file, reports the size before and after, and changes no answer. | s7.compact_shrinks, s7.rows_after_compact, s7.sample_rows_intact, s7.insert_after_compact |
| R_nested | s8 | Turn 3: nested savepoints and RELEASE behave like SQLite's | s8.nested_outer_rollback, s8.release_keeps |
| R_index_plan | s10 | a new index changes the plan's access path but never the answer | s10.index_changes_plan, s10.index_same_answer |
