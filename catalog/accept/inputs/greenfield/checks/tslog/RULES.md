# tslog rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cedilla | s1 | Turn 2-4: a station name stored with cedilla letters (ş ţ) is printed with comma-below (ș ț), as docs/STATIONS.md says. | s1.info_marisel_cedilla |
| R_ignored_files | s2 | Turn 2-4: files in DATA/ whose name is not exactly YYYYMMDD.TXT (a README, a copy named '20250712 (2).TXT') are ignored. | s2.legacy_info_baisoara |
| R_open_range | s2 | Turn 5: --from or --to alone gives an open range; a range starting before the oldest record gives what the card has. | s2.range_from_only, s2.range_to_only, s2.range_before_oldest |
| R_ranges | s2 | Turn 3: `extract --from T1 --to T2` finds the start from the block headers instead of reading the whole card, and `--stats` on every command prints `stats: block_reads=N block_writes=M` as the last stderr line (docs/RANGES.md). | s2.legacy_dst_range, s2.range_hour, s2.range_hour_reads, s2.range_day, s2.range_wrapped, s2.range_wrapped_reads, s2.stats_counts_reads |
| R_day_range | s4 | Turn 2-4: --from-day and --to-day are inclusive and name hydrological days (the date the day starts on). | s4.daily_day_range |
| R_any_order | s10 | Turn 2-4: cards may be given in any order; the result does not depend on it. | s10.stitch_any_order |
