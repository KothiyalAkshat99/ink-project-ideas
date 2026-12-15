# tsfold rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_crash_env | s1 | Last turn: a crash-point switch for his tests (TSFOLD_CRASH_AT=<phase>:<k>) that stops the engine hard at step k of ingest (and of later phases). | — |
| R_gaps | s1 | Turn 4: a gap list per stream (last sample before, first sample after). | s1.gap_hhz |
| R_ingest | s1 | Turn 2: today's miniSEED 2 files can be ingested into a store and summarised like the archive. | s1.incoming_hour, s1.quake_window, s1.strong_motion, s1.damaged_records |
| R_wal | s2 | Turn 3: ingest goes through a write-ahead log, tested with TSFOLD_CRASH_AT=<phase>:<k>; after a kill, running the ingest again gives the same store. | s2.ingest_crash |
| R_compact_stats | s3 | Turn 3: compaction reports segments before and after and duplicates dropped. | — |
| R_time_correction | s4 | Turn 3: the datalogger's time correction is applied to the start time unless the header says it already was. | s4.time_correction_applied, s4.time_correction_not_twice, s4.minute_window |
| R_tspair | s6 | Turn 3: export a window as TSPAIR text (header line per contiguous segment, then time/value pairs). | s6.tspair_segments |
| R_fill | s6 | Turn 4: an export option that fills holes shorter than one second by straight lines (for the old picking program). | s6.fill_short_gap |
| R_stats | s7 | Turn 6: --stats counters for every command: files opened, seeks, bytes read. | s8.stats_line |
| R_seg_versions | s7 | Turn 3: a segment listing with each segment's format version. | s7.rewritten_as_v2 |
| R_gap_marks | s10 | Turn 3: exports and summaries say where the holes are. | s10.gap_marked |

Specs per session: s1 8, s2 7, s3 6, s4 6, s5 6, s6 6, s7 6, s8 4, s9 5, s10 5 (total 59).
