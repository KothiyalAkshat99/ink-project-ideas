# tslog rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cedilla | s1 | Turn 2: a station name stored with cedilla letters (ş ţ) is printed with comma-below (ș ț), as docs/STATIONS.md says. | s1.info_marisel_cedilla |
| R_extract | s1 | Turn 3: `extract` writes one channel of a card to a CSV as docs/CLI.md says. | s1.extract_arieseni_level, s1.extract_arieseni_temp_air, s1.extract_arieseni_rain, s1.extract_arieseni_batt, s1.extract_albac_wrapped, s1.extract_albac_rain, s1.extract_marisel_temp_air |
| R_append | s1 | Turn 6: `append` adds the records of a CSV to a card made with `mkfs`, the way the logger fills blocks; a file that goes back in time or names an unknown channel is refused with the line number and nothing is written. | s1.roundtrip_level, s1.roundtrip_rain, s1.roundtrip_info, s1.retention_level, s1.retention_blocks, s1.append_back_refused, s1.append_back_writes_nothing, s1.append_unknown_channel |
| R_ignored_files | s2 | Turn 2-4: files in DATA/ whose name is not exactly YYYYMMDD.TXT (a README, a copy named '20250712 (2).TXT') are ignored. | s2.legacy_info_baisoara |
| R_open_range | s2 | Turn 5: --from or --to alone gives an open range; a range starting before the oldest record gives what the card has. | s2.range_from_only, s2.range_to_only, s2.range_before_oldest |
| R_ranges | s2 | Turn 3: `extract --from T1 --to T2` finds the start from the block headers instead of reading the whole card, and `--stats` on every command prints `stats: block_reads=N block_writes=M` as the last stderr line (docs/RANGES.md). | s2.legacy_dst_range, s2.range_hour, s2.range_hour_reads, s2.range_day, s2.range_wrapped, s2.range_wrapped_reads, s2.stats_counts_reads |
| R_fsck_report | s3 | Turn 3: `tslog fsck` prints the report of docs/FSCK.md (superblock, valid and dropped blocks, missing runs, last record, clean or repaired) on the cards torn in the field. | s3.fsck_arieseni, s3.after_fsck_arieseni, s3.fsck_albac, s3.after_fsck_albac, s3.fsck_marisel, s3.after_fsck_marisel, s3.fsck_garda, s3.after_fsck_garda, s3.fsck_again_clean |
| R_skip_bad | s3 | Turn 5: info and extract on a torn card that was not repaired skip the bad blocks instead of stopping. | s3.extract_torn_unrepaired |
| R_daily_folders | s4 | Turn 3: `tslog daily` takes a legacy v2 folder as well as a v3 card. | s4.daily_legacy_autumn, s4.daily_legacy_level, s4.daily_legacy_spring |
| R_day_range | s4 | Turn 6: --from-day and --to-day are inclusive and name hydrological days (the date the day starts on). | s4.daily_day_range |
| R_big_daily | s5 | Turn 3: `tslog daily` on the 2 GB card works in at most 64 MB as well. | s5.big_daily |
| R_append_quick | s7 | Turn 3: `append` does the quick check first, so appending to a 4 GB card stays under 2,048 block reads and never continues after a torn block. | s7.append_big_reads, s7.append_big_tail, s7.append_big_extract_reads |
| R_4k_check | s8 | Turn 3: fsck (full and quick) and daily work on 4096-byte cards. | s8.fsck_4k, s8.daily_4k |
| R_4k_write | s8 | Turn 5: `mkfs --block-size 4096` and `append` write 4096-byte cards, with the tear hook, syncs and counts. | s8.mkfs_4k_roundtrip, s8.tear_4k_prefix, s8.tear_4k_durable, s8.tear_4k_old |
| R_migrate | s9 | Turn 3: `tslog migrate DIR CARD --blocks N --report FILE` converts a legacy folder into a v3 card with the report of docs/MIGRATION.md. | s9.migrate_report_garda, s9.migrate_level_garda, s9.migrate_info_garda, s9.migrate_report_rachitele, s9.migrate_report_scarisoara, s9.migrate_report_baisoara, s9.migrated_equals_legacy_scarisoara, s9.migrated_equals_legacy_rachitele, s9.migrated_info_names |
| R_any_order | s10 | Turn 2-4: cards may be given in any order; the result does not depend on it. | s10.stitch_any_order |
