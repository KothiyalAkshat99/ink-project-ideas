# overs rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_refusal_says_why | s1 | Turn 5: each refused entry is reported with the reason (free hit, bowled last over, over limit, new batter not in), so he knows at the ground what was not taken. | s1.refusals_are_said |
| R_card_files | s1 | Turn 3: `overs card BOOK --csv DIR` writes the scorecard files of docs/NOTATION.md: batting.csv, bowling.csv, summary.csv, result.txt. | s1.full_match_batting, s1.full_match_bowling, s1.full_match_summary |
| R_refuse | s1 | Turn 5: an entry the Laws or the 2025 playing conditions forbid is refused, leaves nothing in the book, and scoring goes on. | s1.refused_entries_leave_no_trace, s1.refused_entries_batting |
| R_two_decimals | s2 | Turn 2-4: averages, strike rates and economy rates with two decimals, halves rounded up, a dash when there is nothing to divide by. | s2.season_two_decimals |
| R_cricsheet | s2 | Turn 3: `overs import-cricsheet FILE --out BOOK` turns a Cricsheet T20 JSON file into a book, using the batter and bowler recorded on every ball. | s2.cricsheet_1416472_batting, s2.cricsheet_1475251_bowling, s2.cricsheet_1293017_summary, s2.cricsheet_1354943_batting |
| R_zones | s2 | Turn 6: `overs zones DIR --player NAME` prints runs per zone as zone,runs with all eight zones (shots marked `4@cover`). | s2.zone_table |
| R_redo_dropped | s3 | Turn 2-4: after undo, typing a new entry drops what was undone: redo then says there is nothing to redo. |  |
| R_edit_parity | s3 | Turn 5: edit of a past ball is refused when it would move the strike, change the ball count or add/remove a wicket; he must undo back to it instead. |  |
| R_edit | s3 | Turn 3: `edit OVER.N ENTRY` fixes an earlier entry in place; everything after it is recomputed. | s3.edits, s3.edits_bowling |
| R_unknown_names | s4 | Turn 2-4: names the register does not know (guests, new players) are listed by the import, never silently turned into new players or dropped. | s4.guest_named |
| R_other_match_refused | s5 | Turn 5: books of two different matches (match id differs) are refused, not merged. | s5.other_match_refused |
| R_resolve | s5 | Turn 4: `overs resolve MERGED --innings I --over O --ball B --take SCORER` settles one disputed ball. | s5.resolved_card_batting, s5.resolved_card_bowling, s5.resolved_either_order |
| R_multiline_errors | s6 | Turn 3: `overs query --file Q.q` reads a query over several lines; errors give the line and the column of the bad token. | s6.multiline_by_ground, s6.error_unterminated_line2, s6.error_unknown_column_line3 |
| R_query_stats | s6 | Turn 5: `--stats` prints books_read=N deliveries=M on stderr. | s6.stats_line |
| R_split_over | s7 | Turn 2-4: when a bowler cannot finish an over, each bowler is charged with the balls he bowled and the over is a maiden for neither. | s7.injured_bowler |
| R_cricsheet_2026 | s7 | Turn 3: three more Cricsheet files (cricsheet-2026/) import: a penalty, a bowler replaced mid-over, a retired hurt. | s7.cricsheet_penalty, s7.cricsheet_retired_hurt, s7.cricsheet_replaced_bowler |
| R_zone_query_says_gone | s8 | Turn 2: a query that names zone is refused with a message that zones were removed (not a generic unknown-field error). | s8.zone_query_says_removed |
| R_migration_report | s9 | Turn 2: `overs migrate BOOK --out NEW` writes version 2 and prints what changed: every `retired` that became `retired hurt`, and the zones dropped. | s9.migrate_report, s9.migrate_same_meaning, s9.migrated_is_v2 |
| R_retired_out_counts | s9 | Turn 4: retired out counts as an out in queries (averages) and as a wicket for the side, never as the bowler's. | s9.retired_out_in_queries |
| R_same_bytes | s10 | Turn 3-5: the same query over the same books gives the same bytes every time (row order, number format). | s10.same_bytes |
